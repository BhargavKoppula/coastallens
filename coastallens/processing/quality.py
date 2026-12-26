"""Missingness and completeness diagnostics."""

import pandas as pd


def missingness_report(frame: pd.DataFrame) -> pd.DataFrame:
    """Return non-null counts and missing percentages without imputing values."""
    if not isinstance(frame, pd.DataFrame):
        raise TypeError("frame must be a pandas DataFrame")
    total = len(frame)
    percentages = frame.isna().mean().to_numpy() * 100 if total else [0.0] * len(frame.columns)
    return pd.DataFrame(
        {
            "field": frame.columns,
            "rows": total,
            "missing_count": frame.isna().sum().to_numpy(),
            "missing_percent": percentages,
        }
    )


def monthly_sst(frame: pd.DataFrame) -> pd.DataFrame:
    """Aggregate valid daily SST to monthly mean, retaining valid day counts."""
    if not {"time", "sst_c"}.issubset(frame.columns):
        raise ValueError("SST data must include time and sst_c columns")
    values = frame[["time", "sst_c"]].copy()
    values["time"] = pd.to_datetime(values["time"], errors="coerce", utc=True)
    values["sst_c"] = pd.to_numeric(values["sst_c"], errors="coerce")
    values = values.dropna(subset=["time", "sst_c"])
    if values.empty:
        return pd.DataFrame(columns=["month", "sst_mean_c", "valid_days"])
    values["month"] = values["time"].dt.strftime("%Y-%m")
    return (
        values.groupby("month", as_index=False)
        .agg(sst_mean_c=("sst_c", "mean"), valid_days=("sst_c", "count"))
        .sort_values("month")
        .reset_index(drop=True)
    )
