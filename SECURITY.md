# Security, Privacy, and Do-No-Harm Policy

## Scope of This Repository

The Global Digital Sovereignty Observatory (`v0.2.0`–`v0.6.0`) ingests **aggregate public statistical and network telemetry only**. It stores **zero personal data (PII)**, zero user credentials, and zero private probe/participant records.

## Hard Privacy & Safety Rules

1. **Zero PII in Issues, Pull Requests, or Snapshots:** Never upload personal names, disability records, IP addresses of individual volunteers, or unredacted whistleblower/participant logs to this repository.
2. **Small-Cell Suppression (`SUPPRESSED_FOR_PRIVACY`):** Any future field-pilot dataset (such as `D044` participatory accessibility testing) MUST apply formal small-cell privacy suppression (`value: null`, `status: "SUPPRESSED_FOR_PRIVACY"`) whenever subgroup reporting risks re-identifying participants.
3. **Zero Anti-Bot or Access-Control Bypass:** Do not submit scripts that circumvent CAPTCHAs, rate limits, authentication walls, or paywalls.

## Reporting a Security or Privacy Vulnerability

If you discover a security defect in the ingestion pipelines, offline HTML explorer (e.g., XSS/injection risk), CI workflow, or an accidental privacy/data-exposure issue:
- **Do NOT open a public GitHub issue** with exploit details or exposed personal data.
- Once hosted publicly on GitHub, report privately via **GitHub Private Vulnerability Reporting** (`Security` -> `Advisories` -> `Report a vulnerability`).
- We aim to acknowledge reports within 5 business days and issue a versioned fix and transparent advisory once remediated.
