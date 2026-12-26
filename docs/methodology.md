# Methodology

## Spatial and temporal sampling

The current reference coordinates are Visakhapatnam, Kakinada, Machilipatnam, and Chennai. They are simple map/query anchors, not named observing stations. SST uses the nearest grid cell available in NOAA OISST v2.1, whose nominal grid is 0.25° and whose daily timestamps are UTC. A grid cell may be several tens of kilometres across and can mix offshore conditions; nearshore representativeness depends on coastline geometry and the product mask.

IBTrACS North Indian Ocean positions retain their provider time and coordinates. The map joins successive reported positions for display; no interpolated intermediate positions are created. For an event comparison, the nearest reported point to the selected geographic anchor is chosen by equirectangular distance (degrees converted approximately to kilometres at the anchor latitude). This is a simple selection rule, not a measure of storm impact or closest approach over a continuous trajectory.

## SST summaries

Daily SST values are plotted in °C. Monthly means use available non-missing daily SST values, without interpolation or imputation; each month includes `valid_days`. Event windows are half-open intervals: `before` is `[event - N days, event)` and `after` is `[event, event + N days)`. The comparison reports each window's mean and valid day count. The currently loaded date range must contain the event windows for complete comparison; users should inspect counts and boundary dates.

## Interpretation

OISST is a Level 4 analysed product: it combines observations from multiple systems and interpolates/extrapolates a smoothed field. It is not independent of its input observations, does not supply a coastal station record, and includes product-specific error estimates. IBTrACS is a retrospective multi-agency best-track compilation whose sampling and wind estimates vary. A before/after SST contrast is descriptive temporal alignment only. Seasonality, storm intensity and translation, ocean currents, monsoon variability, bathymetry, tides, and product construction are potential confounders or sources of uncertainty. No causal model or causal claim is made.

## Reproduction

Install dependencies from `requirements.txt`, run `streamlit run coastallens/app.py`, and record reference point, dates, selected storm, event-window length, access date, and provider product version. Export the source data and summary CSVs used. Run `python -m pytest` for deterministic transformation checks. See `data_sources.md` for citations and detailed source metadata.
