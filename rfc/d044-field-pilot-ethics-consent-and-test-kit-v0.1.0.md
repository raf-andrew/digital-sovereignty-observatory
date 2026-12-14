# `D044` Participatory Accessibility Field Pilot — Ethics, Consent, DPO MoU & Task-Script Kit (`v0.1.0`)

**Document ID:** `DS-PILOT-D044-KIT-v0.1.0`  
**Prepared:** 2026-12-13  
**Companion Protocol:** `rfc/d044-participatory-accessibility-pilot-protocol-v0.1.0-2026-12-13.md`  
**Status:** `DRAFT_REQUIRES_ETHICS_AND_DPO_APPROVAL` — **Zero human-subject recruitment, outreach, or testing has occurred.** (`global_baseline_status: NOT_ESTABLISHED` · `global_guarantee_flag: false` · `thresholds_status: NOT_PROPOSED`)

---

## 1. Mandatory Pre-Recruitment Stop-Gates (All 4 Required Before Day 1)

1. **Partner DPO Co-Governance Agreement Signed:** A recognized Disabled Persons Organization (DPO) co-approves task scripts, recruitment safety, accommodation budget, and publication wording ("Nothing About Us Without Us").
2. **Independent IRB / Human-Subjects Ethics Approval:** Formal written ethics clearance obtained via fiscal sponsor or partner university IRB.
3. **Fair Compensation Escrow Funded:** Written payment schedule guaranteeing timely, barrier-free honoraria (`>= \$50–\$75/hr` equivalent local living wage, paid even if a participant withdraws mid-session, with benefits-cliff counseling option so stipends never jeopardize disability benefits).
4. **Zero-PII Data-Handling & Small-Cell Suppression Plan Verified:** Independent review confirming raw disability metadata never enters the public Observatory repository and mandatory **`SUPPRESSED_FOR_PRIVACY` (`value: null`)** applies to any subgroup cell with `n < 10` or indirect re-identification risk.

---

## 2. DPO Partner Co-Governance MoU Outline (Key Clauses)

- **Shared Decision Authority:** DPO holds co-signoff authority over task selection, accessible test instruments, participant recruitment materials, and pre-publication harm review.
- **No Extractive Participation:** Sub-grant covers DPO staff coordination overhead, assistive-tech setup time, sign-language interpretation/CART captioning, and participant stipends.
- **Data Ownership & Right of Withdrawal:** Participants may pause or withdraw at any time without penalty and retain full honorarium; DPO may halt the pilot immediately if any participant safety or dignity risk arises.
- **Accessible Dissemination:** Final pilot report MUST be published simultaneously in WCAG 2.2 AA/AAA-compliant HTML, accessible PDF/UA, screen-reader-friendly Markdown, and plain-language summary formats.

---

## 3. IRB / Ethics Submission Checklist

- [ ] Protocol summary & non-commercial public-interest rationale (`DS-PILOT-D044-KIT-v0.1.0`).
- [ ] Accessible informed-consent materials in 3 formats: standard HTML/text, plain-language / Easy-Read, and audio/captioned video (plus local sign-language option).
- [ ] Synthetic test personas / sandboxed credentials so testers **never** enter their own real medical, tax, or government-ID PII into live public portals during recorded sessions.
- [ ] Data minimization & retention schedule: raw session notes pseudonymized at capture; audio/video (if consented) deleted within 30 days of blinded transcription & `D099` verification.
- [ ] Small-cell suppression rule locked: any published breakdown with `n < 10` (or enabling mosaic re-identification) emits `status: "SUPPRESSED_FOR_PRIVACY"`, `value: null`.

---

## 4. Plain-Language Informed Consent Summary (Template for IRB Review)

> **What is this study?** We are testing whether essential government websites and emergency alerts actually work for people with disabilities using their real assistive technology—and whether non-digital options (phone, paper, in-person) work fairly when websites fail.
>
> **What will you be asked to do?** Try 3 realistic public-service tasks (using a fake test profile—never your real personal data) for up to 90 minutes, with breaks anytime you need.
>
> **Your rights:** Participation is 100% voluntary. You can skip any task or stop at any time and still receive full payment (`[LOCAL RATE]`). Your name and personal disability details will **never** be published. Only anonymous, grouped results (and suppressed as `null` if fewer than 10 people are in a group) will be shared publicly.

---

## 5. Bounded 3-Service × 4-Modality + Non-Digital Fallback Task Matrix

| Essential Public Service (Layer A `OUTCOME`) | Visual / Screen-Reader (NVDA / JAWS / VoiceOver / Braille) | Auditory (Captions / Transcript / Sign Language) | Motor / Constrained Input (Keyboard-Only / Switch / Voice) | Cognitive / Plain-Language (Reading Level, Timeouts, Error Recovery) | Non-Digital / Offline Fallback (`STRUCTURAL`/`PROCESS`) |
|---|---|---|---|---|---|
| **S1. Public Health / Social Benefits Enrollment** | Navigate eligibility form, read dynamic error alerts, confirm submission without mouse. | All video/audio guidance has accurate synchronized captions and text transcripts. | Complete full form & file upload using keyboard/switch only; zero focus traps. | Clear error messages, save-and-resume without forced short session timeout. | Verify accessible phone/in-person/paper application exists without punitive wait or extra fee. |
| **S2. Digital Identity / Tax / Vital Record Portal** | Accessible CAPTCHA/2FA alternative (no visual-only puzzle); logical heading landmarks. | 2FA/helpdesk supports non-voice-only authentication (SMS/app/relay/chat). | Accessible login, password reset, and document download without fine-motor gestures. | Step-by-step confirmation summary and human-assisted error/appeal path. | Verify accessible in-person or mail identity recovery when digital credential fails. |
| **S3. Official Public Emergency Alerts** | Alert text readable immediately by screen readers with clear location/action priority. | Visual/text alert parity with audio broadcasts; local sign-language emergency updates. | One-action alert acknowledgment and evacuation info lookup on mobile without pinch-zoom lock. | Actionable, jargon-free instructions ("what, where, what to do now"). | Verify SMS/cell-broadcast/radio/community alert reach for offline or low-bandwidth households. |

---

## 6. Scoring & Reporting Integration (`coverage-cell.schema.json`)

- **Layer A (`OUTCOME`):** Task completion rate (`completed_independently_without_workaround / attempted_tasks`) reported separately per modality + overall; never averaged with infrastructure connectivity scores.
- **Layer B (`PROCESS`):** Manual WCAG 2.2 AA conformance check on the exact 3 service user journeys + documented agency remediation/redress path.
- **Layer C (`STRUCTURAL`):** Existence and accessibility of non-digital/offline fallback channels.
- **Assurance Promotion:** Pilot cells remain `DRAFT_PROTOTYPE_NOT_BASELINE` until audited under `governance/d099-independent-assurance-charter-v0.1.0.md` and cleared through the 30-day Right-of-Reply window (`governance/right-of-reply-and-dispute-sop-v0.1.0.md`).
