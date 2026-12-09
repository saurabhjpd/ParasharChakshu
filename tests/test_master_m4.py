"""Tests for Milestone M4 Master Jyotish-Darshana endpoints & modules (FR-1001..FR-1026)."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from parashar.api.app import create_app
from parashar.astrocore.jaimini import argala_analysis, rashi_drishti
from parashar.astrocore.matching import ashta_koota, dasha_koota
from parashar.astrocore.strength import ashtakavarga, kakshya_for, shodhana_and_pinda
from parashar.timeephem.ephemeris import SkyfieldEphemeris

BODY_A = {
    "local": "2026-09-09T18:50:00",
    "latitude": 25.1449,
    "longitude": 82.5653,
    "zone": "Asia/Kolkata",
}
BODY_B = {
    "local": "1990-05-15T10:30:00",
    "latitude": 28.6139,
    "longitude": 77.2090,
    "zone": "Asia/Kolkata",
}


@pytest.fixture(scope="module")
def eph() -> SkyfieldEphemeris:
    return SkyfieldEphemeris()


def test_m4_pure_functions():
    assert rashi_drishti(1) == [5, 8, 11]  # Mesha (movable) -> fixed except Taurus (2)
    assert rashi_drishti(3) == [6, 9, 12]  # Dual -> other duals
    arg = argala_analysis({"SU": 2, "JU": 12}, 1)
    assert arg["argalas"][0]["argala_house"] == 2

    ak = ashtakavarga(12, {"SU": 5, "MO": 5, "MA": 3, "ME": 6, "JU": 4, "VE": 7, "SA": 12})
    sp = shodhana_and_pinda(
        ak["bav"], {"SU": 5, "MO": 5, "MA": 3, "ME": 6, "JU": 4, "VE": 7, "SA": 12}
    )
    assert sp["JU"]["sodhya_pinda"] > 0
    assert kakshya_for(0.5)["lord"] == "SA" and kakshya_for(28.0)["lord"] == "AS"

    am = ashta_koota(122.1, 215.0)
    assert 0.0 <= am["total_gunas"] <= 36.0
    dk = dasha_koota(122.1, 215.0)
    assert 0 <= dk["score"] <= 10


def test_m4_api_endpoints_and_extended_pdf(eph):
    c = TestClient(create_app(eph))

    m = c.post("/v1/kundali/master", json=BODY_A)
    assert m.status_code == 200
    md = m.json()
    assert len(md["jaimini"]["chara_dasha"]) == 12
    assert len(md["ashtottari_dasha"]) == 8
    assert len(md["kalachakra_dasha"]["periods"]) == 9
    assert "gulika" in md["upagrahas"]
    assert "bhrigu_bindu" in md["sensitive_points"]
    assert "trisphuta" in md["prashna"]
    assert len(md["full_muhurta"]["choghadiya_day"]) == 8
    assert md["karma_synthesis"]["karma_class"] in ("DRIDHA", "DRIDHA_ADRIDHA", "ADRIDHA")

    vp = c.post("/v1/kundali/varshaphal?target_year=2027", json=BODY_A)
    assert vp.status_code == 200 and vp.json()["age"] == 1

    mm = c.post("/v1/matchmaking", json={"bride": BODY_A, "groom": BODY_B})
    assert mm.status_code == 200 and "ashta_koota" in mm.json() and "dasha_koota" in mm.json()

    mu = c.post("/v1/muhurta?days=30", json=BODY_A)
    assert mu.status_code == 200 and "vrats" in mu.json()

    btr = c.post(
        "/v1/kundali/btr",
        json={
            **BODY_B,
            "window_minutes": 15,
            "events": [{"date": "2015-06-01", "domain": "career"}],
        },
    )
    assert btr.status_code == 200 and len(btr.json()) >= 1

    syn = c.post("/v1/kundali/synastry", json={"chart_a": BODY_A, "chart_b": BODY_B})
    assert syn.status_code == 200 and "lagna_house_offset" in syn.json()

    pdf = c.post("/v1/kundali/report.pdf?extended=true", json=BODY_A)
    assert pdf.status_code == 200 and pdf.content.startswith(b"%PDF-1.")
