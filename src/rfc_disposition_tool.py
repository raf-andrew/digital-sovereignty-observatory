"""
Public RFC Disposition & Custodian Right-of-Reply Validator and Markdown Renderer
for the Global Digital Sovereignty Observatory (zero external dependencies).

Validates machine-readable JSONL disposition logs against
schema/rfc-disposition-entry.schema.json governance rules, verifies pre-consultation
blank-template integrity, enforces COI disclosure and immutable-snapshot rules, and
optionally renders a deterministic Markdown accountability table.

Usage:
  python src/rfc_disposition_tool.py --validate rfc/rfc-disposition-log-template-v0.7.0.jsonl
  python src/rfc_disposition_tool.py --validate <log.jsonl> --json
  python src/rfc_disposition_tool.py --validate <log.jsonl> --render-md <out.md>
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCHEMA_PATH = REPO_ROOT / "schema" / "rfc-disposition-entry.schema.json"

REQUIRED_FIELDS = [
    "comment_id",
    "received_utc",
    "github_issue_url",
    "reviewer_label",
    "coi_sector",
    "target_department_or_schema",
    "issue_category",
    "summary",
    "ruling",
    "rationale",
    "target_release",
]

ALLOWED_FIELDS = set(REQUIRED_FIELDS) | {"snapshot_immutability_preserved"}

COI_SECTORS = {
    "CIVIL_SOCIETY",
    "ACADEMIC_RESEARCH",
    "DISABLED_PERSONS_ORG",
    "CUSTODIAN_OR_NSO",
    "TECHNICAL_STANDARDS",
    "INDUSTRY_VENDOR",
    "INDEPENDENT_EXPERT",
    "UNDECLARED_FLAGGED",
}

ISSUE_CATEGORIES = {
    "METHODOLOGY",
    "MISSINGNESS_OR_DENOMINATOR",
    "CUSTODIAN_RIGHT_OF_REPLY",
    "ACCESSIBILITY_D044",
    "REPRODUCIBILITY_OR_DATA_BUG",
    "GOVERNANCE_OR_COI",
    "SCOPE_OR_THRESHOLD",
}

RULINGS = {"OPEN", "ACCEPT", "REVISE", "DEFER", "CONFLICTING_SOURCES"}

RE_COMMENT_ID = re.compile(r"^(RFC|ROR)-[0-9]{4}-[0-9]{3,}$")
RE_UTC = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z$")
RE_GH_URL = re.compile(
    r"^https://github\.com/raf-andrew/digital-sovereignty-observatory/(issues|pull)/[0-9]+(#issuecomment-[0-9]+)?$"
)
RE_TARGET = re.compile(r"^(D(00[1-9]|0[1-9][0-9]|100)|SCHEMA|GOVERNANCE|EXPLORER|CROSS_CUTTING)$")
RE_RELEASE = re.compile(r"^(v[0-9]+\.[0-9]+\.[0-9]+(-[a-z0-9.-]+)?|DEFERRED_TO_STAGE_[234]|PENDING_TRIAGE)$")


def validate_disposition_log(log_path: Path) -> dict:
    errors: list[str] = []
    entries: list[dict] = []
    header: dict | None = None
    seen_ids: set[str] = set()

    if not log_path.exists():
        return {"passed": False, "status": "FILE_NOT_FOUND", "errors": [f"Missing file: {log_path}"]}

    raw_lines = [ln for ln in log_path.read_text(encoding="utf-8").splitlines() if ln.strip()]
    if not raw_lines:
        return {"passed": False, "status": "EMPTY_FILE", "errors": ["JSONL file has zero lines (header required)."]}

    for idx, line in enumerate(raw_lines, start=1):
        try:
            obj = json.loads(line)
        except json.JSONDecodeError as exc:
            errors.append(f"Line {idx}: invalid JSON ({exc})")
            continue

        if idx == 1 and obj.get("_template_header") is True:
            header = obj
            if header.get("global_baseline_status") != "NOT_ESTABLISHED":
                errors.append("Header global_baseline_status must be NOT_ESTABLISHED.")
            if header.get("global_guarantee_flag") is not False:
                errors.append("Header global_guarantee_flag must be false.")
            if header.get("thresholds_status") != "NOT_PROPOSED":
                errors.append("Header thresholds_status must be NOT_PROPOSED.")
            continue

        # Validate external consultation / Right-of-Reply entry
        extra_keys = sorted(set(obj.keys()) - ALLOWED_FIELDS)
        if extra_keys:
            errors.append(f"Line {idx}: unknown additionalProperties not allowed: {extra_keys}")
        for req in REQUIRED_FIELDS:
            if req not in obj or obj[req] in (None, ""):
                errors.append(f"Line {idx}: missing required field '{req}'")
        if errors and any(f"Line {idx}:" in e for e in errors):
            continue

        cid = str(obj["comment_id"])
        if cid in seen_ids:
            errors.append(f"Line {idx}: duplicate comment_id '{cid}'")
        seen_ids.add(cid)

        if not RE_COMMENT_ID.match(cid):
            errors.append(f"Line {idx}: invalid comment_id '{cid}' (expected RFC-YYYY-NNN or ROR-YYYY-NNN)")
        if not RE_UTC.match(str(obj["received_utc"])):
            errors.append(f"Line {idx}: invalid received_utc '{obj['received_utc']}'")
        if not RE_GH_URL.match(str(obj["github_issue_url"])):
            errors.append(f"Line {idx}: invalid github_issue_url '{obj['github_issue_url']}'")
        if len(str(obj["reviewer_label"]).strip()) < 2:
            errors.append(f"Line {idx}: reviewer_label too short")
        if obj["coi_sector"] not in COI_SECTORS:
            errors.append(f"Line {idx}: invalid coi_sector '{obj['coi_sector']}'")
        if not RE_TARGET.match(str(obj["target_department_or_schema"])):
            errors.append(f"Line {idx}: invalid target_department_or_schema '{obj['target_department_or_schema']}'")
        if obj["issue_category"] not in ISSUE_CATEGORIES:
            errors.append(f"Line {idx}: invalid issue_category '{obj['issue_category']}'")
        if len(str(obj["summary"]).strip()) < 10:
            errors.append(f"Line {idx}: summary must be at least 10 characters")
        if obj["ruling"] not in RULINGS:
            errors.append(f"Line {idx}: invalid ruling '{obj['ruling']}'")
        if len(str(obj["rationale"]).strip()) < 15:
            errors.append(f"Line {idx}: rationale must be at least 15 characters")
        if not RE_RELEASE.match(str(obj["target_release"])):
            errors.append(f"Line {idx}: invalid target_release '{obj['target_release']}'")
        if "snapshot_immutability_preserved" in obj and obj["snapshot_immutability_preserved"] is not True:
            errors.append(f"Line {idx}: snapshot_immutability_preserved MUST be true (archived snapshots are immutable)")

        entries.append(obj)

    if header is None:
        errors.append("Line 1 must be a _template_header governance metadata record.")

    ruling_counts = Counter(e["ruling"] for e in entries)
    coi_counts = Counter(e["coi_sector"] for e in entries)
    passed = len(errors) == 0
    if not passed:
        status = "INVALID"
    elif len(entries) == 0:
        status = "VALID_EMPTY_PRE_CONSULTATION"
    else:
        status = "VALID_WITH_EXTERNAL_ENTRIES"

    return {
        "passed": passed,
        "status": status,
        "log_file": str(log_path),
        "rfc_id": header.get("rfc_id") if header else None,
        "entry_count": len(entries),
        "ruling_counts": dict(ruling_counts),
        "coi_sector_counts": dict(coi_counts),
        "errors": errors,
        "entries": entries,
    }


def render_markdown(result: dict) -> str:
    rfc_id = result.get("rfc_id") or "DS-RFC-VS9-v0.2.0"
    entries = result.get("entries") or []
    lines = [
        f"# Public RFC Disposition & Right-of-Reply Log — `{rfc_id}`",
        "",
        f"**Validation Status:** `{result['status']}`  ",
        f"**Logged External Entries:** `{len(entries)}`  ",
        "**Governance Guardrails:** `global_baseline_status: NOT_ESTABLISHED` · `global_guarantee_flag: false` · `thresholds_status: NOT_PROPOSED`",
        "",
        "| Comment ID | Date (UTC) | GitHub Issue | Reviewer / Affiliation | COI Sector | Target | Category | Ruling | Rationale & Target Release |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    if not entries:
        lines.append("| *(none yet — awaiting external consultation submissions)* | — | — | — | — | — | — | — | — |")
    else:
        for e in entries:
            def esc(val: object) -> str:
                return str(val).replace("|", "\\|").replace("\n", " ").strip()
            lines.append(
                f"| `{esc(e['comment_id'])}` | `{esc(e['received_utc'])}` | {esc(e['github_issue_url'])} | "
                f"{esc(e['reviewer_label'])} | `{esc(e['coi_sector'])}` | `{esc(e['target_department_or_schema'])}` | "
                f"`{esc(e['issue_category'])}` | **`{esc(e['ruling'])}`** | {esc(e['rationale'])} (`{esc(e['target_release'])}`) |"
            )
    return "\n".join(lines) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description="Validate and render Public RFC Disposition & Right-of-Reply JSONL logs.")
    ap.add_argument("--validate", type=Path, required=True, help="Path to RFC disposition JSONL log.")
    ap.add_argument("--json", action="store_true", help="Print machine-readable validation summary JSON.")
    ap.add_argument("--render-md", type=Path, default=None, help="Optional path to write rendered Markdown table.")
    args = ap.parse_args()

    res = validate_disposition_log(args.validate)
    if args.render_md and res["passed"]:
        args.render_md.write_text(render_markdown(res), encoding="utf-8", newline="\n")

    out = {k: v for k, v in res.items() if k != "entries"}
    if args.json:
        print(json.dumps(out, indent=2))
    else:
        print(f"RFC Disposition Validation: {out['status']} | passed={out['passed']} | entries={out['entry_count']} | errors={len(out['errors'])}")
        for err in out["errors"]:
            print(f"  ERROR: {err}")

    return 0 if res["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
