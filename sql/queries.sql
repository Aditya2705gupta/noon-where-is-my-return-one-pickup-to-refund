-- Every query starts with "-- name: <query_name>". helpers.py runs them by name.
-- Postgres (Neon). helpers.py sets the search_path to this project's schema, so use bare table names.
-- Synthetic data: returns.csv (one row per return) and contacts.csv (one row per contact about a return).

-- name: returns_by_country
-- Returns, rider no-shows, QC refusals, median days from pickup to money, and contacts per 1,000 returns.
SELECT r.country,
       COUNT(*) AS returns,
       ROUND(100.0 * AVG(r.pickup_no_show), 1) AS no_show_pct,
       ROUND(100.0 * AVG((r.qc_result = 'rejected')::int), 1) AS qc_rejected_pct,
       PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY r.refund_credited_date::date - r.picked_up_date::date) AS median_refund_days,
       ROUND(1000.0 * SUM(c.n) / COUNT(*)) AS contacts_per_1000
FROM returns r
LEFT JOIN (SELECT return_id, COUNT(*) AS n FROM contacts GROUP BY return_id) c USING (return_id)
GROUP BY r.country
ORDER BY r.country;

-- name: contacts_by_reason
-- Why customers contact noon about a return, per 1,000 returns. "where_is_refund" is the one a date answers.
SELECT reason,
       COUNT(*) AS contacts,
       ROUND(1000.0 * COUNT(*) / (SELECT COUNT(*) FROM returns)) AS per_1000_returns,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS share_pct
FROM contacts
GROUP BY reason
ORDER BY contacts DESC;

-- name: promise_table
-- The promise: days from pickup to money credited at P50/P75/P90/P95, per country and payment method,
-- from returns requested before 13 Jul 2026 (tracker.py rounds up to whole days).
SELECT country, payment_method,
       COUNT(*) AS n,
       PERCENTILE_CONT(0.50) WITHIN GROUP (ORDER BY refund_credited_date::date - picked_up_date::date) AS p50,
       PERCENTILE_CONT(0.75) WITHIN GROUP (ORDER BY refund_credited_date::date - picked_up_date::date) AS p75,
       PERCENTILE_CONT(0.90) WITHIN GROUP (ORDER BY refund_credited_date::date - picked_up_date::date) AS p90,
       PERCENTILE_CONT(0.95) WITHIN GROUP (ORDER BY refund_credited_date::date - picked_up_date::date) AS p95
FROM returns
WHERE requested_date::date < DATE '2026-07-13' AND refund_credited_date IS NOT NULL
GROUP BY country, payment_method
ORDER BY country, payment_method;

-- name: promise_check_p90
-- The P90 promise tested on later returns (from 13 Jul): share refunded on or before the promised day.
WITH promise AS (
  SELECT country, payment_method,
         CEIL(PERCENTILE_CONT(0.90) WITHIN GROUP (ORDER BY refund_credited_date::date - picked_up_date::date)) AS days
  FROM returns
  WHERE requested_date::date < DATE '2026-07-13' AND refund_credited_date IS NOT NULL
  GROUP BY country, payment_method
)
SELECT r.country, r.payment_method, p.days AS promised_days,
       COUNT(*) AS refunds,
       ROUND(100.0 * AVG((r.refund_credited_date::date - r.picked_up_date::date <= p.days)::int), 1) AS on_time_pct,
       SUM((r.refund_credited_date::date - r.picked_up_date::date > p.days)::int) AS escalated
FROM returns r
JOIN promise p USING (country, payment_method)
WHERE r.requested_date::date >= DATE '2026-07-13' AND r.refund_credited_date IS NOT NULL
GROUP BY r.country, r.payment_method, p.days
ORDER BY r.country, r.payment_method;

-- name: repeat_by_experience
-- 90-day repeat purchase after the return closed, by the worst thing that happened on the way.
WITH x AS (
  SELECT r.*,
         COALESCE(r.refund_credited_date, r.qc_date)::date AS closed,
         EXISTS (SELECT 1 FROM contacts c WHERE c.return_id = r.return_id AND c.reason = 'where_is_refund') AS chased
  FROM returns r
)
SELECT CASE WHEN qc_result = 'rejected' THEN 'Refused at quality check'
            WHEN pickup_no_show = 1 THEN 'Rider missed the pickup'
            WHEN chased THEN 'Chased the refund'
            ELSE 'Smooth return' END AS experience,
       COUNT(*) AS returns,
       ROUND(100.0 * AVG((next_order_date IS NOT NULL AND next_order_date::date - closed <= 90)::int), 1) AS repeat_90d_pct
FROM x
GROUP BY 1
ORDER BY repeat_90d_pct DESC;

-- name: weekly_contacts
-- Contacts per 1,000 returns by request week, with the change from the week before (LAG) and a running total.
WITH w AS (
  SELECT DATE_TRUNC('week', r.requested_date::date)::date AS week,
         COUNT(*) AS returns,
         COALESCE(SUM(c.n), 0) AS contacts
  FROM returns r
  LEFT JOIN (SELECT return_id, COUNT(*) AS n FROM contacts GROUP BY return_id) c USING (return_id)
  GROUP BY 1
)
SELECT week, returns, contacts,
       ROUND(1000.0 * contacts / returns) AS per_1000,
       ROUND(1000.0 * contacts / returns) - LAG(ROUND(1000.0 * contacts / returns)) OVER (ORDER BY week) AS change_vs_last_week,
       SUM(contacts) OVER (ORDER BY week) AS running_contacts
FROM w
ORDER BY week;
