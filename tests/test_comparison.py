import pandas as pd
import pytest

from coastallens.analysis.comparison import event_window_summary, nearest_track_time
from coastallens.analysis.anomalies import monthly_anomalies


def test_event_window_uses_half_open_windows_and_valid_days():
    sst = pd.DataFrame({
        "time": pd.to_datetime(["2020-01-09", "2020-01-10", "2020-01-11", "2020-01-12"], utc=True),
        "sst_c": [20.0, 22.0, None, 24.0],
    })
    result = event_window_summary(sst, "2020-01-11", days=1)
    assert result["window"].tolist() == ["before", "after"]
    assert result["valid_days"].tolist() == [1, 0]
    assert result["mean_sst_c"].iloc[0] == 22.0


def test_nearest_track_time_selects_a_reported_point():
    track = pd.DataFrame({"ISO_TIME": ["2020-01-01", "2020-01-02"],
                          "LAT": [10.0, 15.0], "LON": [80.0, 81.0]})
    assert pd.Timestamp(nearest_track_time(track, 14.9, 81.0)) == pd.Timestamp("2020-01-02")


def test_event_window_validates_days():
    with pytest.raises(ValueError):
        event_window_summary(pd.DataFrame({"time": [], "sst_c": []}), "2020-01-01", 0)


def test_monthly_anomaly_uses_month_specific_1991_2020_reference():
    frame = pd.DataFrame({"time": ["1991-01-01", "1992-01-01", "2021-01-01"],
                          "sst_c": [20.0, 22.0, 24.0]})
    result = monthly_anomalies(frame)
    assert result.loc[2, "climatology_c"] == 21.0
    assert result.loc[2, "anomaly_c"] == 3.0
