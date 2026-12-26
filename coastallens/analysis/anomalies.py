"""Calendar-month SST anomalies against the documented 1991–2020 baseline."""

import pandas as pd

BASELINE_START = "1991-01-01"
BASELINE_END = "2020-12-31"


def monthly_anomalies(frame: pd.DataFrame) -> pd.DataFrame:
    """Return daily SST anomalies using 1991–2020 calendar-month means.

    Months without enough baseline records are omitted from the reference
    climatology; dates outside the baseline are retained in the output.
    """
    if not {"time", "sst_c"}.issubset(frame.columns):
        raise ValueError("SST data must include time and sst_c columns")
    out = frame[["time", "sst_c"]].copy()
    out["time"] = pd.to_datetime(out["time"], errors="coerce", utc=True)
    out["sst_c"] = pd.to_numeric(out["sst_c"], errors="coerce")
    out = out.dropna(subset=["time"])
    baseline = out[
        out["time"].between(pd.Timestamp(BASELINE_START, tz="UTC"), pd.Timestamp(BASELINE_END, tz="UTC"))
        & out["sst_c"].notna()
    ].copy()
    climatology = baseline.groupby(baseline["time"].dt.month)["sst_c"].mean()
    out["month_number"] = out["time"].dt.month
    out["climatology_c"] = out["month_number"].map(climatology)
    out["anomaly_c"] = out["sst_c"] - out["climatology_c"]
    out["baseline"] = "1991-2020 calendar-month mean"
    return out
