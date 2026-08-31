# D05: ITV / Unequal-Exchange Panels — Data Provenance Record

**Covers series:** `itv_master`, `itv_country_means`

## What this covers

The International Transfer of Value (ITV) construction — the analytical core of
Lewis: a country × year master panel of 102 indicators spanning national
accounts, trade structure, external debt, labor productivity, exchange rates,
historical series and the derived unequal-exchange estimates (Köhler 2003;
Ricci 2021 robustness), plus per-country means used by the 214 country trade
profiles.

## Source

The panel is a composite of public sources, each fetched by its own loader
(L01–L31) in the project's AnuData pipeline:

| Block | Loaders | Source (public URL) |
|---|---|---|
| National accounts, trade, BOP | L01, L23, L25 | World Bank WDI API (key-free) |
| IMF BOP / DOTS / IIP / COFER | L02–L05 | IMF SDMX API (https://sdmxcentral... / data.imf.org) |
| US series | L06 | FRED / BEA APIs |
| OECD TiVA / FDI / DAC | L07–L09 | OECD SDMX (https://data-explorer.oecd.org) |
| BIS | L10 | BIS statistics (https://www.bis.org/statistics/) |
| UNCTAD | L11 | UNCTADstat |
| Penn World Table | L12 | https://www.rug.nl/ggdc/productivity/pwt/ |
| ILO | L13 | ILOSTAT |
| UN Comtrade | L14 | https://comtradeplus.un.org/ |
| WTO BaTiS | L15 | WTO statistics |
| WIOD / Eora MRIO | L16–L17 | input-output databases |
| Maddison | L18, L27 | https://www.rug.nl/ggdc/historicaldevelopment/maddison/ |
| CEPII | L19 | http://www.cepii.fr/ |
| Historical pre-1960 | L20, L29 | Broadberry/BoE millennium datasets |
| Debt, remittances, material flows | L21, L22, L24 | WB IDS, WB remittances, UN IRP |
| JST macrohistory | L28 | Jordà-Schularick-Taylor Macrohistory Database |

- **Retrieved**: master panel built 2026-06-02 (deployed snapshot)
- **License**: mixed per upstream source; every source listed is public
  (key-free or free registration). No proprietary or internal data enter the
  panel.

## Construction method (documented)

The construction pipeline is the project's AnuData package (31 loaders,
32 processors), which ships with the site as the downloadable code bundle on
`/code` (and as the working collector set in this repo under `Technical/src/`):

1. **Loading (L01–L31)** — one loader per source fetches its public API or bulk
   file into a raw parquet store.
2. **Harmonization (P01)** — country codes to ISO3, years to integers, units
   recorded per series.
3. **Classification (P02)** — time-varying core / semi-periphery / periphery
   classification (`cp_class`).
4. **National accounts & BOP (P03–P05)** — GDP components, current-account and
   financial-account structures from IMF BOP + World Bank.
5. **Analytical processors (P06–P10, P15–P16)** — debt, trade structure, labor
   productivity/wages, FDI, GVC participation.
6. **ITV estimators (P11–P14, P17)** — the Köhler (2003) unequal-exchange
   estimate (`ue_kohler`, `ue_kohler_pct_gdp`) computed from trade values and
   wage/productivity proxies against a GDP-weighted world average wage; income
   drain, debt drain, terms-of-trade transfer; a composite ITV index (P17).
   Ricci (2021) TiVA-based estimates are the robustness lane.
7. **Master panel (P21)** — assembles all processed blocks into
   `master_panel.xlsx` (102 columns).
8. **Country means** — `itv_country_means.xlsx` = per-country means across
   covered years.

## Coverage honesty (asserted by the site's selfcheck)

Three different measures, published side by side and never collapsed:

| Measure | Value | What it counts |
|---|---|---|
| Index extent | 1950–2026 | min–max year as stored |
| Covered span | 1950–2024 | every year with a real multi-economy panel |
| Partial years | 2025, 2026 | single USA rows (`trade_weighted_usd` only) |

- 1950–1959: narrow historical block — 183 economies × 9 PWT-based indicators.
- 1960–2024: broad panel (row count steps 183 → 264; populated indicators
  40 → 87).
- 264 stored country codes = 220 economies + 44 World Bank regional/income
  aggregates (aggregates excluded from the site's economy pickers).

## Transformations applied

`multi_source_harmonization`, `cp_classification`, `kohler_unequal_exchange`,
`master_panel_assembly`, `group_mean_by_country`. Wage proxies and weights are
documented in the pipeline's estimator module (`pipeline/utils/itv_estimators.py`,
shipped in the site's `/code` bundle).

## Known issues

- `itv_country_means` exports stray USA min/max sample years (1984/1992) in its
  year columns; treat it as a per-country summary, not a time series.
- The 2025–2026 rows are partial (one indicator, USA only) and are labeled as
  partial by the site's methodology page.
- Unequal-exchange estimates depend on the wage proxy (PWT-based where
  available, WDI GDP-per-worker otherwise); the proxy used per country-year is
  traceable through the pipeline.

## Validation

Site-side, not in this package: `data_pipeline/selfcheck.py` recomputes the
coverage measures (220/264/214) from the deployed parquet on every build and
fails the build if the published copy drifts. `V01_validate.py` records this
series as documented-provenance; anyone rebuilding the panel with the pipeline
code bundle should reproduce the coverage relations above.
