"""L02: Fetch the FRED/ALFRED U.S. external-sector series behind `fred_trade`.

Pulls the 19 FRED series in the site's trade & exchange-rate panel via the
public FRED API. A free API key is required.

API docs : https://fred.stlouisfed.org/docs/api/fred/series/observations
Key      : FRED_API_KEY env var (free: https://fred.stlouisfed.org/docs/api/api_key.html)
License  : Federal Reserve Economic Data (FRED), St. Louis Fed terms of use

Output   : data/raw/fred_trade_observations.csv
           columns: date, value, series_id, realtime_start, realtime_end
"""
from __future__ import annotations

import os
import sys
import time
from pathlib import Path

import pandas as pd
import requests

BASE = "https://api.stlouisfed.org/fred/series/observations"
HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "data" / "raw" / "fred_trade_observations.csv"

# The full series set of the site's fred_trade panel (US trade & FX).
SERIES = {
    # --- trade balances & flows (BEA via FRED) ---
    "BOPGSTB": "Balance on goods and services (monthly, SA)",
    "BOPGTB": "Balance on goods (monthly)",
    "BOPTIMP": "Imports of goods and services (monthly)",
    "BOPTEXP": "Exports of goods and services (monthly)",
    "IMPGS": "Imports of goods and services (monthly, Census)",
    "EXPGS": "Exports of goods and services (monthly, Census)",
    "XTEXVA01USQ188S": "Exports: value added (quarterly, OECD)",
    "XTIMVA01USQ188S": "Imports: value added (quarterly, OECD)",
    "IEAXGS": "Exports of goods & services (annual, BEA)",
    "IEAMGS": "Imports of goods & services (annual, BEA)",
    "BOPBCA": "Balance on current account",
    "NETFI": "Net foreign investment",
    # --- exchange rates ---
    "DTWEXBGS": "Broad dollar index, goods & services",
    "DTWEXM": "Trade-weighted dollar index, major currencies",
    "DEXUSEU": "USD/EUR exchange rate",
    "DEXCHUS": "USD/CNY exchange rate",
    "DEXJPUS": "USD/JPY exchange rate",
    "DEXUSUK": "USD/GBP exchange rate",
    "DEXCAUS": "USD/CAD exchange rate",
}


def _fetch_one(fred_id: str, key: str) -> pd.DataFrame:
    r = requests.get(
        BASE,
        params={"series_id": fred_id, "api_key": key, "file_type": "json"},
        timeout=90,
    )
    r.raise_for_status()
    js = r.json()
    if "error_message" in js and js.get("error_message"):
        raise RuntimeError(f"FRED error for {fred_id}: {js['error_message']}")
    obs = js.get("observations", [])
    df = pd.DataFrame(obs)
    if df.empty:
        return df
    df["series_id"] = fred_id  # observation rows don't echo the series id
    df["value"] = pd.to_numeric(df["value"].replace(".", None), errors="coerce")
    return df[["date", "value", "series_id", "realtime_start", "realtime_end"]]


def run() -> None:
    key = os.environ.get("FRED_API_KEY", "").strip()
    if not key:
        print("L02: FRED_API_KEY is not set. Get a free key at")
        print("     https://fred.stlouisfed.org/docs/api/api_key.html")
        sys.exit(1)
    frames = []
    for fred_id, label in SERIES.items():
        for attempt in range(3):
            try:
                df = _fetch_one(fred_id, key)
                print(f"  FRED {fred_id} ({label}): {len(df)} observations")
                if not df.empty:
                    frames.append(df)
                break
            except Exception as e:  # noqa: BLE001
                print(f"  FRED {fred_id} attempt {attempt + 1} failed: {e}")
                if attempt == 2:
                    raise
                time.sleep(5)
    if not frames:
        print("L02: no data fetched - FAIL")
        sys.exit(1)
    out = pd.concat(frames, ignore_index=True)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(OUT, index=False)
    print(f"L02: wrote {len(out)} rows -> {OUT.relative_to(HERE.parent)}")


if __name__ == "__main__":
    run()
