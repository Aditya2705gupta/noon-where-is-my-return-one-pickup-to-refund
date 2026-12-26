import math
import os
import sys
from datetime import date
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))
import tracker  # noqa: E402
from generate_dataset import DATA, generate  # noqa: E402
from helpers import load, queries, run  # noqa: E402

NEON = os.environ.get("DATABASE_URL") or (Path(__file__).parent.parent / ".env").exists()


def test_data_reproduces():
    a = (generate().read_text(), (DATA / "contacts.csv").read_text())
    assert a == (generate().read_text(), (DATA / "contacts.csv").read_text())


def test_queries_are_named():
    assert queries(), "sql/queries.sql has no '-- name:' queries"


def returns(rows):
    """Hand-made returns in the shape tracker.load() gives: refund_days and contact counts per reason."""
    base = {"return_id": "R-1", "country": "UAE", "payment_method": "card", "picked_up_date": pd.Timestamp("2026-07-20"),
            "c_pickup_no_show": 0, "c_where_is_refund": 0, "c_qc_rejected": 0, "c_other": 0}
    df = pd.DataFrame([{**base, **r} for r in rows])
    df["refund_credited_date"] = df["picked_up_date"] + pd.to_timedelta(df["refund_days"], unit="D")
    return df


def table(days=14):
    return pd.DataFrame([{"country": "UAE", "payment_method": "card", "n": 100, "fallback": False,
                          **{f"p{q}": days for q in tracker.QS}}])


# Scenario 1: refunded exactly on the promised day is on time; one day later slips into the escalation queue.
def test_on_time_boundary_and_contacts_kept():
    t = tracker.evaluate(returns([{"return_id": "R-1", "refund_days": 14, "c_where_is_refund": 2},
                                  {"return_id": "R-2", "refund_days": 15, "c_where_is_refund": 2}]), table(14))
    a, b = t.set_index("return_id").loc["R-1"], t.set_index("return_id").loc["R-2"]
    assert a["on_time"] and not a["slipped"] and a["days_late"] == 0
    assert b["slipped"] and b["days_late"] == 1
    assert a["promised_date"] == pd.Timestamp("2026-08-03")
    assert a["contacts_tracker"] == pytest.approx(2 * tracker.KEEP["refund_on_time"])
    assert b["contacts_tracker"] == pytest.approx(2 * tracker.KEEP["refund_late"])


# Scenario 2: the rider misses the pickup; next-day rebook moves the refund date by the same gap and adds the credit.
def test_no_show_rebook_moves_promise():
    out = tracker.rebook(date(2026, 8, 7), date(2026, 8, 21), date(2026, 8, 8))
    assert out == {"pickup": date(2026, 8, 8), "promised": date(2026, 8, 22), "credit": tracker.APOLOGY_CREDIT}


# Scenario 3: a segment with too few past refunds borrows its country's percentile.
def test_thin_segment_falls_back_to_country():
    rows = [{"payment_method": "card", "refund_days": d} for d in range(5, 45)]          # 40 card refunds, 5..44 days
    rows += [{"payment_method": "wallet", "refund_days": 1} for _ in range(5)]           # 5 wallet refunds, all 1 day
    past = returns(rows)
    t = tracker.promise_table(past, min_n=30).set_index("payment_method")
    assert not t.loc["card", "fallback"] and t.loc["wallet", "fallback"]
    country_p90 = math.ceil(past["refund_days"].quantile(0.9))
    assert t.loc["wallet", "p90"] == country_p90 and t.loc["card", "p90"] == math.ceil(pd.Series(range(5, 45)).quantile(0.9))


def test_tracker_never_adds_contacts():
    r = tracker.load()
    past, test = tracker.split(r)
    t = tracker.evaluate(test, tracker.promise_table(past))
    assert len(t) == len(test)
    assert (t["contacts_tracker"] <= t["contacts_today"]).all()
    assert 0.85 < t["on_time"].sum() / t["refunded"].sum() < 0.97      # P90 promise holds roughly 90% on new returns


def test_ab_sample_size_textbook():
    assert tracker.ab_sample_size(0.10, 0.15) == 686


@pytest.mark.skipif(not NEON, reason="needs DATABASE_URL (Neon)")
def test_every_query_runs_on_neon():
    generate()
    load()
    for name in queries():
        assert len(run(name)), f"{name} returned no rows"


@pytest.mark.skipif(not NEON, reason="needs DATABASE_URL (Neon)")
def test_sql_and_pandas_agree():
    r = tracker.load()
    past, test = tracker.split(r)
    py = tracker.promise_table(past).set_index(["country", "payment_method"])
    sql = run("promise_table").set_index(["country", "payment_method"])
    for q in tracker.QS:
        assert (sql[f"p{q}"].apply(math.ceil) == py[f"p{q}"]).all(), q
    escalated = int(run("promise_check_p90")["escalated"].sum())
    assert escalated == int(tracker.evaluate(test, tracker.promise_table(past))["slipped"].sum())
    rep = run("repeat_by_experience").set_index("experience")["repeat_90d_pct"]
    for x in tracker.repeat_90d(r).itertuples():
        assert rep[x.exp] == pytest.approx(round(100 * x.repeat_rate, 1))
