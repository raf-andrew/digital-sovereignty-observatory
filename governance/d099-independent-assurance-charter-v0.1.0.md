# Independent Assurance Panel Charter (`D099`, `v0.1.0`)

**Document ID:** `DS-GOV-D099-v0.1.0`  
**Prepared:** 2026-12-13  
**Program Owner (Founding Maintainer):** Andrew Wolf  
**Status:** `DRAFT_FOR_CONSULTATION` (Zero external verifiers seated yet; `global_baseline_status: NOT_ESTABLISHED` · `global_guarantee_flag: false` · `thresholds_status: NOT_PROPOSED`)

---

## 1. Purpose and Non-Self-Certification Mandate

No benchmark can credibly assess digital sovereignty while certifying its own accuracy. This Charter establishes an independent **3-person External Assurance Panel (`D099`)**, aligned with **ISO/IEC 17029** conformity-assessment principles (impartiality, competence, evidence-based verification, transparency, and right of appeal).

- **Hard Prohibition on Self-Certification:** Neither the Founding Maintainer (`Andrew Wolf`) nor any core pipeline author may promote any cell from `DRAFT_PROTOTYPE_NOT_BASELINE` to `PILOT_ASSURED` or `RELEASED`.
- **Scope Boundary:** Panel assurance covers (a) automated open-telemetry pipeline reproducibility (`v0.3`–`v0.6+`), (b) field-pilot evidence dossiers (starting with bounded `D044`), and (c) custodian right-of-reply adjudications.

---

## 2. Panel Composition and Competence (3 External Verifiers)

The founding panel comprises three independent specialists recruited openly after the 30-day RFC consultation window:
1. **Human-Rights & Accessibility Assurance Lead:** Expertise in OHCHR Structural-Process-Outcome indicators, participatory disability testing (`WCAG 2.2 AA`), and human-subject research ethics.
2. **Internet Measurement & Security Assurance Lead:** Expertise in open network telemetry (OONI, RPKI ROV, DNSSEC, IXPs/subsea cables) and software supply-chain provenance (`OpenSSF`, reproducible builds).
3. **Official Statistics & Conformity-Assessment Methodologist:** Expertise in UN Fundamental Principles of Official Statistics (UN FPOS), small-cell privacy suppression, and ISO/IEC 17029 verification practice.

---

## 3. Impartiality and Conflict-of-Interest (COI) Disqualification Rules

Every panel member MUST publish a signed annual COI disclosure covering the preceding 24 months across commercial cloud/telecom/AI vendors, national governments, regulators, and advocacy grantees.
- **Automatic Recusal:** A verifier MUST recuse from auditing any economy, agency, dataset, or software project where they hold a financial interest, active employment/advisory contract, or primary authorship role.
- **Independence from Founding Maintainer:** Panel members cannot be employees or financial dependents of the Founding Maintainer; stipends are administered exclusively through the Fiscal Sponsor under fixed milestone agreements independent of audit outcomes (`PASS` or `FAIL` receive identical compensation).

---

## 4. Blind Reanalysis and `PILOT_ASSURED` Promotion Criteria

A cell or pilot release advances from `DRAFT_PROTOTYPE_NOT_BASELINE` to `PILOT_ASSURED` **only when all 6 gates pass unanimously (or 2/3 majority with published dissenting opinion)**:

| Gate | Requirement | Evidence Checked |
|---|---|---|
| **G1. Cryptographic Lineage** | Every observed numeric value reproduces from archived SHA-256 raw payloads or signed field dossiers. | Independent execution of `python -m unittest discover -s tests -v` + raw snapshot spot-checks. |
| **G2. Non-Compensatory Integrity** | Zero cross-track composite averaging across `Individual`, `Infrastructure`, and `Bridge` tracks. | Schema, CSV export, scorecard, and explorer audit. |
| **G3. Honest Missingness** | All missing, unframed, privacy-suppressed, non-comparable, and out-of-scope cells keep `value: null`. | Automated and manual missingness review. |
| **G4. Ethics & Privacy Compliance** | For any human-subject field cell (`D044`), verified IRB/ethics sign-off, DPO co-leadership, fair compensation, and `SUPPRESSED_FOR_PRIVACY` (`n < 10`) compliance. | Redacted field-pilot ethics & privacy dossier. |
| **G5. Right-of-Reply Completed** | 30-day custodian/economy inspection window completed under `governance/right-of-reply-and-dispute-sop-v0.1.0.md`. | Published response & dispute register. |
| **G6. Threshold Discipline** | `threshold_status` remains `NOT_PROPOSED` unless explicitly ratified for the specific pilot indicator after external consultation. | Formal threshold ratification log. |

---

## 5. Public Assurance Statement and Appeals

- Every completed audit publishes a signed **Independent Assurance Statement** (`PASS`, `PASS_WITH_QUALIFICATIONS`, or `FAIL`) listing scope, sample checks, limitations, and any dissenting opinion.
- Any affected economy, custodian, civil-society group, or researcher may file a formal appeal within 30 days citing verifiable primary evidence; appeals are reviewed by non-recused panel members and logged publicly regardless of outcome.
