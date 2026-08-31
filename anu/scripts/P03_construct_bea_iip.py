"""P03: Harmonize the BEA IIP panel to the site schema.

Input  : data/raw/bea_iip_observations.csv   (L03 output)
Output : data/final/bea_iip.csv

The deployed panel is the ALFRED-style long schema with per-series metadata
(title, units, frequency, seasonal adjustment, observation window, realtime
vintage). L03 already fetched those columns; this script only re-orders,
drops FRED `.` missings and sorts.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
RAW = HERE.parent / "data" / "raw" / "bea_iip_observations.csv"
OUT = HERE.parent / "data" / "final" / "bea_iip.csv"

COLS = ["date", "series_id", "value", "realtime_start", "realtime_end",
        "title", "frequency_short", "units_short",
        "seasonal_adjustment_short", "observation_start", "observation_end"]


def run() -> None:
    if not RAW.exists():
        raise SystemExit("P03: raw IIP file missing - run L03 first")
    df = pd.read_csv(RAW)
    df = df.dropna(subset=["value"])
    df = df[COLS].sort_values(["series_id", "date"])
    OUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT, index=False)
    n_years = pd.to_datetime(df["date"]).dt.year.nunique()
    print(f"P03: bea_iip.csv {df.shape[0]} rows, "
          f"{df.series_id.nunique()} series, {n_years} annual dates")


if __name__ == "__main__":
    run()
