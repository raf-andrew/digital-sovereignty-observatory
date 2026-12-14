# Contributing to the Global Digital Sovereignty Observatory

Thank you for your interest in reviewing, auditing, or improving this open measurement standard.

## Core Non-Negotiable Principles

Every pull request, indicator proposal, or methodological critique MUST uphold these four invariants:

1. **Non-Compensatory Three-Track Separation:** Never average or combine `Individual`, `Infrastructure`, and `Bridge` indicators into a single country rank or composite score.
2. **Honest Missingness (`value: null`):** Missing (`NOT_COLLECTED`), unframed (`FRAME_NOT_DEFINED`), privacy-suppressed (`SUPPRESSED_FOR_PRIVACY`), non-comparable (`NOT_COMPARABLE`), and structurally non-applicable (`APPROVED_OUT_OF_SCOPE`) cells MUST keep `value: null`. Never impute missing observations to `0` or `PASS`.
3. **Zero Unilateral Thresholds & Zero Self-Certification:** All draft cells keep `threshold_status: "NOT_PROPOSED"` and `record_status: "DRAFT_PROTOTYPE_NOT_BASELINE"` until external consultation and ISO/IEC 17029-aligned independent assurance (`D099`).
4. **Zero Anti-Bot Bypass & Reproducible Provenance:** Only ingest documented, unauthenticated (or properly authorized) public feeds. Never bypass CAPTCHAs, HTTP 403/429 rate limits, or authentication walls. Archive raw payloads and verify SHA-256 hashes in manifests.

## How to Contribute

### 1. Methodological Red-Teaming (30-Day RFC Window)
- Read `rfc/vertical-slice-9dept-open-method-rfc-v0.2.0-2026-12-13.md` and `paper/global-missingness-map-of-digital-sovereignty-working-paper-v0.6.0-2026-12-13.md`.
- Open an issue using the **RFC Method Comment** template (`.github/ISSUE_TEMPLATE/rfc-comment.yml`), including your conflict-of-interest disclosure.

### 2. Custodian / Economy Right-of-Reply & Factual Corrections
- Data custodians, statistical offices, civil-society monitors, and researchers may submit factual corrections or primary-source evidence using the **Custodian Right-of-Reply / Factual Correction** template (`.github/ISSUE_TEMPLATE/right-of-reply-correction.yml`).
- Accepted corrections are issued as versioned overlays/errata without silently mutating frozen historical snapshots; unresolved source disputes are recorded explicitly as `CONFLICTING_SOURCES`.

### 3. Code, Schema, and Test Contributions
- Pure Python 3.10+ standard library only (zero external runtime dependencies).
- Run the full verification suite locally before submitting any PR:
  ```bash
  python -m unittest discover -s tests -v
  ```
- Confirm zero personal data (PII), zero credentials/tokens, and zero local workstation paths are committed.

## Licensing of Contributions

Code and schema contributions are licensed under **Apache-2.0** (`LICENSE`); documentation, RFCs, and derived metadata contributions are licensed under **CC-BY-4.0** (`LICENSE-DATA-DOCS`).
