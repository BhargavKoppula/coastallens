# CoastalLens implementation plan

## Repository inspection

- Repository was empty at start (no tracked files, application, tests, or project configuration).
- No existing data or credentials are present.

## Milestones and status

1. **Research and scaffold — implemented.** Added source inventory and Python project configuration.
2. **Data layer and validation — implemented.** Added named reference locations, NOAA fetch/parsers, input checks, and data-quality functions.
3. **Analysis and tests — implemented, execution blocked locally.** Added monthly summaries, nearest reported-point selection, event windows, missingness diagnostics, and offline unit tests. `python -m pytest` could not launch because this machine's `python.exe` is an inaccessible Microsoft Store shim; `py -3` is the same. GitHub Actions is configured to execute the suite on Python 3.11.
4. **Scientific interface — implemented, live integration unverified.** Added map/tracks, location SST, event comparisons, diagnostics, and downloads. NOAA access and UI rendering were not verified locally because Python is unavailable.
5. **Documentation and automation — implemented.** Added architecture, methods, limitations, setup, research questions, source metadata, and CI configuration. Screenshots remain pending a live application run.

## Initial design decisions

- NOAA OISST v2.1 is the primary SST product: daily, global 0.25° grid, 1981-09-01 onward. It blends satellite, ship, buoy, and Argo observations and interpolates gaps; therefore it is an analysed gridded product, not a set of direct local coastal measurements.
- NOAA IBTrACS v04r01 is the cyclone-track source. It is a multi-agency best-track archive with known inter-agency and historical caveats; track points and wind fields retain source values and units.
- Initial coastal reference points are named geographic query anchors, not monitoring stations. Nearest ocean grid-cell sampling will be labelled and reported as grid-cell data.
- Any relationship between cyclone metrics, SST, and coastal indicators is exploratory/descriptive. No causal language or unsupported coastal-impact indicators will be introduced.
- API-backed records are downloaded at runtime and cached locally by Streamlit; data versions, retrieval time, parameters, and citations will be visible/exported where practical.

## Verification approach

- Run `python -m pytest` after each code milestone as requested.
- Tests will use small synthetic fixtures only to verify code behaviour; fixtures will never be presented as environmental observations.
- Live endpoint access is an integration dependency and will be handled with actionable UI errors. The core tests remain offline and deterministic.
