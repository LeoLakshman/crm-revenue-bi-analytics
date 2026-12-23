-- SQL Server (SSMS / T-SQL) Executive CRM Revenue & Pipeline Mart
SELECT
    o.region,
    o.segment,
    COUNT(*) AS total_opportunities,
    SUM(CASE WHEN o.stage_name = 'Closed Won' THEN 1 ELSE 0 END) AS won_deals,
    SUM(CASE WHEN o.stage_name = 'Closed Won' THEN o.amount_usd ELSE 0 END) AS closed_won_revenue,
    SUM(CASE WHEN o.stage_name NOT IN ('Closed Won', 'Closed Lost') THEN o.amount_usd ELSE 0 END) AS open_pipeline_usd,
    CAST(
        100.0 * SUM(CASE WHEN o.stage_name = 'Closed Won' THEN 1 ELSE 0 END)
        / NULLIF(SUM(CASE WHEN o.stage_name IN ('Closed Won', 'Closed Lost') THEN 1 ELSE 0 END), 0)
        AS DECIMAL(5, 2)
    ) AS win_rate_pct,
    AVG(CAST(o.sales_cycle_days AS FLOAT)) AS avg_sales_cycle_days
FROM silver.stg_salesforce_opportunities o
INNER JOIN silver.stg_salesforce_accounts a
    ON o.account_id = a.account_id
GROUP BY o.region, o.segment
ORDER BY closed_won_revenue DESC;
