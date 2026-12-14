# 9-Department Vertical Slice: Open Method RFC & Consultation Pack (`v0.2.0`)

**Document ID:** `DS-RFC-VS9-v0.2.0` (aligned with `P2-05` public method documentation; supersedes `v0.1.0` draft)  
**Prepared:** 2026-12-13 (America/Chicago)  
**Accountable program owner:** Andrew Wolf (sole program-level accountable owner; specialist domain, frame, ethics, and independent-assurance owners remain unappointed)  
**Record status:** `DRAFT_FOR_CONSULTATION` (**No external consultation has occurred**, **no field validation has occurred**, **all thresholds remain `NOT_PROPOSED`**, and **no global baseline or guarantee is claimed**.)  
**Companion artifacts:**
- Formal JSON Schema: `schema/coverage-cell.schema.json` + automated contract tests (`tests/test_contract_and_pipeline.py`, `7/7` passing)
- Observatory `v0.2.0` 10-country scorecards & Missingness Map: `scorecards/vertical-slice-v0.2-scorecards-and-missingness-map-2026-12-13.md`
- 30-day consultation outreach pack: `rfc/external-consultation-30day-outreach-pack-2026-12-13.md`
- `D044` participatory accessibility field-pilot protocol: `rfc/d044-participatory-accessibility-pilot-protocol-v0.1.0-2026-12-13.md`
- Cycle 3 Source Errata Overlay `v1.1.0` (11/11 Cycle 1 citation defects mapped to verified HTTP 200 official replacements): `outputs/cycle3-source-errata-overlay-v1.1.0-2026-12-13.md`

---

## 1. Strategic Architecture: Open Standard + Missingness Observatory

Rather than attempting to operate a 100-department, 2,000-work-order global institution solo, this RFC structures Phase 1 into two cleanly separated tracks:
- **Track 1 (Automated Open-Telemetry Observatory & Frame Standard):** Reproducibly ingests verifiable, unauthenticated public APIs across **10 contrasting UN M49 countries** (`DEU`/276, `EST`/233, `USA`/840, `JPN`/392, `BRA`/076, `CHL`/152, `IND`/356, `IDN`/360, `KEN`/404, `ZAF`/710) plus **6 foundational global OSS projects** and **Debian Reproducible Builds** (`40/40` HTTP 200 snapshots hashed; `213` contract-conformant cells), surfacing the **Missingness & Blind-Spot Map** as a headline empirical finding.
- **Track 2 (Partner-Led Field Audits & Independent Assurance):** Preserves `D001` restriction-notice audits, `D044` disabled-user assistive-tech testing, `D066` witnessed cloud exit drills, normative threshold setting, and `D099` independent assurance strictly as external consortium/partner modules—never solo self-certification.

### Binding Contract Rules (Enforced Mechanically by `schema/coverage-cell.schema.json`)
1. **Strict non-compensatory three-track separation:** Individual (`D001`, `D011`, `D012`), Infrastructure (`D064`, `D065`, `D066`), and Bridge (`D037`, `D044`, `D047`) are never combined into a single composite score.
2. **OHCHR Structural–Process–Outcome Triad:** Every department distinguishes legal/structural rules (`STRUCTURAL`), institutional/automated process telemetry (`PROCESS`), and lived/verified operational outcomes (`OUTCOME`).
3. **Explicit missingness & privacy suppression:** Every cell carries one of 8 strict statuses; missing or privacy-suppressed cells MUST remain `value: null` (enforced by automated tests—never converted to `0` or `PASS`).
4. **No unilateral thresholds:** Every cell enforces `threshold_status: "NOT_PROPOSED"` pending external consultation.

---

## 2. Upgraded `v0.2.0` Indicator Specifications & Empirical Lessons (9 Flagship Departments)

| Dept | Track | Primary Cycle 1 Formula | Live `v0.2` Open-Telemetry Feeds (40/40 HTTP 200) | Remaining Open Blind Spot & Goodhart Mitigation |
|---|---|---|---|---|
| **`D001`** | Individual | Restrictions publishing legal basis, scope, duration & remedy ÷ all documented restrictions | OONI Aggregation API v1 (`web_connectivity`, 10/10 countries, `OBSERVED_LIMITED`) | `IND-D001-C1-01` (`NOT_COLLECTED`, 0/10). Suppress small probe cells ($n < 10$); audit against "legalized censorship" boilerplate. |
| **`D011`** | Individual | Individuals meeting all 6 locally validated UMC dimensions ÷ total population (incl. non-users) | World Bank/ITU `IT.NET.USER.ZS` (`OBSERVED_COMPARABLE`, 10/10) + `IT.NET.BBND.P2` (10/10) | `IND-D011-C1-01` (`FRAME_NOT_DEFINED`, 0/10). Retain offline non-users; require probability household microdata disaggregated by rurality/sex/age/disability. |
| **`D012`** | Individual | (Monthly connectivity basket + amortized device) ÷ bottom-quintile monthly disposable income | World Bank `NY.GNP.PCAP.CD` + **`SI.DST.FRST.20` bottom-20% income share** + derived bottom-quintile monthly USD (10/10; exposes \$65/mo in `KEN` & \$97/mo in `ZAF` vs. \$1,887/mo in `USA`) | `IND-D012-C1-01` (`NOT_COLLECTED`, 0/10 — requires ITU DataHub retail price basket + 24-mo entry smartphone price numerator). Audit against unmarketed compliance tariffs. |
| **`D064`** | Infrastructure | Critical OSS dependencies with ≥2 independent maintainer orgs, security process & funding plan ÷ sampled dependencies | OpenSSF Scorecard REST API across 6 global OSS projects (`openssl`, `systemd`, `kubernetes`, `curl`, `cpython`, `envoy`, `OBSERVED_LIMITED`) | `IND-D064-C1-01` (`FRAME_NOT_DEFINED`, 0/10 countries). Requires national materiality boundary; mitigate "checkbox `SECURITY.md`" gaming via human org-diversity verification. |
| **`D065`** | Infrastructure | Releases reproduced bit-identically by independent party with verified signed provenance ÷ sampled releases | OpenSSF release checks + **Debian `tests.reproducible-builds.org` live dashboard (`96.0%` bit-identical)** (`OBSERVED_LIMITED`) | `IND-D065-C1-01` (`NOT_COLLECTED`, 0/10 countries). Fixes Scorecard's `-1` off-GitHub blind spot; still excludes proprietary firmware and national critical release samples. |
| **`D066`** | Infrastructure | Critical workloads passing live export, alternate-provider/on-prem restore & equivalence within RTO/cost ÷ tested workloads | Structural EU Data Act Ch. VI verified applicable in `DEU` & `EST` (`OBSERVED_LIMITED`; EU law out of scope in 8 non-EU countries) | `IND-D066-C1-01` (`NOT_COLLECTED`, **0/10 countries**). Mandate stratified stateful Tier-1 + SaaS sampling so operators cannot game tests with stateless toy containers. |
| **`D037`** | Bridge | Invalid-route filtering tests passed ÷ ASNs with valid observations (+ companion ROA/DNSSEC/route-leak measures) | **RoVista live RPKI ROV** (`10/10` countries: `7.76%` `IND` to `61.54%` `EST`) + **APNIC Labs user-weighted DNSSEC validation** (`10/10`: `7.85%` `CHL` to `96.51%` `EST`, `58.80%` `KEN` > `31.22%` `USA`) + RIPEstat ASNs (`10/10`) | Direct vs. upstream ROV separation, eyeball-user weighting of ROV, and MANRS M1 route-leak filtering remain open methodological refinements. |
| **`D044`** | Bridge | Independent essential-service task completion by disabled users with AT ÷ attempts (+ human WCAG 2.2 AA & offline fallback) | **None — 0/10 countries** (100% open-data blind spot) | `IND-D044-C1-01` (`NOT_COLLECTED`, **0/10**). Prohibit automated-only / overlay-widget scoring; launch partner-led DPO pilot per `d044-participatory-accessibility-pilot-protocol-v0.1.0`. |
| **`D047`** | Bridge | Priority datasets that are timely, machine-readable, open-licensed, discoverable & privacy-screened ÷ priority inventory | World Bank SPI (`10/10`, `OBSERVED_COMPARABLE`) + **live national open-data catalog API counts** (`DEU` 169,480; `EST` 5,746; `CHL` 3,175) | `IND-D047-C1-01` (`NOT_COLLECTED`, 0/10). Prevent "data washing" (stale/scanned-PDF dumps); unscreened PII leaks MUST fail `privacy-screened`. |

---

## 3. Open Consultation Questions & `D099` Independent Assurance Terms

1. **Threshold governance:** Which floors should be universal rights floors (`D001`, `D044`) vs. locally calibrated targets (`D011`, `D012`), and what participatory body should ratify them?
2. **M49 & legal crosswalk:** How should subnational federal systems (`USA`, `BRA`, `IND`, `DEU`), indigenous/tribal sovereign frames, and displaced/refugee populations (`KEN`) be represented without double-counting or silent exclusion?
3. **ROV & DNSSEC attribution (`D037`):** How should `v0.3` combine RoVista ASN-level ROV ratios with APNIC/eyeball population weights and separate direct vs. upstream filtering?
4. **Independent assurance (`D099`):** Consistent with ISO/IEC 17029 validation/verification principles (manual browser verification pending on `SRC-D099-03`), no self-certification by the program owner, governments, or vendors is permitted; every assured release requires reproduced SHA-256 snapshot verification, contract test pass (`python -m unittest`), ethics sign-off for human-subject cells, and published independent reviewer caveats.
