"""
Stage 4 Wave 2A Live Ingestion Pipeline (v0.8.0-staging branch ONLY)
for the Global Digital Sovereignty Observatory (zero external dependencies).

Ingests two live, unauthenticated 2026 Tier 2 global institutional feeds into
dedicated staging artifacts WITHOUT touching any frozen v0.2-v0.6 consultation files:
  1. D022 (Bridge — Cross-border data flows and safeguards):
     UNCTAD 2026 Global Cyberlaw Tracker CSV (195 UNCTAD states across 4 core pillars:
     Privacy & Data Protection, Electronic Transactions, Consumer Protection, Cybercrime).
  2. D090 (Bridge — Research compute and public-interest capacity):
     TOP500 November 2026 Global Supercomputer Registry XML (500 ranked systems worldwide,
     disaggregated into Public-Interest Research/Academic/Government systems & Rmax PFlop/s).

Governance Guardrails:
  - Branch scope: v0.8.0-staging (frozen v0.6 9,582-cell consultation snapshot untouched).
  - record_status: "DRAFT_PROTOTYPE_NOT_BASELINE"
  - global_baseline_status: "NOT_ESTABLISHED"
  - global_guarantee_flag: false
  - threshold_status: "NOT_PROPOSED"
  - Missing or uncollected economies stay status="NOT_COLLECTED", value=null (never 0 or PASS).

Usage:
  python src/ingest_staging_v08_wave2a.py
  python src/ingest_staging_v08_wave2a.py --use-cache
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import urllib.request
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = REPO_ROOT / "data"
SNAP_DIR = DATA_DIR / "raw_api_snapshots_v08_staging"
SCORECARDS_DIR = REPO_ROOT / "scorecards"

UNCTAD_URL = "https://storage.unctad.org/2026-cyberlaw_tracker/assets/data/data.csv"
TOP500_URL = "https://www.top500.org/lists/top500/2026/11/download/TOP500_202611_all.xml"

TOP500_COUNTRY_TO_ISO3 = {
    "Argentina": "ARG",
    "Australia": "AUS",
    "Austria": "AUT",
    "Belgium": "BEL",
    "Brazil": "BRA",
    "Bulgaria": "BGR",
    "Canada": "CAN",
    "China": "CHN",
    "Czechia": "CZE",
    "Denmark": "DNK",
    "Finland": "FIN",
    "France": "FRA",
    "Germany": "DEU",
    "Greece": "GRC",
    "Hungary": "HUN",
    "Iceland": "ISL",
    "India": "IND",
    "Indonesia": "IDN",
    "Ireland": "IRL",
    "Israel": "ISR",
    "Italy": "ITA",
    "Japan": "JPN",
    "Kazakhstan": "KAZ",
    "Luxembourg": "LUX",
    "Morocco": "MAR",
    "Netherlands": "NLD",
    "Norway": "NOR",
    "Poland": "POL",
    "Portugal": "PRT",
    "Russia": "RUS",
    "Saudi Arabia": "SAU",
    "Singapore": "SGP",
    "Slovakia": "SVK",
    "Slovenia": "SVN",
    "South Africa": "ZAF",
    "South Korea": "KOR",
    "Spain": "ESP",
    "Sweden": "SWE",
    "Switzerland": "CHE",
    "Taiwan": "TWN",
    "Thailand": "THA",
    "Turkey": "TUR",
    "United Arab Emirates": "ARE",
    "United Kingdom": "GBR",
    "United States": "USA",
    "Uzbekistan": "UZB",
    "Vietnam": "VNM",
}

PUBLIC_HPC_AREAS = {"Research", "Academic", "Government"}
UNCTAD_PILLARS = [
    "Electronic Transactions",
    "Consumer Protection",
    "Privacy and Data Protection",
    "Cybercrime",
]


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def fetch_or_load(tag: str, url: str, filename: str, use_cache: bool) -> tuple[bytes, dict]:
    fpath = SNAP_DIR / filename
    if use_cache:
        raw = fpath.read_bytes()
        http_status = 200
    else:
        req = urllib.request.Request(
            url,
            headers={"User-Agent": "DigitalSovereigntyObservatory/0.8.0-staging (+https://github.com/raf-andrew/digital-sovereignty-observatory)"},
        )
        with urllib.request.urlopen(req, timeout=30) as resp:
            http_status = resp.status
            raw = resp.read()
        SNAP_DIR.mkdir(parents=True, exist_ok=True)
        fpath.write_bytes(raw)
    meta = {
        "tag": tag,
        "url": url,
        "http_status": http_status,
        "bytes": len(raw),
        "sha256": sha256_bytes(raw),
        "file": f"data/raw_api_snapshots_v08_staging/{filename}",
        "error": None,
    }
    return raw, meta


def load_217_economies() -> tuple[dict[str, tuple[str, str]], dict[str, str]]:
    eco: dict[str, tuple[str, str]] = {}
    m49_to_iso: dict[str, str] = {}
    v03_path = DATA_DIR / "global-m49-v0.3-coverage-cells-2026-12-13.jsonl"
    for line in v03_path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        c = json.loads(line)
        iso3 = c["geography_iso3"]
        if iso3 != "GLB":
            eco[iso3] = (c["geography_m49"], c["geography_name"])
            m49_to_iso[c["geography_m49"]] = iso3
    return eco, m49_to_iso


def make_bridge_cell(
    *,
    dept_id: str,
    dept_name: str,
    indicator_id: str,
    ohchr_tier: str,
    m49: str,
    iso3: str,
    geo_name: str,
    obs_period: str,
    source_date: str,
    value,
    unit: str,
    numerator,
    denominator,
    status: str,
    status_reason: str,
    estimation_method: str,
    custodian: str,
    source_url: str,
    raw_sha256: str,
    service_function: str,
    materiality_rationale: str,
    affected_population_link: str,
) -> dict:
    return {
        "cell_id": f"CELL-{dept_id}-{indicator_id}-{iso3}",
        "department_id": dept_id,
        "department": dept_name,
        "track": "Bridge",
        "indicator_id": indicator_id,
        "indicator_version": "0.8.0-staging",
        "ohchr_tier": ohchr_tier,
        "geography_m49": m49,
        "geography_iso3": iso3,
        "geography_name": geo_name,
        "observation_period": obs_period,
        "source_date": source_date,
        "value": value if status.startswith("OBSERVED") else None,
        "unit": unit,
        "numerator": numerator,
        "denominator": denominator,
        "status": status,
        "status_reason": status_reason,
        "estimation_method": estimation_method,
        "source_custodian": custodian,
        "source_url": source_url,
        "raw_snapshot_sha256": raw_sha256,
        "threshold_status": "NOT_PROPOSED",
        "record_status": "DRAFT_PROTOTYPE_NOT_BASELINE",
        "service_function": service_function,
        "materiality_rationale": materiality_rationale,
        "affected_population_link": affected_population_link,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Ingest Stage 4 Wave 2A live institutional feeds (D022 & D090) into v0.8.0-staging.")
    ap.add_argument("--use-cache", action="store_true", help="Read archived raw snapshots offline without making network calls.")
    ap.add_argument("--out-dir", type=Path, default=None, help="Optional output root directory (defaults to repo root) for read-only / isolated reproducibility verification.")
    args = ap.parse_args()

    out_root = args.out_dir.resolve() if args.out_dir else REPO_ROOT
    out_data_dir = out_root / "data"
    out_scorecards_dir = out_root / "scorecards"
    out_data_dir.mkdir(parents=True, exist_ok=True)
    out_scorecards_dir.mkdir(parents=True, exist_ok=True)

    source_date = "2026-12-14"
    eco_map, m49_to_iso = load_217_economies()
    iso_sorted = sorted(eco_map.keys())

    unctad_raw, unctad_meta = fetch_or_load("unctad_2026_cyberlaw_csv", UNCTAD_URL, "unctad_2026_cyberlaw_data.csv", args.use_cache)
    top500_raw, top500_meta = fetch_or_load("top500_202611_all_xml", TOP500_URL, "top500_202611_all.xml", args.use_cache)

    # Parse UNCTAD 2026 Cyberlaw Tracker
    unctad_by_iso: dict[str, dict] = {}
    unctad_outside_217: list[str] = []
    reader = csv.DictReader(io.StringIO(unctad_raw.decode("utf-8-sig")))
    for row in reader:
        m49 = (row.get("code") or "").strip().zfill(3)
        iso3 = m49_to_iso.get(m49)
        if iso3:
            unctad_by_iso[iso3] = row
        else:
            unctad_outside_217.append(f"{m49}:{(row.get('country') or '').strip()}")

    # Parse TOP500 November 2026 XML
    ns = {"t": "http://www.top500.org/xml/top500/1.0"}
    root = ET.fromstring(top500_raw)
    t500_total_sys = Counter()
    t500_pub_sys = Counter()
    t500_pub_rmax_gflops = defaultdict(float)
    t500_outside_217 = Counter()
    total_sites = 0
    for site in root.findall("t:site", ns):
        total_sites += 1
        country_name = (site.findtext("t:country", "", ns) or "").strip()
        area = (site.findtext("t:area-of-installation", "", ns) or "").strip()
        rmax_txt = (site.findtext("t:r-max", "0", ns) or "0").strip()
        rmax_val = float(rmax_txt) if rmax_txt else 0.0
        iso3 = TOP500_COUNTRY_TO_ISO3.get(country_name)
        if not iso3 or iso3 not in eco_map:
            t500_outside_217[country_name] += 1
            continue
        t500_total_sys[iso3] += 1
        if area in PUBLIC_HPC_AREAS:
            t500_pub_sys[iso3] += 1
            t500_pub_rmax_gflops[iso3] += rmax_val

    cells: list[dict] = []

    # 1. D022 — Cross-border data flows and safeguards (UNCTAD 2026 Cyberlaw Tracker)
    for iso3 in iso_sorted:
        m49, geo_name = eco_map[iso3]
        row = unctad_by_iso.get(iso3)

        # Indicator 1: Privacy & Data Protection Legislation Status (structural enactment score: 1=Legislation, 0.5=Draft, 0=No Legislation)
        if row is None:
            cells.append(make_bridge_cell(
                dept_id="D022", dept_name="Cross-border data flows and safeguards",
                indicator_id="IND-D022-S01-UNCTAD-PRIVACY-LAW-STATUS", ohchr_tier="STRUCTURAL",
                m49=m49, iso3=iso3, geo_name=geo_name, obs_period="2026", source_date=source_date,
                value=None, unit="enactment_code_0_0.5_1", numerator=None, denominator=None,
                status="NOT_COLLECTED",
                status_reason="Economy not tracked in UNCTAD 2026 Cyberlaw Tracker 195-state roster; preserved as null.",
                estimation_method="Direct UN M49 lookup in UNCTAD 2026 Cyberlaw Tracker CSV",
                custodian="UN Trade and Development (UNCTAD)", source_url=UNCTAD_URL, raw_sha256=unctad_meta["sha256"],
                service_function="cross_border_data_protection_safeguards",
                materiality_rationale="Statutory data-protection laws are a baseline legal precondition for cross-border transfer safeguards.",
                affected_population_link="Residents whose personal data crosses national borders through public and commercial digital services.",
            ))
        else:
            pstat = (row.get("Privacy and Data Protection") or "").strip()
            if pstat == "No Data" or pstat == "":
                cells.append(make_bridge_cell(
                    dept_id="D022", dept_name="Cross-border data flows and safeguards",
                    indicator_id="IND-D022-S01-UNCTAD-PRIVACY-LAW-STATUS", ohchr_tier="STRUCTURAL",
                    m49=m49, iso3=iso3, geo_name=geo_name, obs_period="2026", source_date=source_date,
                    value=None, unit="enactment_code_0_0.5_1", numerator=None, denominator=None,
                    status="NOT_COLLECTED",
                    status_reason="UNCTAD 2026 Cyberlaw Tracker records 'No Data' for Privacy and Data Protection; kept null.",
                    estimation_method="Direct UN M49 lookup in UNCTAD 2026 Cyberlaw Tracker CSV",
                    custodian="UN Trade and Development (UNCTAD)", source_url=UNCTAD_URL, raw_sha256=unctad_meta["sha256"],
                    service_function="cross_border_data_protection_safeguards",
                    materiality_rationale="Statutory data-protection laws are a baseline legal precondition for cross-border transfer safeguards.",
                    affected_population_link="Residents whose personal data crosses national borders through public and commercial digital services.",
                ))
            else:
                code_map = {"Legislation": 1, "Draft Legislation": 0.5, "No Legislation": 0}
                val = code_map[pstat]
                cells.append(make_bridge_cell(
                    dept_id="D022", dept_name="Cross-border data flows and safeguards",
                    indicator_id="IND-D022-S01-UNCTAD-PRIVACY-LAW-STATUS", ohchr_tier="STRUCTURAL",
                    m49=m49, iso3=iso3, geo_name=geo_name, obs_period="2026", source_date=source_date,
                    value=val, unit="enactment_code_0_0.5_1", numerator=val, denominator=1,
                    status="OBSERVED_LIMITED",
                    status_reason=f"UNCTAD 2026 records '{pstat}' for Privacy and Data Protection (structural statute presence only; does not measure enforcement or transfer adequacy).",
                    estimation_method="1=Legislation, 0.5=Draft Legislation, 0=No Legislation from UNCTAD 2026 Cyberlaw Tracker",
                    custodian="UN Trade and Development (UNCTAD)", source_url=UNCTAD_URL, raw_sha256=unctad_meta["sha256"],
                    service_function="cross_border_data_protection_safeguards",
                    materiality_rationale="Statutory data-protection laws are a baseline legal precondition for cross-border transfer safeguards.",
                    affected_population_link="Residents whose personal data crosses national borders through public and commercial digital services.",
                ))

        # Indicator 2: Core 4-Pillar Cyberlaw Enactment Count (0-4)
        if row is None:
            cells.append(make_bridge_cell(
                dept_id="D022", dept_name="Cross-border data flows and safeguards",
                indicator_id="IND-D022-S02-UNCTAD-CYBERLAW-PILLARS-COUNT", ohchr_tier="STRUCTURAL",
                m49=m49, iso3=iso3, geo_name=geo_name, obs_period="2026", source_date=source_date,
                value=None, unit="enacted_pillars_0_to_4", numerator=None, denominator=4,
                status="NOT_COLLECTED",
                status_reason="Economy not tracked in UNCTAD 2026 Cyberlaw Tracker 195-state roster; preserved as null.",
                estimation_method="Count of core cyberlaw pillars with enacted Legislation across 4 UNCTAD pillars",
                custodian="UN Trade and Development (UNCTAD)", source_url=UNCTAD_URL, raw_sha256=unctad_meta["sha256"],
                service_function="cross_border_digital_legal_interoperability",
                materiality_rationale="Core cyberlaw pillars (privacy, e-transactions, consumer protection, cybercrime) frame cross-border trust and redress.",
                affected_population_link="Users engaging in cross-border digital transactions and personal data transfers.",
            ))
        else:
            pillar_vals = [(row.get(col) or "").strip() for col in UNCTAD_PILLARS]
            known_count = sum(1 for v in pillar_vals if v and v != "No Data")
            if known_count < 4:
                cells.append(make_bridge_cell(
                    dept_id="D022", dept_name="Cross-border data flows and safeguards",
                    indicator_id="IND-D022-S02-UNCTAD-CYBERLAW-PILLARS-COUNT", ohchr_tier="STRUCTURAL",
                    m49=m49, iso3=iso3, geo_name=geo_name, obs_period="2026", source_date=source_date,
                    value=None, unit="enacted_pillars_0_to_4", numerator=None, denominator=known_count,
                    status="NOT_COLLECTED",
                    status_reason=f"UNCTAD 2026 has incomplete pillar data ({known_count}/4 pillars reported); kept null rather than undercounting missing pillars as 0.",
                    estimation_method="Count of core cyberlaw pillars with enacted Legislation when all 4 pillars are reported",
                    custodian="UN Trade and Development (UNCTAD)", source_url=UNCTAD_URL, raw_sha256=unctad_meta["sha256"],
                    service_function="cross_border_digital_legal_interoperability",
                    materiality_rationale="Core cyberlaw pillars (privacy, e-transactions, consumer protection, cybercrime) frame cross-border trust and redress.",
                    affected_population_link="Users engaging in cross-border digital transactions and personal data transfers.",
                ))
            else:
                enacted = sum(1 for v in pillar_vals if v == "Legislation")
                cells.append(make_bridge_cell(
                    dept_id="D022", dept_name="Cross-border data flows and safeguards",
                    indicator_id="IND-D022-S02-UNCTAD-CYBERLAW-PILLARS-COUNT", ohchr_tier="STRUCTURAL",
                    m49=m49, iso3=iso3, geo_name=geo_name, obs_period="2026", source_date=source_date,
                    value=enacted, unit="enacted_pillars_0_to_4", numerator=enacted, denominator=4,
                    status="OBSERVED_COMPARABLE",
                    status_reason=f"UNCTAD 2026 reports {enacted}/4 core cyberlaw pillars with enacted Legislation (structural enactment only; does not assess enforcement).",
                    estimation_method="Count of UNCTAD 2026 core pillars (E-Transactions, Consumer Protection, Privacy/Data Protection, Cybercrime) equal to 'Legislation'",
                    custodian="UN Trade and Development (UNCTAD)", source_url=UNCTAD_URL, raw_sha256=unctad_meta["sha256"],
                    service_function="cross_border_digital_legal_interoperability",
                    materiality_rationale="Core cyberlaw pillars (privacy, e-transactions, consumer protection, cybercrime) frame cross-border trust and redress.",
                    affected_population_link="Users engaging in cross-border digital transactions and personal data transfers.",
                ))

    # 2. D090 — Research compute and public-interest capacity (TOP500 Nov 2026 XML)
    for iso3 in iso_sorted:
        m49, geo_name = eco_map[iso3]
        pub_sys = t500_pub_sys.get(iso3, 0)
        tot_sys = t500_total_sys.get(iso3, 0)
        pub_pflops = round(t500_pub_rmax_gflops.get(iso3, 0.0) / 1_000_000.0, 4)

        cells.append(make_bridge_cell(
            dept_id="D090", dept_name="Research compute and public-interest capacity",
            indicator_id="IND-D090-S01-TOP500-PUBLIC-RESEARCH-SYSTEMS", ohchr_tier="STRUCTURAL",
            m49=m49, iso3=iso3, geo_name=geo_name, obs_period="2026-11", source_date=source_date,
            value=pub_sys, unit="top500_public_research_systems",
            numerator=pub_sys, denominator=tot_sys if tot_sys > 0 else 500,
            status="OBSERVED_LIMITED",
            status_reason=(
                f"TOP500 Nov 2026 lists {pub_sys} Research/Academic/Government systems (out of {tot_sys} total listed systems in {iso3}). "
                "Voluntary benchmark submission registry; 0 means zero TOP500-listed systems, not zero national university compute."
            ),
            estimation_method="Count of TOP500 Nov 2026 sites with area-of-installation in {Research, Academic, Government} per economy",
            custodian="TOP500.org", source_url=TOP500_URL, raw_sha256=top500_meta["sha256"],
            service_function="public_interest_research_supercomputing_capacity",
            materiality_rationale="Public-sector, academic, and national-lab HPC capacity determines sovereign ability to train and audit AI/scientific models without commercial lock-in.",
            affected_population_link="Public researchers, universities, public-health and climate agencies, and independent AI auditors.",
        ))

        cells.append(make_bridge_cell(
            dept_id="D090", dept_name="Research compute and public-interest capacity",
            indicator_id="IND-D090-S02-TOP500-PUBLIC-RMAX-PFLOPS", ohchr_tier="STRUCTURAL",
            m49=m49, iso3=iso3, geo_name=geo_name, obs_period="2026-11", source_date=source_date,
            value=pub_pflops, unit="rmax_pflops",
            numerator=pub_pflops, denominator=None,
            status="OBSERVED_LIMITED",
            status_reason=(
                f"TOP500 Nov 2026 sustained Linpack Rmax across {pub_sys} Research/Academic/Government systems = {pub_pflops} PFlop/s. "
                "Voluntary HPL benchmark registry; excludes unlisted or non-submitted public/regional clusters."
            ),
            estimation_method="Sum(r-max GFlop/s) / 1e6 across TOP500 Nov 2026 sites with area-of-installation in {Research, Academic, Government}",
            custodian="TOP500.org", source_url=TOP500_URL, raw_sha256=top500_meta["sha256"],
            service_function="public_interest_research_supercomputing_capacity",
            materiality_rationale="Sustained Rmax compute capacity measures concentration of frontier public-interest compute globally.",
            affected_population_link="Public researchers, universities, and independent public-interest AI evaluators.",
        ))

    cells_path = out_data_dir / "staging-v0.8-wave2a-cells-2026-12-14.jsonl"
    cells_text = "\n".join(json.dumps(c, ensure_ascii=False) for c in cells) + "\n"
    cells_path.write_text(cells_text, encoding="utf-8", newline="\n")

    status_counts = Counter(c["status"] for c in cells)
    d022_priv_obs = sum(1 for c in cells if c["indicator_id"] == "IND-D022-S01-UNCTAD-PRIVACY-LAW-STATUS" and c["status"].startswith("OBSERVED"))
    d022_priv_law = sum(1 for c in cells if c["indicator_id"] == "IND-D022-S01-UNCTAD-PRIVACY-LAW-STATUS" and c["value"] == 1)
    d022_4p_obs = sum(1 for c in cells if c["indicator_id"] == "IND-D022-S02-UNCTAD-CYBERLAW-PILLARS-COUNT" and c["status"].startswith("OBSERVED"))
    d090_pub_hosts = sum(1 for c in cells if c["indicator_id"] == "IND-D090-S01-TOP500-PUBLIC-RESEARCH-SYSTEMS" and (c["value"] or 0) > 0)
    total_pub_sys = sum(c["value"] for c in cells if c["indicator_id"] == "IND-D090-S01-TOP500-PUBLIC-RESEARCH-SYSTEMS" and c["value"] is not None)
    total_pub_pflops = round(sum(c["value"] for c in cells if c["indicator_id"] == "IND-D090-S02-TOP500-PUBLIC-RMAX-PFLOPS" and c["value"] is not None), 2)

    scorecard_path = out_scorecards_dir / "staging-v0.8-wave2a-summary-2026-12-14.md"
    sc_md = "\n".join([
        "# Stage 4 Wave 2A Staging Summary (`v0.8.0-staging` — `D022` & `D090`)",
        "",
        "**Branch Status:** `STAGING_BRANCH_NOT_CONSULTATION_SNAPSHOT` · **Record Status:** `DRAFT_PROTOTYPE_NOT_BASELINE`  ",
        "**Global Baseline:** `NOT_ESTABLISHED` · **Global Guarantee:** `false` · **Thresholds:** `NOT_PROPOSED` · **Composite Country Ranking:** `PROHIBITED`",
        "",
        "> **Consultation Isolation Guarantee:** Frozen `v0.2`–`v0.6` datasets (`9,582` cells / `42` live departments) and `explorer/index.html` on `main` (`v0.7.6`) remain **100% unmodified**.",
        "",
        "## Live Staging Results (`2026-12-14`)",
        "",
        f"- **New Live Tier 2 Departments Added in Staging (`+2`):** `D022` (Cross-border data flows and safeguards) & `D090` (Research compute and public-interest capacity) — raising staging total to **`44 / 100` live departments** (`14 / 28` = `50%` of Tier 2).",
        f"- **Total Staging Cells Emitted:** `{len(cells)}` (`4` indicators × `217` UN M49 economies).",
        f"- **Status Distribution:** `{dict(status_counts)}`.",
        f"- **`D022` UNCTAD 2026 Cyberlaw Tracker:** `{d022_priv_obs}/217` economies observed for Privacy & Data Protection (`{d022_priv_law}` with enacted legislation; remaining economies outside UNCTAD 195 or `'No Data'` preserved as `NOT_COLLECTED` / `value: null`); `{d022_4p_obs}/217` economies observed across all 4 core cyberlaw pillars. Non-WB UNCTAD roster entries documented: `{unctad_outside_217}`.",
        f"- **`D090` TOP500 November 2026 Public-Interest HPC:** `{total_pub_sys}` Research/Academic/Government TOP500 systems (`{total_pub_pflops}` PFlop/s sustained `Rmax`) hosted in only **`{d090_pub_hosts}/217` UN M49 economies** (`{217 - d090_pub_hosts}/217` economies have `0` listed public-interest TOP500 systems — stark global compute concentration). Non-WB TOP500 economies documented: `{dict(t500_outside_217)}`.",
        "",
    ]) + "\n"
    scorecard_path.write_text(sc_md, encoding="utf-8", newline="\n")

    manifest = {
        "observatory_version": "0.8.0-staging",
        "branch_scope": "STAGING_BRANCH_NOT_CONSULTATION_SNAPSHOT",
        "generated_on": source_date,
        "generated_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "record_status": "DRAFT_PROTOTYPE_NOT_BASELINE",
        "global_baseline_status": "NOT_ESTABLISHED",
        "global_guarantee_flag": False,
        "thresholds_status": "NOT_PROPOSED",
        "frozen_v06_consultation_snapshot_untouched": True,
        "economy_count": len(iso_sorted),
        "new_departments_added": ["D022", "D090"],
        "staging_combined_live_departments": 44,
        "unctad_non_wb_entries": unctad_outside_217,
        "top500_non_wb_entries": dict(t500_outside_217),
        "pipeline_script": "src/ingest_staging_v08_wave2a.py",
        "outputs": {
            "coverage_cells_jsonl": {
                "file": f"data/{cells_path.name}",
                "sha256": sha256_bytes(cells_path.read_bytes()),
                "cell_count": len(cells),
                "status_counts": dict(status_counts),
            },
            "scorecards_md": {
                "file": f"scorecards/{scorecard_path.name}",
                "sha256": sha256_bytes(scorecard_path.read_bytes()),
            },
        },
        "raw_api_snapshots": [unctad_meta, top500_meta],
    }
    man_path = out_data_dir / "staging-v0.8-manifest-2026-12-14.json"
    man_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")

    print(f"Built v0.8.0-staging Wave 2A: {len(cells)} cells (D022 & D090 across {len(iso_sorted)} economies)")
    print(f"  Status counts: {dict(status_counts)}")
    print(f"  D022 privacy observed={d022_priv_obs} (enacted={d022_priv_law}) | 4-pillar observed={d022_4p_obs}")
    print(f"  D090 public HPC hosts={d090_pub_hosts}/217 economies ({total_pub_sys} systems, {total_pub_pflops} PFlop/s)")
    print(f"  Manifest: {man_path.name} | cells sha256={manifest['outputs']['coverage_cells_jsonl']['sha256'][:12]}...")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
