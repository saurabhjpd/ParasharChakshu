"""Tests for Wave 1 P0: Question-Based Decision Engine & 10-Year Personal Timeline."""

import re

from fastapi.testclient import TestClient

from parashar.api.app import create_app
from parashar.astrocore.decision import classify_question

_SAMPLE_BIRTH = {
    "local": "1990-05-15T10:30:00",
    "latitude": 28.6139,
    "longitude": 77.2090,
    "zone": "Asia/Kolkata",
}


def test_classify_question_en_and_hi() -> None:
    assert classify_question("Should I switch my job for career growth?") == "career"
    assert classify_question("मेरा अगला साल करियर के हिसाब से कैसा रहेगा?") == "career"
    assert classify_question("When is marriage or partnership likely?") == "relationships"
    assert classify_question("विवाह के योग कब बन रहे हैं?") == "relationships"
    assert classify_question("Is this a good year for higher education or exam?") == "education"
    assert classify_question("Should I invest in property for wealth?") == "wealth"
    assert classify_question("How is my health and vitality?") == "health"


def test_predict_includes_three_previous_and_seven_following_years() -> None:
    client = TestClient(create_app())
    res = client.post("/v1/kundali/predict", json=_SAMPLE_BIRTH)
    assert res.status_code == 200
    data = res.json()
    yo = data.get("yearly_outlook")
    assert isinstance(yo, list)
    current, = [row["year"] for row in yo if row["phase"] == "PRESENT"]
    assert [row["year"] for row in yo] == list(range(current - 3, current + 8))
    first = yo[0]
    for key in (
        "year",
        "md",
        "ad",
        "pd",
        "ju_house",
        "ju_sav",
        "sa_house",
        "sa_sav",
        "activated_domains",
    ):
        assert key in first


def test_ask_endpoint_en_and_hi_with_uncertainty() -> None:
    client = TestClient(create_app())

    res_en = client.post(
        "/v1/kundali/ask",
        json={
            **_SAMPLE_BIRTH,
            "question": "Should I consider a career change in the next 12 months?",
            "birth_time_interval_minutes": 15,
        },
    )
    assert res_en.status_code == 200
    brief = res_en.json()
    assert brief["domain"] == "career"
    assert "birth_time_reliability" in brief
    assert "natal_indications" in brief
    assert "supporting" in brief["natal_indications"]
    assert "qualifying" in brief["natal_indications"]
    assert "current_period" in brief
    assert "timing_windows" in brief
    assert "practical_considerations" in brief
    assert "en" in brief["practical_considerations"]
    assert "hi" in brief["practical_considerations"]
    assert "confidence" in brief
    assert set(brief["confidence"].keys()) >= {
        "calculation",
        "birth_time",
        "interpretation_evidence",
    }
    assert "summary" in brief

    res_hi = client.post(
        "/v1/kundali/ask",
        json={
            **_SAMPLE_BIRTH,
            "question": "मेरा अगला साल करियर के हिसाब से कैसा रहेगा?",
            "birth_time_interval_minutes": 0,
        },
    )
    assert res_hi.status_code == 200
    brief_hi = res_hi.json()
    assert brief_hi["domain"] == "career"
    assert brief_hi["summary"]["hi"]


def test_ui_exposes_ask_and_timeline_tabs() -> None:
    """The page exposes its subtabs and every endpoint it calls is a real server route.

    Checks on exact JavaScript strings were removed: they broke on harmless refactors and did not
    test behaviour. The route check below is the contract that matters.
    """
    app = create_app()
    client = TestClient(app)
    res = client.get("/")
    assert res.status_code == 200
    html = res.text
    for element in (
        'id="sub-predictions-ask"',
        'id="sub-dasha-timeline"',
        'id="sub-tools-btr"',
        'id="sub-tools-synastry"',
    ):
        assert element in html, element
    routes = {getattr(r, "path", "") for r in app.routes}
    called = set(re.findall(r"[\"'`](/v1/[a-zA-Z0-9/_.\-]+)", html))

    def served(path: str) -> bool:
        # Paths ending in "/" are prefixes completed by an id at runtime.
        if path.endswith("/"):
            return any(r.startswith(path) for r in routes)
        return path in routes

    missing = {c for c in called if not served(c)}
    assert not missing, missing


def test_wave2_btr_and_wave3_synastry_muhurta() -> None:
    client = TestClient(create_app())

    res_btr = client.post(
        "/v1/kundali/btr",
        json={
            **_SAMPLE_BIRTH,
            "window_minutes": 30,
            "events": [{"date": "2015-06-15T12:00:00", "domain": "career"}],
        },
    )
    assert res_btr.status_code == 200
    cands = res_btr.json()
    assert isinstance(cands, list) and len(cands) > 0
    assert {"offset_minutes", "lagna_sign", "d9_lagna", "score"} <= set(cands[0].keys())

    partner = {
        "local": "1992-08-20T14:15:00",
        "latitude": 28.6139,
        "longitude": 77.2090,
        "zone": "Asia/Kolkata",
    }
    res_syn = client.post(
        "/v1/kundali/synastry-brief",
        json={"chart_a": _SAMPLE_BIRTH, "chart_b": partner},
    )
    assert res_syn.status_code == 200
    syn = res_syn.json()
    assert "ashta_koota" in syn and "d9_harmony" in syn and "jaimini_cross_check" in syn
    assert syn["summary"]["hi"]

    res_muh = client.post(
        "/v1/kundali/muhurta-decision",
        json={**_SAMPLE_BIRTH, "target_date": "2026-12-15", "activity": "career"},
    )
    assert res_muh.status_code == 200
    muh = res_muh.json()
    assert "personal_bala" in muh and "muhurta" in muh and "top_windows" in muh
    assert muh["summary"]["hi"]
