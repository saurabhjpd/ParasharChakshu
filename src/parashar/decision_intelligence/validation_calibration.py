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
    # Include exceptions, references, period scope and every other semantic field.
    payload = {k: v for k, v in rule_meta.items() if k not in {
        "sme_reviewer", "expert_review_status", "scoring_eligibility", "status",
    }}
    raw = json.dumps(payload, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def evaluate_prediction_calibration(
    records: list[dict[str, Any]],
    *,
    baseline_rate: float | None = None,
) -> dict[str, Any]:
    """Compute honest Brier score, accuracy, and lift-vs-baseline on held-out records.

    Each record: {"predicted_prob": float in [0, 1], "actual_outcome": 0 | 1, "split": "HOLDOUT" | "TRAIN"}
    Reject known person overlap. Anonymous rows cannot establish independence.
    """
    if baseline_rate is not None and not 0 <= baseline_rate <= 1:
        raise ValueError("Invalid baseline rate")
    persons: dict[str, set[str]] = {}
    for row in records:
        subject = str(row.get("subject_id") or "").strip()
        if subject:
            persons.setdefault(subject, set()).add(str(row.get("split")).upper())
    if any("HOLDOUT" in splits and len(splits) > 1 for splits in persons.values()):
        raise ValueError("Subject overlaps holdout and development splits")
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
    probs = [float(r["predicted_prob"]) for r in holdout]
    if any(not 0 <= prob <= 1 for prob in probs):
        raise ValueError("Expected finite probabilities in [0, 1]")
    tp = sum(p >= 0.5 and r["actual_outcome"] == 1 for p, r in zip(probs, holdout, strict=True))
    positives = sum(int(r["actual_outcome"]) for r in holdout)
    predicted = sum(p >= 0.5 for p in probs)
    negatives = n - positives
    tn = negatives - (predicted - tp)
    total = sum(str(r.get("split")).upper() == "HOLDOUT" for r in records)
    actuals = [1 if r["actual_outcome"] else 0 for r in holdout]
    brier = sum((p - y) ** 2 for p, y in zip(probs, actuals, strict=True)) / n
    correct = sum(1 for p, y in zip(probs, actuals, strict=True) if (p >= 0.5) == bool(y))
    acc = correct / n
    # Never estimate the comparison baseline from test labels.
    return {
        "status": "MEASURED",
        "holdout_sample_size": n,
        "subject_ids_complete": all(str(r.get("subject_id") or "").strip() for r in holdout),
        "excluded_rows": total - n,
        "coverage": n / total,
        "precision": tp / predicted if predicted else None,
        "recall": tp / positives if positives else None,
        "specificity": tn / negatives if negatives else None,
        "false_positive_rate": (predicted - tp) / negatives if negatives else None,
        "balanced_accuracy": (tp / positives + tn / negatives) / 2 if positives and negatives else None,
        "f1": 2 * tp / (predicted + positives) if predicted + positives else None,
        "accuracy": round(acc, 4),
        "brier_score": round(brier, 4),
        "baseline_rate": baseline_rate,
        "lift_vs_baseline": round(acc - baseline_rate, 4) if baseline_rate is not None else None,
        "reason": f"Scored {n} rows labelled HOLDOUT. Independent provenance requires separate review.",
    }


def is_sme_scoring_eligible(rule_meta: dict[str, Any]) -> tuple[bool, str]:
    """V19 fail-closed SME provenance gate. Never accepts curator or generic REVIEWED status."""
    if str(rule_meta.get("expert_review_status") or "").upper() != "APPROVED":
        return False, "expert_review_status is not APPROVED"
    reviewer = rule_meta.get("sme_reviewer")
    if not isinstance(reviewer, dict):
        return False, "missing explicit sme_reviewer provenance dict"
    if str(reviewer.get("role") or "").upper() != "SME":
        return False, "explicit SME role required"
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
    if str(rule_meta.get("rule_version") or "").strip() != rver:
        return False, "reviewed_rule_version does not match current rule_version"
    fp_expected = reviewer.get("content_fingerprint")
    if not fp_expected or str(fp_expected).strip() != rule_content_fingerprint(rule_meta):
        return False, "stale SME approval: rule content_fingerprint changed"
    if not (rule_meta.get("clause_id") or rule_meta.get("id")) or not rule_meta.get("source") or not rule_meta.get("outcomes"):
        return False, "missing rule identity, source or outcomes"
    return True, "SME_PROVENANCE_VERIFIED"
