# Building CoastalLens: Exploring Cyclones and Ocean Conditions Along India's Bay of Bengal Coast

*How curiosity about coastal environmental systems turned into an independent data science project using Python and NOAA datasets.*

I am a Computer Science graduate interested in data science, AI, and problems that exist outside a tutorial. I wanted to work with real scientific data and build a project where the engineering choices mattered to the result. Living in a coastal region made the Bay of Bengal a natural place to start.

## A question about two kinds of history

The question I started with was: how can historical cyclone activity and ocean conditions be made easier to explore together, especially along India's eastern coastline? The Bay of Bengal has a long record of tropical cyclones, and sea-surface temperature is one part of the ocean environment around those events. I did not set out to predict storms or explain their impacts. I wanted to build an interface where people could inspect the records and ask better questions.

## Finding NOAA data

For cyclone tracks, I chose NOAA's [IBTrACS](https://www.ncei.noaa.gov/products/international-best-track-archive), a multi-agency archive of historical tropical cyclone best tracks. For sea-surface temperature, I worked with [NOAA OISST v2.1](https://www.ncei.noaa.gov/products/optimum-interpolation-sst), a daily global 0.25-degree analysed product.

Those descriptions shaped the application. IBTrACS positions are retrospective best-track estimates with varying agency inputs and sampling. OISST is a blended and spatially interpolated grid product, not a thermometer reading at a coastal coordinate.

## The cyclone map came first

I built a Streamlit and Plotly view for North Indian Ocean tracks and coastal reference locations including Visakhapatnam, Kakinada, and Machilipatnam. Storm selection, year filtering, track positions, and available intensity values made the archive easier to inspect.

## The harder part was the SST pipeline

The dashboard was not the main engineering challenge. Retrieving and decoding the SST correctly was. I had to trace the NOAA ERDDAP endpoint, dataset identifier, variable, dimensions, coordinate order, date constraints, and longitude convention. Xarray matched a SciPy backend, but SciPy was absent from the Python environment. Adding an explicit backend and dependency addressed that environment error. Tests also exposed an edge case where squeezing a one-timestamp array removed its time dimension.

After decoding worked, another problem remained: the service returned structured rows but every SST was missing. The saved output showed dates and coordinates but no temperatures. A coastal cell may be land-masked in OISST, so the current code requests a small neighborhood and selects the nearest cell with valid SST. That change has offline tests, but live NOAA validation is still required. I will not present empty charts or generated values as observations.

## What the first research workflow can and cannot say

The prototype includes daily SST exploration, monthly and seasonal summaries, a 1991–2020 calendar-month anomaly calculation, and initial before/after event windows around a selected cyclone track point. These are descriptive tools. A nearby track point does not establish that the cyclone affected an SST cell. Seasonality, ocean dynamics, spatial resolution, missing observations, and track spacing all matter.

## What I learned

Scientific data engineering is part of the analysis, not a preliminary chore. Endpoint details, fill values, unit attributes, coordinate conventions, and environment dependencies determine whether a chart means anything. A clean-looking visualization cannot compensate for a broken extraction path.

## Current technology

Python, Streamlit, Plotly, Pandas, NumPy, Xarray, NetCDF4, SciPy, Requests, and Pytest.

## What I want to build next

My next step is to verify real OISST observations for each reference location and make the selected grid cell visible in the output. From there I want to improve event-window coverage and sensitivity checks, expand coastal locations carefully, and add reproducible research exports.

GitHub repository: **[add repository URL after publication]**  
Live app: **[add Streamlit URL after deployment and verification]**

CoastalLens is an evolving independent project at the intersection of software engineering, data science, and ocean environmental research. The work is still in progress, and documenting what remains uncertain is part of building it responsibly.
