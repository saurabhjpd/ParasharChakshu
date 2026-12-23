"""Tests for remaining astrological systems, chakras, complementary modules, exports, and UI."""

from __future__ import annotations

from fastapi.testclient import TestClient

from parashar.api.app import create_app
from parashar.astrocore.dasha import build_dasha, prana_periods, sookshma_periods
from parashar.astrocore.vargas import varga_sign


def test_all_vargas_and_prana_dasha() -> None:
    for div in (
        1,
        2,
        3,
        4,
        5,
        6,
        7,
        8,
        9,
        10,
        11,
        12,
        16,
        20,
        24,
        27,
        30,
        40,
        45,
        60,
        81,
        108,
        144,
    ):
        s = varga_sign(123.45, div)
        assert 1 <= s <= 12

    res = build_dasha(123.45)
    pd = res.maha[0].children[0].children[0]
    sk = sookshma_periods(pd)[0]
    pr = prana_periods(sk)
    assert len(pr) == 9 and pr[0].level == 5


def test_kp_horary_chakras_complementary_export_and_favicon() -> None:
    client = TestClient(create_app())
    payload = {
        "local": "1990-05-15T10:30:00",
        "zone": "Asia/Kolkata",
        "latitude": 28.6139,
        "longitude": 77.2090,
        "ayanamsa": "LAHIRI",
    }

    assert client.get("/favicon.ico").status_code == 200
    assert len(client.get("/v1/ecosystem/manifest").json()["mcp_tools"]) >= 6

    kh = client.post("/v1/kp/horary?horary_number=108", json=payload)
    assert kh.status_code == 200
    kd = kh.json()
    assert kd["horary"]["horary_number"] == 108
    assert "sub_sub_sub_lord" in kd["horary"]
    assert len(kd["ruling_planets"]["ruling_planets"]) >= 2

    chk = client.post("/v1/kundali/chakras", json=payload)
    assert chk.status_code == 200
    cd = chk.json()
    assert "kota_chakra" in cd and "pancha_pakshi" in cd and "tithi_pravesh" in cd
    assert len(cd["ashta_karakas"]) == 8
    assert len(cd["sthira_dasha"]) == 12
    assert len(cd["shoola_dasha"]) == 12

    num = client.post(
        "/v1/complementary/numerology", json={"name": "Sample", "birth_date": "1990-05-15"}
    )
    assert num.status_code == 200 and num.json()["driver_number"] == 6

    vas = client.post(
        "/v1/complementary/vastu", json={"birth_year": 1990, "gender": "M", "facing": "North"}
    )
    assert vas.status_code == 200 and "kua_number" in vas.json()

    csv_r = client.post("/v1/kundali/export?fmt=csv", json=payload)
    assert csv_r.status_code == 200 and "body,sign,sign_name" in csv_r.text

    html_r = client.post("/v1/kundali/export?fmt=html", json=payload)
    assert html_r.status_code == 200 and "ParasharChakshu Export" in html_r.text

    ui_html = client.get("/").text
    assert "runTraditionalChakras" in ui_html
    assert "runKpHorary" in ui_html
    assert "runNumVastu" in ui_html
    assert "exportKundaliCsv" in ui_html
    assert "monthly_phaladesh" in ui_html

    fc = client.post("/v1/forecast", json=payload)
    assert fc.status_code == 200
    months = fc.json()["monthly_phaladesh"]
    assert len(months) == 12
    for row in months:
        assert 10 <= row["word_count"]["hi"] < 100
        assert 10 <= row["word_count"]["en"] < 100
        assert "महादशा" in row["basis"]["hi"]
        assert "उपाय:" in row["text"]["hi"]
        assert "Upaya:" in row["text"]["en"]

    conn_pub = client.get("/v1/knowledge/connective")
    assert conn_pub.status_code == 200
    pub_rules = conn_pub.json()["rules"]
    assert all(not r["draft"] for r in pub_rules)
    assert len(pub_rules) == 1879

    conn_all = client.get("/v1/knowledge/connective?include_drafts=true")
    assert conn_all.status_code == 200
    assert conn_all.json()["count"] == 1923

    conn_taj = client.get("/v1/knowledge/connective?bank=tajika&include_drafts=true")
    assert conn_taj.status_code == 200
    assert conn_taj.json()["count"] == 122

    conn_jai = client.get("/v1/knowledge/connective?bank=jaimini&include_drafts=true")
    assert conn_jai.status_code == 200
    assert conn_jai.json()["count"] == 8
    assert all(r.get("aspect_system") == "jaimini" for r in conn_jai.json()["rules"])

    conn_lp = client.get("/v1/knowledge/connective?bank=laghu_parashari&include_drafts=true")
    assert conn_lp.status_code == 200
    assert conn_lp.json()["count"] == 12

    conn_nk = client.get("/v1/knowledge/connective?bank=nakshatra")
    assert conn_nk.status_code == 200
    nk_profiles = [r for r in conn_nk.json()["rules"] if r["id"].startswith("NK-")]
    assert len(nk_profiles) == 27
    assert sum(len(r["pada_navamsha_signs"]) for r in nk_profiles) == 108

    val = client.get("/v1/knowledge/connective/validate")
    assert val.status_code == 200
    vd = val.json()
    assert vd["acyclic"] is True and vd["total_rules"] == 1923 and vd["draft_rules"] == 44
    assert vd["aspect_system_counts"] == {"parashari": 1793, "tajika": 122, "jaimini": 8}

    assert client.get("/v1/knowledge/guard?topic=lifespan").json()["allowed"] is False
    assert client.get("/v1/knowledge/guard?topic=pregnancy").json()["allowed"] is False
    assert client.get("/v1/knowledge/guard?topic=career").json()["allowed"] is True

    pl = client.get("/v1/places?q=Abhanpur").json()
    assert len(pl) >= 1 and pl[0]["zone"] == "Asia/Kolkata"

    # Legacy text is quarantined. Neither filters nor ordinary requests may expose it.
    for query in ("limit=10", "source=KUNDLI_PRO_DEF&limit=5"):
        legacy = client.get(f"/v1/knowledge/legacy?{query}")
        assert legacy.status_code == 410
        assert legacy.json()["detail"]["code"] == "LEGACY_CORPUS_DISABLED"
        assert "rows" not in legacy.json()

    pr = client.post("/v1/kundali/predict", json=payload)
    assert pr.status_code == 200
    ci = pr.json()["connective_insights"]
    assert len(ci) >= 15
    ci_ids = {r["id"] for r in ci}
    assert any(x.startswith("NK-") for x in ci_ids)
    assert any(x.startswith("PADA-") for x in ci_ids)
    assert any(x.startswith("MDAD-") for x in ci_ids)
    assert any(x.startswith("GOCH-") for x in ci_ids)
    assert "connective_insights" in ui_html


def test_20_chart_deterministic_cross_check() -> None:
    client = TestClient(create_app())
    for i in range(20):
        yr = 1975 + i
        mo = (i % 12) + 1
        dy = (i % 27) + 1
        hr = (i * 3) % 24
        req = {
            "local": f"{yr:04d}-{mo:02d}-{dy:02d}T{hr:02d}:15:00",
            "zone": "Asia/Kolkata",
            "latitude": 12.97 + (i % 10),
            "longitude": 77.59 + (i % 10) * 0.5,
            "ayanamsa": "LAHIRI",
        }
        kr = client.post("/v1/kundali", json=req)
        assert kr.status_code == 200
        kd = kr.json()
        assert 1 <= kd["lagna"]["sign"] <= 12
        assert len([p for p in kd["dasha"]["periods"] if p["level"] == 1]) == 9
        vr = client.post(f"/v1/varshaphal/evaluate?target_year={2026}", json=req)
        assert vr.status_code == 200
        assert 1 <= vr.json()["muntha_sign"] <= 12
