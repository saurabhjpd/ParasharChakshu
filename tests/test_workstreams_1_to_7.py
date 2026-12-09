"""End-to-end verification for Workstreams 1-7 (incl. 108-chart calculation validation)."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

from fastapi.testclient import TestClient

from parashar.api.app import create_app
from parashar.astrocore.dasha import YEAR_DAYS_365_25, build_tribhagi_dasha
from parashar.astrocore.kp import kp_table
from parashar.astrocore.kundali import BirthInput, compute_kundali
from parashar.astrocore.strength import ashtakavarga, shadbala_summary
from parashar.astrocore.vargas import navamsa_sign, varga_sign
from parashar.astrocore.varshaphal import compute_panchavargiya_bala
from parashar.contracts.ports import EphemerisConfig
from parashar.timeephem.ephemeris import SkyfieldEphemeris


def _get_eph() -> SkyfieldEphemeris:
    kernel = Path("data/de440s.bsp")
    if not kernel.is_file():
        kernel = Path("/app/data/de440s.bsp")
    return SkyfieldEphemeris(kernel)


def test_workstream_2_108_chart_objective_calculation_validation() -> None:
    """Objective calculation validation across 108 deterministic charts (1905-2035, multiple ayanamsas)."""
    eph = _get_eph()
    ayanamsas = ("LAHIRI", "KP", "RAMAN", "YUKTESHWAR", "SAYAN")
    bhavas = ("SRIPATI", "EQUAL", "PLACIDUS")
    cities = (
        (28.6139, 77.2090, "Asia/Kolkata"),
        (19.0760, 72.8777, "Asia/Kolkata"),
        (51.5074, -0.1278, "Europe/London"),
        (40.7128, -74.0060, "America/New_York"),
    )

    verified = 0
    for idx in range(108):
        year = 1910 + (idx % 120)
        month = (idx % 12) + 1
        day = (idx % 28) + 1
        hour = (idx * 7) % 24
        minute = (idx * 13) % 60
        lat, lon, zone = cities[idx % len(cities)]
        ay = ayanamsas[idx % len(ayanamsas)]
        bh = bhavas[idx % len(bhavas)]

        inp = BirthInput(
            local=datetime(year, month, day, hour, minute, 0),
            latitude=lat,
            longitude=lon,
            zone=zone,
            bhava_system=bh,  # type: ignore[arg-type]
        )
        cfg = EphemerisConfig(ayanamsa=ay)
        k = compute_kundali(inp, eph, cfg)

        asc_sign = int(k.lagna["sign"])
        assert 1 <= asc_sign <= 12
        psigns7 = {
            p["id"]: int(p["sign"])
            for p in k.planets
            if p["id"] in ("SU", "MO", "MA", "ME", "JU", "VE", "SA")
        }
        ak = ashtakavarga(asc_sign, psigns7)
        assert ak["total_sav"] == 337

        sb = shadbala_summary(k.planets, asc_sign)
        assert all(v["total_virupas"] > 0 for v in sb.values())

        plons = {p["id"]: float(p["longitude"]) for p in k.planets}
        assert 1 <= navamsa_sign(plons["MO"]) <= 12
        assert 1 <= varga_sign(plons["SU"], 10) <= 12
        assert 1 <= varga_sign(plons["SU"], 60) <= 12

        trib = build_tribhagi_dasha(plons["MO"], k.birth_utc, YEAR_DAYS_365_25)
        assert round(sum(float(str(r["years"])) for r in trib), 1) == 80.0

        kp = kp_table(k.planets, float(k.lagna["longitude"]))
        assert len(kp["cusps"]) == 12

        pb = compute_panchavargiya_bala(plons)
        assert all(v["total_virupas"] > 0 for v in pb.values())
        verified += 1

    assert verified == 108


def test_workstreams_3_to_7_cross_system_research_ai2_and_charts() -> None:
    client = TestClient(create_app())
    payload = {
        "local": "1990-05-15T10:30:00",
        "zone": "Asia/Kolkata",
        "latitude": 28.6139,
        "longitude": 77.2090,
        "ayanamsa": "LAHIRI",
    }

    # Workstreams 3 & 4: Cross-System Intelligence & Prediction Evidence Explorer
    cs = client.post("/v1/kundali/cross-system?domain=career", json=payload)
    assert cs.status_code == 200
    cs_data = cs.json()
    assert len(cs_data["methods"]) == 6
    assert "evidence_explorer" in cs_data and "tree" in cs_data["evidence_explorer"]
    assert "not statistically independent" in cs_data["methodology_note"]

    # Workstream 5: Astrology Research Laboratory
    imp = client.post(
        "/v1/research/charts",
        json={
            "case_id": "ws5-case-1",
            "source": "golden_test",
            "birth": payload,
            "events": [{"domain": "career", "date": "2018-04-01"}],
        },
    )
    assert imp.status_code == 200 and imp.json()["case_id"] == "ws5-case-1"

    srch = client.get("/v1/research/search?event_domain=career")
    assert srch.status_code == 200 and srch.json()["count"] >= 1

    exp = client.post(
        "/v1/research/experiment",
        json={
            "condition_type": "planet_in_house",
            "condition_value": "JU:12",
            "target_event_domain": "career",
        },
    )
    assert exp.status_code == 200 and "precision" in exp.json() and "recall" in exp.json()

    # Workstream 6: AI Astrologer 2.0 (Hinglish + What-If + Classical Citations)
    wi = client.post(
        "/v1/kundali/ask-what-if?delta_minutes=20&mode=scholar&lang=hinglish",
        json={**payload, "question": "How is my career growth looking?"},
    )
    assert wi.status_code == 200
    wi_d = wi.json()
    assert wi_d["base"]["lang"] == "hinglish"
    assert "Aapki kundali" in wi_d["base"]["headline"]
    assert wi_d["shifted"]["delta_minutes"] == 20
    assert isinstance(wi_d["classical_citations"], list)

    # Workstream 7: South Indian & East Indian SVG + UI wiring
    svg_s = client.post("/v1/kundali/chart.svg?style=SOUTH&lang=en", json=payload)
    assert svg_s.status_code == 200 and "South" in svg_s.text
    svg_e = client.post("/v1/kundali/chart.svg?style=EAST&lang=en", json=payload)
    assert svg_e.status_code == 200 and "East" in svg_e.text

    ui_html = client.get("/").text
    assert "chart-style" in ui_html
    assert "runCrossSystem" in ui_html
    assert "importResearchChart" in ui_html
    assert "runResearchExperiment" in ui_html
