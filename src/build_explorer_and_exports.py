"""
Build Unified v0.6.0 CSV Exports and Self-Contained 5-Tab Offline Interactive HTML Explorer
for the Global Digital Sovereignty Observatory (v0.6.0 — 9,582 cells, 42 live depts, 217 economies).

Strictly enforces program guardrails:
- Zero cross-track composite averages or country rankings.
- Missing/unframed/not-comparable/out-of-scope cells stay null (never 0 or PASS).
- Applies v0.6.0 methodological scope refinement on the unified view: reclassifies the 77 High-income
  non-ODA-eligible economies on D093 as APPROVED_OUT_OF_SCOPE (preserving frozen v0.5.0 JSONL bytes).
- Embeds the full 100-Department Observability Matrix (D001-D100) as Tab 5.
- Zero external CDN dependencies (100% offline single-file HTML).
"""

import argparse
import csv
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

parser = argparse.ArgumentParser(description="Build deterministic unified v0.6.0 CSV exports and WCAG 2.2 AA 5-tab offline HTML explorer.")
parser.add_argument("--out-dir", type=Path, default=None, help="Optional output root directory (defaults to repository root) for isolated reproducibility verification.")
args = parser.parse_args()

REPO_ROOT = Path(__file__).resolve().parent.parent
OUT_ROOT = args.out_dir.resolve() if args.out_dir else REPO_ROOT
DATA_DIR = REPO_ROOT / "data"
EXPORTS_DIR = OUT_ROOT / "exports"
EXPLORER_DIR = OUT_ROOT / "explorer"
EXPORTS_DIR.mkdir(parents=True, exist_ok=True)
EXPLORER_DIR.mkdir(parents=True, exist_ok=True)

CELL_FILES = [
    ("v0.3.0", DATA_DIR / "global-m49-v0.3-coverage-cells-2026-12-13.jsonl"),
    ("v0.4.0", DATA_DIR / "global-m49-v0.4-expanded-cells-2026-12-13.jsonl"),
    ("v0.5.0", DATA_DIR / "global-m49-v0.5-complete-tier1-cells-2026-12-13.jsonl"),
    ("v0.6.0", DATA_DIR / "global-m49-v0.6-tier2-structural-cells-2026-12-13.jsonl"),
]

MATRIX_PATH = DATA_DIR / "100-department-open-data-observability-matrix-v1.0.0-2026-12-13.jsonl"
V06_MAN = json.loads((DATA_DIR / "global-m49-v0.6-manifest-2026-12-13.json").read_text(encoding="utf-8"))
D093_OOS_SET = set(V06_MAN.get("d093_approved_out_of_scope_high_income_iso3", []))

# Load 217 economies metadata from archived wb_countries.json
wb_raw = json.loads((DATA_DIR / "raw_api_snapshots_v03" / "wb_countries.json").read_text(encoding="utf-8"))[1]
eco_meta = {}
for c in wb_raw:
    reg = (c.get("region") or {}).get("id")
    if reg and reg != "NA":
        eco_meta[c["id"]] = {
            "iso3": c["id"],
            "name": (c["name"] or "").strip(),
            "region": ((c.get("region") or {}).get("value") or "Unknown").strip(),
            "income": ((c.get("incomeLevel") or {}).get("value") or "Unknown").strip(),
        }

# Load all unified global cells (v0.3 + v0.4 + v0.5 + v0.6)
all_cells = []
for ver, path in CELL_FILES:
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            obj = json.loads(line)
            obj["_release"] = ver
            # Apply v0.6.0 methodological scope refinement on unified export/explorer view without altering frozen v0.5 JSONL
            if obj["indicator_id"] == "IND-D093-P01-WDI-NET-ODA-USD" and obj["geography_iso3"] in D093_OOS_SET:
                obj["status"] = "APPROVED_OUT_OF_SCOPE"
                obj["value"] = None
                obj["status_reason"] = (
                    "High-income economy not eligible for OECD DAC Official Development Assistance inflows "
                    "(reclassified from NOT_COLLECTED to APPROVED_OUT_OF_SCOPE in v0.6.0 unified export to separate structural non-applicability from missingness)."
                )
            # Align D052 track label in unified view to match authoritative 100-department matrix (Bridge)
            if obj["department_id"] == "D052" and obj["track"] != "Bridge":
                obj["track"] = "Bridge"
            all_cells.append(obj)

live_depts = sorted({c["department_id"] for c in all_cells})
live_dept_set = set(live_depts)

# Load 100-Department Observability Matrix
dept_matrix = []
for line in MATRIX_PATH.read_text(encoding="utf-8").splitlines():
    if line.strip():
        m = json.loads(line)
        dept_matrix.append({
            "id": m["department_id"],
            "name": m["department"],
            "track": m["track"],
            "tier": m["observability_tier"],
            "live": m["department_id"] in live_dept_set,
            "v": m["verified_sources"],
            "e": m["errata_mapped"],
            "nv": m["not_verified_sources"],
            "gate": m["irreducible_human_or_partner_gate"],
        })

# 1. Write unified flat CSV of all 9,582 cells
all_csv_path = EXPORTS_DIR / "global-m49-unified-v0.6-all-cells-2026-12-13.csv"
CSV_COLS = [
    "release", "cell_id", "department_id", "department", "track", "indicator_id",
    "ohchr_tier", "geography_m49", "geography_iso3", "geography_name",
    "observation_period", "unit", "value", "status", "status_reason",
    "source_custodian", "raw_snapshot_sha256", "threshold_status", "record_status",
]
with all_csv_path.open("w", newline="", encoding="utf-8") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(CSV_COLS)
    for c in all_cells:
        sh = c["raw_snapshot_sha256"]
        sh_str = ",".join(sh) if isinstance(sh, list) else (sh or "")
        w.writerow([
            c["_release"], c["cell_id"], c["department_id"], c["department"], c["track"],
            c["indicator_id"], c["ohchr_tier"], c["geography_m49"], c["geography_iso3"],
            c["geography_name"], c["observation_period"], c["unit"],
            "" if c["value"] is None else c["value"],
            c["status"], c["status_reason"], c["source_custodian"],
            sh_str, c["threshold_status"], c["record_status"],
        ])

# 2. Write per-economy coverage summary CSV (strictly separated by track, zero composite score!)
eco_track_counts = defaultdict(lambda: defaultdict(Counter))
for c in all_cells:
    iso3 = c["geography_iso3"]
    if iso3 == "GLB":
        continue
    tr = c["track"]
    if c["status"].startswith("OBSERVED"):
        st = "OBSERVED"
    elif c["status"] == "APPROVED_OUT_OF_SCOPE":
        st = "OUT_OF_SCOPE"
    else:
        st = "MISSING_OR_UNFRAMED"
    eco_track_counts[iso3][tr][st] += 1

eco_csv_path = EXPORTS_DIR / "global-m49-unified-v0.6-coverage-by-economy-2026-12-13.csv"
with eco_csv_path.open("w", newline="", encoding="utf-8") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow([
        "geography_iso3", "geography_name", "region", "income_group",
        "individual_observed", "individual_missing",
        "infrastructure_observed", "infrastructure_missing",
        "bridge_observed", "bridge_missing", "bridge_approved_out_of_scope",
        "release_status", "composite_score_policy",
    ])
    for iso3 in sorted(eco_meta.keys()):
        m = eco_meta[iso3]
        tc = eco_track_counts[iso3]
        w.writerow([
            iso3, m["name"], m["region"], m["income"],
            tc["Individual"]["OBSERVED"], tc["Individual"]["MISSING_OR_UNFRAMED"],
            tc["Infrastructure"]["OBSERVED"], tc["Infrastructure"]["MISSING_OR_UNFRAMED"],
            tc["Bridge"]["OBSERVED"], tc["Bridge"]["MISSING_OR_UNFRAMED"], tc["Bridge"]["OUT_OF_SCOPE"],
            "INSUFFICIENT COVERAGE / NOT ASSESSED",
            "PROHIBITED_NON_COMPENSATORY",
        ])

# 3. Build compact embedded dataset for 5-tab offline interactive HTML explorer
ind_summary = {}
for c in all_cells:
    iid = c["indicator_id"]
    if iid not in ind_summary:
        ind_summary[iid] = {
            "id": iid, "dept": c["department_id"], "dept_name": c["department"],
            "track": c["track"], "tier": c["ohchr_tier"], "release": c["_release"],
            "unit": c["unit"], "custodian": c["source_custodian"],
            "is_global": (c["geography_iso3"] == "GLB"),
            "obs": 0, "oos": 0, "tot": 0, "statuses": Counter(),
        }
    s = ind_summary[iid]
    s["tot"] += 1
    s["statuses"][c["status"]] += 1
    if c["status"].startswith("OBSERVED"):
        s["obs"] += 1
    elif c["status"] == "APPROVED_OUT_OF_SCOPE":
        s["oos"] += 1

indicators_list = []
for s in sorted(ind_summary.values(), key=lambda x: (x["dept"], x["id"])):
    s["statuses"] = dict(s["statuses"])
    indicators_list.append(s)

eco_cells = defaultdict(list)
global_cells = []
for c in all_cells:
    rec = {
        "d": c["department_id"], "dn": c["department"], "t": c["track"],
        "i": c["indicator_id"], "p": c["observation_period"], "u": c["unit"],
        "v": c["value"], "s": c["status"], "r": c["status_reason"],
        "c": c["source_custodian"], "rel": c["_release"],
        "sub": c.get("subnational_or_service_unit"),
    }
    if c["geography_iso3"] == "GLB":
        rec["g"] = c["geography_name"]
        global_cells.append(rec)
    else:
        eco_cells[c["geography_iso3"]].append(rec)

economies_list = []
for iso3 in sorted(eco_meta.keys()):
    m = eco_meta[iso3]
    tc = eco_track_counts[iso3]
    economies_list.append({
        "iso3": iso3, "name": m["name"], "region": m["region"], "income": m["income"],
        "ind_o": tc["Individual"]["OBSERVED"], "ind_m": tc["Individual"]["MISSING_OR_UNFRAMED"],
        "inf_o": tc["Infrastructure"]["OBSERVED"], "inf_m": tc["Infrastructure"]["MISSING_OR_UNFRAMED"],
        "bri_o": tc["Bridge"]["OBSERVED"], "bri_m": tc["Bridge"]["MISSING_OR_UNFRAMED"], "bri_oos": tc["Bridge"]["OUT_OF_SCOPE"],
    })

status_totals = Counter(c["status"] for c in all_cells)

payload = {
    "meta": {
        "version": "0.6.0",
        "generated_on": "2026-12-13",
        "total_cells": len(all_cells),
        "economies_count": len(economies_list),
        "live_departments_count": len(live_depts),
        "live_departments": live_depts,
        "tier1_completion": "26 / 26 (100%)",
        "tier2_completion": f"{sum(1 for d in dept_matrix if d['tier']=='TIER_2_STRUCTURAL_OR_BULK_PORTAL' and d['live'])} / 28",
        "tier3_partner_gated": sum(1 for d in dept_matrix if d["tier"] == "TIER_3_PARTNER_FIELD_OR_AUDIT_ONLY"),
        "status_totals": dict(status_totals),
    },
    "economies": economies_list,
    "indicators": indicators_list,
    "global_cells": global_cells,
    "eco_cells": dict(eco_cells),
    "dept_matrix": dept_matrix,
}
payload_json = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")

html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Global Digital Sovereignty Observatory v0.7.3 — Accessible Offline Explorer</title>
<style>
  :root {{
    --bg: #0f172a; --panel: #1e293b; --panel2: #263449; --border: #475569;
    --text: #f1f5f9; --muted: #cbd5e1; --accent: #38bdf8; --focus: #facc15;
    --ind: #a78bfa; --inf: #34d399; --bri: #fbbf24;
  }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; font-family: system-ui, -apple-system, Segoe UI, Roboto, sans-serif; background: var(--bg); color: var(--text); line-height: 1.5; }}
  .skip-link {{ position: absolute; left: -9999px; top: 8px; background: var(--focus); color: #0f172a; padding: 10px 16px; border-radius: 6px; font-weight: 700; z-index: 1000; text-decoration: none; }}
  .skip-link:focus {{ left: 12px; }}
  .sr-only {{ position: absolute; width: 1px; height: 1px; padding: 0; margin: -1px; overflow: hidden; clip: rect(0, 0, 0, 0); white-space: nowrap; border: 0; }}
  a {{ color: #7dd3fc; }}
  a:hover {{ color: #bae6fd; }}
  :focus-visible {{ outline: 3px solid var(--focus); outline-offset: 2px; }}
  header {{ background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%); border-bottom: 1px solid var(--border); padding: 18px 24px; }}
  h1 {{ margin: 0 0 6px; font-size: 1.35rem; }}
  .header-links {{ display: flex; gap: 14px; flex-wrap: wrap; margin-top: 8px; font-size: 0.88rem; }}
  .header-links a {{ display: inline-block; padding: 4px 10px; border: 1px solid var(--border); border-radius: 6px; background: var(--panel); text-decoration: none; font-weight: 600; }}
  .guardrail {{ background: #450a0a; border: 1px solid #f87171; color: #fee2e2; padding: 10px 14px; border-radius: 6px; font-size: 0.88rem; margin-top: 10px; }}
  .kpis {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(165px, 1fr)); gap: 10px; margin-top: 14px; }}
  .kpi {{ background: var(--panel); border: 1px solid var(--border); border-radius: 8px; padding: 10px 14px; }}
  .kpi .lbl {{ font-size: 0.74rem; color: var(--muted); text-transform: uppercase; letter-spacing: 0.04em; }}
  .kpi .val {{ font-size: 1.18rem; font-weight: 700; margin-top: 2px; color: var(--accent); }}
  nav.tablist {{ display: flex; gap: 8px; padding: 12px 24px; background: var(--panel); border-bottom: 1px solid var(--border); flex-wrap: wrap; }}
  nav.tablist button {{ background: transparent; color: var(--text); border: 1px solid var(--border); padding: 10px 14px; min-height: 40px; border-radius: 6px; cursor: pointer; font-weight: 600; font-size: 0.9rem; }}
  nav.tablist button[aria-selected="true"] {{ background: var(--accent); color: #0f172a; border-color: var(--accent); }}
  main {{ padding: 20px 24px; max-width: 1440px; margin: 0 auto; }}
  .tab {{ display: none; }}
  .tab.active {{ display: block; }}
  .controls {{ display: flex; gap: 10px; flex-wrap: wrap; margin-bottom: 14px; align-items: center; }}
  .controls label {{ font-size: 0.86rem; font-weight: 600; color: var(--muted); }}
  input, select {{ background: var(--panel); color: var(--text); border: 1px solid var(--border); padding: 8px 12px; min-height: 40px; border-radius: 6px; font-size: 0.9rem; }}
  .live-status {{ font-size: 0.86rem; color: var(--muted); margin-bottom: 10px; }}
  .tracks {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(340px, 1fr)); gap: 16px; }}
  .track-card {{ background: var(--panel); border: 1px solid var(--border); border-radius: 10px; padding: 14px; }}
  .track-card h2 {{ margin: 0 0 10px; font-size: 1.02rem; display: flex; justify-content: space-between; align-items: center; }}
  .t-Individual {{ border-top: 4px solid var(--ind); }}
  .t-Infrastructure {{ border-top: 4px solid var(--inf); }}
  .t-Bridge {{ border-top: 4px solid var(--bri); }}
  .cell-row {{ background: var(--panel2); border-radius: 6px; padding: 8px 10px; margin-bottom: 8px; font-size: 0.86rem; }}
  .cell-top {{ display: flex; justify-content: space-between; gap: 8px; font-weight: 600; }}
  .cell-val {{ font-family: ui-monospace, Consolas, monospace; color: #7dd3fc; }}
  .cell-meta {{ font-size: 0.79rem; color: var(--muted); margin-top: 3px; }}
  .badge {{ display: inline-block; padding: 2px 6px; border-radius: 4px; font-size: 0.72rem; font-weight: 700; }}
  .b-OBSERVED_COMPARABLE {{ background: #14532d; color: #bbf7d0; }}
  .b-OBSERVED_LIMITED {{ background: #78350f; color: #fef08a; }}
  .b-NOT_COLLECTED, .b-FRAME_NOT_DEFINED {{ background: #7f1d1d; color: #fee2e2; }}
  .b-NOT_COMPARABLE, .b-APPROVED_OUT_OF_SCOPE {{ background: #334155; color: #f1f5f9; }}
  .b-TIER_1_OPEN_API_READY {{ background: #14532d; color: #bbf7d0; }}
  .b-TIER_2_STRUCTURAL_OR_BULK_PORTAL {{ background: #1e3a8a; color: #dbeafe; }}
  .b-TIER_3_PARTNER_FIELD_OR_AUDIT_ONLY {{ background: #7f1d1d; color: #fee2e2; }}
  .table-wrap {{ width: 100%; overflow-x: auto; border-radius: 8px; border: 1px solid var(--border); }}
  table {{ width: 100%; border-collapse: collapse; background: var(--panel); font-size: 0.85rem; }}
  th, td {{ text-align: left; padding: 8px 10px; border-bottom: 1px solid var(--border); vertical-align: top; }}
  th {{ background: #0f172a; color: var(--text); font-size: 0.76rem; text-transform: uppercase; position: sticky; top: 0; }}
  tr:hover td {{ background: var(--panel2); }}
  .link-btn {{ background: transparent; border: none; padding: 4px 2px; min-height: 32px; color: #7dd3fc; text-decoration: underline; cursor: pointer; font: inherit; font-weight: 600; text-align: left; }}
  .link-btn:hover {{ color: #bae6fd; }}
  .bar-bg {{ width: 90px; height: 8px; background: #0f172a; border-radius: 4px; overflow: hidden; display: inline-block; vertical-align: middle; margin-right: 6px; }}
  .bar-fg {{ height: 100%; background: var(--accent); }}
  footer {{ padding: 18px 24px; border-top: 1px solid var(--border); color: var(--muted); font-size: 0.82rem; text-align: center; margin-top: 28px; }}
</style>
</head>
<body>
<a class="skip-link" href="#main-content">Skip to main content</a>
<header>
  <h1>Global Digital Sovereignty Observatory &amp; Frame Standard (<code>v0.7.3</code>)</h1>
  <div style="font-size:0.88rem;color:var(--muted);">
    Accountable Program Owner: Andrew Wolf &middot; Self-Contained Offline Explorer (Zero External Network Requests / Zero CDNs) &middot; WCAG 2.2 AA Hardened
  </div>
  <div class="header-links" role="navigation" aria-label="Project and consultation links">
    <a href="https://github.com/raf-andrew/digital-sovereignty-observatory/issues/1">30-Day Public RFC Consultation (Issue #1)</a>
    <a href="https://github.com/raf-andrew/digital-sovereignty-observatory">GitHub Repository (Apache-2.0 / CC-BY-4.0)</a>
    <a href="https://github.com/raf-andrew/digital-sovereignty-observatory/blob/main/paper/global-missingness-map-of-digital-sovereignty-working-paper-v0.6.0-2026-12-13.md">Flagship Working Paper</a>
    <a href="https://github.com/raf-andrew/digital-sovereignty-observatory/blob/main/governance/d099-independent-assurance-charter-v0.1.0.md">D099 Assurance Charter</a>
  </div>
  <div class="guardrail" role="note" aria-label="Governance guardrail notice">
    <strong>GOVERNANCE GUARDRAIL:</strong> Record Status: <code>DRAFT_PROTOTYPE_NOT_BASELINE</code> &middot; Global Baseline: <code>NOT_ESTABLISHED</code> &middot; Global Guarantee: <code>false</code> &middot; Thresholds: <code>NOT_PROPOSED</code> &middot; <strong>Non-Compensatory Rule:</strong> Individual, Infrastructure, and Bridge tracks are strictly separated with <strong>NO cross-track composite average</strong>. Missing, unframed, and out-of-scope cells remain <code>null</code>.
  </div>
  <div class="kpis" id="kpis" aria-label="Observatory summary statistics"></div>
</header>
<nav class="tablist" role="tablist" aria-label="Observatory Views">
  <button type="button" role="tab" id="tabbtn-country" aria-selected="true" aria-controls="tab-country" tabindex="0" onclick="showTab('country')">1. Country Inspector (217)</button>
  <button type="button" role="tab" id="tabbtn-matrix" aria-selected="false" aria-controls="tab-matrix" tabindex="-1" onclick="showTab('matrix')">2. Indicators &amp; Missingness</button>
  <button type="button" role="tab" id="tabbtn-economies" aria-selected="false" aria-controls="tab-economies" tabindex="-1" onclick="showTab('economies')">3. 217-Economy Table</button>
  <button type="button" role="tab" id="tabbtn-global" aria-selected="false" aria-controls="tab-global" tabindex="-1" onclick="showTab('global')">4. Global Registries &amp; OSS</button>
  <button type="button" role="tab" id="tabbtn-depts100" aria-selected="false" aria-controls="tab-depts100" tabindex="-1" onclick="showTab('depts100')">5. 100-Department Matrix</button>
</nav>
<main id="main-content" tabindex="-1">
  <section id="tab-country" class="tab active" role="tabpanel" aria-labelledby="tabbtn-country">
    <div class="controls">
      <label for="ecoSearch">Search Economy:</label>
      <input id="ecoSearch" type="text" placeholder="Name or ISO3 (e.g. USA, DEU, KOR, CHN)..." oninput="filterEcoSelect()">
      <label for="ecoSelect">Select Economy:</label>
      <select id="ecoSelect" onchange="renderCountry(this.value, true)"></select>
    </div>
    <div id="ecoHeaderInfo" class="live-status" aria-live="polite"></div>
    <div class="tracks" id="countryTracks"></div>
  </section>

  <section id="tab-matrix" class="tab" role="tabpanel" aria-labelledby="tabbtn-matrix" hidden>
    <div class="controls">
      <label for="indTrackFilter">Track:</label>
      <select id="indTrackFilter" onchange="renderIndicators()">
        <option value="ALL">All Tracks</option>
        <option value="Individual">Individual</option>
        <option value="Infrastructure">Infrastructure</option>
        <option value="Bridge">Bridge</option>
      </select>
      <label for="indSearch">Filter Indicators:</label>
      <input id="indSearch" type="text" placeholder="Filter by dept or indicator..." oninput="renderIndicators()">
    </div>
    <div id="indStatus" class="live-status" aria-live="polite"></div>
    <div class="table-wrap" tabindex="0" role="region" aria-label="Indicators and missingness table">
      <table>
        <caption class="sr-only">Global Observatory indicators, custodians, and coverage rates across 217 UN M49 economies</caption>
        <thead><tr><th scope="col">Dept</th><th scope="col">Track</th><th scope="col">Release</th><th scope="col">Indicator ID</th><th scope="col">Custodian</th><th scope="col">Observed / Eligible</th><th scope="col">Coverage</th></tr></thead>
        <tbody id="indBody"></tbody>
      </table>
    </div>
  </section>

  <section id="tab-economies" class="tab" role="tabpanel" aria-labelledby="tabbtn-economies" hidden>
    <div class="controls">
      <label for="tblSearch">Filter Economy:</label>
      <input id="tblSearch" type="text" placeholder="Economy name, ISO3, or region..." oninput="renderEconomyTable()">
      <label for="regFilter">Region:</label>
      <select id="regFilter" onchange="renderEconomyTable()"><option value="ALL">All Regions</option></select>
    </div>
    <div id="ecoTableStatus" class="live-status" aria-live="polite"></div>
    <div class="table-wrap" tabindex="0" role="region" aria-label="217-economy coverage summary table">
      <table>
        <caption class="sr-only">Non-compensatory per-track observation and missingness counts across all 217 UN M49 economies</caption>
        <thead><tr><th scope="col">ISO3</th><th scope="col">Economy</th><th scope="col">Region</th><th scope="col">Income Group</th><th scope="col">Individual (Obs/Mis)</th><th scope="col">Infrastructure (Obs/Mis)</th><th scope="col">Bridge (Obs/Mis/OOS)</th><th scope="col">Release Status</th></tr></thead>
        <tbody id="ecoTableBody"></tbody>
      </table>
    </div>
  </section>

  <section id="tab-global" class="tab" role="tabpanel" aria-labelledby="tabbtn-global" hidden>
    <p class="live-status">Transnational registries, satellite orbital catalogs, submarine cable systems, AI model &amp; incident registries, DPGA Digital Public Goods, and OpenSSF / Debian software supply-chain telemetry.</p>
    <div id="globalGrid" class="tracks"></div>
  </section>

  <section id="tab-depts100" class="tab" role="tabpanel" aria-labelledby="tabbtn-depts100" hidden>
    <div class="controls">
      <label for="d100Track">Track:</label>
      <select id="d100Track" onchange="renderDepts100()">
        <option value="ALL">All Tracks (100)</option>
        <option value="Individual">Individual (20)</option>
        <option value="Infrastructure">Infrastructure (10)</option>
        <option value="Bridge">Bridge (70)</option>
      </select>
      <label for="d100Tier">Tier:</label>
      <select id="d100Tier" onchange="renderDepts100()">
        <option value="ALL">All Observability Tiers</option>
        <option value="TIER_1_OPEN_API_READY">Tier 1 Open-API Ready (26)</option>
        <option value="TIER_2_STRUCTURAL_OR_BULK_PORTAL">Tier 2 Structural / Bulk Portal (28)</option>
        <option value="TIER_3_PARTNER_FIELD_OR_AUDIT_ONLY">Tier 3 Partner / Field Audit Only (46)</option>
      </select>
      <label for="d100Live">Status:</label>
      <select id="d100Live" onchange="renderDepts100()">
        <option value="ALL">All Statuses</option>
        <option value="LIVE">Live in Observatory (42)</option>
        <option value="OPEN">Not Yet Live (58)</option>
      </select>
      <label for="d100Search">Search:</label>
      <input id="d100Search" type="text" placeholder="Search department or human gate..." oninput="renderDepts100()">
    </div>
    <div id="d100Status" class="live-status" aria-live="polite"></div>
    <div class="table-wrap" tabindex="0" role="region" aria-label="100-department observability matrix">
      <table>
        <caption class="sr-only">Complete 100-department observability classification and irreducible human or partner gates</caption>
        <thead><tr><th scope="col">Dept</th><th scope="col">Track</th><th scope="col">Department</th><th scope="col">Observability Tier</th><th scope="col">Live</th><th scope="col">C3 Sources (V/E/NV)</th><th scope="col">Irreducible Human / Partner Gate</th></tr></thead>
        <tbody id="d100Body"></tbody>
      </table>
    </div>
  </section>
</main>
<footer>
  Global Digital Sovereignty Observatory &amp; Frame Standard &middot; Code &amp; Schema: Apache-2.0 &middot; Docs &amp; Derived Metadata: CC-BY-4.0 &middot; Non-Compensatory: No Cross-Track Composite Average.
</footer>
<script>
const DATA = {payload_json};
const TAB_IDS = ["country", "matrix", "economies", "global", "depts100"];

function esc(s) {{
  if (s === null || s === undefined) return "";
  return String(s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;");
}}

function showTab(id, updateHash) {{
  if (!TAB_IDS.includes(id)) return;
  TAB_IDS.forEach(tid => {{
    const panel = document.getElementById("tab-" + tid);
    const btn = document.getElementById("tabbtn-" + tid);
    const active = (tid === id);
    panel.classList.toggle("active", active);
    panel.hidden = !active;
    btn.setAttribute("aria-selected", active ? "true" : "false");
    btn.tabIndex = active ? 0 : -1;
  }});
  if (updateHash !== false) {{
    if (id === "country") {{
      const cur = document.getElementById("ecoSelect").value;
      if (cur) history.replaceState(null, "", "#country=" + cur);
    }} else {{
      history.replaceState(null, "", "#tab=" + id);
    }}
  }}
}}

// WAI-ARIA keyboard arrow/Home/End navigation across tabs
document.querySelector('nav[role="tablist"]').addEventListener("keydown", function(e) {{
  const tabs = Array.from(this.querySelectorAll('[role="tab"]'));
  const idx = tabs.indexOf(document.activeElement);
  if (idx < 0) return;
  let next = idx;
  if (e.key === "ArrowRight") next = (idx + 1) % tabs.length;
  else if (e.key === "ArrowLeft") next = (idx - 1 + tabs.length) % tabs.length;
  else if (e.key === "Home") next = 0;
  else if (e.key === "End") next = tabs.length - 1;
  else return;
  e.preventDefault();
  const targetId = TAB_IDS[next];
  showTab(targetId);
  tabs[next].focus();
}});

function initKPIs() {{
  const m = DATA.meta;
  const obs = (m.status_totals.OBSERVED_COMPARABLE || 0) + (m.status_totals.OBSERVED_LIMITED || 0);
  const oos = m.status_totals.APPROVED_OUT_OF_SCOPE || 0;
  const mis = m.total_cells - obs - oos;
  const items = [
    ["Economies (UN M49)", m.economies_count],
    ["Combined Global Cells", m.total_cells.toLocaleString()],
    ["Live Departments", m.live_departments_count + " / 100 (T1: " + m.tier1_completion + ")"],
    ["Observed Cells", obs.toLocaleString() + " (" + (obs/m.total_cells*100).toFixed(1) + "%)"],
    ["Missing / Out-of-Scope", mis.toLocaleString() + " mis / " + oos + " OOS"],
    ["Composite Score", "PROHIBITED"]
  ];
  document.getElementById("kpis").innerHTML = items.map(([l,v]) =>
    `<div class="kpi"><div class="lbl">${{esc(l)}}</div><div class="val">${{esc(v)}}</div></div>`
  ).join("");
}}

function filterEcoSelect() {{
  const q = document.getElementById("ecoSearch").value.trim().toLowerCase();
  const sel = document.getElementById("ecoSelect");
  const cur = sel.value;
  const filtered = DATA.economies.filter(e => e.iso3.toLowerCase().includes(q) || e.name.toLowerCase().includes(q));
  sel.innerHTML = filtered.map(e => `<option value="${{e.iso3}}">${{esc(e.name)}} (${{e.iso3}})</option>`).join("");
  if (filtered.some(e => e.iso3 === cur)) sel.value = cur;
  if (sel.value) renderCountry(sel.value, false);
  else document.getElementById("ecoHeaderInfo").textContent = "No matching economies found.";
}}

function inspectEconomy(iso3) {{
  document.getElementById("ecoSearch").value = "";
  filterEcoSelect();
  document.getElementById("ecoSelect").value = iso3;
  renderCountry(iso3, true);
  showTab("country", true);
  document.getElementById("ecoSelect").focus();
}}

function renderCountry(iso3, updateHash) {{
  const eco = DATA.economies.find(e => e.iso3 === iso3);
  if (!eco) return;
  if (updateHash) history.replaceState(null, "", "#country=" + iso3);
  document.getElementById("ecoHeaderInfo").textContent = `${{eco.name}} (${{eco.iso3}}) · ${{eco.region}} · ${{eco.income}} · Release Status: INSUFFICIENT COVERAGE / NOT ASSESSED`;
  const cells = DATA.eco_cells[iso3] || [];
  const tracks = ["Individual", "Infrastructure", "Bridge"];
  document.getElementById("countryTracks").innerHTML = tracks.map(tr => {{
    const tc = cells.filter(c => c.t === tr).sort((a,b) => a.d.localeCompare(b.d) || a.i.localeCompare(b.i));
    const obs = tc.filter(c => c.s.startsWith("OBSERVED")).length;
    const rows = tc.map(c => `
      <div class="cell-row">
        <div class="cell-top">
          <span><code>${{esc(c.d)}}</code> ${{esc(c.dn)}}</span>
          <span class="cell-val">${{c.v === null ? "null" : esc(c.v)}}</span>
        </div>
        <div class="cell-meta">
          <span class="badge b-${{esc(c.s)}}">${{esc(c.s)}}</span>
          <span>${{esc(c.i)}} &middot; ${{esc(c.p)}} &middot; ${{esc(c.u)}} &middot; ${{esc(c.rel)}}</span>
        </div>
        <div class="cell-meta">${{esc(c.r)}}</div>
      </div>`).join("");
    return `<div class="track-card t-${{tr}}"><h2><span>${{tr}} Track</span><span style="font-size:0.82rem;color:var(--muted);">${{obs}}/${{tc.length}} observed</span></h2>${{rows}}</div>`;
  }}).join("");
}}

function renderIndicators() {{
  const tf = document.getElementById("indTrackFilter").value;
  const q = document.getElementById("indSearch").value.trim().toLowerCase();
  const rows = DATA.indicators.filter(i =>
    (tf === "ALL" || i.track === tf) &&
    (!q || i.dept.toLowerCase().includes(q) || i.dept_name.toLowerCase().includes(q) || i.id.toLowerCase().includes(q))
  );
  document.getElementById("indStatus").textContent = `Showing ${{rows.length}} of ${{DATA.indicators.length}} global indicators.`;
  document.getElementById("indBody").innerHTML = rows.map(i => {{
    const elig = i.tot - (i.oos || 0);
    const pct = elig ? (i.obs / elig * 100) : 0;
    const oosNote = i.oos ? ` (+${{i.oos}} OOS)` : "";
    return `<tr>
      <td><code>${{esc(i.dept)}}</code></td>
      <td>${{esc(i.track)}}</td>
      <td><code>${{esc(i.release)}}</code></td>
      <td><code>${{esc(i.id)}}</code><div style="font-size:0.78rem;color:var(--muted);">${{esc(i.dept_name)}}</div></td>
      <td>${{esc(i.custodian)}}</td>
      <td>${{i.obs}} / ${{elig}}${{oosNote}}</td>
      <td><span class="bar-bg" aria-hidden="true"><span class="bar-fg" style="width:${{pct.toFixed(1)}}%"></span></span>${{pct.toFixed(1)}}%</td>
    </tr>`;
  }}).join("");
}}

function renderEconomyTable() {{
  const q = document.getElementById("tblSearch").value.trim().toLowerCase();
  const rf = document.getElementById("regFilter").value;
  const rows = DATA.economies.filter(e =>
    (rf === "ALL" || e.region === rf) &&
    (!q || e.iso3.toLowerCase().includes(q) || e.name.toLowerCase().includes(q) || e.region.toLowerCase().includes(q))
  );
  document.getElementById("ecoTableStatus").textContent = `Showing ${{rows.length}} of ${{DATA.economies.length}} UN M49 economies. Activate any economy button to inspect its three tracks.`;
  document.getElementById("ecoTableBody").innerHTML = rows.map(e => `<tr>
    <td><button type="button" class="link-btn" onclick="inspectEconomy('${{e.iso3}}')" aria-label="Inspect ${{esc(e.name)}} (${{e.iso3}})">${{e.iso3}}</button></td>
    <td><button type="button" class="link-btn" onclick="inspectEconomy('${{e.iso3}}')">${{esc(e.name)}}</button></td>
    <td>${{esc(e.region)}}</td>
    <td>${{esc(e.income)}}</td>
    <td>${{e.ind_o}} / ${{e.ind_m}}</td>
    <td>${{e.inf_o}} / ${{e.inf_m}}</td>
    <td>${{e.bri_o}} / ${{e.bri_m}} / ${{e.bri_oos}}</td>
    <td><code>INSUFFICIENT COVERAGE</code></td>
  </tr>`).join("");
}}

function renderGlobal() {{
  document.getElementById("globalGrid").innerHTML = DATA.global_cells.map(c => `
    <div class="track-card t-${{esc(c.t)}}">
      <div class="cell-top"><span><code>${{esc(c.d)}}</code> ${{esc(c.dn)}}</span><span class="cell-val">${{c.v === null ? "null" : esc(c.v)}}</span></div>
      <div class="cell-meta" style="margin:4px 0;"><span class="badge b-${{esc(c.s)}}">${{esc(c.s)}}</span> <code>${{esc(c.i)}}</code> &middot; ${{esc(c.sub || c.g)}} &middot; ${{esc(c.rel)}}</div>
      <div class="cell-meta">Unit: <code>${{esc(c.u)}}</code> &middot; Period: ${{esc(c.p)}} &middot; Custodian: ${{esc(c.c)}}</div>
      <div class="cell-meta" style="margin-top:6px;">${{esc(c.r)}}</div>
    </div>`).join("");
}}

function renderDepts100() {{
  const tr = document.getElementById("d100Track").value;
  const ti = document.getElementById("d100Tier").value;
  const lv = document.getElementById("d100Live").value;
  const q = document.getElementById("d100Search").value.trim().toLowerCase();
  const rows = DATA.dept_matrix.filter(d =>
    (tr === "ALL" || d.track === tr) &&
    (ti === "ALL" || d.tier === ti) &&
    (lv === "ALL" || (lv === "LIVE" ? d.live : !d.live)) &&
    (!q || d.id.toLowerCase().includes(q) || d.name.toLowerCase().includes(q) || d.gate.toLowerCase().includes(q))
  );
  document.getElementById("d100Status").textContent = `Showing ${{rows.length}} of ${{DATA.dept_matrix.length}} program departments.`;
  document.getElementById("d100Body").innerHTML = rows.map(d => `<tr>
    <td><code>${{esc(d.id)}}</code></td>
    <td>${{esc(d.track)}}</td>
    <td><strong>${{esc(d.name)}}</strong></td>
    <td><span class="badge b-${{esc(d.tier)}}">${{esc(d.tier.replace(/_/g," "))}}</span></td>
    <td>${{d.live ? '<span class="badge b-OBSERVED_COMPARABLE">LIVE</span>' : '<span class="badge b-NOT_COMPARABLE">OPEN</span>'}}</td>
    <td>${{d.v}} / ${{d.e}} / ${{d.nv}}</td>
    <td style="font-size:0.82rem;color:var(--muted);">${{esc(d.gate)}}</td>
  </tr>`).join("");
}}

function applyInitialHash() {{
  const h = (window.location.hash || "").replace(/^#/, "");
  if (h.startsWith("country=")) {{
    const iso = h.slice(8).toUpperCase();
    if (DATA.economies.some(e => e.iso3 === iso)) {{
      document.getElementById("ecoSelect").value = iso;
      renderCountry(iso, false);
      showTab("country", false);
      return;
    }}
  }} else if (h.startsWith("tab=")) {{
    const tid = h.slice(4);
    if (TAB_IDS.includes(tid)) {{
      showTab(tid, false);
      return;
    }}
  }}
  document.getElementById("ecoSelect").value = "USA";
  renderCountry("USA", false);
}}

initKPIs();
const regs = [...new Set(DATA.economies.map(e => e.region))].sort();
document.getElementById("regFilter").innerHTML = '<option value="ALL">All Regions</option>' + regs.map(r => `<option value="${{esc(r)}}">${{esc(r)}}</option>`).join("");
filterEcoSelect();
renderIndicators();
renderEconomyTable();
renderGlobal();
renderDepts100();
applyInitialHash();
</script>
</body>
</html>
"""

html_path = EXPLORER_DIR / "index.html"
html_path.write_text(html, encoding="utf-8", newline="\n")

exp_manifest = {
    "version": "0.6.0",
    "generated_on": "2026-12-13",
    "record_status": "DRAFT_PROTOTYPE_NOT_BASELINE",
    "global_baseline_status": "NOT_ESTABLISHED",
    "global_guarantee_flag": False,
    "thresholds_status": "NOT_PROPOSED",
    "total_unified_cells": len(all_cells),
    "live_departments_count": len(live_depts),
    "d093_approved_out_of_scope_count": status_totals.get("APPROVED_OUT_OF_SCOPE", 0),
    "embedded_100_department_matrix_count": len(dept_matrix),
    "files": {
        "unified_all_cells_csv": {
            "file": f"exports/{all_csv_path.name}",
            "sha256": hashlib.sha256(all_csv_path.read_bytes()).hexdigest(),
            "bytes": all_csv_path.stat().st_size,
        },
        "economy_coverage_summary_csv": {
            "file": f"exports/{eco_csv_path.name}",
            "sha256": hashlib.sha256(eco_csv_path.read_bytes()).hexdigest(),
            "bytes": eco_csv_path.stat().st_size,
        },
        "offline_html_explorer": {
            "file": "explorer/index.html",
            "sha256": hashlib.sha256(html_path.read_bytes()).hexdigest(),
            "bytes": html_path.stat().st_size,
        },
    },
}
exp_man_path = EXPORTS_DIR / "exports-and-explorer-manifest-v0.6.0-2026-12-13.json"
exp_man_path.write_text(json.dumps(exp_manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")

print(f"Built v0.6.0 unified CSVs & 5-tab offline HTML explorer: {len(all_cells)} cells, {len(economies_list)} economies, {len(live_depts)} live depts, 100-dept matrix={len(dept_matrix)}")
print(f"  Status totals (unified v0.6 view): {dict(status_totals)}")
for k, v in exp_manifest["files"].items():
    print(f"  {k}: {v['bytes']:,} bytes | sha256={v['sha256']}")
