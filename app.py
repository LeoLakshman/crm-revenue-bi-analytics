"""Power BI / Looker-style Salesforce CRM & Revenue Intelligence Dashboard."""

from __future__ import annotations

import json
import pandas as pd
import plotly.express as px
import streamlit as st

from src.pipeline import (
    CHURN_SCORED_CSV,
    DB_PATH,
    EXCEL_PATH,
    METRICS_PATH,
    OPEN_SCORED_CSV,
    run_crm_pipeline,
)
from src.warehouse import query_pipeline_kpis, query_silver_opportunities

st.set_page_config(
    page_title="Salesforce CRM & Revenue Intelligence Hub",
    page_icon="📊",
    layout="wide",
)


@st.cache_resource
def bootstrap_crm() -> None:
    if not DB_PATH.exists() or not METRICS_PATH.exists() or not EXCEL_PATH.exists():
        run_crm_pipeline(force_regenerate=False)


bootstrap_crm()

st.title("Salesforce CRM & Multi-Cloud Revenue Intelligence Hub")
st.caption(
    "Salesforce Data Model · SQL / SSMS & dbt Marts · Scikit-learn & R Propensity/Churn Modeling · "
    "Excel Executive Export · Power BI / Looker-Style Analytics"
)

kpis_df = query_pipeline_kpis(DB_PATH)
silver_df = query_silver_opportunities(DB_PATH)
open_scored = pd.read_csv(OPEN_SCORED_CSV)
churn_scored = pd.read_csv(CHURN_SCORED_CSV)
metrics = json.loads(METRICS_PATH.read_text(encoding="utf-8"))

closed_won_rev = float(kpis_df["closed_won_revenue"].sum())
open_pipe = float(kpis_df["open_pipeline_usd"].sum())
weighted_pipe = float(open_scored["weighted_pipeline_usd"].sum()) if not open_scored.empty else 0.0
high_risk_cnt = int(metrics["high_churn_risk_accounts"])

c1, c2, c3, c4 = st.columns(4)
c1.metric("Closed-Won Revenue", f"${closed_won_rev:,.0f}")
c2.metric("Open Pipeline (Unweighted)", f"${open_pipe:,.0f}")
c3.metric("ML-Weighted Pipeline", f"${weighted_pipe:,.0f}")
c4.metric("High Churn-Risk Accounts", f"{high_risk_cnt}")

with open(EXCEL_PATH, "rb") as xl_fh:
    st.download_button(
        label="Download Executive Excel Workbook (.xlsx)",
        data=xl_fh.read(),
        file_name="executive_crm_report.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )

tab1, tab2, tab3 = st.tabs(
    [
        "Executive Pipeline & Revenue BI",
        "Deal Win-Propensity Scoring",
        "Account Churn Risk & Cohorts",
    ]
)

with tab1:
    left, right = st.columns(2)
    with left:
        fig_reg = px.bar(
            kpis_df,
            x="region",
            y="closed_won_revenue",
            color="segment",
            barmode="group",
            title="Closed-Won Revenue by Region & Segment",
        )
        fig_reg.update_layout(height=360)
        st.plotly_chart(fig_reg, use_container_width=True)

    with right:
        stage_df = silver_df.groupby("stage_name", as_index=False)["amount_usd"].sum()
        fig_stage = px.funnel(
            stage_df,
            x="amount_usd",
            y="stage_name",
            title="Salesforce Pipeline Funnel ($ USD)",
        )
        fig_stage.update_layout(height=360)
        st.plotly_chart(fig_stage, use_container_width=True)

    st.subheader("Regional & Segment Pipeline Mart (`gold.mart_pipeline_kpis`)")
    st.dataframe(kpis_df, use_container_width=True, hide_index=True)

with tab2:
    st.metric("Win-Propensity Logistic Regression ROC-AUC", f"{metrics['win_propensity_auc']}")
    regions = ["All"] + sorted(open_scored["region"].unique().tolist())
    sel_reg = st.selectbox("Filter Open Deals by Region", regions, index=0)
    view_open = open_scored if sel_reg == "All" else open_scored[open_scored["region"] == sel_reg]

    fig_prob = px.scatter(
        view_open,
        x="meetings_held",
        y="win_probability",
        size="amount_usd",
        color="segment",
        hover_name="opportunity_id",
        hover_data=["account_name", "stage_name", "weighted_pipeline_usd"],
        title="Open Deal Win Probability vs. Stakeholder Engagement",
    )
    fig_prob.update_layout(height=380)
    st.plotly_chart(fig_prob, use_container_width=True)

    st.dataframe(
        view_open[
            [
                "opportunity_id",
                "account_name",
                "region",
                "segment",
                "stage_name",
                "amount_usd",
                "win_probability",
                "weighted_pipeline_usd",
            ]
        ].head(30),
        use_container_width=True,
        hide_index=True,
    )

with tab3:
    st.metric("Account Churn Classifier ROC-AUC", f"{metrics['churn_risk_auc']}")
    fig_churn = px.scatter(
        churn_scored,
        x="product_usage_score",
        y="churn_risk_prob",
        color="risk_tier",
        size="annual_revenue_usd",
        hover_name="account_name",
        hover_data=["segment", "nps_score", "support_tickets_90d"],
        title="Account Churn Risk vs. Product Usage Score",
        color_discrete_map={"Low": "#00b894", "Medium": "#fdcb6e", "High": "#d63031"},
    )
    fig_churn.update_layout(height=380)
    st.plotly_chart(fig_churn, use_container_width=True)

    st.dataframe(
        churn_scored[
            [
                "account_id",
                "account_name",
                "segment",
                "region",
                "annual_revenue_usd",
                "nps_score",
                "support_tickets_90d",
                "product_usage_score",
                "churn_risk_prob",
                "risk_tier",
            ]
        ].head(30),
        use_container_width=True,
        hide_index=True,
    )
