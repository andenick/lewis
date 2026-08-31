# D01: World Bank WDI Panels — Data Provenance Record

**Covers series:** `wb_all`, `wb_current_account_pct_gdp`, `wb_current_account_usd`,
`wb_gdp_current_usd`, `wb_exports_usd`, `wb_imports_usd`

## What this covers

The site's six World Bank datasets: one long panel (`wb_all`) of five World
Development Indicators for 28 economies, and five wide per-indicator panels
(year x economy) for 27 economies, all 2000–2024.

## Source

- **Name**: World Bank World Development Indicators (WDI)
- **URL**: https://api.worldbank.org/v2/ (bulk endpoint:
  `https://api.worldbank.org/v2/country/all/indicator/{code}?format=json&per_page=20000`)
- **License**: CC BY-4.0
- **Retrieved**: 2026-08-31 (this package's build); the deployed site snapshot was
  collected 2025-10-06
- **Format**: JSON API (paginated)
- **API key**: none required

Indicators used:

| Code | Meaning | Site dataset |
|---|---|---|
| BN.CAB.XOKA.GD.ZS | Current account balance, % of GDP | `wb_current_account_pct_gdp` |
| BN.CAB.XOKA.CD | Current account balance, current USD | `wb_current_account_usd` |
| NY.GDP.MKTP.CD | GDP, current USD | `wb_gdp_current_usd` |
| BX.GSR.GNFS.CD | Exports of goods & services, current USD | `wb_exports_usd` |
| BM.GSR.GNFS.CD | Imports of goods & services, current USD | `wb_imports_usd` |
| (all five, long) | — | `wb_all` |

## Construction method

1. `L01_fetch_worldbank_wdi.py` pages through the WDI API for each of the five
   indicators, keeping every economy with an ISO3 code (rows with no ISO3 —
   regional aggregates — are dropped at fetch time). Writes one long CSV:
   `data/raw/worldbank_wdi_long.csv`.
2. `P01_construct_wb_panels.py` filters to the fixed economy sets and 2000–2024:
   - `wb_all`: 28 economies (the 2025-10-06 collection set, incl. IRL), long
     schema `country, country_name, year, indicator_code, indicator_name, value`.
   - wide panels: the same set minus IRL (27 economies, alphabetical columns),
     pivoted `year x economy`, one CSV per indicator.

The economy sets are hardcoded so output shape is stable even if the World Bank
adds economies or the API returns aggregates.

## Transformations applied

- Pagination of the JSON API into a single long frame (`api_to_long_csv`).
- `long_to_wide_pivot` for the five per-indicator panels.
- Filter to 2000–2024 and the fixed economy lists.

No unit conversion, no interpolation, no estimation: values are exactly what WDI
returns for the requested indicator.

## Known issues

- WDI values are revised; a fresh run will not bit-match the 2025-10-06 snapshot
  (that is expected and is the point of a live pull).
- Missing observations stay empty cells in the wide panels (honest gaps; the
  deployed panels have the same policy).
- The wide panels exclude IRL only because the original collection did; `wb_all`
  keeps it.

## Validation

`V01_validate.py` checks: `wb_all` covers exactly the 28 contract economies; each
wide panel has exactly the 27 contract economies; current-account % of GDP values
lie within ±60; GDP values are strictly positive; exports/imports non-negative;
years within declared 2000–2024; no nulls in key columns.
