"""Production-readiness tests for M1-M6 completion, South/East PDF, Research Lab, Appointments, and concurrent load."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor

from fastapi.testclient import TestClient

from parashar.api.app import create_app


def test_m4_m5_m6_research_appointments_and_south_east_pdf() -> None:
    client = TestClient(create_app())
    payload = {
        "local": "1990-05-15T10:30:00",
        "zone": "Asia/Kolkata",
        "latitude": 28.6139,
        "longitude": 77.2090,
        "ayanamsa": "LAHIRI",
    }

    # Bulk import + Varga D9 & degree search + SME annotation + AI correction + Dashboard
    bulk = client.post(
        "/v1/research/bulk-import",
        json={
            "charts": [
                {
                    "case_id": "bulk-1",
                    "source": "pilot",
                    "birth": payload,
                    "events": [{"domain": "career"}],
                },
                {
                    "case_id": "bulk-2",
                    "source": "pilot",
                    "birth": {**payload, "local": "1992-08-20T14:15:00"},
                    "events": [{"domain": "marriage"}],
                },
            ]
        },
    )
    assert bulk.status_code == 200 and bulk.json()["imported_count"] == 2

    srch_deg = client.get("/v1/research/search?planet_deg_range=SU:0-360")
    assert srch_deg.status_code == 200 and srch_deg.json()["count"] >= 2

    ann = client.post(
        "/v1/research/annotate",
        json={"case_id": "bulk-1", "reviewer": "acharya-1", "rating": 4, "notes": "Strong 10th"},
    )
    assert ann.status_code == 200 and ann.json()["rating"] == 4

    corr = client.post(
        "/v1/research/corrections",
        json={
            "question": "Career?",
            "original_summary": "Moderate",
            "corrected_text": "Strong Saturn AD",
        },
    )
    assert corr.status_code == 200 and corr.json()["id"].startswith("corr-")

    dash = client.get("/v1/research/dashboard")
    assert dash.status_code == 200
    assert dash.json()["total_charts"] >= 2
    assert dash.json()["sme_annotations"] >= 1
    assert dash.json()["ai_corrections"] >= 1

    # Appointment Calendar
    ap1 = client.post(
        "/v1/workspace/appointments",
        json={
            "client_id": "c-1",
            "title": "Varshaphal Review",
            "scheduled_at": "2026-12-20T10:00:00",
        },
        headers={"X-Actor-Id": "astro-1", "X-Actor-Role": "ASTROLOGER"},
    )
    assert ap1.status_code == 200 and ap1.json()["status"] == "SCHEDULED"

    ap_list = client.get(
        "/v1/workspace/appointments",
        headers={"X-Actor-Id": "astro-1", "X-Actor-Role": "ASTROLOGER"},
    )
    assert ap_list.status_code == 200 and len(ap_list.json()) >= 1

    # South & East Indian PDF
    pdf_s = client.post(
        "/v1/kundali/report.pdf?lang=en&extended=false&chart_style=SOUTH", json=payload
    )
    assert pdf_s.status_code == 200 and pdf_s.content[:4] == b"%PDF"

    pdf_e = client.post(
        "/v1/kundali/report.pdf?lang=en&extended=false&chart_style=EAST", json=payload
    )
    assert pdf_e.status_code == 200 and pdf_e.content[:4] == b"%PDF"

    # UI wiring verification
    ui_html = client.get("/").text
    assert "runWhatIfAsk" in ui_html
    assert "saveAiCorrection" in ui_html
    assert "loadResearchDashboard" in ui_html
    assert "scheduleAppt" in ui_html


def test_concurrent_load_16_requests() -> None:
    app = create_app()
    payload = {
        "local": "1990-05-15T10:30:00",
        "zone": "Asia/Kolkata",
        "latitude": 28.6139,
        "longitude": 77.2090,
        "ayanamsa": "LAHIRI",
    }

    def _hit(i: int) -> int:
        with TestClient(app) as c:
            if i % 3 == 0:
                return c.get("/v1/health/ready").status_code
            if i % 3 == 1:
                return c.get("/v1/ayanamsas").status_code
            return c.post("/v1/kundali", json=payload).status_code

    with ThreadPoolExecutor(max_workers=8) as pool:
        codes = list(pool.map(_hit, range(16)))
    assert all(code == 200 for code in codes)
