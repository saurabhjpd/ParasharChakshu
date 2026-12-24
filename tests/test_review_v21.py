import pytest

from parashar.decision_intelligence.pipeline_v20 import extract_transit_from_pred
from parashar.decision_intelligence.unified_synthesis import evaluate_gochara_ashtakavarga_timing
from parashar.decision_intelligence.validation_calibration import (
    evaluate_prediction_calibration,
    is_sme_scoring_eligible,
    rule_content_fingerprint,
)


def test_review_binds_exceptions_and_period():
    rule = {"clause_id": "test", "source": {"chapter": 72}, "outcomes": [{"domain": "finance"}],
            "rule_version": "1", "period": {"md": "SU"}, "conditions": {"x": 1}}
    reviewer = {"reviewer_id": "test", "role": "SME", "qualification": "fixture",
                "review_date": "2025-01-01", "reviewed_rule_version": "1",
                "content_fingerprint": rule_content_fingerprint(rule)}
    meta = {**rule, "expert_review_status": "APPROVED", "sme_reviewer": reviewer}
    assert is_sme_scoring_eligible(meta)[0]
    for delta in [{"exceptions": [1]}, {"period": {"md": "MO"}}, {"rule_version": None},
                  {"sme_reviewer": {**reviewer, "role": "OTHER"}},
                  {"sme_reviewer": {**reviewer, "content_fingerprint": None}}]:
        assert not is_sme_scoring_eligible({**meta, **delta})[0]


def test_holdout_integrity():
    row = {"split": "HOLDOUT", "subject_id": "a", "predicted_prob": 0.8, "actual_outcome": 1}
    with pytest.raises(ValueError):
        evaluate_prediction_calibration([row, {**row, "split": "TRAIN"}])
    for value in [-1, 1.1, float("nan")]:
        with pytest.raises(ValueError):
            evaluate_prediction_calibration([{**row, "predicted_prob": value}])
    result = evaluate_prediction_calibration([row, {**row, "subject_id": "b", "actual_outcome": 0},
                                               {**row, "actual_outcome": None}])
    assert result["lift_vs_baseline"] is None
    assert result["coverage"] == 2 / 3
    assert result["balanced_accuracy"] == result["precision"] == 0.5


def test_sav_source_boundaries_and_partial_data():
    pred = {"transit_gate": {"sav_by_house": {"4": 24, "5": 25, "6": 30, "7": 31},
                             "planets": {"JU": {"house_from_lagna": 1}}}}
    transit = extract_transit_from_pred(pred)
    assert transit
    result = evaluate_gochara_ashtakavarga_timing(domain_houses=[4, 5, 6, 7, 8], **transit)
    assert result["sav_house_bands"] == {4: "BELOW_AVERAGE", 5: "AVERAGE", 6: "AVERAGE", 7: "STRONG"}
    assert result["sav_band"] == "UNAVAILABLE"
