"""Priority 6 Regression Tests for Audit Remediation Sprint."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from parashar.api.app import create_app
from parashar.astrocore.judgement_eval import evaluate_domain_evidence
from parashar.astrocore.strength import (
    compute_badhakesh,
    compute_dispositor_graph,
    compute_graha_yuddha,
    detect_parivartana,
    functional_nature,
    moon_paksha,
)
from parashar.knowledge.corpus import DEFAULT_REGISTRY, _evaluate_rule_list, load_corpus
from parashar.knowledge.ranker import rank_statements
from parashar.knowledge.schema import RuleError, parse_rule


def test_centralized_enum_validation_rejects_clear() -> None:
    bad_rule = {
        "id": "R-TEST-0001",
        "condition": {"key": "graha.ve.combust.state", "op": "eq", "value": "CLEAR"},
        "slots": [],
        "templates": {"en": "Test rule.", "hi": "परीक्षण नियम।"},
        "language_class": "TENDENCY",
        "tier": "A",
        "provenance": {
            "source_text": "BPHS",
            "reference": "Ch. 3",
            "edition": "Ranjan",
            "school": "BPHS",
            "curator": "Test",
            "review_date": "2026-12-08",
            "rule_version": "1.0",
        },
    }
    with pytest.raises(RuleError, match="ENUM_VALUE"):
        parse_rule(bad_rule, DEFAULT_REGISTRY)


def test_all_12_lagnas_functional_nature_and_badhakesh() -> None:
    expected_badhaka_lord = {
        1: "SA",
        2: "SA",
        3: "JU",
        4: "VE",
        5: "MA",
        6: "JU",
        7: "SU",
        8: "MO",
        9: "ME",
        10: "MA",
        11: "VE",
        12: "ME",
    }
    for asc in range(1, 13):
        fn = functional_nature(asc)
        assert set(fn.keys()) >= {"SU", "MO", "MA", "ME", "JU", "VE", "SA"}
        bk = compute_badhakesh(asc, [])
        assert bk["lord"] == expected_badhaka_lord[asc]

    # Libra (7): Saturn is Yogakaraka; Taurus (2): Jupiter is Malefic
    assert functional_nature(7)["SA"]["role"] == "YOGAKARAKA"
    assert functional_nature(2)["JU"]["role"] == "MALEFIC"


def test_dasha_rules_respect_functional_nature() -> None:
    rules, _ = load_corpus(registry=DEFAULT_REGISTRY)
    f_ben = {"dasha.maha_lord": "SA", "dasha.maha_lord.functional_nature": "YOGAKARAKA"}
    f_mal = {"dasha.maha_lord": "JU", "dasha.maha_lord.functional_nature": "MALEFIC"}
    ids_ben = {m["rule_id"] for m in _evaluate_rule_list(rules, f_ben, DEFAULT_REGISTRY)}
    ids_mal = {m["rule_id"] for m in _evaluate_rule_list(rules, f_mal, DEFAULT_REGISTRY)}
    assert "R-BPHS-0013" in ids_ben and "R-BPHS-0014" not in ids_ben
    assert "R-BPHS-0014" in ids_mal and "R-BPHS-0013" not in ids_mal


def test_planetary_war_and_paksha_conditions() -> None:
    planets = [
        {"id": "MA", "longitude": 45.2, "latitude": 0.5, "sign": 2, "house_whole": 2},
        {"id": "VE", "longitude": 45.8, "latitude": 1.2, "sign": 2, "house_whole": 2},
        {"id": "JU", "longitude": 120.0, "latitude": 0.0, "sign": 5, "house_whole": 5},
    ]
    war = compute_graha_yuddha(planets)
    assert war["VE"]["in_war"] is True and war["VE"]["result"] == "WINNER"
    assert war["MA"]["in_war"] is True and war["MA"]["result"] == "LOSER"
    assert war["JU"]["in_war"] is False

    assert moon_paksha(0.0, 120.0) == "SHUKLA_STRONG"
    assert moon_paksha(0.0, 30.0) == "SHUKLA_EARLY"
    assert moon_paksha(0.0, 210.0) == "KRISHNA_EARLY"
    assert moon_paksha(0.0, 300.0) == "KRISHNA_DARK"


def test_dispositor_cycles_and_parivartana_types() -> None:
    # Cancer (4): Moon (1st lord) in Aries(10), Mars (5th & 10th Yogakaraka) in Cancer(1) -> pure MAHA
    p_maha = [
        {"id": "SU", "sign": 5, "house_whole": 2, "dignity": "OWN_SIGN", "nakshatra": 10},
        {"id": "MO", "sign": 1, "house_whole": 10, "dignity": "NEUTRAL", "nakshatra": 1},
        {"id": "MA", "sign": 4, "house_whole": 1, "dignity": "DEBILITATED", "nakshatra": 8},
        {"id": "ME", "sign": 3, "house_whole": 12, "dignity": "OWN_SIGN", "nakshatra": 6},
        {"id": "JU", "sign": 9, "house_whole": 6, "dignity": "OWN_SIGN", "nakshatra": 19},
        {"id": "VE", "sign": 2, "house_whole": 11, "dignity": "OWN_SIGN", "nakshatra": 3},
        {"id": "SA", "sign": 10, "house_whole": 7, "dignity": "OWN_SIGN", "nakshatra": 22},
    ]
    dg = compute_dispositor_graph(p_maha)
    assert dg["MO"]["dispositor_cycle"] is True
    assert dg["MA"]["dispositor_cycle"] is True
    assert detect_parivartana(4, p_maha)["maha"] is True

    # Aries (1): Mercury (3/6 lord) in Pisces(12), Jupiter (9/12 lord) in Gemini(3) -> DAINYA
    p_dainya = [
        *p_maha[:3],
        {"id": "ME", "sign": 12, "house_whole": 12, "dignity": "DEBILITATED", "nakshatra": 26},
        {"id": "JU", "sign": 3, "house_whole": 3, "dignity": "ENEMY", "nakshatra": 6},
        *p_maha[5:],
    ]
    assert detect_parivartana(1, p_dainya)["dainya"] is True


def test_confidence_suppression_and_fact_role_filtering() -> None:
    stmts = [
        {
            "rule_id": "R-BPHS-0001",
            "rule_role": "FACT",
            "tier": "A",
            "domain": "general",
            "text": {"en": "Fact only", "hi": "केवल तथ्य"},
            "evidence_trace": {"matched_facts": ["lagna.sign"]},
        },
        {
            "rule_id": "R-VAR-0001",
            "rule_role": "INTERPRETATION",
            "tier": "A",
            "domain": "relationships",
            "text": {"en": "D9 rule", "hi": "D9 नियम"},
            "evidence_trace": {"matched_facts": ["varga.d9.h7_lord_strong"]},
        },
        {
            "rule_id": "R-SC-0001",
            "rule_role": "INTERPRETATION",
            "tier": "A",
            "domain": "career",
            "text": {"en": "D1 career rule", "hi": "करियर नियम"},
            "evidence_trace": {"matched_facts": ["bhava.10.bala_tier", "lord_in_house.10.dignity"]},
        },
    ]
    ranked = rank_statements(
        stmts,
        confidence_map={"confidence.lagna": 1.0, "confidence.d9": 0.40},
        limit=8,
    )
    ids = {r["rule_id"] for r in ranked}
    assert "R-BPHS-0001" not in ids  # FACT role suppressed
    assert "R-VAR-0001" not in ids  # Unstable D9 suppressed
    assert "R-SC-0001" in ids


def test_domain_evidence_contradictions_and_specialist_endpoints() -> None:
    nf = {
        "bhava.10.bala_tier": "STRONG",
        "house.10.sav": 32,
        "kartari.house.10.papa.formed": True,
        "bhava.7.bala_tier": "WEAK",
    }
    ev = evaluate_domain_evidence(
        nf, {"dasha_convergence": {"vimshottari": ["SU", "MO", "MA"]}}, {"d9": 0.9, "d10": 0.9}
    )
    assert ev["career"]["employment"]["supporting"]
    assert ev["career"]["employment"]["opposing"]

    client = TestClient(create_app())
    r_pr = client.post(
        "/v1/prasna/evaluate",
        json={"latitude": 28.6139, "longitude": 77.2090, "target_house": 10, "question": "Career?"},
    )
    assert r_pr.status_code == 200
    assert r_pr.json()["system"] == "PRASNA"

    r_vp = client.post(
        "/v1/varshaphal/evaluate",
        json={
            "local": "1990-05-15T10:30:00",
            "latitude": 28.6139,
            "longitude": 77.2090,
            "zone": "Asia/Kolkata",
            "target_year": 2026,
        },
    )
    assert r_vp.status_code == 200
    assert r_vp.json()["system"] == "TAJIKA"
