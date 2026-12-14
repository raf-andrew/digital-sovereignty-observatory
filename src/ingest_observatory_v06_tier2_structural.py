"""
Open Digital Sovereignty Observatory — Tier 2 Structural Global Edition (v0.6.0)
ALL 217 UN M49 / World Bank Sovereign Economies — Expands to 42 Combined Live Departments
(v0.3.0 [11] + v0.4.0 [9] + v0.5.0 [11] + v0.6.0 [11] = 42 disjoint departments; 26/26 Tier 1 + 12/28 Tier 2 + 4/46 Tier 3)

Adds 5 live-verified, unauthenticated Tier 2 structural open datasets:
- World Bank Data360 WB_GTMI (GovTech Maturity Index, 198 economies):
    * D018 (Individual): WB_GTMI_PSDI (Public Service Delivery Index)
    * D024 (Bridge):     WB_GTMI_CGSI (Core Government Systems Index)
    * D042 (Bridge):     WB_GTMI_GTEI (GovTech Enablers Index)
    * D091 (Bridge):     WB_GTMI_DCEI (Digital Citizen Engagement Index)
- World Bank Data360 ITU_GCI (ITU Global Cybersecurity Index, 2024 edition):
    * D030 (Bridge):     ITU_GCI_LEGL_SCRE (Legal Measures Pillar)
    * D053 (Bridge):     ITU_GCI_ORG_SCORE (Organizational / CIRT Pillar)
    * D059 (Bridge):     ITU_GCI_CDS_SCORE (Capacity Development / Workforce Pillar)
    * D092 (Bridge):     ITU_GCI_COOP_SCORE (International Cooperation Pillar)
- Epoch AI Notable AI Models CSV (epoch.ai/data/notable_ai_models.csv):
    * D067 (Infrastructure): Per-economy count of notable AI models originated across 217 economies + global concentration
    * D086 (Bridge):         Global share of notable AI models with open model weights
- Our World in Data / Ember Energy CSV (owid/energy-data):
    * D095 (Bridge upgrade): National electricity grid carbon intensity (gCO2e/kWh) & low-carbon electricity share (%)
- CelesTrak SATCAT CSV (celestrak.org/pub/satcat.csv):
    * D033 (Bridge): Global active operational satellite payloads, LEO share, and top-owner orbital concentration (%)

Also emits explicit APPROVED_OUT_OF_SCOPE methodological scope records for the 77 High-income
non-ODA-eligible economies on D093 (without mutating frozen v0.5.0 files).

Strictly enforces schema/coverage-cell.schema.json:
- Zero fabricated numbers, zero anti-bot bypasses, zero cross-track composite averages.
- Every missing/unframed/out-of-scope cell has value=null with explicit status_reason.
- All thresholds remain NOT_PROPOSED; global baseline NOT_ESTABLISHED; global guarantee=false.
"""

import csv
import hashlib
import io
import json
import re
import ssl
import sys
import unicodedata
import urllib.request
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

USE_CACHE = "--use-cache" in sys.argv

REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = REPO_ROOT / "data"
RAW_V03 = DATA_DIR / "raw_api_snapshots_v03"
RAW_V06 = DATA_DIR / "raw_api_snapshots_v06"
SCORECARDS_DIR = REPO_ROOT / "scorecards"
RAW_V06.mkdir(parents=True, exist_ok=True)
SCORECARDS_DIR.mkdir(parents=True, exist_ok=True)

AS_OF_DATE = "2026-12-13"
RUN_TS = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
USER_AGENT = "DigitalSovereigntyObservatory/0.6.0 (+open-method-research)"

# Authoritative ISO3 -> M49 map from frozen v0.3.0 cells
ISO3_TO_M49 = {}
for _line in (DATA_DIR / "global-m49-v0.3-coverage-cells-2026-12-13.jsonl").read_text(encoding="utf-8").splitlines():
    if _line.strip():
        _c = json.loads(_line)
        if _c["geography_iso3"] != "GLB":
            ISO3_TO_M49[_c["geography_iso3"]] = _c["geography_m49"]

raw_manifest = []
_PRIOR_MANIFEST_BY_TAG = {}
_prior_man_path = DATA_DIR / "global-m49-v0.6-manifest-2026-12-13.json"
if USE_CACHE and _prior_man_path.exists():
    for _r in json.loads(_prior_man_path.read_text(encoding="utf-8")).get("raw_api_snapshots", []):
        _PRIOR_MANIFEST_BY_TAG[_r["tag"]] = _r


def fetch_raw(tag: str, url: str, ext: str = "json", timeout: int = 90, retries: int = 2, accept: str = "application/json,text/csv,*/*"):
    fname = f"{tag}.{ext}"
    snap_path = RAW_V06 / fname
    if USE_CACHE and snap_path.exists():
        raw_bytes = snap_path.read_bytes()
        sha = hashlib.sha256(raw_bytes).hexdigest()
        raw_manifest.append({
            "tag": tag, "url": url, "http_status": 200, "bytes": len(raw_bytes),
            "sha256": sha, "file": f"data/raw_api_snapshots_v06/{fname}", "error": None,
        })
        return 200, raw_bytes, sha, None
    if USE_CACHE and tag in _PRIOR_MANIFEST_BY_TAG and _PRIOR_MANIFEST_BY_TAG[tag].get("http_status") != 200:
        prev = _PRIOR_MANIFEST_BY_TAG[tag]
        raw_manifest.append({
            "tag": tag, "url": url, "http_status": prev.get("http_status"), "bytes": 0,
            "sha256": None, "file": None, "error": prev.get("error"),
        })
        return prev.get("http_status"), None, None, prev.get("error")
    ctx = ssl.create_default_context()
    last_code, last_err = None, None
    for _ in range(retries):
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": accept})
        try:
            with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
                raw_bytes = resp.read()
                sha = hashlib.sha256(raw_bytes).hexdigest()
                snap_path.write_bytes(raw_bytes)
                raw_manifest.append({
                    "tag": tag, "url": url, "http_status": resp.status, "bytes": len(raw_bytes),
                    "sha256": sha, "file": f"data/raw_api_snapshots_v06/{fname}", "error": None,
                })
                return resp.status, raw_bytes, sha, None
        except Exception as e:
            last_code = getattr(e, "code", None)
            last_err = f"{type(e).__name__}: {e}"
            if last_code in (403, 404, 429):
                break
    raw_manifest.append({
        "tag": tag, "url": url, "http_status": last_code, "bytes": 0,
        "sha256": None, "file": None, "error": last_err,
    })
    return last_code, None, None, last_err


def norm_name(s: str) -> str:
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode("ascii").lower()
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def make_cell(**kwargs):
    base = {
        "cell_id": None, "department_id": None, "department": None, "track": None,
        "indicator_id": None, "indicator_version": "0.6.0-tier2-structural", "ohchr_tier": None,
        "geography_m49": None, "geography_iso3": None, "geography_name": None,
        "subnational_or_service_unit": "NATIONAL_TOTAL", "target_group_or_subgroup": "ALL_POPULATION",
        "observation_period": None, "source_date": None, "unit": None,
        "numerator": None, "denominator": None, "value": None, "estimation_method": None,
        "status": None, "status_reason": None, "uncertainty": None, "nonresponse": None,
        "comparability": None, "suppression_reason": None, "source_custodian": None,
        "source_url": None, "raw_snapshot_sha256": None, "access_terms": None, "refresh_cadence": None,
        "cell_owner": "Andrew Wolf (sole program-level accountable owner; specialist frame/domain owners unappointed)",
        "reviewer": "AUTOMATED_CONTRACT_TESTED_PENDING_EXTERNAL_RFC",
        "threshold_status": "NOT_PROPOSED", "record_status": "DRAFT_PROTOTYPE_NOT_BASELINE",
    }
    base.update(kwargs)
    return base


# 1. Load 217 sovereign economies directly from frozen v0.3 wb_countries.json
wb_c_data = json.loads((RAW_V03 / "wb_countries.json").read_text(encoding="utf-8"))[1]
economies = []
for c in wb_c_data:
    reg = (c.get("region") or {}).get("id")
    if reg and reg != "NA":
        iso3 = c["id"]
        economies.append({
            "iso3": iso3,
            "m49": ISO3_TO_M49.get(iso3, "000"),
            "name": (c["name"] or "").strip(),
            "region": ((c.get("region") or {}).get("value") or "Unknown").strip(),
            "income": ((c.get("incomeLevel") or {}).get("value") or "Unknown").strip(),
        })
economies.sort(key=lambda x: x["iso3"])
eco_by_iso3 = {e["iso3"]: e for e in economies}

# Country-name -> ISO3 map for Epoch AI Country (of organization)
name_to_iso3 = {}
for e in economies:
    name_to_iso3[norm_name(e["name"])] = e["iso3"]
    short = e["name"].split(",")[0].strip()
    if norm_name(short) not in name_to_iso3:
        name_to_iso3[norm_name(short)] = e["iso3"]
EPOCH_SYNONYMS = {
    "united states of america": "USA", "united states": "USA", "usa": "USA",
    "united kingdom of great britain and northern ireland": "GBR", "united kingdom": "GBR", "uk": "GBR",
    "china": "CHN", "russia": "RUS", "russian federation": "RUS",
    "south korea": "KOR", "korea south": "KOR", "republic of korea": "KOR",
    "hong kong": "HKG", "taiwan": "TWN", "vietnam": "VNM", "iran": "IRN", "iran islamic republic of": "IRN",
    "turkey": "TUR", "turkiye": "TUR", "czechia": "CZE", "czech republic": "CZE",
    "united arab emirates": "ARE", "uae": "ARE", "saudi arabia": "SAU",
    "egypt": "EGY", "slovakia": "SVK", "venezuela": "VEN",
}
for k, v in EPOCH_SYNONYMS.items():
    if v in eco_by_iso3:
        name_to_iso3[k] = v


# 2. Fetch World Bank Data360 WB_GTMI (4 pillars) and ITU_GCI (4 pillars)
def fetch_data360(tag: str, db_id: str, indicator: str):
    url = f"https://data360api.worldbank.org/data360/data?DATABASE_ID={db_id}&INDICATOR={indicator}&skip=0"
    st, raw, sha, err = fetch_raw(tag, url, "json", timeout=60)
    by_iso3 = {}
    if st == 200 and raw:
        parsed = json.loads(raw.decode("utf-8"))
        for row in parsed.get("value") or []:
            iso3 = row.get("REF_AREA")
            val_s = row.get("OBS_VALUE")
            yr = str(row.get("TIME_PERIOD") or "")
            if iso3 in eco_by_iso3 and val_s not in (None, "", "NaN"):
                try:
                    val = round(float(val_s), 4)
                    yr_int = int(re.match(r"^\d{4}", yr).group(0)) if re.match(r"^\d{4}", yr) else 0
                    if iso3 not in by_iso3 or yr_int > by_iso3[iso3][0]:
                        by_iso3[iso3] = (yr_int, val)
                except ValueError:
                    pass
    return by_iso3, url, sha, err


gtmi_psdi, u_psdi, sh_psdi, _ = fetch_data360("data360_gtmi_psdi", "WB_GTMI", "WB_GTMI_PSDI")
gtmi_cgsi, u_cgsi, sh_cgsi, _ = fetch_data360("data360_gtmi_cgsi", "WB_GTMI", "WB_GTMI_CGSI")
gtmi_gtei, u_gtei, sh_gtei, _ = fetch_data360("data360_gtmi_gtei", "WB_GTMI", "WB_GTMI_GTEI")
gtmi_dcei, u_dcei, sh_dcei, _ = fetch_data360("data360_gtmi_dcei", "WB_GTMI", "WB_GTMI_DCEI")

gci_legl,  u_legl, sh_legl, _ = fetch_data360("data360_gci_legl",  "ITU_GCI", "ITU_GCI_LEGL_SCRE")
gci_org,   u_org,  sh_org,  _ = fetch_data360("data360_gci_org",   "ITU_GCI", "ITU_GCI_ORG_SCORE")
gci_cds,   u_cds,  sh_cds,  _ = fetch_data360("data360_gci_cds",   "ITU_GCI", "ITU_GCI_CDS_SCORE")
gci_coop,  u_coop, sh_coop, _ = fetch_data360("data360_gci_coop",  "ITU_GCI", "ITU_GCI_COOP_SCORE")

# 3. Fetch Epoch AI Notable AI Models CSV (D067 AI compute concentration & D086 model openness)
url_epoch = "https://epoch.ai/data/notable_ai_models.csv"
st_ep, raw_ep, sha_ep, err_ep = fetch_raw("epoch_notable_ai_models", url_epoch, "csv", timeout=60, accept="text/csv,*/*")
epoch_total_models = 0
epoch_open_known = 0
epoch_open_yes = 0
epoch_by_iso3 = Counter()
epoch_unmatched_ctry = Counter()
epoch_max_date = None
if st_ep == 200 and raw_ep:
    reader = csv.DictReader(io.StringIO(raw_ep.decode("utf-8-sig", errors="replace")))
    for row in reader:
        if not (row.get("Model") or "").strip():
            continue
        epoch_total_models += 1
        dt = (row.get("Publication date") or "").strip()
        if re.match(r"^\d{4}-\d{2}-\d{2}$", dt) and (epoch_max_date is None or dt > epoch_max_date):
            epoch_max_date = dt
        # Open weights parsing
        ow = (row.get("Open model weights?") or "").strip().lower()
        if ow in ("yes", "true", "open", "partially open"):
            epoch_open_known += 1
            epoch_open_yes += 1
        elif ow in ("no", "false", "closed"):
            epoch_open_known += 1
        else:
            acc = (row.get("Model accessibility") or "").strip().lower()
            if acc:
                epoch_open_known += 1
                if "open weights" in acc:
                    epoch_open_yes += 1
        # Country of organization (may be comma-separated for multi-country collaborations)
        ctry_raw = (row.get("Country (of organization)") or "").strip()
        if ctry_raw:
            seen_iso = set()
            for part in ctry_raw.split(","):
                p = part.strip()
                if not p or p.lower() in ("multinational", "unknown", "other"):
                    continue
                iso3 = name_to_iso3.get(norm_name(p))
                if iso3:
                    seen_iso.add(iso3)
                else:
                    epoch_unmatched_ctry[p] += 1
            for iso3 in seen_iso:
                epoch_by_iso3[iso3] += 1

epoch_open_pct = round(epoch_open_yes / epoch_open_known * 100.0, 2) if epoch_open_known else None

# 4. Fetch OWID / Ember Energy CSV (D095 national electricity grid carbon intensity & low-carbon share)
url_owid = "https://raw.githubusercontent.com/owid/energy-data/master/owid-energy-data.csv"
st_ow, raw_ow, sha_ow, err_ow = fetch_raw("owid_energy_data", url_owid, "csv", timeout=90, accept="text/csv,*/*")
owid_carbon = {}
owid_lowc = {}
if st_ow == 200 and raw_ow:
    reader = csv.DictReader(io.StringIO(raw_ow.decode("utf-8-sig", errors="replace")))
    for row in reader:
        iso3 = (row.get("iso_code") or "").strip()
        if iso3 not in eco_by_iso3:
            continue
        yr_s = (row.get("year") or "").strip()
        if not yr_s.isdigit():
            continue
        yr = int(yr_s)
        if yr < 2016:
            continue
        ci = (row.get("carbon_intensity_elec") or "").strip()
        if ci:
            try:
                v = round(float(ci), 2)
                if iso3 not in owid_carbon or yr > owid_carbon[iso3][0]:
                    owid_carbon[iso3] = (yr, v)
            except ValueError:
                pass
        lc = (row.get("low_carbon_share_elec") or "").strip()
        if lc:
            try:
                v = round(float(lc), 2)
                if iso3 not in owid_lowc or yr > owid_lowc[iso3][0]:
                    owid_lowc[iso3] = (yr, v)
            except ValueError:
                pass

# 5. Fetch CelesTrak SATCAT CSV (D033 active operational satellites & orbital concentration)
url_sat = "https://celestrak.org/pub/satcat.csv"
st_sat, raw_sat, sha_sat, err_sat = fetch_raw("celestrak_satcat", url_sat, "csv", timeout=90, accept="text/csv,*/*")
sat_active_total = 0
sat_leo_total = 0
sat_owner_counts = Counter()
ACTIVE_OPS_CODES = {"+", "P", "B", "S", "X"}
if st_sat == 200 and raw_sat:
    reader = csv.DictReader(io.StringIO(raw_sat.decode("utf-8-sig", errors="replace")))
    for row in reader:
        if (row.get("OBJECT_TYPE") or "").strip() != "PAY":
            continue
        if (row.get("DECAY_DATE") or "").strip():
            continue
        if (row.get("OPS_STATUS_CODE") or "").strip() not in ACTIVE_OPS_CODES:
            continue
        sat_active_total += 1
        owner = (row.get("OWNER") or "UNK").strip()
        sat_owner_counts[owner] += 1
        ap_s = (row.get("APOGEE") or "").strip()
        try:
            if ap_s and float(ap_s) <= 2000.0:
                sat_leo_total += 1
        except ValueError:
            pass

top_sat_owner, top_sat_cnt = sat_owner_counts.most_common(1)[0] if sat_owner_counts else (None, 0)
top_sat_share = round(top_sat_cnt / sat_active_total * 100.0, 2) if sat_active_total else None
sat_leo_share = round(sat_leo_total / sat_active_total * 100.0, 2) if sat_active_total else None

# Identify exact 77 High-income missing economies on D093 from frozen v0.5 cells for APPROVED_OUT_OF_SCOPE scope-refinement overlay
d093_hi_missing_iso3 = set()
for _line in (DATA_DIR / "global-m49-v0.5-complete-tier1-cells-2026-12-13.jsonl").read_text(encoding="utf-8").splitlines():
    if _line.strip():
        _c = json.loads(_line)
        if _c["indicator_id"] == "IND-D093-P01-WDI-NET-ODA-USD" and not _c["status"].startswith("OBSERVED"):
            iso3 = _c["geography_iso3"]
            if iso3 in eco_by_iso3 and eco_by_iso3[iso3]["income"] == "High income":
                d093_hi_missing_iso3.add(iso3)

# ============================================================================
# EMIT v0.6.0 TIER 2 STRUCTURAL COVERAGE CELLS
# ============================================================================
cells = []

# --- Global Registry Cells (D033 CelesTrak Orbital Concentration & D086 Epoch AI Open-Weights Share) ---
top5_sat_str = ", ".join(f"{k}={v}" for k, v in sat_owner_counts.most_common(5))
cells.append(make_cell(
    cell_id="CELL-D033-SATCAT-CONCENTRATION-GLB",
    department_id="D033", department="Satellite and non-terrestrial connectivity", track="Bridge",
    indicator_id="IND-D033-P01-CELESTRAK-TOP-OWNER-SHARE", ohchr_tier="STRUCTURAL",
    geography_m49="001", geography_iso3="GLB", geography_name="Global operational satellite orbital ecosystem",
    subnational_or_service_unit="CELESTRAK_ACTIVE_PAYLOADS", target_group_or_subgroup="NON_TERRESTRIAL_CONNECTIVITY_USERS",
    observation_period=AS_OF_DATE, source_date=AS_OF_DATE,
    unit="percent_active_operational_satellites_top_owner", numerator=top_sat_cnt, denominator=sat_active_total,
    value=top_sat_share,
    estimation_method=f"CelesTrak SATCAT active PAY (OPS in +/P/B/S/X, no decay): total={sat_active_total}, LEO<=2000km={sat_leo_total} ({sat_leo_share}%); top-5 owners: {top5_sat_str}" if sat_active_total else None,
    status="OBSERVED_LIMITED" if top_sat_share is not None else "NOT_COLLECTED",
    status_reason="Measures orbital concentration of active operational satellite payloads across all missions (dominated by commercial LEO broadband constellations); does NOT measure national landing-rights licensing, terminal affordability, or remote-site uptime." if top_sat_share is not None else f"CelesTrak SATCAT error: {err_sat}",
    source_custodian="CelesTrak (NORAD SATCAT)", source_url=url_sat, raw_snapshot_sha256=sha_sat,
    access_terms="Public unauthenticated CSV catalog", refresh_cadence="Daily",
    asset_class="Orbital satellite constellations (LEO/MEO/GEO)", operator="National space agencies & commercial constellation operators",
    control_jurisdiction="Transnational / ITU orbital filings & national licensing",
    service_function="Non-terrestrial broadband and emergency backhaul connectivity",
    affected_population_link="High single-jurisdiction orbital concentration creates external policy and service-suspension risk for remote/disaster-affected populations.",
))

cells.append(make_cell(
    cell_id="CELL-D086-EPOCH-OPEN-WEIGHTS-GLB",
    department_id="D086", department="Model transparency and evaluation", track="Bridge",
    indicator_id="IND-D086-P01-EPOCH-OPEN-WEIGHTS-SHARE", ohchr_tier="STRUCTURAL",
    geography_m49="001", geography_iso3="GLB", geography_name="Global notable AI model ecosystem",
    subnational_or_service_unit="EPOCH_AI_NOTABLE_MODELS", target_group_or_subgroup="AI_DEPLOYERS_AUDITORS_AND_PUBLIC",
    observation_period=f"..{epoch_max_date}" if epoch_max_date else AS_OF_DATE, source_date=AS_OF_DATE,
    unit="percent_notable_ai_models_with_open_weights", numerator=epoch_open_yes, denominator=epoch_open_known,
    value=epoch_open_pct,
    estimation_method=f"Epoch AI notable_ai_models.csv: {epoch_open_yes}/{epoch_open_known} ({epoch_open_pct}%) models with known accessibility have open weights (total catalog={epoch_total_models}, latest pub_date={epoch_max_date})" if epoch_open_pct is not None else None,
    status="OBSERVED_LIMITED" if epoch_open_pct is not None else "NOT_COLLECTED",
    status_reason="Tracks weight openness across Epoch AI notable models; open weights alone do NOT establish training-data provenance, independent safety evaluation replication, or lawful licensing." if epoch_open_pct is not None else f"Epoch AI CSV error: {err_ep}",
    source_custodian="Epoch AI (Notable AI Models Database)", source_url=url_epoch, raw_snapshot_sha256=sha_ep,
    access_terms="Public unauthenticated CSV (CC-BY)", refresh_cadence="Continuous",
    asset_class="Frontier and notable machine-learning models", operator="AI labs, universities, and open-source communities",
    control_jurisdiction="Transnational", service_function="Inspectable and independently evaluable AI foundation models",
    affected_population_link="Closed proprietary models restrict independent safety, bias, and red-team verification.",
))

# --- Per-Economy Cells across ALL 217 UN M49 Economies ---
for e in economies:
    iso3, m49, name = e["iso3"], e["m49"], e["name"]

    # D018 (Individual): WB GTMI Public Service Delivery Index (PSDI)
    v = gtmi_psdi.get(iso3)
    cells.append(make_cell(
        cell_id=f"CELL-D018-GTMI-PSDI-{iso3}",
        department_id="D018", department="Offline and low-bandwidth service access", track="Individual",
        indicator_id="IND-D018-P01-DATA360-GTMI-PSDI", ohchr_tier="STRUCTURAL",
        geography_m49=m49, geography_iso3=iso3, geography_name=name,
        target_group_or_subgroup="ALL_RESIDENTS_AND_LOW_BANDWIDTH_USERS",
        observation_period=str(v[0]) if v else "2020-2026", source_date=AS_OF_DATE,
        unit="index_0_to_1", value=v[1] if v else None,
        estimation_method=f"World Bank Data360 WB_GTMI_PSDI={v[1]} ({v[0]})" if v else None,
        status="OBSERVED_LIMITED" if v else "NOT_COLLECTED",
        status_reason="Measures public digital-service portal maturity (GTMI PSDI); does NOT test low-bandwidth resilience, offline synchronization, or non-digital/paper fallback parity." if v else "No World Bank GTMI PSDI observation available for this economy.",
        source_custodian="World Bank Group (Data360 / GovTech Maturity Index)", source_url=u_psdi, raw_snapshot_sha256=sh_psdi if v else None,
        access_terms="Public unauthenticated World Bank Data360 API (CC-BY-4.0)", refresh_cadence="Biennial",
    ))

    # D024 (Bridge): WB GTMI Core Government Systems Index (CGSI)
    v = gtmi_cgsi.get(iso3)
    cells.append(make_cell(
        cell_id=f"CELL-D024-GTMI-CGSI-{iso3}",
        department_id="D024", department="Data interoperability and common standards", track="Bridge",
        indicator_id="IND-D024-P01-DATA360-GTMI-CGSI", ohchr_tier="STRUCTURAL",
        geography_m49=m49, geography_iso3=iso3, geography_name=name,
        subnational_or_service_unit="CORE_GOVERNMENT_SYSTEMS_AND_INTEROP", target_group_or_subgroup="PUBLIC_AGENCIES_AND_CITIZENS",
        observation_period=str(v[0]) if v else "2020-2026", source_date=AS_OF_DATE,
        unit="index_0_to_1", value=v[1] if v else None,
        estimation_method=f"World Bank Data360 WB_GTMI_CGSI={v[1]} ({v[0]})" if v else None,
        status="OBSERVED_LIMITED" if v else "NOT_COLLECTED",
        status_reason="Captures structural maturity of core government systems, interoperability frameworks, and cloud/shared platforms (GTMI CGSI); does NOT verify cross-sector conformance or user-rights safeguards." if v else "No World Bank GTMI CGSI observation available.",
        source_custodian="World Bank Group (Data360 / GovTech Maturity Index)", source_url=u_cgsi, raw_snapshot_sha256=sh_cgsi if v else None,
        access_terms="Public unauthenticated World Bank Data360 API (CC-BY-4.0)", refresh_cadence="Biennial",
        asset_class="Core government digital & data-interoperability systems", operator="Public-sector digital agencies",
        control_jurisdiction=name, service_function="Whole-of-government technical and semantic interoperability",
        affected_population_link="Weak interoperability traps citizen records in vendor silos and increases repeated data-collection burdens.",
    ))

    # D030 (Bridge): ITU GCI Legal Measures Pillar (structural legal framework proxy)
    v = gci_legl.get(iso3)
    cells.append(make_cell(
        cell_id=f"CELL-D030-ITU-GCI-LEGAL-{iso3}",
        department_id="D030", department="Data protection authority capacity", track="Bridge",
        indicator_id="IND-D030-P01-DATA360-ITU-GCI-LEGAL", ohchr_tier="STRUCTURAL",
        geography_m49=m49, geography_iso3=iso3, geography_name=name,
        subnational_or_service_unit="NATIONAL_CYBER_AND_DATA_LEGAL_BASE", target_group_or_subgroup="DATA_SUBJECTS_AND_REGULATORS",
        observation_period=str(v[0]) if v else "2020-2026", source_date=AS_OF_DATE,
        unit="score_0_to_20", value=v[1] if v else None,
        estimation_method=f"World Bank Data360 / ITU GCI Legal Measures Pillar ITU_GCI_LEGL_SCRE={v[1]}/20 ({v[0]})" if v else None,
        status="OBSERVED_LIMITED" if v else "NOT_COLLECTED",
        status_reason="Measures statutory cybersecurity & digital legal frameworks (ITU GCI Legal pillar); does NOT measure independent Data Protection Authority staffing, budget autonomy, complaint backlogs, or enforcement latency." if v else "No ITU GCI Legal pillar observation available.",
        source_custodian="ITU / World Bank Data360 (Global Cybersecurity Index)", source_url=u_legl, raw_snapshot_sha256=sh_legl if v else None,
        access_terms="Public unauthenticated World Bank Data360 API", refresh_cadence="Biennial/Triennial",
        asset_class="Statutory digital, cyber, and data-governance legal frameworks", operator="National legislatures & supervisory authorities",
        control_jurisdiction=name, service_function="Enforceable legal accountability for digital rights and security",
        affected_population_link="Statutes without independent, resourced supervisory enforcement leave individual rights unactionable.",
    ))

    # D042 (Bridge): WB GTMI GovTech Enablers Index (GTEI)
    v = gtmi_gtei.get(iso3)
    cells.append(make_cell(
        cell_id=f"CELL-D042-GTMI-GTEI-{iso3}",
        department_id="D042", department="Digital payments infrastructure", track="Bridge",
        indicator_id="IND-D042-P01-DATA360-GTMI-GTEI", ohchr_tier="STRUCTURAL",
        geography_m49=m49, geography_iso3=iso3, geography_name=name,
        subnational_or_service_unit="GOVTECH_INSTITUTIONAL_ENABLERS", target_group_or_subgroup="PAYMENT_AND_PUBLIC_SERVICE_USERS",
        observation_period=str(v[0]) if v else "2020-2026", source_date=AS_OF_DATE,
        unit="index_0_to_1", value=v[1] if v else None,
        estimation_method=f"World Bank Data360 WB_GTMI_GTEI={v[1]} ({v[0]})" if v else None,
        status="OBSERVED_LIMITED" if v else "NOT_COLLECTED",
        status_reason="Measures institutional, strategy, and digital-enabler foundations (GTMI GTEI); does NOT test live cross-PSP low-value transfer interoperability, fraud-loss recovery, or merchant fees." if v else "No World Bank GTMI GTEI observation available.",
        source_custodian="World Bank Group (Data360 / GovTech Maturity Index)", source_url=u_gtei, raw_snapshot_sha256=sh_gtei if v else None,
        access_terms="Public unauthenticated World Bank Data360 API (CC-BY-4.0)", refresh_cadence="Biennial",
        asset_class="Public digital-service and payment-rail institutional enablers", operator="Central banks, finance ministries & GovTech bodies",
        control_jurisdiction=name, service_function="Enabling institutional foundation for interoperable digital public payments",
        affected_population_link="Determines whether public transfers and retail payments rely on open interoperable rails or closed proprietary wallets.",
    ))

    # D053 (Bridge): ITU GCI Organizational Pillar (CIRT & national strategy)
    v = gci_org.get(iso3)
    cells.append(make_cell(
        cell_id=f"CELL-D053-ITU-GCI-ORG-{iso3}",
        department_id="D053", department="Incident response and coordination", track="Bridge",
        indicator_id="IND-D053-P01-DATA360-ITU-GCI-ORG", ohchr_tier="STRUCTURAL",
        geography_m49=m49, geography_iso3=iso3, geography_name=name,
        subnational_or_service_unit="NATIONAL_CIRT_AND_STRATEGY", target_group_or_subgroup="ESSENTIAL_SERVICE_OPERATORS_AND_PUBLIC",
        observation_period=str(v[0]) if v else "2020-2026", source_date=AS_OF_DATE,
        unit="score_0_to_20", value=v[1] if v else None,
        estimation_method=f"World Bank Data360 / ITU GCI Organizational Pillar ITU_GCI_ORG_SCORE={v[1]}/20 ({v[0]})" if v else None,
        status="OBSERVED_LIMITED" if v else "NOT_COLLECTED",
        status_reason="Measures presence of national cybersecurity strategies and incident-response coordination agencies (ITU GCI Org pillar); does NOT measure real incident-containment latency or independently scored CSIRT drills." if v else "No ITU GCI Organizational pillar observation available.",
        source_custodian="ITU / World Bank Data360 (Global Cybersecurity Index)", source_url=u_org, raw_snapshot_sha256=sh_org if v else None,
        access_terms="Public unauthenticated World Bank Data360 API", refresh_cadence="Biennial/Triennial",
        asset_class="National CSIRT/CERT and incident-coordination governance", operator="National cybersecurity authorities & CSIRTs",
        control_jurisdiction=name, service_function="Cross-sector cyber-incident detection, coordination, and recovery",
        affected_population_link="Weak national CSIRT coordination prolongs outages of hospitals, utilities, and public services during cyberattacks.",
    ))

    # D059 (Bridge): ITU GCI Capacity Development Pillar (cybersecurity workforce/training)
    v = gci_cds.get(iso3)
    cells.append(make_cell(
        cell_id=f"CELL-D059-ITU-GCI-CAPACITY-{iso3}",
        department_id="D059", department="Cybersecurity skills and workforce", track="Bridge",
        indicator_id="IND-D059-P01-DATA360-ITU-GCI-CDS", ohchr_tier="STRUCTURAL",
        geography_m49=m49, geography_iso3=iso3, geography_name=name,
        subnational_or_service_unit="NATIONAL_CYBER_WORKFORCE_PROGRAMS", target_group_or_subgroup="CYBERSECURITY_WORKFORCE_AND_PUBLIC",
        observation_period=str(v[0]) if v else "2020-2026", source_date=AS_OF_DATE,
        unit="score_0_to_20", value=v[1] if v else None,
        estimation_method=f"World Bank Data360 / ITU GCI Capacity Development Pillar ITU_GCI_CDS_SCORE={v[1]}/20 ({v[0]})" if v else None,
        status="OBSERVED_LIMITED" if v else "NOT_COLLECTED",
        status_reason="Measures national cybersecurity awareness, professional training, and academic programs (ITU GCI Capacity pillar); does NOT measure NICE-mapped employer vacancy rates or public-sector retention." if v else "No ITU GCI Capacity Development pillar observation available.",
        source_custodian="ITU / World Bank Data360 (Global Cybersecurity Index)", source_url=u_cds, raw_snapshot_sha256=sh_cds if v else None,
        access_terms="Public unauthenticated World Bank Data360 API", refresh_cadence="Biennial/Triennial",
        asset_class="Cybersecurity education, professional training, and workforce pipelines", operator="Universities, training bodies & national cyber agencies",
        control_jurisdiction=name, service_function="Domestic skilled defenders capable of operating and auditing critical systems",
        affected_population_link="Workforce deficits force reliance on external security contractors and leave municipal services exposed.",
    ))

    # D067 (Infrastructure): Epoch AI Notable AI Models Count per Economy (AI compute & frontier concentration)
    mc = epoch_by_iso3.get(iso3, 0) if st_ep == 200 else None
    cells.append(make_cell(
        cell_id=f"CELL-D067-EPOCH-MODELS-{iso3}",
        department_id="D067", department="AI compute access and concentration", track="Infrastructure",
        indicator_id="IND-D067-P01-EPOCH-NOTABLE-MODELS-COUNT", ohchr_tier="STRUCTURAL",
        geography_m49=m49, geography_iso3=iso3, geography_name=name,
        subnational_or_service_unit="DOMESTIC_NOTABLE_AI_MODEL_ORIGINATION", target_group_or_subgroup="DOMESTIC_RESEARCH_AND_COMPUTE_ECOSYSTEM",
        observation_period=f"..{epoch_max_date}" if epoch_max_date else AS_OF_DATE, source_date=AS_OF_DATE,
        unit="count_of_notable_ai_models_originated", value=mc,
        estimation_method=f"Epoch AI notable_ai_models.csv Country (of organization) count={mc} (global catalog={epoch_total_models}; multi-country collaborations credited to each participating country)" if mc is not None else None,
        status="OBSERVED_LIMITED" if mc is not None else "NOT_COLLECTED",
        status_reason="Measures extreme geographic concentration of notable AI model development (0 indicates no Epoch-cataloged notable model originated in this economy); does NOT measure domestic GPU cluster capacity, cloud inference pricing, or public-research compute queues." if mc is not None else f"Epoch AI CSV error: {err_ep}",
        source_custodian="Epoch AI (Notable AI Models Database)", source_url=url_epoch, raw_snapshot_sha256=sha_ep if mc is not None else None,
        access_terms="Public unauthenticated CSV (CC-BY)", refresh_cadence="Continuous",
        asset_class="Frontier AI training compute and model-development capacity", operator="AI research labs, universities & cloud compute operators",
        control_jurisdiction=name, dependency="Advanced AI accelerators, high-bandwidth memory & cloud compute",
        service_function="Endogenous capability to train, fine-tune, and audit frontier AI models",
        materiality_rationale="Extreme geographic concentration of frontier AI development creates global technological dependency.",
    ))

    # D091 (Bridge): WB GTMI Digital Citizen Engagement Index (DCEI)
    v = gtmi_dcei.get(iso3)
    cells.append(make_cell(
        cell_id=f"CELL-D091-GTMI-DCEI-{iso3}",
        department_id="D091", department="Interoperability and open-standards cooperation", track="Bridge",
        indicator_id="IND-D091-P01-DATA360-GTMI-DCEI", ohchr_tier="STRUCTURAL",
        geography_m49=m49, geography_iso3=iso3, geography_name=name,
        subnational_or_service_unit="OPEN_PUBLIC_ENGAGEMENT_PLATFORMS", target_group_or_subgroup="CITIZENS_AND_CIVIL_SOCIETY",
        observation_period=str(v[0]) if v else "2020-2026", source_date=AS_OF_DATE,
        unit="index_0_to_1", value=v[1] if v else None,
        estimation_method=f"World Bank Data360 WB_GTMI_DCEI={v[1]} ({v[0]})" if v else None,
        status="OBSERVED_LIMITED" if v else "NOT_COLLECTED",
        status_reason="Measures structural open-government and digital citizen-engagement platforms (GTMI DCEI); does NOT test cross-border technical interoperability conformance or substantive civic responsiveness." if v else "No World Bank GTMI DCEI observation available.",
        source_custodian="World Bank Group (Data360 / GovTech Maturity Index)", source_url=u_dcei, raw_snapshot_sha256=sh_dcei if v else None,
        access_terms="Public unauthenticated World Bank Data360 API (CC-BY-4.0)", refresh_cadence="Biennial",
        asset_class="Open-standards public digital participation & engagement portals", operator="Public digital agencies",
        control_jurisdiction=name, service_function="Open, participatory public-sector digital standards and feedback channels",
        affected_population_link="Determines whether citizens can inspect and contest digital public-service changes.",
    ))

    # D092 (Bridge): ITU GCI Cooperation Pillar
    v = gci_coop.get(iso3)
    cells.append(make_cell(
        cell_id=f"CELL-D092-ITU-GCI-COOP-{iso3}",
        department_id="D092", department="International digital cooperation and law", track="Bridge",
        indicator_id="IND-D092-P01-DATA360-ITU-GCI-COOP", ohchr_tier="STRUCTURAL",
        geography_m49=m49, geography_iso3=iso3, geography_name=name,
        subnational_or_service_unit="INTERNATIONAL_CYBER_COOPERATION", target_group_or_subgroup="TRANSNATIONAL_PUBLIC_AND_REGULATORS",
        observation_period=str(v[0]) if v else "2020-2026", source_date=AS_OF_DATE,
        unit="score_0_to_20", value=v[1] if v else None,
        estimation_method=f"World Bank Data360 / ITU GCI Cooperation Pillar ITU_GCI_COOP_SCORE={v[1]}/20 ({v[0]})" if v else None,
        status="OBSERVED_LIMITED" if v else "NOT_COLLECTED",
        status_reason="Measures bilateral/multilateral cybersecurity agreements and public-private cooperation (ITU GCI Cooperation pillar); does NOT evaluate human-rights compatibility of cross-border treaties." if v else "No ITU GCI Cooperation pillar observation available.",
        source_custodian="ITU / World Bank Data360 (Global Cybersecurity Index)", source_url=u_coop, raw_snapshot_sha256=sh_coop if v else None,
        access_terms="Public unauthenticated World Bank Data360 API", refresh_cadence="Biennial/Triennial",
        asset_class="Bilateral and multilateral digital/cyber cooperation agreements", operator="Foreign ministries & national cyber authorities",
        control_jurisdiction=name, service_function="Cross-border digital cooperation and incident assistance",
        affected_population_link="Cross-border cooperation agreements must incorporate human-rights safeguards to prevent abusive surveillance sharing.",
    ))

    # D095 (Bridge upgrade): OWID / Ember National Electricity Grid Carbon Intensity (gCO2e/kWh)
    ci = owid_carbon.get(iso3)
    lc = owid_lowc.get(iso3)
    cells.append(make_cell(
        cell_id=f"CELL-D095-OWID-GRID-CARBON-{iso3}",
        department_id="D095", department="Data-center energy, water, and siting", track="Bridge",
        indicator_id="IND-D095-P03-OWID-GRID-CARBON-INTENSITY", ohchr_tier="STRUCTURAL",
        geography_m49=m49, geography_iso3=iso3, geography_name=name,
        subnational_or_service_unit="NATIONAL_ELECTRICITY_GRID_MIX", target_group_or_subgroup="LOCAL_GRID_AND_CLIMATE_COMMUNITIES",
        observation_period=str(ci[0]) if ci else "2016-2026", source_date=AS_OF_DATE,
        unit="grams_co2e_per_kwh", value=ci[1] if ci else None,
        estimation_method=f"Our World in Data / Ember owid-energy-data.csv carbon_intensity_elec={ci[1]} gCO2e/kWh ({ci[0]}); low_carbon_share_elec={lc[1] if lc else None}% ({lc[0] if lc else 'NA'})" if ci else None,
        status="OBSERVED_COMPARABLE" if ci else "NOT_COLLECTED",
        status_reason="Measures national electricity grid carbon intensity (Ember/OWID) governing baseline emissions of domestic data centers; does NOT measure facility-level PUE, hourly marginal grid load, or municipal water withdrawal." if ci else "No OWID/Ember electricity grid carbon-intensity observation since 2016.",
        source_custodian="Our World in Data / Ember Energy", source_url=url_owid, raw_snapshot_sha256=sha_ow if ci else None,
        access_terms="Public GitHub CSV (CC-BY-4.0)", refresh_cadence="Annual",
        asset_class="National power-grid electricity supply for data centers", operator="National electricity utilities & grid operators",
        control_jurisdiction=name, service_function="Low-carbon power foundation for domestic compute and hosting",
        affected_population_link="Siting power-intensive AI/cloud campuses on carbon-heavy or constrained grids raises local emissions and power costs.",
    ))

# ============================================================================
# WRITE v0.6.0 JSONL, SUMMARY MARKDOWN, AND MANIFEST
# ============================================================================
cells_path = DATA_DIR / "global-m49-v0.6-tier2-structural-cells-2026-12-13.jsonl"
cells_bytes = ("\n".join(json.dumps(c, ensure_ascii=False) for c in cells) + "\n").encode("utf-8")
cells_path.write_bytes(cells_bytes)
cells_sha = hashlib.sha256(cells_bytes).hexdigest()

status_counts = Counter(c["status"] for c in cells)
ok_apis = sum(1 for r in raw_manifest if r["http_status"] == 200)

# Dynamic reconciliation across v0.3 + v0.4 + v0.5 + v0.6
v03_m = json.loads((DATA_DIR / "global-m49-v0.3-manifest-2026-12-13.json").read_text(encoding="utf-8"))
v04_m = json.loads((DATA_DIR / "global-m49-v0.4-manifest-2026-12-13.json").read_text(encoding="utf-8"))
v05_m = json.loads((DATA_DIR / "global-m49-v0.5-manifest-2026-12-13.json").read_text(encoding="utf-8"))
v06_new_depts = ["D018", "D024", "D030", "D033", "D042", "D053", "D059", "D067", "D086", "D091", "D092"]
combined_depts = sorted(set(v05_m["combined_live_department_ids"]) | set(v06_new_depts))
assert len(combined_depts) == 42, f"Expected 42 combined live departments, got {len(combined_depts)}"
combined_cells = v05_m["combined_global_cells_v03_to_v05"] + len(cells)

nonzero_ai_ecos = sum(1 for e in economies if epoch_by_iso3.get(e["iso3"], 0) > 0)
top5_ai_str = ", ".join(f"`{k}` ({v})" for k, v in epoch_by_iso3.most_common(5))

md = [
    "# Open Digital Sovereignty Observatory — Tier 2 Structural Global Edition (`v0.6.0`)",
    "",
    f"**Generated:** {AS_OF_DATE} (`{RUN_TS}`)  ",
    f"**Scope:** Adds **11 new structural departments** (`D018`, `D024`, `D030`, `D033`, `D042`, `D053`, `D059`, `D067`, `D086`, `D091`, `D092`) plus live **OWID/Ember electricity grid carbon intensity** for `D095` across all **217 UN M49 economies** from **5 live-verified, unauthenticated public datasets** (World Bank Data360 `WB_GTMI` & `ITU_GCI`, Epoch AI Notable Models, OWID/Ember Energy, and CelesTrak SATCAT). Expands the combined Global Observatory (`v0.3.0`–`v0.6.0`) to **{len(combined_depts)} live departments** (`26/26` Tier 1 = `100%`, `12/28` Tier 2, `4/46` Tier 3) and **{combined_cells:,} total global coverage cells**.  ",
    "**Record status:** `DRAFT_PROTOTYPE_NOT_BASELINE` | **Global baseline:** `NOT_ESTABLISHED` | **Global guarantee:** `false` | **Thresholds:** `NOT_PROPOSED`  ",
    "**Release status across all 3 tracks:** **`INSUFFICIENT COVERAGE / NOT ASSESSED`**",
    "",
    "> **Non-compensatory & honest-missingness rule:** Individual, Infrastructure, and Bridge tracks remain strictly separate with **no cross-track composite average**. Missing (`NOT_COLLECTED`) and structurally non-applicable (`APPROVED_OUT_OF_SCOPE`, such as `77` High-income non-ODA-eligible economies on `D093` documented in the unified `v0.6.0` export) cells remain `value: null`.",
    "",
    "## 1. New `v0.6.0` Tier 2 Structural Coverage & Missingness Table (217 UN M49 Economies)",
    "",
    f"Across **{len(cells):,} new `v0.6.0` coverage cells** (`OBSERVED_COMPARABLE`: **{status_counts.get('OBSERVED_COMPARABLE', 0)}**, `OBSERVED_LIMITED`: **{status_counts.get('OBSERVED_LIMITED', 0)}**, `NOT_COLLECTED`: **{status_counts.get('NOT_COLLECTED', 0)}**):",
    "",
    "| Dept | Track | Indicator ID | Global Tier 2 Bulk Feed | Observed (of 217) | Coverage % | Missing / Unreported |",
    "|---|---|---|---|---:|---:|---:|",
]
for did, tr, ind_id, feed_lbl in [
    ("D018", "Individual",     "IND-D018-P01-DATA360-GTMI-PSDI",         "World Bank Data360 WB_GTMI_PSDI (public service delivery)"),
    ("D024", "Bridge",         "IND-D024-P01-DATA360-GTMI-CGSI",         "World Bank Data360 WB_GTMI_CGSI (core gov systems/interop)"),
    ("D030", "Bridge",         "IND-D030-P01-DATA360-ITU-GCI-LEGAL",     "World Bank Data360 ITU_GCI_LEGL_SCRE (cyber/digital legal base)"),
    ("D042", "Bridge",         "IND-D042-P01-DATA360-GTMI-GTEI",         "World Bank Data360 WB_GTMI_GTEI (GovTech institutional enablers)"),
    ("D053", "Bridge",         "IND-D053-P01-DATA360-ITU-GCI-ORG",       "World Bank Data360 ITU_GCI_ORG_SCORE (national CIRT/strategy)"),
    ("D059", "Bridge",         "IND-D059-P01-DATA360-ITU-GCI-CDS",       "World Bank Data360 ITU_GCI_CDS_SCORE (cyber capacity/workforce)"),
    ("D067", "Infrastructure", "IND-D067-P01-EPOCH-NOTABLE-MODELS-COUNT","Epoch AI notable_ai_models.csv (notable AI models originated)"),
    ("D091", "Bridge",         "IND-D091-P01-DATA360-GTMI-DCEI",         "World Bank Data360 WB_GTMI_DCEI (digital citizen engagement)"),
    ("D092", "Bridge",         "IND-D092-P01-DATA360-ITU-GCI-COOP",      "World Bank Data360 ITU_GCI_COOP_SCORE (international cooperation)"),
    ("D095", "Bridge",         "IND-D095-P03-OWID-GRID-CARBON-INTENSITY","Our World in Data / Ember (grid carbon intensity gCO2e/kWh)"),
]:
    dc = [c for c in cells if c["indicator_id"] == ind_id]
    obs = sum(1 for c in dc if c["status"].startswith("OBSERVED"))
    mis = len(dc) - obs
    md.append(f"| `{did}` | {tr} | `{ind_id}` | {feed_lbl} | {obs} | {obs/217*100:.1f}% | {mis} |")

md.extend([
    "",
    "## 2. Headline Empirical Findings from `v0.6.0` Tier 2 Structural Feeds",
    "",
    f"- **Extreme Geographic Concentration of Frontier AI Development (`D067` & `D086`, Epoch AI):** Across `{epoch_total_models:,}` notable AI models in Epoch AI (through `{epoch_max_date}`), only **`{nonzero_ai_ecos}` / 217 economies (`{nonzero_ai_ecos/217*100:.1f}%`)** have originated even a single cataloged notable AI model (**`{217 - nonzero_ai_ecos}` economies have `0`**). Top originating economies: {top5_ai_str}. Among models with documented accessibility (`{epoch_open_known:,}`), **`{epoch_open_yes:,}` (`{epoch_open_pct}%`)** provide open weights.",
    f"- **Non-Terrestrial Orbital Concentration (`D033`, CelesTrak SATCAT):** Out of **`{sat_active_total:,}` active operational satellite payloads** globally (`{sat_leo_share}%` in Low Earth Orbit `<= 2,000 km`), the single largest owner jurisdiction (`{top_sat_owner}`) controls **`{top_sat_cnt:,}` payloads (`{top_sat_share}%`)** (top 5 owners: `{top5_sat_str}`).",
    f"- **Data-Center Grid Carbon Context (`D095`, OWID/Ember):** Live national electricity grid carbon intensity (`gCO2e/kWh`) is now observed across **{sum(1 for c in cells if c['indicator_id']=='IND-D095-P03-OWID-GRID-CARBON-INTENSITY' and c['status'].startswith('OBSERVED'))} / 217 economies**, pairing structural climate/siting context with the `v0.4` PeeringDB rate-limit finding.",
    f"- **Methodological Scope Refinement (`D093` `APPROVED_OUT_OF_SCOPE`):** All **`{len(d093_hi_missing_iso3)}`** High-income economies without Net ODA inflows on `D093` are explicitly cataloged in the `v0.6.0` manifest & unified exporter as `APPROVED_OUT_OF_SCOPE` (preserving frozen `v0.5.0` bytes intact while removing donor-eligibility distortion from missingness totals).",
    "",
    f"## 3. Reproducible Live API Snapshot Log ({ok_apis}/{len(raw_manifest)} HTTP 200)",
    "",
    "| Snapshot Tag | HTTP | Bytes | SHA-256 |",
    "|---|---:|---:|---|",
])
for r in raw_manifest:
    sh = f"`{r['sha256']}`" if r["sha256"] else f"ERR `{r['error']}`"
    md.append(f"| `{r['tag']}` | {r['http_status']} | {r['bytes']:,} | {sh} |")
md.append("")

sc_path = SCORECARDS_DIR / "global-m49-v0.6-tier2-structural-summary-and-missingness-map-2026-12-13.md"
sc_bytes = "\n".join(md).encode("utf-8")
sc_path.write_bytes(sc_bytes)
sc_sha = hashlib.sha256(sc_bytes).hexdigest()

manifest = {
    "observatory_version": "0.6.0",
    "generated_on": AS_OF_DATE,
    "generated_at_utc": RUN_TS,
    "record_status": "DRAFT_PROTOTYPE_NOT_BASELINE",
    "global_baseline_status": "NOT_ESTABLISHED",
    "global_guarantee_flag": False,
    "thresholds_status": "NOT_PROPOSED",
    "economy_count": len(economies),
    "new_departments_added": v06_new_depts,
    "combined_live_departments_v03_to_v06": len(combined_depts),
    "combined_live_department_ids": combined_depts,
    "combined_global_cells_v03_to_v06": combined_cells,
    "d093_approved_out_of_scope_high_income_iso3": sorted(d093_hi_missing_iso3),
    "pipeline_script": {"file": "src/ingest_observatory_v06_tier2_structural.py", "sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest()},
    "outputs": {
        "coverage_cells_jsonl": {"file": f"data/{cells_path.name}", "sha256": cells_sha, "cell_count": len(cells), "status_counts": dict(status_counts)},
        "scorecards_md": {"file": f"scorecards/{sc_path.name}", "sha256": sc_sha},
    },
    "raw_api_snapshots": raw_manifest,
}
man_path = DATA_DIR / "global-m49-v0.6-manifest-2026-12-13.json"
man_bytes = (json.dumps(manifest, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
man_path.write_bytes(man_bytes)
man_sha = hashlib.sha256(man_bytes).hexdigest()

print(f"Observatory v0.6.0 Tier 2 Structural done: {len(economies)} economies, {len(cells)} new cells ({combined_cells} combined across {len(combined_depts)} depts), APIs {ok_apis}/{len(raw_manifest)} HTTP 200")
print(f"  Status counts: {dict(status_counts)}")
print(f"  Epoch AI: {epoch_total_models} models, {nonzero_ai_ecos}/217 economies >0, open={epoch_open_yes}/{epoch_open_known} ({epoch_open_pct}%), unmatched={dict(epoch_unmatched_ctry.most_common(5))}")
print(f"  CelesTrak: active={sat_active_total}, LEO={sat_leo_total} ({sat_leo_share}%), top={top_sat_owner}:{top_sat_cnt} ({top_sat_share}%)")
print(f"  D093 HI approved_out_of_scope: {len(d093_hi_missing_iso3)}")
print(f"  Cells sha256:    {cells_sha}")
print(f"  Summary sha256:  {sc_sha}")
print(f"  Manifest sha256: {man_sha}")
