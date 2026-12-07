"""Regression & edge-case tests for normalized evidence, modifiers, and synthesis rules."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from parashar.api.app import create_app
from parashar.astrocore.evidence import (
    combustion_metrics,
    kartari_by_house,
    neecha_bhanga_status,
    parashari_aspect_strength,
)
from parashar.knowledge.corpus import evaluate_synthesis_rules, load_synthesis_corpus
from parashar.timeephem.ephemeris import SkyfieldEphemeris

BODY = {
    "local": "1990-01-01T12:00:00",
    "latitude": 28.6139,
    "longitude": 77.2090,
    "zone": "Asia/Kolkata",
    "gender": "M",
}


@pytest.fixture(scope="module")
def eph() -> SkyfieldEphemeris:
    return SkyfieldEphemeris()


def test_continuous_combustion_and_nodes_exempt() -> None:
    c_near = combustion_metrics("ME", 104.0, 100.0)
    c_edge = combustion_metrics("ME", 113.5, 100.0)
    c_out = combustion_metrics("ME", 115.0, 100.0)
    assert c_near["state"] == "YES" and c_near["severity"] > c_edge["severity"] > 0.0
    assert c_out["state"] == "NO" and c_out["severity"] == 0.0
    assert combustion_metrics("RA", 101.0, 100.0)["severity"] == 0.0
    assert combustion_metrics("KE", 101.0, 100.0)["severity"] == 0.0


def test_parashari_graded_drishti_and_kartari() -> None:
    assert parashari_aspect_strength("SA", 1, 3) == 1.0
    assert parashari_aspect_strength("ME", 1, 3) == 0.25
    assert parashari_aspect_strength("JU", 1, 5) == 1.0

    # Single malefic in house 6 does NOT trigger Paap-Kartari on house 7
    sb = {
        p: {"rupas": 6.0, "required_rupas": 5.0} for p in ("SU", "MO", "MA", "ME", "JU", "VE", "SA")
    }
    planets_single = [{"id": "SA", "house_whole": 6, "house_chalit": 6}]
    k_single = kartari_by_house(planets_single, sb)
    assert k_single[7]["papakartari"] is False

    # Flanking malefics in 6 and 8 trigger Paap-Kartari on house 7
    planets_flank = [
        {"id": "SA", "house_whole": 6, "house_chalit": 6},
        {"id": "MA", "house_whole": 8, "house_chalit": 8},
    ]
    k_flank = kartari_by_house(planets_flank, sb)
    assert k_flank[7]["papakartari"] is True and k_flank[7]["papa_severity"] > 0.3


def test_neecha_bhanga_preserves_debility_flag() -> None:
    sb = {
        p: {"rupas": 6.5, "required_rupas": 5.0} for p in ("SU", "MO", "MA", "ME", "JU", "VE", "SA")
    }
    # ME debilitated in Pisces (12), JU (debilitation lord) in Cancer (4) -> Kendra from Lagna (1)
    planets = [
        {"id": "SU", "sign": 1, "house_whole": 1, "dignity": "EXALTED"},
        {"id": "MO", "sign": 2, "house_whole": 2, "dignity": "EXALTED"},
        {"id": "MA", "sign": 3, "house_whole": 3, "dignity": "NEUTRAL"},
        {"id": "ME", "sign": 12, "house_whole": 12, "dignity": "DEBILITATED"},
        {"id": "JU", "sign": 4, "house_whole": 4, "dignity": "EXALTED"},
        {"id": "VE", "sign": 5, "house_whole": 5, "dignity": "NEUTRAL"},
        {"id": "SA", "sign": 6, "house_whole": 6, "dignity": "NEUTRAL"},
    ]
    nb = neecha_bhanga_status(planets, asc_sign=1, sb=sb)
    assert nb["ME"]["is_debilitated"] is True
    assert nb["ME"]["has_neecha_bhanga"] is True
    assert nb["ME"]["has_neecha_bhanga_raja_yoga"] is False


def test_synthesis_corpus_and_coexist_rules() -> None:
    rules, sha = load_synthesis_corpus()
    assert len(rules) == 7 and len(sha) == 64
    facts = {
        "yoga.gajakesari.qualified": True,
        "yoga.gajakesari.strength": 0.85,
        "graha.me.combust.severity": 0.72,
        "graha.me.combust.state": "YES",
        "varga_strength.d24.graha.ju": 0.82,
    }
    res = evaluate_synthesis_rules(facts)
    ids = {r["rule_id"] for r in res}
    assert {"R-SYN-0001", "R-SYN-0002"} <= ids
    first = next(r for r in res if r["rule_id"] == "R-SYN-0001")
    assert "JUPITER_MOON_YOGA" in first["evidence_trace"]["independent_evidence_families"]
    assert first["evidence_trace"]["conflict_resolution"] == "COEXIST"


def test_predict_returns_separated_vectors(eph: SkyfieldEphemeris) -> None:
    c = TestClient(create_app(eph))
    r = c.post("/v1/kundali/predict?as_of_utc=2026-12-07T08:00:00Z", json=BODY)
    assert r.status_code == 200
    d = r.json()
    assert "normalized_facts" in d
    assert "synthesis_statements" in d
    dom0 = d["domains"][0]
    for k in (
        "natal_promise_score",
        "delivery_capacity_score",
        "affliction_load",
        "natal_index",
        "activation_score",
        "effective_index",
        "dasha_activation",
        "transit_support",
    ):
        assert k in dom0
    assert dom0["effective_index"] == pytest.approx(
        dom0["natal_index"] * (0.75 + 0.25 * dom0["activation_score"]), abs=0.2
    )
