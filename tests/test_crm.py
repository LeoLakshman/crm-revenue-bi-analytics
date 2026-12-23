"""Tests for Salesforce CRM warehouse, propensity/churn ML, Excel export, and FastAPI."""

from fastapi.testclient import TestClient
from src.api import app
from src.pipeline import run_crm_pipeline


def test_crm_pipeline_and_excel_export(tmp_path):
    metrics = run_crm_pipeline(force_regenerate=True)
    assert metrics["warehouse"]["accounts"] == 120
    assert metrics["warehouse"]["opportunities"] == 420
    assert metrics["win_propensity_auc"] > 0.5
    assert metrics["churn_risk_auc"] > 0.5


def test_crm_api_endpoints():
    with TestClient(app) as client:
        assert client.get("/health").status_code == 200
        assert client.get("/metrics").status_code == 200
        assert client.get("/pipeline-kpis").json()["count"] > 0
        assert client.get("/open-pipeline").json()["count"] > 0
        assert client.get("/churn-risk").json()["count"] > 0
        xl = client.get("/export/excel")
        assert xl.status_code == 200
        assert len(xl.content) > 1000
