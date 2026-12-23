"""Counterfactual cases for event attribution and partial mitigation."""

from types import SimpleNamespace

from parashar.decision_intelligence.dasha_phala import _checks, judgement_planets
from parashar.decision_intelligence.domain_judgement import evaluate_15_domains
from parashar.decision_intelligence.event_models import evaluate_20_events
from parashar.decision_intelligence.matrix import build_predictive_matrix


def events_for(sign=10, *, combust=False, mitigated=False, md="RA"):
    ju = dict(
        id="JU",
        sign=sign,
        house_whole=3 if sign == 10 else 9,
        combust=combust,
        retrograde=False,
        dignity="DEBILITATED" if sign == 10 else "EXALTED",
    )
    chart = SimpleNamespace(lagna={"sign": 8}, planets=[ju, dict(id="RA", sign=2, house_whole=7)])
    pred = {
        "dasha_convergence": {"vimshottari": [md, "JU", "VE"]},
        "neecha_bhanga": {
            "JU": {"has_neecha_bhanga": mitigated},
            "SA": {"has_neecha_bhanga": True},
        },
    }
    matrix = build_predictive_matrix(chart, pred, include_bphs_waves=False)
    domains = evaluate_15_domains(chart, pred, matrix=matrix)
    assert "neecha_bhanga" not in ju
    return evaluate_20_events(domains)["events"]


def test_targeted_mitigation_preserves_independent_adverse_causes():
    key = "financial_pressure"
    assert events_for()[key]["cancellations"] == []
    event = events_for(combust=True, mitigated=True)[key]
    assert event["cancellations"] == ["JU"]
    (mitigation,) = event["targeted_cancellations"]
    assert mitigation["affected_outcome"] == "JDF-RA-JU-02:financial_pressure"
    assert mitigation["remaining_causes"] == ["combust"]
    assert event["state"] == "CAUTIONARY"
    assert not events_for(4, combust=True, mitigated=True)[key]["cancellations"]


def test_specific_outcomes_do_not_activate_unrelated_events():
    events = events_for(4, combust=True)
    assert events["professional_recognition"]["state"] == "MIXED"
    assert events["promotion"]["state"] == "SUPPORTED"
    assert events["foreign_travel"]["state"] == "SUPPORTED"
    assert events["spiritual_development"]["state"] == "SUPPORTED"
    for key in (
        "debt_repayment",
        "foreign_settlement",
        "property_acquisition",
        "employment",
        "business_expansion",
    ):
        assert events[key]["state"] == "INSUFFICIENT_EVIDENCE"
    assert all(not e["period_evidence"] for e in events_for(4, md="SA").values())


def test_natal_evidence_is_not_a_period_trigger():
    out = {"event": "jupiter_gain_expansion", "outcome_id": "test"}
    row = {"group": "bphs_waves", "rule_id": "test", "outcomes": [out], "direction": "SUPPORT"}
    events = evaluate_20_events({"domains": {"finance": {"evidence_graph": [row]}}})["events"]
    assert events["financial_gain"]["natal_context"] == [out]
    assert events["financial_gain"]["state"] == "INSUFFICIENT_EVIDENCE"
    assert not events["debt_repayment"]["natal_context"]


def test_join_uses_planet_specific_strength_and_natal_bav():
    chart = SimpleNamespace(
        lagna={"sign": 4}, planets=[{"id": "JU", "sign": 4}, {"id": "MA", "sign": 2}]
    )
    pred = {"shadbala": {p: {"rupas": 5.5} for p in ("JU", "MA")}, "natal_bav": {"JU": 5}}
    planets = judgement_planets(chart, pred)
    assert planets[0]["lordships"] == [6, 9]
    assert _checks("JU", planets)["shadbala_strong"][2] is False
    assert _checks("MA", planets)["shadbala_strong"][2] is True
    assert _checks("JU", planets)["ashtakavarga_strong"][2] is True
    assert _checks("MA", planets)["ashtakavarga_strong"][2] is None
