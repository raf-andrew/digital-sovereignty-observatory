# Global Digital Sovereignty Observatory & Frame Standard (`v0.7.6`)

**Status:** `DRAFT_PROTOTYPE_NOT_BASELINE` · **Global Baseline:** `NOT_ESTABLISHED` · **Global Guarantee:** `false` · **Thresholds:** `NOT_PROPOSED`  
**Live 5-Tab Explorer:** https://raf-andrew.github.io/digital-sovereignty-observatory/ · **30-Day Public RFC Consultation Thread:** https://github.com/raf-andrew/digital-sovereignty-observatory/issues/1

An open, reproducible reference standard and automated open-telemetry observatory measuring **Individual**, **Infrastructure**, and **Bridge** digital sovereignty dimensions **without** averaging away human-rights failures or hiding missing data behind opaque composite scores.

---

## Core Design Principles

1. **Strict Non-Compensatory Separation:** Individual rights/access (`D001`, `D011`, `D012`), Infrastructure resilience/supply chain (`D064`, `D065`, `D066`), and Bridge service-chain accountability (`D037`, `D044`, `D047`) are never combined into a single country rank.
2. **Missingness as a First-Class Finding:** Every cell carries an explicit status (`OBSERVED_COMPARABLE`, `OBSERVED_LIMITED`, `NOT_COLLECTED`, `FRAME_NOT_DEFINED`, `SUPPRESSED_FOR_PRIVACY`, `NOT_COMPARABLE`, `CONFLICTING_SOURCES`, `APPROVED_OUT_OF_SCOPE`). Missing or privacy-suppressed cells MUST remain `value: null` and are never converted to `0` or `PASS`.
3. **Reproducible Provenance:** Every observed number is fetched from an unauthenticated public API, with the raw payload archived and SHA-256 verified in `data/raw_api_snapshots*/` and the versioned release manifests (`data/*-manifest-2026-12-13.json`).
4. **No Unilateral Thresholds or Self-Certification:** All thresholds remain `NOT_PROPOSED` pending external rights-holder and specialist consultation; independent assurance (`D099`) is required before public benchmark claims.

---

## Repository Structure

```text
digital-sovereignty-observatory/
├── schema/
│   ├── coverage-cell.schema.json                            # Formal JSON Schema (Draft 2020-12) for coverage cells
│   ├── rfc-disposition-entry.schema.json                    # Formal JSON Schema (Draft 2020-12) for RFC & Right-of-Reply logs
│   └── d044-pilot-dossier.schema.json                       # Formal JSON Schema (Draft 2020-12) for D044 ethics/DPO/D099 dossiers
├── src/
│   ├── ingest_observatory_v02.py                            # 10-country vertical slice pipeline (v0.2.0)
│   ├── ingest_observatory_v03_global.py                     # 217-economy global UN M49 pipeline (v0.3.0)
│   ├── ingest_observatory_v04_expanded.py                   # 217-economy expanded Tier 1 pipeline (v0.4.0)
│   ├── ingest_observatory_v05_complete_tier1.py             # 217-economy complete 26/26 Tier 1 pipeline (v0.5.0)
│   ├── ingest_observatory_v06_tier2_structural.py           # 217-economy Tier 2 structural pipeline (v0.6.0)
│   ├── build_explorer_and_exports.py                        # Deterministic WCAG 2.2 AA explorer & unified CSV generator
│   ├── verify_reproducibility.py                            # Single-command D099 blind-replication & bit-exact rebuild CLI
│   ├── rfc_disposition_tool.py                              # Public RFC & Custodian Right-of-Reply validator & Markdown renderer
│   ├── d044_dossier_validator.py                            # Stage 3 D044 ethics/DPO/D099 dossier & n<10 privacy CLI
│   └── wave2a_adapters.py                                   # Stage 4 Wave 2A opt-in adapters (D055/D004/D022/D090, offline-safe)
├── data/
│   ├── 100-department-open-data-observability-matrix-v1.0.0-2026-12-13.jsonl
│   ├── vertical-slice-v0.2-coverage-cells-2026-12-13.jsonl  # 213 cells (10 M49 countries)
│   ├── global-m49-v0.3-coverage-cells-2026-12-13.jsonl      # 3,487 cells (217 UN M49 economies)
│   ├── global-m49-v0.4-expanded-cells-2026-12-13.jsonl      # 1,744 expanded cells (217 economies)
│   ├── global-m49-v0.5-complete-tier1-cells-2026-12-13.jsonl # 2,179 final Tier 1 cells (26/26 Tier 1 complete)
│   ├── global-m49-v0.6-tier2-structural-cells-2026-12-13.jsonl # 2,172 Tier 2 structural cells (9,582 combined / 42 depts)
│   └── raw_api_snapshots*/                                  # Archived & SHA-256 verified public API payloads
├── exports/
│   ├── global-m49-unified-v0.6-all-cells-2026-12-13.csv     # Unified 9,582-cell flat CSV (with 77 D093 OOS cells)
│   ├── global-m49-unified-v0.6-coverage-by-economy-2026-12-13.csv
│   └── exports-and-explorer-manifest-v0.6.0-2026-12-13.json
├── explorer/
│   └── index.html                                           # Self-contained WCAG 2.2 AA 5-tab offline HTML explorer
├── paper/
│   └── global-missingness-map-of-digital-sovereignty-working-paper-v0.6.0-2026-12-13.md
├── governance/                                              # External assurance & right-of-reply SOPs (v0.7.0–v0.7.5)
│   ├── d099-independent-assurance-charter-v0.1.0.md
│   ├── d099-panel-recruitment-and-coi-form-v0.1.0.md        # Public Call for D099 Panelists & COI disclosure template
│   └── right-of-reply-and-dispute-sop-v0.1.0.md
├── scorecards/
│   ├── vertical-slice-v0.2-scorecards-and-missingness-map-2026-12-13.md
│   ├── global-m49-v0.3-executive-summary-and-missingness-map-2026-12-13.md
│   ├── global-m49-v0.4-expanded-summary-and-missingness-map-2026-12-13.md
│   ├── global-m49-v0.5-complete-tier1-summary-and-missingness-map-2026-12-13.md
│   └── global-m49-v0.6-tier2-structural-summary-and-missingness-map-2026-12-13.md
├── rfc/
│   ├── vertical-slice-9dept-open-method-rfc-v0.2.0-2026-12-13.md
│   ├── external-consultation-30day-outreach-pack-2026-12-13.md
│   ├── rfc-disposition-log-template-v0.7.0.{jsonl,md}
│   ├── d044-participatory-accessibility-pilot-protocol-v0.1.0-2026-12-13.md
│   ├── d044-field-pilot-ethics-consent-and-test-kit-v0.1.0.md
│   └── d044-pilot-dossier-template-v0.1.0.json              # Blank-draft Stage 3 D044 dossier template (CI-validated)
├── tests/
│   ├── test_contract_and_pipeline.py                        # v0.2.0 tests (7)
│   ├── test_v03_global.py                                   # v0.3.0 tests (6)
│   ├── test_v04_expanded.py                                 # v0.4.0 tests (5)
│   ├── test_v05_complete_tier1.py                           # v0.5.0 tests (5)
│   ├── test_v06_tier2_structural.py                         # v0.6.0 Tier 2, 5-tab explorer & docs tests (5)
│   ├── test_stage0_oss_dpga_hygiene.py                      # Stage 0 OSS/DPGA governance & public-hygiene tests (4)
│   ├── test_v07_governance_bundle.py                        # v0.7.0 Pages CI, D099, ROR, RFC, & D044 kit tests (5)
│   ├── test_explorer_wcag_accessibility.py                  # v0.7.3 WCAG 2.2 AA explorer accessibility tests (5)
│   ├── test_reproducibility_and_citation.py                 # v0.7.4 D099 blind-replication, LF determinism & CITATION tests (4)
│   ├── test_v075_governance_schemas_and_rfc_cli.py          # v0.7.5 RFC/D044 JSON Schemas, RFC CLI & D099 COI tests (5)
│   └── test_v076_d044_validator_and_wave2a.py               # v0.7.6 D044 privacy CLI, Wave 2A adapters & polish tests (6)
├── CITATION.cff                                             # Citation File Format 1.2.0 (native GitHub BibTeX/APA citation)
├── LICENSE                                                  # Apache License 2.0 (code, schemas, explorer, tests)
├── LICENSE-DATA-DOCS                                        # CC-BY-4.0 (docs, RFCs, working paper, derived data)
├── CONTRIBUTING.md                                          # RFC critique, right-of-reply & PR guardrails
├── CODE_OF_CONDUCT.md                                       # Contributor Covenant v2.1
├── SECURITY.md                                              # Responsible disclosure & zero-PII privacy policy
└── .github/
    ├── ISSUE_TEMPLATE/                                      # RFC comment & custodian right-of-reply forms
    └── workflows/
        ├── verify-contract.yml                              # CI schema & hash verification
        └── deploy-explorer-pages.yml                        # GitHub Pages static explorer deployment
```

---

## Quickstart (Standard Library Python 3.10+, Zero External Dependencies)

```bash
# 1. Run full contract, WCAG 2.2 AA, OSS/DPGA hygiene, governance, schema, privacy & reproducibility test suite (57 tests)
python -m unittest discover -s tests -v

# 2. Run single-command D099 blind-replication & cross-OS bit-identical rebuild audit (6 manifests, 127 SHA-256 files, 9,582 cells)
python src/verify_reproducibility.py

# 3. Validate the Public RFC ledger, Stage 3 D044 dossier template, and Stage 4 Wave 2A offline adapter config
python src/rfc_disposition_tool.py --validate rfc/rfc-disposition-log-template-v0.7.0.jsonl
python src/d044_dossier_validator.py --validate rfc/d044-pilot-dossier-template-v0.1.0.json
python src/wave2a_adapters.py --check-config

# 3. Re-run ingestion pipelines or rebuild unified CSVs & 5-tab offline HTML explorer (add --use-cache for offline)
python src/ingest_observatory_v02.py
python src/ingest_observatory_v03_global.py
python src/ingest_observatory_v04_expanded.py --use-cache
python src/ingest_observatory_v05_complete_tier1.py --use-cache
python src/ingest_observatory_v06_tier2_structural.py --use-cache
python src/build_explorer_and_exports.py
```

---

## Live Public Data Sources Ingested in `v0.2.0` & `v0.3.0`

- **World Bank WDI / PIP / SPI API v2** (CC-BY-4.0): Country catalog (`217` non-aggregate economies), Internet users (`IT.NET.USER.ZS`), fixed broadband (`IT.NET.BBND.P2`), GNI/capita (`NY.GNP.PCAP.CD`), bottom-20% income share (`SI.DST.FRST.20`), Gini (`SI.POV.GINI`), Statistical Performance Indicators (`IQ.SPI.OVRL`, `IQ.SPI.PIL2`).
- **OONI Aggregation API v1** (CC0): 90-day `web_connectivity` confirmed/anomaly volunteer probe rates across `189/217` economies (`D001`).
- **RoVista API (Virginia Tech NetSecLab)**: Global per-ASN RPKI invalid-route filtering (`ROV`) across `33,391` ASNs in `214/217` economies (`D037`).
- **APNIC Labs DNSSEC Dashboard**: Active user-weighted DNSSEC resolver validation across `208/217` economies (`D037`).
- **RIPEstat Data API (RIPE NCC)**: Country routing stats / BGP-visible ASN denominators (`D037`, `v0.2.0`).
- **CISA Known Exploited Vulnerabilities (KEV) Catalog** (Public Domain, US Gov): Live global catalog count (`1,826` CVEs) and ransomware-linked share (`19.93%`) (`D052`/`D063`, `v0.3.0`).
- **OpenSSF Scorecard API** (Apache-2.0): Automated hygiene & release checks across 6 foundational OSS projects (`D064`/`D065`).
- **Debian Reproducible Builds (`tests.reproducible-builds.org`)**: Continuous independent bit-identical rebuild percentage (`96.0%`) (`D065`).
- **National Open-Data Portal APIs**: Live catalog queries (`govdata.de`, `andmed.eesti.ee`, `datos.gob.cl`) (`D047`, `v0.2.0`).

## Field-Level Data Dictionary (`schema/coverage-cell.schema.json` & `exports/*.csv`)

Every coverage cell in `data/*.jsonl` and `exports/global-m49-unified-v0.6-all-cells-2026-12-13.csv` conforms to JSON Schema Draft 2020-12:

| Field | Type / Enum | Description & Interpretation Rule |
|---|---|---|
| `cell_id` | `string` (`^CELL-D[0-9]{3}-...`) | Globally unique deterministic identifier joining department, indicator, and economy/asset. |
| `department_id` / `department` | `D001`–`D100` / `string` | Program department identifier from `data/100-department-open-data-observability-matrix-v1.0.0-2026-12-13.jsonl`. |
| `track` | `Individual` \| `Infrastructure` \| `Bridge` | Strict non-compensatory sovereignty track; tracks are never averaged into a composite score. |
| `indicator_id` / `indicator_version` | `IND-D###-...` / `string` | Canonical indicator key and pipeline release tag (`0.2.0`–`0.6.0`). |
| `ohchr_tier` | `STRUCTURAL` \| `PROCESS` \| `OUTCOME` | OHCHR human-rights indicator tier distinguishing statutes/infrastructure, governance processes, and lived outcomes. |
| `geography_m49` / `geography_iso3` / `geography_name` | `^[0-9]{3}$` / `^[A-Z]{3}$` / `string` | UN M49 numeric code (`001` for transnational/global), ISO 3166-1 alpha-3 (`GLB` for global), and custodian economy label. |
| `observation_period` / `source_date` | `string \| null` | Year or date range of the underlying observation and UTC fetch date (`YYYY-MM-DD`). |
| `value` / `unit` / `numerator` / `denominator` | `number \| null` / `string \| null` | Numeric measurement and explicit unit when observed; **MUST be `null`** for all non-observed statuses (never imputed to `0`). |
| `status` | `OBSERVED_COMPARABLE`, `OBSERVED_LIMITED`, `NOT_COLLECTED`, `FRAME_NOT_DEFINED`, `SUPPRESSED_FOR_PRIVACY`, `NOT_COMPARABLE`, `CONFLICTING_SOURCES`, `APPROVED_OUT_OF_SCOPE` | First-class observability and quality classification; `APPROVED_OUT_OF_SCOPE` separates structurally non-applicable cells (e.g., `77` High-income non-ODA economies on `D093`) from missingness. |
| `status_reason` / `estimation_method` | `string` / `string \| null` | Mandatory plain-language scope caveat, missingness rationale, and exact derivation formula. |
| `source_custodian` / `source_url` / `raw_snapshot_sha256` | `string \| null` / 64-hex `string \| array \| null` | Upstream data custodian, public endpoint URL, and SHA-256 checksum(s) linking verbatim to archived verification payloads. |
| `threshold_status` / `record_status` | `NOT_PROPOSED` \| `PROPOSED_FOR_CONSULTATION` \| `APPROVED` / `DRAFT_PROTOTYPE_NOT_BASELINE` \| `PILOT_ASSURED` \| `RELEASED` | Enforces zero unilateral pass/fail thresholds and zero self-certification prior to external `D099` assurance. |
| Track-specific accountability fields | `asset_class`, `operator`, `control_jurisdiction`, `dependency`, `service_function`, `materiality_rationale`, `affected_population_link` | Required on `Infrastructure` and `Bridge` cells per `schema/coverage-cell.schema.json` `allOf` constraints. |

## Minimum Viable Governance Scope (`v1` External Consultation Cut)

- All **2,000 formal draft work orders** and **400 open phase gates** across the broader 100-department program remain parked in `Draft / not dispatched` (`Zero` platform decisions `ZD-001`–`ZD-005` remain `RECORDED_DEFER`).
- External `v1` consultation is intentionally scoped to the **`v0.7.x` Open Observatory** (`42` live departments, `9,582` cells across `217` UN M49 economies), **Open Method RFC (`DS-RFC-VS9-v0.2.0`)**, one bounded ethics-reviewed **`D044` Accessibility Field Pilot**, and chartering an independent **`D099` External Assurance Panel** (zero self-certification).

## License & Open-Standard Boundary

- **Core Open-Source Software & Open Standard (`src/`, `schema/`, `explorer/`, `tests/`, `.github/`):** **Apache License 2.0** (`LICENSE`).
- **Original Documentation, RFCs, Governance Charters, Working Paper & Derived Metadata (`rfc/`, `governance/`, `paper/`, `scorecards/`, `data/*.jsonl`, `exports/*.csv`):** **CC-BY-4.0** (`LICENSE-DATA-DOCS`).
- **Third-Party Verification Cache (`data/raw_api_snapshots*/`):** Archived solely for deterministic SHA-256 auditability (`--use-cache`); these upstream payloads remain under their respective third-party custodian open terms (World Bank CC-BY-4.0, OONI CC0, OpenSSF Apache-2.0, CISA Public Domain, etc.) and are separate from the Apache-2.0 software & open standard core.
