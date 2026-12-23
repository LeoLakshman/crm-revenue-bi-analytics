# Salesforce CRM & Multi-Cloud Revenue Intelligence Hub

[![Python 3.11+](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Scikit-learn + R](https://img.shields.io/badge/Analytics-Scikit--learn%20%2B%20R-276DC3?style=for-the-badge&logo=r&logoColor=white)](https://www.r-project.org/)
[![SQL / SSMS / dbt](https://img.shields.io/badge/SQL-SSMS%20%2B%20dbt%20%2B%20DuckDB-CC2927?style=for-the-badge)](https://www.getdbt.com/)
[![FastAPI + Streamlit](https://img.shields.io/badge/BI-Power%20BI%20Style%20%2B%20Excel-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)

A **Salesforce CRM & Revenue Intelligence Hub** combining **Salesforce Accounts & Opportunities modeling**, **SQL Server (SSMS T-SQL) & dbt transformation marts**, **Scikit-learn & R win-propensity and churn-risk scoring**, **multi-sheet Excel (`.xlsx`) executive reporting**, a **FastAPI REST API**, and a **Power BI / Looker-style interactive dashboard**.

---

## Local Quickstart

```bash
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python -m src.pipeline
pytest -v
uvicorn src.api:app --reload --port 8000
streamlit run app.py
```
