# Anu Replication Package — Lewis

Self-contained reproduction package for the data behind the Lewis site
(https://lewis.heterodata.org) — balance of payments, trade profiles and
cross-border value transfer across 220 economies.

- **`series_registry.json`** — the canonical data contract: all 20 datasets the
  site serves, with source, license, construction method, units, coverage and
  quality status.
- **`scripts/`** — the runnable pipeline (see `scripts/README.md`):
  - `L01` World Bank WDI (key-free) → `P01` builds the 6 World Bank datasets
  - `L02` FRED trade & FX (free key) → `P02` builds `fred_trade`
  - `L03` BEA IIP via FRED (free key) → `P03` builds `bea_iip`
  - `V01` validates every output against the registry
- **`dpr/`** — Data Provenance Records (D01–D06) covering all 20 series,
  including the documented-provenance datasets whose inputs are hand-assembled
  (country BoP panels) or built by the project pipeline (ITV, unified, global).

8 of the 20 served datasets are reproduced end-to-end from public APIs by this
package; the remaining 12 are documented with full provenance and rebuild paths
in their DPRs. Nothing in this package is synthetic, estimated or placeholder.

Run order: `L01 → L02 → L03 → P01 → P02 → P03 → V01` (or `make all`).
