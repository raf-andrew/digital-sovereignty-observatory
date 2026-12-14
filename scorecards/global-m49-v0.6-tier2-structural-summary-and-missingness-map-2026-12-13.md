# Open Digital Sovereignty Observatory — Tier 2 Structural Global Edition (`v0.6.0`)

**Generated:** 2026-12-13 (`2026-12-13T21:30:35Z`)  
**Scope:** Adds **11 new structural departments** (`D018`, `D024`, `D030`, `D033`, `D042`, `D053`, `D059`, `D067`, `D086`, `D091`, `D092`) plus live **OWID/Ember electricity grid carbon intensity** for `D095` across all **217 UN M49 economies** from **5 live-verified, unauthenticated public datasets** (World Bank Data360 `WB_GTMI` & `ITU_GCI`, Epoch AI Notable Models, OWID/Ember Energy, and CelesTrak SATCAT). Expands the combined Global Observatory (`v0.3.0`–`v0.6.0`) to **42 live departments** (`26/26` Tier 1 = `100%`, `12/28` Tier 2, `4/46` Tier 3) and **9,582 total global coverage cells**.  
**Record status:** `DRAFT_PROTOTYPE_NOT_BASELINE` | **Global baseline:** `NOT_ESTABLISHED` | **Global guarantee:** `false` | **Thresholds:** `NOT_PROPOSED`  
**Release status across all 3 tracks:** **`INSUFFICIENT COVERAGE / NOT ASSESSED`**

> **Non-compensatory & honest-missingness rule:** Individual, Infrastructure, and Bridge tracks remain strictly separate with **no cross-track composite average**. Missing (`NOT_COLLECTED`) and structurally non-applicable (`APPROVED_OUT_OF_SCOPE`, such as `77` High-income non-ODA-eligible economies on `D093` documented in the unified `v0.6.0` export) cells remain `value: null`.

## 1. New `v0.6.0` Tier 2 Structural Coverage & Missingness Table (217 UN M49 Economies)

Across **2,172 new `v0.6.0` coverage cells** (`OBSERVED_COMPARABLE`: **202**, `OBSERVED_LIMITED`: **1779**, `NOT_COLLECTED`: **191**):

| Dept | Track | Indicator ID | Global Tier 2 Bulk Feed | Observed (of 217) | Coverage % | Missing / Unreported |
|---|---|---|---|---:|---:|---:|
| `D018` | Individual | `IND-D018-P01-DATA360-GTMI-PSDI` | World Bank Data360 WB_GTMI_PSDI (public service delivery) | 197 | 90.8% | 20 |
| `D024` | Bridge | `IND-D024-P01-DATA360-GTMI-CGSI` | World Bank Data360 WB_GTMI_CGSI (core gov systems/interop) | 197 | 90.8% | 20 |
| `D030` | Bridge | `IND-D030-P01-DATA360-ITU-GCI-LEGAL` | World Bank Data360 ITU_GCI_LEGL_SCRE (cyber/digital legal base) | 193 | 88.9% | 24 |
| `D042` | Bridge | `IND-D042-P01-DATA360-GTMI-GTEI` | World Bank Data360 WB_GTMI_GTEI (GovTech institutional enablers) | 197 | 90.8% | 20 |
| `D053` | Bridge | `IND-D053-P01-DATA360-ITU-GCI-ORG` | World Bank Data360 ITU_GCI_ORG_SCORE (national CIRT/strategy) | 193 | 88.9% | 24 |
| `D059` | Bridge | `IND-D059-P01-DATA360-ITU-GCI-CDS` | World Bank Data360 ITU_GCI_CDS_SCORE (cyber capacity/workforce) | 193 | 88.9% | 24 |
| `D067` | Infrastructure | `IND-D067-P01-EPOCH-NOTABLE-MODELS-COUNT` | Epoch AI notable_ai_models.csv (notable AI models originated) | 217 | 100.0% | 0 |
| `D091` | Bridge | `IND-D091-P01-DATA360-GTMI-DCEI` | World Bank Data360 WB_GTMI_DCEI (digital citizen engagement) | 197 | 90.8% | 20 |
| `D092` | Bridge | `IND-D092-P01-DATA360-ITU-GCI-COOP` | World Bank Data360 ITU_GCI_COOP_SCORE (international cooperation) | 193 | 88.9% | 24 |
| `D095` | Bridge | `IND-D095-P03-OWID-GRID-CARBON-INTENSITY` | Our World in Data / Ember (grid carbon intensity gCO2e/kWh) | 202 | 93.1% | 15 |

## 2. Headline Empirical Findings from `v0.6.0` Tier 2 Structural Feeds

- **Extreme Geographic Concentration of Frontier AI Development (`D067` & `D086`, Epoch AI):** Across `1,104` notable AI models in Epoch AI (through `2026-11-10`), only **`33` / 217 economies (`15.2%`)** have originated even a single cataloged notable AI model (**`184` economies have `0`**). Top originating economies: `USA` (711), `CHN` (196), `GBR` (89), `CAN` (58), `FRA` (52). Among models with documented accessibility (`853`), **`352` (`41.27%`)** provide open weights.
- **Non-Terrestrial Orbital Concentration (`D033`, CelesTrak SATCAT):** Out of **`17,684` active operational satellite payloads** globally (`94.49%` in Low Earth Orbit `<= 2,000 km`), the single largest owner jurisdiction (`US`) controls **`13,279` payloads (`75.09%`)** (top 5 owners: `US=13279, PRC=1637, UK=732, CIS=411, JPN=154`).
- **Data-Center Grid Carbon Context (`D095`, OWID/Ember):** Live national electricity grid carbon intensity (`gCO2e/kWh`) is now observed across **202 / 217 economies**, pairing structural climate/siting context with the `v0.4` PeeringDB rate-limit finding.
- **Methodological Scope Refinement (`D093` `APPROVED_OUT_OF_SCOPE`):** All **`77`** High-income economies without Net ODA inflows on `D093` are explicitly cataloged in the `v0.6.0` manifest & unified exporter as `APPROVED_OUT_OF_SCOPE` (preserving frozen `v0.5.0` bytes intact while removing donor-eligibility distortion from missingness totals).

## 3. Reproducible Live API Snapshot Log (11/11 HTTP 200)

| Snapshot Tag | HTTP | Bytes | SHA-256 |
|---|---:|---:|---|
| `data360_gtmi_psdi` | 200 | 129,110 | `c40c11ee9eb0fedb40f3d50adbf600230be462a61bf85303cf4b76523a6249d3` |
| `data360_gtmi_cgsi` | 200 | 129,108 | `51e369556884bd0239f4337e91393c700e6a4b2c27a5c297f06afabf81623ee1` |
| `data360_gtmi_gtei` | 200 | 129,124 | `8c0616bc67fad64c43864105ac874746cf3e8522abc69ce0b706628a4be4b99c` |
| `data360_gtmi_dcei` | 200 | 129,117 | `5fd335ed222e4a9c3e24bea69413b00ac814e2890ea935171e83aff350b56b92` |
| `data360_gci_legl` | 200 | 256,643 | `f2d5ef2ba0800df77573e0331a5fb905d93f0f0e87d3a717871a4ae8413f574e` |
| `data360_gci_org` | 200 | 256,817 | `725dc2553e41b4a5a3478464043b4e093589af59cdb719fbf4377e14e5ac9f9f` |
| `data360_gci_cds` | 200 | 256,857 | `33c99893c27410bbaea7cf552e701d6b1f8e68004f24f82d7ffed9faa22a4c22` |
| `data360_gci_coop` | 200 | 257,010 | `a14f02d373ab5de733a6e21df077d86195a7267d88f1dae6982d908efa71b6fc` |
| `epoch_notable_ai_models` | 200 | 2,300,992 | `5e0ae390ff3dd5b13fdc623535d5f0ce35cb1449a8bb3906ad9baa6358eb3eda` |
| `owid_energy_data` | 200 | 9,229,369 | `266f2e2baad7975351bc9bb4aa061d22b1da9fe4c47d51d2ac6071e01e171f76` |
| `celestrak_satcat` | 200 | 6,827,963 | `84fdc90a3dc3efc863ce241111534f40ed8a63599ca8285dfeb4d045dba6005c` |
