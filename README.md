# Salesforce CRM & Multi-Cloud Revenue Intelligence Hub

[![Live BI Dashboard](https://img.shields.io/badge/Live%20BI%20Dashboard-Render-00b894?style=for-the-badge&logo=streamlit&logoColor=white)](https://crm-revenue-bi-dashboard.onrender.com)
[![Live API Docs](https://img.shields.io/badge/Live%20Swagger%20API-Render-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://crm-revenue-bi-api.onrender.com/docs)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Scikit-learn + R](https://img.shields.io/badge/Analytics-Scikit--learn%20%2B%20R-276DC3?style=for-the-badge&logo=r&logoColor=white)](https://www.r-project.org/)
[![SQL / SSMS / dbt](https://img.shields.io/badge/SQL-SSMS%20%2B%20dbt%20%2B%20DuckDB-CC2927?style=for-the-badge)](https://www.getdbt.com/)

> **Public Live Demos (Render):**
> - **Interactive Revenue & CRM BI Dashboard (Streamlit + Plotly):** [https://crm-revenue-bi-dashboard.onrender.com](https://crm-revenue-bi-dashboard.onrender.com)
> - **CRM Propensity & Export REST API (FastAPI Swagger):** [https://crm-revenue-bi-api.onrender.com/docs](https://crm-revenue-bi-api.onrender.com/docs)
> - **API Health Check:** [https://crm-revenue-bi-api.onrender.com/health](https://crm-revenue-bi-api.onrender.com/health)
>
> *(Note: Hosted on Render free tier — first request after inactivity may take ~30–45s to wake up.)*

---

## Overview

A **Salesforce CRM & Multi-Cloud Revenue Intelligence Hub** designed for Revenue Operations (RevOps), Finance, and Customer Success teams. It unifies:

1. **Salesforce CRM Data Model** (`Accounts` + `Opportunities` across Enterprise, Mid-Market, and SMB segments)
2. **SQL Server (SSMS T-SQL), dbt & DuckDB Lakehouse** (`Bronze → Silver → Gold` pipeline KPIs & funnel marts)
3. **Python (`Scikit-learn`) & R Statistical Modeling** (Logistic Regression deal win-propensity scoring + Random Forest account churn risk classification + R GLM cohort analysis)
4. **Executive Excel (`.xlsx`) Reporting** (automated multi-sheet `openpyxl` workbook download)
5. **Interactive Power BI / Looker-Style Dashboard & FastAPI Service**

---

## Architecture

```text
Salesforce CRM Objects (120 Accounts · 420 Opportunities)
        │
        ▼
Medallion SQL Warehouse (src/warehouse.py · sql/ssms_tsql_marts.sql · dbt_project/)
  ├─ bronze.sf_accounts & bronze.sf_opportunities
  ├─ silver.stg_opportunities (joined with ARR, NPS, usage score, support tickets)
  └─ gold.mart_pipeline_kpis  (win rate, open pipeline, closed-won revenue, sales cycle)
        │
        ▼
ML & Statistical Scoring (src/propensity_model.py · r_analytics/cohort_retention_model.R)
  ├─ Win-Propensity Logistic Regression (ROC-AUC 0.817) → Weighted Open Pipeline
  └─ Account Churn Risk Random Forest     (ROC-AUC 0.661) → Low / Medium / High Risk Tiers
        │
        ├──▶ Multi-Sheet Excel Export (src/excel_export.py → executive_crm_report.xlsx)
        ├──▶ FastAPI REST API (src/api.py)  ──▶ https://crm-revenue-bi-api.onrender.com/docs
        └──▶ Interactive BI Hub (app.py)    ──▶ https://crm-revenue-bi-dashboard.onrender.com
```

---

## Skill Coverage

| Skill Domain | Implementation in This Repository |
|---|---|
| **CRM & Business Productivity** | `src/salesforce_generator.py` (**Salesforce** Accounts/Opportunities) + `src/excel_export.py` (**Excel** `.xlsx` executive workbook) |
| **SQL, SSMS & dbt** | `sql/ssms_tsql_marts.sql` (**SSMS T-SQL**), `dbt_project/models/mart_crm_pipeline_kpis.sql` (**dbt**), `src/warehouse.py` (**DuckDB**) |
| **Python & R Modeling** | `src/propensity_model.py` (**Scikit-learn** Logistic Regression & Random Forest) + `r_analytics/cohort_retention_model.R` (**R** `dplyr` + `glm`) |
| **BI & API Serving** | `app.py` (**Power BI / Looker-style** Streamlit + Plotly BI) & `src/api.py` (**FastAPI** REST API) |

---

## REST API Endpoints

Base URL: `https://crm-revenue-bi-api.onrender.com`

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/health` | Service health check |
| `GET` | `/metrics` | Model ROC-AUC scores & summary counts |
| `GET` | `/pipeline-kpis` | Regional & segment Salesforce pipeline KPIs |
| `GET` | `/open-pipeline` | Open opportunities ranked by ML-weighted pipeline value |
| `GET` | `/churn-risk` | Accounts ranked by churn probability & risk tier |
| `GET` | `/export/excel` | Download multi-sheet `executive_crm_report.xlsx` |

---

## Local Quickstart

```bash
git clone https://github.com/LeoLakshman/crm-revenue-bi-analytics.git
cd crm-revenue-bi-analytics

python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python -m src.pipeline
pytest -v
uvicorn src.api:app --reload --port 8000
streamlit run app.py
```

<!-- repo-gardener:start -->
---

<sub>Automated hygiene check by **repo-gardener** · Last verified: 2026-12-23 14:21 UTC · Markdown docs audited: 1 · Checks passed: 5/5</sub>
<!-- repo-gardener:end -->
