# Architecture

```text
Streamlit UI + Plotly charts (coastallens/app.py)
  ├── provider access + parsing (coastallens/ingestion/noaa.py)
  ├── validation / aggregation (coastallens/processing/)
  └── exploratory event summaries (coastallens/analysis/)
```

`locations.py` contains a short, inspectable list of geographic query anchors. `ingestion` is the only layer that calls external services. `processing` holds deterministic transformations and does not fill missing values. `analysis` contains descriptive summaries with explicit window definitions. Streamlit caches external data responses for one day (IBTrACS) and six hours (OISST); the returned data remain provider-derived and are not committed to the repository.

## Data flow

1. User selects a location and date range.
2. The app requests North Indian Ocean IBTrACS CSV and the corresponding SST and estimated error fields from NOAA ERDDAP.
3. Parsers validate required columns and normalize time/numeric fields.
4. The app visualizes only reported cyclone positions and returned SST cell values; monthly summaries preserve valid sample counts.
5. Downloads expose the data/summary used in view.

The UI reports provider errors. There is no credential store, database, background job, or silent fallback dataset. Access URLs are defined in `coastallens/ingestion/noaa.py` and source details in `data_sources.md`.

## Modules

- `coastallens/locations.py`: named reference coordinates and geographic bounds validation.
- `coastallens/ingestion/noaa.py`: bounded external requests, provider response parsing, and `DataSourceError` failures.
- `coastallens/processing/quality.py`: missingness and monthly SST diagnostics.
- `coastallens/analysis/comparison.py`: nearest reported track point and before/after summary.
- `coastallens/app.py`: user interface, Plotly views, exports, and presentation labels.
- `tests/`: deterministic tests with deliberately synthetic fixtures.

## Reproducibility and extension

Pin the selected source/version, retrieval date, query bounds, location coordinates, and transformations when conducting a study. Future indicators should enter through a separately documented ingestion module, including whether values are observations, analyses, forecasts, or reanalysis. Do not combine unlike spatial/temporal support without documenting and testing the transformation.
