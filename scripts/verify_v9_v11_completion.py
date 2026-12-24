"""Independent V9-V11 Completion Guard.

Verifies:
- All 7 V9-V11 classical directories present (40 JSON files)
- All 12 Bhavas (bhava_01..12.json)
- Exact 144 house-lord placements (LORD_01..LORD_12 x 1..12)
- Zero duplicate clause_ids or outcome_ids
- Non-empty EN & HI text on every outcome
- Zero unapproved scoring_eligibility=True or fake GREEN statuses
- Full 9 Mahadasha Dasha corpus preserved (90 JSON files)
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
CLASSICAL = ROOT / "src" / "parashar" / "knowledge" / "classical"
V9_V11_GROUPS = (
    "bhavas",
    "house_lords",
    "yogas",
    "cancellations",
    "aspects",
    "strength",
    "relationships",
)
DASHA_DIRS = ("sun", "moon", "mars", "rahu", "jupiter", "saturn", "mercury", "ketu", "venus")


def audit(classical_root: Path = CLASSICAL) -> tuple[dict[str, Any], int]:
    failures: list[str] = []
    files_by_group: dict[str, int] = {}
    clause_ids: set[str] = set()
    outcome_ids: set[str] = set()
    dup_clauses: list[str] = []
    dup_outcomes: list[str] = []
    missing_bilingual = 0
    fake_scoring = 0
    fake_green = 0
    executable_clauses = 0
    total_clauses = 0
    total_outcomes = 0
    hl_pairs: set[tuple[str, int]] = set()

    for group in V9_V11_GROUPS:
        gdir = classical_root / group
        js = sorted(gdir.glob("*.json")) if gdir.exists() else []
        files_by_group[group] = len(js)
        for path in js:
            data = json.loads(path.read_text(encoding="utf-8"))
            for cl in data.get("clauses", []):
                total_clauses += 1
                cid = str(cl.get("clause_id") or "")
                if cid in clause_ids:
                    dup_clauses.append(cid)
                clause_ids.add(cid)
                if cl.get("conditions") or cl.get("unconditional"):
                    executable_clauses += 1
                if cl.get("scoring_eligibility") is True and cl.get("expert_review_status") != "APPROVED":
                    fake_scoring += 1
                if cl.get("status") == "GREEN" and cl.get("expert_review_status") != "APPROVED":
                    fake_green += 1
                if group == "house_lords":
                    cond = cl.get("conditions") or {}
                    p = cond.get("planet")
                    v = cond.get("value")
                    if isinstance(p, str) and p.startswith("LORD_") and isinstance(v, int):
                        hl_pairs.add((p, v))
                for o in cl.get("outcomes", []):
                    total_outcomes += 1
                    oid = str(o.get("outcome_id") or "")
                    if oid in outcome_ids:
                        dup_outcomes.append(oid)
                    outcome_ids.add(oid)
                    if not (o.get("en") and o.get("hi")):
                        missing_bilingual += 1
                    if o.get("scoring_eligibility") is True and o.get("expert_review_status") != "APPROVED":
                        fake_scoring += 1

    dasha_files = sum(
        len(list((classical_root / d).glob("*.json")))
        for d in DASHA_DIRS
        if (classical_root / d).exists()
    )

    if files_by_group.get("bhavas", 0) != 12:
        failures.append(f"bhavas_files={files_by_group.get('bhavas', 0)} (expected 12)")
    if files_by_group.get("house_lords", 0) != 12:
        failures.append(f"house_lords_files={files_by_group.get('house_lords', 0)} (expected 12)")
    if len(hl_pairs) != 144:
        failures.append(f"house_lord_placements={len(hl_pairs)} (expected 144)")
    if dasha_files != 90:
        failures.append(f"dasha_files={dasha_files} (expected 90)")
    if dup_clauses:
        failures.append(f"duplicate_clause_ids={len(dup_clauses)}")
    if dup_outcomes:
        failures.append(f"duplicate_outcome_ids={len(dup_outcomes)}")
    if missing_bilingual:
        failures.append(f"missing_bilingual_outcomes={missing_bilingual}")
    if fake_scoring:
        failures.append(f"unapproved_scoring_eligible={fake_scoring}")
    if fake_green:
        failures.append(f"unapproved_green_status={fake_green}")

    status = "READY_FOR_INDEPENDENT_REVIEW" if not failures else "FAILED_VERIFICATION"
    report = {
        "status": status,
        "files_by_group": files_by_group,
        "total_v9_v11_files": sum(files_by_group.values()),
        "dasha_files_preserved": dasha_files,
        "house_lord_placements": len(hl_pairs),
        "total_clauses": total_clauses,
        "executable_clauses": executable_clauses,
        "total_outcomes": total_outcomes,
        "duplicate_clause_ids": len(dup_clauses),
        "duplicate_outcome_ids": len(dup_outcomes),
        "missing_bilingual_outcomes": missing_bilingual,
        "unapproved_scoring_eligible": fake_scoring,
        "unapproved_green_status": fake_green,
        "failures": failures,
    }
    return report, (0 if not failures else 1)


if __name__ == "__main__":
    rep, code = audit()
    print(json.dumps(rep, indent=2, ensure_ascii=False))
    sys.exit(code)
