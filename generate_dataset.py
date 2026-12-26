"""Synthetic return journeys for noon (UAE and Saudi Arabia). Fixed seed, so it reproduces exactly.

SYNTHETIC: noon publishes no returns data. The shape follows public facts in RESEARCH.md and the phone
walk-through (research/teardown.md):
- noon's Return Policy (screen 20): up to one week for an item to reach noon, up to 2 business days to process,
  then 5 to 7 business days to credit a card, or the noon wallet for cash orders.
- Reviews: rider no-shows on collection, returns refused at quality check (opened or activated electronics),
  month-long refund waits (Trustpilot, Nov 2026).
Every rate below is my assumption, not a noon number.

Writes data/returns.csv (one row per return) and data/contacts.csv (one row per customer contact about a return).
"""
import csv
import random
from datetime import date, timedelta
from pathlib import Path

SEED = 42
DATA = Path(__file__).parent / "data"
START, WEEKS = date(2026, 6, 1), 12          # requests 1 Jun to 23 Aug 2026, so 90 days after each refund are observed
N_RETURNS = 6000

COUNTRIES = {"UAE": (0.6, "AED", ["Dubai", "Abu Dhabi", "Sharjah"], (1, 3)),     # share, currency, cities, transit days
             "KSA": (0.4, "SAR", ["Riyadh", "Jeddah", "Dammam"], (2, 6))}
# category: share, items with typical value, rider no-show rate, QC rejection rate
CATEGORIES = {
    "Electronics": (0.30, [("Wireless headphones", 349), ("Smartphone", 1899), ("Smartwatch", 799), ("Camera", 2299)], 0.06, 0.10),
    "Fashion": (0.30, [("Running shoes", 289), ("Abaya", 240), ("Denim jacket", 199)], 0.05, 0.03),
    "Home": (0.20, [("Office chair", 549), ("Bookshelf", 420), ("Air fryer", 329)], 0.15, 0.04),   # bulky: more no-shows
    "Beauty": (0.20, [("Face serum set", 159), ("Hair dryer", 279)], 0.05, 0.05),
}
# payment method: share, days from QC pass to money credited (calendar days)
PAYMENTS = {"card": (0.60, (6, 10)), "wallet": (0.25, (0, 1)), "instalments": (0.15, (4, 12))}
SLOTS = ["10:00-13:00", "13:00-16:00", "16:00-19:00"]
QC_BACKLOG = 0.10            # share of returns that wait in a QC backlog
CONTACT = {"no_show": 0.85, "qc_rejected": 0.75, "other": 0.04}
PATIENCE = (8, 14)           # days after pickup before a customer with no date starts asking where the refund is
REPEAT_BASE = 0.58           # 90-day repeat after a smooth return; each pain point lowers it (repeat_prob)


def pick(rng, table):
    return rng.choices(list(table), weights=[v[0] for v in table.values()])[0]


def repeat_prob(no_show, refund_contacts, rejected):
    return max(0.05, REPEAT_BASE - 0.12 * no_show - 0.06 * min(refund_contacts, 3) - 0.20 * rejected)


def generate(n: int = N_RETURNS) -> Path:
    rng = random.Random(SEED)
    DATA.mkdir(exist_ok=True)
    returns, contacts = [], []
    for i in range(n):
        rid = f"R-{10001 + i}"
        country = pick(rng, COUNTRIES)
        _, currency, cities, transit = COUNTRIES[country]
        cat = pick(rng, CATEGORIES)
        _, items, no_show_rate, reject_rate = CATEGORIES[cat]
        item, base = rng.choice(items)
        value = round(base * rng.uniform(0.85, 1.15))
        pay = pick(rng, PAYMENTS)
        requested = START + timedelta(days=rng.randrange(WEEKS * 7))
        scheduled = requested + timedelta(days=rng.choice([1, 1, 2]))
        no_show = int(rng.random() < no_show_rate)
        picked = scheduled + timedelta(days=rng.randint(1, 3) if no_show else 0)
        at_fc = picked + timedelta(days=rng.randint(*transit))
        qc = at_fc + timedelta(days=rng.randint(0, 2) + (rng.randint(3, 8) if rng.random() < QC_BACKLOG else 0))
        rejected = int(rng.random() < reject_rate)
        credited = None if rejected else qc + timedelta(days=rng.randint(*PAYMENTS[pay][1]))

        def contact(day, reason):
            contacts.append([f"C-{len(contacts) + 1:06d}", rid, day.isoformat(), reason])

        if no_show and rng.random() < CONTACT["no_show"]:
            for k in range(rng.choice([1, 1, 2])):
                contact(scheduled + timedelta(days=k), "pickup_no_show")
        refund_contacts = 0
        if credited:
            patience, wait = rng.randint(*PATIENCE), (credited - picked).days
            if wait > patience:   # no date to plan around: they ask once patience runs out, then every 4 days
                refund_contacts = min(4, 1 + (wait - patience) // 4)
                for k in range(refund_contacts):
                    contact(picked + timedelta(days=patience + 4 * k), "where_is_refund")
        if rejected and rng.random() < CONTACT["qc_rejected"]:
            for k in range(rng.choice([1, 2])):
                contact(qc + timedelta(days=1 + k), "qc_rejected")
        if rng.random() < CONTACT["other"]:
            contact(requested + timedelta(days=rng.randint(0, 3)), "other")

        closed = credited or qc
        if rng.random() < repeat_prob(no_show, refund_contacts, rejected):
            next_order = closed + timedelta(days=rng.randint(3, 90))
        else:
            next_order = closed + timedelta(days=rng.randint(91, 200)) if rng.random() < 0.5 else None
        returns.append([rid, f"U-{rng.randrange(1, 4500):05d}", country, rng.choice(cities), cat, item, value, currency,
                        pay, requested, scheduled, rng.choice(SLOTS), no_show, picked, at_fc, qc,
                        "rejected" if rejected else "passed", credited, value if not rejected else 0, next_order])

    with (DATA / "returns.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["return_id", "customer_id", "country", "city", "category", "item", "item_value", "currency",
                    "payment_method", "requested_date", "pickup_scheduled_date", "pickup_slot", "pickup_no_show",
                    "picked_up_date", "reached_fc_date", "qc_date", "qc_result", "refund_credited_date",
                    "refund_amount", "next_order_date"])
        w.writerows([[v.isoformat() if isinstance(v, date) else ("" if v is None else v) for v in r] for r in returns])
    with (DATA / "contacts.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["contact_id", "return_id", "contact_date", "reason"])
        w.writerows(contacts)
    return DATA / "returns.csv"


if __name__ == "__main__":
    print(f"wrote {generate()} and {DATA / 'contacts.csv'}")
