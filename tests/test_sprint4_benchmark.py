"""Sprint 4 Acceptance Tests: Expert Validation v1 & Calibration Gate."""

from __future__ import annotations

from tests.golden.expert_validation_v1.calibration import calibration_status
from tests.golden.expert_validation_v1.runner import run_expert_validation_v1


def test_sprint4_benchmark_reproducible_and_no_fabricated_labels() -> None:
    rep = run_expert_validation_v1()
    assert rep["adversarial_charts_evaluated"] == 6
    assert rep["human_validation_status"] == "PENDING_HUMAN_EXPERT_LABELS"
    assert rep["metrics"]["ndcg_at_10"] is None
    assert rep["metrics"]["duplicate_claim_rate"] == 0.0
    assert rep["metrics"]["birth_time_suppression_violations"] == 0
    assert rep["metrics"]["mean_pairwise_jaccard"] < 0.50

    cal = calibration_status(rep["human_expert_labels_present"])
    assert cal["status"] == "AWAITING_30_BLIND_EXPERT_LABELS"
    assert cal["calibrated_weights"] is None
