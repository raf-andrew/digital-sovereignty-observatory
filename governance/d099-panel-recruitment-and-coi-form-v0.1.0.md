# Call for `D099` Independent Assurance Panelists & Conflict-of-Interest Disclosure Form (`v0.1.0`)

**Status:** `DRAFT_OPEN_FOR_STAGE_2_RECRUITMENT`  
**Governing Charter:** `governance/d099-independent-assurance-charter-v0.1.0.md` (ISO/IEC 17029-aligned)  
**Public Consultation Thread:** https://github.com/raf-andrew/digital-sovereignty-observatory/issues/1  
**Program Guardrails:** `global_baseline_status: NOT_ESTABLISHED` · `global_guarantee_flag: false` · `thresholds_status: NOT_PROPOSED` · **Zero Self-Certification**

---

## 1. Purpose of the 3-Person External `D099` Panel

No indicator, economy cell, or `D044` field-pilot dossier in the **Global Digital Sovereignty Observatory** may be promoted from `DRAFT_PROTOTYPE_NOT_BASELINE` to `PILOT_ASSURED` by the project founder. Promotion requires blind, independent verification by **three (3) external COI-cleared reviewers** seated under the `D099` Independent Assurance Charter:

1. **Seat 1 — Measurement & Reproducible-Builds Verifier:** Independently runs `python src/verify_reproducibility.py` and pipeline code reviews across Linux/macOS/Windows, confirming zero silent snapshot edits, zero missing-as-zero imputations, and valid denominator construction.
2. **Seat 2 — Human-Rights & Disability-Inclusion Methodologist (DPO-Endorsed):** Reviews `D044` ethics/IRB approval, Disabled Persons Organization (DPO) co-leadership, fair tester honoraria, zero-PII enforcement, `SUPPRESSED_FOR_PRIVACY` (`n < 10`) masking, and non-digital fallback evidence.
3. **Seat 3 — Official Statistics / ISO/IEC 17029 Assurance Specialist:** Audits custodian right-of-reply handling (`governance/right-of-reply-and-dispute-sop-v0.1.0.md`), `CONFLICTING_SOURCES` dispositions, and non-compensatory track separation before any scoped `PILOT_ASSURED` sign-off.

## 2. Hard Disqualification & Independence Rules

An applicant is **automatically ineligible** to verify any component where they have:
- Authored or merged code, data, or scoring text in the release under review (founder and core contributors cannot self-certify).
- Received undisclosed funding, employment, or consulting fees in the preceding 24 months from a commercial cloud/telecom/AI vendor or national agency directly evaluated in the audited pilot scope.
- Refused public publication of their COI disclosure alongside their signed assurance opinion.

## 3. Public Conflict-of-Interest (COI) Disclosure Template

Prospective panelists submit this completed disclosure publicly via GitHub Issue #1 (or email once Stage 2 fiscal sponsorship is finalized):

```yaml
d099_panel_application:
  applicant_name_or_handle: ""
  primary_affiliation: ""
  requested_seat: "SEAT_1_REPRODUCIBILITY | SEAT_2_RIGHTS_DPO | SEAT_3_STATISTICS_ISO17029"
  coi_sector: "CIVIL_SOCIETY | ACADEMIC_RESEARCH | DISABLED_PERSONS_ORG | CUSTODIAN_OR_NSO | TECHNICAL_STANDARDS | INDEPENDENT_EXPERT"
  financial_or_employer_ties_past_24_months: ""
  government_or_vendor_advisory_roles: ""
  code_or_data_contributions_to_observatory: "NONE (required for blind assurance)"
  accepts_public_coi_publication: true
  accepts_iso17029_impartiality_and_veto_authority: true
  honorarium_preference: "STAGE_2_GRANT_STIPEND | PRO_BONO_PUBLIC_INTEREST"
```

## 4. What Panelists Receive & Control

- **Unilateral Veto Power:** Any `2 of 3` panel vote (or a single documented ethics/privacy/reproducibility failure) blocks `PILOT_ASSURED` promotion; dissenting opinions are published verbatim in `governance/`.
- **Planned Stage 2 Honoraria:** Budgeted at `20%` of the bounded Stage 2 seed grant (USD 24k–36k envelope across 3 external verifiers, administered independently via fiscal sponsor so the founder cannot condition payment on favorable findings).
- **Zero Unilateral Threshold Mandate:** Panelists verify evidence quality and provenance; they do **not** impose unilateral global pass/fail thresholds without stakeholder consultation.
