# Reproducing Lewis Data

Anu replication package for the Lewis site (https://lewis.heterodata.org) —
international economics: balance of payments, trade, and cross-border value
transfer across 220 economies.

## Prerequisites

- Python 3.10+
- `pip install -r ../requirements.txt`

## Quick start

```bash
cd anu/
python scripts/L01_fetch_worldbank_wdi.py    # World Bank WDI (no key)
python scripts/L02_fetch_fred_trade.py       # FRED trade panel (free key)
python scripts/L03_fetch_bea_iip.py          # BEA IIP via FRED (free key)
python scripts/P01_construct_wb_panels.py    # wb_all + 5 wide panels
python scripts/P02_construct_fred_trade.py   # fred_trade final schema
python scripts/P03_construct_bea_iip.py      # bea_iip final schema
python scripts/V01_validate.py               # verify output vs registry
```

Or `make -C .. all` / `make all` from this directory.

## What you get

`data/final/` contains one CSV per pipeline-built series, matching the
`series_registry.json` contract:

| File | Datasets | Source |
|---|---|---|
| `wb_all.csv` + 5 wide panels | the 6 World Bank datasets | World Bank WDI API (key-free) |
| `fred_trade.csv` | the FRED trade & FX panel | FRED API (free key) |
| `bea_iip.csv` | the U.S. IIP dataset | BEA via FRED (free key) |

## What this package does NOT rebuild

The site serves 20 datasets; 8 are fully reproduced above. The other 12 —
the US/UK/Germany BoP share panels, the ITV unequal-exchange panels, the
unified multi-source panels and the global coverage summaries — are served
from hand-assembled or pipeline-built inputs whose full construction is
documented in `dpr/` (D04–D06) rather than scripted here. Their primary
sources are all public; the DPRs name them, the construction steps, and the
rebuild path. Honesty about this split is deliberate: no placeholder or
synthetic stand-ins exist in this package.

## API keys

- **World Bank**: none required.
- **FRED** (L02, L03): set `FRED_API_KEY` — free registration at
  https://fred.stlouisfed.org/docs/api/api_key.html

## Layout

```
anu/
  series_registry.json   canonical contract: all 20 served datasets
  scripts/               L## loaders, P## processors, V01 validator
  dpr/                   data provenance records (D01-D06)
  data/                  produced by the scripts (gitignored)
    raw/  processed/  final/
```
