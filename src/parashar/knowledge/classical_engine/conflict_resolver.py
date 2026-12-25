"""V35: Cross-book conflict classification (no majority voting, preserves tensions)."""

from __future__ import annotations

from typing import Any

_DEPENDENT_SOURCES: dict[str, str] = {
    "DASHAPHAL_DARPAN": "BPHS",
}


def classify_outcome_pair(a: dict[str, Any], b: dict[str, Any]) -> str:
    """Classify relationship between two matched outcomes using all 11 V35.2 types."""
    if a.get("rule_id") == b.get("rule_id"):
        return "DUPLICATE_INTERPRETATION"
    if a.get("domain") != b.get("domain"):
        return "DIFFERENT_DOMAIN_COEXISTENCE"
    if a.get("timing_phase") != b.get("timing_phase") and (a.get("timing_phase") or b.get("timing_phase")):
        return "DIFFERENT_TIMING_COEXISTENCE"
    if a.get("reference_frame") != b.get("reference_frame") and (a.get("reference_frame") or b.get("reference_frame")):
        return "DIFFERENT_REFERENCE_FRAME"
    if a.get("explicit_cancellation") or b.get("explicit_cancellation"):
        return "EXPLICIT_CANCELLATION"
    if b.get("rule_id") in (a.get("qualifies") or ()) or a.get("rule_id") in (b.get("qualifies") or ()):
        return "ASCENDANT_SPECIFIC_QUALIFICATION"
    book_a, book_b = str(a.get("book_id") or ""), str(b.get("book_id") or "")
    dir_a, dir_b = str(a.get("direction") or ""), str(b.get("direction") or "")
    if dir_a == dir_b:
        if _DEPENDENT_SOURCES.get(book_a) == book_b or _DEPENDENT_SOURCES.get(book_b) == book_a:
            return "DEPENDENT_SOURCE_REPETITION"
        return "SAME_DIRECTION_CONFIRMATION"
    if (dir_a, dir_b) in (("SUPPORT", "CAUTION"), ("CAUTION", "SUPPORT")):
        if a.get("is_conditional_mitigation") or b.get("is_conditional_mitigation"):
            return "CONDITIONAL_MITIGATION"
        return "DIRECT_CONTRADICTION"
    return "UNRESOLVED_CONFLICT"


def resolve_cross_book_conflicts(matched_items: list[dict[str, Any]]) -> dict[str, Any]:
    """Identify confirmations and conflicts without naive majority voting."""
    confirmations: list[dict[str, Any]] = []
    conflicts: list[dict[str, Any]] = []
    for i in range(len(matched_items)):
        for j in range(i + 1, len(matched_items)):
            a, b = matched_items[i], matched_items[j]
            ctype = classify_outcome_pair(a, b)
            rec = {
                "classification": ctype,
                "rule_a": a.get("rule_id"),
                "book_a": a.get("book_id"),
                "rule_b": b.get("rule_id"),
                "book_b": b.get("book_id"),
                "domain": a.get("domain"),
            }
            if ctype in ("SAME_DIRECTION_CONFIRMATION", "DEPENDENT_SOURCE_REPETITION"):
                confirmations.append(rec)
            elif ctype != "DUPLICATE_INTERPRETATION":
                conflicts.append(rec)
    return {
        "confirmations": confirmations,
        "conflicts": conflicts,
        "majority_voting_used": False,
    }
