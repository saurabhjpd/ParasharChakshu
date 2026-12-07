"""Tests for Release 2.1: Laghu Parashari functional roles, MD-AD matrix, and rules_timing.json."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from parashar.api.app import create_app
from parashar.astrocore.timing_lp import (
    extract_period_facts,
    functional_role_vectors,
    md_ad_interaction,
)
from parashar.knowledge.corpus import evaluate_knowledge_bank, load_timing_corpus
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


def _sample_planets() -> list[dict[str, object]]:
    return [
        {"id": "SU", "sign": 1, "house_whole": 1},
        {"id": "MO", "sign": 4, "house_whole": 4},
        {"id": "MA", "sign": 10, "house_whole": 10},
        {"id": "ME", "sign": 1, "house_whole": 1},
        {"id": "JU", "sign": 7, "house_whole": 7},
        {"id": "VE", "sign": 2, "house_whole": 2},
        {"id": "SA", "sign": 7, "house_whole": 7},
        {"id": "RA", "sign": 11, "house_whole": 11},
        {"id": "KE", "sign": 5, "house_whole": 5},
    ]


def test_functional_role_coexistence_and_yogakaraka() -> None:
    planets = _sample_planets()
    # Libra Lagna (7): SA owns 4 (Capricorn=10) & 5 (Aquarius=11) -> YOGAKARAKA
    roles_libra = functional_role_vectors(7, planets)
    assert roles_libra["SA"]["yogakaraka"] is True
    assert {"KENDRA_LORD", "TRIKONA_LORD", "YOGAKARAKA"} <= set(
        roles_libra["SA"]["functional_roles"]
    )

    # Sagittarius Lagna (9): JU owns 1 (Sag=9) & 4 (Pisces=12) -> Trikona+Kendra (no KD)
    # Virgo Lagna (6): JU owns 4 (Sag=9) & 7 (Pisces=12) -> Kendradhipati Dosha
    roles_virgo = functional_role_vectors(6, planets)
    assert roles_virgo["JU"]["kendradhipati_dosha"]["applicable"] is True
    assert "MARAKA_LORD" in roles_virgo["JU"]["functional_roles"]


def test_md_ad_interaction_and_timing_corpus() -> None:
    rules, sha = load_timing_corpus()
    assert len(rules) == 25 and len(sha) == 64

    planets = _sample_planets()
    roles = functional_role_vectors(7, planets)
    # JU (7) and SU (1) in 7th & 1st -> mutual 7th aspect -> sambandha_present
    inter = md_ad_interaction("JU", "SU", planets, roles, {"career": (10, 6, 11)})
    assert inter["interaction"]["mutual_aspect"] is True
    assert inter["interaction"]["sambandha_present"] is True

    pf = extract_period_facts(inter)
    assert pf["period.md_ad.sambandha.present"] is True
    fired = evaluate_knowledge_bank(pf, include_synthesis=True)
    assert any(st["rule_id"].startswith("R-TIM-") for st in fired)


def test_predict_exposes_period_interaction(eph: SkyfieldEphemeris) -> None:
    c = TestClient(create_app(eph))
    r = c.post("/v1/kundali/predict?as_of_utc=2026-12-07T08:00:00Z", json=BODY)
    assert r.status_code == 200
    d = r.json()
    assert "period_interaction" in d
    assert "sambandha_present" in d["period_interaction"]["interaction"]
    assert "period.md.planet" in d["normalized_facts"]
