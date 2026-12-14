# Custodian & Economy Right-of-Reply and Source-Dispute SOP (`v0.1.0`)

**Document ID:** `DS-GOV-ROR-v0.1.0`  
**Prepared:** 2026-12-13  
**Modeled On:** Open Data Watch (ODIN) Country Review Cycle & Ranking Digital Rights (RDR) Feedback Loop  
**Status:** `DRAFT_FOR_CONSULTATION` (`global_baseline_status: NOT_ESTABLISHED` · `global_guarantee_flag: false` · `thresholds_status: NOT_PROPOSED`)

---

## 1. Purpose

Transparent, verifiable benchmarks gain credibility by inviting affected data custodians, national statistical offices (NSOs), public agencies, and civil-society monitors to inspect primary evidence before final publication. This SOP defines a structured, auditable **30-day Right-of-Reply Window** and source-dispute resolution procedure.

---

## 2. Immutable Historical Record Rule

- **Never Silently Mutate Frozen Snapshots:** Archived raw API payloads (`data/raw_api_snapshots*/`) and released manifests are cryptographically frozen.
- **Versioned Errata Only:** Verified corrections are published as versioned errata overlays or new minor releases (`vX.Y.Z`) referencing the original cell ID, previous hash, new primary URL, and rationale.

---

## 3. Standard 30-Day Right-of-Reply Workflow

| Step | Window | Action | Record Status |
|---|---|---|---|
| **1. Intake** | Days 0–5 | Custodian, NSO, regulator, or researcher submits an issue using `.github/ISSUE_TEMPLATE/right-of-reply-correction.yml` with verifiable primary URL and publication date. | `TRIAGED_OPEN` |
| **2. Cryptographic Verification** | Days 6–15 | Maintainer (and `D099` reviewer when seated) compares the submitted primary record against our archived SHA-256 snapshot to classify the issue: **(A) Ingestion/Mapping Bug**, **(B) Newer Official Publication**, **(C) Structural Out-of-Scope Eligibility**, or **(D) Genuine Source Conflict**. | `UNDER_VERIFICATION` |
| **3. Preliminary Determination** | Days 16–25 | Post public preliminary ruling citing exact evidence hashes and invite final factual clarification from the submitter. | `PRELIMINARY_RULING` |
| **4. Public Disposition** | Days 26–30 | Execute one of four formal dispositions below and archive the full exchange in the public disposition log. | `DISPOSITIONED` |

---

## 4. Formal Disposition Outcomes

1. **`ACCEPT_ERRATA` (Ingestion/Mapping Bug):** Emit a versioned errata overlay + regression unit test fixing the bug cleanly.
2. **`QUEUE_NEXT_REFRESH` (Newer Official Publication):** Confirm historical snapshot accuracy as of its `source_date` and schedule the updated upstream API/series for the next quarterly refresh.
3. **`RECLASSIFY_OUT_OF_SCOPE` (Structural Non-Applicability):** Where an indicator is structurally non-applicable (e.g., OECD DAC donor economies on Net ODA *received* `D093`), record `status: "APPROVED_OUT_OF_SCOPE"` with `value: null` and explicit `status_reason`.
4. **`RECORD_CONFLICTING_SOURCES` (Unresolved Primary Source Dispute):** When two authoritative sources (e.g., official national administrative report vs. independent network telemetry or civil-society audit) conflict irreconcilably, record `status: "CONFLICTING_SOURCES"` (preserving both citations and `value: null` unless a primary denominator is agreed) — **never** silently pick the government figure or average conflicting claims.

---

## 5. Anti-Capture Safeguards

- Submission of a right-of-reply comment does **not** grant veto power over verified independent measurements (such as OONI interference telemetry, RoVista RPKI ROV, or `D044` disabled-user task findings).
- All right-of-reply correspondence is public by default (excluding personal contact details/PII per `SECURITY.md`) to prevent back-channel lobbying.
