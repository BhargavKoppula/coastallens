# Streamlit Community Cloud deployment guide

## Current readiness

- Entry point: `coastallens/app.py`.
- Python: project metadata requires Python 3.11 or newer. Choose Python 3.11 in Community Cloud.
- Dependencies: `requirements.txt` installs the project and development extras from `pyproject.toml`.
- Secrets: none are required; NOAA data access is public.
- `packages.txt`: not needed for the current wheel-based dependencies.
- Deployment: not yet performed or verified.

## Deploy

1. Push the project to a GitHub repository that you own or can administer. Confirm the repository contains `pyproject.toml`, `requirements.txt`, and `coastallens/app.py`.
2. Sign in to [Streamlit Community Cloud](https://share.streamlit.io/) with GitHub and authorize repository access.
3. Select **Create app** / **Deploy an app**.
4. Choose the `coastallens` repository, the branch containing the release, and `coastallens/app.py` as the main file path.
5. In advanced settings, choose Python 3.11 if offered. No secrets need to be entered.
6. Deploy. Watch build output and app logs for dependency installation and runtime errors.

## Troubleshooting

- **Missing dependency:** confirm `requirements.txt` is committed and includes `-e .[dev]`. The dependency list includes Streamlit, Xarray, NetCDF4, SciPy, and data libraries.
- **NOAA timeout or service error:** the app uses bounded retries and Streamlit caching. Check NOAA service availability and the error text. A response with rows but no valid SST is a data issue, not a successful scientific extraction.
- The app defaults to a one-year SST interval to keep its initial request bounded. Longer user-selected intervals can take longer at the upstream NOAA service.
- **Stale app code:** verify the deployed branch and commit, then restart/redeploy. Community Cloud detects updates to the selected branch and rebuilds.
- **Memory:** retrieval is constrained to a small time and location subset. Do not download global OISST files for point exploration.

## Updating

Commit and push changes to the configured branch. Community Cloud detects the repository update and rebuilds/redeploys the app. Inspect logs and then check the live app. A successful build is not the same as validation of live SST values.

Official service: [Streamlit Community Cloud](https://share.streamlit.io/). No live deployment URL is claimed.
