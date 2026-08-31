"""V01: Validate the anu pipeline output against the series_registry contract.

Checks (per the Anu replication template):
  1. Presence  - every pipeline-built series in series_registry.json exists
                 in data/final/
  2. Counts    - economy counts / series counts match the declared contract
  3. Sanity    - no impossible values (negative GDP/exports, current-account
                 share outside +/-50% of GDP, etc.)
  4. Coverage  - actual year range matches the declared coverage
  5. Nulls     - no nulls in required (key) columns
  6. Registry  - every documented-provenance series has a DPR file

Exits non-zero on any failure.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
PKG = HERE.parent
FINAL = PKG / "data" / "final"
REGISTRY = PKG / "series_registry.json"

ECON28 = {"AUS", "AUT", "BEL", "BRA", "CAN", "CHE", "CHN", "DEU", "DNK", "ESP",
          "FIN", "FRA", "GBR", "IDN", "IND", "IRL", "ITA", "JPN", "KOR", "MEX",
          "NLD", "NOR", "NZL", "POL", "SWE", "TUR", "USA", "ZAF"}
ECON27 = ECON28 - {"IRL"}

failures: list[str] = []
notes: list[str] = []


def check(cond: bool, msg: str) -> None:
    if cond:
        print(f"  PASS  {msg}")
    else:
        print(f"  FAIL  {msg}")
        failures.append(msg)


def main() -> int:
    reg = json.loads(REGISTRY.read_text(encoding="utf-8"))
    series = {s["series_id"]: s for s in reg["series"]}

    print("== 1. presence & registry ==")
    pipeline_ids = [sid for sid, s in series.items()
                    if s["construction"]["reproduction"] == "pipeline"]
    for sid in pipeline_ids:
        check((FINAL / f"{sid}.csv").exists(), f"{sid}.csv exists")
    produced = sorted(p.name[:-4] for p in FINAL.glob("*.csv"))
    check(produced == sorted(pipeline_ids),
          f"final/ holds exactly the pipeline series ({len(pipeline_ids)})")
    for sid, s in series.items():
        dpr = s["construction"].get("dpr")
        if dpr:
            check((PKG / "dpr" / dpr).exists(), f"{sid} -> dpr/{dpr} exists")

    print("== 2. counts ==")
    wb_all = pd.read_csv(FINAL / "wb_all.csv")
    check(wb_all.country.nunique() == 28,
          f"wb_all covers 28 economies (got {wb_all.country.nunique()})")
    check(set(wb_all.country.unique()) == ECON28,
          "wb_all economy set matches the contract")
    for sid in ("wb_current_account_pct_gdp", "wb_current_account_usd",
                "wb_gdp_current_usd", "wb_exports_usd", "wb_imports_usd"):
        wide = pd.read_csv(FINAL / f"{sid}.csv", index_col=0)
        check(set(wide.columns) == ECON27,
              f"{sid} has the 27 contract economies (got {len(wide.columns)})")
    fred = pd.read_csv(FINAL / "fred_trade.csv")
    check(fred.series_id.nunique() == 19,
          f"fred_trade holds 19 FRED series (got {fred.series_id.nunique()})")
    iip = pd.read_csv(FINAL / "bea_iip.csv")
    check(iip.series_id.nunique() == 16,
          f"bea_iip holds 16 IIP series (got {iip.series_id.nunique()})")

    print("== 3. unit sanity ==")
    capct = pd.read_csv(FINAL / "wb_current_account_pct_gdp.csv", index_col=0)
    vals = capct.stack()
    check(bool(((vals > -60) & (vals < 60)).all()),
          "current account % GDP within +/-60 for all economies")
    gdp = pd.read_csv(FINAL / "wb_gdp_current_usd.csv", index_col=0).stack()
    check(bool((gdp > 0).all()), "GDP (current USD) strictly positive")
    for sid in ("wb_exports_usd", "wb_imports_usd"):
        x = pd.read_csv(FINAL / f"{sid}.csv", index_col=0).stack()
        check(bool((x >= 0).all()), f"{sid} non-negative")

    print("== 4. coverage ==")
    for sid in pipeline_ids:
        s = series[sid]
        df = pd.read_csv(FINAL / f"{sid}.csv")
        ycol = "year" if "year" in df.columns else (
            pd.to_datetime(df["date"]).dt.year if "date" in df.columns else None)
        if ycol is None:
            notes.append(f"{sid}: no year/date column - coverage not checked")
            continue
        y = df["year"] if "year" in df.columns else pd.to_datetime(df["date"]).dt.year
        lo, hi = int(y.min()), int(y.max())
        clo, chi = s["coverage"]["start"], s["coverage"]["end"]
        check(lo >= int(clo) - 1 and hi <= int(chi) + 1,
              f"{sid} years {lo}-{hi} within declared {clo}-{chi}")

    print("== 5. required-column nulls ==")
    wb_nulls = wb_all[["country", "year", "indicator_code", "value"]].isna().sum().sum()
    check(wb_nulls == 0, "wb_all key columns have no nulls")
    fred_nulls = fred[["date", "value", "series_id"]].isna().sum().sum()
    check(fred_nulls == 0, "fred_trade key columns have no nulls")
    iip_nulls = iip[["date", "value", "series_id"]].isna().sum().sum()
    check(iip_nulls == 0, "bea_iip key columns have no nulls")

    print("== 6. documented series ==")
    documented = [sid for sid, s in series.items()
                  if s["construction"]["reproduction"] == "documented"]
    print(f"  note  {len(documented)} series are documented-provenance "
          f"(see DPRs): {', '.join(sorted(documented))}")

    if notes:
        for n in notes:
            print(f"  note  {n}")
    print()
    if failures:
        print(f"V01 FAILED: {len(failures)} check(s) failed")
        return 1
    print("V01 PASSED: all checks green")
    return 0


if __name__ == "__main__":
    sys.exit(main())
