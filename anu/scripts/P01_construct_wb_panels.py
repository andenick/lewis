"""P01: Build the six World Bank datasets from the raw WDI pull.

Input  : data/raw/worldbank_wdi_long.csv                (L01 output)

Output : data/final/wb_all.csv                          (long, 28 economies)
         data/final/wb_current_account_pct_gdp.csv      (wide, 27 economies)
         data/final/wb_current_account_usd.csv          (wide, 27 economies)
         data/final/wb_gdp_current_usd.csv              (wide, 27 economies)
         data/final/wb_exports_usd.csv                  (wide, 27 economies)
         data/final/wb_imports_usd.csv                  (wide, 27 economies)

The site's `wb_all` panel covers 2000-2024 for 28 economies; the five wide
per-indicator panels cover the same years for 27 economies (no IRL). Both
economy sets are fixed lists so the output is reproducible even if the World
Bank adds economies.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
RAW = HERE.parent / "data" / "raw" / "worldbank_wdi_long.csv"
FINAL = HERE.parent / "data" / "final"

YEARS = (2000, 2024)

# wb_all economies (28) - as first collected 2025-10-06
ECON28 = ["AUS", "AUT", "BEL", "BRA", "CAN", "CHE", "CHN", "DEU", "DNK", "ESP",
          "FIN", "FRA", "GBR", "IDN", "IND", "IRL", "ITA", "JPN", "KOR", "MEX",
          "NLD", "NOR", "NZL", "POL", "SWE", "TUR", "USA", "ZAF"]
# wide-panel economies (27) = ECON28 minus IRL, alphabetical
ECON27 = sorted(set(ECON28) - {"IRL"})

WIDE_FILES = {
    "BN.CAB.XOKA.GD.ZS": "wb_current_account_pct_gdp.csv",
    "BN.CAB.XOKA.CD": "wb_current_account_usd.csv",
    "NY.GDP.MKTP.CD": "wb_gdp_current_usd.csv",
    "NE.EXP.GNFS.CD": "wb_exports_usd.csv",
    "NE.IMP.GNFS.CD": "wb_imports_usd.csv",
}


def run() -> None:
    if not RAW.exists():
        raise SystemExit("P01: raw WDI file missing - run L01 first")
    df = pd.read_csv(RAW)
    FINAL.mkdir(parents=True, exist_ok=True)

    # -- wb_all: long panel, 28 economies, 2000-2024 ----------------------
    wb_all = df[(df.country.isin(ECON28))
                & df.year.between(*YEARS)
                & df.value.notna()]
    wb_all = wb_all[["country", "country_name", "year",
                     "indicator_code", "indicator_name", "value"]]
    wb_all = wb_all.sort_values(["country", "indicator_code", "year"])
    wb_all.to_csv(FINAL / "wb_all.csv", index=False)
    print(f"P01: wb_all.csv {wb_all.shape[0]} rows, "
          f"{wb_all.country.nunique()} economies")

    # -- five wide panels: year x economy -------------------------------
    for code, fname in WIDE_FILES.items():
        sub = df[(df.indicator_code == code)
                 & df.country.isin(ECON27)
                 & df.year.between(*YEARS)]
        wide = sub.pivot_table(index="year", columns="country",
                               values="value", dropna=False)
        wide = wide.reindex(columns=ECON27)
        wide.index.name = "year"
        wide.to_csv(FINAL / fname)
        print(f"P01: {fname} {wide.shape[0]} years x {wide.shape[1]} economies")


if __name__ == "__main__":
    run()
