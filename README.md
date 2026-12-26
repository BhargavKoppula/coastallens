# CoastalLens

**Exploring historical cyclone tracks and ocean conditions along India's Bay of Bengal coast.**

CoastalLens is an independent environmental data exploration project built around a practical question: *Can historical cyclone activity and ocean-temperature data be made easier to inspect together for coastal locations?* It brings NOAA IBTrACS tropical cyclone best tracks and NOAA OISST v2.1 gridded sea-surface temperature into a small Streamlit research interface.

This is exploratory software. It does not forecast cyclones, provide early warnings, measure conditions at a coastal station, or establish causal relationships.

## Why I started it

I am a Computer Science graduate interested in data science, AI, and real-world environmental problems. I wanted to work with actual scientific datasets rather than stop at tutorial examples. The Bay of Bengal and Andhra Pradesh coastline gave the project a concrete geographic focus and led me to explore how cyclone histories and ocean conditions might be examined side by side.

## Current status

The repository contains a Streamlit prototype and offline unit tests. The cyclone CSV integration and map are implemented. SST retrieval uses NOAA ERDDAP NetCDF with Xarray, but a reliable live validation of valid SST values is still outstanding. A prior validation export returned rows with all SST values missing; the current code requests a small neighborhood and selects a nearest cell with valid values, but this change has not yet been verified against live NOAA data. See [data sources](data_sources.md) and [limitations](docs/limitations.md).

## Features in the codebase

- Interactive Bay of Bengal cyclone map with year and storm selection, identifiers, track positions, and wind-intensity coloring where available.
- NOAA IBTrACS North Indian Ocean CSV retrieval and filtering.
- NOAA OISST v2.1 point-neighborhood retrieval, nearest-valid-cell selection, daily series, monthly means, and seasonal summaries.
- A documented 1991–2020 calendar-month SST anomaly calculation.
- Descriptive before/after event-window summary code and missing-data reporting.
- CSV exports for retrieved data and summaries.

SST and event features are implemented but remain **experimental until the live validation script returns valid observations and a real application run is checked**. The cyclone map has also not been verified end to end in this environment.

## Screenshots

No screenshots of a verified live app are included yet. See [assets/screenshots/README.md](assets/screenshots/README.md) for the capture plan. Mock data is not used to create scientific screenshots.

## Data sources and attribution

- [NOAA IBTrACS v04r01](https://www.ncei.noaa.gov/products/international-best-track-archive): multi-agency historical tropical cyclone best tracks. Cite Gahtan et al. (2024), DOI [10.25921/82ty-9e16](https://doi.org/10.25921/82ty-9e16).
- [NOAA OISST v2.1](https://www.ncei.noaa.gov/products/optimum-interpolation-sst): daily 0.25° analysed SST in °C. It blends inputs and interpolates/extrapolates to create a smoothed field; it is not a point measurement at the selected coastal coordinate. Cite Huang et al. (2020), DOI [10.25921/RE9P-PT57](https://doi.org/10.25921/RE9P-PT57).

Coverage, access, units, missingness, and known limitations are documented in [data_sources.md](data_sources.md). NOAA does not endorse CoastalLens.

## Technology

Python 3.11+, Streamlit, Plotly, Pandas, NumPy, GeoPandas, Xarray, NetCDF4, SciPy, Requests, and Pytest. GitHub Actions runs the test suite on Python 3.11. GeoPandas is declared but is not currently central to the application workflow.

## Architecture

```text
coastallens/app.py                 Streamlit entry point and views
coastallens/ingestion/noaa.py      NOAA HTTP retrieval and parsing
coastallens/processing/quality.py  Missingness and monthly summaries
coastallens/analysis/              Event windows and SST anomalies
coastallens/locations.py           Coastal reference coordinates
tests/                             Offline unit tests
scripts/validate_oisst.py          Live NOAA validation utility
```

The application caches IBTrACS for one day and SST requests for six hours. Cached data is transient and is not a versioned research archive.

## Installation and local run

Requires Python 3.11 or newer and network access to NOAA for live data.

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python scripts/validate_oisst.py
python -m pytest
streamlit run coastallens/app.py
```

The validation script uses a historical January 2020 period for three coastal reference coordinates and writes actual returned records to `data/oisst_validation.csv` (ignored by Git). If all returned cells are missing, the script reports that without inventing values. A successful HTTP response alone is not scientific validation.

## Scientific method and quality

OISST is analysed gridded data on a nominal 0.25° grid. The selected cell may be offshore and does not represent an entire coastline or a local monitoring station. IBTrACS is a retrospective best-track archive whose point spacing, agency inputs, intensity coverage, and completeness vary by storm and era. Monthly summaries report valid-day counts; missing values are not replaced with zero. Event windows are descriptive temporal comparisons only. Seasonal variability, track spacing, ocean dynamics, and other factors prevent a before/after contrast from establishing a cyclone effect.

Details: [methodology](docs/methodology.md), [limitations](docs/limitations.md), [architecture](docs/architecture.md).

## Tests

```powershell
python -m pytest
```

Unit tests use controlled fixtures and do not require NOAA access. Live validation is separate. The current offline suite has 16 tests; the most recent run passed all 16. Live NOAA retrieval and cloud deployment have not been verified here.

## Streamlit Community Cloud

The app entry point is `coastallens/app.py`. It requires no secrets; data access is public NOAA HTTP. Follow [the deployment guide](docs/streamlit-deployment.md). Deployment is prepared but not performed or verified.

## Roadmap

- Verify actual SST observations for Visakhapatnam, Kakinada, and Machilipatnam using the live validator.
- Inspect SST product metadata and selected cells from the live response.
- Verify event-window charts against real valid observations.
- Improve geographic context and add reproducible report exports.
- Add verified screenshots and live deployment URL after those steps are complete.

## License

CoastalLens code is licensed under the [MIT License](LICENSE). NOAA dataset terms and attribution requirements remain separate from the project-code license.

## Acknowledgements

Thanks to NOAA NCEI and NOAA ERDDAP for public cyclone and ocean datasets. Their data attribution and limitations are retained in this repository.
