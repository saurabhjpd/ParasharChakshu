"""Tests for Source 2 (HorExPro / KUNDLI-PRO) astrological table integrations."""

from __future__ import annotations

from fastapi.testclient import TestClient

from parashar.api.app import create_app
from parashar.astrocore.matching import ashta_koota
from parashar.astrocore.muhurta import list_muhurta_events, score_muhurta_event
from parashar.astrocore.source2_tables import AYANAMSA_MODES, SAHAM_CATALOG
from parashar.astrocore.strength import compute_avasthas
from parashar.astrocore.varshaphal import compute_sahams


def test_source2_yoni_14x14_and_graha_maitri() -> None:
    # Ashwini (0-13.33, Ashwa, Aries=MA) vs Bharani (13.33-26.66, Gaja, Aries=MA) -> Yoni=2, Maitri=5
    res1 = ashta_koota(5.0, 20.0)
    assert res1["kootas"]["yoni"] == 2.0
    assert res1["kootas"]["graha_maitri"] == 5.0

    # Bharani (Gaja) vs Dhanishta (Simha, 293.33-306.66) -> Gaja-Simha enemy pair = 0.0
    res2 = ashta_koota(20.0, 295.0)
    assert res2["kootas"]["yoni"] == 0.0

    # Leo (SU, Purva Phalguni=Mushaka) vs Taurus (VE, Rohini=Sarpa) -> SU-VE mutual enemy = 0.0
    res3 = ashta_koota(138.0, 45.0)
    assert res3["kootas"]["graha_maitri"] == 0.0


def test_source2_36_sahams_and_avasthas() -> None:
    assert len(AYANAMSA_MODES) == 15
    assert len(SAHAM_CATALOG) == 36
    lons = {"SU": 100.0, "MO": 150.0, "MA": 210.0, "ME": 115.0, "JU": 45.0, "VE": 85.0, "SA": 310.0}
    sahams = compute_sahams(15.0, lons, is_daytime=True)
    assert len(sahams) == 36
    assert sahams[0]["name"] == "Punya"
    assert 0.0 <= sahams[0]["longitude"] < 360.0

    av = compute_avasthas(
        [
            {"id": "SU", "sign": 1, "longitude": 10.0, "dignity": "EXALTED", "house": 1},
            {"id": "VE", "sign": 6, "longitude": 170.0, "dignity": "DEBILITATED", "house": 6},
        ]
    )
    assert av["SU"]["lajjitadi"] == "Garvita"
    assert av["VE"]["lajjitadi"] == "Kshudhita"
    assert av["SU"]["shayanadi"]
    assert av["VE"]["shayanadi"]


def test_source2_muhurta_118_events_and_api() -> None:
    all_events = list_muhurta_events()
    assert len(all_events) == 118
    birth_events = list_muhurta_events("BIRTHRITES")
    assert len(birth_events) >= 1

    scored = score_muhurta_event("NAAMKARAN", ["T", "D", "N", "L", "M12", "TG"])
    assert scored["net_score"] == 60
    assert scored["auspicious"] is True

    client = TestClient(create_app())
    r1 = client.get("/v1/muhurta/events")
    assert r1.status_code == 200 and r1.json()["count"] == 118

    r2 = client.post(
        "/v1/muhurta/score",
        json={"mcode": "NAAMKARAN", "active_elements": ["T", "D", "N", "L", "M12", "TG"]},
    )
    assert r2.status_code == 200 and r2.json()["auspicious"] is True
