import pytest

from scripts.v71.compare import MARRIAGE, credit, paired_delta, pilot, validate


def test_paired_credit():
    assert credit(0.2, 0.2) == 0.5
    assert credit(0.1, 0) == 0
    assert credit(None, 0) is None
    assert paired_delta([0.5] * 3)["ci95"] == [0.5, 0.5]
    assert paired_delta([1, -1])["delta"] == 0
    assert paired_delta([])["delta"] is None


def test_pilot_transition():
    rows = {
        ("x", t): {"events": {MARRIAGE: {"state": "SUPPORTED"}}, "v71": {MARRIAGE: {"state": s}}}
        for t, s in enumerate(["NO_SIGNAL", "ABSTAIN"])
    }
    results, flips = pilot(rows, [{"case_id": "x", "year": 0}])
    assert flips == {"fp_to_tn": 1, "tp_to_abstain": 1}
    assert results["coverage"] == 0.5 and results["tn"] == 1
    with pytest.raises(ValueError):
        validate({"state": "SUPPORTED", "rank_score": float("nan")})
