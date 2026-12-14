"""
Exact Zero-Dependency Krippendorff's Alpha Inter-Rater Reliability (IRR) Calculator
for Stage 4 Wave 2C Structured Legal & AI Governance Double-Coding (v0.8.0-staging).

Implements the exact coincidence-matrix formulation of Krippendorff (2011),
"Computing Krippendorff's Alpha-Reliability", supporting:
  - Nominal scale: delta^2(c, k) = 0 if c == k else 1
  - Ordinal scale: delta^2(c, k) = (sum_{g=c..k} n_g - (n_c + n_k)/2)^2
  - Missing values (None / null) per unit (only units with >= 2 non-null coder ratings
    enter the coincidence matrix, matching Krippendorff's exact rule).
  - Enforces the Wave 2C operational gate (default --min-alpha 0.80) and distinct
    blind coder IDs (coder_a_id != coder_b_id) when reading Wave 2C JSONL records.

Usage:
  python src/irr_krippendorff.py --input <coding.jsonl> --scale ordinal --min-alpha 0.80 --json
"""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Sequence


def compute_krippendorff_alpha(units: Sequence[Sequence[object]], scale: str = "ordinal") -> dict:
    if scale not in ("nominal", "ordinal"):
        raise ValueError(f"Unsupported scale: {scale!r} (must be 'nominal' or 'ordinal')")

    # Filter each unit to non-null ratings; exclude units with < 2 pairable ratings
    pairable_units = []
    for unit in units:
        vals = [v for v in unit if v is not None]
        if len(vals) >= 2:
            pairable_units.append(vals)

    if not pairable_units:
        return {
            "scale": scale,
            "units_total": len(units),
            "units_pairable": 0,
            "pairable_values_n": 0,
            "observed_disagreement": None,
            "expected_disagreement": None,
            "alpha": None,
            "warning": "insufficient_pairable_units",
        }

    # Build symmetric coincidence matrix o[c][k]
    o: dict[object, dict[object, float]] = defaultdict(lambda: defaultdict(float))
    all_vals_set = set()
    n_total = 0
    for vals in pairable_units:
        m_u = len(vals)
        n_total += m_u
        counts = Counter(vals)
        all_vals_set.update(counts.keys())
        denom = m_u - 1
        for c, nc in counts.items():
            if nc > 1:
                o[c][c] += (nc * (nc - 1)) / denom
            for k, nk in counts.items():
                if c != k:
                    o[c][k] += (nc * nk) / denom

    if scale == "ordinal":
        categories = sorted(all_vals_set)
    else:
        categories = sorted(all_vals_set, key=lambda x: str(x))

    # Marginals n_c = sum_k o[c][k]
    marginals = {c: sum(o[c][k] for k in categories) for c in categories}

    # Difference function delta^2(c, k)
    idx_map = {c: i for i, c in enumerate(categories)}

    def delta_sq(c: object, k: object) -> float:
        if c == k:
            return 0.0
        if scale == "nominal":
            return 1.0
        i, j = idx_map[c], idx_map[k]
        lo, hi = (i, j) if i < j else (j, i)
        rank_sum = sum(marginals[categories[g]] for g in range(lo, hi + 1)) - (marginals[c] + marginals[k]) / 2.0
        return rank_sum * rank_sum

    d_o = 0.0
    d_e = 0.0
    for c in categories:
        for k in categories:
            if c == k:
                continue
            w = delta_sq(c, k)
            d_o += o[c][k] * w
            d_e += marginals[c] * marginals[k] * w

    d_o = d_o / n_total
    d_e = d_e / (n_total * (n_total - 1))

    warning = None
    if d_e == 0.0:
        alpha = 1.0 if d_o == 0.0 else 0.0
        warning = "zero_variance_uniform_coding"
    else:
        alpha = 1.0 - (d_o / d_e)

    return {
        "scale": scale,
        "units_total": len(units),
        "units_pairable": len(pairable_units),
        "pairable_values_n": n_total,
        "categories": categories,
        "observed_disagreement": round(d_o, 6),
        "expected_disagreement": round(d_e, 6),
        "alpha": round(alpha, 6),
        "warning": warning,
    }


def evaluate_wave2c_jsonl(path: Path, scale: str, min_alpha: float) -> dict:
    units: list[list[object]] = []
    errors: list[str] = []
    for idx, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip():
            continue
        rec = json.loads(line)
        if rec.get("_template_header") is True:
            continue
        if "coder_a_code" in rec and "coder_b_code" in rec:
            if rec.get("coder_a_id") == rec.get("coder_b_id"):
                errors.append(f"Line {idx}: coder_a_id and coder_b_id MUST be distinct independent coders")
            units.append([rec.get("coder_a_code"), rec.get("coder_b_code")])
        elif "ratings" in rec and isinstance(rec["ratings"], list):
            units.append(rec["ratings"])
        else:
            errors.append(f"Line {idx}: expected (coder_a_code, coder_b_code) or ratings list")

    res = compute_krippendorff_alpha(units, scale=scale)
    alpha = res["alpha"]
    passed = (len(errors) == 0) and (alpha is not None) and (alpha >= min_alpha)
    res.update({
        "min_alpha_gate": min_alpha,
        "passed": passed,
        "errors": errors,
    })
    return res


def main() -> int:
    ap = argparse.ArgumentParser(description="Compute exact Krippendorff's alpha (nominal or ordinal) for Wave 2C double-coding.")
    ap.add_argument("--input", type=Path, required=True, help="JSONL file of double-coding records.")
    ap.add_argument("--scale", choices=["nominal", "ordinal"], default="ordinal", help="Measurement scale.")
    ap.add_argument("--min-alpha", type=float, default=0.80, help="Minimum Krippendorff alpha required to pass gate (default 0.80).")
    ap.add_argument("--json", action="store_true", help="Print JSON output.")
    args = ap.parse_args()

    out = evaluate_wave2c_jsonl(args.input, scale=args.scale, min_alpha=args.min_alpha)
    if args.json:
        print(json.dumps(out, indent=2))
    else:
        print(
            f"Krippendorff's Alpha ({out['scale']}): alpha={out['alpha']} | gate>={out['min_alpha_gate']} | "
            f"passed={out['passed']} | pairable_units={out['units_pairable']}/{out['units_total']} | errors={len(out['errors'])}"
        )
        for err in out["errors"]:
            print(f"  ERROR: {err}")

    return 0 if out["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
