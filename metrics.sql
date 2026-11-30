WITH observed AS (
    SELECT *,
           datetime(opened_at, '+' || target_hours || ' hours') AS deadline,
           CASE WHEN resolved_at IS NOT NULL AND resolved_at <= :cutoff THEN 1 ELSE 0 END AS closed
    FROM tickets
    WHERE opened_at <= :cutoff
), classified AS (
    SELECT *,
           CASE WHEN deadline <= :cutoff THEN 1 ELSE 0 END AS eligible,
           CASE WHEN deadline <= :cutoff AND (closed = 0 OR resolved_at > deadline)
                THEN 1 ELSE 0 END AS breach,
           CASE WHEN closed = 1 AND resolved_at > deadline THEN 1 ELSE 0 END AS late_closed
    FROM observed
)
SELECT channel, COUNT(*) AS opened, SUM(closed) AS closed, SUM(eligible) AS eligible,
       SUM(breach) AS breaches, SUM(late_closed) AS late_closed,
       SUM(CASE WHEN closed = 0 THEN 1 ELSE 0 END) AS backlog,
       ROUND(100.0 * SUM(breach) / NULLIF(SUM(eligible), 0), 2) AS eligible_breach_pct,
       ROUND(100.0 * SUM(late_closed) / NULLIF(SUM(closed), 0), 2) AS resolved_only_breach_pct
FROM classified
GROUP BY channel
ORDER BY channel;
