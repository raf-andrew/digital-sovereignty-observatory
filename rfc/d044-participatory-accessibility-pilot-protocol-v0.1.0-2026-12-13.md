# `D044` Participatory Accessibility Field-Pilot Protocol (v0.1.0 Draft)

**Department:** `D044` — Accessible public digital services (Bridge Track)  
**Primary Indicator:** `IND-D044-C1-01` (*Successful independent completion of representative essential-service tasks by disabled participants using assistive technology ÷ observed attempts, paired with full-page human WCAG 2.2 AA audit and non-digital fallback verification*)  
**Prepared:** 2026-12-13 (America/Chicago)  
**Status:** `DRAFT_REQUIRES_ETHICS_AND_DPO_APPROVAL` (**No human-participant recruitment, testing, or collection has begun.** Per `coverage-frame-contract-2026-12-12.md`, any collection involving people requires a named human owner plus legal, privacy, ethics, accessibility, and safety review *before* collection begins.)

---

## 1. Why `D044` Is the Recommended First Field Pilot

Across all 10 UN M49 countries in Observatory `v0.2`, **`D044` is a 100% open-data blind spot** (`0/10` countries have verifiable public API telemetry for lived accessibility). Automated WCAG scanners miss screen-reader traps, CAPTCHA dead ends, cognitive barriers, and broken mobile authentication flows—and UN E-Government portal checklists do not measure real task success. Running one tightly bounded, ethics-reviewed participatory pilot in 1–2 jurisdictions proves this benchmark evaluates **lived human digital sovereignty**, not just network telemetry.

---

## 2. Governance, Ethics, Privacy & Participant Safeguards (Mandatory Pre-Collection Gates)

Before recruiting a single participant:
1. **DPO Co-Design Partner:** Partner with at least one local Disabled Persons Organization (DPO) in each pilot jurisdiction to co-review task scripts, recruitment accessibility, and plain-language consent forms.
2. **Independent Ethics / IRB Review:** Obtain documented ethics/privacy sign-off covering disability-status data protection (special-category / sensitive personal data under GDPR Art. 9 in `DEU`/`EST`, Kenya DPA 2019 in `KEN`, etc.).
3. **Fair Compensation & Zero Cost to Participants:** Compensate every participant fairly at or above local professional usability-testing rates (never unpaid volunteer extraction) and cover assistive-tech/connectivity/captioning/interpretation costs.
4. **Accessible Informed Consent:** Provide consent materials in accessible HTML, plain language, screen-reader-ready format, and local sign-language/audio alternatives; allow withdrawal at any moment without forfeiting compensation.
5. **Data Minimization & Small-Cell Suppression:**
   - Never use participants' real national IDs, health records, tax accounts, or banking credentials—test public unauthenticated flows, official government sandbox/demo portals, or pre-provisioned synthetic test personas where lawful.
   - Store session recordings/notes pseudonymized under encrypted local custody with a fixed deletion schedule after independent assurance verification.
   - Publish results strictly aggregated by **assistive-technology modality**, applying minimum cell size **$n \ge 10$ task attempts per modality** (`SUPPRESSED_FOR_PRIVACY` if smaller, preserving the public gap without exposing any participant).

---

## 3. Pilot Sampling Frame (Bounded First Run: 1–2 Jurisdictions)

### Essential Public Service Portals (5 Mandatory Transactional Domains per Jurisdiction)
Do **not** restrict testing to a static government homepage. Test end-to-end user journeys across 5 essential public services:
1. **Identity / Civil Registration:** Locate eligibility requirements and initiate/book an ID or civil-record renewal.
2. **Social Protection / Benefits:** Navigate eligibility screening and reach the submission/application step for a core public benefit.
3. **Public Health Services:** Find a local clinic/immunization/health-insurance service and initiate an appointment or coverage lookup.
4. **Tax / Civic Filing:** Locate filing guidance, download/inspect an accessible form, or initiate a standard resident filing flow.
5. **Complaint / Legal Remedy Channel:** Locate and complete a digital accessibility feedback or public-ombudsman complaint form.

### Participant Modality Stratification (Minimum Target per Pilot Jurisdiction)
- **Screen-reader users** (blind / low-vision using NVDA, JAWS, VoiceOver, or TalkBack on mobile + desktop)
- **Keyboard-only & switch/voice-control users** (motor disabilities)
- **Screen-magnification & high-contrast users** (low vision)
- **Deaf / hard-of-hearing users** (auditing audio/video captions, visual alerts, and sign-language/text-relay support)
- **Users with cognitive, learning, or literacy accessibility needs** (plain language, form error recovery, session-timeout barriers)

---

## 4. Three-Part Scoring Rubric (All Three Reported Separately)

| Layer | Protocol | Recorded Outcome |
|---|---|---|
| **A. Lived Task Completion (`IND-D044-C1-01`, Outcome)** | Participant attempts each essential task independently using their own assistive technology (mobile or desktop) without facilitator intervention. | `COMPLETE_INDEPENDENT` (1), `COMPLETE_WITH_BARRIER_OR_ASSISTANCE` (0 — logged separately, never counted as independent pass), or `BLOCKED` (0, with exact failure step: e.g., inaccessible CAPTCHA, unlabeled form button, keyboard trap, scanned-PDF dead end). |
| **B. Full-Page Human WCAG 2.2 AA Audit (`Process`)** | Certified human accessibility auditor tests every page along the 5 task journeys against W3C WCAG 2.2 Level AA success criteria (explicitly noting whether cosmetic "overlay widgets" interfered with AT). | Pass/fail matrix by WCAG 2.2 principle (Perceivable, Operable, Understandable, Robust) + reproducible defect log with screenshots/DOM snippets. |
| **C. Non-Digital / Assisted Fallback Audit (`Structural/Bridge`)** | Verify whether a person unable to complete the digital service has an **equivalent, timely, non-penalized offline or human-assisted channel** (phone with relay, in-person accessible office, paper/assisted intake). | `VERIFIED_EQUIVALENT_FALLBACK`, `DEGRADED_OR_PENALIZED_FALLBACK`, or `DIGITAL_ONLY_EXCLUSION`. |

---

## 5. Output Schema & Independent Assurance (`D099`)

- Every completed pilot emits rows conformant to `schema/coverage-cell.schema.json` (`track: "Bridge"`, `department_id: "D044"`), tagging Layer A lived task-completion cells as `ohchr_tier: "OUTCOME"`, Layer B human WCAG 2.2 AA audit cells as `ohchr_tier: "PROCESS"`, and Layer C non-digital/assisted fallback cells as `ohchr_tier: "STRUCTURAL"`, while preserving `SUPPRESSED_FOR_PRIVACY` (`value: null`) for any modality cell below $n = 10$.
- **Zero self-certification:** Raw pseudonymized task-completion logs and WCAG 2.2 AA defect logs must be reviewed by an independent accessibility auditor and DPO representative before any cell upgrades from `DRAFT_PROTOTYPE_NOT_BASELINE` to `PILOT_ASSURED`.
- **No unilateral threshold:** Pilot findings report observed completion rates and exact barrier taxonomies; normative pass/fail floors remain `NOT_PROPOSED` pending public consultation.
