"""End-to-end test for V20 unified pipeline connecting V8–V20."""

from __future__ import annotations

from types import SimpleNamespace
from typing import Any

from parashar.decision_intelligence.pipeline_v20 import run_unified_predictive_pipeline


def test_v20_unified_pipeline_end_to_end() -> None:
    planets = [
        {"id": g, "sign": ((i * 2) % 12) + 1, "house_whole": ((i * 2) % 12) + 1, "longitude": float(((i * 2) % 12) * 30 + 10), "dignity": "FRIEND"}
        for i, g in enumerate(("SU", "MO", "MA", "ME", "JU", "VE", "SA", "RA", "KE"))
    ]
    k = SimpleNamespace(lagna={"sign": 5}, planets=planets)
    pred: dict[str, Any] = {
        "dasha_convergence": {"vimshottari": ["SU", "MA", "SU"]},
        "normalized_facts": {"bhava.7.bala_tier": "STRONG", "varga.d9.h7_lord_strong": True},
        "varga_stability": {"d9": 0.95},
    }
    mat = {
        "active_period": {"md": "SU", "ad": "MA", "pd": "SU"},
        "rows": [
            {"rule_id": "SU-MD-C01-O1", "outcome_id": "SU-MD-C01-O1", "clause_id": "SU-MD-C01", "group": "bphs_clause_v7", "status": "MATCH", "direction": "SUPPORT", "domains": ["finance"], "event_keys": ["financial_gain"], "applicable_period": {"md": "SU", "ad": None, "pd": None}},
            {"rule_id": "V11B-AVASTHA-BALADI-JU-YUVA-O1", "clause_id": "V11B-AVASTHA-BALADI-JU-YUVA", "group": "bphs_classical_v9_v11", "status": "MATCH", "direction": "NEUTRAL", "domains": []},
        ],
    }
    out = run_unified_predictive_pipeline(
        k, pred, matrix=mat, transit={"jupiter_house": 1, "saturn_house": 1, "sav_by_house": {7: 31}}
    )
    assert out["pipeline_version"] == "V20"
    assert out["domain_count"] == 15
    assert out["event_count"] == 20
    assert len(out["bilingual_cards"]) == 20
    assert out["governance"]["affects_score"] is False
    assert out["governance"]["sme_scoring_eligible"] is False
    assert out["governance"]["calibration"]["status"] == "NOT_MEASURED"
    assert out["synthesized_events"]["marriage_opportunity"]["varga_status"] == "CONFIRMS"
    assert out["events"]["financial_gain"]["activation_state"] == "ACTIVE_PERIOD_EVIDENCE"
    assert "CONFLICT" not in out["conflict_reconciliations"]["financial_gain"]["reconciliation_status"]
    for card in out["bilingual_cards"].values():
        assert "FULL_CONFLUENCE_CONFIRMED" not in card["summary"]["hi"]
        assert "UNAVAILABLE" not in card["summary"]["hi"]
