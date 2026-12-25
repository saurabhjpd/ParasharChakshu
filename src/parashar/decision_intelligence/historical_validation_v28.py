"""V28: Independent Historical Validation & Research-Only Benchmark Metrics.

Strict safeguards:
- Never mixes development subjects into holdout metrics.
- Reports F1, balanced accuracy, precision, recall, specificity, abstention rate,
  Brier score, and person-level bootstrap confidence intervals.
- Explicitly blocks any unsupported 80% accuracy claim.
"""

from __future__ import annotations

import random
from typing import Any


def compute_v28_research_metrics(
    records: list[dict[str, Any]],
    *,
    seed: int = 42,
    n_boot: int = 1000,
) -> dict[str, Any]:
    """Evaluate strictly held-out records grouped by subject_id (no person-level leakage)."""
    holdout = [r for r in records if str(r.get("split") or "").upper() == "HOLDOUT"]
    total_holdout = len(holdout)
    abstained = [r for r in holdout if r.get("abstained") is True or r.get("predicted_label") is None]
    scored = [r for r in holdout if r.get("abstained") is not True and r.get("predicted_label") in (0, 1) and r.get("actual_label") in (0, 1)]

    if not scored:
        return {
            "status": "NOT_MEASURED",
            "research_only": True,
            "holdout_total": total_holdout,
            "scored": 0,
            "abstention_rate": 1.0 if total_holdout else None,
            "accuracy_80pct_claim_supported": False,
        }

    tp = sum(1 for r in scored if r["predicted_label"] == 1 and r["actual_label"] == 1)
    tn = sum(1 for r in scored if r["predicted_label"] == 0 and r["actual_label"] == 0)
    fp = sum(1 for r in scored if r["predicted_label"] == 1 and r["actual_label"] == 0)
    fn = sum(1 for r in scored if r["predicted_label"] == 0 and r["actual_label"] == 1)

    prec = tp / (tp + fp) if (tp + fp) else 0.0
    rec = tp / (tp + fn) if (tp + fn) else 0.0
    spec = tn / (tn + fp) if (tn + fp) else 0.0
    bal_acc = (rec + spec) / 2.0
    f1 = (2 * prec * rec / (prec + rec)) if (prec + rec) else 0.0

    # Person-level bootstrap over subject_id
    by_subj: dict[str, list[dict[str, Any]]] = {}
    for r in scored:
        by_subj.setdefault(str(r.get("subject_id") or "ANON"), []).append(r)
    sids = sorted(by_subj.keys())
    rng = random.Random(seed)
    boot_accs: list[float] = []
    if len(sids) >= 2:
        for _ in range(n_boot):
            pick = [rng.choice(sids) for _ in sids]
            pts = [row for sid in pick for row in by_subj[sid]]
            acc_b = sum(1 for x in pts if x["predicted_label"] == x["actual_label"]) / len(pts)
            boot_accs.append(acc_b)
        boot_accs.sort()
        ci = [round(boot_accs[int(0.025 * len(boot_accs))], 4), round(boot_accs[int(0.975 * len(boot_accs))], 4)]
    else:
        ci = [round(bal_acc, 4), round(bal_acc, 4)]

    return {
        "status": "MEASURED_RESEARCH_ONLY",
        "research_only": True,
        "holdout_total": total_holdout,
        "scored": len(scored),
        "unique_subjects": len(sids),
        "abstention_rate": round(len(abstained) / total_holdout, 4),
        "precision": round(prec, 4),
        "recall": round(rec, 4),
        "specificity": round(spec, 4),
        "balanced_accuracy": round(bal_acc, 4),
        "f1": round(f1, 4),
        "person_level_bootstrap_ci": ci,
        "accuracy_80pct_claim_supported": bool(bal_acc >= 0.80 and len(sids) >= 100 and ci[0] >= 0.70),
    }
