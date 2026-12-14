# Open Digital Sovereignty Observatory — Expanded Tier 1 Global Edition (`v0.4.0`)

**Generated:** 2026-12-13 (`2026-12-13T19:23:51Z`)  
**Scope:** Adds **9 next-wave departments (8 Tier 1 + 1 Tier 2 `D095`)** (`D013`, `D014`, `D032`, `D034`, `D054`, `D074`, `D094`, `D095`, `D098` + polished `D065`) across all **217 UN M49 economies**, expanding the combined Observatory (`v0.3.0` + `v0.4.0`) to **20 live departments** and **5,231 total global coverage cells** (`3,487` in `v0.3.0` + `1,744` in `v0.4.0`).  
**Record status:** `DRAFT_PROTOTYPE_NOT_BASELINE` | **Global baseline:** `NOT_ESTABLISHED` | **Global guarantee:** `false` | **Thresholds:** `NOT_PROPOSED`  
**Release status across all 3 tracks:** **`INSUFFICIENT COVERAGE / NOT ASSESSED`**

> **Non-compensatory & honest-missingness rule:** Individual, Infrastructure, and Bridge tracks remain strictly separate with **no cross-track composite average**. Missing (`NOT_COLLECTED`) and non-comparable (`NOT_COMPARABLE`, including OpenSSF off-GitHub `-1` sentinels) cells remain `value: null`.

## 1. New `v0.4.0` Tier 1 Global Coverage & Missingness Table (217 UN M49 Economies)

Across **1744 new `v0.4.0` coverage cells** (`OBSERVED_COMPARABLE`: **738**, `OBSERVED_LIMITED`: **86**, `NOT_COLLECTED`: **917**, `NOT_COMPARABLE`: **3**):

| Dept | Track | Indicator ID | Global Open-API Feed | Observed (of 217) | Coverage % | Missing / Unreported |
|---|---|---|---|---:|---:|---:|
| `D013` | Individual | `IND-D013-P01-SDG-5B1-PHONE-OWN` | UN SDG API 5.b.1 (mobile phone ownership, since 2020) | 178 | 82.0% | 39 |
| `D014` | Individual | `IND-D014-P01-SDG-441-SKILLS-MAX` | UN SDG API 4.4.1 (ICT skills reporting, since 2022) | 31 | 14.3% | 186 |
| `D032` | Bridge | `IND-D032-P01-SDG-9C1-4G-COV` | UN SDG API 9.c.1 (4G mobile population coverage, since 2022) | 210 | 96.8% | 7 |
| `D034` | Bridge | `IND-D034-P01-PEERINGDB-ACTIVE-IXPS` | PeeringDB /api/ix (active domestic IXPs) | 0 | 0.0% | 217 |
| `D074` | Bridge | `IND-D074-P01-FINDEX-ACCOUNT-OWN` | World Bank Global Findex (adult account ownership) | 161 | 74.2% | 56 |
| `D094` | Bridge | `IND-D094-P01-SDG-1251-EWASTE` | UN SDG API 12.5.1 (formal e-waste reporting, since 2020) | 50 | 23.0% | 167 |
| `D095` | Bridge | `IND-D095-P01-PEERINGDB-COLO-FACILITIES` | PeeringDB /api/fac (network colocation facilities) | 0 | 0.0% | 217 |
| `D098` | Bridge | `IND-D098-P01-WDI-SPI-PIL4-SOURCES` | World Bank SPI Pillar 4 (Data Sources & disaggregation base) | 189 | 87.1% | 28 |

## 2. Headline Empirical Findings from `v0.4.0` Global Feeds

- **Global Interconnection & Colocation Concentration (`D034` & `D095`, PeeringDB):** PeeringDB live status: `/api/ix` HTTP `429` (`0` active IXPs), `/api/fac` HTTP `429` (`0` active facilities); any rate-limited endpoint is recorded explicitly as `NOT_COLLECTED` (`value: null`).
- **Global Vulnerability Disclosure & Exploitation Scale (`D054`):** FIRST EPSS scores **426,203 published CVEs** daily (as of `2026-12-13`); CISA KEV `v2026.12.11` mandates a median remediation window of **`21.0` days** across `1,826` actively exploited vulnerabilities.
- **Empirical Confirmation of Global Digital-Skills & Device-Ownership Reporting Gaps (`D013` & `D014`):** Only **31 / 217 economies** reported any UN SDG `4.4.1` ICT skill survey since 2022, and only **178 / 217 economies** reported SDG `5.b.1` mobile-phone ownership since 2020.
- **Independent-Audit Polish Applied (`D065`):** Off-GitHub OSS release workflows (`systemd`, `kubernetes`, `cpython`) are cleanly recorded as `NOT_COMPARABLE` with `value: null` rather than numeric sentinel `-1`.

## 3. Reproducible Live API Snapshot Log (19/21 HTTP 200)

| Snapshot Tag | HTTP | Bytes | SHA-256 |
|---|---:|---:|---|
| `wb_all_spi_pil1` | 200 | 687,271 | `5487b2bd1ddb214e674d7775f2480492f9895fe935634acc6575a854c9c96f5f` |
| `wb_all_spi_pil3` | 200 | 713,328 | `a9ad663631a0abb80333442f11cad0b1a71bf4f005d479af10d30539e49a5edf` |
| `wb_all_spi_pil4` | 200 | 715,573 | `92985ed2d484d4aebb04768dcbfcd0e900bc0f76de7909de2345a934502078a6` |
| `wb_all_spi_pil5` | 200 | 644,807 | `c7bb27d89decd0d0f20af73cf31364110a8ea588095ac6bda23e8399f7bfa948` |
| `wb_all_mob_sub` | 200 | 633,478 | `91f83a3d349d7fa4649f6b84aa184b39f65db2f02d3f3c40ac40164748a2f5bb` |
| `wb_all_findex_all` | 200 | 479,430 | `cd378afe4c1d8e83076e7beb942a22c4870cc24710a6d43000f0dcbfce594a25` |
| `wb_all_findex_fem` | 200 | 496,558 | `d669e1007db672eca0fb4fa9f3e806b8972ecba34d8d6a6483cd8208ba28502f` |
| `sdg_9c1_mobile_cov` | 200 | 542,807 | `64021dc6216f8b2511cbd18587338848e93c9f1d4b1dba599e1ff6e3b89543c5` |
| `sdg_5b1_phone_own` | 200 | 161,683 | `7ec5d4802e375b76cd3f919fddf294363f6052fd76de64e9678ed09f838ed7cf` |
| `sdg_441_ict_skills` | 200 | 3,505,594 | `0984a5920544df16d76c0f6f7f3ef611143d0d06502cfc708ba148cb59fe8667` |
| `sdg_1251_ewaste` | 200 | 201,514 | `b03f146221062aecc881d872190e902dbe1642291afbf65bac6800c7694932a2` |
| `peeringdb_ix_global` | 429 | 0 | ERR `HTTPError: HTTP Error 429: Too Many Requests` |
| `peeringdb_fac_global` | 429 | 0 | ERR `HTTPError: HTTP Error 429: Too Many Requests` |
| `first_epss_top100` | 200 | 9,406 | `33076ae75e7346b81666446826bc5a5d52808eb32e3b25bb495b9521af9618bf` |
| `cisa_kev_catalog` | 200 | 1,937,523 | `efe803f6ad8c0da7e5989c87c658b3ebc656f59d9b9bbc47e84506ddfc232c22` |
| `openssf_openssl` | 200 | 7,735 | `ba2a91b113ed347b9d2fd8f9ab0a090646be96a150ccd5a3d8d5ba450005e8c6` |
| `openssf_systemd` | 200 | 17,578 | `80a1f047e28464a12d80d872cd312a697c4507f0b503ea00e705d45e5305556a` |
| `openssf_kubernetes` | 200 | 16,722 | `1ad6eefd3dfbb3b374b560edf0030a6181ec5727f128b2730d2e12f889616945` |
| `openssf_curl` | 200 | 10,462 | `dba92b09757f24082e0baa92e761b762897439867238ed7be13ab10a3aa33aa9` |
| `openssf_cpython` | 200 | 25,449 | `413f3574f9be12def2927e2fd3367a59dc0d856901d2c6ec7546c7dbc48b7591` |
| `openssf_envoy` | 200 | 44,617 | `03fb37dbebf3b693ca80b8c85d7296577db5ed3cb06cd7f338dde2c1debdab2f` |
