"""CoastalLens Streamlit application."""

from datetime import date, timedelta

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from coastallens.analysis.anomalies import monthly_anomalies
from coastallens.analysis.comparison import event_window_summary, nearest_track_time
from coastallens.ingestion.noaa import DataSourceError, load_ibtracs, load_oisst_point_series
from coastallens.locations import LOCATIONS
from coastallens.processing.quality import missingness_report, monthly_sst

st.set_page_config(page_title="CoastalLens | Bay of Bengal", page_icon="🌊", layout="wide")
st.markdown("""<style>
.stApp { background: #f4f8f8; color: #17313b; }
[data-testid="stMetric"] { background: white; border: 1px solid #d4e2e3; padding: .7rem; border-radius: .5rem; }
h1, h2, h3 { color: #123b4a; }
</style>""", unsafe_allow_html=True)


@st.cache_data(ttl=86400, show_spinner=False)
def cached_tracks():
    return load_ibtracs()


@st.cache_data(ttl=21600, show_spinner=False)
def cached_sst(lat, lon, start, end):
    return load_oisst_point_series(lat, lon, start, end)


st.title("CoastalLens")
st.caption("Bay of Bengal coastal environmental intelligence · research prototype")
st.info(
    "SST is NOAA OISST v2.1 analysed 0.25° grid-cell data, built from multiple observing systems with spatial interpolation. "
    "Coastal reference points are not monitoring stations. Cyclone tracks are NOAA IBTrACS best-track records. "
    "Descriptive comparisons do not establish causation.", icon="ℹ️")

with st.sidebar:
    st.header("Explore")
    location = st.selectbox("Coastal reference location", LOCATIONS,
                            format_func=lambda x: f"{x.name} · {x.region}")
    today = date.today()
    default_start = max(date(1981, 9, 1), today - timedelta(days=365 * 5))
    date_range = st.date_input("SST date range (daily)",
                               value=(default_start, today - timedelta(days=21)),
                               min_value=date(1981, 9, 1), max_value=today)
    st.caption("Recent preliminary OISST values may be revised; final archive values are generally available after about two weeks.")

if not isinstance(date_range, (tuple, list)) or len(date_range) != 2:
    st.warning("Choose both a start and end date.")
    st.stop()
start, end = date_range
if start > end:
    st.error("Start date must not be after end date.")
    st.stop()

tracks = None
sst = None
with st.spinner("Requesting data from NOAA public services…"):
    try:
        tracks = cached_tracks()
    except DataSourceError as exc:
        st.error(f"Cyclone data unavailable: {exc}")
    try:
        sst = cached_sst(location.latitude, location.longitude, start, end)
    except (DataSourceError, ValueError) as exc:
        st.error(f"SST data unavailable: {exc}")

if tracks is not None:
    track_time = tracks["ISO_TIME"]
    track_subset = tracks[(track_time >= pd.Timestamp(start, tz="UTC")) &
                          (track_time < pd.Timestamp(end + timedelta(days=1), tz="UTC"))].copy()
else:
    track_subset = pd.DataFrame()

tab_map, tab_sst, tab_events, tab_quality = st.tabs(
    ["Map & cyclone tracks", "SST time series", "Event comparison", "Data quality"])

with tab_map:
    st.subheader("Bay of Bengal and North Indian Ocean tracks")
    fig = go.Figure()
    if not track_subset.empty:
        years = sorted(track_subset["ISO_TIME"].dt.year.dropna().unique())
        year = st.selectbox("Track year", years, index=len(years) - 1)
        year_tracks = track_subset[track_subset["ISO_TIME"].dt.year == year]
        storm_options = year_tracks.groupby("SID", sort=False).first().reset_index()
        selected_sid = st.selectbox(
            "Storm", storm_options["SID"],
            format_func=lambda sid: (
                f"{storm_options.loc[storm_options.SID == sid, 'NAME'].iloc[0]} · {sid}"
                if "NAME" in storm_options and pd.notna(storm_options.loc[storm_options.SID == sid, "NAME"].iloc[0])
                and str(storm_options.loc[storm_options.SID == sid, "NAME"].iloc[0]).strip()
                else f"Unnamed · {sid}"
            ), key="map_storm")
        storm = year_tracks[year_tracks["SID"] == selected_sid].sort_values("ISO_TIME")
        storm_name = (str(storm["NAME"].dropna().iloc[0]) if "NAME" in storm and storm["NAME"].notna().any()
                      else f"Unnamed · {selected_sid}")
        wind = pd.to_numeric(storm.get("WMO_WIND"), errors="coerce") if "WMO_WIND" in storm else pd.Series(index=storm.index, dtype=float)
        fig.add_trace(go.Scattergeo(
            lon=storm["LON"], lat=storm["LAT"], mode="lines+markers", name=storm_name,
            line={"width": 2, "color": "#007c91"},
            marker={"size": 6, "color": wind, "colorscale": "YlOrRd", "showscale": True,
                    "colorbar": {"title": "WMO wind<br>(kt)"}},
            customdata=storm[["ISO_TIME"]].astype(str),
            hovertemplate="%{fullData.name}<br>%{lat:.2f}°N, %{lon:.2f}°E<br>%{customdata[0]}<br>Wind color: kt<extra></extra>"))
        st.caption(f"{storm_name} · {selected_sid} · {len(storm)} reported positions · {storm['ISO_TIME'].min()} to {storm['ISO_TIME'].max()} UTC")
    fig.add_trace(go.Scattergeo(
        lon=[x.longitude for x in LOCATIONS], lat=[x.latitude for x in LOCATIONS], mode="markers+text",
        text=[x.name for x in LOCATIONS], textposition="top center",
        marker={"size": 8, "color": "#006d77"}, name="Reference locations"))
    fig.update_geos(lonaxis_range=[78, 96], lataxis_range=[5, 23], showcountries=True,
                    showcoastlines=True, coastlinecolor="#5e8187", landcolor="#e5ece8",
                    showocean=True, oceancolor="#dceef2", projection_type="natural earth")
    fig.update_layout(height=560, margin={"l": 0, "r": 0, "t": 10, "b": 0},
                      legend_title="Storm / sites", font={"color": "#17313b"})
    st.plotly_chart(fig, use_container_width=True)
    st.caption(f"Best-track points from {start} through {end}. Lines connect reported points only; they do not show a continuous observed path.")
    if not track_subset.empty:
        st.download_button("Download filtered IBTrACS CSV", track_subset.to_csv(index=False).encode(),
                           "ibtracs_north_indian_ocean_subset.csv", "text/csv")

with tab_sst:
    st.subheader(f"Daily SST · {location.name} reference point")
    if sst is not None and not sst.empty:
        valid_count = int(sst["sst_c"].notna().sum())
        if valid_count == 0:
            st.error(f"Critical data issue: NOAA returned {len(sst):,} records but zero valid SST observations. No SST chart or event statistic is shown.")
        else:
            st.metric("Valid daily observations", f"{valid_count:,}", "°C · nearest 0.25° grid cell")
        chart = px.line(sst, x="time", y="sst_c",
                        labels={"time": "Date (UTC)", "sst_c": "Analysed SST (°C)"},
                        title="NOAA OISST v2.1 daily analysed SST")
        chart.update_traces(line_color="#007c91", connectgaps=False)
        chart.update_layout(height=440, title_x=0.02, hovermode="x unified")
        if valid_count:
            st.plotly_chart(chart, use_container_width=True)
        st.download_button("Download SST CSV", sst.to_csv(index=False).encode(),
                           f"oisst_{location.name.lower()}_{start}_{end}.csv", "text/csv")
        if valid_count:
            st.download_button("Download chart (HTML)", chart.to_html(include_plotlyjs="cdn").encode(),
                               "coastallens_sst_chart.html", "text/html")
        st.caption("Source: NOAA NCEI OISST v2.1, daily 0.25° analysis; SST is in °C. Values are spatially interpolated, not local instrument readings.")
        if valid_count:
            st.caption(f"Selected grid cell: {sst['latitude'].iloc[0]:.3f}°N, {sst['longitude'].iloc[0]:.3f}°E · dates: {sst['time'].min().date()} to {sst['time'].max().date()} · missing SST: {sst['sst_c'].isna().sum()}/{len(sst)}")
    else:
        st.warning("No SST records are currently available for this selection.")

with tab_events:
    st.subheader("Cyclone and SST event-window comparison")
    st.write("The nearest reported best-track point to the reference coordinate anchors a descriptive before/after SST window.")
    st.warning("This is temporal co-occurrence only. It does not estimate cyclone effects or establish causation; track spacing, grid resolution, seasonality, and confounding conditions matter.")
    if tracks is not None and sst is not None and sst["sst_c"].notna().any() and not tracks.empty:
        storm_rows = tracks.dropna(subset=["SID", "ISO_TIME"]).groupby("SID").agg(
            name=("NAME", "first") if "NAME" in tracks else ("SID", "first"),
            first_time=("ISO_TIME", "min"), last_time=("ISO_TIME", "max")).reset_index()
        storm_rows = storm_rows[(storm_rows["first_time"] <= pd.Timestamp(end, tz="UTC")) &
                                (storm_rows["last_time"] >= pd.Timestamp(start, tz="UTC"))]
        if len(storm_rows):
            selected_sid = st.selectbox(
                "Storm", storm_rows["SID"],
                format_func=lambda sid: f"{storm_rows.loc[storm_rows.SID == sid, 'name'].iloc[0]} ({sid})")
            window_days = st.slider("Window length on each side (days)", 7, 60, 30)
            storm = tracks[(tracks["SID"] == selected_sid) &
                           (tracks["ISO_TIME"] >= pd.Timestamp(start, tz="UTC")) &
                           (tracks["ISO_TIME"] < pd.Timestamp(end + timedelta(days=1), tz="UTC"))]
            event_time = nearest_track_time(storm, location.latitude, location.longitude)
            if event_time is None:
                st.info("No usable reported track positions for this storm.")
            else:
                comparison = event_window_summary(sst, event_time, window_days)
                st.caption(f"Nearest reported track point: {event_time} UTC. Windows use daily SST records loaded above.")
                st.dataframe(comparison, hide_index=True, use_container_width=True)
                st.download_button("Download event comparison CSV", comparison.to_csv(index=False).encode(),
                                   "event_sst_window_summary.csv", "text/csv")
        else:
            st.info("No storms overlap the selected date range.")

with tab_quality:
    st.subheader("Missing data and provenance")
    if sst is not None:
        st.markdown("**SST response fields**")
        st.write({"retrieved_records": len(sst), "valid_sst_observations": int(sst["sst_c"].notna().sum()),
                  "missing_sst": int(sst["sst_c"].isna().sum()),
                  "invalid_sst_values": int(sst.get("sst_invalid", pd.Series(False, index=sst.index)).sum()),
                  "dataset": "NOAA NCEI OISST v2.1", "unit": "°C"})
        st.dataframe(missingness_report(sst), hide_index=True, use_container_width=True)
        monthly = monthly_sst(sst)
        st.markdown("**Monthly aggregation**")
        st.dataframe(monthly, hide_index=True, use_container_width=True)
        if not monthly.empty:
            st.caption("Monthly means use valid daily grid values only. `valid_days` shows incomplete months; no imputation is applied.")
            seasonal = monthly.copy()
            seasonal["month_number"] = pd.to_datetime(seasonal["month"]).dt.month
            seasonal["season"] = seasonal["month_number"].map(
                {12: "DJF", 1: "DJF", 2: "DJF", 3: "MAM", 4: "MAM", 5: "MAM",
                 6: "JJA", 7: "JJA", 8: "JJA", 9: "SON", 10: "SON", 11: "SON"})
            st.markdown("**Seasonal mean of monthly means**")
            st.dataframe(seasonal.groupby("season", as_index=False).agg(
                mean_sst_c=("sst_mean_c", "mean"), contributing_months=("month", "count")),
                hide_index=True, use_container_width=True)
            st.markdown("**Daily SST anomaly**")
            try:
                baseline = cached_sst(location.latitude, location.longitude, date(1991, 1, 1), date(2020, 12, 31))
                anomaly = monthly_anomalies(pd.concat([baseline, sst], ignore_index=True))
                anomaly = anomaly[anomaly["time"].between(pd.Timestamp(start, tz="UTC"),
                                                          pd.Timestamp(end + timedelta(days=1), tz="UTC"))]
                st.caption("Baseline: NOAA OISST 1991–2020 calendar-month mean from the same grid cell. Missing baseline months remain missing.")
                anomaly_chart = px.line(anomaly, x="time", y="anomaly_c", labels={
                    "time": "Date (UTC)", "anomaly_c": "SST anomaly (°C)"},
                    title="Daily SST anomaly from 1991–2020 calendar-month mean")
                anomaly_chart.update_traces(line_color="#9a4c2f", connectgaps=False)
                st.plotly_chart(anomaly_chart, use_container_width=True)
            except DataSourceError as exc:
                st.warning(f"Could not retrieve the 1991–2020 anomaly baseline: {exc}")
    if tracks is not None:
        st.markdown("**Filtered track field missingness**")
        if not track_subset.empty:
            fields = [c for c in ["SID", "ISO_TIME", "LAT", "LON", "WMO_WIND", "USA_WIND"] if c in track_subset]
            st.dataframe(missingness_report(track_subset[fields]), hide_index=True, use_container_width=True)
        else:
            st.caption("No track rows in the selected period.")
    st.markdown("Sources: [NOAA OISST v2.1](https://doi.org/10.25921/RE9P-PT57) · [NOAA IBTrACS v04r01](https://doi.org/10.25921/82ty-9e16). See `data_sources.md` for coverage, units, access, and caveats.")
