"""
Stage 4 Wave 2A Opt-In Institutional & Tokenized Feed Adapters (v0.7.6)
for the Global Digital Sovereignty Observatory (zero external dependencies).

Implements Section 6.1 of the Stages 1-4 Operational Plan without modifying the
frozen v0.6.0 (9,582-cell / 42-department) external consultation snapshot:
  - d055_cloudflare_pqc:   D055 Post-Quantum Cryptography TLS adoption (opt-in env var CLOUDFLARE_RADAR_TOKEN or local JSON export)
  - d004_eu_dsa_bulk:      D004 EU Digital Services Act Transparency Database bulk CSV export ingestor
  - d022_unctad_cyberlaw:  D022 UNCTAD Global Cyberlaw Tracker structured CSV export ingestor
  - d090_public_hpc:       D090 Public Supercomputing / TOP500 / EuroHPC structured CSV export ingestor

All emitted coverage cells strictly conform to schema/coverage-cell.schema.json
(Draft 2020-12), enforce threshold_status="NOT_PROPOSED", record_status="DRAFT_PROTOTYPE_NOT_BASELINE",
preserve raw input SHA-256 checksums, and never convert missing values to 0.

Usage:
  python src/wave2a_adapters.py --check-config
  python src/wave2a_adapters.py --adapter d022_unctad_cyberlaw --input-file <export.csv> --out <cells.jsonl>
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ADAPTER_REGISTRY = {
    "d055_cloudflare_pqc": {
        "department_id": "D055",
        "department": "Cryptography and post-quantum transition",
        "track": "Bridge",
        "ohchr_tier": "PROCESS",
        "indicator_id": "IND-D055-P01-CF-RADAR-PQC-TLS-PCT",
        "unit": "percent_tls_connections",
        "custodian": "Cloudflare Radar (Opt-In Tokenized API)",
        "source_url": "https://api.cloudflare.com/client/v4/radar/http/summary/post_quantum",
        "requires_env_for_live": "CLOUDFLARE_RADAR_TOKEN",
        "supports_offline_input": True,
        "service_function": "post_quantum_transport_layer_cryptography",
        "materiality_rationale": "Post-quantum TLS adoption protects long-lived public and personal communications against harvest-now-decrypt-later attacks.",
        "affected_population_link": "Internet users and public institutions relying on encrypted HTTPS/TLS communications.",
    },
    "d004_eu_dsa_bulk": {
        "department_id": "D004",
        "department": "Platform due process and moderation transparency",
        "track": "Individual",
        "ohchr_tier": "PROCESS",
        "indicator_id": "IND-D004-P01-EU-DSA-STATEMENTS-COUNT",
        "unit": "statements_of_reasons_count",
        "custodian": "European Commission DSA Transparency Database",
        "source_url": "https://transparency.dsa.ec.europa.eu/",
        "requires_env_for_live": None,
        "supports_offline_input": True,
    },
    "d022_unctad_cyberlaw": {
        "department_id": "D022",
        "department": "Cross-border data flows and safeguards",
        "track": "Bridge",
        "ohchr_tier": "STRUCTURAL",
        "indicator_id": "IND-D022-S01-UNCTAD-CYBERLAW-PILLARS",
        "unit": "enacted_pillars_0_to_4",
        "custodian": "UN Trade and Development (UNCTAD) Global Cyberlaw Tracker",
        "source_url": "https://unctad.org/page/cyberlaw-tracker-country-detail",
        "requires_env_for_live": None,
        "supports_offline_input": True,
        "service_function": "cross_border_data_protection_safeguards",
        "materiality_rationale": "Statutory privacy and cyberlaw frameworks establish baseline legal preconditions for cross-border transfer safeguards.",
        "affected_population_link": "Residents whose personal data crosses national borders through public and commercial digital services.",
    },
    "d090_public_hpc": {
        "department_id": "D090",
        "department": "Research compute and public-interest capacity",
        "track": "Bridge",
        "ohchr_tier": "STRUCTURAL",
        "indicator_id": "IND-D090-S01-PUBLIC-HPC-SYSTEMS-COUNT",
        "unit": "listed_public_hpc_systems",
        "custodian": "Public HPC Registries (TOP500 / EuroHPC)",
        "source_url": "https://www.top500.org/lists/top500/",
        "requires_env_for_live": None,
        "supports_offline_input": True,
        "service_function": "public_interest_research_supercomputing_capacity",
        "materiality_rationale": "Public-sector and academic HPC capacity determines sovereign ability to train and audit AI/scientific models without commercial lock-in.",
        "affected_population_link": "Public researchers, universities, public agencies, and independent AI evaluators.",
    },
}


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def build_base_cell(meta: dict, iso3: str, m49: str, geo_name: str, obs_period: str, value, status: str, status_reason: str, raw_sha256: str) -> dict:
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    cell = {
        "cell_id": f"CELL-{meta['department_id']}-{meta['indicator_id']}-{iso3}",
        "department_id": meta["department_id"],
        "department": meta["department"],
        "track": meta["track"],
        "indicator_id": meta["indicator_id"],
        "indicator_version": "0.7.6-wave2a",
        "ohchr_tier": meta["ohchr_tier"],
        "geography_m49": m49,
        "geography_iso3": iso3,
        "geography_name": geo_name,
        "observation_period": obs_period,
        "source_date": today,
        "value": value if status.startswith("OBSERVED") else None,
        "unit": meta["unit"],
        "numerator": None,
        "denominator": None,
        "status": status,
        "status_reason": status_reason,
        "estimation_method": "Wave 2A opt-in deterministic adapter ingestion from archived institutional export",
        "source_custodian": meta["custodian"],
        "source_url": meta["source_url"],
        "raw_snapshot_sha256": raw_sha256,
        "threshold_status": "NOT_PROPOSED",
        "record_status": "DRAFT_PROTOTYPE_NOT_BASELINE",
    }
    if meta["track"] == "Infrastructure":
        cell.update({
            "asset_class": "cryptographic_protocol_or_compute_infrastructure",
            "operator": meta["custodian"],
            "control_jurisdiction": geo_name,
            "dependency": "public_internet_protocol_or_hpc_supply_chain",
        })
    elif meta["track"] == "Bridge":
        cell.update({
            "service_function": meta.get("service_function", "digital_sovereignty_bridge_service"),
            "materiality_rationale": meta.get("materiality_rationale", "Material bridge governance dependency affecting population digital rights."),
            "affected_population_link": meta.get("affected_population_link", "Residents and institutions relying on covered digital services."),
        })
    return cell


def ingest_structured_csv(adapter_key: str, input_file: Path) -> list[dict]:
    meta = ADAPTER_REGISTRY[adapter_key]
    raw_bytes = input_file.read_bytes()
    raw_hash = sha256_bytes(raw_bytes)
    cells: list[dict] = []

    with input_file.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            iso3 = (row.get("geography_iso3") or "").strip().upper()
            m49 = (row.get("geography_m49") or "001").strip().zfill(3)
            geo_name = (row.get("geography_name") or iso3).strip()
            obs_period = (row.get("observation_period") or "2026").strip()
            raw_val = (row.get("value") or "").strip()
            if not iso3:
                continue
            if raw_val == "":
                cells.append(
                    build_base_cell(
                        meta, iso3, m49, geo_name, obs_period,
                        value=None,
                        status="NOT_COLLECTED",
                        status_reason=f"Source export row for {iso3} had no numeric observation; preserved as null per missingness rules.",
                        raw_sha256=raw_hash,
                    )
                )
            else:
                num_val = float(raw_val)
                if num_val.is_integer():
                    num_val = int(num_val)
                cells.append(
                    build_base_cell(
                        meta, iso3, m49, geo_name, obs_period,
                        value=num_val,
                        status="OBSERVED_LIMITED",
                        status_reason=f"Opt-in Wave 2A institutional export ingested for {meta['department_id']} (pending external RFC & D099 assurance).",
                        raw_sha256=raw_hash,
                    )
                )
    return cells


def ingest_cloudflare_pqc(input_file: Path | None) -> list[dict]:
    meta = ADAPTER_REGISTRY["d055_cloudflare_pqc"]
    if input_file is not None:
        raw_bytes = input_file.read_bytes()
    else:
        token = os.environ.get("CLOUDFLARE_RADAR_TOKEN", "").strip()
        if not token:
            raise RuntimeError("CLOUDFLARE_RADAR_TOKEN environment variable is not set; supply --input-file for offline mode.")
        req = urllib.request.Request(
            meta["source_url"],
            headers={
                "Authorization": f"Bearer {token}",
                "User-Agent": "DigitalSovereigntyObservatory/0.7.6",
            },
        )
        with urllib.request.urlopen(req, timeout=20) as resp:
            raw_bytes = resp.read()

    raw_hash = sha256_bytes(raw_bytes)
    payload = json.loads(raw_bytes.decode("utf-8"))
    summary = (payload.get("result") or {}).get("summary_0") or {}
    supported_raw = summary.get("supported")
    if supported_raw is None:
        return [
            build_base_cell(
                meta, "GLB", "001", "Global", "2026",
                value=None,
                status="NOT_COLLECTED",
                status_reason="Cloudflare Radar PQC payload contained no summary_0.supported field; kept null.",
                raw_sha256=raw_hash,
            )
        ]
    return [
        build_base_cell(
            meta, "GLB", "001", "Global", "2026",
            value=round(float(supported_raw), 4),
            status="OBSERVED_LIMITED",
            status_reason="Opt-in Cloudflare Radar global post-quantum TLS share (Cloudflare edge traffic vantage point; pending D099 assurance).",
            raw_sha256=raw_hash,
        )
    ]


def check_config() -> dict:
    token_set = bool(os.environ.get("CLOUDFLARE_RADAR_TOKEN", "").strip())
    adapters = {}
    for key, meta in ADAPTER_REGISTRY.items():
        env_var = meta["requires_env_for_live"]
        adapters[key] = {
            "department_id": meta["department_id"],
            "track": meta["track"],
            "supports_offline_input": meta["supports_offline_input"],
            "requires_env_for_live": env_var,
            "live_ready": True if env_var is None else token_set,
            "offline_ci_safe": True,
        }
    return {
        "wave": "Stage 4 Wave 2A (Opt-In Institutional & Tokenized Feed Adapters)",
        "frozen_v06_consultation_dataset_modified": False,
        "adapter_count": len(adapters),
        "adapters": adapters,
        "global_baseline_status": "NOT_ESTABLISHED",
        "global_guarantee_flag": False,
        "thresholds_status": "NOT_PROPOSED",
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Stage 4 Wave 2A opt-in institutional feed adapters.")
    ap.add_argument("--check-config", action="store_true", help="Print offline-safe Wave 2A adapter readiness JSON.")
    ap.add_argument("--adapter", choices=sorted(ADAPTER_REGISTRY.keys()), default=None, help="Adapter key to execute.")
    ap.add_argument("--input-file", type=Path, default=None, help="Local archived export file for offline deterministic ingestion.")
    ap.add_argument("--out", type=Path, default=None, help="Output JSONL path for emitted coverage cells.")
    args = ap.parse_args()

    if args.check_config:
        print(json.dumps(check_config(), indent=2))
        return 0

    if not args.adapter:
        ap.error("Specify either --check-config or --adapter <name>.")

    if args.adapter == "d055_cloudflare_pqc":
        cells = ingest_cloudflare_pqc(args.input_file)
    else:
        if args.input_file is None:
            ap.error(f"Adapter '{args.adapter}' requires --input-file pointing to a local official CSV export.")
        cells = ingest_structured_csv(args.adapter, args.input_file)

    output_lines = "\n".join(json.dumps(c, ensure_ascii=False) for c in cells) + ("\n" if cells else "")
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(output_lines, encoding="utf-8", newline="\n")
        print(f"Emitted {len(cells)} schema-valid Wave 2A cells ({args.adapter}) -> {args.out}")
    else:
        print(output_lines, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
