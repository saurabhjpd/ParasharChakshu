"""Tests for Release 2.2: Parallel Jaimini engine (7/8 Chara Karakas + 16 Jaimini rules)."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from parashar.api.app import create_app
from parashar.astrocore.jaimini_facts import compute_chara_karakas, extract_jaimini_facts
from parashar.knowledge.corpus import evaluate_knowledge_bank, load_jaimini_corpus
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


def test_seven_vs_eight_chara_karakas() -> None:
    planets = [
        {"id": "SU", "sign": 1, "longitude": 10.0, "house_whole": 1, "dignity": "EXALTED"},
        {"id": "MO", "sign": 2, "longitude": 42.0, "house_whole": 2, "dignity": "EXALTED"},
        {"id": "MA", "sign": 3, "longitude": 85.0, "house_whole": 3, "dignity": "NEUTRAL"},
        {"id": "ME", "sign": 4, "longitude": 100.0, "house_whole": 4, "dignity": "NEUTRAL"},
        {"id": "JU", "sign": 5, "longitude": 135.0, "house_whole": 5, "dignity": "NEUTRAL"},
        {"id": "VE", "sign": 6, "longitude": 168.0, "house_whole": 6, "dignity": "DEBILITATED"},
        {"id": "SA", "sign": 7, "longitude": 200.0, "house_whole": 7, "dignity": "EXALTED"},
        {"id": "RA", "sign": 11, "longitude": 302.0, "house_whole": 11, "dignity": "NEUTRAL"},
        {"id": "KE", "sign": 5, "longitude": 122.0, "house_whole": 5, "dignity": "NEUTRAL"},
    ]
    ck7 = compute_chara_karakas(planets, scheme="SEVEN")
    ck8 = compute_chara_karakas(planets, scheme="EIGHT")
    assert len(ck7) == 7 and "RA" not in {v["planet"] for v in ck7.values()}
    assert len(ck8) == 8 and ck8["AK"]["planet"] == "RA"  # 30 - 2 = 28.0 deg reversed


def test_jaimini_corpus_and_parallel_evaluation() -> None:
    rules, sha = load_jaimini_corpus()
    assert len(rules) == 16 and len(sha) == 64

    planets = [
        {"id": "SU", "sign": 1, "longitude": 15.0, "house_whole": 1, "dignity": "EXALTED"},
        {"id": "MO", "sign": 4, "longitude": 112.0, "house_whole": 4, "dignity": "OWN"},
        {"id": "MA", "sign": 10, "longitude": 288.0, "house_whole": 10, "dignity": "EXALTED"},
        {"id": "ME", "sign": 1, "longitude": 12.0, "house_whole": 1, "dignity": "NEUTRAL"},
        {"id": "JU", "sign": 4, "longitude": 99.0, "house_whole": 4, "dignity": "EXALTED"},
        {"id": "VE", "sign": 2, "longitude": 44.0, "house_whole": 2, "dignity": "OWN"},
        {"id": "SA", "sign": 7, "longitude": 188.0, "house_whole": 7, "dignity": "EXALTED"},
        {"id": "RA", "sign": 11, "longitude": 310.0, "house_whole": 11, "dignity": "NEUTRAL"},
        {"id": "KE", "sign": 5, "longitude": 130.0, "house_whole": 5, "dignity": "NEUTRAL"},
    ]
    eff = {p["id"]: 75.0 for p in planets}
    jf, summary = extract_jaimini_facts(
        planets=planets,
        asc_sign=1,
        eff_scores=eff,
        active_chara_sign=1,
    )
    assert summary["scheme"] == "SEVEN"
    assert "karaka.ak.graha" in jf
    fired = evaluate_knowledge_bank(jf, include_synthesis=False)
    assert any(st["rule_id"].startswith("R-JAI-") for st in fired)


def test_predict_exposes_jaimini_profile(eph: SkyfieldEphemeris) -> None:
    c = TestClient(create_app(eph))
    r = c.post("/v1/kundali/predict?as_of_utc=2026-12-07T08:00:00Z", json=BODY)
    assert r.status_code == 200
    d = r.json()
    assert "jaimini_profile" in d
    assert len(d["jaimini_profile"]["chara_karakas"]) == 7
    assert "karaka.ak.graha" in d["normalized_facts"]
