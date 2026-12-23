"""Salesforce CRM data model generator (Accounts & Opportunities)."""

from __future__ import annotations

from pathlib import Path
import numpy as np
import pandas as pd


INDUSTRIES = ("Healthcare", "FinTech", "Retail", "Manufacturing", "Logistics", "SaaS")
REGIONS = ("North America", "EMEA", "APAC", "LATAM")
SEGMENTS = ("Enterprise", "Mid-Market", "SMB")
LEAD_SOURCES = ("Inbound Web", "Partner Referral", "Outbound SDR", "Executive Event", "Customer Expansion")
STAGES = ("Prospecting", "Qualification", "Proposal", "Negotiation", "Closed Won", "Closed Lost")


def generate_salesforce_crm_data(
    accounts_csv: Path | str | None = None,
    opportunities_csv: Path | str | None = None,
    n_accounts: int = 120,
    n_opportunities: int = 420,
    seed: int = 42,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Generate reproducible Salesforce Accounts and Opportunities datasets."""
    rng = np.random.default_rng(seed)

    acc_records: list[dict[str, object]] = []
    for i in range(n_accounts):
        seg = str(rng.choice(SEGMENTS, p=[0.28, 0.42, 0.30]))
        base_arr = {"Enterprise": 145000, "Mid-Market": 58000, "SMB": 18000}[seg]
        arr = round(float(base_arr * rng.uniform(0.6, 1.8)), 2)
        nps = int(np.clip(rng.normal(42, 22), -20, 95))
        support_tickets = int(rng.poisson(3.2))
        usage_score = round(float(np.clip(rng.normal(74, 16), 15, 100)), 1)
        churn_score = (65.0 - usage_score) * 0.04 + (support_tickets - 2.5) * 0.45 + (25.0 - nps) * 0.03
        churn_prob = 1.0 / (1.0 + np.exp(-churn_score))
        churned = int(rng.random() < churn_prob)
        acc_records.append(
            {
                "account_id": f"ACC-{1000 + i}",
                "account_name": f"Global {INDUSTRIES[i % len(INDUSTRIES)]} Corp {i + 1}",
                "industry": str(rng.choice(INDUSTRIES)),
                "region": str(rng.choice(REGIONS, p=[0.48, 0.25, 0.17, 0.10])),
                "segment": seg,
                "annual_revenue_usd": arr,
                "nps_score": nps,
                "support_tickets_90d": support_tickets,
                "product_usage_score": usage_score,
                "tenure_months": int(rng.integers(3, 60)),
                "is_churned": churned,
            }
        )

    accounts_df = pd.DataFrame.from_records(acc_records)

    opp_records: list[dict[str, object]] = []
    base_date = pd.Timestamp("2026-01-01")
    for j in range(n_opportunities):
        acc = accounts_df.iloc[int(rng.integers(0, len(accounts_df)))]
        stage = str(rng.choice(STAGES, p=[0.12, 0.15, 0.16, 0.12, 0.28, 0.17]))
        created_offset = int(rng.integers(0, 320))
        cycle_days = int(rng.integers(14, 120))
        created_date = base_date + pd.Timedelta(days=created_offset)
        close_date = created_date + pd.Timedelta(days=cycle_days)

        deal_mult = {"Enterprise": 1.6, "Mid-Market": 0.9, "SMB": 0.45}[str(acc["segment"])]
        amount = round(float(rng.uniform(12000, 95000) * deal_mult), 2)
        exec_sponsor = int(rng.random() < (0.68 if stage == "Closed Won" else 0.40))
        meetings_held = int(np.clip(rng.normal(6.5 if stage == "Closed Won" else 3.2, 2.0), 1, 18))
        discount_pct = int(rng.choice([0, 5, 10, 15, 20], p=[0.35, 0.25, 0.20, 0.12, 0.08]))

        opp_records.append(
            {
                "opportunity_id": f"OPP-{5000 + j}",
                "account_id": acc["account_id"],
                "account_name": acc["account_name"],
                "region": acc["region"],
                "segment": acc["segment"],
                "industry": acc["industry"],
                "lead_source": str(rng.choice(LEAD_SOURCES)),
                "stage_name": stage,
                "amount_usd": amount,
                "discount_pct": discount_pct,
                "exec_sponsor_engaged": exec_sponsor,
                "meetings_held": meetings_held,
                "sales_cycle_days": cycle_days,
                "created_date": created_date.strftime("%Y-%m-%d"),
                "close_date": close_date.strftime("%Y-%m-%d"),
                "is_won": int(stage == "Closed Won"),
                "is_closed": int(stage in {"Closed Won", "Closed Lost"}),
            }
        )

    opps_df = pd.DataFrame.from_records(opp_records)
    if accounts_csv is not None:
        p = Path(accounts_csv)
        p.parent.mkdir(parents=True, exist_ok=True)
        accounts_df.to_csv(p, index=False)
    if opportunities_csv is not None:
        p = Path(opportunities_csv)
        p.parent.mkdir(parents=True, exist_ok=True)
        opps_df.to_csv(p, index=False)
    return accounts_df, opps_df
