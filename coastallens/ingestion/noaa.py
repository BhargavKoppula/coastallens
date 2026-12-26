"""Small, bounded requests to NOAA public data services."""

from __future__ import annotations

from datetime import date
from io import BytesIO, StringIO
from time import sleep

import pandas as pd
import numpy as np
import requests
import xarray as xr

IBTRACS_URL = (
    "https://www.ncei.noaa.gov/data/international-best-track-archive-for-climate-stewardship-"
    "ibtracs/v04r01/access/csv/ibtracs.NI.list.v04r01.csv"
)
OISST_ERDDAP = "https://upwell.pfeg.noaa.gov/erddap/griddap/ncdcOisst21Agg.nc"
TIMEOUT_SECONDS = 30
CONNECT_TIMEOUT_SECONDS = 10
MAX_RESPONSE_BYTES = 5_000_000
MAX_ATTEMPTS = 2


class DataSourceError(RuntimeError):
    """Raised when a provider request or response cannot be used."""


def load_ibtracs(url: str = IBTRACS_URL) -> pd.DataFrame:
    """Fetch and parse the NOAA North Indian Ocean IBTrACS CSV."""
    try:
        response = requests.get(url, timeout=TIMEOUT_SECONDS)
        response.raise_for_status()
        # IBTrACS CSV has a second row containing units, not a storm observation.
        frame = pd.read_csv(StringIO(response.text), skiprows=[1], na_values=["", " "], low_memory=False)
    except (requests.RequestException, pd.errors.ParserError, UnicodeError) as exc:
        raise DataSourceError(f"Could not retrieve or parse NOAA IBTrACS: {exc}") from exc
    required = {"SID", "ISO_TIME", "LAT", "LON"}
    if not required.issubset(frame.columns):
        raise DataSourceError("IBTrACS response is missing required columns: SID, ISO_TIME, LAT, LON.")
    frame["ISO_TIME"] = pd.to_datetime(frame["ISO_TIME"], errors="coerce", utc=True)
    for col in ("LAT", "LON"):
        frame[col] = pd.to_numeric(frame[col], errors="coerce")
    return frame.dropna(subset=["ISO_TIME", "LAT", "LON"]).copy()


def load_oisst_point_series(
    latitude: float,
    longitude: float,
    start: date,
    end: date,
    *,
    base_url: str = OISST_ERDDAP,
) -> pd.DataFrame:
    """Fetch daily SST and analysed error for the nearest OISST grid cell.

    ERDDAP coordinate constraints select the nearest available grid coordinate.
    Returned values describe that grid cell, not an in-situ coastal station.
    """
    if not (-90 <= latitude <= 90 and -180 <= longitude <= 180):
        raise ValueError("Latitude/longitude are outside geographic ranges.")
    if start > end:
        raise ValueError("start must not be after end.")
    center_lat, center_lon = oisst_grid_cell(latitude, longitude)
    # A nominally nearest coastal cell can be land-masked in OISST. Retrieve a
    # small 3x3 neighbourhood and select the nearest cell with real SST values.
    lat_min, lat_max = max(-89.875, center_lat - 0.25), min(89.875, center_lat + 0.25)
    lon_min, lon_max = max(0.125, center_lon - 0.25), min(359.875, center_lon + 0.25)
    constraints = (
        f"[({start.isoformat()}T00:00:00Z):1:({end.isoformat()}T23:59:59Z)]"
        f"[(0)][({lat_min:.3f}):1:({lat_max:.3f})][({lon_min:.3f}):1:({lon_max:.3f})]"
    )
    url = build_oisst_url(base_url, constraints)
    last_error = None
    for attempt in range(MAX_ATTEMPTS):
        try:
            response = requests.get(url, timeout=(CONNECT_TIMEOUT_SECONDS, TIMEOUT_SECONDS))
            response.raise_for_status()
            if len(response.content) > MAX_RESPONSE_BYTES:
                raise DataSourceError(
                    f"NOAA OISST response exceeded the {MAX_RESPONSE_BYTES:,}-byte point-query limit."
                )
            expected_length = response.headers.get("Content-Length")
            if expected_length and int(expected_length) != len(response.content):
                raise DataSourceError("NOAA OISST response was incomplete (Content-Length mismatch).")
            if not response.content or len(response.content) < 128:
                raise DataSourceError("NOAA returned an empty or incomplete NetCDF response.")
            # The NOAA ERDDAP .nc response is classic NetCDF. Use Xarray's
            # scipy backend explicitly and keep the time dimension for one-row data.
            dataset = xr.open_dataset(
                BytesIO(response.content), engine="scipy", decode_cf=True, mask_and_scale=True
            )
            frame = oisst_dataset_to_frame(dataset)
            dataset.close()
            break
        except requests.RequestException as exc:
            last_error = exc
            if attempt + 1 < MAX_ATTEMPTS and (
                not getattr(exc, "response", None)
                or exc.response.status_code in (429, 500, 502, 503, 504)
            ):
                sleep(0.5 * (2**attempt))
                continue
            raise DataSourceError(f"Could not retrieve NOAA OISST from {base_url}: {exc}") from exc
        except (ValueError, OSError, KeyError, ImportError) as exc:
            raise DataSourceError(
                f"NOAA OISST NetCDF could not be decoded ({exc}). Install project dependencies with "
                "`python -m pip install -r requirements.txt`."
            ) from exc
    else:
        raise DataSourceError(f"NOAA OISST request failed after retries: {last_error}")
    if frame.empty:
        raise DataSourceError("NOAA OISST returned no rows for this location and date range.")
    if "sst_c" in frame:
        invalid = frame["sst_c"].notna() & ~frame["sst_c"].between(-3, 45)
        frame.loc[invalid, "sst_c"] = pd.NA
    frame = frame.dropna(subset=["time"])
    selected = select_nearest_valid_grid_cell(frame, latitude, longitude)
    return selected.sort_values("time").drop_duplicates("time").reset_index(drop=True)


def build_oisst_url(base_url: str, constraints: str) -> str:
    """Build a one-variable point subset URL for the documented OISST dimensions."""
    return f"{base_url}?sst{constraints}"


def oisst_dataset_to_frame(dataset: xr.Dataset) -> pd.DataFrame:
    """Extract decoded NOAA OISST values and metadata from an Xarray dataset."""
    if "sst" not in dataset.data_vars:
        raise DataSourceError(f"OISST NetCDF has no 'sst' variable; variables: {list(dataset.data_vars)}")
    temperature = dataset["sst"]
    units = str(temperature.attrs.get("units", "")).strip().lower()
    if units not in {"degree_c", "degrees_c", "degc", "c", "°c"}:
        raise DataSourceError(f"Unexpected NOAA OISST units {units!r}; expected degrees Celsius.")
    values = temperature
    frame = values.to_dataframe(name="sst_c").reset_index()
    if "time" not in frame or "latitude" not in frame or "longitude" not in frame:
        raise DataSourceError("OISST response is missing time/latitude/longitude coordinates.")
    if "err" in dataset.data_vars:
        error = dataset["err"].to_dataframe(name="estimated_error_c").reset_index()
        keys = [key for key in ("time", "latitude", "longitude") if key in error and key in frame]
        if keys:
            frame = frame.merge(error[keys + ["estimated_error_c"]], on=keys, how="left", validate="one_to_one")
    frame["time"] = pd.to_datetime(frame["time"], errors="coerce", utc=True)
    frame["sst_c"] = pd.to_numeric(frame["sst_c"], errors="coerce")
    if "estimated_error_c" in frame:
        frame["estimated_error_c"] = pd.to_numeric(frame["estimated_error_c"], errors="coerce")
    frame["source"] = "NOAA NCEI OISST v2.1"
    frame["dataset_version"] = "v2.1"
    frame["sst_invalid"] = frame["sst_c"].notna() & ~frame["sst_c"].between(-3, 45)
    frame.loc[frame["sst_invalid"], "sst_c"] = pd.NA
    return frame


def oisst_grid_cell(latitude: float, longitude: float) -> tuple[float, float]:
    """Return nearest OISST v2.1 cell centre (latitude, 0–360 longitude)."""
    if not (-90 <= latitude <= 90 and -180 <= longitude <= 180):
        raise ValueError("Latitude/longitude are outside geographic ranges.")
    lat_index = round((latitude + 89.875) / 0.25)
    lon_360 = longitude % 360
    lon_index = round((lon_360 - 0.125) / 0.25)
    return -89.875 + lat_index * 0.25, 0.125 + lon_index * 0.25


def select_nearest_valid_grid_cell(frame: pd.DataFrame, latitude: float, longitude: float) -> pd.DataFrame:
    """Choose the nearest cell with at least one valid SST value; fail honestly otherwise."""
    required = {"time", "latitude", "longitude", "sst_c"}
    if not required.issubset(frame.columns):
        raise ValueError(f"SST frame requires columns: {sorted(required)}")
    valid = frame.dropna(subset=["sst_c"])
    if valid.empty:
        cells = frame[["latitude", "longitude"]].drop_duplicates().copy()
        delta_lon = ((cells["longitude"] - longitude + 180) % 360) - 180
        distance2 = ((cells["latitude"] - latitude) * 111.0) ** 2 + (
            delta_lon * 111.0 * np.cos(np.radians(latitude))
        ) ** 2
        cells["distance_km"] = np.sqrt(distance2)
        cell = cells.sort_values("distance_km").iloc[0]
        selected = frame[(frame["latitude"] == cell["latitude"]) & (frame["longitude"] == cell["longitude"])].copy()
        selected["distance_km"] = float(cell["distance_km"])
        return selected
    cells = valid.groupby(["latitude", "longitude"], as_index=False).agg(valid_days=("sst_c", "count"))
    # OISST longitudes are 0–360; use wrapped difference for user coordinates.
    delta_lon = ((cells["longitude"] - longitude + 180) % 360) - 180
    distance2 = ((cells["latitude"] - latitude) * 111.0) ** 2 + (
        delta_lon * 111.0 * np.cos(np.radians(latitude))
    ) ** 2
    cells["distance_km"] = np.sqrt(distance2)
    cell = cells.sort_values(["distance_km", "valid_days"], ascending=[True, False]).iloc[0]
    if cell["distance_km"] > 80:
        raise DataSourceError("No valid OISST grid cell was found within 80 km of this reference location.")
    selected = frame[(frame["latitude"] == cell["latitude"]) & (frame["longitude"] == cell["longitude"])].copy()
    selected["distance_km"] = float(cell["distance_km"])
    return selected
