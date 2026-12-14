# Open Digital Sovereignty Observatory — Complete Tier 1 Global Edition (`v0.5.0`)

**Generated:** 2026-12-13 (`2026-12-14T00:05:00Z`)  
**Scope:** Completes **ALL 26 / 26 `TIER_1_OPEN_API_READY` departments** across all **217 UN M49 economies** by adding the final **11 Tier 1 departments** (`D020`, `D031`, `D035`, `D050`, `D056`, `D061`, `D069`, `D070`, `D075`, `D087`, `D093`) plus live `D034` TeleGeography/PCH interconnection feeds (PeeringDB retry HTTP `429`, retained as `NOT_COLLECTED`). Expands the combined Global Observatory (`v0.3.0` + `v0.4.0` + `v0.5.0`) to **31 live departments** (**100% of Tier 1**) and **7,410 total global coverage cells**.  
**Record status:** `DRAFT_PROTOTYPE_NOT_BASELINE` | **Global baseline:** `NOT_ESTABLISHED` | **Global guarantee:** `false` | **Thresholds:** `NOT_PROPOSED`  
**Release status across all 3 tracks:** **`INSUFFICIENT COVERAGE / NOT ASSESSED`**

> **Non-compensatory & honest-missingness rule:** Individual (`6/6` Tier 1 live; `12/20` Tier 3 permanently partner/field-gated), Infrastructure (`5/5` Tier 1 live), and Bridge (`15/15` Tier 1 live) remain strictly separate with **no cross-track composite average**. Missing (`NOT_COLLECTED`) and non-comparable (`NOT_COMPARABLE`) cells remain `value: null`.

## 1. New `v0.5.0` Global Coverage & Missingness Table (217 UN M49 Economies)

Across **2,179 new `v0.5.0` coverage cells** (`OBSERVED_COMPARABLE`: **125**, `OBSERVED_LIMITED`: **1736**, `NOT_COLLECTED`: **315**, `NOT_COMPARABLE`: **3**):

| Dept | Track | Indicator ID | Global Open-API Feed | Observed (of 217) | Coverage % | Missing / Unreported |
|---|---|---|---|---:|---:|---:|
| `D020` | Individual | `IND-D020-P01-WDI-RURAL-ELECTRICITY` | World Bank WDI EG.ELC.ACCS.RU.ZS (rural electricity access %) | 211 | 97.2% | 6 |
| `D031` | Bridge | `IND-D031-P01-WDI-SECURE-SERVERS-P6` | World Bank WDI / Netcraft IT.NET.SECR.P6 (secure servers/1M) | 215 | 99.1% | 2 |
| `D034` | Bridge | `IND-D034-P03-TG-SUBSEA-LANDING-POINTS` | TeleGeography v3 (mapped submarine cable landing points) | 217 | 100.0% | 0 |
| `D034` | Bridge | `IND-D034-P04-PCH-ACTIVE-IXPS` | Packet Clearing House (PCH active domestic IXPs) | 217 | 100.0% | 0 |
| `D035` | Bridge | `IND-D035-P01-WDI-ICT-SERVICE-EXPORTS` | World Bank WDI BX.GSR.CCIS.ZS (ICT service exports % BoP) | 184 | 84.8% | 33 |
| `D061` | Infrastructure | `IND-D061-P01-WDI-ICT-GOODS-IMPORTS` | World Bank WDI / UNCTAD TM.VAL.ICTG.ZS.UN (ICT goods imports %) | 184 | 84.8% | 33 |
| `D069` | Infrastructure | `IND-D069-P01-WDI-HITECH-EXPORTS` | World Bank WDI TX.VAL.TECH.MF.ZS (high-tech exports % manuf) | 182 | 83.9% | 35 |
| `D070` | Infrastructure | `IND-D070-P01-WDI-RD-RESEARCHERS-P6` | World Bank WDI / UNESCO UIS SP.POP.SCIE.RD.P6 (R&D researchers/1M) | 124 | 57.1% | 93 |
| `D075` | Bridge | `IND-D075-P01-WDI-NEW-BUSINESS-DENSITY` | World Bank Entrepreneurship IC.BUS.NDNS.ZS (new firm density) | 181 | 83.4% | 36 |
| `D093` | Bridge | `IND-D093-P01-WDI-NET-ODA-USD` | World Bank WDI / OECD DAC DT.ODA.ALLD.CD (net ODA inflows USD) | 140 | 64.5% | 77 |

## 2. Headline Empirical Findings from `v0.5.0` Global Feeds

- **100% Tier 1 Open-API Coverage Achieved (`26 / 26`):** All `6/6` Individual, `5/5` Infrastructure, and `15/15` Bridge `TIER_1_OPEN_API_READY` departments from the 100-Department Matrix are now empirically backed by archived, SHA-256-verified public API snapshots (`31` total live departments combined across `v0.3`–`v0.5`).
- **Global Subsea Cable & IXP Resilience (`D034`):** TeleGeography maps **`715` submarine cable systems** and **`1,930` landing points** across 217 economies (**`53` economies have `0` mapped subsea landing points**, reflecting landlocked states and indirect transit reliance). PCH Directory lists **`911` active IXPs** globally (**`60` / 217 economies have `0` PCH-listed active domestic IXPs**). PeeringDB retry status: `/api/ix` HTTP `429` (`NOT_COLLECTED` — rate-limited; `v0.4` `value: null` cells retained), `/api/fac` HTTP `429` (`NOT_COLLECTED` — rate-limited; `v0.4` `value: null` cells retained).
- **Global Digital Public Goods & AI Safety Registries (`D050` & `D087`):** DPGA official GitHub registry lists **`166` verified Digital Public Goods** (`D050`). AI Incident Database (`D087`) official weekly research snapshot documents **`1,869` AI safety incidents** (`1983-09-26` to `2026-12-03`), explicitly flagged `OBSERVED_LIMITED` due to English/media reporting bias and missing deployment denominators.
- **Global Hardware & R&D Capacity Gaps (`D061`, `D069`, `D070`):** Only **124 / 217 economies** reported UNESCO UIS R&D researcher density in the last 10 years, while **184 / 217** reported UNCTAD ICT hardware import shares.

## 3. Reproducible Live API Snapshot Log (26/28 HTTP 200)

| Snapshot Tag | HTTP | Bytes | SHA-256 |
|---|---:|---:|---|
| `wb_all_d020_elec_rural` | 200 | 638,873 | `87b3cd690e956ee164406e80d46da9ed3b8a61b2d06d1e88025fbd8a5be15f95` |
| `wb_all_d020_rural_pop` | 200 | 624,607 | `8ac5d618a2b8667dc3777804c2fb8ba62634ea01869ef9e71a1d51532ea38453` |
| `wb_all_d031_sec_servers` | 200 | 642,044 | `e993023cc2e2234369d496fc0232446e0d60acc7cab9a939df966943cacca7f8` |
| `wb_all_d035_ict_srv_exp` | 200 | 639,574 | `c627130315ab3e1daf332b98d8ee50391e091f56df4d15092e8cf6243574a7d7` |
| `wb_all_d061_ict_goods_imp` | 200 | 610,830 | `c4a32ef16260d3ceac532a8938ea7c8092d9b52ad5855bc775e7f291ccaceb0b` |
| `wb_all_d061_ict_goods_exp` | 200 | 618,693 | `0b7668f9dc5352dfac47f5940210eb2a7b6477acd906ccf70482d2f822876f6d` |
| `wb_all_d069_hitech_exp` | 200 | 656,527 | `0d4c09d0222c0d04827909949aa225e0fa234a55a0a1d8a546d23bf804fd021e` |
| `wb_all_d070_rd_researchers` | 200 | 606,368 | `e0b32fa6f527cbecaced58b5f07be1f80cffe92c8a023d8d4a06059a969ded15` |
| `wb_all_d070_rd_gdp` | 200 | 627,077 | `25ac6937e5a42691b22bfd1c21e26fa71c7291c5469168aea4366e74f62682ca` |
| `wb_all_d075_new_bus_dens` | 200 | 693,917 | `f3b1553dee5cf84f7e4f335d529dce98464aa62e883b6ca0d546926fa3d49cb3` |
| `wb_all_d093_net_oda` | 200 | 708,469 | `79bba0bae1b352b2ae62a57c2e92d908345e6fa0ea898f2360da9cd41c2bb1e4` |
| `sdg_1761_fixed_bb` | 200 | 835,271 | `bf8956aac40d9cf9b0467ef31924312cce98de7f0823cd77908d3b1cea595677` |
| `sdg_1791_tech_assist` | 200 | 129,958 | `03ab44206f222d7a5b051939ce22e12c803955d077bb21102a6c664005a9121a` |
| `telegeography_cables_all` | 200 | 41,261 | `6fa34af8f5c5d19f84af3c2907f0e9d8b61c2a9e8cdd0ff576c61587544b0676` |
| `telegeography_landing_points` | 200 | 361,783 | `779cc045ef9d88a41c26fb512ee7a3065f21c7dd0d1d56bac4e36eab4e990366` |
| `pch_ixp_directory` | 200 | 672,350 | `677a71cb8a46c8b4db307dfd90598d3ba8c3f1e687fd1c4415814c89b86cbdd3` |
| `peeringdb_ix_global` | 429 | 0 | ERR `HTTPError: HTTP Error 429: Too Many Requests` |
| `peeringdb_fac_global` | 429 | 0 | ERR `HTTPError: HTTP Error 429: Too Many Requests` |
| `dpga_registry_contents` | 200 | 172,771 | `4354a2b170884699f6622aa3631f1390f38a8838868ae9a3bb57cc1d9e6fa2e7` |
| `osv_sample_vuln` | 200 | 20,722 | `79a10c697078f6dd86567ec18810ec86111168c54edf8ec71e06f57b33e80bae` |
| `aiid_snapshots_index` | 200 | 145,546 | `2b9a7c77a2c3ce3d8dbe266b9005b1ae8bcbb903fd35f97789fe0ddf56c1edd4` |
| `aiid_incidents_csv` | 200 | 1,414,991 | `03e28fb3eaea17e9c5337991d03ed0f03b08b25ac1527e02e20f93ee03e0179b` |
| `openssf_openssl` | 200 | 7,735 | `ba2a91b113ed347b9d2fd8f9ab0a090646be96a150ccd5a3d8d5ba450005e8c6` |
| `openssf_systemd` | 200 | 17,578 | `80a1f047e28464a12d80d872cd312a697c4507f0b503ea00e705d45e5305556a` |
| `openssf_kubernetes` | 200 | 16,722 | `1ad6eefd3dfbb3b374b560edf0030a6181ec5727f128b2730d2e12f889616945` |
| `openssf_curl` | 200 | 10,462 | `dba92b09757f24082e0baa92e761b762897439867238ed7be13ab10a3aa33aa9` |
| `openssf_cpython` | 200 | 25,449 | `413f3574f9be12def2927e2fd3367a59dc0d856901d2c6ec7546c7dbc48b7591` |
| `openssf_envoy` | 200 | 44,617 | `03fb37dbebf3b693ca80b8c85d7296577db5ed3cb06cd7f338dde2c1debdab2f` |
