"""FastAPI REST API for Salesforce CRM Revenue Intelligence & Propensity Scoring."""

from __future__ import annotations

import json
from contextlib import asynccontextmanager
import pandas as pd
from fastapi import FastAPI, Query
from fastapi.responses import FileResponse

from src.pipeline import (
    CHURN_SCORED_CSV,
    DB_PATH,
    EXCEL_PATH,
    METRICS_PATH,
    OPEN_SCORED_CSV,
    run_crm_pipeline,
)
from src.warehouse import query_pipeline_kpis


def _ensure_artifacts() -> None:
    if not DB_PATH.exists() or not METRICS_PATH.exists() or not EXCEL_PATH.exists():
        run_crm_pipeline(force_regenerate=False)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    _ensure_artifacts()
    yield


app = FastAPI(
    title="CRM Revenue Intelligence & Propensity API",
    version="1.0.0",
    description="Salesforce CRM pipeline KPIs, win-propensity scoring, account churn risk, and Excel export API.",
    lifespan=lifespan,
)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "crm-revenue-bi-api"}


@app.get("/metrics")
def get_metrics() -> dict[str, object]:
    _ensure_artifacts()
    return json.loads(METRICS_PATH.read_text(encoding="utf-8"))


@app.get("/pipeline-kpis")
def get_pipeline_kpis() -> dict[str, object]:
    _ensure_artifacts()
    df = query_pipeline_kpis(DB_PATH)
    return {"count": len(df), "kpis": df.to_dict(orient="records")}


@app.get("/open-pipeline")
def get_open_pipeline(region: str = Query(default="All")) -> dict[str, object]:
    _ensure_artifacts()
    df = pd.read_csv(OPEN_SCORED_CSV)
    if region != "All":
        df = df[df["region"] == region]
    return {"count": len(df), "deals": df.head(50).to_dict(orient="records")}


@app.get("/churn-risk")
def get_churn_risk(risk_tier: str = Query(default="All")) -> dict[str, object]:
    _ensure_artifacts()
    df = pd.read_csv(CHURN_SCORED_CSV)
    if risk_tier != "All":
        df = df[df["risk_tier"] == risk_tier]
    return {"count": len(df), "accounts": df.head(50).to_dict(orient="records")}


@app.get("/export/excel")
def download_excel():
    _ensure_artifacts()
    return FileResponse(
        path=str(EXCEL_PATH),
        filename="executive_crm_report.xlsx",
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
