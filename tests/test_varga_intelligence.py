"""Tests for Release 2.3: Divisional chart confirmation rules (D9/D10/D24/D7/D30)."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from parashar.api.app import create_app
from parashar.astrocore.varga_facts import extract_varga_facts
from parashar.knowledge.corpus import evaluate_knowledge_bank, load_varga_corpus
from parashar.knowledge.ranker import rank_statements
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


def test_varga_corpus_loads_and_respects_confidence_gates() -> None:
    rules, sha = load_varga_corpus()
    assert len(rules) == 16 and len(sha) == 64

    planets = [
        {"id": "SU", "longitude": 10.0, "vargottama": False},
        {"id": "MO", "longitude": 42.0, "vargottama": False},
        {"id": "MA", "longitude": 288.0, "vargottama": False},
        {"id": "ME", "longitude": 14.0, "vargottama": False},
        {"id": "JU", "longitude": 99.0, "vargottama": True},
        {"id": "VE", "longitude": 44.0, "vargottama": False},
        {"id": "SA", "longitude": 188.0, "vargottama": False},
    ]
    eff = {p["id"]: 75.0 for p in planets}
    vf = extract_varga_facts(
        planets=planets,
        asc_lon=5.0,
        asc_sign=1,
        eff_scores=eff,
        yogas=[{"id": "GAJAKESARI", "planets": ["JU", "MO"]}],
        amk_pid="VE",
        gender="M",
    )
    assert vf["varga.d9.vargottama_benefic"] is True
    fired = evaluate_knowledge_bank(vf, include_synthesis=False)
    varga_fired = [st for st in fired if st["rule_id"].startswith("R-VAR-")]
    assert len(varga_fired) >= 4

    # When confidence.d9 is below 0.85, D9 rules must be suppressed by rank_statements
    ranked_sup = rank_statements(
        varga_fired,
        confidence_map={"confidence.d9": 0.70, "confidence.d10": 0.99, "confidence.lagna": 0.99},
        limit=12,
    )
    assert not any(
        any("d9" in fk for fk in r["evidence_trace"]["matched_facts"]) for r in ranked_sup
    )


def test_predict_includes_varga_facts(eph: SkyfieldEphemeris) -> None:
    c = TestClient(create_app(eph))
    r = c.post("/v1/kundali/predict?as_of_utc=2026-12-07T08:00:00Z", json=BODY)
    assert r.status_code == 200
    d = r.json()
    assert "varga.d9.h7_lord_strong" in d["normalized_facts"]
    assert "varga.d10.h10_lord_strong" in d["normalized_facts"]
    assert "varga.d24.me_ju_connected" in d["normalized_facts"]


def test_matrix_calculates_divisional_stability(tmp_path):
    with TestClient(create_app(db_path=tmp_path / "test.db")) as client:
        for minutes in (0, 5):
            response = client.post(
                "/v1/kundali/predictive-matrix",
                params={"as_of_utc": "2015-11-03T00:00:00Z", "birth_time_interval_minutes": minutes},
                json=BODY,
            )
            response.raise_for_status()
            results = response.json()["domain_judgements"]["varga_concordance"]
            assert len(results) == 16
            assert all(r["stability_known"] and "UNAVAILABLE" not in r["status"] for r in results.values())
            assert (results["D60"]["status"] == "UNSTABLE") == bool(minutes)
