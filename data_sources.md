# Data sources and provenance

This inventory was checked against the linked provider documentation on 2026-12-25. The app does not ship environmental observations. Data are obtained from the provider at runtime, and failures are reported rather than replaced with invented values.

## NOAA OISST v2.1 — sea-surface temperature

- **Role:** Primary SST exploration product. An analysed, blended gridded product, not raw in-situ observations.
- **Provider / citation:** NOAA National Centers for Environmental Information (NCEI), Huang et al. (2020), *NOAA 0.25-degree Daily Optimum Interpolation Sea Surface Temperature (OISST), Version 2.1*, DOI [10.25921/RE9P-PT57](https://doi.org/10.25921/RE9P-PT57). Cite the subset and access date.
- **Access:** NCEI direct NetCDF download, THREDDS, ERDDAP, and AWS are listed on the [NCEI product page](https://www.ncei.noaa.gov/products/optimum-interpolation-sst). CoastalLens uses the NOAA ERDDAP final product [ncdcOisst21Agg](https://upwell.pfeg.noaa.gov/erddap/griddap/ncdcOisst21Agg.html) for bounded point/time queries; this avoids downloading global files.
- **Coverage / resolution:** Global, 1981-09-01 to present; 0.25° regular grid; daily. Preliminary data can be revised during the first days; the archive is expected complete after roughly two weeks.
- **Variables / units:** `sst` in °C; commonly available uncertainty field is an estimated error standard deviation in °C; quality/ice fields are product-specific. The implementation records requested variables and does not silently convert units.
- **Construction and missingness:** Combines bias-adjusted satellite, ship, buoy, and Argo observations. Optimal interpolation fills spatial gaps to create a spatially complete map. A non-null cell is not a direct observation at the named coastal point, and coastal land/sea masks and 0.25° cells limit nearshore representativeness. Product documentation notes input/platform changes, particularly from 2016.
- **License / attribution:** The NOAA ERDDAP metadata states the data may be used and redistributed for free, with a disclaimer that they may contain inaccuracies and are not intended for legal use. Retain NOAA/NCEI attribution and DOI; do not imply a warranty or legal fitness.

## NOAA IBTrACS v04r01 — tropical cyclone best tracks

- **Role:** Historical cyclone position/time/track attributes.
- **Provider / citation:** NOAA NCEI, Gahtan et al. (2024), *International Best Track Archive for Climate Stewardship (IBTrACS) Project, Version 4r01*, DOI [10.25921/82ty-9e16](https://doi.org/10.25921/82ty-9e16); also cite Knapp et al. (2010), DOI [10.1175/2009BAMS2755.1](https://doi.org/10.1175/2009BAMS2755.1).
- **Access:** NCEI publishes NetCDF, CSV, and shapefile data, plus basin subsets, from the [IBTrACS page](https://www.ncei.noaa.gov/products/international-best-track-archive). CoastalLens requests the North Indian Ocean (`NI`) CSV subset from the provider's current v04r01 endpoint and parses missing CSV fields as missing.
- **Coverage / resolution:** Global archive; basin subset includes North Indian Ocean storms. Best-track timestamps and point spacing vary by storm, agency, and era; do not assume uniform temporal sampling. Archive updates about three times weekly.
- **Variables / units:** Storm identifier/name, UTC timestamp, latitude/longitude, basin, and agency wind/pressure fields where available. Wind fields can differ by agency; original IBTrACS columns and documented units are retained. Map tracks do not interpolate positions between reported points.
- **Quality issues:** Multi-agency archive with differing practices; early records have known storm-matching errors (NCEI specifically flags some pre-1950 cases). Recent values may be provisional. A storm's best track is a retrospective estimate, not a continuous observed trajectory.
- **License / attribution:** Publicly available archive; NCEI requires/requests citation and recommends voluntary user registration. No separate license is stated on the product page. Keep NOAA/NCEI attribution, version, DOI, and access date.

## Coastal reference locations

Initial locations (Visakhapatnam, Kakinada, Machilipatnam, and Chennai) are approximate city reference coordinates used to select the nearest OISST grid cell and center map views. They are not official monitoring stations and do not imply a local instrument measurement. The coordinates are visible in `coastallens/locations.py` and are user-selectable. A sampled OISST value is always labelled as a 0.25° grid-cell analysis.

## Candidate sources not yet used as coastal indicators

- **NASA POWER:** Public API offers point time series, but meteorological variables derive from MERRA-2/GEOS-IT and are model/reanalysis products; original spatial resolutions vary. It can be added later for explicitly named atmospheric covariates. [NASA POWER API docs](https://power.larc.nasa.gov/docs/tutorials/service-data-request/api/) and [data FAQ](https://power.larc.nasa.gov/docs/faqs/data/).
- **ERA5:** Public Copernicus Climate Data Store reanalysis, hourly, global, 0.25° atmospheric grid, 1940 onward. Model-assimilated reanalysis, not direct local observation. Access via CDS account/API; not included in the initial app due credential/configuration and added interpretation requirements. [Copernicus documentation](https://climate.copernicus.eu/climate-reanalysis).
- **INCOIS Ocean State Forecast:** Provides model-based ocean forecasts and ingests observations; forecast service is not a consistent historical coastal-impact indicator. No forecast values are included in this historical analysis. [INCOIS service description](https://incois.gov.in/site/services/osf.jsp).

## Scope and honest interpretation

No coastal-impact indicator (such as surge, inundation, erosion, or damage) is included until a documented, accessible, historically consistent source with clear units, coverage, and access terms is selected. Analyses are descriptive and exploratory; spatial/temporal co-occurrence does not establish causation.
