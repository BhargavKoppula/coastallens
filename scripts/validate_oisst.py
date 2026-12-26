"""Independent live NOAA ERDDAP validation for one Bay of Bengal point.

Run: python scripts/validate_oisst.py
Writes an actual provider response to data/oisst_validation.csv.
"""

from datetime import date
from pathlib import Path

import pandas as pd

from coastallens.ingestion.noaa import load_oisst_point_series, oisst_grid_cell


def main() -> None:
    locations = {
        "Visakhapatnam": (17.6868, 83.2185),
        "Kakinada": (16.9891, 82.2475),
        "Machilipatnam": (16.1905, 81.1362),
    }
    outputs = []
    for name, (lat, lon) in locations.items():
        nominal_lat, nominal_lon = oisst_grid_cell(lat, lon)
        frame = load_oisst_point_series(lat, lon, date(2020, 1, 1), date(2020, 1, 31))
        grid_lat = frame["latitude"].iloc[0] if len(frame) else nominal_lat
        grid_lon = frame["longitude"].iloc[0] if len(frame) else nominal_lon
        frame.insert(0, "location", name)
        valid = frame["sst_c"].dropna()
        distance = frame["distance_km"].iloc[0] if len(frame) and "distance_km" in frame else None
        print(f"\n{name}: requested=({lat}, {lon}), selected_grid=({grid_lat}, {grid_lon}), distance_km={distance}")
        print(f"Dataset: NOAA OISST v2.1; variable: sst; units: °C; range: 2020-01-01..2020-01-31")
        print(f"Records={len(frame)}; valid={len(valid)}; missing={frame['sst_c'].isna().sum()}; "
              f"missing_pct={frame['sst_c'].isna().mean() * 100:.2f}%")
        if len(valid):
            print(f"min={valid.min():.3f}; max={valid.max():.3f}; mean={valid.mean():.3f}")
            print(frame.loc[frame["sst_c"].notna()].head(10).to_string(index=False))
        else:
            print("No valid observations; statistics unavailable.")
        outputs.append(frame)
    target = Path(__file__).resolve().parents[1] / "data" / "oisst_validation.csv"
    pd.concat(outputs, ignore_index=True).to_csv(target, index=False)
    print(f"\nSaved actual NOAA responses to {target}")
    print(f"Saved real NOAA response to {target}")


if __name__ == "__main__":
    main()
