# Stage 4 Wave 2C — Structured Regulatory & AI Governance Double-Coding Rubric (`v0.1.0`)

**Status:** `DRAFT_STAGING_RUBRIC_FOR_REGIONAL_CODERS` (`v0.8.0-staging`)  
**Departments Covered (`7` Tier 2 Bridge Departments):**
- `D036` (`Bridge`): Universal-service obligations and funding
- `D071` (`Bridge`): Platform competition and interoperability
- `D079` (`Bridge`): Researcher access to platform data
- `D081` (`Bridge`): AI governance and human-rights impact
- `D083` (`Bridge`): Public-sector AI procurement and use
- `D085` (`Bridge`): AI training-data governance
- `D088` (`Bridge`): Synthetic media provenance and information integrity

**Reliability Gate:** Mandatory independent blind dual-coding with exact **Krippendorff's $\alpha \ge 0.80$** (`python src/irr_krippendorff.py --min-alpha 0.80`) before any domain may enter `D099` review.  
**Program Guardrails:** `global_baseline_status: NOT_ESTABLISHED` · `global_guarantee_flag: false` · `thresholds_status: NOT_PROPOSED` · `composite_country_ranking: PROHIBITED`

---

## 1. Blind Dual-Coding & Adjudication Workflow

1. **Two Independent Regional Coders (`coder_a`, `coder_b`):** Each economy-department unit is coded independently from primary statutory, regulatory, or procurement texts (never secondary press summaries alone). Coders MUST NOT view each other's initial codes prior to locking their submissions.
2. **Primary Citation Anchor Mandatory:** Every non-null code MUST include an exact `statute_url` and `statute_article_ref` (or official gazette identifier). Unverifiable claims MUST be coded `null` (`NOT_COLLECTED`), never guessed as `0`.
3. **Executable Inter-Rater Reliability Gate (`src/irr_krippendorff.py`):**
   - Run `python src/irr_krippendorff.py --input <coding.jsonl> --scale ordinal --min-alpha 0.80` on the pre-adjudication blind coder matrix.
   - If $\alpha < 0.80$, the rubric MUST be revised and re-piloted before publishing scores; failing domains remain `FRAME_NOT_DEFINED` (`value: null`).
4. **Transparent Adjudication:** Disagreements between `coder_a` and `coder_b` are resolved by a third senior legal reviewer (`adjudicator_id`) recording an explicit `adjudication_rationale`, preserving original blind codes intact for `D099` auditability.

## 2. Canonical Ordinal Statutory-Strength Scale (`0`–`3`, `null` = Missing)

To prevent subjective letter-grading while preserving legal comparability across jurisdictions, all 7 Wave 2C rubrics use a strict 4-level ordinal scale anchored to verifiable statutory text (`null` whenever primary law cannot be verified):

- **`0` — No Binding Statutory Mandate Found (Verified Negative):** Verified review of national telecom/competition/AI/procurement legal repositories confirms no binding statutory rule or enforceable public-sector mandate on this obligation.
- **`1` — Non-Binding Guidance, Voluntary Charter, or Draft Bill:** Official strategy, voluntary framework, or tabled parliamentary bill without binding legal force or enforcement authority.
- **`2` — Binding Statutory Requirement (No Verified Independent Enforcement / Public Registry):** Enacted law or binding ministerial procurement rule establishing the obligation, but lacking either an empowered independent oversight body or mandatory public disclosure/redress.
- **`3` — Binding Statute with Independent Oversight & Enforceable Redress / Public Transparency:** Enacted binding statute or regulation establishing both clear substantive obligations and an independent oversight authority with documented audit, transparency, or individual redress powers.
- **`null` (`NOT_COLLECTED`):** Primary statutory sources inaccessible, untranslated without qualified local legal counsel, or contradictory without resolution (`CONFLICTING_SOURCES`).

## 3. Department-Specific Statutory Anchors (`7` Departments)

| Dept | Primary Statutory Target Coded (`0`–`3` Ordinal Scale) | Required Primary Evidence Examples |
|---|---|---|
| `D036` | Binding universal-service fund (USF) / broadband obligation with public disbursement & rural/low-income coverage accounting | Telecom Act USF chapter, national regulator annual USF disbursement report |
| `D071` | Ex-ante platform competition & core-service interoperability obligations (anti-self-preferencing, messaging/API interop) | Competition / Digital Markets statute, binding regulatory interoperability designations |
| `D079` | Statutory vetted-researcher access to very large platform data with legal safe harbor for public-interest research | Digital Services / Platform Transparency Act researcher-access article & delegated rules |
| `D081` | Mandatory human-rights / fundamental-rights impact assessments (FRIA) and individual redress for high-risk AI systems | Enacted AI Act / civil-rights algorithmic accountability law specifying FRIA & appeal rights |
| `D083` | Mandatory public-sector AI algorithmic registries, vendor audit rights, and transparency clauses in government procurement | Public Procurement Law / Digital Government Act AI procurement & public-registry mandate |
| `D085` | Enforceable transparency, copyright/opt-out, and lawful-basis provenance obligations for AI training datasets | AI governance / data-protection / copyright statute defining training-data disclosure & opt-out |
| `D088` | Binding provenance/watermarking transparency and non-consensual synthetic-media redress safeguards (preserving satire/free expression) | Enacted synthetic-media provenance or election/deepfake law with explicit speech safeguards |
