"""
Stage 3 D044 Participatory Accessibility Pilot Dossier & Small-Cell Privacy Validator
for the Global Digital Sovereignty Observatory (zero external dependencies).

Enforces schema/d044-pilot-dossier.schema.json invariants:
  - Zero PII stored (pii_stored == false) and synthetic test personas only.
  - Small-cell disability privacy threshold >= 10 (SUPPRESSED_FOR_PRIVACY when n < 10).
  - Minimum 30-day custodian right-of-reply window.
  - Zero global guarantee overclaims (global_guarantee_flag == false).
  - Strict PILOT_ASSURED promotion gate: non-null IRB ID, DPO co-lead organization,
    fair tester compensation, non-digital fallback verified, >=3 D099 blind verifiers,
    all 3 essential services, and all 5 accessibility modalities.
  - Optional --check-cells <jsonl> audit verifying that every subgroup D044 cell with
    denominator < 10 emits status == "SUPPRESSED_FOR_PRIVACY" and value is None.

Usage:
  python src/d044_dossier_validator.py --validate rfc/d044-pilot-dossier-template-v0.1.0.json
  python src/d044_dossier_validator.py --validate <dossier.json> --check-cells <cells.jsonl> --json
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

REQUIRED_FIELDS = [
    "dossier_id",
    "department_id",
    "track",
    "jurisdiction_m49",
    "jurisdiction_iso3",
    "pilot_status",
    "ethics_irb_approval_id",
    "dpo_co_lead_organization",
    "tester_compensation_confirmed",
    "synthetic_test_personas_only",
    "pii_stored",
    "small_cell_privacy_threshold",
    "services_tested",
    "modalities_tested",
    "non_digital_fallback_verified",
    "custodian_right_of_reply_window_days",
    "d099_blind_verifier_count",
    "threshold_status",
    "global_guarantee_flag",
]
ALLOWED_FIELDS = set(REQUIRED_FIELDS)

VALID_STATUSES = {
    "DRAFT_REQUIRES_ETHICS_AND_DPO_APPROVAL",
    "ETHICS_AND_DPO_APPROVED_IN_FIELD",
    "IN_CUSTODIAN_RIGHT_OF_REPLY",
    "IN_D099_BLIND_ASSURANCE",
    "PILOT_ASSURED",
}
VALID_SERVICES = {
    "public_health_or_social_benefits",
    "digital_identity_or_tax_filing",
    "official_public_emergency_alerts",
}
VALID_MODALITIES = {
    "visual_screen_reader",
    "auditory_caption_sign",
    "motor_keyboard_switch",
    "cognitive_plain_language",
    "non_digital_offline_fallback",
}
VALID_THRESHOLD_STATUSES = {"NOT_PROPOSED", "PROPOSED_FOR_CONSULTATION", "APPROVED"}

RE_DOSSIER_ID = re.compile(r"^D044-PILOT-[A-Z]{3}-[0-9]{4}-[0-9]{2}$")
RE_M49 = re.compile(r"^[0-9]{3}$")
RE_ISO3 = re.compile(r"^[A-Z]{3}$")


def validate_dossier(dossier_path: Path) -> dict:
    errors: list[str] = []
    if not dossier_path.exists():
        return {"passed": False, "status": "FILE_NOT_FOUND", "errors": [f"Missing dossier: {dossier_path}"]}

    try:
        obj = json.loads(dossier_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return {"passed": False, "status": "INVALID_JSON", "errors": [f"Invalid JSON: {exc}"]}

    if not isinstance(obj, dict):
        return {"passed": False, "status": "INVALID_TYPE", "errors": ["Dossier root must be a JSON object."]}

    extra = sorted(set(obj.keys()) - ALLOWED_FIELDS)
    if extra:
        errors.append(f"Unknown additionalProperties not allowed: {extra}")

    for field in REQUIRED_FIELDS:
        if field not in obj:
            errors.append(f"Missing required field: '{field}'")

    if errors:
        return {"passed": False, "status": "INVALID", "errors": errors}

    if not isinstance(obj["dossier_id"], str) or not RE_DOSSIER_ID.match(obj["dossier_id"]):
        errors.append(f"Invalid dossier_id: {obj['dossier_id']}")
    if obj["department_id"] != "D044":
        errors.append("department_id must be 'D044'")
    if obj["track"] != "Bridge":
        errors.append("track must be 'Bridge'")
    if not isinstance(obj["jurisdiction_m49"], str) or not RE_M49.match(obj["jurisdiction_m49"]):
        errors.append(f"Invalid jurisdiction_m49: {obj['jurisdiction_m49']}")
    if not isinstance(obj["jurisdiction_iso3"], str) or not RE_ISO3.match(obj["jurisdiction_iso3"]):
        errors.append(f"Invalid jurisdiction_iso3: {obj['jurisdiction_iso3']}")
    if obj["pilot_status"] not in VALID_STATUSES:
        errors.append(f"Invalid pilot_status: {obj['pilot_status']}")

    # Hard ethical & privacy invariants across all statuses
    if obj["synthetic_test_personas_only"] is not True:
        errors.append("synthetic_test_personas_only MUST be true")
    if obj["pii_stored"] is not False:
        errors.append("pii_stored MUST be false (zero disability PII allowed)")
    if obj["global_guarantee_flag"] is not False:
        errors.append("global_guarantee_flag MUST be false (bounded pilot never authorizes global guarantee)")
    if not isinstance(obj["small_cell_privacy_threshold"], int) or obj["small_cell_privacy_threshold"] < 10:
        errors.append("small_cell_privacy_threshold MUST be an integer >= 10")
    if not isinstance(obj["custodian_right_of_reply_window_days"], int) or obj["custodian_right_of_reply_window_days"] < 30:
        errors.append("custodian_right_of_reply_window_days MUST be an integer >= 30")
    if not isinstance(obj["d099_blind_verifier_count"], int) or obj["d099_blind_verifier_count"] < 0:
        errors.append("d099_blind_verifier_count MUST be a non-negative integer")
    if obj["threshold_status"] not in VALID_THRESHOLD_STATUSES:
        errors.append(f"Invalid threshold_status: {obj['threshold_status']}")

    services = obj["services_tested"]
    if not isinstance(services, list) or len(services) < 1 or len(services) != len(set(services)) or not set(services).issubset(VALID_SERVICES):
        errors.append("services_tested must be a unique non-empty subset of valid Stage 3 services")

    modalities = obj["modalities_tested"]
    if not isinstance(modalities, list) or len(modalities) < 1 or len(modalities) != len(set(modalities)) or not set(modalities).issubset(VALID_MODALITIES):
        errors.append("modalities_tested must be a unique non-empty subset of valid Stage 3 modalities")

    # Field recruitment / execution gate
    if obj["pilot_status"] != "DRAFT_REQUIRES_ETHICS_AND_DPO_APPROVAL":
        if not isinstance(obj["ethics_irb_approval_id"], str) or len(obj["ethics_irb_approval_id"].strip()) < 4:
            errors.append("Active or post-field pilot requires non-null ethics_irb_approval_id (min 4 chars)")
        if not isinstance(obj["dpo_co_lead_organization"], str) or len(obj["dpo_co_lead_organization"].strip()) < 3:
            errors.append("Active or post-field pilot requires non-null dpo_co_lead_organization (min 3 chars)")
        if obj["tester_compensation_confirmed"] is not True:
            errors.append("Active or post-field pilot requires tester_compensation_confirmed == true")

    # Strict PILOT_ASSURED promotion gate
    if obj["pilot_status"] == "PILOT_ASSURED":
        if obj["non_digital_fallback_verified"] is not True:
            errors.append("PILOT_ASSURED requires non_digital_fallback_verified == true")
        if obj["d099_blind_verifier_count"] < 3:
            errors.append("PILOT_ASSURED requires d099_blind_verifier_count >= 3 independent verifiers")
        if len(services) < 3:
            errors.append("PILOT_ASSURED requires all 3 essential public services tested")
        if len(modalities) < 5:
            errors.append("PILOT_ASSURED requires all 5 accessibility modalities tested")

    return {
        "passed": len(errors) == 0,
        "status": obj["pilot_status"] if len(errors) == 0 else "INVALID",
        "dossier_id": obj["dossier_id"],
        "errors": errors,
    }


def check_small_cell_privacy(cells_path: Path, threshold: int = 10) -> dict:
    errors: list[str] = []
    checked = 0
    suppressed = 0
    if not cells_path.exists():
        return {"passed": False, "cells_checked": 0, "suppressed_cells": 0, "errors": [f"Missing cells file: {cells_path}"]}

    for idx, line in enumerate(cells_path.read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip():
            continue
        cell = json.loads(line)
        checked += 1
        denom = cell.get("denominator")
        status = cell.get("status")
        value = cell.get("value")
        if status == "SUPPRESSED_FOR_PRIVACY":
            suppressed += 1
            if value is not None:
                errors.append(f"Line {idx} ({cell.get('cell_id')}): SUPPRESSED_FOR_PRIVACY cell MUST have value == null")
        if isinstance(denom, (int, float)) and denom < threshold:
            if status != "SUPPRESSED_FOR_PRIVACY" or value is not None:
                errors.append(
                    f"Line {idx} ({cell.get('cell_id')}): subgroup denominator {denom} < {threshold} "
                    f"MUST emit status='SUPPRESSED_FOR_PRIVACY' and value=null (got status={status!r}, value={value!r})"
                )

    return {
        "passed": len(errors) == 0,
        "cells_checked": checked,
        "suppressed_cells": suppressed,
        "privacy_threshold": threshold,
        "errors": errors,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Validate D044 Participatory Accessibility Pilot Dossiers and small-cell privacy masking.")
    ap.add_argument("--validate", type=Path, required=True, help="Path to D044 pilot dossier JSON.")
    ap.add_argument("--check-cells", type=Path, default=None, help="Optional JSONL file of D044 cells to audit for n < 10 privacy suppression.")
    ap.add_argument("--json", action="store_true", help="Emit JSON result.")
    args = ap.parse_args()

    dossier_res = validate_dossier(args.validate)
    cells_res = None
    overall = dossier_res["passed"]
    if args.check_cells is not None:
        thresh = 10
        if args.validate.exists():
            try:
                raw = json.loads(args.validate.read_text(encoding="utf-8"))
                if isinstance(raw.get("small_cell_privacy_threshold"), int):
                    thresh = max(10, raw["small_cell_privacy_threshold"])
            except Exception:
                pass
        cells_res = check_small_cell_privacy(args.check_cells, threshold=thresh)
        overall = overall and cells_res["passed"]

    out = {"passed": overall, "dossier": dossier_res}
    if cells_res is not None:
        out["small_cell_privacy"] = cells_res

    if args.json:
        print(json.dumps(out, indent=2))
    else:
        print(
            f"D044 Dossier Validation: {dossier_res['status']} | passed={overall} | "
            f"dossier_errors={len(dossier_res['errors'])}"
            + (f" | cells_checked={cells_res['cells_checked']} privacy_errors={len(cells_res['errors'])}" if cells_res else "")
        )
        for err in dossier_res["errors"]:
            print(f"  DOSSIER ERROR: {err}")
        if cells_res:
            for err in cells_res["errors"]:
                print(f"  PRIVACY ERROR: {err}")

    return 0 if overall else 1


if __name__ == "__main__":
    raise SystemExit(main())
