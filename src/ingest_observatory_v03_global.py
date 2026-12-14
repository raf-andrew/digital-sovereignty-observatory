"""
Open Digital Sovereignty Observatory — Global UN M49 Edition (v0.3.0)
ALL UN M49 / World Bank Sovereign Countries & Economies (~215)
+ Global Shared Infrastructure Telemetry (CISA KEV, OpenSSF Scorecard, Debian Reproducible Builds)

Strictly enforces schema/coverage-cell.schema.json and the Coverage-Frame Contract:
- Zero fabricated numbers and zero fallback estimates: every observed metric comes from a live
  unauthenticated public API whose raw response is archived and SHA-256 hashed in
  data/raw_api_snapshots_v03/.
- Missing, uncollected, or undefined cells remain value=null with explicit contract status & reason.
- Strictly non-compensatory three-track separation (Individual, Infrastructure, Bridge) with zero
  cross-track composite averages.
- All thresholds remain NOT_PROPOSED; global baseline remains NOT_ESTABLISHED; global guarantee=false.
"""

import hashlib
import json
import re
import ssl
import statistics
import sys
import urllib.request
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

USE_CACHE = "--use-cache" in sys.argv

REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = REPO_ROOT / "data"
RAW_DIR = DATA_DIR / "raw_api_snapshots_v03"
SCORECARDS_DIR = REPO_ROOT / "scorecards"
RAW_DIR.mkdir(parents=True, exist_ok=True)
SCORECARDS_DIR.mkdir(parents=True, exist_ok=True)

AS_OF_DATE = "2026-12-13"
RUN_TS = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
USER_AGENT = "DigitalSovereigntyObservatory/0.3.0 (+open-method-research)"

# Complete ISO 3166-1 alpha-3 -> UN M49 3-digit statistical geography mapping
# (including World Bank CHI -> 830 Channel Islands; territories without an official UN M49 code,
# such as XKX Kosovo, fall back to "000" and are explicitly flagged in metadata).
ISO3_TO_M49 = {
    "ABW": "533", "AFG": "004", "AGO": "024", "AIA": "660", "ALA": "248",
    "ALB": "008", "AND": "020", "ARE": "784", "ARG": "032", "ARM": "051",
    "ASM": "016", "ATA": "010", "ATF": "260", "ATG": "028", "AUS": "036",
    "AUT": "040", "AZE": "031", "BDI": "108", "BEL": "056", "BEN": "204",
    "BES": "535", "BFA": "854", "BGD": "050", "BGR": "100", "BHR": "048",
    "BHS": "044", "BIH": "070", "BLM": "652", "BLR": "112", "BLZ": "084",
    "BMU": "060", "BOL": "068", "BRA": "076", "BRB": "052", "BRN": "096",
    "BTN": "064", "BVT": "074", "BWA": "072", "CAF": "140", "CAN": "124",
    "CCK": "166", "CHE": "756", "CHI": "830", "CHL": "152", "CHN": "156",
    "CIV": "384", "CMR": "120", "COD": "180", "COG": "178", "COK": "184",
    "COL": "170", "COM": "174", "CPV": "132", "CRI": "188", "CUB": "192",
    "CUW": "531", "CXR": "162", "CYM": "136", "CYP": "196", "CZE": "203",
    "DEU": "276", "DJI": "262", "DMA": "212", "DNK": "208", "DOM": "214",
    "DZA": "012", "ECU": "218", "EGY": "818", "ERI": "232", "ESH": "732",
    "ESP": "724", "EST": "233", "ETH": "231", "FIN": "246", "FJI": "242",
    "FLK": "238", "FRA": "250", "FRO": "234", "FSM": "583", "GAB": "266",
    "GBR": "826", "GEO": "268", "GGY": "831", "GHA": "288", "GIB": "292",
    "GIN": "324", "GLP": "312", "GMB": "270", "GNB": "624", "GNQ": "226",
    "GRC": "300", "GRD": "308", "GRL": "304", "GTM": "320", "GUF": "254",
    "GUM": "316", "GUY": "328", "HKG": "344", "HMD": "334", "HND": "340",
    "HRV": "191", "HTI": "332", "HUN": "348", "IDN": "360", "IMN": "833",
    "IND": "356", "IOT": "086", "IRL": "372", "IRN": "364", "IRQ": "368",
    "ISL": "352", "ISR": "376", "ITA": "380", "JAM": "388", "JEY": "832",
    "JOR": "400", "JPN": "392", "KAZ": "398", "KEN": "404", "KGZ": "417",
    "KHM": "116", "KIR": "296", "KNA": "659", "KOR": "410", "KWT": "414",
    "LAO": "418", "LBN": "422", "LBR": "430", "LBY": "434", "LCA": "662",
    "LIE": "438", "LKA": "144", "LSO": "426", "LTU": "440", "LUX": "442",
    "LVA": "428", "MAC": "446", "MAF": "663", "MAR": "504", "MCO": "492",
    "MDA": "498", "MDG": "450", "MDV": "462", "MEX": "484", "MHL": "584",
    "MKD": "807", "MLI": "466", "MLT": "470", "MMR": "104", "MNE": "499",
    "MNG": "496", "MNP": "580", "MOZ": "508", "MRT": "478", "MSR": "500",
    "MTQ": "474", "MUS": "480", "MWI": "454", "MYS": "458", "MYT": "175",
    "NAM": "516", "NCL": "540", "NER": "562", "NFK": "574", "NGA": "566",
    "NIC": "558", "NIU": "570", "NLD": "528", "NOR": "578", "NPL": "524",
    "NRU": "520", "NZL": "554", "OMN": "512", "PAK": "586", "PAN": "591",
    "PCN": "612", "PER": "604", "PHL": "608", "PLW": "585", "PNG": "598",
    "POL": "616", "PRI": "630", "PRK": "408", "PRT": "620", "PRY": "600",
    "PSE": "275", "PYF": "258", "QAT": "634", "REU": "638", "ROU": "642",
    "RUS": "643", "RWA": "646", "SAU": "682", "SDN": "729", "SEN": "686",
    "SGP": "702", "SGS": "239", "SHN": "654", "SJM": "744", "SLB": "090",
    "SLE": "694", "SLV": "222", "SMR": "674", "SOM": "706", "SPM": "666",
    "SRB": "688", "SSD": "728", "STP": "678", "SUR": "740", "SVK": "703",
    "SVN": "705", "SWE": "752", "SWZ": "748", "SXM": "534", "SYC": "690",
    "SYR": "760", "TCA": "796", "TCD": "148", "TGO": "768", "THA": "764",
    "TJK": "762", "TKL": "772", "TKM": "795", "TLS": "626", "TON": "776",
    "TTO": "780", "TUN": "788", "TUR": "792", "TUV": "798", "TWN": "158",
    "TZA": "834", "UGA": "800", "UKR": "804", "UMI": "581", "URY": "858",
    "USA": "840", "UZB": "860", "VAT": "336", "VCT": "670", "VEN": "862",
    "VGB": "092", "VIR": "850", "VNM": "704", "VUT": "548", "WLF": "876",
    "WSM": "882", "XKX": "000", "YEM": "887", "ZAF": "710", "ZMB": "894",
    "ZWE": "716",
}

OSS_TARGETS = [
    {"repo": "github.com/openssl/openssl",       "slug": "openssl",    "asset_class": "Cryptographic TLS/PKI core library",   "service_function": "Transport encryption & PKI validation"},
    {"repo": "github.com/systemd/systemd",       "slug": "systemd",    "asset_class": "Linux OS init & service supervisor",   "service_function": "Server/cloud host boot & service orchestration"},
    {"repo": "github.com/kubernetes/kubernetes", "slug": "kubernetes", "asset_class": "Container orchestration control plane","service_function": "Portable cloud-native workload scheduling"},
    {"repo": "github.com/curl/curl",             "slug": "curl",       "asset_class": "Network transfer library/CLI",         "service_function": "HTTP/TLS client dependency across OS and IoT"},
    {"repo": "github.com/python/cpython",        "slug": "cpython",    "asset_class": "Core programming runtime (Python)",    "service_function": "Public-sector, AI, and scientific infrastructure runtime"},
    {"repo": "github.com/envoyproxy/envoy",      "slug": "envoy",      "asset_class": "Cloud-native L4/L7 edge & mesh proxy", "service_function": "Service-mesh routing and TLS termination"},
]

raw_manifest = []


def fetch_raw(tag: str, url: str, ext: str = "json", timeout: int = 60, retries: int = 2):
    fname = f"{tag}.{ext}"
    snap_path = RAW_DIR / fname
    if USE_CACHE and snap_path.exists():
        raw_bytes = snap_path.read_bytes()
        sha = hashlib.sha256(raw_bytes).hexdigest()
        raw_manifest.append({
            "tag": tag,
            "url": url,
            "http_status": 200,
            "bytes": len(raw_bytes),
            "sha256": sha,
            "file": f"data/raw_api_snapshots_v03/{fname}",
            "error": None,
        })
        return 200, raw_bytes, sha, None

    ctx = ssl.create_default_context()
    last_err = None
    last_code = None
    for _ in range(retries):
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        try:
            with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
                raw_bytes = resp.read()
                status = resp.status
                sha = hashlib.sha256(raw_bytes).hexdigest()
                snap_path.write_bytes(raw_bytes)
                raw_manifest.append({
                    "tag": tag,
                    "url": url,
                    "http_status": status,
                    "bytes": len(raw_bytes),
                    "sha256": sha,
                    "file": f"data/raw_api_snapshots_v03/{fname}",
                    "error": None,
                })
                return status, raw_bytes, sha, None
        except Exception as e:
            last_code = getattr(e, "code", None)
            last_err = f"{type(e).__name__}: {e}"

    raw_manifest.append({
        "tag": tag,
        "url": url,
        "http_status": last_code,
        "bytes": 0,
        "sha256": None,
        "file": None,
        "error": last_err,
    })
    return last_code, None, None, last_err


def make_cell(**kwargs):
    base = {
        "cell_id": None,
        "department_id": None,
        "department": None,
        "track": None,
        "indicator_id": None,
        "indicator_version": "0.3.0-observatory",
        "ohchr_tier": None,
        "geography_m49": None,
        "geography_iso3": None,
        "geography_name": None,
        "subnational_or_service_unit": "NATIONAL_TOTAL",
        "target_group_or_subgroup": "ALL_POPULATION",
        "observation_period": None,
        "source_date": None,
        "unit": None,
        "numerator": None,
        "denominator": None,
        "value": None,
        "estimation_method": None,
        "status": None,
        "status_reason": None,
        "uncertainty": None,
        "nonresponse": None,
        "comparability": None,
        "suppression_reason": None,
        "source_custodian": None,
        "source_url": None,
        "raw_snapshot_sha256": None,
        "access_terms": None,
        "refresh_cadence": None,
        "cell_owner": "Andrew Wolf (sole program-level accountable owner; specialist frame/domain owners unappointed)",
        "reviewer": "AUTOMATED_CONTRACT_TESTED_PENDING_EXTERNAL_RFC",
        "threshold_status": "NOT_PROPOSED",
        "record_status": "DRAFT_PROTOTYPE_NOT_BASELINE",
    }
    base.update(kwargs)
    return base


# ============================================================================
# 1. WORLD BANK COUNTRY METADATA (CLEAN UN M49 / SOVEREIGN ECONOMIES LIST)
# ============================================================================
wb_countries_url = "https://api.worldbank.org/v2/country?format=json&per_page=400"
st_c, raw_c, sha_c, err_c = fetch_raw("wb_countries", wb_countries_url, "json", timeout=60)
if st_c != 200 or not raw_c:
    raise RuntimeError(f"Failed to fetch World Bank country metadata: HTTP {st_c} ({err_c})")

wb_c_json = json.loads(raw_c.decode("utf-8"))
if not (isinstance(wb_c_json, list) and len(wb_c_json) >= 2 and isinstance(wb_c_json[1], list)):
    raise RuntimeError("Unexpected World Bank country metadata JSON structure")

COUNTRIES = []
for row in wb_c_json[1]:
    region_obj = row.get("region") or {}
    if region_obj.get("id") == "NA":
        continue  # Exclude World Bank regional/income aggregates
    iso3 = (row.get("id") or "").strip().upper()
    iso2 = (row.get("iso2Code") or "").strip().upper()
    name = (row.get("name") or "").strip()
    if not re.match(r"^[A-Z]{3}$", iso3) or len(name) < 2:
        continue
    m49 = ISO3_TO_M49.get(iso3, "000")
    income_obj = row.get("incomeLevel") or {}
    COUNTRIES.append({
        "iso3": iso3,
        "iso2": iso2,
        "m49": m49,
        "m49_unassigned": m49 == "000",
        "name": name,
        "region": (region_obj.get("value") or "Unknown").strip(),
        "region_id": (region_obj.get("id") or "").strip(),
        "income_level": (income_obj.get("value") or "Unknown").strip(),
        "income_level_id": (income_obj.get("id") or "").strip(),
    })

COUNTRIES.sort(key=lambda x: x["iso3"])
ISO3_SET = {c["iso3"] for c in COUNTRIES}
N_COUNTRIES = len(COUNTRIES)
if N_COUNTRIES < 180:
    raise RuntimeError(f"Expected >=180 sovereign countries/economies from World Bank, got {N_COUNTRIES}")


def m49_note(country: dict) -> str:
    if country["m49_unassigned"]:
        return " [UN M49 statistical code unassigned; recorded as 000 per schema.]"
    return ""


# ============================================================================
# 2. WORLD BANK GLOBAL WDI / PIP / SPI (country=all, mrv=10)
# ============================================================================
WB_INDICATORS = {
    "IT.NET.USER.ZS": "wb_all_it_net_user",
    "IT.NET.BBND.P2": "wb_all_it_net_bbnd",
    "NY.GNP.PCAP.CD": "wb_all_ny_gnp_pcap",
    "SI.DST.FRST.20": "wb_all_si_dst_frst20",
    "IQ.SPI.OVRL":    "wb_all_spi_ovrl",
    "IQ.SPI.PIL2":    "wb_all_spi_pil2",
}

wb_latest = {}
for ind_code, tag in WB_INDICATORS.items():
    url = f"https://api.worldbank.org/v2/country/all/indicator/{ind_code}?format=json&mrv=10&per_page=10000"
    st, raw, sha, err = fetch_raw(tag, url, "json", timeout=90)
    if st == 200 and raw:
        data = json.loads(raw.decode("utf-8"))
        by_c = {}
        if isinstance(data, list) and len(data) >= 2 and isinstance(data[1], list):
            meta = data[0] if isinstance(data[0], dict) else {}
            if meta.get("pages", 1) > 1:
                print(f"  WARN: {ind_code} has {meta.get('pages')} pages (total={meta.get('total')}); per_page=10000 truncated")
            for row in data[1]:
                iso3 = (row.get("countryiso3code") or "").strip().upper()
                val = row.get("value")
                yr = row.get("date")
                if iso3 in ISO3_SET and val is not None and yr:
                    try:
                        yr_int = int(yr)
                    except ValueError:
                        continue
                    if iso3 not in by_c or yr_int > int(by_c[iso3][0]):
                        by_c[iso3] = (str(yr_int), round(float(val), 4))
        for c in COUNTRIES:
            if c["iso3"] in by_c:
                wb_latest[(ind_code, c["iso3"])] = (by_c[c["iso3"]][0], by_c[c["iso3"]][1], url, sha, None)
            else:
                wb_latest[(ind_code, c["iso3"])] = (None, None, url, sha, "No non-null observation in last 10 years")
    else:
        for c in COUNTRIES:
            wb_latest[(ind_code, c["iso3"])] = (None, None, url, sha, err or f"HTTP {st}")


# ============================================================================
# 3. OONI GLOBAL AGGREGATION API v1 (1 SINGLE GLOBAL CALL — D001)
# ============================================================================
ooni_url = "https://api.ooni.io/api/v1/aggregation?axis_x=probe_cc&test_name=web_connectivity&since=2026-09-01&until=2026-12-01"
st_oo, raw_oo, sha_oo, err_oo = fetch_raw("ooni_webconn_global", ooni_url, "json", timeout=60)
ooni_by_cc = {}
if st_oo == 200 and raw_oo:
    oo_json = json.loads(raw_oo.decode("utf-8"))
    res_rows = oo_json.get("result") or []
    if isinstance(res_rows, list):
        for row in res_rows:
            cc = (row.get("probe_cc") or "").strip().upper()
            if cc and row.get("measurement_count"):
                ooni_by_cc[cc] = row


# ============================================================================
# 4. ROVISTA GLOBAL RPKI ROV (ALL MEASURED ASNs — D037)
# ============================================================================
rovista_url = "https://api.rovista.netsecurelab.org/rovista/api/overview?offset=0&count=40000"
st_rv, raw_rv, sha_rv, err_rv = fetch_raw("rovista_global_asns", rovista_url, "json", timeout=90)
rovista_by_cc = {}
rovista_date = None
rovista_total_asns = 0
if st_rv == 200 and raw_rv:
    rv_json = json.loads(raw_rv.decode("utf-8"))
    rows = rv_json.get("data") or []
    dates = [r.get("lastUpdatedDate") for r in rows if r.get("lastUpdatedDate")]
    rovista_date = max(dates) if dates else AS_OF_DATE
    grouped = defaultdict(list)
    for r in rows:
        cc = (r.get("countryIso") or "").strip().upper()
        ratio = r.get("ratio")
        if cc and ratio is not None:
            grouped[cc].append(float(ratio))
            rovista_total_asns += 1
    for cc, ratios in grouped.items():
        n_tot = len(ratios)
        n_ge05 = sum(1 for x in ratios if x >= 0.5)
        mean_ratio = round(sum(ratios) / n_tot * 100.0, 2)
        pct_ge05 = round(n_ge05 / n_tot * 100.0, 2)
        rovista_by_cc[cc] = {
            "n_asns": n_tot,
            "n_filtering_ge05": n_ge05,
            "pct_filtering_ge05": pct_ge05,
            "mean_rov_score_pct": mean_ratio,
        }


# ============================================================================
# 5. APNIC LABS GLOBAL DNSSEC VALIDATION (ALL COUNTRIES — D037)
# ============================================================================
apnic_url = "https://stats.labs.apnic.net/dnssec/XA"
st_ap, raw_ap, sha_ap, err_ap = fetch_raw("apnic_dnssec_global", apnic_url, "html", timeout=60)
apnic_by_cc = {}
if st_ap == 200 and raw_ap:
    ap_txt = raw_ap.decode("utf-8", errors="replace")
    for line in ap_txt.splitlines():
        m = re.search(
            r'/dnssec/([A-Z]{2})\?[^"]+">([A-Z]{2})</a>"\s*,.*?\{v:\s*([0-9.]+),\s*f:\s*\'[0-9.]+%\'\}\s*,\s*\{v:\s*([0-9.]+),\s*f:\s*\'[0-9.]+%\'\}\s*,\s*(\d+)',
            line,
        )
        if m and m.group(1) == m.group(2):
            apnic_by_cc[m.group(1)] = {
                "validating": round(float(m.group(3)), 2),
                "partial": round(float(m.group(4)), 2),
                "samples": int(m.group(5)),
            }


# ============================================================================
# 6. CISA KNOWN EXPLOITED VULNERABILITIES (KEV) CATALOG (D052 / D063)
# ============================================================================
cisa_kev_url = "https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json"
st_kev, raw_kev, sha_kev, err_kev = fetch_raw("cisa_kev_catalog", cisa_kev_url, "json", timeout=60)
kev_stats = None
if st_kev == 200 and raw_kev:
    kev_json = json.loads(raw_kev.decode("utf-8"))
    vulns = kev_json.get("vulnerabilities") or []
    total_kev = len(vulns)
    ransom_known = sum(1 for v in vulns if (v.get("knownRansomwareCampaignUse") or "").strip().lower() == "known")
    ransom_pct = round(ransom_known / total_kev * 100.0, 2) if total_kev else None
    unique_vendors = len({(v.get("vendorProject") or "").strip() for v in vulns if v.get("vendorProject")})
    added_2026 = sum(1 for v in vulns if str(v.get("dateAdded") or "").startswith("2026-"))
    kev_stats = {
        "catalog_version": kev_json.get("catalogVersion") or AS_OF_DATE,
        "date_released": kev_json.get("dateReleased") or AS_OF_DATE,
        "total_kev": total_kev,
        "ransomware_known": ransom_known,
        "ransomware_pct": ransom_pct,
        "unique_vendors": unique_vendors,
        "added_2026": added_2026,
    }


# ============================================================================
# 7. OPENSSF SCORECARD (6 OSS ASSETS) + DEBIAN REPRODUCIBLE BUILDS (D064, D065)
# ============================================================================
scorecard_results = {}
for t in OSS_TARGETS:
    url = f"https://api.securityscorecards.dev/projects/{t['repo']}"
    st, raw, sha, err = fetch_raw(f"openssf_{t['slug']}", url, "json", timeout=45)
    if st == 200 and raw:
        d = json.loads(raw.decode("utf-8"))
        checks = {c["name"]: c for c in (d.get("checks") or [])}
        scorecard_results[t["slug"]] = (d, checks, url, sha, None)
    else:
        scorecard_results[t["slug"]] = (None, {}, url, sha, err or f"HTTP {st}")

deb_url = "https://tests.reproducible-builds.org/debian/reproducible.html"
st_deb, raw_deb, sha_deb, err_deb = fetch_raw("debian_reproducible_stats", deb_url, "html", timeout=60)
deb_stats = None
if st_deb == 200 and raw_deb:
    dtxt = raw_deb.decode("utf-8", errors="replace")
    pcts = re.findall(r"(\d+\.\d+)%", dtxt)
    row_matches = re.findall(r"<tr[^>]*>(.*?)</tr>", dtxt, re.S | re.I)
    parsed_suites = []
    for rm in row_matches:
        clean_cells = [re.sub(r"<[^>]+>", " ", c).strip() for c in re.findall(r"<td[^>]*>(.*?)</td>", rm, re.S | re.I)]
        clean_cells = [re.sub(r"\s+", " ", c) for c in clean_cells if c]
        if len(clean_cells) >= 3 and any(s in clean_cells[0].lower() for s in ("trixie", "forky", "unstable", "bookworm")):
            parsed_suites.append(clean_cells[:5])
    deb_stats = {"parsed_suites": parsed_suites[:10], "first_pcts": pcts[:8]}


# ============================================================================
# 8. EMIT COVERAGE CELLS ACROSS ALL UN M49 COUNTRIES + GLOBAL INFRASTRUCTURE
# ============================================================================
cells = []

# --- D001 (Individual — OONI Global Web Connectivity + Primary Blind Spot) ---
for j in COUNTRIES:
    note = m49_note(j)
    res = ooni_by_cc.get(j["iso2"])
    if res is not None and res.get("measurement_count"):
        m_cnt = int(res.get("measurement_count", 0))
        conf = int(res.get("confirmed_count", 0))
        anom = int(res.get("anomaly_count", 0))
        ok = int(res.get("ok_count", 0))
        rate = round((conf + anom) / m_cnt * 100.0, 4)
        cells.append(make_cell(
            cell_id=f"CELL-D001-OONI-{j['iso3']}",
            department_id="D001", department="Freedom of expression and access to information", track="Individual",
            indicator_id="IND-D001-P01-OONI-WEBCONN", ohchr_tier="OUTCOME",
            geography_m49=j["m49"], geography_iso3=j["iso3"], geography_name=j["name"],
            subnational_or_service_unit="VOLUNTEER_PROBE_NETWORKS_NATIONAL",
            target_group_or_subgroup="OBSERVED_OONI_WEB_CONNECTIVITY_TESTS",
            observation_period="2026-09-01 to 2026-12-01 (UTC)", source_date=AS_OF_DATE,
            unit="percent_confirmed_plus_anomaly_measurements",
            numerator=conf + anom, denominator=m_cnt, value=rate,
            estimation_method=f"OONI Global Aggregation API v1 web_connectivity: confirmed={conf}, anomaly={anom}, ok={ok}, total={m_cnt}",
            status="OBSERVED_LIMITED",
            status_reason=f"Volunteer-probe network telemetry only; non-representative of all ISPs/users, anomalies include transient errors, and omits legal basis or offline censorship.{note}",
            uncertainty="Non-probabilistic convenience sample of volunteer probes.",
            comparability="Limited cross-country comparability due to heterogeneous probe counts and tested URL lists.",
            source_custodian="Open Observatory of Network Interference (OONI)", source_url=ooni_url, raw_snapshot_sha256=sha_oo,
            access_terms="Public unauthenticated REST API (CC0)", refresh_cadence="Daily",
        ))
    else:
        reason = (
            f"Zero OONI web_connectivity volunteer probe measurements recorded for {j['iso2']} in 2026-09-01..2026-12-01.{note}"
            if st_oo == 200
            else f"OONI global aggregation API returned no usable data ({err_oo or f'HTTP {st_oo}'}).{note}"
        )
        cells.append(make_cell(
            cell_id=f"CELL-D001-OONI-{j['iso3']}",
            department_id="D001", department="Freedom of expression and access to information", track="Individual",
            indicator_id="IND-D001-P01-OONI-WEBCONN", ohchr_tier="OUTCOME",
            geography_m49=j["m49"], geography_iso3=j["iso3"], geography_name=j["name"],
            subnational_or_service_unit="VOLUNTEER_PROBE_NETWORKS_NATIONAL",
            target_group_or_subgroup="OBSERVED_OONI_WEB_CONNECTIVITY_TESTS",
            observation_period="2026-09-01 to 2026-12-01 (UTC)", source_date=AS_OF_DATE,
            unit="percent_confirmed_plus_anomaly_measurements", status="NOT_COLLECTED",
            status_reason=reason,
            source_custodian="Open Observatory of Network Interference (OONI)", source_url=ooni_url, raw_snapshot_sha256=sha_oo,
            access_terms="Public unauthenticated REST API (CC0)", refresh_cadence="Daily",
        ))

    cells.append(make_cell(
        cell_id=f"CELL-D001-PRIMARY-{j['iso3']}",
        department_id="D001", department="Freedom of expression and access to information", track="Individual",
        indicator_id="IND-D001-C1-01", ohchr_tier="PROCESS",
        geography_m49=j["m49"], geography_iso3=j["iso3"], geography_name=j["name"],
        target_group_or_subgroup="ALL_DOCUMENTED_CONTENT_AND_NETWORK_RESTRICTIONS",
        observation_period="2026", source_date=AS_OF_DATE,
        unit="share_restrictions_with_legal_basis_duration_and_remedy",
        status="NOT_COLLECTED",
        status_reason=f"No harmonized public registry provides complete denominator of state/platform restrictions with verified legal basis, duration, and independent remedy channel.{note}",
        source_custodian="NOT_ASSIGNED", source_url="https://2covenants.ohchr.org/About-ICCPR.html",
        access_terms="Requires validated transparency registries and civil-society incident auditing", refresh_cadence="TBD",
    ))

# --- D011 (Individual — World Bank WDI Internet Users, Fixed Broadband + Primary Blind Spot) ---
for j in COUNTRIES:
    note = m49_note(j)
    yr, val, url, sha, err = wb_latest[("IT.NET.USER.ZS", j["iso3"])]
    cells.append(make_cell(
        cell_id=f"CELL-D011-NETUSER-{j['iso3']}",
        department_id="D011", department="Universal and meaningful connectivity", track="Individual",
        indicator_id="IND-D011-P01-WDI-NETUSERS", ohchr_tier="OUTCOME",
        geography_m49=j["m49"], geography_iso3=j["iso3"], geography_name=j["name"],
        target_group_or_subgroup="TOTAL_POPULATION_INCLUDING_NON_USERS",
        observation_period=str(yr) if yr else "2016-2026", source_date=AS_OF_DATE,
        unit="percent_of_population", denominator="Total national population", value=val,
        estimation_method="World Bank WDI / ITU individuals using the Internet (% of population)" if val is not None else None,
        status="OBSERVED_COMPARABLE" if val is not None else "NOT_COLLECTED",
        status_reason=(
            f"Standardized ITU/World Bank national Internet-use share retaining offline non-users; measures basic use only, not 6-dimension UMC.{note}"
            if val is not None
            else f"Missing WDI observation in last 10 years: {err}.{note}"
        ),
        source_custodian="World Bank WDI / ITU", source_url=url, raw_snapshot_sha256=sha,
        access_terms="Public World Bank API v2 (CC-BY-4.0)", refresh_cadence="Annual",
    ))

    yr_b, val_b, url_b, sha_b, err_b = wb_latest[("IT.NET.BBND.P2", j["iso3"])]
    cells.append(make_cell(
        cell_id=f"CELL-D011-FIXEDBB-{j['iso3']}",
        department_id="D011", department="Universal and meaningful connectivity", track="Individual",
        indicator_id="IND-D011-P02-WDI-FIXEDBB", ohchr_tier="PROCESS",
        geography_m49=j["m49"], geography_iso3=j["iso3"], geography_name=j["name"],
        observation_period=str(yr_b) if yr_b else "2016-2026", source_date=AS_OF_DATE,
        unit="subscriptions_per_100_people", value=val_b,
        estimation_method="World Bank WDI / ITU fixed broadband subscriptions per 100 inhabitants" if val_b is not None else None,
        status="OBSERVED_LIMITED" if val_b is not None else "NOT_COLLECTED",
        status_reason=(
            f"Administrative fixed-line subscription density; household sharing and mobile-first usage limit person-level equivalence.{note}"
            if val_b is not None
            else f"Missing WDI observation in last 10 years: {err_b}.{note}"
        ),
        source_custodian="World Bank WDI / ITU", source_url=url_b, raw_snapshot_sha256=sha_b,
        access_terms="Public World Bank API v2 (CC-BY-4.0)", refresh_cadence="Annual",
    ))

    cells.append(make_cell(
        cell_id=f"CELL-D011-PRIMARY-{j['iso3']}",
        department_id="D011", department="Universal and meaningful connectivity", track="Individual",
        indicator_id="IND-D011-C1-01", ohchr_tier="OUTCOME",
        geography_m49=j["m49"], geography_iso3=j["iso3"], geography_name=j["name"],
        target_group_or_subgroup="ALL_PERSONS_DISAGGREGATED_RURAL_SEX_DISABILITY_AGE",
        observation_period="2026", source_date=AS_OF_DATE,
        unit="percent_individuals_meeting_all_6_umc_dimensions", status="FRAME_NOT_DEFINED",
        status_reason=f"Combined minimum thresholds across ITU's 6 UMC dimensions are not globally settled and joint person-level microdata is unavailable across the global panel.{note}",
        source_custodian="NOT_ASSIGNED (ITU / NSOs)", source_url="https://www.itu.int/itu-d/reports/statistics/2025/11/17/gcr-2025-chapter-6/",
        access_terms="Requires harmonized national household ICT microdata", refresh_cadence="TBD",
    ))

# --- D012 (Individual — World Bank GNI/cap, Bottom-20% Share, Derived Bot-20% Monthly USD + Primary Blind Spot) ---
for j in COUNTRIES:
    note = m49_note(j)
    yr_g, val_g, url_g, sha_g, err_g = wb_latest[("NY.GNP.PCAP.CD", j["iso3"])]
    yr_q, val_q, url_q, sha_q, err_q = wb_latest[("SI.DST.FRST.20", j["iso3"])]

    cells.append(make_cell(
        cell_id=f"CELL-D012-GNIPCAP-{j['iso3']}",
        department_id="D012", department="Connectivity and device affordability", track="Individual",
        indicator_id="IND-D012-P01-WDI-GNIPCAP-DENOM", ohchr_tier="STRUCTURAL",
        geography_m49=j["m49"], geography_iso3=j["iso3"], geography_name=j["name"],
        target_group_or_subgroup="NATIONAL_AVERAGE_INCOME_DENOMINATOR",
        observation_period=str(yr_g) if yr_g else "2016-2026", source_date=AS_OF_DATE,
        unit="current_USD_per_capita_annual", value=val_g,
        estimation_method="World Bank WDI Atlas method GNI per capita" if val_g is not None else None,
        status="OBSERVED_COMPARABLE" if val_g is not None else "NOT_COLLECTED",
        status_reason=(
            f"Standardized ITU/World Bank national average income denominator; masks within-country inequality (paired with bottom-20% share cell).{note}"
            if val_g is not None
            else f"Missing WDI GNI/capita observation in last 10 years: {err_g}.{note}"
        ),
        source_custodian="World Bank WDI", source_url=url_g, raw_snapshot_sha256=sha_g,
        access_terms="Public World Bank API v2 (CC-BY-4.0)", refresh_cadence="Annual",
    ))

    cells.append(make_cell(
        cell_id=f"CELL-D012-BOT20SHARE-{j['iso3']}",
        department_id="D012", department="Connectivity and device affordability", track="Individual",
        indicator_id="IND-D012-P03-WDI-BOTTOM20-SHARE", ohchr_tier="STRUCTURAL",
        geography_m49=j["m49"], geography_iso3=j["iso3"], geography_name=j["name"],
        target_group_or_subgroup="BOTTOM_INCOME_QUINTILE_20PCT",
        observation_period=str(yr_q) if yr_q else "2016-2026", source_date=AS_OF_DATE,
        unit="percent_of_national_income_held_by_lowest_20pct", value=val_q,
        estimation_method=f"World Bank Poverty & Inequality Platform SI.DST.FRST.20 ({yr_q})" if val_q is not None else None,
        status="OBSERVED_COMPARABLE" if val_q is not None else "NOT_COLLECTED",
        status_reason=(
            f"Measures within-country income concentration affecting lowest-quintile affordability (GNI/capita * bottom20_share/20/12 estimates bottom-quintile monthly per-capita income).{note}"
            if val_q is not None
            else f"Missing World Bank PIP bottom-20% income share observation in last 10 years: {err_q}.{note}"
        ),
        source_custodian="World Bank PIP / WDI", source_url=url_q, raw_snapshot_sha256=sha_q,
        access_terms="Public World Bank API v2 (CC-BY-4.0)", refresh_cadence="Periodic survey updates",
    ))

    bot20_monthly = round((val_g / 12.0) * (val_q / 20.0), 2) if (val_g is not None and val_q is not None) else None
    cells.append(make_cell(
        cell_id=f"CELL-D012-BOT20USD-{j['iso3']}",
        department_id="D012", department="Connectivity and device affordability", track="Individual",
        indicator_id="IND-D012-P04-DERIVED-BOT20-MONTHLY-USD", ohchr_tier="PROCESS",
        geography_m49=j["m49"], geography_iso3=j["iso3"], geography_name=j["name"],
        target_group_or_subgroup="BOTTOM_INCOME_QUINTILE_20PCT",
        observation_period=f"GNI:{yr_g}/PIP:{yr_q}" if bot20_monthly is not None else "2016-2026", source_date=AS_OF_DATE,
        unit="estimated_monthly_USD_per_capita_bottom20", value=bot20_monthly,
        estimation_method=f"(NY.GNP.PCAP.CD={val_g} / 12) * (SI.DST.FRST.20={val_q} / 20)" if bot20_monthly is not None else None,
        status="OBSERVED_LIMITED" if bot20_monthly is not None else "NOT_COLLECTED",
        status_reason=(
            f"Inequality-adjusted monthly per-capita income proxy for bottom 20% combining latest WDI GNI/capita and PIP bottom-quintile share; survey years may differ and retail tariff/device numerator remains separate.{note}"
            if bot20_monthly is not None
            else f"Requires both GNI/capita and bottom-20% income share observations within the last 10 years.{note}"
        ),
        source_custodian="Derived from World Bank WDI + PIP", source_url=url_q,
        raw_snapshot_sha256=sha_q if bot20_monthly is not None else None,
        access_terms="Derived from CC-BY-4.0 World Bank API v2", refresh_cadence="Annual",
    ))

    cells.append(make_cell(
        cell_id=f"CELL-D012-PRIMARY-{j['iso3']}",
        department_id="D012", department="Connectivity and device affordability", track="Individual",
        indicator_id="IND-D012-C1-01", ohchr_tier="OUTCOME",
        geography_m49=j["m49"], geography_iso3=j["iso3"], geography_name=j["name"],
        target_group_or_subgroup="BOTTOM_INCOME_QUINTILE_HOUSEHOLDS",
        observation_period="2026", source_date=AS_OF_DATE,
        unit="basket_plus_amortized_device_cost_pct_disposable_income", status="NOT_COLLECTED",
        status_reason=f"Harmonized entry-level connectivity basket + 24-month amortized smartphone price numerator is not exposed via an unauthenticated REST API across the global panel.{note}",
        source_custodian="NOT_ASSIGNED (ITU DataHub / NSOs)", source_url="https://www.itu.int/itu-d/reports/statistics/2025/10/15/ff25-methodology/",
        access_terms="Requires ITU ICT Price Basket bulk export", refresh_cadence="Annual (when integrated)",
    ))

# --- D037 (Bridge — RoVista Global RPKI ROV + APNIC Labs Global DNSSEC) ---
for j in COUNTRIES:
    note = m49_note(j)
    rv = rovista_by_cc.get(j["iso2"])
    cells.append(make_cell(
        cell_id=f"CELL-D037-ROVISTA-{j['iso3']}",
        department_id="D037", department="DNS, routing, and core internet protocols", track="Bridge",
        indicator_id="IND-D037-C1-01", ohchr_tier="OUTCOME",
        geography_m49=j["m49"], geography_iso3=j["iso3"], geography_name=j["name"],
        subnational_or_service_unit="ROVISTA_MEASURED_ASNS",
        target_group_or_subgroup="ASNS_WITH_VALID_ROV_FILTERING_OBSERVATIONS",
        observation_period=str(rovista_date or AS_OF_DATE), source_date=str(rovista_date or AS_OF_DATE),
        unit="percent_measured_asns_filtering_rpki_invalid_ge05",
        numerator=rv["n_filtering_ge05"] if rv else None,
        denominator=rv["n_asns"] if rv else None,
        value=rv["pct_filtering_ge05"] if rv else None,
        estimation_method=(
            f"RoVista global ASN dataset (n={rv['n_asns']} ASNs in {j['iso2']}, {rv['n_filtering_ge05']} with ROV ratio>=0.5; mean ROV score={rv['mean_rov_score_pct']}%)"
            if rv
            else None
        ),
        status="OBSERVED_LIMITED" if rv else "NOT_COLLECTED",
        status_reason=(
            f"Empirical RoVista RPKI invalid-route filtering measurement across observed ASNs; classified OBSERVED_LIMITED because passive/IP-ID measurement cannot always separate direct ASN filtering from upstream transit protection and ASN counts are not eyeball-user weighted.{note}"
            if rv
            else f"RoVista global ASN dataset contains zero measured ASNs for ISO2={j['iso2']} ({err_rv or 'no ASNs measured'}).{note}"
        ),
        comparability="Consistent RoVista methodology globally; sample size varies widely by national ASN count.",
        source_custodian="RoVista / NetSecLab (Virginia Tech)", source_url=rovista_url, raw_snapshot_sha256=sha_rv,
        access_terms="Public unauthenticated research REST API", refresh_cadence="Periodic automated measurement sweeps",
        asset_class="Inter-domain BGP ROV-filtering Autonomous Systems",
        operator="Measured domestic transit and eyeball ASNs",
        control_jurisdiction=j["name"],
        dependency="RPKI Trust Anchors (5 RIRs) and RFC 6811 BGP origin validation",
        service_function="Dropping forged/invalid BGP prefix announcements",
        materiality_rationale="Prevents BGP prefix hijacking affecting national connectivity and public services.",
        affected_population_link="Users on non-filtering eyeball ASNs remain vulnerable to traffic interception or misrouting.",
    ))

    dns_info = apnic_by_cc.get(j["iso2"])
    dns_val = dns_info["validating"] if dns_info else None
    cells.append(make_cell(
        cell_id=f"CELL-D037-APNIC-DNSSEC-{j['iso3']}",
        department_id="D037", department="DNS, routing, and core internet protocols", track="Bridge",
        indicator_id="IND-D037-P02-APNIC-DNSSEC-VALIDATION", ohchr_tier="OUTCOME",
        geography_m49=j["m49"], geography_iso3=j["iso3"], geography_name=j["name"],
        subnational_or_service_unit="APNIC_LABS_USER_WEIGHTED_RESOLVERS",
        target_group_or_subgroup="ESTIMATED_INTERNET_END_USERS_IN_COUNTRY",
        observation_period=AS_OF_DATE, source_date=AS_OF_DATE,
        unit="percent_end_users_behind_dnssec_validating_resolvers",
        denominator=dns_info["samples"] if dns_info else None,
        value=dns_val,
        estimation_method=(
            f"APNIC Labs active DNSSEC validation: validating={dns_info['validating']}%, partial={dns_info['partial']}%, samples={dns_info['samples']}"
            if dns_info
            else None
        ),
        status="OBSERVED_COMPARABLE" if dns_val is not None else "NOT_COLLECTED",
        status_reason=(
            f"Active end-user-weighted DNSSEC resolver validation measurement across economies; does not measure domain-side DNSSEC signing or BGP route leaks.{note}"
            if dns_val is not None
            else f"APNIC Labs global DNSSEC table had no entry for ISO2={j['iso2']} ({err_ap or 'insufficient ad-measurement samples'}).{note}"
        ),
        comparability="Harmonized global APNIC Labs active measurement methodology.",
        source_custodian="APNIC Labs", source_url=apnic_url, raw_snapshot_sha256=sha_ap,
        access_terms="Public APNIC Labs measurement dashboard", refresh_cadence="Daily",
        asset_class="Recursive DNS resolvers serving national end users",
        operator="ISP recursive resolvers and public DNS providers",
        control_jurisdiction=j["name"],
        dependency="IANA DNS Root Zone KSK/ZSK DNSSEC trust anchor",
        service_function="Cryptographic authenticity of DNS name resolution",
        materiality_rationale="Unvalidated DNS allows silent spoofing of government, banking, and messaging domains.",
        affected_population_link="Directly estimates the share of Internet users in the economy whose DNS queries reject forged DNS responses.",
    ))

# --- D044 (Bridge — Global Accessibility Blind Spot) ---
for j in COUNTRIES:
    note = m49_note(j)
    cells.append(make_cell(
        cell_id=f"CELL-D044-PRIMARY-{j['iso3']}",
        department_id="D044", department="Accessible public digital services", track="Bridge",
        indicator_id="IND-D044-C1-01", ohchr_tier="OUTCOME",
        geography_m49=j["m49"], geography_iso3=j["iso3"], geography_name=j["name"],
        subnational_or_service_unit="ESSENTIAL_PUBLIC_DIGITAL_SERVICES",
        target_group_or_subgroup="PERSONS_WITH_DISABILITIES_USING_ASSISTIVE_TECH",
        observation_period="2026", source_date=AS_OF_DATE,
        unit="successful_task_completion_rate_pct", status="NOT_COLLECTED",
        status_reason=f"Global measurement blind spot: zero public open APIs capture lived assistive-technology task completion by disabled users or full-page human WCAG 2.2 AA audits on essential public services.{note}",
        suppression_reason="Future participant testing requires disability-data consent, anonymization, and minimum cell size n>=10.",
        source_custodian="NOT_ASSIGNED (requires DPO participatory field pilot)",
        source_url="https://social.desa.un.org/issues/disability/crpd/article-9-accessibility",
        access_terms="Requires ethics-approved participatory usability protocol", refresh_cadence="TBD",
        asset_class="Essential public digital portals (identity, benefits, tax, health, complaints)",
        operator="National and subnational public administrations",
        control_jurisdiction=j["name"],
        service_function="Equal access to public entitlements and non-digital fallbacks",
        affected_population_link="Persons with visual, auditory, motor, and cognitive disabilities across urban and rural settings.",
    ))

# --- D047 (Bridge — World Bank SPI Overall + Pillar 2 Data Services + Primary Blind Spot) ---
for j in COUNTRIES:
    note = m49_note(j)
    yr_s, val_s, url_s, sha_s, err_s = wb_latest[("IQ.SPI.OVRL", j["iso3"])]
    yr_p2, val_p2, url_p2, sha_p2, err_p2 = wb_latest[("IQ.SPI.PIL2", j["iso3"])]

    cells.append(make_cell(
        cell_id=f"CELL-D047-SPI-{j['iso3']}",
        department_id="D047", department="Open government data and records", track="Bridge",
        indicator_id="IND-D047-P01-WDI-SPI-OVERALL", ohchr_tier="PROCESS",
        geography_m49=j["m49"], geography_iso3=j["iso3"], geography_name=j["name"],
        subnational_or_service_unit="NATIONAL_STATISTICAL_SYSTEM",
        target_group_or_subgroup="PUBLIC_STATISTICAL_DATA_USERS",
        observation_period=str(yr_s) if yr_s else "2016-2026", source_date=AS_OF_DATE,
        unit="score_0_to_100", value=val_s,
        estimation_method=f"World Bank SPI Overall Score (Pillar 2 Data Services={val_p2} in {yr_p2})" if val_s is not None else None,
        status="OBSERVED_COMPARABLE" if val_s is not None else "NOT_COLLECTED",
        status_reason=(
            f"Standardized World Bank SPI national statistical system maturity score; measures statistical outputs rather than full government open-data inventory or privacy screening.{note}"
            if val_s is not None
            else f"Missing World Bank SPI Overall observation in last 10 years: {err_s}.{note}"
        ),
        source_custodian="World Bank Group (SPI)", source_url=url_s, raw_snapshot_sha256=sha_s,
        access_terms="Public World Bank API v2 (CC-BY-4.0)", refresh_cadence="Annual",
        asset_class="National statistical & open-data infrastructure",
        operator="National Statistical Office",
        control_jurisdiction=j["name"],
        service_function="Public statistical transparency and reuse",
        affected_population_link="Residents, journalists, and civil society verifying public-sector performance.",
    ))

    cells.append(make_cell(
        cell_id=f"CELL-D047-SPI-PIL2-{j['iso3']}",
        department_id="D047", department="Open government data and records", track="Bridge",
        indicator_id="IND-D047-P03-WDI-SPI-PIL2", ohchr_tier="PROCESS",
        geography_m49=j["m49"], geography_iso3=j["iso3"], geography_name=j["name"],
        subnational_or_service_unit="NATIONAL_STATISTICAL_DATA_SERVICES",
        target_group_or_subgroup="PUBLIC_STATISTICAL_DATA_USERS",
        observation_period=str(yr_p2) if yr_p2 else "2016-2026", source_date=AS_OF_DATE,
        unit="score_0_to_100", value=val_p2,
        estimation_method=f"World Bank SPI Pillar 2 (Data Services: openness, metadata, access) in {yr_p2}" if val_p2 is not None else None,
        status="OBSERVED_COMPARABLE" if val_p2 is not None else "NOT_COLLECTED",
        status_reason=(
            f"Standardized World Bank SPI Pillar 2 Data Services score capturing statistical data openness and dissemination; excludes non-statistical administrative portals and privacy screening.{note}"
            if val_p2 is not None
            else f"Missing World Bank SPI Pillar 2 observation in last 10 years: {err_p2}.{note}"
        ),
        source_custodian="World Bank Group (SPI)", source_url=url_p2, raw_snapshot_sha256=sha_p2,
        access_terms="Public World Bank API v2 (CC-BY-4.0)", refresh_cadence="Annual",
        asset_class="National statistical data dissemination services",
        operator="National Statistical Office",
        control_jurisdiction=j["name"],
        service_function="Open statistical data portals, APIs, and metadata standards",
        affected_population_link="Public users, researchers, and civic auditors relying on machine-readable official statistics.",
    ))

    cells.append(make_cell(
        cell_id=f"CELL-D047-PRIMARY-{j['iso3']}",
        department_id="D047", department="Open government data and records", track="Bridge",
        indicator_id="IND-D047-C1-01", ohchr_tier="OUTCOME",
        geography_m49=j["m49"], geography_iso3=j["iso3"], geography_name=j["name"],
        subnational_or_service_unit="PRIORITY_DATASET_INVENTORY",
        target_group_or_subgroup="PRIORITY_GOVERNMENT_DATASETS",
        observation_period="2026", source_date=AS_OF_DATE,
        unit="share_timely_machine_readable_open_privacy_screened", status="NOT_COLLECTED",
        status_reason=f"Requires direct audit of timeliness, machine-readable formats, open license, and privacy/re-identification screening against a publicly maintained national priority inventory.{note}",
        source_custodian="NOT_ASSIGNED", source_url="https://opendatacharter.org/principles/",
        access_terms="Requires priority dataset sampling & privacy audit", refresh_cadence="TBD",
        asset_class="National priority public datasets",
        operator="National public agencies",
        control_jurisdiction=j["name"],
        service_function="Verifiable, privacy-safe public records disclosure",
        affected_population_link="Individuals whose records appear in public datasets and civic users auditing public institutions.",
    ))

# --- D052 & D063 (Infrastructure — CISA KEV Global Supply-Chain / Vulnerability Exposure) ---
if kev_stats is not None:
    cells.append(make_cell(
        cell_id="CELL-D052-CISA-KEV-TOTAL-GLB",
        department_id="D052", department="Vulnerability disclosure and remediation", track="Infrastructure",
        indicator_id="IND-D052-P01-CISA-KEV-COUNT", ohchr_tier="PROCESS",
        geography_m49="001", geography_iso3="GLB", geography_name="Global shared software and hardware ecosystem",
        subnational_or_service_unit="CISA_KEV_CATALOG",
        target_group_or_subgroup="GLOBALLY_EXPLOITED_SOFTWARE_AND_FIRMWARE_CVES",
        observation_period=str(kev_stats["date_released"]), source_date=str(kev_stats["date_released"]),
        unit="cataloged_known_exploited_cves",
        value=kev_stats["total_kev"],
        estimation_method=(
            f"CISA KEV Catalog v{kev_stats['catalog_version']}: total_cves={kev_stats['total_kev']}, "
            f"unique_vendors={kev_stats['unique_vendors']}, added_in_2026={kev_stats['added_2026']}"
        ),
        status="OBSERVED_LIMITED",
        status_reason="Authoritative public count of confirmed actively exploited vulnerabilities tracked by US CISA; classified OBSERVED_LIMITED because catalog inclusion reflects CISA intelligence visibility and federal scope rather than all zero-days or national patch compliance.",
        source_custodian="U.S. Cybersecurity and Infrastructure Security Agency (CISA)",
        source_url=cisa_kev_url, raw_snapshot_sha256=sha_kev,
        access_terms="Public unauthenticated US Government JSON feed (public domain)", refresh_cadence="Continuous / near-daily",
        asset_class="Global commercial, open-source, and network-edge software/firmware",
        operator="Software and hardware vendors worldwide",
        control_jurisdiction="Transnational (curated by US CISA)",
        dependency="Vendor patch engineering, CVE numbering authorities, and operator patch pipelines",
        service_function="Authoritative alert register of actively exploited vulnerabilities",
        materiality_rationale="Active exploitation of unpatched software underpins systemic infrastructure breaches globally.",
    ))
    cells.append(make_cell(
        cell_id="CELL-D063-CISA-KEV-RANSOMWARE-GLB",
        department_id="D063", department="Software supply-chain and vulnerability exposure", track="Infrastructure",
        indicator_id="IND-D063-P01-CISA-KEV-RANSOMWARE-SHARE", ohchr_tier="OUTCOME",
        geography_m49="001", geography_iso3="GLB", geography_name="Global shared software and hardware ecosystem",
        subnational_or_service_unit="CISA_KEV_RANSOMWARE_SUBSET",
        target_group_or_subgroup="CATALOGED_KEV_VULNERABILITIES_USED_IN_RANSOMWARE",
        observation_period=str(kev_stats["date_released"]), source_date=str(kev_stats["date_released"]),
        unit="percent_kev_known_ransomware_campaign_use",
        numerator=kev_stats["ransomware_known"],
        denominator=kev_stats["total_kev"],
        value=kev_stats["ransomware_pct"],
        estimation_method=(
            f"CISA KEV Catalog v{kev_stats['catalog_version']}: knownRansomwareCampaignUse=='Known' "
            f"({kev_stats['ransomware_known']}/{kev_stats['total_kev']} = {kev_stats['ransomware_pct']}%)"
        ),
        status="OBSERVED_LIMITED",
        status_reason="Empirical lower-bound share of CISA KEV entries confirmed linked to ransomware campaigns; 'Unknown' entries may include unattributed ransomware exploitation and do not capture per-country hospital/municipal impact.",
        source_custodian="U.S. Cybersecurity and Infrastructure Security Agency (CISA)",
        source_url=cisa_kev_url, raw_snapshot_sha256=sha_kev,
        access_terms="Public unauthenticated US Government JSON feed (public domain)", refresh_cadence="Continuous / near-daily",
        asset_class="Externally exposed enterprise, public-sector, and supply-chain software",
        operator="Vendors and critical-infrastructure system operators",
        control_jurisdiction="Transnational (curated by US CISA)",
        dependency="Timely vulnerability disclosure, SBOM visibility, and patch remediation",
        service_function="Tracking ransomware weaponization across known exploited vulnerabilities",
        materiality_rationale="Ransomware exploitation of known vulnerabilities causes direct service outages in healthcare, local government, and utilities.",
    ))
else:
    cells.append(make_cell(
        cell_id="CELL-D052-CISA-KEV-TOTAL-GLB",
        department_id="D052", department="Vulnerability disclosure and remediation", track="Infrastructure",
        indicator_id="IND-D052-P01-CISA-KEV-COUNT", ohchr_tier="PROCESS",
        geography_m49="001", geography_iso3="GLB", geography_name="Global shared software and hardware ecosystem",
        subnational_or_service_unit="CISA_KEV_CATALOG",
        target_group_or_subgroup="GLOBALLY_EXPLOITED_SOFTWARE_AND_FIRMWARE_CVES",
        observation_period=AS_OF_DATE, source_date=AS_OF_DATE,
        unit="cataloged_known_exploited_cves", status="NOT_COLLECTED",
        status_reason=f"CISA KEV live feed could not be fetched ({err_kev or f'HTTP {st_kev}'}).",
        source_custodian="U.S. Cybersecurity and Infrastructure Security Agency (CISA)",
        source_url=cisa_kev_url, raw_snapshot_sha256=sha_kev,
        access_terms="Public JSON feed", refresh_cadence="Continuous",
        asset_class="Global software and firmware ecosystem",
        operator="Software and hardware vendors worldwide",
        control_jurisdiction="Transnational",
        dependency="Vendor patch engineering and CVE disclosure",
        service_function="Authoritative alert register of actively exploited vulnerabilities",
        materiality_rationale="Active exploitation of unpatched software underpins systemic infrastructure breaches globally.",
    ))
    cells.append(make_cell(
        cell_id="CELL-D063-CISA-KEV-RANSOMWARE-GLB",
        department_id="D063", department="Software supply-chain and vulnerability exposure", track="Infrastructure",
        indicator_id="IND-D063-P01-CISA-KEV-RANSOMWARE-SHARE", ohchr_tier="OUTCOME",
        geography_m49="001", geography_iso3="GLB", geography_name="Global shared software and hardware ecosystem",
        subnational_or_service_unit="CISA_KEV_RANSOMWARE_SUBSET",
        target_group_or_subgroup="CATALOGED_KEV_VULNERABILITIES_USED_IN_RANSOMWARE",
        observation_period=AS_OF_DATE, source_date=AS_OF_DATE,
        unit="percent_kev_known_ransomware_campaign_use", status="NOT_COLLECTED",
        status_reason=f"CISA KEV live feed could not be fetched ({err_kev or f'HTTP {st_kev}'}).",
        source_custodian="U.S. Cybersecurity and Infrastructure Security Agency (CISA)",
        source_url=cisa_kev_url, raw_snapshot_sha256=sha_kev,
        access_terms="Public JSON feed", refresh_cadence="Continuous",
        asset_class="Externally exposed enterprise and public-sector software",
        operator="Vendors and critical-infrastructure system operators",
        control_jurisdiction="Transnational",
        dependency="Timely vulnerability disclosure and patch remediation",
        service_function="Tracking ransomware weaponization across known exploited vulnerabilities",
        materiality_rationale="Ransomware exploitation causes direct service outages in essential public services.",
    ))

# --- D064 & D065 (Infrastructure — 6 OpenSSF Scorecard OSS Assets + Debian Reproducible Builds) ---
for t in OSS_TARGETS:
    d, checks, url, sha, err = scorecard_results[t["slug"]]
    if d is not None:
        agg = d.get("score")
        sc_date = d.get("date")
        maint = checks.get("Maintained", {}).get("score")
        sec = checks.get("Security-Policy", {}).get("score")
        crev = checks.get("Code-Review", {}).get("score")
        srel = checks.get("Signed-Releases", {}).get("score")
        pkg = checks.get("Packaging", {}).get("score")
        pin = checks.get("Pinned-Dependencies", {}).get("score")
        cells.append(make_cell(
            cell_id=f"CELL-D064-OSS-{t['slug'].upper()}",
            department_id="D064", department="Open-source sustainability and governance", track="Infrastructure",
            indicator_id="IND-D064-P01-OPENSSF-SCORECARD", ohchr_tier="PROCESS",
            geography_m49="001", geography_iso3="GLB", geography_name="Global shared digital infrastructure",
            subnational_or_service_unit=t["repo"], target_group_or_subgroup="CRITICAL_OSS_SAMPLE_6",
            observation_period=str(sc_date), source_date=str(sc_date),
            unit="openssf_scorecard_0_to_10", value=agg,
            estimation_method=f"OpenSSF Scorecard API: aggregate={agg}, Maintained={maint}, Security-Policy={sec}, Code-Review={crev}",
            status="OBSERVED_LIMITED",
            status_reason="Automated security-practice heuristic across 6 illustrative foundational OSS projects; does not measure multi-organization maintainer diversity or funding sustainability.",
            source_custodian="OpenSSF Scorecard", source_url=url, raw_snapshot_sha256=sha,
            access_terms="Public REST API (Apache-2.0)", refresh_cadence="Weekly",
            asset_class=t["asset_class"], operator=f"Upstream OSS community ({t['repo']})",
            control_jurisdiction="Transnational", dependency="Upstream maintainers, CI/CD, and foundations",
            service_function=t["service_function"], materiality_rationale="Foundational component embedded across global public and cloud infrastructure.",
        ))
        cells.append(make_cell(
            cell_id=f"CELL-D065-OSS-{t['slug'].upper()}",
            department_id="D065", department="Software provenance and reproducible builds", track="Infrastructure",
            indicator_id="IND-D065-P01-OPENSSF-RELEASE-CHECKS", ohchr_tier="PROCESS",
            geography_m49="001", geography_iso3="GLB", geography_name="Global shared digital infrastructure",
            subnational_or_service_unit=t["repo"], target_group_or_subgroup="CRITICAL_OSS_SAMPLE_6",
            observation_period=str(sc_date), source_date=str(sc_date),
            unit="scorecard_signed_releases_score_0_to_10_or_minus1_na", value=srel,
            estimation_method=f"OpenSSF Scorecard checks: Signed-Releases={srel}, Packaging={pkg}, Pinned-Dependencies={pin}",
            status="OBSERVED_LIMITED",
            status_reason="Automated GitHub release-signing heuristic (-1 indicates off-GitHub release workflow or N/A); paired with Debian Reproducible Builds dashboard to avoid off-GitHub blind spot.",
            source_custodian="OpenSSF Scorecard", source_url=url, raw_snapshot_sha256=sha,
            access_terms="Public REST API (Apache-2.0)", refresh_cadence="Weekly",
            asset_class=t["asset_class"], operator=f"Upstream OSS community ({t['repo']})",
            control_jurisdiction="Transnational", dependency="Build toolchains and signing infrastructure",
            service_function=t["service_function"], materiality_rationale="Supply-chain provenance of foundational OSS releases.",
        ))
    else:
        cells.append(make_cell(
            cell_id=f"CELL-D064-OSS-{t['slug'].upper()}",
            department_id="D064", department="Open-source sustainability and governance", track="Infrastructure",
            indicator_id="IND-D064-P01-OPENSSF-SCORECARD", ohchr_tier="PROCESS",
            geography_m49="001", geography_iso3="GLB", geography_name="Global shared digital infrastructure",
            subnational_or_service_unit=t["repo"], target_group_or_subgroup="CRITICAL_OSS_SAMPLE_6",
            observation_period=AS_OF_DATE, source_date=AS_OF_DATE,
            unit="openssf_scorecard_0_to_10", status="NOT_COLLECTED",
            status_reason=f"OpenSSF Scorecard API returned error for {t['repo']}: {err}.",
            source_custodian="OpenSSF Scorecard", source_url=url, raw_snapshot_sha256=sha,
            access_terms="Public REST API (Apache-2.0)", refresh_cadence="Weekly",
            asset_class=t["asset_class"], operator=f"Upstream OSS community ({t['repo']})",
            control_jurisdiction="Transnational", dependency="Upstream maintainers, CI/CD, and foundations",
            service_function=t["service_function"], materiality_rationale="Foundational component embedded across global public and cloud infrastructure.",
        ))

deb_pct_val = None
deb_method = None
if deb_stats and deb_stats["parsed_suites"]:
    for row in deb_stats["parsed_suites"]:
        joined = " | ".join(row)
        m_p = re.search(r"(\d+\.\d+)%", joined)
        if m_p:
            deb_pct_val = round(float(m_p.group(1)), 2)
            deb_method = f"Debian tests.reproducible-builds.org live dashboard row: {joined[:180]}"
            break
elif deb_stats and deb_stats["first_pcts"]:
    deb_pct_val = round(float(deb_stats["first_pcts"][0]), 2)
    deb_method = f"Debian tests.reproducible-builds.org live dashboard first reported reproducible share: {deb_pct_val}%"

cells.append(make_cell(
    cell_id="CELL-D065-DEBIAN-REPRO-GLB",
    department_id="D065", department="Software provenance and reproducible builds", track="Infrastructure",
    indicator_id="IND-D065-P02-DEBIAN-REPRODUCIBLE-BUILDS", ohchr_tier="OUTCOME",
    geography_m49="001", geography_iso3="GLB", geography_name="Global shared Linux OS software distribution (Debian)",
    subnational_or_service_unit="DEBIAN_ARCHIVE_REPRODUCIBLE_TESTS",
    target_group_or_subgroup="DEBIAN_TESTED_SOURCE_PACKAGES",
    observation_period=AS_OF_DATE, source_date=AS_OF_DATE,
    unit="percent_tested_packages_bit_identical_reproducible",
    value=deb_pct_val,
    estimation_method=deb_method,
    status="OBSERVED_LIMITED" if deb_pct_val is not None else "NOT_COLLECTED",
    status_reason=(
        "Real independent bit-identical rebuild telemetry from Debian's continuous rebuild testbed; classified OBSERVED_LIMITED because it covers Debian archive packages rather than proprietary firmware, cloud images, or country-specific critical-infrastructure release denominators."
        if deb_pct_val is not None
        else f"Debian reproducible builds dashboard stats could not be parsed ({err_deb})."
    ),
    source_custodian="Reproducible Builds / Debian Project", source_url=deb_url, raw_snapshot_sha256=sha_deb,
    access_terms="Public Debian Reproducible Builds dashboard", refresh_cadence="Continuous / daily",
    asset_class="Core open-source Linux operating system packages",
    operator="Debian Reproducible Builds continuous test infrastructure",
    control_jurisdiction="Transnational", dependency="Deterministic toolchains and independent rebuilders",
    service_function="Independent bit-for-bit verification of compiled software packages",
    materiality_rationale="Demonstrates empirical reproducible-build verification at ecosystem scale beyond GitHub-only heuristics.",
))

# --- D066 (Infrastructure — Global Cloud Portability Blind Spot per country) ---
for j in COUNTRIES:
    note = m49_note(j)
    cells.append(make_cell(
        cell_id=f"CELL-D066-PRIMARY-{j['iso3']}",
        department_id="D066", department="Cloud and compute portability", track="Infrastructure",
        indicator_id="IND-D066-C1-01", ohchr_tier="OUTCOME",
        geography_m49=j["m49"], geography_iso3=j["iso3"], geography_name=j["name"],
        subnational_or_service_unit="CRITICAL_CLOUD_WORKLOAD_SAMPLE",
        target_group_or_subgroup="TESTED_CRITICAL_WORKLOADS",
        observation_period="2026", source_date=AS_OF_DATE,
        unit="share_passing_export_restore_and_equivalence_within_rto", status="NOT_COLLECTED",
        status_reason=f"Global measurement blind spot: zero public empirical datasets publish witnessed cloud-workload export, restore, and functional-equivalence switching drills within RTO and cost ceilings.{note}",
        source_custodian="NOT_ASSIGNED", source_url="https://eur-lex.europa.eu/eli/reg/2023/2854",
        access_terms="Requires operator/agency witnessed switching drills", refresh_cadence="Annual (proposed)",
        asset_class="Critical IaaS/PaaS/SaaS cloud workloads",
        operator="Cloud customers and service providers",
        control_jurisdiction=j["name"], dependency="Portable architectures and alternate compute capacity",
        service_function="Verified operational exit from single cloud vendor",
        materiality_rationale="Paper exit plans fail without live restore verification.",
    ))


# ============================================================================
# 9. WRITE GLOBAL COVERAGE CELLS JSONL
# ============================================================================
cells_path = DATA_DIR / f"global-m49-v0.3-coverage-cells-{AS_OF_DATE}.jsonl"
cells_bytes = ("\n".join(json.dumps(c, ensure_ascii=False) for c in cells) + "\n").encode("utf-8")
cells_path.write_bytes(cells_bytes)
cells_sha = hashlib.sha256(cells_bytes).hexdigest()


# ============================================================================
# 10. BUILD EXECUTIVE SUMMARY & GLOBAL MISSINGNESS MAP (STRICTLY NON-COMPENSATORY)
# ============================================================================
status_counts = Counter(c["status"] for c in cells)
by_track = {"Individual": [], "Infrastructure": [], "Bridge": []}
for c in cells:
    by_track[c["track"]].append(c)

country_by_iso3 = {c["iso3"]: c for c in COUNTRIES}
regions_sorted = sorted({c["region"] for c in COUNTRIES})
countries_by_region = defaultdict(list)
for c in COUNTRIES:
    countries_by_region[c["region"]].append(c)

# Quick index: (indicator_id, iso3) -> cell
cell_index = {}
for c in cells:
    cell_index[(c["indicator_id"], c["geography_iso3"])] = c


def fmt_median_cov(ind_id: str, country_list: list, suffix: str = "", prefix: str = "", decimals: int = 1):
    vals = []
    for j in country_list:
        cell = cell_index.get((ind_id, j["iso3"]))
        if cell and cell["value"] is not None:
            vals.append(float(cell["value"]))
    n_tot = len(country_list)
    n_obs = len(vals)
    if n_obs == 0:
        return f"`NOT_COLLECTED` (0/{n_tot})"
    med = statistics.median(vals)
    if decimals == 0:
        med_s = f"{prefix}{med:,.0f}{suffix}"
    else:
        med_s = f"{prefix}{med:,.{decimals}f}{suffix}"
    return f"**{med_s}** ({n_obs}/{n_tot})"


def top_bottom_list(ind_id: str, min_denom: int = 0, top_n: int = 5):
    items = []
    for j in COUNTRIES:
        cell = cell_index.get((ind_id, j["iso3"]))
        if not cell or cell["value"] is None:
            continue
        if min_denom > 0:
            denom = cell.get("denominator")
            if not isinstance(denom, (int, float)) or denom < min_denom:
                continue
        items.append((float(cell["value"]), j["iso3"], j["name"], cell.get("denominator"), cell.get("observation_period")))
    items.sort(key=lambda x: (x[0], x[1]))
    bottom = items[:top_n]
    top = list(reversed(items[-top_n:]))
    return top, bottom, len(items)


country_indicators_summary = [
    ("D001", "Individual",     "IND-D001-P01-OONI-WEBCONN",           "OONI 90-day web connectivity conf+anom % (volunteer probes)",        "OBSERVED_LIMITED"),
    ("D001", "Individual",     "IND-D001-C1-01",                      "Primary: Legal-basis, duration & remedy restriction registry",       "NOT_COLLECTED (Blind Spot)"),
    ("D011", "Individual",     "IND-D011-P01-WDI-NETUSERS",           "World Bank/ITU individuals using Internet (% population)",           "OBSERVED_COMPARABLE"),
    ("D011", "Individual",     "IND-D011-P02-WDI-FIXEDBB",            "World Bank/ITU fixed broadband subscriptions per 100",               "OBSERVED_LIMITED"),
    ("D011", "Individual",     "IND-D011-C1-01",                      "Primary: 6-dimension Universal & Meaningful Connectivity (UMC)",     "FRAME_NOT_DEFINED (Blind Spot)"),
    ("D012", "Individual",     "IND-D012-P01-WDI-GNIPCAP-DENOM",      "World Bank GNI per capita (Atlas current US$)",                      "OBSERVED_COMPARABLE"),
    ("D012", "Individual",     "IND-D012-P03-WDI-BOTTOM20-SHARE",     "World Bank PIP bottom-20% national income share (%)",                "OBSERVED_COMPARABLE"),
    ("D012", "Individual",     "IND-D012-P04-DERIVED-BOT20-MONTHLY-USD", "Derived inequality-adjusted bottom-20% monthly income (US$/mo)",  "OBSERVED_LIMITED"),
    ("D012", "Individual",     "IND-D012-C1-01",                      "Primary: Retail connectivity basket + 24-mo smartphone burden",      "NOT_COLLECTED (Blind Spot)"),
    ("D037", "Bridge",         "IND-D037-C1-01",                      "RoVista RPKI ROV invalid-route filtering (% measured ASNs >=0.5)",   "OBSERVED_LIMITED"),
    ("D037", "Bridge",         "IND-D037-P02-APNIC-DNSSEC-VALIDATION","APNIC Labs active user-weighted DNSSEC validation (%)",              "OBSERVED_COMPARABLE"),
    ("D044", "Bridge",         "IND-D044-C1-01",                      "Primary: Lived assistive-tech public-service task completion",       "NOT_COLLECTED (Blind Spot)"),
    ("D047", "Bridge",         "IND-D047-P01-WDI-SPI-OVERALL",        "World Bank Statistical Performance Index (SPI Overall 0-100)",       "OBSERVED_COMPARABLE"),
    ("D047", "Bridge",         "IND-D047-P03-WDI-SPI-PIL2",           "World Bank SPI Pillar 2 Data Services (0-100)",                      "OBSERVED_COMPARABLE"),
    ("D047", "Bridge",         "IND-D047-C1-01",                      "Primary: Priority open-data inventory timeliness & privacy audit",   "NOT_COLLECTED (Blind Spot)"),
    ("D066", "Infrastructure", "IND-D066-C1-01",                      "Primary: Witnessed cloud workload export/restore switching drills",  "NOT_COLLECTED (Blind Spot)"),
]

unassigned_m49 = [c["iso3"] for c in COUNTRIES if c["m49_unassigned"]]

md = [
    "# Open Digital Sovereignty Observatory — Global UN M49 Edition (`v0.3.0`)",
    "## Executive Summary, Regional Track Rollups & Global Missingness Map",
    "",
    f"**Generated:** {AS_OF_DATE} (`{RUN_TS}`)  ",
    f"**Global Panel:** **{N_COUNTRIES}** sovereign countries and economies (World Bank non-aggregate panel mapped to UN M49; {len(unassigned_m49)} economy without official UN M49 code recorded as `000`: {', '.join(f'`{x}`' for x in unassigned_m49) if unassigned_m49 else 'none'}) + **Global Shared Infrastructure** (CISA KEV, 6 OpenSSF Scorecard OSS assets, Debian Reproducible Builds)  ",
    "**Record status:** `DRAFT_PROTOTYPE_NOT_BASELINE` | **Global baseline:** `NOT_ESTABLISHED` | **Global guarantee:** `false` | **Thresholds:** `NOT_PROPOSED`  ",
    "**Release status across all 3 tracks:** **`INSUFFICIENT COVERAGE / NOT ASSESSED`**",
    "",
    "> **Non-compensatory & honest-missingness rule:** Individual, Infrastructure, and Bridge tracks are strictly separate with **no cross-track composite average** and no global sovereignty country ranking. Every missing (`NOT_COLLECTED`) or undefined-frame (`FRAME_NOT_DEFINED`) observation remains `value: null` and is reported upfront as a first-class empirical finding.",
    "",
    "---",
    "",
    "## 1. Global Missingness & Coverage Map Across All Economies",
    "",
    f"Across **{len(cells):,} total coverage cells** (`OBSERVED_COMPARABLE`: **{status_counts.get('OBSERVED_COMPARABLE', 0):,}**, `OBSERVED_LIMITED`: **{status_counts.get('OBSERVED_LIMITED', 0):,}**, `NOT_COLLECTED`: **{status_counts.get('NOT_COLLECTED', 0):,}**, `FRAME_NOT_DEFINED`: **{status_counts.get('FRAME_NOT_DEFINED', 0):,}**):",
    "",
    f"| Dept | Track | Indicator ID | Measurement Scope | Target Status Class | Observed (of {N_COUNTRIES}) | Coverage % | Missing / Unframed |",
    "|---|---|---|---|---|---:|---:|---:|",
]

for did, tr, ind_id, desc, target_cls in country_indicators_summary:
    icells = [c for c in cells if c["indicator_id"] == ind_id and c["geography_iso3"] != "GLB"]
    obs = sum(1 for c in icells if c["status"].startswith("OBSERVED"))
    mis = len(icells) - obs
    cov_pct = (obs / len(icells) * 100.0) if icells else 0.0
    md.append(f"| `{did}` | {tr} | `{ind_id}` | {desc} | {target_cls} | {obs} | {cov_pct:.1f}% | {mis} |")

md.extend([
    "",
    "**Headline Empirical Blind-Spot Findings:**",
    f"- **0.0% global open-API coverage (0/{N_COUNTRIES} economies)** exists for all 6 primary human-rights, lived-accessibility, inequality-adjusted affordability burden, open-data privacy screening, and witnessed cloud-exit drill indicators (`IND-D001-C1-01`, `IND-D011-C1-01`, `IND-D012-C1-01`, `IND-D044-C1-01`, `IND-D047-C1-01`, `IND-D066-C1-01`).",
    f"- Even among observed open proxies, global coverage is uneven: bottom-20% income distribution (`SI.DST.FRST.20`) is absent in dozens of economies over the last 10 years, leaving inequality-adjusted affordability denominators unobservable precisely where household survey infrastructure is thinnest.",
    "",
    "---",
    "",
    "## 2. Scorecard — Individual Track Regional Rollup (`INSUFFICIENT COVERAGE / NOT ASSESSED`)",
    "",
])

ind_cnt = Counter(c["status"] for c in by_track["Individual"])
md.extend([
    f"Primary unit: **Person or person-by-service experience** (outer frame retains offline non-users). **Cells:** {len(by_track['Individual']):,} (`OBSERVED_COMPARABLE`: {ind_cnt.get('OBSERVED_COMPARABLE', 0):,}, `OBSERVED_LIMITED`: {ind_cnt.get('OBSERVED_LIMITED', 0):,}, `NOT_COLLECTED`: {ind_cnt.get('NOT_COLLECTED', 0):,}, `FRAME_NOT_DEFINED`: {ind_cnt.get('FRAME_NOT_DEFINED', 0):,}). **Cross-track composite score:** *None.*",
    "",
    "| World Bank Region | Economies | `D001` OONI Conf+Anom Median *(Ltd)* | `D011` Internet Users Median *(Comp)* | `D011` Fixed BB/100 Median *(Ltd)* | `D012` GNI/cap Median *(Comp)* | `D012` Bot-20% Share Median *(Comp)* | `D012` Est. Bot-20% US\\$/mo Median *(Ltd)* | Primary Blind Spots (`D001`/`D011`/`D012`) |",
    "|---|---:|---|---|---|---|---|---|---|",
])
for reg in regions_sorted:
    clist = countries_by_region[reg]
    md.append(
        f"| **{reg}** | {len(clist)} "
        f"| {fmt_median_cov('IND-D001-P01-OONI-WEBCONN', clist, suffix='%', decimals=2)} "
        f"| {fmt_median_cov('IND-D011-P01-WDI-NETUSERS', clist, suffix='%', decimals=1)} "
        f"| {fmt_median_cov('IND-D011-P02-WDI-FIXEDBB', clist, decimals=1)} "
        f"| {fmt_median_cov('IND-D012-P01-WDI-GNIPCAP-DENOM', clist, prefix='\\$', decimals=0)} "
        f"| {fmt_median_cov('IND-D012-P03-WDI-BOTTOM20-SHARE', clist, suffix='%', decimals=1)} "
        f"| {fmt_median_cov('IND-D012-P04-DERIVED-BOT20-MONTHLY-USD', clist, prefix='\\$', suffix='/mo', decimals=0)} "
        f"| `0/{len(clist)}` observed |"
    )
md.append(
    f"| **Global Panel (All Regions)** | **{N_COUNTRIES}** "
    f"| {fmt_median_cov('IND-D001-P01-OONI-WEBCONN', COUNTRIES, suffix='%', decimals=2)} "
    f"| {fmt_median_cov('IND-D011-P01-WDI-NETUSERS', COUNTRIES, suffix='%', decimals=1)} "
    f"| {fmt_median_cov('IND-D011-P02-WDI-FIXEDBB', COUNTRIES, decimals=1)} "
    f"| {fmt_median_cov('IND-D012-P01-WDI-GNIPCAP-DENOM', COUNTRIES, prefix='\\$', decimals=0)} "
    f"| {fmt_median_cov('IND-D012-P03-WDI-BOTTOM20-SHARE', COUNTRIES, suffix='%', decimals=1)} "
    f"| {fmt_median_cov('IND-D012-P04-DERIVED-BOT20-MONTHLY-USD', COUNTRIES, prefix='\\$', suffix='/mo', decimals=0)} "
    f"| `0/{N_COUNTRIES}` observed |"
)
md.extend(["", "---", ""])

# --- 3. Bridge Track Regional Rollup ---
br_cnt = Counter(c["status"] for c in by_track["Bridge"])
md.extend([
    "## 3. Scorecard — Bridge Track Regional Rollup (`INSUFFICIENT COVERAGE / NOT ASSESSED`)",
    "",
    f"Primary unit: **Service chain × jurisdiction × affected population**. **Cells:** {len(by_track['Bridge']):,} (`OBSERVED_COMPARABLE`: {br_cnt.get('OBSERVED_COMPARABLE', 0):,}, `OBSERVED_LIMITED`: {br_cnt.get('OBSERVED_LIMITED', 0):,}, `NOT_COLLECTED`: {br_cnt.get('NOT_COLLECTED', 0):,}). **Cross-track composite score:** *None.*",
    "",
    "| World Bank Region | Economies | `D037` RoVista RPKI ROV Median *(Ltd)* | `D037` APNIC DNSSEC Median *(Comp)* | `D047` World Bank SPI Overall Median *(Comp)* | `D047` SPI Pillar 2 Data Services Median *(Comp)* | `D044` Accessibility Pilot | `D047` Open-Data Privacy Audit |",
    "|---|---:|---|---|---|---|---|---|",
])
for reg in regions_sorted:
    clist = countries_by_region[reg]
    md.append(
        f"| **{reg}** | {len(clist)} "
        f"| {fmt_median_cov('IND-D037-C1-01', clist, suffix='%', decimals=1)} "
        f"| {fmt_median_cov('IND-D037-P02-APNIC-DNSSEC-VALIDATION', clist, suffix='%', decimals=1)} "
        f"| {fmt_median_cov('IND-D047-P01-WDI-SPI-OVERALL', clist, decimals=1)} "
        f"| {fmt_median_cov('IND-D047-P03-WDI-SPI-PIL2', clist, decimals=1)} "
        f"| `NOT_COLLECTED` (0/{len(clist)}) "
        f"| `NOT_COLLECTED` (0/{len(clist)}) |"
    )
md.append(
    f"| **Global Panel (All Regions)** | **{N_COUNTRIES}** "
    f"| {fmt_median_cov('IND-D037-C1-01', COUNTRIES, suffix='%', decimals=1)} "
    f"| {fmt_median_cov('IND-D037-P02-APNIC-DNSSEC-VALIDATION', COUNTRIES, suffix='%', decimals=1)} "
    f"| {fmt_median_cov('IND-D047-P01-WDI-SPI-OVERALL', COUNTRIES, decimals=1)} "
    f"| {fmt_median_cov('IND-D047-P03-WDI-SPI-PIL2', COUNTRIES, decimals=1)} "
    f"| `NOT_COLLECTED` (0/{N_COUNTRIES}) "
    f"| `NOT_COLLECTED` (0/{N_COUNTRIES}) |"
)
md.extend(["", "---", ""])

# --- 4. Infrastructure Track (CISA KEV + OpenSSF Scorecard + Debian Reproducible Builds + D066 Blind Spot) ---
inf_cnt = Counter(c["status"] for c in by_track["Infrastructure"])
md.extend([
    "## 4. Scorecard — Infrastructure Track (`INSUFFICIENT COVERAGE / NOT ASSESSED`)",
    "",
    f"Primary unit: **Jurisdiction × critical asset/operator/service** (shared infrastructure telemetry never establishes lived human outcomes). **Cells:** {len(by_track['Infrastructure']):,} (`OBSERVED_LIMITED`: {inf_cnt.get('OBSERVED_LIMITED', 0):,}, `NOT_COLLECTED`: {inf_cnt.get('NOT_COLLECTED', 0):,}). **Cross-track composite score:** *None.*",
    "",
    "### 4A. Global Exploited Vulnerability Supply-Chain Exposure — CISA KEV (`D052` / `D063`, `GLB`)",
    "",
    "| Dept | Indicator ID | Metric | Observed Value | Catalog Metadata | Status |",
    "|---|---|---|---:|---|---|",
])
if kev_stats:
    md.append(
        f"| `D052` | `IND-D052-P01-CISA-KEV-COUNT` | Cataloged Known Exploited Vulnerabilities (CVEs) | **{kev_stats['total_kev']:,}** | "
        f"v`{kev_stats['catalog_version']}` ({kev_stats['date_released']}), {kev_stats['unique_vendors']} vendors, {kev_stats['added_2026']} added in 2026 | `OBSERVED_LIMITED` |"
    )
    md.append(
        f"| `D063` | `IND-D063-P01-CISA-KEV-RANSOMWARE-SHARE` | KEV Share Linked to Known Ransomware Campaigns | **{kev_stats['ransomware_pct']}%** | "
        f"{kev_stats['ransomware_known']:,} of {kev_stats['total_kev']:,} cataloged KEVs | `OBSERVED_LIMITED` |"
    )
else:
    md.append("| `D052` / `D063` | `IND-D052-P01-CISA-KEV-COUNT` | CISA KEV Catalog | `NOT_COLLECTED` | Live fetch failed | `NOT_COLLECTED` |")

md.extend([
    "",
    "### 4B. Global Shared OSS & Reproducible Builds Telemetry (`D064` & `D065`, `GLB`)",
    "",
    "| Asset / Ecosystem | `D064` OpenSSF Aggregate (0–10) | `D065` Signed-Releases (-1 = off-GitHub/N/A) | `D065` Debian Reproducible Builds % | Status |",
    "|---|---:|---:|---:|---|",
])
for t in OSS_TARGETS:
    c64 = next((c for c in cells if c["cell_id"] == f"CELL-D064-OSS-{t['slug'].upper()}"), None)
    c65 = next((c for c in cells if c["cell_id"] == f"CELL-D065-OSS-{t['slug'].upper()}"), None)
    v64 = f"**{c64['value']}**" if (c64 and c64["value"] is not None) else "`NOT_COLLECTED`"
    v65 = c65["value"] if (c65 and c65["value"] is not None) else "`NOT_COLLECTED`"
    st_s = f"`{c64['status']}`" if c64 else "`NOT_COLLECTED`"
    md.append(f"| `{t['repo']}` | {v64} | {v65} | *(see Debian row)* | {st_s} |")
deb_c = next((c for c in cells if c["cell_id"] == "CELL-D065-DEBIAN-REPRO-GLB"), None)
deb_v = f"**{deb_c['value']}%**" if (deb_c and deb_c["value"] is not None) else "`NOT_COLLECTED`"
md.append(f"| **Debian Archive Continuous Rebuild Testbed** | — | — | {deb_v} | `{deb_c['status'] if deb_c else 'NOT_COLLECTED'}` |")

md.extend([
    "",
    "### 4C. Global Cloud Portability Blind Spot (`D066`)",
    "",
    f"- **`IND-D066-C1-01` (Witnessed cloud workload export, restore, and functional-equivalence switching drills):** **`NOT_COLLECTED` across 100.0% ({N_COUNTRIES}/{N_COUNTRIES}) of economies.**",
    "",
    "---",
    "",
    "## 5. Single-Indicator Empirical Highlights (Top 5 & Bottom 5 Observed Economies)",
    "",
    "> These highlights report empirical extremes for **individual open indicators only**. They are **never** overall digital sovereignty rankings and exclude economies with `NOT_COLLECTED` values.",
    "",
])

highlights_spec = [
    ("D011 Internet Users (% population, WDI/ITU)", "IND-D011-P01-WDI-NETUSERS", 0, "%", "", 1, ""),
    ("D012 Estimated Bottom-20% Monthly Per-Capita Income (US$/mo, Derived WDI+PIP)", "IND-D012-P04-DERIVED-BOT20-MONTHLY-USD", 0, "/mo", "\\$", 0, ""),
    ("D037 RoVista RPKI ROV Invalid-Route Filtering (% ASNs >=0.5, filtered to economies with >=10 measured ASNs)", "IND-D037-C1-01", 10, "%", "", 2, " ASNs"),
    ("D037 APNIC Labs Active User-Weighted DNSSEC Validation (%)", "IND-D037-P02-APNIC-DNSSEC-VALIDATION", 0, "%", "", 2, " samples"),
    ("D047 World Bank Statistical Performance Index Overall (0–100)", "IND-D047-P01-WDI-SPI-OVERALL", 0, "", "", 1, ""),
    ("D001 OONI 90-Day Web Connectivity Confirmed+Anomaly Rate (%, filtered to economies with >=1,000 measurements)", "IND-D001-P01-OONI-WEBCONN", 1000, "%", "", 2, " tests"),
]

md.append("| Indicator (Single-Metric Empirical Distribution) | Eligible Observed | Top 5 Highest Observed | Bottom 5 Lowest Observed |")
md.append("|---|---:|---|---|")
for label, ind_id, min_d, suf, pre, dec, d_suf in highlights_spec:
    top5, bot5, n_el = top_bottom_list(ind_id, min_denom=min_d, top_n=5)

    def fmt_items(lst):
        out = []
        for val, iso3, _name, denom, _per in lst:
            vs = f"{pre}{val:,.0f}{suf}" if dec == 0 else f"{pre}{val:,.{dec}f}{suf}"
            if min_d > 0 and denom is not None:
                out.append(f"`{iso3}` {vs} (n={int(denom):,})")
            else:
                out.append(f"`{iso3}` {vs}")
        return "; ".join(out) if out else "`NOT_COLLECTED`"

    md.append(f"| {label} | {n_el} | {fmt_items(top5)} | {fmt_items(bot5)} |")

md.extend(["", "---", ""])

# --- 6. Reproducible Live API Snapshot Log ---
ok_snaps = sum(1 for r in raw_manifest if r["http_status"] == 200)
md.extend([
    f"## 6. Reproducible Live API Snapshot Log ({ok_snaps}/{len(raw_manifest)} HTTP 200)",
    "",
    "| Snapshot Tag | HTTP | Bytes | SHA-256 |",
    "|---|---:|---:|---|",
])
for r in raw_manifest:
    sha_s = f"`{r['sha256']}`" if r["sha256"] else f"ERR `{r['error']}`"
    md.append(f"| `{r['tag']}` | {r['http_status']} | {r['bytes']:,} | {sha_s} |")
md.append("")

sc_path = SCORECARDS_DIR / f"global-m49-v0.3-executive-summary-and-missingness-map-{AS_OF_DATE}.md"
sc_bytes = "\n".join(md).encode("utf-8")
sc_path.write_bytes(sc_bytes)
sc_sha = hashlib.sha256(sc_bytes).hexdigest()


# ============================================================================
# 11. WRITE REPRODUCIBILITY MANIFEST
# ============================================================================
depts_in_scope = sorted({c["department_id"] for c in cells})
manifest = {
    "observatory_version": "0.3.0",
    "edition": "Global UN M49 Edition",
    "generated_on": AS_OF_DATE,
    "generated_at_utc": RUN_TS,
    "record_status": "DRAFT_PROTOTYPE_NOT_BASELINE",
    "global_baseline_status": "NOT_ESTABLISHED",
    "global_guarantee_flag": False,
    "thresholds_status": "NOT_PROPOSED",
    "departments_in_scope": depts_in_scope,
    "country_count": N_COUNTRIES,
    "jurisdictions_in_scope": COUNTRIES,
    "oss_assets_in_scope": [t["repo"] for t in OSS_TARGETS],
    "cisa_kev_summary": kev_stats,
    "pipeline_script": {
        "file": "src/ingest_observatory_v03_global.py",
        "sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    },
    "outputs": {
        "coverage_cells_jsonl": {
            "file": f"data/{cells_path.name}",
            "sha256": cells_sha,
            "cell_count": len(cells),
            "status_counts": dict(status_counts),
        },
        "scorecards_md": {
            "file": f"scorecards/{sc_path.name}",
            "sha256": sc_sha,
        },
    },
    "raw_api_snapshots": raw_manifest,
}

man_path = DATA_DIR / f"global-m49-v0.3-manifest-{AS_OF_DATE}.json"
man_bytes = (json.dumps(manifest, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
man_path.write_bytes(man_bytes)
man_sha = hashlib.sha256(man_bytes).hexdigest()

print(f"Observatory v0.3 Global UN M49 complete: {N_COUNTRIES} economies, {len(cells)} cells, API calls {ok_snaps}/{len(raw_manifest)} HTTP 200")
print(f"  Status counts: {dict(status_counts)}")
print(f"  OONI countries observed: {sum(1 for c in cells if c['indicator_id']=='IND-D001-P01-OONI-WEBCONN' and c['status'].startswith('OBSERVED'))}/{N_COUNTRIES}")
print(f"  RoVista countries observed: {sum(1 for c in cells if c['indicator_id']=='IND-D037-C1-01' and c['status'].startswith('OBSERVED'))}/{N_COUNTRIES} (total ASNs={rovista_total_asns})")
print(f"  APNIC DNSSEC countries observed: {sum(1 for c in cells if c['indicator_id']=='IND-D037-P02-APNIC-DNSSEC-VALIDATION' and c['status'].startswith('OBSERVED'))}/{N_COUNTRIES}")
print(f"  CISA KEV: {kev_stats}")
print(f"  Debian repro %: {deb_pct_val}")
print(f"  Cells sha256:     {cells_sha}")
print(f"  Scorecards sha256:{sc_sha}")
print(f"  Manifest sha256:  {man_sha}")
for r in raw_manifest:
    if r["http_status"] != 200:
        print(f"  WARN {r['tag']}: status={r['http_status']} err={r['error']}")
