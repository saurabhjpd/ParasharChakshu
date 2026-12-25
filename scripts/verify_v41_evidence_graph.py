"""V41 Evidence Graph Guard — verifies 9 conflict types, duplicate suppression & Rahu-Rahu H6 coexistence."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, get_args

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

from parashar.knowledge.evidence_graph_v41 import (
    ConflictType,
    EvidenceItem,
    classify_evidence_conflicts,
)


def run_guard() -> dict[str, Any]:
    checks: dict[str, dict[str, Any]] = {}

    def rec(name: str, ok: bool, detail: Any) -> None:
        checks[name] = {"pass": bool(ok), "detail": detail}

    ctypes = set(get_args(ConflictType))
    rec("conflict_types_9", len(ctypes) == 9, sorted(ctypes))

    items = [
        EvidenceItem(rule_id="BPHS-RA-RA-H6", book_code="BPHS", polarity="SUPPORT", domain="career", event="promotion", payload_sha256="aaa"),
        EvidenceItem(rule_id="DD-RA-RA-H6", book_code="DD", polarity="CAUTION", domain="health", event=None, payload_sha256="bbb"),
        EvidenceItem(rule_id="DUP-RA-RA-H6", book_code="BPHS", polarity="SUPPORT", domain="career", event="promotion", payload_sha256="aaa"),
    ]
    conflicts = classify_evidence_conflicts(items)
    found = {c.conflict_type for c in conflicts}
    rec("duplicate_evidence_detected", "DUPLICATE_EVIDENCE" in found, sorted(found))
    rec("different_domain_coexistence_detected", "DIFFERENT_DOMAIN_COEXISTENCE" in found, sorted(found))

    wdir = REPO_ROOT / "docs/v36_2_v43"
    for num in range(31, 36):
        matches = list(wdir.glob(f"{num}_*.xlsx"))
        rec(f"workbook_{num}_present", len(matches) == 1, matches[0].name if matches else "MISSING")

    ok = all(c["pass"] for c in checks.values())
    return {"guard": "V41", "status": "PASS" if ok else "FAIL", "checks": checks}


if __name__ == "__main__":
    res = run_guard()
    print(json.dumps(res, indent=2))
    sys.exit(0 if res["status"] == "PASS" else 1)
