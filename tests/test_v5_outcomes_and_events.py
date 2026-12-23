"""V5 unit tests: 86 atomic outcomes, 20 priority events, and strict cancellation."""

from __future__ import annotations

from datetime import datetime, timezone

from parashar.astrocore.kundali import BirthInput, compute_kundali
from parashar.astrocore.predictor import predict_comprehensive
from parashar.contracts.ports import EphemerisConfig
from parashar.decision_intelligence.domain_judgement import evaluate_15_domains
from parashar.decision_intelligence.event_models import TWENTY_EVENTS, evaluate_20_events
from parashar.decision_intelligence.matrix import build_predictive_matrix
from parashar.knowledge.bphs_outcomes import BPHS_EXPLICIT_OUTCOMES
from parashar.timeephem.ephemeris import SkyfieldEphemeris


def test_v5_outcomes_events_and_strict_cancellation() -> None:
    total_outcomes = sum(len(v) for v in BPHS_EXPLICIT_OUTCOMES.values())
    assert len(BPHS_EXPLICIT_OUTCOMES) == 79
    assert total_outcomes == 86
    assert len(TWENTY_EVENTS) == 20

    eng = SkyfieldEphemeris()
    cfg = EphemerisConfig()
    k = compute_kundali(
        BirthInput(
            local=datetime(1990, 5, 15, 13, 0, 0),
            latitude=1.35,
            longitude=103.82,
            zone="Asia/Singapore",
        ),
        eng,
        cfg,
    )
    pred = predict_comprehensive(
        k, eng, cfg, 1.35, 103.82, as_of_utc=datetime(2015, 11, 3, 0, 0, 0, tzinfo=timezone.utc)
    )
    mat = build_predictive_matrix(k, pred, include_bphs_waves=True)
    dj = evaluate_15_domains(k, pred, matrix=mat)
    ev = evaluate_20_events(dj)
    assert ev["event_count"] == 20
    active = {name: e for name, e in ev["events"].items() if e["state"] != "INSUFFICIENT_EVIDENCE"}
    assert set(active) == {"financial_pressure", "career_setbacks", "professional_recognition"}
    assert all(e["opposing_evidence"] == ["JDF-RA-JU-02"] for e in active.values())
    assert dj["dasha_lords"]["ad"]["lordships"] == [6, 9]
    assert ev["events"]["debt_repayment"]["state"] == "INSUFFICIENT_EVIDENCE"
    # Strict cancellation: zero ungrounded string-matched cancellations
    for d in dj["domains"].values():
        assert all(c["original_condition"] == "DEBILITATED" for c in d["targeted_cancellations"])
