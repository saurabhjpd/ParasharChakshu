"""V13 Predictive Contribution Tests: evidence_balance, MIXED handling, general cross-domain
surfacing, and event supporting_domain_evidence_summary."""

from __future__ import annotations

from types import SimpleNamespace
from typing import Any

from parashar.decision_intelligence.domain_judgement import evaluate_15_domains
from parashar.decision_intelligence.event_models import evaluate_20_events


def _chart() -> tuple[Any, dict[str, Any]]:
    planets = [
        {"id": g, "sign": ((i * 2) % 12) + 1, "house_whole": ((i * 2) % 12) + 1, "longitude": float(((i * 2) % 12) * 30 + 10), "dignity": "FRIEND"}
        for i, g in enumerate(("SU", "MO", "MA", "ME", "JU", "VE", "SA", "RA", "KE"))
    ]
    return SimpleNamespace(lagna={"sign": 5}, planets=planets), {
        "dasha_convergence": {"vimshottari": ["SU", "MA", "SU"]},
        "normalized_facts": {},
    }


def test_evidence_balance_tracks_every_additional_rule() -> None:
    k, pred = _chart()
    r1 = {"rule_id": "S1", "clause_id": "S1", "group": "bphs_classical_v9_v11", "status": "MATCH", "direction": "SUPPORT", "domains": ["finance"]}
    r2 = {**r1, "rule_id": "S2", "clause_id": "S2"}
    r3 = {**r1, "rule_id": "S3", "clause_id": "S3"}
    c1 = {**r1, "rule_id": "C1", "clause_id": "C1", "direction": "CAUTION"}
    m1 = {**r1, "rule_id": "M1", "clause_id": "M1", "direction": "MIXED"}

    d1 = evaluate_15_domains(k, pred, matrix={"active_period": {"md": "SU", "ad": "MA", "pd": "SU"}, "rows": [r1, c1]})
    d2 = evaluate_15_domains(k, pred, matrix={"active_period": {"md": "SU", "ad": "MA", "pd": "SU"}, "rows": [r1, r2, r3, c1, m1]})

    assert d1["domains"]["finance"]["evidence_balance"]["balance_tier"] == "BALANCED_MIXED"
    assert d1["domains"]["finance"]["evidence_balance"]["net_evidence_delta"] == 0
    assert d2["domains"]["finance"]["evidence_balance"]["balance_tier"] == "MODERATE_SUPPORT"
    assert d2["domains"]["finance"]["evidence_balance"]["net_evidence_delta"] == 2
    assert d2["domains"]["finance"]["evidence_balance"]["mixed_count"] == 1
    assert d2["domains"]["finance"]["evidence_balance"]["affects_score"] is False

    # Propagates into event supporting_domain_evidence_summary without inventing fake event_keys
    e1 = evaluate_20_events(d1, matrix={"rows": [r1, c1]})["events"]["financial_gain"]
    e2 = evaluate_20_events(d2, matrix={"rows": [r1, r2, r3, c1, m1]})["events"]["financial_gain"]
    assert e1["supporting_domain_evidence_summary"][0]["net_evidence_delta"] == 0
    assert e2["supporting_domain_evidence_summary"][0]["net_evidence_delta"] == 2
    assert e2["supporting_domain_evidence_summary"][0]["balance_tier"] == "MODERATE_SUPPORT"
    assert e2["state"] == "INSUFFICIENT_EVIDENCE"  # strict: no fake event spillover!
    assert e2["affects_score"] is False


def test_general_cross_domain_rules_are_surfaced_not_dropped() -> None:
    k, pred = _chart()
    gen_row = {"rule_id": "G1", "clause_id": "G1", "group": "bphs_classical_v9_v11", "status": "MATCH", "direction": "SUPPORT", "domains": ["general"]}
    doms = evaluate_15_domains(k, pred, matrix={"active_period": {"md": "SU", "ad": "MA", "pd": "SU"}, "rows": [gen_row]})
    assert "G1" in doms["cross_domain_context"]
    assert doms["rule_contribution_summary"]["cross_domain_general_directional"] == 1
    assert doms["rule_contribution_summary"]["affects_score"] is False
