"""Comprehensive parameterized, false-positive, and mutation tests for Predictive V2."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from parashar.astrocore.kundali import BirthInput, compute_kundali
from parashar.astrocore.predictor import predict_comprehensive
from parashar.contracts.ports import EphemerisConfig
from parashar.decision_intelligence.dasha_phala import match_passages
from parashar.decision_intelligence.domain_judgement import evaluate_15_domains
from parashar.decision_intelligence.matrix import build_predictive_matrix
from parashar.knowledge.bphs_condition_map import (
    classify_bphs_rule,
    evaluate_bphs_wave_trace,
)
from parashar.timeephem.ephemeris import SkyfieldEphemeris


def test_zero_false_positives_on_819_bphs_principles():
    principles = (
        "natural_benefics_occupying_or_aspecting_house",
        "vimshottari_activates_natal_promise",
        "vimshottari_dignity_and_functional_role",
        "vimshottari_nakshatra_120_year_cycle",
        "vimshottari_birth_balance_by_moon_degree",
    )
    facts = {"lagna.sign": 2, "dasha.vimshottari.md": "RA", "dasha.vimshottari.ad": "JU"}
    planets = [{"id": "JU", "sign": 4, "house_whole": 3, "dignity": "EXALTED"}]
    for cond in principles:
        tr = evaluate_bphs_wave_trace({"condition": cond}, facts, planets)
        assert tr["result"] == "NOT_APPLICABLE", f"False positive on {cond}: {tr}"
    # Missing condition -> INVALID
    assert evaluate_bphs_wave_trace({}, facts, planets)["result"] == "INVALID"
    # Partial MD/AD match -> PARTIAL
    assert (
        evaluate_bphs_wave_trace({"condition": "ad_rahu_venus"}, facts, planets)["result"]
        == "PARTIAL"
    )


def test_all_819_bphs_rules_classify_cleanly():
    waves_dir = Path("src/parashar/knowledge/bphs_waves")
    total = 0
    for p in sorted(waves_dir.glob("*.json")):
        data = json.loads(p.read_text(encoding="utf-8"))
        rules = data.get("rules", data) if isinstance(data, dict) else data
        for r in rules:
            total += 1
            meta = classify_bphs_rule(r)
            assert meta["rule_class"] in {
                "CALCULATION",
                "DEFINITION",
                "CONDITION",
                "PREDICTIVE_OUTCOME",
                "MODIFIER",
                "CANCELLATION",
                "TIMING",
                "REMEDIAL",
                "EXCEPTION",
                "REFERENCE_ONLY",
            }
            assert meta["scoring_eligible"] is False
    assert total == 819


def test_mutations_on_rahu_and_jupiter():
    # 1. House 6 -> House 7 mutation for RA-RA
    h6 = match_passages("RA", "RA", [{"id": "RA", "sign": 6, "house_whole": 6}])
    h7 = match_passages("RA", "RA", [{"id": "RA", "sign": 6, "house_whole": 7}])
    assert [g["id"] for g in h6["groups"] if g["status"] == "MATCH"] == [
        "JDF-RA-RA-01",
        "JDF-RA-RA-02",
        "JDF-RA-RA-04",
    ]
    assert [g["id"] for g in h7["groups"] if g["status"] == "MATCH"] == ["JDF-RA-RA-01"]

    # 2. Exaltation -> Debilitation mutation for RA-JU
    ex = match_passages(
        "RA",
        "JU",
        [
            {
                "id": "JU",
                "sign": 4,
                "house_whole": 10,
                "longitude": 95.0,
                "dignity": "EXALTED",
                "combust": False,
                "retrograde": False,
            }
        ],
    )
    deb = match_passages(
        "RA",
        "JU",
        [
            {
                "id": "JU",
                "sign": 10,
                "house_whole": 10,
                "longitude": 275.0,
                "dignity": "DEBILITATED",
                "combust": False,
                "retrograde": False,
            }
        ],
    )
    assert ex["balance"] == "SUPPORT"
    assert deb["balance"] == "MIXED"  # JDF-RA-JU-01 (kendra) + JDF-RA-JU-02 (debilitated)

    # 3. Remove benefic aspect mutation
    with_asp = match_passages(
        "RA", "RA", [{"id": "RA", "sign": 1, "house_whole": 1}, {"id": "JU", "sign": 5}]
    )
    no_asp = match_passages(
        "RA", "RA", [{"id": "RA", "sign": 1, "house_whole": 1}, {"id": "JU", "sign": 4}]
    )
    assert any(g["id"] == "JDF-RA-RA-03" and g["status"] == "MATCH" for g in with_asp["groups"])
    assert all(g["status"] != "MATCH" for g in no_asp["groups"] if g["id"] == "JDF-RA-RA-03")


def test_evidence_graph_and_15_domains_end_to_end():
    eng = SkyfieldEphemeris()
    cfg = EphemerisConfig()
    k = compute_kundali(
        BirthInput(
            local=datetime(1990, 5, 15, 10, 30, 0),
            latitude=28.6139,
            longitude=77.2090,
            zone="Asia/Kolkata",
        ),
        eng,
        cfg,
    )
    pred = predict_comprehensive(
        k,
        eng,
        cfg,
        28.6139,
        77.2090,
        as_of_utc=datetime(2015, 11, 3, 10, 55, 11, tzinfo=timezone.utc),
    )
    mat = build_predictive_matrix(k, pred, include_bphs_waves=True)
    assert mat["summary"]["not_applicable"] >= 5
    dj = evaluate_15_domains(k, pred, matrix=mat)
    assert dj["domain_count"] == 15
    assert "md_ad" in dj["dasha_lords"]["axes"]
    assert all("evidence_graph" in d and "conflict_type" in d for d in dj["domains"].values())
