from datetime import date
from io import BytesIO

import pandas as pd
import numpy as np
import pytest
import requests
import xarray as xr

from coastallens.ingestion import noaa
from coastallens.ingestion.noaa import DataSourceError, oisst_grid_cell


class Response:
    def __init__(self, text="", status_error=None, content=b"", headers=None):
        self.text = text
        self.status_error = status_error
        self.content = content
        self.headers = headers or {}

    def raise_for_status(self):
        if self.status_error:
            raise self.status_error


def test_ibtracs_skips_units_row_and_parses_utc(monkeypatch):
    csv = "SID,ISO_TIME,LAT,LON\n,,degrees_north,degrees_east\nX,2000-01-01 00:00:00,12,80\n"
    monkeypatch.setattr(noaa.requests, "get", lambda *args, **kwargs: Response(csv))
    frame = noaa.load_ibtracs()
    assert len(frame) == 1
    assert frame.iloc[0]["LAT"] == 12
    assert frame.iloc[0]["ISO_TIME"] == pd.Timestamp("2000-01-01T00:00:00Z")


def test_oisst_request_builds_bounded_query_and_normalizes(monkeypatch):
    captured = {}

    dataset = xr.Dataset(
        {"sst": (("time", "zlev", "latitude", "longitude"), [[[[27.2]]]], {"units": "degree_C"})},
        coords={"time": [np.datetime64("2020-01-01T12:00:00")], "zlev": [0],
                "latitude": [17.625], "longitude": [83.125]},
    )
    payload = b"x" * 256
    monkeypatch.setattr(noaa.xr, "open_dataset", lambda *args, **kwargs: dataset)

    def get(url, **kwargs):
        captured["url"] = url
        return Response(content=payload)

    monkeypatch.setattr(noaa.requests, "get", get)
    frame = noaa.load_oisst_point_series(17.6868, 83.2185, date(2020, 1, 1), date(2020, 1, 3))
    assert "2020-01-01T00:00:00Z" in captured["url"]
    assert "2020-01-03T23:59:59Z" in captured["url"]
    assert "[(0)][(17.125):1:(18.125)][(82.625):1:(83.625)]" in captured["url"]
    assert frame.loc[0, "sst_c"] == 27.2
    assert frame.loc[0, "source"] == "NOAA NCEI OISST v2.1"
    assert "&err" not in captured["url"]


def test_oisst_dataset_preserves_missing_and_decodes_valid_values():
    dataset = xr.Dataset(
        {"sst": (("time", "zlev", "latitude", "longitude"), [[[[float("nan")]]]], {"units": "degree_C"})},
        coords={"time": [np.datetime64("2020-01-01")], "zlev": [0],
                "latitude": [17.625], "longitude": [83.125]},
    )
    frame = noaa.oisst_dataset_to_frame(dataset)
    assert len(frame) == 1
    assert pd.isna(frame.loc[0, "sst_c"])


def test_oisst_dataset_rejects_unexpected_units():
    dataset = xr.Dataset(
        {"sst": (("time", "zlev", "latitude", "longitude"), [[[[300.0]]]], {"units": "K"})},
        coords={"time": [np.datetime64("2020-01-01")], "zlev": [0],
                "latitude": [17.625], "longitude": [83.125]},
    )
    with pytest.raises(DataSourceError, match="Unexpected NOAA OISST units"):
        noaa.oisst_dataset_to_frame(dataset)


def test_provider_failures_raise_actionable_error(monkeypatch):
    def fail(*args, **kwargs):
        raise requests.Timeout("timed out")

    monkeypatch.setattr(noaa.requests, "get", fail)
    with pytest.raises(DataSourceError, match="NOAA IBTrACS"):
        noaa.load_ibtracs()


def test_oisst_coordinate_selection_uses_cell_centres_and_360_longitude():
    assert oisst_grid_cell(17.6868, 83.2185) == (17.625, 83.125)
    assert oisst_grid_cell(17.6868, -80.0)[1] == 280.125


def test_oisst_coordinate_selection_rejects_invalid_input():
    with pytest.raises(ValueError):
        oisst_grid_cell(91, 80)


def test_nearest_valid_ocean_cell_skips_land_masked_center():
    frame = pd.DataFrame({
        "time": pd.to_datetime(["2020-01-01", "2020-01-01"], utc=True),
        "latitude": [17.625, 17.625], "longitude": [83.125, 83.375],
        "sst_c": [None, 27.0],
    })
    selected = noaa.select_nearest_valid_grid_cell(frame, 17.6868, 83.2185)
    assert selected["longitude"].tolist() == [83.375]
    assert selected["sst_c"].tolist() == [27.0]
