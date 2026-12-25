"""V29-V35 dataset validation utilities (duplicate IDs, orphans, keyword polarity)."""

from __future__ import annotations

from typing import Any

from parashar.knowledge.classical_engine.schema import validate_rule_dict


def validate_rule_set(rules: list[dict[str, Any]]) -> dict[str, Any]:
    """Validate an entire collection of canonical classical rules."""
    errors: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    orphans: list[str] = []
    for i, rule in enumerate(rules):
        rid = str(rule.get("rule_id") or f"INDEX_{i}")
        if rid in seen_ids:
            errors.append({"rule_id": rid, "error": "duplicate permanent rule_id"})
        seen_ids.add(rid)
        r_errs = validate_rule_dict(rule)
        for e in r_errs:
            errors.append({"rule_id": rid, "error": e})
        if rule.get("conditions") is not None:
            outs = rule.get("outcomes") or []
            if not any(o.get("domain") for o in outs):
                orphans.append(rid)
    return {
        "valid": len(errors) == 0,
        "total_rules": len(rules),
        "unique_ids": len(seen_ids),
        "error_count": len(errors),
        "errors": errors,
        "orphaned_rules": orphans,
    }
