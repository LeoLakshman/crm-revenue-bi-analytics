-- dbt Gold Mart: CRM Pipeline & Revenue KPIs
SELECT
    region,
    segment,
    COUNT(*) AS total_opportunities,
    SUM(CASE WHEN is_won = 1 THEN 1 ELSE 0 END) AS won_deals,
    SUM(CASE WHEN is_closed = 0 THEN 1 ELSE 0 END) AS open_deals,
    ROUND(SUM(CASE WHEN is_won = 1 THEN amount_usd ELSE 0 END), 2) AS closed_won_revenue,
    ROUND(SUM(CASE WHEN is_closed = 0 THEN amount_usd ELSE 0 END), 2) AS open_pipeline_usd,
    ROUND(
        100.0 * SUM(CASE WHEN is_won = 1 THEN 1 ELSE 0 END)
        / NULLIF(SUM(CASE WHEN is_closed = 1 THEN 1 ELSE 0 END), 0),
        1
    ) AS win_rate_pct,
    ROUND(AVG(sales_cycle_days), 1) AS avg_cycle_days
FROM {{ ref('stg_opportunities') }}
GROUP BY 1, 2
