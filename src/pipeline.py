"""End-to-end Salesforce CRM -> DuckDB -> Scikit-learn Scoring -> Excel Export pipeline."""

from __future__ import annotations

import json
from pathlib import Path
import pandas as pd

from src.excel_export import export_executive_workbook
from src.propensity_model import score_account_churn_risk, score_deal_win_propensity
from src.salesforce_generator import generate_salesforce_crm_data
from src.warehouse import build_crm_warehouse, query_pipeline_kpis, query_silver_opportunities

BASE_DIR = Path(__file__).resolve().parent.parent
ACCOUNTS_CSV = BASE_DIR / "data" / "raw" / "sf_accounts.csv"
OPPS_CSV = BASE_DIR / "data" / "raw" / "sf_opportunities.csv"
DB_PATH = BASE_DIR / "data" / "warehouse" / "crm_lakehouse.duckdb"
METRICS_PATH = BASE_DIR / "data" / "reports" / "crm_model_metrics.json"
OPEN_SCORED_CSV = BASE_DIR / "data" / "reports" / "open_pipeline_scored.csv"
CHURN_SCORED_CSV = BASE_DIR / "data" / "reports" / "account_churn_scored.csv"
EXCEL_PATH = BASE_DIR / "data" / "exports" / "executive_crm_report.xlsx"


def run_crm_pipeline(force_regenerate: bool = False) -> dict[str, object]:
    """Run Salesforce ingestion, DuckDB marts, win/churn ML scoring, and Excel export."""
    if force_regenerate or not ACCOUNTS_CSV.exists() or not OPPS_CSV.exists():
        accounts_df, opps_df = generate_salesforce_crm_data(
            accounts_csv=ACCOUNTS_CSV,
            opportunities_csv=OPPS_CSV,
        )
    else:
        accounts_df = pd.read_csv(ACCOUNTS_CSV)
        opps_df = pd.read_csv(OPPS_CSV)

    wh_counts = build_crm_warehouse(accounts_df, opps_df, DB_PATH)
    silver_opps = query_silver_opportunities(DB_PATH)
    pipeline_kpis = query_pipeline_kpis(DB_PATH)

    open_scored, win_auc = score_deal_win_propensity(silver_opps)
    churn_scored, churn_auc = score_account_churn_risk(accounts_df)

    OPEN_SCORED_CSV.parent.mkdir(parents=True, exist_ok=True)
    open_scored.to_csv(OPEN_SCORED_CSV, index=False)
    churn_scored.to_csv(CHURN_SCORED_CSV, index=False)

    export_executive_workbook(pipeline_kpis, open_scored, churn_scored, EXCEL_PATH)

    metrics = {
        "warehouse": wh_counts,
        "win_propensity_auc": win_auc,
        "churn_risk_auc": churn_auc,
        "open_deals_scored": len(open_scored),
        "high_churn_risk_accounts": int((churn_scored["risk_tier"] == "High").sum()),
    }
    METRICS_PATH.write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    return metrics


if __name__ == "__main__":
    print(json.dumps(run_crm_pipeline(force_regenerate=True), indent=2))
