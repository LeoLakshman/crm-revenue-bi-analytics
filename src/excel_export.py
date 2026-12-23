"""Executive Excel (.xlsx) workbook exporter using openpyxl."""

from __future__ import annotations

from pathlib import Path
import pandas as pd


def export_executive_workbook(
    pipeline_kpis: pd.DataFrame,
    open_pipeline_scored: pd.DataFrame,
    churn_scored: pd.DataFrame,
    output_path: Path | str,
) -> Path:
    """Export CRM KPIs, weighted pipeline, and churn risk into a multi-sheet Excel workbook."""
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    with pd.ExcelWriter(out, engine="openpyxl") as writer:
        pipeline_kpis.to_excel(writer, sheet_name="Pipeline_KPIs", index=False)
        open_pipeline_scored.head(100).to_excel(writer, sheet_name="Weighted_Pipeline", index=False)
        churn_scored.head(100).to_excel(writer, sheet_name="Account_Churn_Risk", index=False)
    return out
