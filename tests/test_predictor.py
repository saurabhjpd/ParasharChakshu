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
