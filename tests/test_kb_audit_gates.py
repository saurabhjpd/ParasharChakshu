"""Automated gates for KB-20, KB-21, KB-22, KB-19, PRIV-01/02, PR-31, and FX-20/21."""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path

from fastapi.testclient import TestClient

from parashar.api.app import create_app
from parashar.astrocore.dasha import YEAR_DAYS_365_25, build_yogini_dasha
from parashar.astrocore.jaimini import chara_dasha
from parashar.astrocore.strength import ashtakavarga, shadbala_summary
from parashar.astrocore.vargas import varga_sign
from parashar.astrocore.yogas import detect_yogas
from parashar.knowledge.corpus import load_corpus, load_patrika_corpus


def test_kb19_kb22_corpora_load_and_pass_policy_lint() -> None:
    bphs, h1 = load_corpus()
    pat, h2 = load_patrika_corpus()
    assert len(bphs) >= 21 and len(h1) == 64
    assert len(pat) >= 50 and len(h2) == 64
    assert {r.id for r in bphs}.isdisjoint({r.id for r in pat})


def test_priv01_priv02_no_personal_defaults_in_ui_or_kb() -> None:
    ui_src = Path("src/parashar/api/ui.py").read_text(encoding="utf-8")
    assert "Akshat Pandey" not in ui_src
    assert "2012-08-02T13:25" not in ui_src


def test_kb20_kb21_pr31_grounded_patrika_and_barnum_control() -> None:
    client = TestClient(create_app())
    c1 = {
        "local": "1990-01-01T12:00:00",
        "latitude": 28.6139,
        "longitude": 77.2090,
        "zone": "Asia/Kolkata",
        "name": "Reference A",
    }
    c2 = {
        "local": "1985-06-15T04:10:00",
        "latitude": 19.0760,
        "longitude": 72.8777,
        "zone": "Asia/Kolkata",
        "name": "Reference B",
    }
    r1 = client.post("/v1/kundali/predict", json=c1)
    r2 = client.post("/v1/kundali/predict", json=c2)
    assert r1.status_code == 200 and r2.status_code == 200
    p1 = r1.json()["patrika_profile"]
    p2 = r2.json()["patrika_profile"]
    assert len(p1) == 8

    ids1: set[str] = set()
    for sec in p1:
        for it in sec["items"]:
            assert it["rule_id"].startswith("R-PAT-")
            assert it["tier"] in ("A", "B", "C")
            assert it["provenance"]["source_text"]
            assert it["provenance"]["reference"]
            assert isinstance(it["facts_used"], dict)
            ids1.add(it["rule_id"])

    ids2 = {it["rule_id"] for sec in p2 for it in sec["items"]}
    jaccard = len(ids1 & ids2) / len(ids1 | ids2)
    assert jaccard < 0.85, f"Barnum control failed: rule overlap {jaccard:.2f} too high"

    # KB-21: UI includes provenance toggle; PDF renders both with and without appendix
    ui_html = client.get("/").text
    assert "Source & Rule Provenance" in ui_html
    pdf_with = client.post("/v1/kundali/report.pdf?lang=hi&hide_provenance=false", json=c1)
    pdf_without = client.post("/v1/kundali/report.pdf?lang=hi", json=c1)
    assert pdf_with.status_code == 200 and pdf_with.content[:4] == b"%PDF"
    assert pdf_without.status_code == 200 and pdf_without.content[:4] == b"%PDF"
    assert len(pdf_with.content) > len(pdf_without.content)


def test_fx20_fx21_m3_m4_invariants_and_expanded_yogas() -> None:
    # Shodashvarga bounds across all supported divisions
    for div in (1, 2, 3, 4, 7, 9, 10, 12, 24, 60):
        for deg in (0.5, 14.9, 29.9, 125.4, 359.2):
            s = varga_sign(deg, div)
            assert 1 <= s <= 12

    # Ashtakavarga 337-bindu invariant
    psigns = {"SU": 1, "MO": 4, "MA": 10, "ME": 6, "JU": 4, "VE": 12, "SA": 7}
    ak = ashtakavarga(1, psigns)
    assert ak["total_sav"] == 337
    assert sum(ak["sav"]) == 337

    # Yogini 36-year cycle & Chara Dasha 12 signs
    yog = build_yogini_dasha(105.0, datetime(1990, 1, 1, 6, 30, tzinfo=UTC), YEAR_DAYS_365_25)
    assert len(yog) >= 8
    chara = chara_dasha(psigns, 1, datetime(1990, 1, 1, 6, 30, tzinfo=UTC))
    assert len(chara) == 12

    # Shadbala + Expanded Yogas (Sunapha, Vesi, Amala, Saraswati, Chatussagara, Chandra-Mangala)
    planets = [
        {
            "id": "SU",
            "sign": 1,
            "longitude": 10.0,
            "house_whole": 1,
            "house_chalit": 1,
            "dignity": "EXALTED",
            "retrograde": False,
            "combust": False,
        },
        {
            "id": "MO",
            "sign": 4,
            "longitude": 95.0,
            "house_whole": 4,
            "house_chalit": 4,
            "dignity": "OWN",
            "retrograde": False,
            "combust": False,
        },
        {
            "id": "MA",
            "sign": 4,
            "longitude": 98.0,
            "house_whole": 4,
            "house_chalit": 4,
            "dignity": "DEBILITATED",
            "retrograde": False,
            "combust": False,
        },
        {
            "id": "ME",
            "sign": 2,
            "longitude": 40.0,
            "house_whole": 2,
            "house_chalit": 2,
            "dignity": "FRIEND",
            "retrograde": False,
            "combust": False,
        },
        {
            "id": "JU",
            "sign": 10,
            "longitude": 280.0,
            "house_whole": 10,
            "house_chalit": 10,
            "dignity": "DEBILITATED",
            "retrograde": False,
            "combust": False,
        },
        {
            "id": "VE",
            "sign": 7,
            "longitude": 190.0,
            "house_whole": 7,
            "house_chalit": 7,
            "dignity": "OWN",
            "retrograde": False,
            "combust": False,
        },
        {
            "id": "SA",
            "sign": 5,
            "longitude": 130.0,
            "house_whole": 5,
            "house_chalit": 5,
            "dignity": "ENEMY",
            "retrograde": False,
            "combust": False,
        },
        {
            "id": "RA",
            "sign": 3,
            "longitude": 70.0,
            "house_whole": 3,
            "house_chalit": 3,
            "dignity": "NEUTRAL",
            "retrograde": True,
            "combust": False,
        },
        {
            "id": "KE",
            "sign": 9,
            "longitude": 250.0,
            "house_whole": 9,
            "house_chalit": 9,
            "dignity": "NEUTRAL",
            "retrograde": True,
            "combust": False,
        },
    ]
    for p in planets:
        p["vargottama"] = False
    sb = shadbala_summary(planets, 1)
    assert all(sb[p]["rupas"] > 0 for p in ("SU", "MO", "MA", "ME", "JU", "VE", "SA"))
    yids = {y["id"] for y in detect_yogas(planets, 1)}
    assert "VESI" in yids
    assert "CHANDRA_MANGALA" in yids
    assert "CHATUSSAGARA" in yids
    assert "AMALA" in yids


def test_gender_affects_spouse_karaka_and_patrika_rules() -> None:
    client = TestClient(create_app())
    base = {
        "local": "1990-01-01T12:00:00",
        "latitude": 28.6139,
        "longitude": 77.2090,
        "zone": "Asia/Kolkata",
        "name": "Reference",
    }
    rm = client.post("/v1/kundali/predict", json={**base, "gender": "M"})
    rf = client.post("/v1/kundali/predict", json={**base, "gender": "F"})
    assert rm.status_code == 200 and rf.status_code == 200
    m_ids = {it["rule_id"] for s in rm.json()["patrika_profile"] for it in s["items"]}
    f_ids = {it["rule_id"] for s in rf.json()["patrika_profile"] for it in s["items"]}
    assert {"R-PAT-0046", "R-PAT-0057"} <= m_ids
    assert {"R-PAT-0054", "R-PAT-0056"} <= f_ids
    assert "R-PAT-0054" not in m_ids
    assert "R-PAT-0046" not in f_ids
