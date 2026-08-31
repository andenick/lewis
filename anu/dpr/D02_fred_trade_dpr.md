# D02: FRED Trade & Exchange-Rate Panel — Data Provenance Record

**Covers series:** `fred_trade`

## What this covers

The site's long panel of 19 FRED series covering the U.S. external sector:
trade balances and flows (goods; goods & services; value-added exports/imports;
current account; net foreign investment) plus bilateral and trade-weighted
exchange rates.

## Source

- **Name**: Federal Reserve Economic Data (FRED), Federal Reserve Bank of St. Louis
- **URL**: https://api.stlouisfed.org/fred/series/observations
  (docs: https://fred.stlouisfed.org/docs/api/fred/)
- **License**: FRED terms of use — free API key required
  (https://fred.stlouisfed.org/docs/api/api_key.html)
- **Retrieved**: 2026-08-31 (this package's build); the deployed snapshot is the
  ALFRED pull dated 2025-09-29
- **Format**: JSON API
- **API key**: `FRED_API_KEY` env var (free registration)

Series in the panel:

| Block | Series IDs |
|---|---|
| Trade balances & flows (monthly/quarterly) | BOPGSTB, BOPGTB, BOPTIMP, BOPTEXP, IMPGS, EXPGS, XTEXVA01USQ188S, XTIMVA01USQ188S |
| Annual aggregates (BEA) | IEAXGS, IEAMGS, BOPBCA, NETFI |
| Exchange rates | DTWEXBGS, DTWEXM, DEXUSEU, DEXCHUS, DEXJPUS, DEXUSUK, DEXCAUS |

## Construction method

1. `L02_fetch_fred_trade.py` requests each series' observations from the FRED
   API (current vintage), converts FRED `.` missings to NaN, and concatenates:
   `data/raw/fred_trade_observations.csv` (`date, value, series_id,
   realtime_start, realtime_end`).
2. `P02_construct_fred_trade.py` derives `year` from `date`, tags each series
   with a `category` (`trade` / `fx`), drops missing values, and sorts —
   producing `data/final/fred_trade.csv` in the deployed panel's schema
   (`date, year, value, series_id, category`).

## Transformations applied

- `api_to_long_csv`: JSON observations → one long frame.
- `derive_year_from_date`.
- FRED `.` sentinel → NaN → dropped (the deployed panel stores no `.` rows).

No seasonal adjustment, no frequency conversion, no deflation: mixed
frequencies and units are preserved and identified by `series_id`.

## Known issues

- **Vintage**: a fresh pull returns the *current* FRED vintage, while the
  deployed snapshot is an ALFRED pull (2025-09-29 realtime). Levels for revised
  series will differ slightly; the realtime vintage of the deployed file is
  recorded in its `realtime_start/realtime_end` columns.
- The deployed snapshot labelled every row `category=trade`; the rebuild labels
  the 7 exchange-rate series `fx` (the same 19 series overall).
- The site's live refresh (webapp `adapters/fred.py`) refreshes only the 6 core
  BoP series; the full 19 are refreshed by this package.

## Validation

`V01_validate.py` checks: exactly 19 distinct series; years within declared
1947–2025 (actual span depends on the FRED vintage); no nulls in
`date/value/series_id`.
