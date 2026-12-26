# The CoastalLens project story

## The beginning

I am a Computer Science graduate interested in data science, AI, and real-world environmental problems. I wanted to move beyond conventional tutorial projects and build something that works with actual scientific datasets. Living in a coastal region made the Bay of Bengal a natural area of interest. The recurring cyclone activity and changing ocean conditions made me curious about how historical records could be explored together.

## The question

The question behind CoastalLens is: **How can historical cyclone activity and ocean conditions be made more accessible for exploration and analysis, especially along India's eastern coastline?**

## Finding the data

I began with NOAA's IBTrACS archive, which brings together historical tropical cyclone best tracks from multiple agencies. I then worked on integrating NOAA OISST v2.1, a daily gridded sea-surface temperature analysis. The products have different meanings: IBTrACS is a retrospective track archive, while OISST is a blended and spatially analysed temperature field. A coastal reference coordinate is not an instrument station.

## The engineering work

The data pipeline turned out to be more demanding than drawing the dashboard. I had to understand the NOAA ERDDAP endpoint, dataset identifier, variable names, dimensions, coordinate order, and the product's 0–360° longitude convention. The NetCDF response required an Xarray backend that was not present in the active Python environment. Making the dependency explicit fixed that environment error, while testing exposed an additional one-record scalar edge case.

The first structured response still contained no valid SST values. The saved output showed dates and coordinates but missing temperatures for every requested day. That evidence shifted the investigation toward coastal land masking: the nearest grid centre may not contain ocean SST. The current retrieval requests a small neighborhood and chooses the nearest cell with valid data, while keeping missing values visible if no valid cell is found. This adjustment has offline tests, but it still needs successful live NOAA verification before I can say the SST workflow is validated.

Other engineering concerns include request timeouts, bounded retries, small spatial/temporal queries, cache keys, missing observations, and preserving source/version metadata. The goal is to fail clearly rather than fill gaps with plausible-looking numbers.

## The current application

The Streamlit prototype includes a Bay of Bengal cyclone map, year and storm selection, track positions and intensity coloring where values exist, coastal reference locations, SST time-series and summary code, initial event-window comparisons, anomaly calculations, and data-quality reporting. Some are implemented but experimental: in particular, the SST and event workflows depend on verifying valid live NOAA observations. I do not treat an HTTP success or a non-empty response as proof that usable measurements were extracted.

## Scientific responsibility

CoastalLens needs to distinguish actual valid values from missing values; analysed grid-cell estimates from direct coastal observations; descriptive comparison from causation; and historical exploration from prediction. A cyclone passing near a reference coordinate does not prove it affected the selected SST cell. OISST's 0.25° spatial support, track spacing, seasonal variation, and other environmental processes all limit interpretation.

## What comes next

Next I want to complete independent SST validation, document the chosen grid cells, improve cyclone-associated event comparisons, extend coastal coverage carefully, and support reproducible research exports. I also want the documentation to make the data's provenance and caveats as easy to inspect as the charts.

CoastalLens is an evolving independent project at the intersection of software engineering, data science, and ocean environmental research.
