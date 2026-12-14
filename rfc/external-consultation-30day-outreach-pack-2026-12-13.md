# 30-Day External Method Consultation & Independent Assurance Recruitment Pack (DRAFT)

**Document ID:** `DS-CONSULT-VS9-v0.2.0`  
**Prepared:** 2026-12-13 (America/Chicago)  
**Accountable program owner:** Andrew Wolf  
**Status:** `DRAFT_INTERNAL_NO_OUTREACH_SENT` (**Zero external emails, invitations, or public posts have been sent.** This pack is ready for owner review and manual dispatch if and when Andrew decides to open a 30-day public red-team window.)

---

## 1. Objective of the 30-Day Red-Team Window

Before proposing any numerical pass/fail thresholds (`threshold_status: NOT_PROPOSED`) or running any field data collection involving people, invite targeted external domain specialists to critique:
1. **Coverage-Frame Contract & JSON Schema** (`schema/coverage-cell.schema.json`): Are our non-compensatory three-track rules, UN M49 + legal jurisdiction crosswalk, and explicit missingness statuses (`FRAME_NOT_DEFINED`, `NOT_COLLECTED`, `SUPPRESSED_FOR_PRIVACY`, etc.) sound?
2. **Observatory `v0.2` Open-Telemetry Proxies** (`scorecards/vertical-slice-v0.2-scorecards-and-missingness-map-2026-12-13.md`): Do the live public feeds (OONI, World Bank WDI/PIP/SPI, RoVista RPKI ROV, APNIC Labs DNSSEC, RIPEstat, OpenSSF Scorecard, Debian Reproducible Builds, national open-data APIs) introduce hidden bias or mis-attribution?
3. **Headline Missingness Blind Spots:** Are we accurately capturing what public data fails to measure (`D001` legal restriction registries, `D011` 6-dimension UMC, `D012` bottom-quintile basket+device burden, `D044` lived assistive-tech task completion, `D066` witnessed cloud exit drills)?
4. **Independent Assurance (`D099`) Governance:** Recruiting 2–3 external co-reviewers / assurance leads so the benchmark never relies on solo self-certification.

---

## 2. Targeted External Reviewer Matrix (Suggested Domains — Zero Contact Made)

| Domain / Dept Focus | Target Specialist Communities | Specific Red-Team Questions to Ask |
|---|---|---|
| **`D001` Expression & Network Interference** | OONI research team, Access Now (#KeepItOn), Citizen Lab, regional digital-rights legal clinics | How should volunteer-probe anomaly rates be paired with verified legal-basis/remedy registries without exposing probe operators or counting "legalized censorship" as a pass? |
| **`D011`–`D012` Connectivity & Affordability** | ITU ICT Data & Statistics Division, Research ICT Africa, LIRNEasia, Alliance for Affordable Internet / Web Foundation | How should ITU ICT Price Baskets be joined cleanly with World Bank PIP bottom-quintile household income and amortized entry-smartphone cost across Global South & Global North frames? |
| **`D037` Routing & DNS Security** | MANRS Observatory / Global Cyber Alliance, RIPE NCC Labs, APNIC Labs, RoVista (Virginia Tech) | What is the cleanest open methodology to distinguish direct ASN RPKI ROV filtering from upstream transit filtering, weight ROV by eyeball population, and track route-leak mitigation? |
| **`D044` Accessible Public Digital Services** | Disabled Persons Organizations (DPOs), IAAP, W3C WAI experts, national accessibility ombudsmen | Does `d044-participatory-accessibility-pilot-protocol-v0.1.0` adequately protect participant disability data, compensate testers fairly, cover cognitive/motor/visual/auditory modalities, and audit non-digital fallbacks? |
| **`D047` Open Government Data** | Open Data Charter, Open Data Watch (ODIN), Sunlight / civic-tech portal maintainers | How should priority dataset inventories be anchored across countries to prevent "data washing" while verifying privacy/re-identification screening? |
| **`D064`–`D066` OSS, Provenance & Cloud Exit** | OpenSSF Scorecard & SLSA maintainers, Reproducible Builds project, Linux Foundation / EU Cloud Sovereignty working groups | What materiality boundary defines "national critical OSS dependencies" and "critical cloud workloads" without cherry-picking stateless toy workloads? |
| **`D099` Independent Assurance & Stats** | National Statistical Office methodologists (UN FPOS), ISO/IEC 17029 validation/verification practitioners | What minimum evidence dossier and conflict-of-interest rules must bind independent reviewers before any pilot cell can move from `DRAFT_PROTOTYPE_NOT_BASELINE` to `PILOT_ASSURED`? |

---

## 3. Structured Public Comment Template (Copy-Paste for GitHub Issues / RFC Responses)

```markdown
### RFC Comment — DS-RFC-VS9-v0.2.0
- **Reviewer name / affiliation (or anonymous):**
- **Conflict-of-interest disclosure (government, cloud/telecom vendor, civil society, academic, independent):**
- **Target department(s) / schema section:** (e.g., D037, D044, coverage-cell.schema.json)
- **Issue type:** [ ] Formula/Denominator  [ ] Geographic/Legal Crosswalk  [ ] Data Source Bias  [ ] Privacy/Safety Suppression  [ ] Goodhart/Gaming Risk  [ ] Threshold Governance  [ ] Independent Assurance
- **Specific defect or proposed revision:**
- **Supporting primary evidence / URL / methodology reference:**
- **Would you be open to serving as an unpaid/compensated external reviewer or D099 assurance observer?** [ ] Yes  [ ] No
```

---

## 4. Suggested 30-Day Review Timeline (Starts Only Upon Owner Publication)

| Window | Milestone | Gate / Deliverable |
|---|---|---|
| **Day 0** | Owner publishes repository & RFC v0.2 publicly | Freeze `v0.2.0` tag + SHA-256 manifest; open structured comment issues |
| **Days 1–10** | Targeted invitations to 6–10 domain reviewers | Confirm conflict-of-interest disclosures; log all feedback publicly |
| **Days 11–25** | Open comment & technical red-team period | Reviewers run `python -m unittest`, inspect raw snapshots, submit critiques |
| **Days 26–30** | Disposition & `v0.3` Decision Log | Publish point-by-point response register (accept/revise/defer with rationale); do NOT set thresholds until external reviewers sign off on method validity |

---

## 5. Draft Short Outreach Note (Owner-Editable, Not Sent)

> **Subject:** Request for 15-minute red-team critique — Open Digital Sovereignty Observatory (`v0.2` RFC & Missingness Map)
>
> I am publishing an open, non-commercial measurement prototype and Open Method RFC (`DS-RFC-VS9-v0.2.0`) testing whether digital sovereignty can be measured **without** averaging away human-rights failures or hiding missing data behind composite scores.
>
> Rather than claiming a global score, `v0.2` pairs live reproducible public APIs across 10 countries (OONI, World Bank WDI/PIP/SPI, RoVista RPKI ROV, APNIC Labs DNSSEC, OpenSSF Scorecard, Debian Reproducible Builds) with an explicit **Missingness & Blind-Spot Map** showing where open telemetry stops (accessibility, legal restriction remedies, cloud exit drills, bottom-quintile handset affordability). All thresholds are deliberately left `NOT_PROPOSED`.
>
> Given your work on **[DOMAIN]**, I would deeply value a brief critique—especially on **[ONE SPECIFIC QUESTION FROM TABLE ABOVE]**. Full schema, hashed raw API snapshots, and RFC are open at **[REPO URL]**. Comments are open for 30 days and every critique will be credited (or kept anonymous) in the public disposition log.
