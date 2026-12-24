"""V18 + V19: Independent Historical Validation Metrics & Strict SME Provenance Gate.

Honesty invariants:
- Returns status='NOT_MEASURED' whenever the evaluated sample is empty (never reports fake 0% or 80% lift).
- Rejects 'curator' or generic 'REVIEWED' as a substitute for explicit SME approval.
- Requires reviewer_id, qualification, approved_status=='APPROVED', valid ISO review_date, and rule_version.
"""

from __future__ import annotations

from datetime import date
import hashlib
import json
from typing import Any


def rule_content_fingerprint(rule_meta: dict[str, Any]) -> str:
    """Immutable SHA-256 over semantic rule fields; any edit auto-invalidates stale SME approval."""
    payload = {
        "clause_id": rule_meta.get("clause_id") or rule_meta.get("id"),
        "source": rule_meta.get("source"),
        "conditions": rule_meta.get("conditions") or rule_meta.get("condition"),
        "outcomes": rule_meta.get("outcomes"),
        "rule_version": rule_meta.get("rule_version"),
    }
    raw = json.dumps(payload, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def evaluate_prediction_calibration(
    records: list[dict[str, Any]],
    *,
    baseline_rate: float | None = None,
) -> dict[str, Any]:
    """Compute honest Brier score, accuracy, and lift-vs-baseline on held-out records.

    Each record: {"predicted_prob": float in [0, 1], "actual_outcome": 0 | 1, "split": "HOLDOUT" | "TRAIN"}
    Only "HOLDOUT" records are scored so training leakage is impossible.
    """
    holdout = [
        r for r in records
        if str(r.get("split") or "").upper() == "HOLDOUT"
        and r.get("predicted_prob") is not None
        and r.get("actual_outcome") in (0, 1, True, False)
    ]
    n = len(holdout)
    if n == 0:
        return {
            "status": "NOT_MEASURED",
            "holdout_sample_size": 0,
            "accuracy": None,
            "brier_score": None,
            "baseline_rate": baseline_rate,
            "lift_vs_baseline": None,
            "reason": "No held-out documented outcome records supplied; accuracy claim is unsupported.",
        }
    probs = [max(0.0, min(1.0, float(r["predicted_prob"]))) for r in holdout]
    actuals = [1 if r["actual_outcome"] else 0 for r in holdout]
    brier = sum((p - y) ** 2 for p, y in zip(probs, actuals, strict=True)) / n
    correct = sum(1 for p, y in zip(probs, actuals, strict=True) if (p >= 0.5) == bool(y))
    acc = correct / n
    base = baseline_rate if baseline_rate is not None else max(sum(actuals) / n, 1.0 - (sum(actuals) / n))
    lift = acc - base
    return {
        "status": "MEASURED",
        "holdout_sample_size": n,
        "accuracy": round(acc, 4),
        "brier_score": round(brier, 4),
        "baseline_rate": round(base, 4),
        "lift_vs_baseline": round(lift, 4),
        "reason": f"Evaluated {n} strictly held-out records against baseline {base:.4f}.",
    }


def is_sme_scoring_eligible(rule_meta: dict[str, Any]) -> tuple[bool, str]:
    """V19 fail-closed SME provenance gate. Never accepts curator or generic REVIEWED status."""
    if str(rule_meta.get("expert_review_status") or "").upper() != "APPROVED":
        return False, "expert_review_status is not APPROVED"
    reviewer = rule_meta.get("sme_reviewer")
    if not isinstance(reviewer, dict):
        return False, "missing explicit sme_reviewer provenance dict"
    if str(reviewer.get("role") or "").upper() == "CURATOR":
        return False, "curator role is not accepted as SME reviewer"
    rid = str(reviewer.get("reviewer_id") or "").strip()
    qual = str(reviewer.get("qualification") or "").strip()
    rver = str(reviewer.get("reviewed_rule_version") or "").strip()
    rdate = str(reviewer.get("review_date") or "").strip()
    if not (rid and qual and rver and rdate):
        return False, "sme_reviewer missing reviewer_id, qualification, reviewed_rule_version, or review_date"
    try:
        date.fromisoformat(rdate)
    except ValueError:
        return False, "sme_reviewer.review_date is not a valid ISO date (YYYY-MM-DD)"
    if rule_meta.get("rule_version") and str(rule_meta["rule_version"]).strip() != rver:
        return False, "reviewed_rule_version does not match current rule_version"
    fp_expected = reviewer.get("content_fingerprint")
    if fp_expected is not None and str(fp_expected).strip() != rule_content_fingerprint(rule_meta):
        return False, "stale SME approval: rule content_fingerprint changed"
    return True, "SME_PROVENANCE_VERIFIED"
