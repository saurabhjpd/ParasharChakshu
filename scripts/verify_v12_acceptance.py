"""Independent V12 Acceptance Guard (Shodashvarga 16 divisions + 56 W1 + zero-silent-defaults)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from parashar.astrocore.varga_concordance import VARGA_CONCORDANCE_MAP, evaluate_varga_concordance

ROOT = Path(__file__).resolve().parents[1]
V12_DIR = ROOT / "src" / "parashar" / "knowledge" / "classical" / "vargas"
W1_PATH = ROOT / "src" / "parashar" / "knowledge" / "bphs_waves" / "w1_vargas_ch06_08.json"
ALL_16 = ("D1", "D2", "D3", "D4", "D7", "D9", "D10", "D12", "D16", "D20", "D24", "D27", "D30", "D40", "D45", "D60")


def audit_v12(vargas_dir: Path = V12_DIR) -> tuple[dict[str, Any], int]:
    failures: list[str] = []
    if not vargas_dir.exists():
        return {"status": "FAILED", "failures": ["missing_v12_vargas_dir"]}, 1

    w1_ids = {str(r["id"]) for r in json.loads(W1_PATH.read_text(encoding="utf-8")).get("rules", [])}
    found_w1: set[str] = set()
    found_divs: set[str] = set()
    total_clauses = 0
    unapproved_scoring = 0
    unapproved_green = 0

    for p in sorted(vargas_dir.glob("*.json")):
        data = json.loads(p.read_text(encoding="utf-8"))
        for cl in data.get("clauses", []):
            total_clauses += 1
            if cl.get("scoring_eligibility") is True and cl.get("expert_review_status") != "APPROVED":
                unapproved_scoring += 1
            if cl.get("status") == "GREEN" and cl.get("expert_review_status") != "APPROVED":
                unapproved_green += 1
            lid = str(cl.get("legacy_w1_id") or "")
            if lid.startswith("BPHS-W1-"):
                found_w1.add(lid)
            if cl.get("varga_code") in ALL_16:
                found_divs.add(cl["varga_code"])

    missing_w1 = sorted(w1_ids - found_w1)
    missing_divs = sorted(set(ALL_16) - found_divs)
    if missing_w1:
        failures.append(f"missing_w1_records:{len(missing_w1)}")
    if missing_divs:
        failures.append(f"missing_divisions:{missing_divs}")
    if unapproved_scoring:
        failures.append(f"unapproved_scoring:{unapproved_scoring}")
    if unapproved_green:
        failures.append(f"unapproved_green:{unapproved_green}")

    # Verify zero silent defaults in concordance engine
    no_stab = evaluate_varga_concordance(
        {"varga.d9.h7_lord_strong": True, "bhava.7.bala_tier": "STRONG"},
        stability={},
    )["D9"]
    if no_stab.get("status") != "STABILITY_UNAVAILABLE":
        failures.append(f"silent_stability_default:{no_stab.get('status')}")

    no_d1 = evaluate_varga_concordance(
        {"varga.d9.h7_lord_strong": True},
        stability={"d9": 0.95},
    )["D9"]
    if no_d1.get("status") != "D1_UNAVAILABLE":
        failures.append(f"silent_d1_default:{no_d1.get('status')}")

    both_neg = evaluate_varga_concordance(
        {"varga.d9.h7_lord_strong": False, "bhava.7.bala_tier": "WEAK"},
        stability={"d9": 0.95},
    )["D9"]
    if both_neg.get("status") != "CONFIRMS_CAUTION":
        failures.append(f"both_negative_wrong:{both_neg.get('status')}")

    report = {
        "status": "READY_FOR_INDEPENDENT_REVIEW" if not failures else "FAILED",
        "v12_total_clauses": total_clauses,
        "w1_records_covered": len(found_w1),
        "w1_records_expected": len(w1_ids),
        "divisions_covered": len(found_divs),
        "concordance_divisions_supported": len(VARGA_CONCORDANCE_MAP),
        "unapproved_scoring": unapproved_scoring,
        "unapproved_green": unapproved_green,
        "failures": failures,
    }
    return report, (0 if not failures else 1)


def main() -> int:
    rep, code = audit_v12()
    print(json.dumps(rep, indent=2))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
