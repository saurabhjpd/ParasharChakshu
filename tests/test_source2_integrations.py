"""Tests for Source 2 (HorExPro / KUNDLI-PRO) astrological table integrations."""

from __future__ import annotations

from datetime import UTC, datetime

from fastapi.testclient import TestClient

from parashar.api.app import create_app
from parashar.api.render import render_sudarshan_chakra_svg
from parashar.astrocore.dasha import build_tribhagi_dasha
from parashar.astrocore.jaimini import (
    arudha_padas_mode,
    compute_17_upagrahas,
    extended_special_lagnas,
)
from parashar.astrocore.kp import kp_table
from parashar.astrocore.matching import ashta_koota
from parashar.astrocore.muhurta import list_muhurta_events, score_muhurta_event
from parashar.astrocore.source2_tables import AYANAMSA_MODES, SAHAM_CATALOG
from parashar.astrocore.strength import compute_avasthas
from parashar.astrocore.varshaphal import compute_panchavargiya_bala, compute_sahams
from parashar.timeephem.geocoding import COUNTRY_GMT_OFFSETS, lookup_country_gmt_offset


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


def test_source2_panchavargiya_jaimini_upagrahas_geo_and_sadesati() -> None:
    lons = {"SU": 10.0, "MO": 33.0, "MA": 298.0, "ME": 165.0, "JU": 95.0, "VE": 357.0, "SA": 200.0}
    pb = compute_panchavargiya_bala(lons)
    assert pb["SU"]["uchcha"] == 20.0
    assert pb["MO"]["uchcha"] == 20.0

    dt = datetime(1990, 5, 15, 6, 0, tzinfo=UTC)
    sl = extended_special_lagnas(40.0, 30.0, 125.0, dt, None)
    assert {
        "hora_lagna_sign",
        "ghatika_lagna_sign",
        "varnada_lagna_sign",
        "bhava_lagna_sign",
        "indu_lagna_sign",
        "sree_lagna_sign",
    } <= set(sl.keys())

    ps = {"SU": 5, "MO": 4, "MA": 1, "ME": 3, "JU": 9, "VE": 2, "SA": 10}
    trad = arudha_padas_mode(ps, 1, mode="TRADITIONAL")
    cond = arudha_padas_mode(ps, 1, mode="CONDITIONAL")
    assert trad["A1"] == 10 and cond["A1"] == 1

    ups = compute_17_upagrahas(30.0, 45.0)
    assert len(ups) == 17 and "Dhuma" in ups and "Mandi" in ups

    assert len(COUNTRY_GMT_OFFSETS) == 185
    assert lookup_country_gmt_offset("India") == 5.5
    assert lookup_country_gmt_offset("Nepal") == 5.5

    client = TestClient(create_app())
    payload = {
        "local": "1990-05-15T10:30:00",
        "zone": "Asia/Kolkata",
        "latitude": 28.6139,
        "longitude": 77.2090,
        "ayanamsa": "YUKTESHWAR",
    }
    r_ss = client.post("/v1/kundali/sadesati-windows?years=30", json=payload)
    assert r_ss.status_code == 200
    assert r_ss.json()["ayanamsa"] == "YUKTESHWAR"
    assert len(r_ss.json()["windows"]) >= 1

    r_sayan = client.post("/v1/kundali", json={**payload, "ayanamsa": "SAYAN"})
    assert r_sayan.status_code == 200
    assert float(r_sayan.json()["manifest"]["config"]["ayanamsa_value"]) == 0.0

    r_ay = client.get("/v1/ayanamsas")
    assert r_ay.status_code == 200 and r_ay.json()["count"] == 15

    r_master = client.post("/v1/kundali/master", json={**payload, "ayanamsa": "LAHIRI"})
    assert r_master.status_code == 200
    m = r_master.json()
    assert "extended_special_lagnas" in m["jaimini"]
    assert "arudha_padas_traditional" in m["jaimini"]
    assert "arudha_padas_conditional" in m["jaimini"]
    assert len(m["upagrahas_17"]) == 17
    assert "lajjitadi" in m["avasthas"]["SU"] and "shayanadi" in m["avasthas"]["SU"]

    presets = client.get("/v1/library/presets").json()
    preset_names = {p["name"] for p in presets}
    assert "HoroMode 1 — Horoscope" in preset_names
    assert "HoroMode 4 — Varshaphala" in preset_names

    ui_html = client.get("/").text
    assert "YUKTESHWAR" in ui_html and "SAYAN" in ui_html
    assert "loadMuhurtaEvents" in ui_html
    assert "runSadeSatiWindows" in ui_html
    assert "runVarshaphalCard" in ui_html


def test_source2_kp_tribhagi_sudarshan_and_full_pdf() -> None:
    planets = [
        {"id": "SU", "longitude": 30.5, "sign": 2, "house_whole": 1},
        {"id": "MO", "longitude": 125.0, "sign": 5, "house_whole": 4},
        {"id": "MA", "longitude": 210.0, "sign": 8, "house_whole": 7},
    ]
    kp = kp_table(planets, 15.0)
    assert len(kp["planets"]) == 3 and len(kp["cusps"]) == 12
    assert kp["planets"][0]["sub_lord"] and kp["planets"][0]["sub_sub_lord"]

    dt = datetime(1990, 5, 15, 6, 0, tzinfo=UTC)
    trib = build_tribhagi_dasha(125.0, dt)
    assert len(trib) == 9
    assert round(sum(float(str(r["years"])) for r in trib), 1) == 80.0

    svg = render_sudarshan_chakra_svg(planets, 1, 5, 2, lang="en")
    assert "<svg" in svg and "Sudarshan" in svg

    client = TestClient(create_app())
    payload = {
        "local": "1990-05-15T10:30:00",
        "zone": "Asia/Kolkata",
        "latitude": 28.6139,
        "longitude": 77.2090,
        "ayanamsa": "LAHIRI",
    }
    pdf_res = client.post("/v1/kundali/report.pdf?lang=en&extended=true", json=payload)
    assert pdf_res.status_code == 200
    assert pdf_res.content[:4] == b"%PDF"
    assert len(pdf_res.content) > 40_000
