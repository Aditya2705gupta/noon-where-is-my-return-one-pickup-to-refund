# Tell noon customers when their refund will land, and fix it before they ask

An independent project on **noon**, built with public information by Aditya Gupta, B.Tech, NSUT.
It is not affiliated with or endorsed by noon.

**Live prototype:** https://noon-where-is-my-return-one-pickup.vercel.app  ·  **Deck:** [report/report.pdf](report/report.pdf)

> Synthetic data: 6,000 return journeys in the UAE and Saudi Arabia, June to August 2026, generated to a fixed
> seed. Stage times follow noon's own Return Policy; every rate is my assumption. Findings are illustrative, not
> noon's real numbers.

## Problem

noon promises delivery to the minute ("GET IN 1 HR 22 MINS") or to a date ("Get it by 28 Dec"). After a return,
it promises nothing. The Return Policy gives three clauses to add up: "up to one week" for the item to reach noon,
"up to two (2) business days" to process it, and "five (5) to seven (7) business days" to credit a card. The refund
status says only Approved or Declined. If nothing changes "after the processing time for your payment method",
the customer should contact noon, or their bank (phone walk-through, `research/teardown.md`, screens 19 and 20).

Returns and refunds are a repeated theme in recent reviews, next to weak support
([Chrome-Stats reviews](https://chrome-stats.com/d/com.noon.buyerapp/reviews),
[Trustpilot](https://uk.trustpilot.com/review/noon.com)). noon holds an estimated 11% of UAE retail e-commerce
against Amazon's 24% (Euromonitor estimate via
[Digital Marketing Observer, Nov 2026](https://www.digitalmarketingobserver.com/2026/11/the-sovereign-fund-vs-the-everything-store-inside-the-gulfs-unfinished-e-commerce-war/)),
so a bad return is a reason to buy elsewhere next time.

## The customer

A buyer in Abu Dhabi with a defective office chair. They have paid, asked for a return, and packed the chair.

1. The app says the return is approved and gives a pickup day.
2. They wait in all day. The rider doesn't come. Nothing in the app says so or offers a new slot.
3. Once the chair is collected, the status says "Approved" for days. "Track refund" leads to policy text: a
   week, plus two business days, plus five to seven business days.
4. Two weeks later there is still no money and no way to tell whether that is late. The help article's contact
   button opens a blank panel (screen 25).

> "I am now left with a defective product, an endless return process and an entire day of my life wasted
> waiting for a collection that apparently never even happened"
> ([Trustpilot, 29 Nov 2026](https://uk.trustpilot.com/review/noon.com))

> "Please avoid buying phone through NOON… wasn't genuine product when i placed request to return Noon rejected
> the request" ([Trustpilot, 30 Nov 2026](https://uk.trustpilot.com/review/noon.com))

The worry comes from not knowing what happens next. A slow refund with a date the customer can plan around is
easier to live with than a fast one they can't see.

## Findings

All from the synthetic sample. The promise is set on the first 3,024 returns (before 13 Jul 2026) and tested on
the next 2,976.

1. **835 contacts per 1,000 returns, and 647 of them ask "where is my refund"** (77% of all return contacts).
   51.6% of returns lead to at least one contact. Saudi returns draw 1,052 per 1,000 and UAE returns 699, because
   transit takes longer.
2. **Refund time depends on the payment method more than anything else.** From pickup to money, the 90th
   percentile is 14 days for a UAE card, 17 for a Saudi card, and 8 to 9 days for the noon wallet.
3. **A promise at that 90th percentile holds for 91.5% of later refunds** (2,575 of 2,815). The other 240 slip and
   would open a case by themselves. The median promised wait is 14 days, against an actual median of 11.
4. **With the tracker, contacts fall from 835 to 249 per 1,000 returns**, if a date answers 90% of "where is my
   refund" contacts while it holds and half after it slips, and self-rebooking answers 65% of no-show contacts.
   Those rates are my assumptions; the A/B test measures them.
5. **Customers who had to chase a refund bought again within 90 days less often**: 48.6% against 59.7% after a
   smooth return, 44.0% after a missed pickup and 35.6% after a refusal at quality check. In synthetic data this
   gap is an input, not a discovery: it shows what to measure, not how big it is.

## Recommendations

1. **Show one dated promise on every return: pickup window, refund amount, "by" date, reference.** Owner: the
   returns and logistics product team. Expected impact: return contacts from 835 towards 249 per 1,000 in this
   sample. Test: A/B by customer, 1,569 returns per arm, at least 2 weeks.
2. **Set the date at P90 of the last 6 weeks, by country and payment method, and re-set it weekly.** Owner:
   returns analytics, using the `promise_table` query. Expected impact: about 90% of refunds land by the date.
   Test: shadow mode first, computing dates without showing them.
3. **Open a case automatically the day after a date slips, and hand the history to the agent.** Owner:
   Marketplace CX. Expected impact: 240 escalations in 6 sample weeks at P90, against 1,279 at P50. Test: guardrail
   on escalations per agent per day in the same A/B.
4. **Rebook a missed pickup for the next day in the same slot, with an apology credit.** Owner: last-mile ops with
   the returns team. Test: part of the same A/B; watch no-show contacts.

## Product thinking

- **Why this first:** returns and refunds are the loudest complaint theme, and the stage dates already exist
  inside noon. This is a rule and a screen, not new logistics.
- **Success metric:** return contacts per 1,000 returns. Second: bought again within 90 days after a return.
- **Guardrails:** refunds by the promised date stay at 90% or more; escalations per agent per day; median
  promised wait.
- **Smallest version worth shipping:** UAE card refunds only, P90 date, no self-rebooking, escalation as a
  daily list for the CX team.
- **Trade-off:** a later date that holds beats an earlier one that slips. P90 adds 3 days to the median wait but
  keeps 91.5% of promises and a queue people can work; P50 breaks nearly half of them.
- **A/B plan:** randomise by customer, tracker vs today's screen. Ship if returns needing a contact drop by 5
  points or more and on-time stays at 90%+. Read the UAE and Saudi Arabia separately.
- **What to test next:** showing the electronics "sealed box" rule on the product page, where today it says
  "unused" (screens 16 and 32), to cut refusals at quality check.

## SQL queries

| Query | Purpose | Rows |
|---|---|---|
| `returns_by_country` | Returns, no-show %, QC refusal %, median refund days and contacts per 1,000 by country | 2 |
| `contacts_by_reason` | Contacts per 1,000 returns and share by reason (window `SUM OVER`) | 4 |
| `promise_table` | Days from pickup to money at P50/P75/P90/P95 per country and payment method (`PERCENTILE_CONT`) | 6 |
| `promise_check_p90` | The P90 promise tested on later returns: on-time % and escalations (CTE) | 6 |
| `repeat_by_experience` | Bought again within 90 days, by the worst thing on the return (`EXISTS`, `CASE`) | 4 |
| `weekly_contacts` | Contacts per 1,000 by request week, change vs last week and running total (`LAG`, running `SUM`) | 12 |

`tracker.py` sets the promise, tests it and sizes the contacts in pandas. A test checks it gives the same
promise table, escalation count and repeat rates as the SQL.

## Walkthrough

1. Open the prototype. The flowchart at the top shows today's path and the fix. "Customer view" and "With
   tracker" are on. "Guide me" walks through the steps below.
2. The phone shows return R-10002, wireless headphones in Sharjah: "Pickup Sun 26 Jul, 10:00–13:00" and
   "AED 376 to your card by Sun 9 Aug". Tap "Reschedule pickup" and pick a slot: the refund date moves with it.
3. Open "Rider missed": the rider missed an office chair pickup in Abu Dhabi; the app rebooked the next day and
   added AED 10 to the wallet.
4. Open "Overdue": a camera refund promised for Tue 4 Aug has not landed. A case opened by itself. "Talk to a
   person" shows the history the specialist starts with.
5. Switch "App version" to "Today's app": "Approved", "Track refund" shows the policy clauses, and "Contact us"
   opens a blank panel, as in the walk-through.
6. Flip the switch to "noon team view". Change the promise percentile (P50, P75, P90, P95): the on-time share,
   median promised wait, contacts per 1,000, the bars by reason, the promise table and the escalation queue all
   recompute. Search the queue by return or city, or filter by country. "Check the numbers" links each number to
   its SQL lines and CSV.

## Tested with

The three scenarios from PLAN.md, each a small hand-made dataset unlike the main data (`tests/test_project.py`):

| Scenario | Expected | Result |
|---|---|---|
| Refund credited exactly on the promised day, and one a day later | first on time with 10% of its contacts kept; second slipped by 1 day with 50% kept | passed |
| Rider misses a 7 Aug pickup, rebooked for 8 Aug | refund date moves from 21 to 22 Aug, AED 10 credit | passed |
| A payment method with 5 past refunds next to one with 40 | thin segment uses the country's P90, the other its own | passed |

Also tested: the data reproduces from the seed, every query returns rows on Neon, SQL and pandas agree, the
tracker never adds contacts, the P90 promise holds for 85% to 97% of new refunds, and the A/B formula gives the
textbook 686 per arm for 10% to 15%.

## How I used AI and how I checked it

Claude (an AI assistant) drafted the data generator, the SQL, `tracker.py`, the prototype and the deck from
RESEARCH.md and the phone walk-through. I checked the promise table by hand against the SQL output, made SQL and
pandas agree through a test, and wrote three hand-made scenarios with known answers. One correction: the first
draft counted no-show contacts from a column that shares its name with the `pickup_no_show` flag in
`returns.csv`. I caught it before the first run, renamed the contact counts (`c_*`) and added the agreement test.

## Decisions

- **Product track, synthetic data.** noon publishes no returns data. Stage times follow the Return Policy
  (screen 20): 1 to 3 days transit in the UAE and 2 to 6 in Saudi Arabia, 0 to 2 days at quality check with a 10%
  backlog, 6 to 10 calendar days to credit a card, 0 to 1 for the wallet. All rates are at the top of
  `generate_dataset.py` and `tracker.py`.
- **Calendar days, not business days.** Simpler, and the promise is a percentile of observed days anyway.
- **The promise is anchored to the actual pickup.** A missed pickup re-dates it and adds a credit; that is
  counted under no-shows, not as a slipped promise.
- **Keep rates are the main assumption.** 10% of "where is my refund" contacts while the date holds, 50% after
  it slips, 35% of no-show contacts, 80% of QC refusal contacts, 100% of others. The team view shows how the
  promise percentile moves the result; the A/B test is the only way to know the rates.
- **AED 10 apology credit** (SAR in Saudi Arabia) is my choice, not a noon policy.
- **Repeat purchase is context, not a forecast.** The tracker's effect on it is left for the test.
- **No AI in the first version.** A rule (percentile of past refunds) is enough and easy for ops to audit. The
  guided explainer from the idea is listed as a next step.
- **Font:** noon's web font could not be checked without web access. The app's type is a round geometric
  sans, so the page keeps Figtree from the design master. Accent is noon's blue "Add to cart" colour; noon yellow
  appears only behind the logo in the phone's app bar.
- **Phone frame:** the fix is a screen in noon's mobile app, where the walk-through happened.
- **Logo** checked against the Wikimedia file named in `app/logo-source.txt` and shown only in the phone mock.
- **Tableau left out.** It belongs to the data track; the team view and SQL cover the same views.

## Limitations

- Synthetic data: 835, 249 and 91.5% show the method, not noon's numbers. Contact behaviour (patience of 8 to 14
  days, one more contact every 4 days) is a guess.
- The cut in contacts rests on assumed keep rates. Only the A/B test can measure them.
- The phone walk-through was logged out (phone login was not available for a +91 number), so the order-level
  return and "Track Refund" screens could not be captured. The "Today's app" screen in the prototype is my
  reconstruction from the help article and the FAQ (screens 19, 23).
- The promise ignores public holidays, sale peaks and warehouse backlogs that build up over weeks; re-setting
  it weekly is the mitigation.
- QC refusals are only counted, not fixed. They need a policy change, not a tracker.

## Reproduce

Needs a Postgres connection string in `.env` as `DATABASE_URL` (a free Neon database works).

```bash
pip install -r requirements.txt
python generate_dataset.py      # writes data/*.csv (fixed seed)
python helpers.py               # loads the CSVs into Postgres and runs every query in sql/queries.sql
python tracker.py               # promise table, test, sizing and A/B size; writes app/tracker.json
python -m pytest -q
```
