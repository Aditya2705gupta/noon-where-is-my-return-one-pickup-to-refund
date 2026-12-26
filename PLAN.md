# Plan: Where is my return

## Who uses it at noon
- **Customer:** a UAE or Saudi buyer sending back a defective item. Today the app gives them a status that only
  says Approved or Declined and a refund time they have to add up from three clauses (teardown, screens 19 and 20).
- **noon team:** the returns and logistics product team and Marketplace CX (the India-based teams in RESEARCH.md).
  They own the promise rule and the escalation queue.

## The one question
If every return showed one dated promise (pickup window, then "refund by <date>") and escalated itself when the
date slipped, how many "where is my return" contacts per 1,000 returns would go away, and how conservative
must the date be?

## Data model (synthetic, fixed seed, labelled synthetic)
- `returns.csv`: one row per return, requested 1 Jun to 23 Aug 2026. Country (UAE, KSA), city, category, item,
  value, currency, payment method (card, noon wallet for cash orders, instalments), scheduled pickup date and
  slot, rider no-show flag, picked-up date, reached-warehouse date, QC date and result, refund credited date,
  next order date (for the 90-day repeat).
- `contacts.csv`: one row per customer contact about a return, with a reason: `pickup_no_show`,
  `where_is_refund`, `qc_rejected`, `other`.
- Stage times follow the Return Policy (screen 20): up to a week to reach noon, up to 2 business days to
  process, 5 to 7 business days to credit a card. Rates (no-shows, QC backlog, patience) are my assumptions,
  kept at the top of `generate_dataset.py`.

## Analysis
- **SQL** (`sql/queries.sql`, Postgres): returns and contacts by country; contacts per 1,000 by reason; refund
  wait percentiles by country and payment method (the promise table, `percentile_cont`); P90 promise checked
  on later returns; 90-day repeat by return experience; weekly contacts with `LAG`.
- **Python** (`tracker.py`): sets the promise from the first 6 weeks (percentile of days from pickup to refund,
  by country and payment method, falling back to the country when a segment has under 30 returns), tests it on
  the last 6 weeks, and estimates contacts with the tracker from today's contacts by reason with stated keep
  rates. Writes `app/tracker.json`. A test checks pandas and SQL agree on the promise table.

## Prototype screen
One page. Stage with the headline number and a Today/Fix flowchart. Customer view: the noon app in a phone
(a phone frame is right here: the fix is a screen in noon's mobile app), with "Today's app" vs "With tracker"
and five real returns from the sample in five states (pickup scheduled, rider missed, at quality check,
refunded, overdue). "Reschedule pickup" re-dates the promise; "Talk to a person" on the overdue one hands over
the history. Team view: the promise percentile (P50/P75/P90/P95) recomputes on-time share, promised wait,
contacts per 1,000 and the escalation queue; "Check the numbers" links SQL lines and CSVs.

## Three test scenarios (hand-made, unlike the main data)
1. A refund credited exactly on the promised day counts as on time; one day later is a slip and goes to the
   escalation queue.
2. A rider no-show rebooks the pickup for the next day, moves the refund date by the same gap, and adds the
   apology credit.
3. A segment with fewer than 30 past returns uses its country's percentile instead of its own.

## Headline number
Contacts per 1,000 returns, today vs with the tracker at a P90 promise (from `tracker.py`). Secondary: 90-day
repeat rate for returns that needed a contact vs those that didn't (context, not a forecast).
