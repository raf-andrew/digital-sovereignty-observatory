# Stage 4 Wave 2B — Partner Device, Ecosystem & Switching Lab Protocol (`v0.1.0`)

**Status:** `DRAFT_STAGING_PROTOCOL_FOR_PARTNER_LABS` (`v0.8.0-staging`)  
**Departments Covered (`5` Tier 2 Departments):**
- `D051` (`Bridge`): Consumer product security and updates
- `D068` (`Infrastructure`): Hardware repair, reuse, and lifecycle control
- `D072` (`Bridge`): App stores and mobile ecosystems
- `D073` (`Bridge`): Data portability and service switching
- `D078` (`Bridge`): Advertising technology and tracking

**Program Guardrails:** `global_baseline_status: NOT_ESTABLISHED` · `global_guarantee_flag: false` · `thresholds_status: NOT_PROPOSED` · `composite_country_ranking: PROHIBITED` · **Zero Vendor Sponsorship / COI Independence Required**

---

## 1. Why a Partner Hardware & Switching Lab Is Required

Global open APIs cannot observe whether a retail smartphone actually receives timely security patches in a given country, whether independent repair shops can replace a battery without software serialization locks, whether a user can sideload or switch ecosystems without punitive friction, how many third-party ad-tech SDKs fire on first boot, or whether a platform's data-export archive actually imports cleanly into a competing service.

Wave 2B replaces unverifiable vendor marketing claims with **repeatable, retail-purchased, dual-lab-replicated measurements** executed by independent university labs and consumer-rights testing organizations under signed COI disclosures.

## 2. Sampling, Procurement & Independence Rules

1. **Anonymous Retail Procurement:** All tested devices MUST be purchased anonymously through standard retail channels in the target economy (never OEM-supplied "review units").
2. **Zero Commercial Vendor COI:** Partner labs MUST disclose all funding over the preceding 24 months; labs receiving grants or testing contracts from an OEM, OS vendor, or ad-tech network in the evaluated market are disqualified from certifying that vendor's devices.
3. **Dual-Lab Replication:** Every emitted lab record MUST conform to `schema/wave2b-lab-test-record.schema.json` and archive raw evidence bundles (`pcap`/telemetry hashes, HTTP headers, SHA-256 export archives, teardown logs). Promotion beyond `DRAFT_PROTOTYPE_NOT_BASELINE` requires independent replication by a second partner lab and `D099` review.

## 3. Operational Measurement Modules (5 Departments)

| Dept | Track | Empirical Measurement Unit | Protocol Summary | Missingness / Scope Rule |
|---|---|---|---|---|
| `D051` | `Bridge` | `median_days_cve_to_ota_patch` & `minimum_supported_security_years` | Track monthly OTA security patch-level date vs. upstream AOSP/OS bulletin publication date across top-selling retail SKUs per region over 12 months. | Discontinued or gray-market SKUs without regional support statements emit `NOT_COMPARABLE` (`value: null`), never `0`. |
| `D068` | `Infrastructure` | `non_paired_part_swap_pass_pct` & `bootloader_unlock_available` | Execute standardized screen/battery swap using genuine unserialized donor parts; record software lock warnings, degraded functionality, public service manual availability, and official bootloader unlockability. | Devices lacking regional retail parts supply emit `NOT_COLLECTED` for repair-supply sub-indicators. |
| `D072` | `Bridge` | `alternative_store_install_steps` & `external_billing_commission_pct` | Measure end-to-end user steps, warning screens, and notarization/commission restrictions to install an open-source app (`F-Droid`/direct APK/alternative store) on stock regional firmware. | Document jurisdiction-specific legal regimes (e.g., EU DMA vs. non-DMA SKUs) explicitly in `region_iso3`. |
| `D073` | `Bridge` | `roundtrip_export_import_completeness_pct` & `export_delivery_hours` | Run synthetic test accounts (zero real user PII) through official self-service data export (contacts, messages/posts, photos, calendar), verify machine-readable open formats, and measure successful import into an independent target client. | Export mechanisms returning only non-machine-readable PDFs/HTML without structured schema emit `OBSERVED_LIMITED` with explicit format caveat. |
| `D078` | `Bridge` | `preinstalled_third_party_tracker_domains_count` | Capture clean-boot + idle 24-hour DNS/TLS SNI traffic on a synthetic test profile via local transparent proxy (`mitm` disabled for TLS-pinned flows; SNI/DNS only) and count unique third-party advertising/telemetry tracker domains contacted before user consent. | Zero personal accounts or real SIM identifiers permitted; full DNS/SNI log SHA-256 archived with synthetic account proof. |

## 4. Custodian Right-of-Reply & Assurance Gate

- Vendors and ecosystem operators receive a mandatory **30-day Right-of-Reply** window under `governance/right-of-reply-and-dispute-sop-v0.1.0.md` before public release.
- Confirmed bugs fixed after testing are logged via versioned follow-up test records; original archived SHA-256 test captures are **never silently overwritten**.
- All thresholds remain **`NOT_PROPOSED`** until external consultation and independent `D099` assurance complete.
