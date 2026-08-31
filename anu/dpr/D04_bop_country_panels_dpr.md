# D04: Country Balance-of-Payments Panels — Data Provenance Record

**Covers series:** `us_bop`, `uk_bop`, `ger_bop`, `cross_country_bop`

## What this covers

The site's three national balance-of-payments panels (United States, United
Kingdom, Germany) expressed as shares of GDP, and the harmonized cross-country
comparison built on top of them. These are Lewis's flagship analytical panels:
full BPM6-style decompositions (goods, services, primary income, secondary
income, capital account, financial account by instrument) read through the
major events that shaped them.

## Source

| Panel | Levels source | URL | License |
|---|---|---|---|
| `us_bop` | BEA International Transactions (BPM6), Table 1.1 lines | https://apps.bea.gov/iTable/?iTable=1:28 | Public domain (U.S. government work) |
| `uk_bop` | ONS Balance of Payments / Pink Book | https://www.ons.gov.uk/economy/nationalaccounts/balanceofpayments | Open Government Licence v3.0 |
| `ger_bop` | Deutsche Bundesbank Balance of Payments | https://www.bundesbank.de/en/statistics/foreign-sector/balance-of-payments | Bundesbank terms (reproduction with attribution) |
| all three | GDP denominator: World Bank WDI NY.GDP.MKTP.CD | https://api.worldbank.org/v2/ | CC BY-4.0 |

- **Retrieved**: levels workbooks assembled 2025-10-06 (coursework-era extracts,
  kept in the project tree; see below)
- **Format**: XLSX workbooks (`BoP_USRData_NA.xlsx`, `BoP_UKRData_NA.xlsx`,
  `BoP_GermanyRData_NA.xlsx`) → normalized CSV panels

## Construction method (documented, not scripted here)

1. **Levels assembly (manual).** The BoP line structure for each country was
   transcribed from the national statistical tables into per-country workbooks.
   These are hand-assembled coursework extracts — they have no single download
   URL and are **not redistributed** (see `data/MANIFEST.md`).
2. **Normalization.** Each line was divided by World Bank GDP for the same year
   (the divisor is preserved in each panel's `GDP_Wbank` column, current USD),
   producing share-of-GDP values stored as decimal fractions (0.01 = 1% of GDP).
   Outputs: `USdata_annual_pct.csv` (1960–2024), `UKdata_annual_pct.csv`
   (1946–2023), `GERdata_annual_pct.csv` (1971–2024).
3. **Cross-country comparison.** The three panels were aligned on overlapping
   years and a common aggregate structure (current account and trade balances),
   1960–2020 (`cross_country_comparison.xlsx`).
4. **Site build.** The webapp's `build_cache.py` resolves these files from the
   project's `Outputs/` tree into the deployed Parquet cache.

The analytical layer over these panels ships in this repo
(`Technical/src/analysis/bop_analysis.py`, `bop_comparative_analysis.py`).

## Rebuilding from primary sources

All three sources are free and public. To rebuild a panel from scratch:

- **US**: BEA International Transactions table 1.1 (annual) — downloadable from
  the iTable link above or the BEA API (`ITA` dataset,
  https://apps.bea.gov/api/), key-free with rate limits.
- **UK**: ONS Pink Book time series (series codes in the Pink Book dataset page;
  downloadable as XLSX/CSV under OGL v3.0).
- **Germany**: Bundesbank BoP statistics (XSDBC3/XSDBC9 balance-of-payments
  time series, CSV download).
- Divide each line by WDI GDP (`NY.GDP.MKTP.CD`, fetchable with this package's
  `L01_fetch_worldbank_wdi.py`).

## Transformations applied

- `level_to_share_of_gdp` (levels ÷ World Bank GDP, decimal fraction).
- `align_country_panels` (cross-country comparison).

## Known issues

- **`ger_bop` scale defect (inherited from the source workbook).** The German
  panel's share values are consistent with **national-currency millions divided
  by USD GDP** — roughly a millionth of a true share. Example: the 1971
  merchandise-exports "share" is stored as 1.49e-7 where Germany's true
  merchandise-export share that year is about 0.09 (≈$40B / $448B). The same
  arithmetic pattern (value ≈ DEM-millions / USD-GDP) reproduces the stored
  numbers. The panel is internally consistent (ratios between German lines are
  meaningful; sign and shape are right) but its **level is not comparable** to
  `us_bop`/`uk_bop` without rescaling by ~1e6. Fix path: re-normalize the
  Bundesbank levels by WDI GDP directly.
- `us_bop` and `ger_bop` final-year rows (2024) are largely NaN in the deployed
  snapshot — incomplete final-year transcription, not a pipeline failure.
- `uk_bop` 1946–1947 rows are all NaN; substantive data begin 1948.
- Pre-1991 German data cover West Germany.
- Column names are source-verbatim (BEA/ONS/Bundesbank header text with `_pct`
  suffix), including footnote-reference digits — preserved for traceability.

## Validation

Not machine-validated by `V01_validate.py` (these panels are documented
provenance). Human checks that gate the site build: row counts (65 / 78 / 54 /
61) and year ranges (1960–2024 / 1946–2023 / 1971–2024 / 1960–2020) match the
deployed manifest; the site's `selfcheck.py` asserts the served coverage
numbers. Anyone rebuilding from primary sources should compare against the
published current-account % GDP series (WDI `BN.CAB.XOKA.GD.ZS` for USA/GBR/DEU)
as a cross-check — `us_bop`'s current-account share tracks WDI within
normal revision windows.
