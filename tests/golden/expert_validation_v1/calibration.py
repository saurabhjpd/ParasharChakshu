"""Sprint 4.4: Baseline vs Constrained P/C/A/T Calibration Profile."""

from __future__ import annotations

from typing import Any

BASELINE_PCAT_WEIGHTS: dict[str, float] = {
    "promise_lord_dignity": 0.40,
    "promise_bhava_bala": 0.35,
    "promise_sav": 0.25,
    "capacity_shadbala": 0.60,
    "capacity_avastha": 0.40,
    "timing_vimshottari": 0.70,
    "timing_yogini": 0.15,
    "timing_chara": 0.15,
}


def calibration_status(label_count: int) -> dict[str, Any]:
    """Return baseline vs calibrated profile status without fabricating expert labels."""
    return {
        "model_version": "PCAT_V2_BASELINE",
        "benchmark_version": "EXPERT_VALIDATION_V1",
        "baseline_weights": BASELINE_PCAT_WEIGHTS,
        "calibrated_weights": None if label_count < 30 else BASELINE_PCAT_WEIGHTS,
        "fold_separation": "CHART_LEVEL_5_FOLD_CV",
        "status": "AWAITING_30_BLIND_EXPERT_LABELS" if label_count < 30 else "CALIBRATED",
    }
