# D03: U.S. International Investment Position — Data Provenance Record

**Covers series:** `bea_iip`

## What this covers

The site's U.S. International Investment Position dataset: 16 annual BEA IIP
series (1976–2024) tracing gross U.S. assets and liabilities abroad and the net
position, by instrument (direct investment at market value, portfolio, other
investment, reserves, financial derivatives).

## Source

- **Name**: U.S. Bureau of Economic Analysis, International Investment Position
  — redistributed by FRED as series `IIP*`
- **URL**: https://fred.stlouisfed.org/releases/?rid=114
  (API: https://api.stlouisfed.org/fred/series/observations?series_id=IIPUSNETIA)
- **License**: BEA data are U.S. government works (public domain); FRED terms apply
- **Retrieved**: 2026-08-31 (this package's build); the deployed snapshot is an
  ALFRED pull dated 2025-05-15
- **Format**: JSON API
- **API key**: `FRED_API_KEY` env var (free registration)

Series: IIPASSEA, IIPDIREAMVA, IIPDIRELMVA, IIPFINAAGA, IIPFINALGA,
IIPFINANCNA, IIPLIABA, IIPNETINA, IIPOTHEAA, IIPOTHELA, IIPPORTAA, IIPPORTLA,
IIPRESEA, IIPUSASSA, IIPUSLIAA, IIPUSNETIA.

## Construction method

1. `L03_fetch_bea_iip.py` fetches each series' observations plus the series
   metadata record (title, frequency, units, seasonal adjustment, observation
   window, realtime vintage) from the FRED API, and merges them per series.
2. `P03_construct_bea_iip.py` re-orders to the deployed schema, drops FRED `.`
   missings and sorts by series and date:
   `data/final/bea_iip.csv` with columns `date, series_id, value,
   realtime_start, realtime_end, title, frequency_short, units_short,
   seasonal_adjustment_short, observation_start, observation_end`.

## Transformations applied

- `api_to_long_csv`.
- `merge_series_metadata` (per-series FRED metadata joined onto every row).

No unit conversion (values are millions of USD as published; the exact unit is
carried per row in `units_short`).

## Known issues

- **Vintage — large BEA revision.** A fresh pull returns the current FRED vintage;
  the deployed file is an ALFRED snapshot (realtime 2025-05-15). BEA's annual IIP
  update in the current vintage revises U.S. liabilities (2023–2024) down by roughly
  $4 trillion and the net position correspondingly up (e.g. IIPUSNETIA 2024:
  −26.23T deployed vs −22.13T current). Assets are nearly unchanged. This is a
  genuine source revision, not a pipeline defect — the DPR records it so the
  difference between a rebuild and the deployed panel is explainable.
- All series are annual (frequency A); position data begin 1976; the current
  vintage runs through the 2025 reference year.

## Validation

`V01_validate.py` checks: exactly 16 distinct IIP series; annual dates within
declared 1976–2024; no nulls in `date/value/series_id`.
