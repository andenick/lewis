"""P02: Harmonize the FRED trade panel to the site schema.

Input  : data/raw/fred_trade_observations.csv   (L02 output)
Output : data/final/fred_trade.csv

Site schema (long): date, year, value, series_id, category.
The site snapshot tagged every observation `category=trade`; this script
keeps that schema. FRED `.` missings already became NaN in L02 and are
dropped here, matching the deployed panel.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
RAW = HERE.parent / "data" / "raw" / "fred_trade_observations.csv"
OUT = HERE.parent / "data" / "final" / "fred_trade.csv"

FX_SERIES = {"DTWEXBGS", "DTWEXM", "DEXUSEU", "DEXCHUS", "DEXJPUS",
             "DEXUSUK", "DEXCAUS"}


def run() -> None:
    if not RAW.exists():
        raise SystemExit("P02: raw FRED file missing - run L02 first")
    df = pd.read_csv(RAW)
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["year"] = df["date"].dt.year
    # the deployed snapshot labels every series `trade`; the FX block is the
    # only other family present, so preserve that split for future use while
    # defaulting to the deployed label
    df["category"] = df["series_id"].map(
        lambda s: "fx" if s in FX_SERIES else "trade")
    df = df.dropna(subset=["date", "value"])
    df = df[["date", "year", "value", "series_id", "category"]]
    df = df.sort_values(["series_id", "date"])
    OUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT, index=False)
    print(f"P02: fred_trade.csv {df.shape[0]} rows, "
          f"{df.series_id.nunique()} series, {df.year.min():.0f}-{df.year.max():.0f}")


if __name__ == "__main__":
    run()
