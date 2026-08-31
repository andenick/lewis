"""L01: Fetch World Bank WDI indicators (no API key required).

Pulls the five World Development Indicators that back the site's six
World Bank datasets, for ALL economies, via the public World Bank API.

API docs : https://api.worldbank.org/v2/
Key      : none needed
License  : World Bank WDI, CC BY-4.0

Output   : data/raw/worldbank_wdi_long.csv
           columns: country, country_name, year, indicator_code,
                    indicator_name, value
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

import pandas as pd
import requests

BASE = "https://api.worldbank.org/v2"
HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"
OUT = DATA / "raw" / "worldbank_wdi_long.csv"

INDICATORS = {
    "BN.CAB.XOKA.CD": "Current_Account_USD",
    "BN.CAB.XOKA.GD.ZS": "Current_Account_pct_GDP",
    "NE.EXP.GNFS.CD": "Exports_Goods_Services_USD",
    "NE.IMP.GNFS.CD": "Imports_Goods_Services_USD",
    "NY.GDP.MKTP.CD": "GDP_Current_USD",
}


def fetch_indicator(indicator: str) -> pd.DataFrame:
    """Fetch one WDI indicator for all economies, all years (paginated)."""
    rows: list[dict] = []
    page = 1
    while True:
        r = requests.get(
            f"{BASE}/country/all/indicator/{indicator}",
            params={"format": "json", "per_page": 20000, "page": page},
            timeout=90,
        )
        r.raise_for_status()
        js = r.json()
        if not isinstance(js, list) or len(js) < 2 or js[1] is None:
            break
        meta, data = js[0], js[1]
        for d in data:
            iso3 = (d.get("countryiso3code") or "").strip()
            if not iso3:  # aggregate rows without ISO3 codes
                continue
            rows.append({
                "country": iso3,
                "country_name": (d.get("country") or {}).get("value"),
                "year": int(d["date"]) if d.get("date", "").isdigit() else None,
                "indicator_code": indicator,
                "indicator_name": INDICATORS[indicator],
                "value": d.get("value"),
            })
        if page >= meta.get("pages", 1):
            break
        page += 1
        time.sleep(0.3)  # be polite
    return pd.DataFrame(rows)


def run() -> None:
    DATA.mkdir(parents=True, exist_ok=True)
    frames = []
    for code in INDICATORS:
        for attempt in range(3):  # transient-error retries
            try:
                df = fetch_indicator(code)
                print(f"  WDI {code}: {len(df)} observations")
                frames.append(df)
                break
            except Exception as e:  # noqa: BLE001
                print(f"  WDI {code} attempt {attempt + 1} failed: {e}")
                if attempt == 2:
                    raise
                time.sleep(5)
    if not frames:
        print("L01: no data fetched - FAIL")
        sys.exit(1)
    out = pd.concat(frames, ignore_index=True).dropna(subset=["year"])
    OUT.parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(OUT, index=False)
    print(f"L01: wrote {len(out)} rows -> {OUT.relative_to(HERE.parent)}")


if __name__ == "__main__":
    run()
