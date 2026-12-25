"""Research-only binary holdout evaluation with subject-clustered resampling."""

from __future__ import annotations

import random
from typing import Any


def _balanced(tp: int, tn: int, fp: int, fn: int) -> float | None:
    if not (tp + fn and tn + fp):
        return None
    return (tp / (tp + fn) + tn / (tn + fp)) / 2


def compute_v28_research_metrics(
    records: list[dict[str, Any]], *, seed: int = 42, n_boot: int = 1000
) -> dict[str, Any]:
    """Reject overlapping subjects. Resample people with all their observations."""
    if n_boot < 1:
        raise ValueError("Positive bootstrap count required")
    cohorts: dict[str, bool] = {}
    counts: dict[str, list[int]] = {}
    total = skipped = 0
    errors: list[float] = []
    for record in records:
        raw = record.get("subject_id")
        sid = str(raw).strip().casefold() if raw is not None else ""
        if not sid:
            raise ValueError("Missing subject_id")
        held = str(record.get("split", "")).strip().upper() == "HOLDOUT"
        if cohorts.setdefault(sid, held) != held:
            raise ValueError("A holdout subject also appears outside the holdout")
        if not held:
            continue
        total += 1
        y, pred = record.get("actual_label"), record.get("predicted_label")
        if record.get("abstained") is True or pred is None:
            skipped += 1
            continue
        if y not in (0, 1) or pred not in (0, 1):
            raise ValueError("Scored observations require binary labels")
        counts.setdefault(sid, [0] * 4)[{(1, 1): 0, (0, 0): 1, (0, 1): 2, (1, 0): 3}[y, pred]] += 1
        probability = record.get("predicted_probability")
        if probability is not None:
            prob = float(probability)
            if not 0 <= prob <= 1:
                raise ValueError("Invalid predicted_probability")
            errors.append((prob - y) ** 2)

    report: dict[str, Any] = {
        "status": "NOT_MEASURED",
        "research_only": True,
        "holdout_total": total,
        "scored": total - skipped,
        "unique_subjects": len(counts),
        "abstention_rate": round(skipped / total, 4) if total else None,
        "accuracy_80pct_claim_supported": False,
    }
    if not counts:
        return report
    clusters = [counts[k] for k in sorted(counts)]
    tp, tn, fp, fn = (sum(col) for col in zip(*clusters))
    balanced = _balanced(tp, tn, fp, fn)
    rng = random.Random(seed)
    samples: list[float] = []
    if balanced is not None and len(clusters) > 1:
        for _ in range(n_boot):
            draw = [rng.choice(clusters) for _ in clusters]
            a, b, c, d = (sum(col) for col in zip(*draw))
            value = _balanced(a, b, c, d)
            if value is not None:
                samples.append(value)
    samples.sort()
    ci = [round(samples[int(q * len(samples))], 4) for q in (0.025, 0.975)] if samples else None
    report.update(
        status="MEASURED_RESEARCH_ONLY",
        precision=round(tp / (tp + fp), 4) if tp + fp else None,
        recall=round(tp / (tp + fn), 4) if tp + fn else None,
        specificity=round(tn / (tn + fp), 4) if tn + fp else None,
        balanced_accuracy=round(balanced, 4) if balanced is not None else None,
        f1=round(2 * tp / (2 * tp + fp + fn), 4) if 2 * tp + fp + fn else None,
        brier_score=round(sum(errors) / len(errors), 6) if len(errors) == total - skipped else None,
        person_level_bootstrap_ci=ci,
        bootstrap_metric="balanced_accuracy",
        valid_bootstrap_samples=len(samples),
    )
    return report
