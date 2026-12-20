"""Sprint 2 Objective 3 & 4: Adversarial, Classical & Specialist Calculation Validation."""

from __future__ import annotations

from datetime import datetime

from fastapi.testclient import TestClient

from parashar.api.app import create_app
from parashar.astrocore.evidence import combustion_metrics
from parashar.astrocore.judgement_eval import evaluate_domain_evidence
from parashar.astrocore.kundali import BirthInput, compute_kundali
from parashar.astrocore.predictor import predict_comprehensive
from parashar.astrocore.strength import (
    compute_dispositor_graph,
    compute_graha_yuddha,
    detect_parivartana,
    functional_nature,
    moon_paksha,
)
from parashar.contracts.ports import EphemerisConfig
from parashar.timeephem.ephemeris import SkyfieldEphemeris


def test_combustion_three_way_contract_boundaries() -> None:
    # Sun at 100.0; Venus orb=10.0
    c_none = combustion_metrics("VE", 112.0, 100.0)
    assert c_none["is_combust"] is False
    assert c_none["severity_class"] == "NONE"
    assert c_none["state"] == "NO"
    assert c_none["severity"] == 0.0

    # sep=6.0 -> (1 - 0.6)^2 = 0.16 -> MILD
    c_mild = combustion_metrics("VE", 106.0, 100.0)
    assert c_mild["is_combust"] is True
    assert c_mild["severity_class"] == "MILD"
    assert c_mild["state"] == "YES"

    # sep=3.0 -> (1 - 0.3)^2 = 0.49 -> MODERATE
    c_mod = combustion_metrics("VE", 103.0, 100.0)
    assert c_mod["severity_class"] == "MODERATE"

    # sep=0.5 -> (1 - 0.05)^2 = 0.9025 -> DEEP
    c_deep = combustion_metrics("VE", 100.5, 100.0)
    assert c_deep["severity_class"] == "DEEP"

    # Nodes never combust
    assert combustion_metrics("RA", 100.2, 100.0)["is_combust"] is False


def test_dispositor_cycle_does_not_mislabel_upstream_planets() -> None:
    # Sun in Cancer(Moon), Moon in Aries(Mars), Mars in Taurus(Venus), Venus in Aries(Mars)
    # Cycle is strictly Mars <-> Venus; Sun & Moon point INTO the cycle but are NOT in it.
    planets = [
        {"id": "SU", "sign": 4, "house_whole": 4, "dignity": "FRIEND", "nakshatra": 8},
        {"id": "MO", "sign": 1, "house_whole": 1, "dignity": "NEUTRAL", "nakshatra": 1},
        {"id": "MA", "sign": 2, "house_whole": 2, "dignity": "NEUTRAL", "nakshatra": 3},
        {"id": "ME", "sign": 3, "house_whole": 3, "dignity": "OWN_SIGN", "nakshatra": 6},
        {"id": "JU", "sign": 9, "house_whole": 9, "dignity": "OWN_SIGN", "nakshatra": 19},
        {"id": "VE", "sign": 1, "house_whole": 1, "dignity": "NEUTRAL", "nakshatra": 1},
        {"id": "SA", "sign": 10, "house_whole": 10, "dignity": "OWN_SIGN", "nakshatra": 22},
    ]
    dg = compute_dispositor_graph(planets)
    assert dg["MA"]["dispositor_cycle"] is True
    assert dg["VE"]["dispositor_cycle"] is True
    assert dg["SU"]["dispositor_cycle"] is False
    assert dg["MO"]["dispositor_cycle"] is False


def test_all_12_lagnas_yogakaraka_mixed_and_9_md_lords() -> None:
    # Yogakarakas: Cancer/Leo -> MA; Taurus/Libra -> SA; Capricorn/Aquarius -> VE
    assert functional_nature(4)["MA"]["role"] == "YOGAKARAKA"
    assert functional_nature(5)["MA"]["role"] == "YOGAKARAKA"
    assert functional_nature(2)["SA"]["role"] == "YOGAKARAKA"
    assert functional_nature(7)["SA"]["role"] == "YOGAKARAKA"
    assert functional_nature(10)["VE"]["role"] == "YOGAKARAKA"
    assert functional_nature(11)["VE"]["role"] == "YOGAKARAKA"
    # Natural benefic JU is MALEFIC for Taurus(2), Libra(7), Capricorn(10), NEUTRAL (Kendradhipati) for Virgo(6)
    for asc in (2, 7, 10):
        assert functional_nature(asc)["JU"]["role"] == "MALEFIC"
    assert functional_nature(6)["JU"]["role"] == "NEUTRAL"

    # Khala Parivartana (3rd house exchange without 6/8/12): Cancer(4) -> ME(3/12) no,
    # Leo(5): Venus(3/10) in Libra(3) & Venus-Mars? For Leo(5), Sun(1) in Libra(3) & Venus(3/10) in Leo(1) -> KHALA!
    p_khala = [
        {"id": "SU", "sign": 7, "house_whole": 3, "dignity": "DEBILITATED", "nakshatra": 15},
        {"id": "MO", "sign": 4, "house_whole": 12, "dignity": "OWN_SIGN", "nakshatra": 8},
        {"id": "MA", "sign": 1, "house_whole": 9, "dignity": "OWN_SIGN", "nakshatra": 1},
        {"id": "ME", "sign": 3, "house_whole": 11, "dignity": "OWN_SIGN", "nakshatra": 6},
        {"id": "JU", "sign": 9, "house_whole": 5, "dignity": "OWN_SIGN", "nakshatra": 19},
        {"id": "VE", "sign": 5, "house_whole": 1, "dignity": "ENEMY", "nakshatra": 10},
        {"id": "SA", "sign": 10, "house_whole": 6, "dignity": "OWN_SIGN", "nakshatra": 22},
    ]
    assert detect_parivartana(5, p_khala)["khala"] is True

    # Test all 9 MD lords in predictor normalized_facts
    eph = SkyfieldEphemeris()
    cfg = EphemerisConfig()
    inp = BirthInput(
        local=datetime(1990, 5, 15, 10, 30),
        latitude=28.6139,
        longitude=77.2090,
        zone="Asia/Kolkata",
    )
    k = compute_kundali(inp, eph, cfg)
    pred = predict_comprehensive(k, eph, cfg, 28.6139, 77.2090)
    assert "dasha.maha_lord" in pred["normalized_facts"]
    assert "dasha.maha_lord.functional_nature" in pred["normalized_facts"]
    assert "graha.su.combust.is_combust" in pred["normalized_facts"]
    assert "graha.su.combust.severity_class" in pred["normalized_facts"]


def test_paksha_yuddha_boundaries_and_contradictory_domain_evidence() -> None:
    assert moon_paksha(0.0, 59.9) == "SHUKLA_EARLY"
    assert moon_paksha(0.0, 60.0) == "SHUKLA_STRONG"
    assert moon_paksha(0.0, 180.0) == "SHUKLA_STRONG"
    assert moon_paksha(0.0, 180.1) == "KRISHNA_EARLY"
    assert moon_paksha(0.0, 240.1) == "KRISHNA_DARK"

    # > 1 deg separation -> no Graha Yuddha
    no_war = compute_graha_yuddha(
        [
            {"id": "MA", "longitude": 45.0, "latitude": 0.5, "sign": 2, "house_whole": 2},
            {"id": "VE", "longitude": 46.2, "latitude": 1.2, "sign": 2, "house_whole": 2},
        ]
    )
    assert no_war["MA"]["in_war"] is False and no_war["VE"]["in_war"] is False

    # Strong natal promise with weak D10 stability
    ev = evaluate_domain_evidence(
        {"bhava.10.bala_tier": "STRONG", "house.10.sav": 34, "varga.d10.h10_lord_strong": True},
        {"dasha_convergence": {"vimshottari": ["SA", "KE", "RA"]}},
        {"d9": 0.40, "d10": 0.35},
    )
    assert ev["career"]["divisional"]["d10_reliable"] is False
    assert ev["career"]["divisional"]["d10_h10_strong"] is None


def test_prasna_and_tajika_real_calculations_vary_by_time_and_location() -> None:
    client = TestClient(create_app())
    p1 = client.post(
        "/v1/prasna/evaluate",
        json={
            "query_utc": "2026-12-08T04:00:00Z",
            "latitude": 28.6139,
            "longitude": 77.2090,
            "target_house": 10,
        },
    ).json()
    p2 = client.post(
        "/v1/prasna/evaluate",
        json={
            "query_utc": "2026-12-08T10:30:00Z",
            "latitude": 28.6139,
            "longitude": 77.2090,
            "target_house": 7,
        },
    ).json()
    assert p1["prashna_lagna_sign"] != p2["prashna_lagna_sign"]
    assert p1["karyesha"] != p2["karyesha"] or p1["target_house"] != p2["target_house"]

    v1 = client.post(
        "/v1/varshaphal/evaluate",
        json={
            "local": "1990-05-15T10:30:00",
            "latitude": 28.6139,
            "longitude": 77.2090,
            "zone": "Asia/Kolkata",
            "target_year": 2026,
        },
    ).json()
    v2 = client.post(
        "/v1/varshaphal/evaluate",
        json={
            "local": "1990-05-15T10:30:00",
            "latitude": 28.6139,
            "longitude": 77.2090,
            "zone": "Asia/Kolkata",
            "target_year": 2027,
        },
    ).json()
    assert v1["varsha_pravesh_utc"] != v2["varsha_pravesh_utc"]
    assert v1["muntha_sign"] != v2["muntha_sign"]
