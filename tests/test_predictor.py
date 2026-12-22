"""Tests for high-precision multi-pillar predictor (POST /v1/kundali/predict)."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from parashar.api.app import create_app
from parashar.timeephem.ephemeris import SkyfieldEphemeris

BODY = {
    "local": "2026-09-09T18:50:00",
    "latitude": 25.1449,
    "longitude": 82.5653,
    "zone": "Asia/Kolkata",
}


@pytest.fixture(scope="module")
def eph() -> SkyfieldEphemeris:
    return SkyfieldEphemeris()


def test_predict_comprehensive_endpoint(eph):
    c = TestClient(create_app(eph))
    r = c.post("/v1/kundali/predict?as_of_utc=2026-12-07T08:00:00Z", json=BODY)
    assert r.status_code == 200
    d = r.json()
    assert set(d["dasha_convergence"]) == {"vimshottari", "yogini", "chara"}
    assert len(d["dasha_convergence"]["vimshottari"]) == 3
    assert "tara_bala" in d["transit_gate"] and "chandrabala" in d["transit_gate"]
    assert "JU" in d["transit_gate"]["planets"]
    assert len(d["domains"]) == 5
    for dom in d["domains"]:
        assert 10 <= dom["score"] <= 98
        assert "en" in dom["summary"] and "hi" in dom["summary"]


def test_optional_score_audit_reconciles_and_keeps_judgement_separate(eph):
    client = TestClient(create_app(eph))
    url = "/v1/kundali/predict?as_of_utc=2026-12-07T08:00:00Z"
    default = client.post(url, json=BODY).json()
    assert "evidence_audit" not in default
    result = client.post(url + "&include_evidence_audit=true", json=BODY).json()
    audit = result["evidence_audit"]
    assert result["domains"] == default["domains"]
    assert audit["judgement_graph_used_in_score"] is False
    assert "career" in audit["judgement_graph"]["domains"]
    for row in result["domains"]:
        trace = audit["score_traces"][row["domain"]]
        assert abs(sum(trace["natal_contributions"].values()) - row["natal_index"]) <= 0.050001
        assert abs(sum(trace["activation_contributions"].values()) - row["activation_score"]) <= 0.000501
        assert round(row["natal_index"] * trace["natal_multiplier"], 1) == row["effective_index"]
        assert trace["unclamped_integer"] + trace["clamp_delta"] == row["score"]
        assert trace["net_polarity"] == row["dasha_activation"]["net_polarity"]
