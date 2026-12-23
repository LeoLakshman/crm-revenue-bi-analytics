"""DuckDB Medallion Warehouse for Salesforce CRM & Revenue Analytics."""

from __future__ import annotations

from pathlib import Path
import duckdb
import pandas as pd


def build_crm_warehouse(
    accounts_df: pd.DataFrame,
    opportunities_df: pd.DataFrame,
    db_path: Path | str,
) -> dict[str, int]:
    """Materialize Bronze, Silver, and Gold CRM revenue marts in DuckDB."""
    db_file = Path(db_path)
    db_file.parent.mkdir(parents=True, exist_ok=True)

    con = duckdb.connect(str(db_file))
    try:
        con.execute("CREATE SCHEMA IF NOT EXISTS bronze;")
        con.execute("CREATE SCHEMA IF NOT EXISTS silver;")
        con.execute("CREATE SCHEMA IF NOT EXISTS gold;")

        con.register("acc_in", accounts_df)
        con.register("opp_in", opportunities_df)

        con.execute("CREATE OR REPLACE TABLE bronze.sf_accounts AS SELECT * FROM acc_in;")
        con.execute("CREATE OR REPLACE TABLE bronze.sf_opportunities AS SELECT * FROM opp_in;")

        con.execute(
            """
            CREATE OR REPLACE TABLE silver.stg_opportunities AS
            SELECT
                o.*,
                a.annual_revenue_usd,
                a.nps_score,
                a.support_tickets_90d,
                a.product_usage_score,
                a.tenure_months,
                a.is_churned,
                DATE_TRUNC('month', CAST(o.close_date AS DATE)) AS close_month
            FROM bronze.sf_opportunities o
            LEFT JOIN bronze.sf_accounts a ON o.account_id = a.account_id;
            """
        )

        con.execute(
            """
            CREATE OR REPLACE TABLE gold.mart_pipeline_kpis AS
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
            FROM silver.stg_opportunities
            GROUP BY 1, 2
            ORDER BY closed_won_revenue DESC;
            """
        )

        acc_cnt = con.execute("SELECT COUNT(*) FROM bronze.sf_accounts;").fetchone()[0]
        opp_cnt = con.execute("SELECT COUNT(*) FROM bronze.sf_opportunities;").fetchone()[0]
        return {"accounts": int(acc_cnt), "opportunities": int(opp_cnt)}
    finally:
        con.close()


def query_pipeline_kpis(db_path: Path | str) -> pd.DataFrame:
    con = duckdb.connect(str(db_path), read_only=True)
    try:
        return con.execute("SELECT * FROM gold.mart_pipeline_kpis;").fetchdf()
    finally:
        con.close()


def query_silver_opportunities(db_path: Path | str, region: str | None = None) -> pd.DataFrame:
    con = duckdb.connect(str(db_path), read_only=True)
    try:
        if region and region != "All":
            return con.execute(
                "SELECT * FROM silver.stg_opportunities WHERE region = ?;",
                [region],
            ).fetchdf()
        return con.execute("SELECT * FROM silver.stg_opportunities;").fetchdf()
    finally:
        con.close()
