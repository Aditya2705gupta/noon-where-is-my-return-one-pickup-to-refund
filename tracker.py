"""The dated return promise: set it from past returns, test it on later ones, and size the contacts it saves.

Run: python tracker.py  → prints the headline numbers and writes app/tracker.json for the prototype.
Reads data/*.csv with pandas. sql/queries.sql computes the same promise table on Neon; a test checks they agree.
"""
import json
import math
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).parent
SPLIT = date(2026, 7, 13)        # returns requested before this set the promise; returns from it on test it
QS = (50, 75, 90, 95)            # promise percentiles the team can choose from
DEFAULT_Q = 90                   # first version: conservative dates (from the idea's trade-off)
MIN_N = 30                       # a segment with fewer past returns uses its country's percentile
APOLOGY_CREDIT = 10              # credit in local currency when the rider misses a pickup (my assumption)
# Share of today's contacts that would still happen with the tracker, by reason. My assumptions:
# a dated promise answers "where is my refund" while it holds; when it slips, the auto-escalation reaches the
# customer first but many still call; auto-rebooking answers most no-show calls; a QC rejection still hurts.
KEEP = {"pickup_no_show": 0.35, "refund_on_time": 0.10, "refund_late": 0.50, "qc_rejected": 0.80, "other": 1.0}
MDE = 0.05                       # smallest drop in returns-with-a-contact worth shipping, for the A/B size
REASONS = ["pickup_no_show", "where_is_refund", "qc_rejected", "other"]
C = [f"c_{k}" for k in REASONS]
DATES = ["requested_date", "pickup_scheduled_date", "picked_up_date", "reached_fc_date", "qc_date",
         "refund_credited_date", "next_order_date"]


def load():
    r = pd.read_csv(ROOT / "data" / "returns.csv", parse_dates=DATES)
    c = pd.read_csv(ROOT / "data" / "contacts.csv")
    counts = c.pivot_table(index="return_id", columns="reason", values="contact_id", aggfunc="count")
    counts = counts.reindex(columns=REASONS).add_prefix("c_")      # contacts per return, by reason
    r = r.merge(counts, left_on="return_id", right_index=True, how="left")
    r[C] = r[C].fillna(0).astype(int)
    r["refund_days"] = (r["refund_credited_date"] - r["picked_up_date"]).dt.days   # NaN when QC rejected
    return r


def split(r):
    first = r["requested_date"] < pd.Timestamp(SPLIT)
    return r[first], r[~first]


def promise_table(past, qs=QS, min_n=MIN_N):
    """Days from pickup to money credited, as a percentile per country and payment method (ceil to whole days).
    Same as percentile_cont in SQL. A segment with under min_n refunded returns falls back to its country."""
    done = past.dropna(subset=["refund_days"])
    pct = lambda s, q: math.ceil(s.quantile(q / 100))   # noqa: E731
    country = {k: {q: pct(g["refund_days"], q) for q in qs} for k, g in done.groupby("country")}
    rows = []
    for (cty, pay), g in done.groupby(["country", "payment_method"]):
        own = len(g) >= min_n
        rows.append({"country": cty, "payment_method": pay, "n": len(g), "fallback": not own,
                     **{f"p{q}": pct(g["refund_days"], q) if own else country[cty][q] for q in qs}})
    return pd.DataFrame(rows)


def offset(table, country, pay, q=DEFAULT_Q):
    row = table[(table["country"] == country) & (table["payment_method"] == pay)]
    return int(row[f"p{q}"].iloc[0])


def evaluate(test, table, q=DEFAULT_Q):
    """Per return: the promised refund date (actual pickup + offset), on time or slipped, and expected contacts
    with the tracker, from today's contacts by reason and the KEEP rates."""
    t = test.merge(table[["country", "payment_method", f"p{q}"]], on=["country", "payment_method"])
    t = t.rename(columns={f"p{q}": "offset"})
    t["promised_date"] = t["picked_up_date"] + pd.to_timedelta(t["offset"], unit="D")
    t["refunded"] = t["refund_credited_date"].notna()
    t["on_time"] = t["refunded"] & (t["refund_days"] <= t["offset"])
    t["slipped"] = t["refunded"] & ~t["on_time"]
    t["days_late"] = (t["refund_days"] - t["offset"]).where(t["slipped"], 0)
    t["contacts_today"] = t[C].sum(axis=1)
    t["contacts_tracker"] = (KEEP["pickup_no_show"] * t["c_pickup_no_show"] + KEEP["qc_rejected"] * t["c_qc_rejected"]
                             + KEEP["other"] * t["c_other"]
                             + t["c_where_is_refund"] * t["on_time"].map({True: KEEP["refund_on_time"], False: KEEP["refund_late"]}))
    return t


def rebook(scheduled: date, promised: date, new_pickup: date):
    """Rider missed the pickup: book the new slot, move the refund date by the same gap, add the apology credit."""
    gap = (new_pickup - scheduled).days
    return {"pickup": new_pickup, "promised": promised + timedelta(days=gap), "credit": APOLOGY_CREDIT}


def per_1000(contacts, returns):
    return 1000 * contacts / returns


def ab_sample_size(p1, p2, z_a=1.96, z_b=0.8416):
    """Returns per arm to detect p1 → p2 (two proportions, alpha 0.05 two-sided, power 0.8)."""
    pbar = (p1 + p2) / 2
    n = (z_a * math.sqrt(2 * pbar * (1 - pbar)) + z_b * math.sqrt(p1 * (1 - p1) + p2 * (1 - p2))) ** 2 / (p2 - p1) ** 2
    return math.ceil(n)


def experience(r):
    """Which pain point a return hit, worst first, for the 90-day repeat comparison."""
    if r["qc_result"] == "rejected":
        return "Refused at quality check"
    if r["pickup_no_show"]:
        return "Rider missed the pickup"
    if r["c_where_is_refund"] > 0:
        return "Chased the refund"
    return "Smooth return"


def repeat_90d(r):
    closed = r["refund_credited_date"].fillna(r["qc_date"])
    rep = (r["next_order_date"] - closed).dt.days.le(90) & r["next_order_date"].notna()
    out = r.assign(exp=r.apply(experience, axis=1), repeat=rep).groupby("exp").agg(returns=("return_id", "size"),
                                                                                  repeat_rate=("repeat", "mean"))
    order = ["Smooth return", "Chased the refund", "Rider missed the pickup", "Refused at quality check"]
    return out.reindex(order).reset_index()


def d(v):
    return None if pd.isna(v) else pd.Timestamp(v).strftime("%Y-%m-%d")


def examples(t):
    """Five returns from the test weeks, one per tracker state, for the phone mock."""
    def first(mask, as_of):
        row = t[mask].sort_values("return_id").iloc[0]
        return {"state": None, "as_of": d(as_of(row)), **row_json(row)}

    uae_card = (t["country"] == "UAE") & (t["payment_method"] == "card") & (t["pickup_no_show"] == 0)
    ex = [
        ("scheduled", uae_card & (t["item"] == "Wireless headphones") & t["on_time"], lambda r: r["requested_date"]),
        ("no_show", (t["pickup_no_show"] == 1) & (t["category"] == "Home") & t["on_time"], lambda r: r["pickup_scheduled_date"]),
        ("qc", (t["country"] == "KSA") & (t["item"] == "Smartphone") & (t["pickup_no_show"] == 0) & t["on_time"]
         & (t["qc_date"] > t["reached_fc_date"]), lambda r: r["reached_fc_date"]),
        ("refunded", uae_card & (t["category"] == "Fashion") & t["on_time"], lambda r: r["refund_credited_date"]),
        ("overdue", uae_card & (t["category"] == "Electronics") & (t["days_late"] >= 2), lambda r: r["promised_date"] + timedelta(days=1)),
    ]
    out = []
    for state, mask, as_of in ex:
        e = first(mask, as_of)
        e["state"] = state
        out.append(e)
    return out


def row_json(r):
    return {"id": r["return_id"], "item": r["item"], "category": r["category"], "value": int(r["item_value"]),
            "currency": r["currency"], "country": r["country"], "city": r["city"], "pay": r["payment_method"],
            "requested": d(r["requested_date"]), "scheduled": d(r["pickup_scheduled_date"]), "slot": r["pickup_slot"],
            "no_show": int(r["pickup_no_show"]), "picked": d(r["picked_up_date"]), "at_fc": d(r["reached_fc_date"]),
            "qc": d(r["qc_date"]), "qc_result": r["qc_result"], "credited": d(r["refund_credited_date"]),
            "offset": int(r["offset"]), "promised": d(r["promised_date"])}


def main():
    r = load()
    past, test = split(r)
    table = promise_table(past)
    t = evaluate(test, table)
    n = len(t)
    today_any = (t["contacts_today"] > 0).mean()
    by_reason = {k: per_1000(t[f"c_{k}"].sum(), n) for k in REASONS}
    rep = repeat_90d(r)
    s = {
        "returns": len(r), "past": len(past), "test": n,
        "contacts_today": per_1000(t["contacts_today"].sum(), n),
        "contacts_tracker": per_1000(t["contacts_tracker"].sum(), n),
        "on_time": t["on_time"].sum() / t["refunded"].sum(),
        "slipped": int(t["slipped"].sum()), "refunded": int(t["refunded"].sum()),
        "median_promise": float(t.loc[t["refunded"], "offset"].median()),
        "median_actual": float(t.loc[t["refunded"], "refund_days"].median()),
        "returns_with_contact": today_any,
        "ab_per_arm": ab_sample_size(today_any, today_any - MDE),
        "by_reason": by_reason,
    }
    s["cut"] = 1 - s["contacts_tracker"] / s["contacts_today"]
    out = {
        "summary": s,
        "keep": KEEP, "qs": QS, "default_q": DEFAULT_Q, "apology_credit": APOLOGY_CREDIT, "split": SPLIT.isoformat(),
        "promise": table.to_dict("records"),
        "repeat": rep.to_dict("records"),
        "examples": examples(t),
        # Test-week returns for the team view: [id, country, city, category, pay, picked, refund_days or -1,
        # no_show contacts, refund contacts, qc contacts, other contacts]
        "cells": [[x.return_id, x.country, x.city, x.category, x.payment_method, d(x.picked_up_date),
                   -1 if pd.isna(x.refund_days) else int(x.refund_days), int(x.c_pickup_no_show), int(x.c_where_is_refund),
                   int(x.c_qc_rejected), int(x.c_other)] for x in t.itertuples()],
    }
    (ROOT / "app" / "tracker.json").write_text(json.dumps(out, default=lambda v: v.item() if hasattr(v, "item") else str(v)))

    print(f"{len(r)} synthetic returns; promise set on {len(past)} (before {SPLIT}), tested on {n}")
    print(table.to_string(index=False))
    print(f"P{DEFAULT_Q} promise: {100 * s['on_time']:.1f}% of {s['refunded']} refunds land on or before the date; "
          f"{s['slipped']} slip and go to the escalation queue")
    print(f"median promised wait {s['median_promise']:.0f} days vs median actual {s['median_actual']:.0f} days")
    print("contacts per 1,000 returns today by reason: " + ", ".join(f"{k} {v:.0f}" for k, v in by_reason.items()))
    print(f"contacts per 1,000 returns: today {s['contacts_today']:.0f} -> with tracker {s['contacts_tracker']:.0f} "
          f"({100 * s['cut']:.0f}% fewer)")
    print(f"returns with at least one contact today: {100 * today_any:.1f}%; "
          f"A/B: {s['ab_per_arm']} returns per arm to see -{MDE:.0%} points")
    print("90-day repeat by experience: " + ", ".join(f"{x.exp} {100 * x.repeat_rate:.1f}% (n={x.returns})" for x in rep.itertuples()))
    return out


if __name__ == "__main__":
    main()
