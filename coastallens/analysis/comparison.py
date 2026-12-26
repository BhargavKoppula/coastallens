"""Descriptive, event-centred SST summaries."""

import numpy as np
import pandas as pd


def nearest_track_time(track: pd.DataFrame, latitude: float, longitude: float):
    """Return the timestamp of the reported track point nearest a reference point."""
    required = {"ISO_TIME", "LAT", "LON"}
    if not required.issubset(track.columns):
        raise ValueError("Track must include ISO_TIME, LAT, and LON")
    valid = track.dropna(subset=["LAT", "LON", "ISO_TIME"]).copy()
    if valid.empty:
        return None
    # Equirectangular distance is used only to select a nearest reported point.
    dy = (valid["LAT"].astype(float) - latitude) * 111.0
    dx = (valid["LON"].astype(float) - longitude) * 111.0 * np.cos(np.radians(latitude))
    return valid.loc[(dx * dx + dy * dy).idxmin(), "ISO_TIME"]


def event_window_summary(sst: pd.DataFrame, event_time, days: int = 30) -> pd.DataFrame:
    """Compare returned analysed-grid SST before/after an event timestamp."""
    if days < 1 or days > 180:
        raise ValueError("days must be between 1 and 180")
    if not {"time", "sst_c"}.issubset(sst.columns):
        raise ValueError("SST data must include time and sst_c columns")
    event = pd.Timestamp(event_time)
    times = pd.to_datetime(sst["time"], errors="coerce", utc=True)
    event = event.tz_localize("UTC") if event.tzinfo is None else event.tz_convert("UTC")
    vals = pd.to_numeric(sst["sst_c"], errors="coerce")
    output = []
    for label, start, end in (
        ("before", event - pd.Timedelta(days=days), event),
        ("after", event, event + pd.Timedelta(days=days)),
    ):
        selected = vals[(times >= start) & (times < end)].dropna()
        output.append({"window": label, "mean_sst_c": selected.mean(), "valid_days": int(selected.count())})
    return pd.DataFrame(output)
