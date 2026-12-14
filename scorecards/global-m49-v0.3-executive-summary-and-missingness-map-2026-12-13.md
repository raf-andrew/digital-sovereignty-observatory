# Open Digital Sovereignty Observatory — Global UN M49 Edition (`v0.3.0`)
## Executive Summary, Regional Track Rollups & Global Missingness Map

**Generated:** 2026-12-13 (`2026-12-13T17:52:31Z`)  
**Global Panel:** **217** sovereign countries and economies (World Bank non-aggregate panel mapped to UN M49; 1 economy without official UN M49 code recorded as `000`: `XKX`) + **Global Shared Infrastructure** (CISA KEV, 6 OpenSSF Scorecard OSS assets, Debian Reproducible Builds)  
**Record status:** `DRAFT_PROTOTYPE_NOT_BASELINE` | **Global baseline:** `NOT_ESTABLISHED` | **Global guarantee:** `false` | **Thresholds:** `NOT_PROPOSED`  
**Release status across all 3 tracks:** **`INSUFFICIENT COVERAGE / NOT ASSESSED`**

> **Non-compensatory & honest-missingness rule:** Individual, Infrastructure, and Bridge tracks are strictly separate with **no cross-track composite average** and no global sovereignty country ranking. Every missing (`NOT_COLLECTED`) or undefined-frame (`FRAME_NOT_DEFINED`) observation remains `value: null` and is reported upfront as a first-class empirical finding.

---

## 1. Global Missingness & Coverage Map Across All Economies

Across **3,487 total coverage cells** (`OBSERVED_COMPARABLE`: **1,143**, `OBSERVED_LIMITED`: **772**, `NOT_COLLECTED`: **1,355**, `FRAME_NOT_DEFINED`: **217**):

| Dept | Track | Indicator ID | Measurement Scope | Target Status Class | Observed (of 217) | Coverage % | Missing / Unframed |
|---|---|---|---|---|---:|---:|---:|
| `D001` | Individual | `IND-D001-P01-OONI-WEBCONN` | OONI 90-day web connectivity conf+anom % (volunteer probes) | OBSERVED_LIMITED | 189 | 87.1% | 28 |
| `D001` | Individual | `IND-D001-C1-01` | Primary: Legal-basis, duration & remedy restriction registry | NOT_COLLECTED (Blind Spot) | 0 | 0.0% | 217 |
| `D011` | Individual | `IND-D011-P01-WDI-NETUSERS` | World Bank/ITU individuals using Internet (% population) | OBSERVED_COMPARABLE | 207 | 95.4% | 10 |
| `D011` | Individual | `IND-D011-P02-WDI-FIXEDBB` | World Bank/ITU fixed broadband subscriptions per 100 | OBSERVED_LIMITED | 208 | 95.9% | 9 |
| `D011` | Individual | `IND-D011-C1-01` | Primary: 6-dimension Universal & Meaningful Connectivity (UMC) | FRAME_NOT_DEFINED (Blind Spot) | 0 | 0.0% | 217 |
| `D012` | Individual | `IND-D012-P01-WDI-GNIPCAP-DENOM` | World Bank GNI per capita (Atlas current US$) | OBSERVED_COMPARABLE | 203 | 93.5% | 14 |
| `D012` | Individual | `IND-D012-P03-WDI-BOTTOM20-SHARE` | World Bank PIP bottom-20% national income share (%) | OBSERVED_COMPARABLE | 147 | 67.7% | 70 |
| `D012` | Individual | `IND-D012-P04-DERIVED-BOT20-MONTHLY-USD` | Derived inequality-adjusted bottom-20% monthly income (US$/mo) | OBSERVED_LIMITED | 146 | 67.3% | 71 |
| `D012` | Individual | `IND-D012-C1-01` | Primary: Retail connectivity basket + 24-mo smartphone burden | NOT_COLLECTED (Blind Spot) | 0 | 0.0% | 217 |
| `D037` | Bridge | `IND-D037-C1-01` | RoVista RPKI ROV invalid-route filtering (% measured ASNs >=0.5) | OBSERVED_LIMITED | 214 | 98.6% | 3 |
| `D037` | Bridge | `IND-D037-P02-APNIC-DNSSEC-VALIDATION` | APNIC Labs active user-weighted DNSSEC validation (%) | OBSERVED_COMPARABLE | 208 | 95.9% | 9 |
| `D044` | Bridge | `IND-D044-C1-01` | Primary: Lived assistive-tech public-service task completion | NOT_COLLECTED (Blind Spot) | 0 | 0.0% | 217 |
| `D047` | Bridge | `IND-D047-P01-WDI-SPI-OVERALL` | World Bank Statistical Performance Index (SPI Overall 0-100) | OBSERVED_COMPARABLE | 188 | 86.6% | 29 |
| `D047` | Bridge | `IND-D047-P03-WDI-SPI-PIL2` | World Bank SPI Pillar 2 Data Services (0-100) | OBSERVED_COMPARABLE | 190 | 87.6% | 27 |
| `D047` | Bridge | `IND-D047-C1-01` | Primary: Priority open-data inventory timeliness & privacy audit | NOT_COLLECTED (Blind Spot) | 0 | 0.0% | 217 |
| `D066` | Infrastructure | `IND-D066-C1-01` | Primary: Witnessed cloud workload export/restore switching drills | NOT_COLLECTED (Blind Spot) | 0 | 0.0% | 217 |

**Headline Empirical Blind-Spot Findings:**
- **0.0% global open-API coverage (0/217 economies)** exists for all 6 primary human-rights, lived-accessibility, inequality-adjusted affordability burden, open-data privacy screening, and witnessed cloud-exit drill indicators (`IND-D001-C1-01`, `IND-D011-C1-01`, `IND-D012-C1-01`, `IND-D044-C1-01`, `IND-D047-C1-01`, `IND-D066-C1-01`).
- Even among observed open proxies, global coverage is uneven: bottom-20% income distribution (`SI.DST.FRST.20`) is absent in dozens of economies over the last 10 years, leaving inequality-adjusted affordability denominators unobservable precisely where household survey infrastructure is thinnest.

---

## 2. Scorecard — Individual Track Regional Rollup (`INSUFFICIENT COVERAGE / NOT ASSESSED`)

Primary unit: **Person or person-by-service experience** (outer frame retains offline non-users). **Cells:** 1,953 (`OBSERVED_COMPARABLE`: 557, `OBSERVED_LIMITED`: 543, `NOT_COLLECTED`: 636, `FRAME_NOT_DEFINED`: 217). **Cross-track composite score:** *None.*

| World Bank Region | Economies | `D001` OONI Conf+Anom Median *(Ltd)* | `D011` Internet Users Median *(Comp)* | `D011` Fixed BB/100 Median *(Ltd)* | `D012` GNI/cap Median *(Comp)* | `D012` Bot-20% Share Median *(Comp)* | `D012` Est. Bot-20% US\$/mo Median *(Ltd)* | Primary Blind Spots (`D001`/`D011`/`D012`) |
|---|---:|---|---|---|---|---|---|---|
| **East Asia & Pacific** | 37 | **3.05%** (24/37) | **82.5%** (32/37) | **7.8** (34/37) | **\$7,690** (33/37) | **7.6%** (17/37) | **\$218/mo** (17/37) | `0/37` observed |
| **Europe & Central Asia** | 58 | **2.91%** (54/58) | **91.6%** (56/58) | **34.7** (55/58) | **\$26,410** (53/58) | **7.8%** (47/58) | **\$826/mo** (47/58) | `0/58` observed |
| **Latin America & Caribbean** | 42 | **2.25%** (32/42) | **79.7%** (39/42) | **17.5** (39/42) | **\$12,000** (39/42) | **5.5%** (21/42) | **\$185/mo** (21/42) | `0/42` observed |
| **Middle East, North Africa, Afghanistan & Pakistan** | 23 | **6.56%** (23/23) | **85.3%** (23/23) | **11.1** (23/23) | **\$5,260** (23/23) | **7.6%** (13/23) | **\$136/mo** (13/23) | `0/23` observed |
| **North America** | 3 | **2.24%** (3/3) | **94.7%** (3/3) | **42.5** (3/3) | **\$88,810** (3/3) | **6.4%** (2/3) | **\$1,849/mo** (2/3) | `0/3` observed |
| **South Asia** | 6 | **2.56%** (6/6) | **62.3%** (6/6) | **8.3** (6/6) | **\$3,575** (6/6) | **8.8%** (6/6) | **\$136/mo** (6/6) | `0/6` observed |
| **Sub-Saharan Africa** | 48 | **4.25%** (47/48) | **34.5%** (48/48) | **0.6** (48/48) | **\$1,355** (46/48) | **7.0%** (41/48) | **\$38/mo** (40/48) | `0/48` observed |
| **Global Panel (All Regions)** | **217** | **3.19%** (189/217) | **81.6%** (207/217) | **13.4** (208/217) | **\$8,090** (203/217) | **7.2%** (147/217) | **\$199/mo** (146/217) | `0/217` observed |

---

## 3. Scorecard — Bridge Track Regional Rollup (`INSUFFICIENT COVERAGE / NOT ASSESSED`)

Primary unit: **Service chain × jurisdiction × affected population**. **Cells:** 1,302 (`OBSERVED_COMPARABLE`: 586, `OBSERVED_LIMITED`: 214, `NOT_COLLECTED`: 502). **Cross-track composite score:** *None.*

| World Bank Region | Economies | `D037` RoVista RPKI ROV Median *(Ltd)* | `D037` APNIC DNSSEC Median *(Comp)* | `D047` World Bank SPI Overall Median *(Comp)* | `D047` SPI Pillar 2 Data Services Median *(Comp)* | `D044` Accessibility Pilot | `D047` Open-Data Privacy Audit |
|---|---:|---|---|---|---|---|---|
| **East Asia & Pacific** | 37 | **23.3%** (36/37) | **72.5%** (32/37) | **63.0** (29/37) | **64.3** (29/37) | `NOT_COLLECTED` (0/37) | `NOT_COLLECTED` (0/37) |
| **Europe & Central Asia** | 58 | **33.2%** (56/58) | **52.8%** (56/58) | **86.6** (49/58) | **90.1** (51/58) | `NOT_COLLECTED` (0/58) | `NOT_COLLECTED` (0/58) |
| **Latin America & Caribbean** | 42 | **18.1%** (42/42) | **46.4%** (42/42) | **69.0** (32/42) | **68.1** (32/42) | `NOT_COLLECTED` (0/42) | `NOT_COLLECTED` (0/42) |
| **Middle East, North Africa, Afghanistan & Pakistan** | 23 | **40.0%** (23/23) | **61.3%** (23/23) | **63.5** (23/23) | **66.3** (23/23) | `NOT_COLLECTED` (0/23) | `NOT_COLLECTED` (0/23) |
| **North America** | 3 | **49.1%** (3/3) | **32.3%** (3/3) | **91.2** (2/3) | **94.2** (2/3) | `NOT_COLLECTED` (0/3) | `NOT_COLLECTED` (0/3) |
| **South Asia** | 6 | **12.2%** (6/6) | **47.9%** (6/6) | **68.0** (6/6) | **66.4** (6/6) | `NOT_COLLECTED` (0/6) | `NOT_COLLECTED` (0/6) |
| **Sub-Saharan Africa** | 48 | **33.3%** (48/48) | **63.6%** (46/48) | **61.7** (47/48) | **65.7** (47/48) | `NOT_COLLECTED` (0/48) | `NOT_COLLECTED` (0/48) |
| **Global Panel (All Regions)** | **217** | **30.1%** (214/217) | **58.2%** (208/217) | **69.3** (188/217) | **69.3** (190/217) | `NOT_COLLECTED` (0/217) | `NOT_COLLECTED` (0/217) |

---

## 4. Scorecard — Infrastructure Track (`INSUFFICIENT COVERAGE / NOT ASSESSED`)

Primary unit: **Jurisdiction × critical asset/operator/service** (shared infrastructure telemetry never establishes lived human outcomes). **Cells:** 232 (`OBSERVED_LIMITED`: 15, `NOT_COLLECTED`: 217). **Cross-track composite score:** *None.*

### 4A. Global Exploited Vulnerability Supply-Chain Exposure — CISA KEV (`D052` / `D063`, `GLB`)

| Dept | Indicator ID | Metric | Observed Value | Catalog Metadata | Status |
|---|---|---|---:|---|---|
| `D052` | `IND-D052-P01-CISA-KEV-COUNT` | Cataloged Known Exploited Vulnerabilities (CVEs) | **1,826** | v`2026.12.11` (2026-12-11T20:18:40.5654Z), 305 vendors, 342 added in 2026 | `OBSERVED_LIMITED` |
| `D063` | `IND-D063-P01-CISA-KEV-RANSOMWARE-SHARE` | KEV Share Linked to Known Ransomware Campaigns | **19.93%** | 364 of 1,826 cataloged KEVs | `OBSERVED_LIMITED` |

### 4B. Global Shared OSS & Reproducible Builds Telemetry (`D064` & `D065`, `GLB`)

| Asset / Ecosystem | `D064` OpenSSF Aggregate (0–10) | `D065` Signed-Releases (-1 = off-GitHub/N/A) | `D065` Debian Reproducible Builds % | Status |
|---|---:|---:|---:|---|
| `github.com/openssl/openssl` | **6.3** | 8 | *(see Debian row)* | `OBSERVED_LIMITED` |
| `github.com/systemd/systemd` | **8.3** | -1 | *(see Debian row)* | `OBSERVED_LIMITED` |
| `github.com/kubernetes/kubernetes` | **7.6** | -1 | *(see Debian row)* | `OBSERVED_LIMITED` |
| `github.com/curl/curl` | **8.7** | 10 | *(see Debian row)* | `OBSERVED_LIMITED` |
| `github.com/python/cpython` | **7.5** | -1 | *(see Debian row)* | `OBSERVED_LIMITED` |
| `github.com/envoyproxy/envoy` | **8.4** | 8 | *(see Debian row)* | `OBSERVED_LIMITED` |
| **Debian Archive Continuous Rebuild Testbed** | — | — | **96.0%** | `OBSERVED_LIMITED` |

### 4C. Global Cloud Portability Blind Spot (`D066`)

- **`IND-D066-C1-01` (Witnessed cloud workload export, restore, and functional-equivalence switching drills):** **`NOT_COLLECTED` across 100.0% (217/217) of economies.**

---

## 5. Single-Indicator Empirical Highlights (Top 5 & Bottom 5 Observed Economies)

> These highlights report empirical extremes for **individual open indicators only**. They are **never** overall digital sovereignty rankings and exclude economies with `NOT_COLLECTED` values.

| Indicator (Single-Metric Empirical Distribution) | Eligible Observed | Top 5 Highest Observed | Bottom 5 Lowest Observed |
|---|---:|---|---|
| D011 Internet Users (% population, WDI/ITU) | 207 | `SAU` 100.0%; `KWT` 100.0%; `BHR` 100.0%; `ARE` 100.0%; `DNK` 99.8% | `SSD` 6.7%; `BDI` 8.6%; `UGA` 8.9%; `TCD` 12.6%; `CAF` 13.8% |
| D012 Estimated Bottom-20% Monthly Per-Capita Income (US$/mo, Derived WDI+PIP) | 146 | `NOR` \$3,690/mo; `ISL` \$3,494/mo; `CHE` \$3,494/mo; `IRL` \$3,349/mo; `DNK` \$2,927/mo | `BDI` \$7/mo; `MOZ` \$11/mo; `CAF` \$13/mo; `COD` \$16/mo; `MDG` \$17/mo |
| D037 RoVista RPKI ROV Invalid-Route Filtering (% ASNs >=0.5, filtered to economies with >=10 measured ASNs) | 132 | `MLT` 76.92% (n=13); `LBN` 69.72% (n=109); `CZE` 67.49% (n=323); `BTN` 66.67% (n=12); `MNG` 64.86% (n=37) | `NPL` 2.53% (n=79); `BGD` 4.03% (n=794); `AGO` 4.17% (n=24); `NIC` 6.25% (n=16); `ZMB` 6.25% (n=16) |
| D037 APNIC Labs Active User-Weighted DNSSEC Validation (%) | 208 | `GRL` 100.00%; `GRD` 99.56%; `VCT` 99.01%; `GHA` 98.24%; `GUY` 97.77% | `KWT` 0.66%; `MCO` 1.67%; `CUB` 2.87%; `CHN` 3.11%; `KOR` 3.19% |
| D047 World Bank Statistical Performance Index Overall (0–100) | 188 | `NOR` 94.1; `SWE` 92.7; `CAN` 92.4; `DNK` 92.1; `ESP` 91.8 | `SSD` 27.1; `TKM` 29.7; `GNQ` 32.1; `SYR` 32.4; `LBY` 34.8 |
| D001 OONI 90-Day Web Connectivity Confirmed+Anomaly Rate (%, filtered to economies with >=1,000 measurements) | 164 | `CHN` 55.42% (n=3,052,094); `IRN` 41.64% (n=1,843,716); `RUS` 33.75% (n=18,561,382); `CUB` 30.89% (n=66,186); `MMR` 23.53% (n=327,876) | `TCD` 0.81% (n=1,230); `SSD` 1.33% (n=1,659); `BTN` 1.34% (n=1,646); `SWZ` 1.36% (n=6,037); `GTM` 1.44% (n=37,332) |

---

## 6. Reproducible Live API Snapshot Log (18/18 HTTP 200)

| Snapshot Tag | HTTP | Bytes | SHA-256 |
|---|---:|---:|---|
| `wb_countries` | 200 | 113,954 | `c9acf3932785191a649cbc04c3056af4cf64a236e5c3b49d49be25ddb0440bce` |
| `wb_all_it_net_user` | 200 | 628,809 | `173fbb9f8b98f52277d63324d03d2d23e4caef34db1b031d6d945325e4414aeb` |
| `wb_all_it_net_bbnd` | 200 | 633,257 | `d6eeaccfad94ced8608ea397884405332489aef27d89d2ce3aa4fee8367fb73e` |
| `wb_all_ny_gnp_pcap` | 200 | 606,643 | `b7c1522afd736b406994016a6461772305eda5ee0a1f0443cb67ee544c429a62` |
| `wb_all_si_dst_frst20` | 200 | 570,321 | `818983fdbf41bd6ba57bd7e7e9076702242309a7d79ec7ee2b170fd11916a99a` |
| `wb_all_spi_ovrl` | 200 | 612,427 | `403be4f68c036b3eb6570be88ba69cd0dd8fe0b0abef91da6598352d066aac94` |
| `wb_all_spi_pil2` | 200 | 646,765 | `9fbed0af54e7578adee71338d4c6946d6b7e7b47ecf7f551e7a823bca464be17` |
| `ooni_webconn_global` | 200 | 24,474 | `f414f2e982618595c53a8be1514dc60b8fb65c057c47785626bc91e6fd617be1` |
| `rovista_global_asns` | 200 | 6,378,720 | `faba9eee784bcc658da83526e034df9dcbedad4123906be8813fd24de7bdd5df` |
| `apnic_dnssec_global` | 200 | 536,574 | `6e7f4f09e394a40eb04674761acddb3c72cfa8d65b260971d6dd468cafac3bf4` |
| `cisa_kev_catalog` | 200 | 1,937,523 | `efe803f6ad8c0da7e5989c87c658b3ebc656f59d9b9bbc47e84506ddfc232c22` |
| `openssf_openssl` | 200 | 7,735 | `ba2a91b113ed347b9d2fd8f9ab0a090646be96a150ccd5a3d8d5ba450005e8c6` |
| `openssf_systemd` | 200 | 17,578 | `80a1f047e28464a12d80d872cd312a697c4507f0b503ea00e705d45e5305556a` |
| `openssf_kubernetes` | 200 | 16,722 | `1ad6eefd3dfbb3b374b560edf0030a6181ec5727f128b2730d2e12f889616945` |
| `openssf_curl` | 200 | 10,462 | `dba92b09757f24082e0baa92e761b762897439867238ed7be13ab10a3aa33aa9` |
| `openssf_cpython` | 200 | 25,449 | `413f3574f9be12def2927e2fd3367a59dc0d856901d2c6ec7546c7dbc48b7591` |
| `openssf_envoy` | 200 | 44,617 | `03fb37dbebf3b693ca80b8c85d7296577db5ed3cb06cd7f338dde2c1debdab2f` |
| `debian_reproducible_stats` | 200 | 59,183 | `6071ee55b28fc9c30fe66656a9922387f4495583679e788151caddcaf28d5e7d` |
