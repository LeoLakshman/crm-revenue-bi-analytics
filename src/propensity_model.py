"""Scikit-learn Deal Win-Propensity & Account Churn Risk Scoring."""

from __future__ import annotations

import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler


WIN_FEATURES = [
    "amount_usd",
    "discount_pct",
    "exec_sponsor_engaged",
    "meetings_held",
    "sales_cycle_days",
    "product_usage_score",
    "nps_score",
]

CHURN_FEATURES = [
    "annual_revenue_usd",
    "nps_score",
    "support_tickets_90d",
    "product_usage_score",
    "tenure_months",
]


def score_deal_win_propensity(silver_opps: pd.DataFrame) -> tuple[pd.DataFrame, float]:
    """Train Logistic Regression win-propensity model on closed deals and score open pipeline."""
    closed = silver_opps[silver_opps["is_closed"] == 1].copy()
    x_closed = closed[WIN_FEATURES].fillna(0.0)
    y_closed = closed["is_won"].astype(int)

    x_train, x_test, y_train, y_test = train_test_split(
        x_closed, y_closed, test_size=0.25, random_state=42, stratify=y_closed
    )
    scaler = StandardScaler()
    x_train_s = scaler.fit_transform(x_train)
    x_test_s = scaler.transform(x_test)

    clf = LogisticRegression(max_iter=500, random_state=42)
    clf.fit(x_train_s, y_train)
    auc = round(float(roc_auc_score(y_test, clf.predict_proba(x_test_s)[:, 1])), 3)

    open_deals = silver_opps[silver_opps["is_closed"] == 0].copy()
    if not open_deals.empty:
        probs = clf.predict_proba(scaler.transform(open_deals[WIN_FEATURES].fillna(0.0)))[:, 1]
        open_deals["win_probability"] = probs.round(3)
        open_deals["weighted_pipeline_usd"] = (open_deals["amount_usd"] * open_deals["win_probability"]).round(2)
    return open_deals.sort_values("weighted_pipeline_usd", ascending=False), auc


def score_account_churn_risk(accounts_df: pd.DataFrame) -> tuple[pd.DataFrame, float]:
    """Train RandomForest churn risk classifier and rank high-risk accounts."""
    x = accounts_df[CHURN_FEATURES].fillna(0.0)
    y = accounts_df["is_churned"].astype(int)

    x_train, x_test, y_train, y_test = train_test_split(
        x, y, test_size=0.25, random_state=42, stratify=y
    )
    rf = RandomForestClassifier(n_estimators=120, max_depth=5, random_state=42)
    rf.fit(x_train, y_train)
    auc = round(float(roc_auc_score(y_test, rf.predict_proba(x_test)[:, 1])), 3)

    scored = accounts_df.copy()
    scored["churn_risk_prob"] = rf.predict_proba(x)[:, 1].round(3)
    scored["risk_tier"] = pd.cut(
        scored["churn_risk_prob"],
        bins=[-0.01, 0.30, 0.65, 1.01],
        labels=["Low", "Medium", "High"],
    ).astype(str)
    return scored.sort_values("churn_risk_prob", ascending=False), auc
