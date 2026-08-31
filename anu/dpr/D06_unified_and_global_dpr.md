# D06: Unified Panels & Global Coverage Summaries — Data Provenance Record

**Covers series:** `unified_bop`, `unified_gdp`, `unified_trade`,
`global_country_summary`, `global_regional`, `global_temporal`

## What this covers

The harmonized long panels that concatenate the project's per-source stores
into one schema, and the coverage censuses computed over them. These datasets
back the site's data catalog "unified" and "global" groups.

## Source

The unified panels concatenate the collected stores of the sources documented
in `data/MANIFEST.md` and D01–D05 of this package — principally:

| Dataset | Sources |
|---|---|
| `unified_bop` | World Bank WDI (BOP block), IMF BOP collectors, BEA / ONS / Bundesbank |
| `unified_gdp` | World Bank WDI (NY.GDP.MKTP.CD), IMF |
| `unified_trade` | World Bank WDI (trade block), OECD, UN Comtrade |

All public; licenses per upstream source (CC BY-4.0 World Bank, IMF terms,
OECD terms, Comtrade terms, national terms per D04).

- **Retrieved**: 2025-10-06 collection cycle (deployed snapshot)
- **Format**: long CSV, schema `country, country_name, year, indicator, value,
  units, source, frequency` (unified) and census tables (global)

## Construction method (documented — the loaders ship in this repo)

1. **Collection.** The per-source collectors under `Technical/src/data/` in this
   repository fetch each source (World Bank API key-free; IMF SDMX; OECD;
   Comtrade; FRED). The World Bank block is exactly what this package's
   `L01_fetch_worldbank_wdi.py` pulls.
2. **Unification.** `Technical/src/data/unified_data_loader.py` (in this repo)
   reads the collected stores, normalizes each to the unified long schema
   (ISO3 country codes, integer years, units and source recorded per row) and
   concatenates them into `unified_{bop,gdp,trade}.csv`. Duplicates resolve to
   the World Bank value first (the loader's documented precedence), with the
   contributing source preserved in the `source` column.
3. **Coverage censuses.** The same loaders compute per-country counts and
   covered years (`global_country_summary`), regional rollups
   (`global_regional`) and per-year observation counts (`global_temporal`).
4. **Site build.** `build_cache.py` resolves the files into the deployed cache.

## Transformations applied

- `multi_source_concat` + `schema_normalization` (unified panels).
- `coverage_census` / `regional_aggregation` / `temporal_census` (global
  summaries — pure counting, no data transformation).

No estimation, no filling: rows that a source did not report simply do not
exist; the censuses exist precisely to make the gaps visible.

## Known issues

- Coverage years are 2000–2024 (the collection window of the underlying
  stores), narrower than several individual sources.
- The unified panels are collection-cycle snapshots; they do not auto-refresh
  on the site (only the World Bank and FRED datasets have live adapters).
- `global_country_summary`'s `latest_gdp_usd` is the latest *collected* GDP
  year (2024), not today's latest published year.

## Validation

`V01_validate.py` records these as documented-provenance. Site-side,
`build_cache.py` records row counts and year ranges in the manifest, and the
no-synthetic validator (`webapp/data_pipeline/validators.py`) gates any live
refresh. Anyone rebuilding with this repo's collectors should compare row
counts against the deployed manifest (unified: 1,366 / 1,316 / 1,326) and
expect small upward drift as sources publish new years.
