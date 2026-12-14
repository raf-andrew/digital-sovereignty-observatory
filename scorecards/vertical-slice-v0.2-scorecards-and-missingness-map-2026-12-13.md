# Global Digital Sovereignty Observatory — v0.2.0 Scorecards & Missingness Map

**Generated:** 2026-12-13 (`2026-12-13T14:47:29Z`)  
**Panel:** 10 contrasting UN M49 countries (`DEU`, `EST`, `USA`, `JPN`, `BRA`, `CHL`, `IND`, `IDN`, `KEN`, `ZAF`) + 6 global critical OSS dependencies + Debian Reproducible Builds  
**Record status:** `DRAFT_PROTOTYPE_NOT_BASELINE` | **Global baseline:** `NOT_ESTABLISHED` | **Global guarantee:** `false` | **Thresholds:** `NOT_PROPOSED`  
**Release status across all 3 tracks:** **`INSUFFICIENT COVERAGE / NOT ASSESSED`**

> **Non-compensatory & honest-missingness rule:** Individual, Infrastructure, and Bridge scorecards are strictly separate with **no cross-track composite average**. Missing (`NOT_COLLECTED`) and undefined-frame (`FRAME_NOT_DEFINED`) cells are highlighted as a **headline empirical finding**, never converted to zero or pass.

## 1. Headline Missingness & Blind-Spot Map (What Open Telemetry Measures vs. What the World Fails to Measure)

Across **213 total coverage cells** (`OBSERVED_COMPARABLE`: **50**, `OBSERVED_LIMITED`: **68**, `NOT_COLLECTED`: **75**, `FRAME_NOT_DEFINED`: **20**):

| Dept | Track | What Live Open APIs Observe Today (v0.2) | Primary Benchmark Blind Spot Preserved Explicitly | Observed Cells | Missing / Unframed Cells |
|---|---|---|---|---:|---:|
| `D001` | Individual | OONI `web_connectivity` volunteer interference rates (10/10 countries) | `IND-D001-C1-01`: No harmonized state/platform restriction registry with legal basis, duration & remedy (0/10) | 10 | 10 |
| `D011` | Individual | World Bank/ITU Internet-use % + fixed broadband (10/10 countries) | `IND-D011-C1-01`: 6-dimension UMC joint minimum thresholds & subnational/disability microdata (`FRAME_NOT_DEFINED`, 0/10) | 20 | 10 |
| `D012` | Individual | World Bank GNI/capita + **bottom-20% income share** & derived bottom-quintile monthly USD (10/10) | `IND-D012-C1-01`: Retail connectivity basket + amortized smartphone price numerator for bottom quintile (0/10) | 30 | 10 |
| `D064` | Infrastructure | OpenSSF Scorecard hygiene across 6 foundational global OSS projects | `IND-D064-C1-01`: National critical OSS materiality inventory + ≥2 independent maintainer orgs & funding horizon (`FRAME_NOT_DEFINED`, 0/10) | 6 | 10 |
| `D065` | Infrastructure | OpenSSF release checks + **Debian Reproducible Builds live rebuild %** | `IND-D065-C1-01`: National critical software independent rebuild + SLSA v1.2 provenance audit (0/10) | 7 | 10 |
| `D066` | Infrastructure | EU Data Act Ch. VI structural applicability (`DEU`, `EST` only) | `IND-D066-C1-01`: **0/10 countries** publish witnessed cloud workload export, restore, and equivalence exit drills | 2 | 18 |
| `D037` | Bridge | **RoVista RPKI ROV invalid-route filtering** + **APNIC Labs user-weighted DNSSEC validation** + RIPEstat ASNs (10/10) | Direct vs. upstream ROV attribution & MANRS M1 route-leak filtering remain open limitations | 30 | 0 |
| `D044` | Bridge | **None — 0/10 countries** have public open-API accessibility telemetry | `IND-D044-C1-01`: **Complete global blind spot** — lived disabled-user assistive-tech task completion & human WCAG 2.2 AA audits (0/10) | 0 | 10 |
| `D047` | Bridge | World Bank SPI Overall/Data Services (10/10) + **live national catalog API counts** (`DEU`, `EST`, `CHL`) | `IND-D047-C1-01`: Priority dataset inventory timeliness, machine-readability, open license & privacy screening (0/10) | 13 | 17 |

## 2. Scorecard — Individual Track (`INSUFFICIENT COVERAGE / NOT ASSESSED`)

Primary unit: **Person or person-by-service experience** (outer frame retains offline non-users). **Cells:** 90 (`OBSERVED_COMPARABLE`: 30, `OBSERVED_LIMITED`: 30, `NOT_COLLECTED`: 20, `FRAME_NOT_DEFINED`: 10). **Composite score:** *None.*

| Country (M49) | `D001` OONI Conf+Anom % *(Ltd)* | `D001` Legal/Remedy Registry | `D011` Internet Users % *(Comp)* | `D011` Fixed BB /100 *(Ltd)* | `D011` 6-Dim UMC | `D012` GNI/cap US\$ *(Comp)* | `D012` Bottom-20% Income Share *(Comp)* | `D012` Est. Bot-20% US\$/mo *(Ltd)* | `D012` Basket+Device Burden |
|---|---:|---|---:|---:|---|---:|---:|---:|---|
| **DEU** (276) | 4.084% | `NOT_COLLECTED` | 93.5% (2024) | 45.6069 (2024) | `FRAME_NOT_DEFINED` | \$60,200 (2025) | 6.9% (2022) | \$1,731/mo | `NOT_COLLECTED` |
| **EST** (233) | 4.0586% | `NOT_COLLECTED` | 92.238% (2024) | 35.3527 (2024) | `FRAME_NOT_DEFINED` | \$32,310 (2025) | 8.3% (2023) | \$1,117/mo | `NOT_COLLECTED` |
| **USA** (840) | 2.2441% | `NOT_COLLECTED` | 94.6938% (2024) | 38.8572 (2024) | `FRAME_NOT_DEFINED` | \$88,810 (2025) | 5.1% (2024) | \$1,887/mo | `NOT_COLLECTED` |
| **JPN** (392) | 2.2777% | `NOT_COLLECTED` | 85.5415% (2024) | 38.6312 (2023) | `FRAME_NOT_DEFINED` | \$38,340 (2025) | 6.8% (2020) | \$1,086/mo | `NOT_COLLECTED` |
| **BRA** (076) | 3.5494% | `NOT_COLLECTED` | 84.4635% (2024) | 24.0792 (2024) | `FRAME_NOT_DEFINED` | \$10,550 (2025) | 3.9% (2024) | \$171/mo | `NOT_COLLECTED` |
| **CHL** (152) | 2.0417% | `NOT_COLLECTED` | 95.5902% (2024) | 23.7314 (2024) | `FRAME_NOT_DEFINED` | \$16,960 (2025) | 5.8% (2024) | \$410/mo | `NOT_COLLECTED` |
| **IND** (356) | 6.9552% | `NOT_COLLECTED` | 70.0% (2025) | 3.1505 (2024) | `FRAME_NOT_DEFINED` | \$2,760 (2025) | 11.1% (2023) | \$128/mo | `NOT_COLLECTED` |
| **IDN** (360) | 6.8319% | `NOT_COLLECTED` | 72.7808% (2024) | 4.922 (2024) | `FRAME_NOT_DEFINED` | \$5,120 (2025) | 8.3% (2025) | \$177/mo | `NOT_COLLECTED` |
| **KEN** (404) | 4.5494% | `NOT_COLLECTED` | 34.9762% (2024) | 3.0438 (2024) | `FRAME_NOT_DEFINED` | \$2,200 (2025) | 7.1% (2022) | \$65/mo | `NOT_COLLECTED` |
| **ZAF** (710) | 2.6987% | `NOT_COLLECTED` | 78.3576% (2024) | 5.3479 (2024) | `FRAME_NOT_DEFINED` | \$6,270 (2025) | 3.7% (2022) | \$97/mo | `NOT_COLLECTED` |

## 3. Scorecard — Infrastructure Track (`INSUFFICIENT COVERAGE / NOT ASSESSED`)

Primary unit: **Jurisdiction × critical asset/operator/service** (asset metrics never establish lived human outcomes). **Cells:** 53 (`OBSERVED_LIMITED`: 15, `NOT_COLLECTED`: 28, `FRAME_NOT_DEFINED`: 10). **Composite score:** *None.*

### 3A. Global Shared Software Infrastructure Sample (`D064` & `D065`, `OBSERVED_LIMITED`)

| Asset / Ecosystem | `D064` OpenSSF Aggregate (0–10) | `D065` Signed-Releases (-1 = off-GitHub/N/A) | `D065` Debian Reproducible Builds % | Primary National Inventory Status |
|---|---:|---:|---:|---|
| `github.com/openssl/openssl` | **6.3** | 8 | *(see Debian row)* | `FRAME_NOT_DEFINED` / `NOT_COLLECTED` across 10/10 countries |
| `github.com/systemd/systemd` | **8.3** | -1 | *(see Debian row)* | `FRAME_NOT_DEFINED` / `NOT_COLLECTED` across 10/10 countries |
| `github.com/kubernetes/kubernetes` | **7.6** | -1 | *(see Debian row)* | `FRAME_NOT_DEFINED` / `NOT_COLLECTED` across 10/10 countries |
| `github.com/curl/curl` | **8.7** | 10 | *(see Debian row)* | `FRAME_NOT_DEFINED` / `NOT_COLLECTED` across 10/10 countries |
| `github.com/python/cpython` | **7.5** | -1 | *(see Debian row)* | `FRAME_NOT_DEFINED` / `NOT_COLLECTED` across 10/10 countries |
| `github.com/envoyproxy/envoy` | **8.4** | 8 | *(see Debian row)* | `FRAME_NOT_DEFINED` / `NOT_COLLECTED` across 10/10 countries |
| **Debian Archive Continuous Rebuild Testbed** | — | — | **96.0%** | Ecosystem-level bit-identical rebuild benchmark |

### 3B. Jurisdiction-Level Infrastructure Portability & Supply-Chain Readiness (`D064`–`D066`)

| Country (M49) | `D064` National Critical OSS Inventory | `D065` Critical Release Rebuild + SLSA | `D066` Statutory Cloud-Switching Rule | `D066` Live Cloud Switching Drills |
|---|---|---|---|---|
| **DEU** (276) | `FRAME_NOT_DEFINED` | `NOT_COLLECTED` | **EU Data Act Ch. VI** (`OBSERVED_LIMITED`) | `NOT_COLLECTED` |
| **EST** (233) | `FRAME_NOT_DEFINED` | `NOT_COLLECTED` | **EU Data Act Ch. VI** (`OBSERVED_LIMITED`) | `NOT_COLLECTED` |
| **USA** (840) | `FRAME_NOT_DEFINED` | `NOT_COLLECTED` | `NOT_COLLECTED` *(EU law out of scope)* | `NOT_COLLECTED` |
| **JPN** (392) | `FRAME_NOT_DEFINED` | `NOT_COLLECTED` | `NOT_COLLECTED` *(EU law out of scope)* | `NOT_COLLECTED` |
| **BRA** (076) | `FRAME_NOT_DEFINED` | `NOT_COLLECTED` | `NOT_COLLECTED` *(EU law out of scope)* | `NOT_COLLECTED` |
| **CHL** (152) | `FRAME_NOT_DEFINED` | `NOT_COLLECTED` | `NOT_COLLECTED` *(EU law out of scope)* | `NOT_COLLECTED` |
| **IND** (356) | `FRAME_NOT_DEFINED` | `NOT_COLLECTED` | `NOT_COLLECTED` *(EU law out of scope)* | `NOT_COLLECTED` |
| **IDN** (360) | `FRAME_NOT_DEFINED` | `NOT_COLLECTED` | `NOT_COLLECTED` *(EU law out of scope)* | `NOT_COLLECTED` |
| **KEN** (404) | `FRAME_NOT_DEFINED` | `NOT_COLLECTED` | `NOT_COLLECTED` *(EU law out of scope)* | `NOT_COLLECTED` |
| **ZAF** (710) | `FRAME_NOT_DEFINED` | `NOT_COLLECTED` | `NOT_COLLECTED` *(EU law out of scope)* | `NOT_COLLECTED` |

## 4. Scorecard — Bridge Track (`INSUFFICIENT COVERAGE / NOT ASSESSED`)

Primary unit: **Service chain × jurisdiction × affected population**. **Cells:** 70 (`OBSERVED_COMPARABLE`: 20, `OBSERVED_LIMITED`: 23, `NOT_COLLECTED`: 27). **Composite score:** *None.*

| Country (M49) | `D037` RoVista RPKI ROV Filtering % *(Ltd)* | `D037` APNIC DNSSEC Validation % *(Comp)* | `D037` RIS Routed ASNs % *(Ltd)* | `D044` Assistive-Tech Task Success | `D047` World Bank SPI (0–100) *(Comp)* | `D047` Live Open-Data Catalog Count *(Ltd)* | `D047` Priority Inventory Privacy Audit |
|---|---:|---:|---:|---|---:|---:|---|
| **DEU** (276) | **52.76%** (287/544 ASNs) | **80.77%** | 73.38% (2406/3279) | `NOT_COLLECTED` | 90.0554 (2024) | 169,480 datasets | `NOT_COLLECTED` |
| **EST** (233) | **61.54%** (24/39 ASNs) | **96.51%** | 61.16% (148/242) | `NOT_COLLECTED` | 88.7875 (2024) | 5,746 datasets | `NOT_COLLECTED` |
| **USA** (840) | **49.06%** (3133/6386 ASNs) | **31.22%** | 57.07% (18493/32406) | `NOT_COLLECTED` | 90.0588 (2024) | `NOT_COLLECTED` | `NOT_COLLECTED` |
| **JPN** (392) | **37.82%** (118/312 ASNs) | **13.62%** | 54.59% (713/1306) | `NOT_COLLECTED` | 90.9929 (2024) | `NOT_COLLECTED` | `NOT_COLLECTED` |
| **BRA** (076) | **11.81%** (657/5561 ASNs) | **47.88%** | 94.68% (8703/9192) | `NOT_COLLECTED` | 82.3083 (2024) | `NOT_COLLECTED` | `NOT_COLLECTED` |
| **CHL** (152) | **15.07%** (22/146 ASNs) | **7.85%** | 66.16% (303/458) | `NOT_COLLECTED` | 89.3792 (2024) | 3,175 datasets | `NOT_COLLECTED` |
| **IND** (356) | **7.76%** (109/1405 ASNs) | **60.4%** | 45.61% (2890/6336) | `NOT_COLLECTED` | 73.7183 (2024) | `NOT_COLLECTED` | `NOT_COLLECTED` |
| **IDN** (360) | **22.19%** (235/1059 ASNs) | **37.96%** | 70.04% (2908/4152) | `NOT_COLLECTED` | 82.3446 (2024) | `NOT_COLLECTED` | `NOT_COLLECTED` |
| **KEN** (404) | **40.91%** (27/66 ASNs) | **58.8%** | 81.05% (231/285) | `NOT_COLLECTED` | 73.355 (2024) | `NOT_COLLECTED` | `NOT_COLLECTED` |
| **ZAF** (710) | **29.61%** (69/233 ASNs) | **59.05%** | 75.23% (647/860) | `NOT_COLLECTED` | 81.2879 (2024) | `NOT_COLLECTED` | `NOT_COLLECTED` |

## 5. Reproducible Live API Snapshot Log (40/40 HTTP 200)

| Snapshot tag | HTTP | Bytes | SHA-256 (prefix) |
|---|---:|---:|---|
| `wb_it_net_user` | 200 | 23452 | `58931bb79dc958a4…` |
| `wb_it_net_bbnd` | 200 | 23709 | `17da79d601fb6f2d…` |
| `wb_it_cel_sets` | 200 | 23706 | `fd12654f4d855fee…` |
| `wb_ny_gnp_pcap` | 200 | 22184 | `138b1e63df85eab3…` |
| `wb_si_dst_frst20` | 200 | 20973 | `e6bbb4cb739b8703…` |
| `wb_si_pov_gini` | 200 | 18623 | `813d7b48e576832c…` |
| `wb_spi_ovrl` | 200 | 22953 | `a446f4fbb342a3aa…` |
| `wb_spi_pil2` | 200 | 24232 | `fd674ade393541a8…` |
| `ooni_webconn_DE` | 200 | 272 | `3c7665c4e34ff932…` |
| `ooni_webconn_EE` | 200 | 266 | `7ca7a1c8e8682ec6…` |
| `ooni_webconn_US` | 200 | 275 | `f2ccfaec3e78cdce…` |
| `ooni_webconn_JP` | 200 | 267 | `69db9307f1a4573d…` |
| `ooni_webconn_BR` | 200 | 272 | `a8a2bea95f18eebb…` |
| `ooni_webconn_CL` | 200 | 262 | `4dbfe3ee439b9692…` |
| `ooni_webconn_IN` | 200 | 272 | `065f5908dee11016…` |
| `ooni_webconn_ID` | 200 | 272 | `d839168d4d54291b…` |
| `ooni_webconn_KE` | 200 | 267 | `5b066081e09660c1…` |
| `ooni_webconn_ZA` | 200 | 264 | `ee3be2a4b3c8681c…` |
| `ripestat_routing_DE` | 200 | 277661 | `79ffef6c3ab2e78b…` |
| `ripestat_routing_EE` | 200 | 270832 | `be2878d277795c2a…` |
| `ripestat_routing_US` | 200 | 283035 | `d6f3484462cccdef…` |
| `ripestat_routing_JP` | 200 | 274699 | `d0c432bf272f6d18…` |
| `ripestat_routing_BR` | 200 | 277688 | `c1455a830b2ca9fe…` |
| `ripestat_routing_CL` | 200 | 273314 | `03cabe79501c9742…` |
| `ripestat_routing_IN` | 200 | 276879 | `0046c3235e8a3727…` |
| `ripestat_routing_ID` | 200 | 275818 | `d414f8421c9e50b0…` |
| `ripestat_routing_KE` | 200 | 271170 | `e55b53ca8e7fb3dd…` |
| `ripestat_routing_ZA` | 200 | 273510 | `a50b922504b0daf4…` |
| `rovista_global_asns` | 200 | 6378720 | `faba9eee784bcc65…` |
| `apnic_dnssec_global` | 200 | 537857 | `053686e3b01c4e19…` |
| `openssf_openssl` | 200 | 7735 | `ba2a91b113ed347b…` |
| `openssf_systemd` | 200 | 17578 | `206c2974f5c56520…` |
| `openssf_kubernetes` | 200 | 16722 | `1ad6eefd3dfbb3b3…` |
| `openssf_curl` | 200 | 10462 | `dba92b09757f2408…` |
| `openssf_cpython` | 200 | 25449 | `413f3574f9be12de…` |
| `openssf_envoy` | 200 | 44617 | `db2a096d368ab130…` |
| `debian_reproducible_stats` | 200 | 59185 | `18ee47d43c4c9147…` |
| `ckan_deu` | 200 | 220 | `57da7a5c6060fec1…` |
| `ckan_est` | 200 | 445 | `10a89dea2ba02127…` |
| `ckan_chl` | 200 | 215 | `fc377a50b7ae52c6…` |
