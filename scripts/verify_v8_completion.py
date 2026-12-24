"""Independent V8 Completion Guard (Section 13).

Calculates completion directly from canonical register, clause definitions,
work queue, blockers, and safety gates. Returns exit code 0 ONLY for
COMPLETE_ENGINEERING_VERIFIED; returns nonzero otherwise.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
REG_PATH = ROOT / "src" / "parashar" / "knowledge" / "dasha_passage_register.json"
CLAUSES_PATH = ROOT / "src" / "parashar" / "knowledge" / "dasha_clauses.json"
WQ_PATH = ROOT / "docs" / "v8" / "V8_WORK_QUEUE.json"
BLOCKERS_PATH = ROOT / "docs" / "v8" / "V8_BLOCKERS.json"


def run_audit() -> tuple[dict[str, Any], int]:
    reg = json.loads(REG_PATH.read_text(encoding="utf-8"))
    clauses_doc = json.loads(CLAUSES_PATH.read_text(encoding="utf-8"))
    wq = json.loads(WQ_PATH.read_text(encoding="utf-8")) if WQ_PATH.exists() else {"items": []}
    blockers_doc = (
        json.loads(BLOCKERS_PATH.read_text(encoding="utf-8"))
        if BLOCKERS_PATH.exists()
        else {"blockers": []}
    )

    passages = reg.get("passages", [])
    clauses = clauses_doc.get("clauses", [])
    wq_items = wq.get("items", [])

    empty_excerpts = sum(1 for p in passages if not p.get("excerpt"))
    missing_verse_start = sum(1 for p in passages if p.get("verse_start") is None)

    prod_clauses = [c for c in clauses if c.get("production_enabled", True)]
    staging_clauses = [c for c in clauses if c.get("production_enabled") is False]
    mixed_prod = []
    fake_green = []
    scoring_true = []
    missing_event_keys_field = 0
    explicit_event_mapped = 0
    total_outcomes = 0

    for cl in clauses:
        if cl.get("overall_status") == "GREEN" and cl.get("expert_review_status") != "APPROVED":
            fake_green.append(cl["clause_id"])
        if cl.get("scoring_eligibility") is True and cl.get("expert_review_status") != "APPROVED":
            scoring_true.append(cl["clause_id"])
        for o in cl.get("outcomes", []):
            total_outcomes += 1
            if "event_keys" not in o:
                missing_event_keys_field += 1
            elif o["event_keys"]:
                explicit_event_mapped += 1

    for cl in prod_clauses:
        dirs = {o.get("direction") for o in cl.get("outcomes", [])}
        if "SUPPORT" in dirs and "CAUTION" in dirs:
            mixed_prod.append(cl["clause_id"])

    by_status: dict[str, int] = {}
    for item in wq_items:
        st = str(item.get("status") or "TODO")
        by_status[st] = by_status.get(st, 0) + 1

    hard_failures: list[str] = []
    if empty_excerpts > 0:
        hard_failures.append(f"empty_excerpts={empty_excerpts}")
    if missing_verse_start > 0:
        hard_failures.append(f"missing_verse_start={missing_verse_start}")
    if mixed_prod:
        hard_failures.append(f"mixed_direction_production_clauses={len(mixed_prod)}")
    if fake_green:
        hard_failures.append(f"unverified_green_clauses={len(fake_green)}")
    if scoring_true:
        hard_failures.append(f"unverified_scoring_eligible={len(scoring_true)}")
    if missing_event_keys_field > 0:
        hard_failures.append(f"outcomes_missing_event_keys_field={missing_event_keys_field}")

    external_blockers = blockers_doc.get("blockers", [])
    incomplete_todo = by_status.get("TODO", 0) + by_status.get("INTERPRETING", 0)

    if hard_failures:
        final_status = "FAILED_VALIDATION"
        exit_code = 1
    elif incomplete_todo > 0:
        final_status = "INCOMPLETE_IMPLEMENTATION"
        exit_code = 1
    elif external_blockers or staging_clauses:
        final_status = "PARTIAL_EXTERNAL_BLOCKERS"
        exit_code = 2
    else:
        final_status = "COMPLETE_ENGINEERING_VERIFIED"
        exit_code = 0

    report = {
        "final_status": final_status,
        "exit_code": exit_code,
        "period_groups": len(passages),
        "empty_excerpts": empty_excerpts,
        "missing_verse_start": missing_verse_start,
        "total_clauses": len(clauses),
        "production_enabled_clauses": len(prod_clauses),
        "staging_quarantined_clauses": len(staging_clauses),
        "mixed_direction_production_remaining": len(mixed_prod),
        "total_outcomes": total_outcomes,
        "outcomes_with_explicit_event_keys": explicit_event_mapped,
        "outcomes_missing_event_keys_field": missing_event_keys_field,
        "work_queue_status_counts": by_status,
        "external_blockers_count": len(external_blockers),
        "hard_failures": hard_failures,
        "expert_approved_clauses": sum(
            1 for c in clauses if c.get("expert_review_status") == "APPROVED"
        ),
        "scoring_eligible_clauses": sum(
            1 for c in clauses if c.get("scoring_eligibility") is True
        ),
    }
    return report, exit_code


if __name__ == "__main__":
    rep, code = run_audit()
    print(json.dumps(rep, indent=2, ensure_ascii=False))
    sys.exit(code)
