"""M2 API tests: OpenAPI contract, rate limiting, PII-free logging, UI, PDF, interpret, forecast."""

from __future__ import annotations

import logging

import pytest
from fastapi.testclient import TestClient

from parashar.api.app import create_app
from parashar.knowledge.corpus import SCHOOL_PRECEDENCE, load_corpus
from parashar.timeephem.ephemeris import SkyfieldEphemeris

BODY = {
    "local": "1990-05-15T10:30:00",
    "latitude": 28.6139,
    "longitude": 77.209,
    "zone": "Asia/Kolkata",
}


@pytest.fixture(scope="module")
def eph() -> SkyfieldEphemeris:
    return SkyfieldEphemeris()


def test_corpus_loads_and_passes_lint():
    rules, release_hash = load_corpus()
    assert len(rules) >= 14
    assert len(release_hash) == 64
    assert SCHOOL_PRECEDENCE[0] == "BPHS"


def test_openapi_contract(eph):
    app = create_app(eph)
    spec = app.openapi()
    expected = {
        "/",
        "/v1/kundali",
        "/v1/kundali/chart.svg",
        "/v1/kundali/uncertainty",
        "/v1/kundali/interpret",
        "/v1/kundali/report.pdf",
        "/v1/forecast",
        "/v1/forecast/jobs",
        "/v1/forecast/jobs/{job_id}",
        "/v1/places",
    }
    assert expected <= set(spec["paths"].keys())


def test_rate_limit_and_pii_free_logging(eph, caplog):
    c = TestClient(create_app(eph, rate_limit_rpm=2))
    with caplog.at_level(logging.INFO, logger="parashar.api"):
        r1 = c.post("/v1/kundali", json=dict(BODY, name="SecretPersonName"))
        r2 = c.get("/v1/places?q=Delhi")
        r3 = c.get("/v1/places?q=Delhi")
    assert r1.status_code == 200 and r2.status_code == 200 and r3.status_code == 429
    log_text = "\n".join(rec.getMessage() for rec in caplog.records)
    assert "SecretPersonName" not in log_text
    assert "28.6139" not in log_text


def test_ui_interpret_pdf_and_forecast_endpoints(eph):
    c = TestClient(create_app(eph))
    ui = c.get("/")
    assert ui.status_code == 200 and "Parashar Chakshu" in ui.text

    kb = c.post("/v1/kundali/interpret", json=BODY)
    assert kb.status_code == 200
    kb_data = kb.json()
    assert kb_data["status"] == "OK" and len(kb_data["statements"]) >= 1
    assert all("en" in s["text"] and "hi" in s["text"] for s in kb_data["statements"])

    pdf = c.post("/v1/kundali/report.pdf", json=BODY)
    assert pdf.status_code == 200 and pdf.headers["content-type"] == "application/pdf"
    assert pdf.content.startswith(b"%PDF-1.") and pdf.content.rstrip().endswith(b"%%EOF")
    pdf_west = c.post(
        "/v1/kundali/report.pdf?lang=hi&devanagari_digits=false&display_zone=Asia/Kolkata",
        json=BODY,
    )
    assert pdf_west.status_code == 200
    assert c.post("/v1/kundali/report.pdf?display_zone=Invalid/Zone", json=BODY).status_code == 422

    fc = c.post("/v1/forecast", json=dict(BODY, days=30))
    assert fc.status_code == 200 and "events" in fc.json()

    job = c.post("/v1/forecast/jobs", json=dict(BODY, days=15)).json()
    st = c.get(f"/v1/forecast/jobs/{job['job_id']}").json()
    assert st["status"] == "DONE" and "fingerprint" in st["result"]
