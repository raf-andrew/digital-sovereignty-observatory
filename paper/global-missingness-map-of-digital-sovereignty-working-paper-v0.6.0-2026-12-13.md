# The Global Missingness Map of Digital Sovereignty: Empirical Evidence Across 217 Economies and 100 Departments (`v0.6.0`)

**Working Paper ID:** `DS-WP-v0.6.0-2026-12-13`  
**Date:** 2026-12-13 (America/Chicago)  
**Accountable Program Owner:** Andrew Wolf  
**Status:** `DRAFT_FOR_CONSULTATION` (`DRAFT_PROTOTYPE_NOT_BASELINE`)  
**Global Baseline:** `NOT_ESTABLISHED` | **Global Guarantee:** `false` | **Thresholds:** `NOT_PROPOSED` | **Composite Country Ranking:** `PROHIBITED (NON-COMPENSATORY)`

---

## Abstract

Most global digital-policy indexes collapse infrastructure deployment, market activity, and institutional capacity into a single composite country score. Doing so obscures two fundamental failures: (1) high infrastructure scores routinely mask severe restrictions on individual digital rights or protocol-security weaknesses, and (2) vast domains of human-rights accountability — disability accessibility, lawful surveillance safeguards, meaningful data-subject redress, and cloud exitability — are entirely absent from global open telemetry.

This working paper reports empirical results from **Observatory `v0.6.0`**, an open, reproducible, standard-library Python measurement pipeline ingesting **9,582 coverage cells** across all **217 UN M49 sovereign economies** and **42 live departments** (`26/26` Tier 1 open-API departments = `100%`, `12/28` Tier 2 structural departments, and `4/46` Tier 3 anchor departments), anchored in an audited **100-Department Observability Matrix** and **212/212 Cycle 3 source provenance records**. Every observed figure traces via SHA-256 hash to archived unauthenticated public API payloads; missing (`NOT_COLLECTED`), unframed (`FRAME_NOT_DEFINED`), non-comparable (`NOT_COMPARABLE`), and structurally non-applicable (`APPROVED_OUT_OF_SCOPE`) cells remain explicitly `value: null`.

---

## 1. Architecture: Non-Compensatory Three-Track Measurement

To prevent infrastructure achievements from compensating for human-rights violations, the Observatory enforces three strictly separated tracks governed by a formal JSON Schema (`schema/coverage-cell.schema.json`):

1. **Individual Track (`20` departments; `6/6` Tier 1 + `1/2` Tier 2 live; `12/20` Tier 3 partner-gated):** Freedom of expression, privacy, accessibility, affordability, device ownership, digital skills, and rural access.
2. **Infrastructure Track (`10` departments; `5/5` Tier 1 + `2/3` Tier 2 + `1/2` Tier 3 live):** Semiconductor/ICT hardware trade dependency, critical component manufacturing, OSS sustainability & reproducible builds, AI compute origination, R&D workforce, and cloud portability.
3. **Bridge Track (`70` departments; `15/15` Tier 1 + `9/23` Tier 2 + `3/32` Tier 3 live):** Core internet protocols (RPKI ROV, DNSSEC), subsea cables & IXPs, orbital satellites, GovTech interoperability, cybersecurity capacity & vulnerability disclosure, digital payments, e-waste, data-center grid carbon intensity, statistical capacity, and independent assurance (`D099`).

---

## 2. Empirical Proof That Composite Averages Mask Sovereign Failures

Cross-referencing live telemetry across our `217`-economy dataset demonstrates why cross-track averaging is methodologically invalid:

| Economy | 4G Coverage (`D032`) | R&D Workforce / 1M (`D070`) | Adult Financial Accounts (`D074`) | APNIC DNSSEC Validation (`D037`) | OONI Web Interference (`D001`) | Empirical Non-Compensatory Lesson |
|---|---:|---:|---:|---:|---:|---|
| **South Korea (`KOR`)** | `99.9%` | `9,471.8` | `96.9%` | **`3.19%`** | `6.12%` | Top-tier R&D and connectivity co-exist with near-zero DNSSEC resolver validation. |
| **United States (`USA`)** | `99.5%` | `4,937.5` | `97.0%` | **`32.26%`** | `2.24%` | DNSSEC validation trails the Low-income global median (`61.32%`) and India (`59.69%`). |
| **China (`CHN`)** | `99.9%` | `2,107.3` | `89.4%` | **`3.11%`** | **`55.42%`** | Severe web interference (`17×` global median `3.19%`) would be disguised by mobile/payment infrastructure. |
| **Iran (`IRN`)** | `81.0%` | `2,239.7` | `91.1%` | `67.54%` | **`41.64%`** | Above-median DNSSEC and R&D density co-exist with heavy network interference. |
| **Russia (`RUS`)** | `92.6%` | `2,638.6` | `79.3%` | `49.72%` | **`33.75%`** | Strong fixed/mobile reach masks elevated censorship telemetry. |
| **Estonia (`EST`)** | `99.0%` | `4,800.4` | `98.9%` | `91.87%` | `4.06%` | Strong open telemetry across all 3 tracks — yet still `0%` observed across `46` Tier 3 human-rights/accessibility field audits. |

---

## 3. Global Structural Asymmetries Across 217 UN M49 Economies

### 3.1 High-Income vs. Low-Income Sovereign Capacity Divides
- **Domestic TLS Hosting Infrastructure (`D031`, World Bank/Netcraft):** High-income median `21,364.1` secure servers/1M vs. Low-income `13.99`/1M (**`1,527×` gap**).
- **Fixed Broadband Penetration (`D011`, WDI):** `35.55` vs. `0.15` subscriptions per 100 (**`237×` gap**).
- **Endogenous R&D Workforce (`D070`, UNESCO UIS/WDI):** `4,535.8` vs. `47.6` FTE researchers per million (**`95.2×` gap**; `93/217` economies unreported).
- **Bottom-20% Household Income Ceiling (`D012`, derived PIP/GNI):** `\$1,255.59/mo` vs. `\$27.26/mo` (**`46.1×` gap**).
- **Formal New Enterprise Density (`D075`, World Bank):** `5.97` vs. `0.25` per 1,000 adults (**`23.9×` gap**).
- **Rural Electricity Prerequisite (`D020`, WDI):** `100.0%` vs. `25.7%` — nearly three-quarters of rural residents in the median low-income economy lack electricity before connectivity begins.
- **High-Tech Component Exports (`D069`, UN Comtrade/WDI):** `14.66%` vs. `2.20%` of manufactured exports (**`6.7×` gap**).
- **Counter-Trend on Core Protocol Security (`D037`):** Low-income median APNIC DNSSEC validation (**`61.32%`**) exceeds High-income median (**`56.33%`**), proving open-protocol security does not simply follow GDP.

### 3.2 Extreme Transnational Concentration in Frontier AI, Satellites, and Subsea Routing
- **Frontier AI Origination (`D067` & `D086`, Epoch AI):** Across **`1,104` cataloged notable AI models**, only **`33 / 217` economies (`15.2%`)** have ever originated even one notable model (**`184 / 217` economies have `0`**). Among `853` models with documented accessibility, **`352` (`41.27%`)** release open weights.
- **Non-Terrestrial Satellite Sovereignty (`D033`, CelesTrak SATCAT):** Out of **`17,684` active operational satellite payloads** globally (`16,710` = `94.49%` in Low Earth Orbit `<= 2,000 km`), **one owner jurisdiction (`US`) operates `13,279` payloads (`75.09%`)**.
- **Subsea Cables & Domestic IXPs (`D034`, TeleGeography & PCH):** Across `715` submarine cable systems (`1,930` landing points) and `911` active PCH IXPs, **`53 / 217` economies have `0` mapped subsea landings** and **`60 / 217` have `0` PCH-listed active domestic IXPs** (hair-pinning domestic traffic through foreign transit).
- **Software Supply Chain & Vulnerability Scale (`D052`, `D054`, `D065`):** FIRST EPSS scores **`426,203` CVEs** daily; CISA KEV tracks **`1,826` actively exploited vulnerabilities** (`19.93%` ransomware-linked; **`21.0`-day** median federal remediation mandate); Debian achieves **`96.0%`** independent reproducible builds (`38,690/40,301`), while `3/6` sampled critical OSS projects publish releases outside GitHub Releases (`NOT_COMPARABLE`).
- **Digital Public Goods & AI Incident Tracking (`D050` & `D087`):** DPGA official registry catalogs **`166` verified Digital Public Goods**; AI Incident Database official weekly snapshot documents **`1,869` AI safety incidents** (`1983-09-26` to `2026-12-03`), explicitly flagged `OBSERVED_LIMITED` for English/media reporting bias and missing deployment denominators.
- **Data-Center Grid Carbon Context (`D095`, OWID/Ember):** Live national electricity grid carbon intensity (`gCO₂e/kWh`) covers **`202 / 217` economies (`93.1%`)**, complementing rate-limited colocation facility registries (`PeeringDB` HTTP `429` honestly retained as `NOT_COLLECTED`).

---

## 4. The Global Missingness Map: Where Public Telemetry Stops

1. **Zero-Reporting Low-Income Blind Spots:** **`0 / 25`** low-income economies reported UN SDG `4.4.1` digital skills since 2022 (`31/217` globally), and **`0 / 25`** reported SDG `12.5.1` formal e-waste since 2020 (`50/217` globally, of which `40` are High-income).
2. **Irreducible Human-Rights Frontier (`46 / 100` Tier 3 Departments):** **`12 / 20` (`60%`)** of Individual-track rights departments (privacy DSAR fidelity `D002`, surveillance oversight `D003`, disability accessibility `D009`/`D015`/`D044`, Indigenous FPIC `D010`, survivor-safe abuse response `D008`, cloud exit drills `D066`) cannot be measured ethically or accurately by unauthenticated APIs.
3. **Methodological Separation of Out-of-Scope Cells (`D093`):** All **`77 / 77`** missing economies on `D093` (Net ODA inflows) are High-income donor/non-ODA-eligible economies; `v0.6.0` explicitly distinguishes them as `APPROVED_OUT_OF_SCOPE` (`value: null`) in the unified export and explorer so structural non-applicability never distorts missingness statistics.

---

## 5. Call for External Consultation, Independent Assurance (`D099`), and Bounded Field Pilot (`D044`)

Solo open-API automation has reached its legitimate empirical ceiling at **`26/26` (`100%`) Tier 1** and **`12/28` Tier 2** (`42` live departments). Advancing from `DRAFT_PROTOTYPE_NOT_BASELINE` to credible public assurance requires external human institutions:
1. **30-Day Public Red-Team RFC (`DS-RFC-VS9-v0.2.0`):** Open method review, conflict-of-interest disclosures, and ODIN/RDR-style custodian right-of-reply before proposing any numerical thresholds (`threshold_status: NOT_PROPOSED`).
2. **Independent Assurance (`D099`):** External verification panel aligned with ISO/IEC 17029 — zero self-certification.
3. **One Bounded Participatory Field Pilot (`D044`):** Ethics- and DPO-approved, fairly compensated assistive-technology task testing on 3 essential public digital services across 1–2 jurisdictions (`rfc/d044-participatory-accessibility-pilot-protocol-v0.1.0-2026-12-13.md`).

*Reproducibility:* All figures in this working paper are verified by `python -m unittest discover -s tests -v`, backed by SHA-256 archived API snapshots in `data/raw_api_snapshots*/`, and inspectable offline via `explorer/index.html` (zero external network dependencies).
