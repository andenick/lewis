"""L03: Fetch the U.S. International Investment Position series (`bea_iip`).

The site's IIP dataset is the 16 BEA international-investment-position
annual series, redistributed by FRED (series IDs IIP*). A free FRED API
key is required.

API docs : https://fred.stlouisfed.org/docs/fred/
Key      : FRED_API_KEY env var (free: https://fred.stlouisfed.org/docs/api/api_key.html)
Source   : U.S. Bureau of Economic Analysis, International Investment Position
License  : BEA data are U.S. government works (public domain); FRED terms apply

Output   : data/raw/bea_iip_observations.csv
           columns: date, series_id, value, realtime_start, realtime_end,
                    title, frequency_short, units_short,
                    seasonal_adjustment_short, observation_start,
                    observation_end
"""
from __future__ import annotations

import os
import sys
import time
from pathlib import Path

import pandas as pd
import requests

OBS = "https://api.stlouisfed.org/fred/series/observations"
INFO = "https://api.stlouisfed.org/fred/series"
HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "data" / "raw" / "bea_iip_observations.csv"

SERIES = [
    "IIPASSEA", "IIPDIREAMVA", "IIPDIRELMVA", "IIPFINAAGA", "IIPFINALGA",
    "IIPFINANCNA", "IIPLIABA", "IIPNETINA", "IIPOTHEAA", "IIPOTHELA",
    "IIPPORTAA", "IIPPORTLA", "IIPRESEA", "IIPUSASSA", "IIPUSLIAA", "IIPUSNETIA",
]


def _get(url: str, key: str, extra: dict) -> dict:
    r = requests.get(url, params={"api_key": key, "file_type": "json", **extra}, timeout=90)
    r.raise_for_status()
    js = r.json()
    if js.get("error_message"):
        raise RuntimeError(f"FRED error: {js['error_message']}")
    return js


def _fetch_series(fred_id: str, key: str) -> pd.DataFrame:
    obs = _get(OBS, key, {"series_id": fred_id}).get("observations", [])
    df = pd.DataFrame(obs)
    if df.empty:
        return df
    df["series_id"] = fred_id  # observation rows don't echo the series id
    df["value"] = pd.to_numeric(df["value"].replace(".", None), errors="coerce")
    info = _get(INFO, key, {"series_id": fred_id}).get("seriess", [{}])[0]
    for col in ("title", "frequency_short", "units_short",
                "seasonal_adjustment_short", "observation_start", "observation_end",
                "realtime_start", "realtime_end"):
        df[col] = info.get(col)
    return df


def run() -> None:
    key = os.environ.get("FRED_API_KEY", "").strip()
    if not key:
        print("L03: FRED_API_KEY is not set. Get a free key at")
        print("     https://fred.stlouisfed.org/docs/api/api_key.html")
        sys.exit(1)
    frames = []
    for fred_id in SERIES:
        for attempt in range(3):
            try:
                df = _fetch_series(fred_id, key)
                print(f"  IIP {fred_id}: {len(df)} observations")
                if not df.empty:
                    frames.append(df)
                break
            except Exception as e:  # noqa: BLE001
                print(f"  IIP {fred_id} attempt {attempt + 1} failed: {e}")
                if attempt == 2:
                    raise
                time.sleep(5)
    if not frames:
        print("L03: no data fetched - FAIL")
        sys.exit(1)
    cols = ["date", "series_id", "value", "realtime_start", "realtime_end",
            "title", "frequency_short", "units_short",
            "seasonal_adjustment_short", "observation_start", "observation_end"]
    out = pd.concat(frames, ignore_index=True)[cols]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(OUT, index=False)
    print(f"L03: wrote {len(out)} rows -> {OUT.relative_to(HERE.parent)}")


if __name__ == "__main__":
    run()
