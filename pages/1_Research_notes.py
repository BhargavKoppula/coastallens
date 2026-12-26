"""Scientific context and source caveats page."""

import streamlit as st

st.set_page_config(page_title="Research notes | CoastalLens", layout="wide")
st.title("Research notes and interpretation")
st.markdown("""
### Questions this prototype supports

- How do daily analysed SST seasonal patterns differ among selected reference grid cells?
- When do reported North Indian Ocean cyclone tracks occur near those reference points?
- How sensitive are simple before/after SST summaries to event-window length and missing daily values?

### What the values mean

NOAA OISST v2.1 is a blended, bias-adjusted, spatially interpolated Level 4 analysis on a daily 0.25° grid. A value is not a direct reading at a coastal station. NOAA IBTrACS combines agency best tracks; reported point spacing and wind estimates vary across storms and time.

Event-window summaries describe temporal co-occurrence only. They are not estimates of cyclone effects. Monsoon seasonality, currents, tides, bathymetry, storm characteristics, and other factors can influence SST and coastal conditions.

### Data sources

See the repository's `data_sources.md` for provider access routes, citation guidance, spatial and temporal coverage, units, and known limitations. No coastal-impact outcome is included.
""")
