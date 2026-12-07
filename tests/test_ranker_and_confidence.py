"""Tests for RULE_RANKER_V1, canonical editions, and birth-time confidence gates."""

from __future__ import annotations

from datetime import datetime

import pytest
from fastapi.testclient import TestClient

from parashar.api.app import create_app
from parashar.astrocore.kundali import BirthInput
from parashar.astrocore.sensitivity import calculate_stability
from parashar.knowledge.corpus import load_sources_registry
from parashar.knowledge.ranker import apply_confidence_gate, rank_statements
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


def test_sources_have_canonical_editions() -> None:
    sources = load_sources_registry()
    editions = {s.get("canonical_edition_id") for s in sources}
    assert {
        "BPHS_RANJAN_97_V1",
        "BPHS_RANJAN_97_V2",
        "PHALADEEPIKA_SASTRI_1937",
        "SARAVALI_SANTHANAM_1983",
        "JAIMINI_RATH_1997",
    } <= editions


def test_rule_ranker_v1_limits_and_mmr_diversity() -> None:
    sample = [
        {
            "rule_id": f"R-TEST-000{i}",
            "domain": "career" if i < 5 else "wealth",
            "tier": "A",
            "text": {"en": f"Rule {i}", "hi": f"नियम {i}"},
            "evidence_trace": {
                "matched_facts": ["house.10.sav", "graha.sa.dignity"],
                "independent_evidence_families": [f"FAM_{i}"],
                "conflict_group": f"cg_{i}",
                "conflict_resolution": "RESOLVE",
            },
        }
        for i in range(1, 10)
    ]
    ranked = rank_statements(sample, limit=8, max_per_domain=3)
    assert len(ranked) <= 8
    career_count = sum(1 for r in ranked if r["domain"] == "career")
    assert career_count <= 3


def test_confidence_gate_d60_and_chalit() -> None:
    tier_ok, _ = apply_confidence_gate(
        "A", ["varga_strength.d60.graha.ju"], {"confidence.d60": 0.996}
    )
    tier_down, _ = apply_confidence_gate(
        "A", ["varga_strength.d60.graha.ju"], {"confidence.d60": 0.985}
    )
    tier_sup, _ = apply_confidence_gate(
        "A", ["varga_strength.d60.graha.ju"], {"confidence.d60": 0.90}
    )
    assert tier_ok == "A"
    assert tier_down == "B"
    assert tier_sup is None


def test_calculate_stability_and_predict_ranked_insights(eph: SkyfieldEphemeris) -> None:
    inp = BirthInput(
        local=datetime(1990, 1, 1, 12, 0, 0),
        latitude=28.6139,
        longitude=77.2090,
        zone="Asia/Kolkata",
    )
    stab = calculate_stability(inp, eph, interval_minutes=15)
    assert stab["method"] == "TIME_PERTURBATION"
    for k in ("lagna", "bhava_chalit", "d9", "d10", "d60"):
        assert 0.0 <= stab[k] <= 1.0

    c = TestClient(create_app(eph))
    r = c.post("/v1/kundali/predict?birth_time_interval_minutes=15", json=BODY)
    assert r.status_code == 200
    d = r.json()
    assert "confidence" in d and d["confidence"]["birth_time_interval_minutes"] == 15
    assert "ranked_insights" in d and len(d["ranked_insights"]) <= 8
