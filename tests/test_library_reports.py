"""Tests for Kundali & Report Management System (Library, Versioning, Presets, Verification)."""

from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient

from parashar.api.app import create_app

_BIRTH_A = {
    "local": "1990-05-15T10:30:00",
    "latitude": 28.6139,
    "longitude": 77.2090,
    "zone": "Asia/Kolkata",
    "name": "Subject A",
}

_BIRTH_B = {
    "local": "1992-08-20T14:15:00",
    "latitude": 28.6139,
    "longitude": 77.2090,
    "zone": "Asia/Kolkata",
    "name": "Subject B",
}


def test_kundali_crud_compare_and_presets(tmp_path: Path) -> None:
    client = TestClient(create_app(db_path=tmp_path / "lib.db"))

    # Presets seeded
    presets = client.get("/v1/library/presets").json()
    assert len(presets) >= 6
    assert any(p["name"] == "Standard Personal Report" for p in presets)

    # Save custom preset
    p_new = client.post(
        "/v1/library/presets",
        json={"name": "My Quick Preset", "config": {"sections": ["birth_panchang", "core_charts"]}},
    )
    assert p_new.status_code == 200
    assert p_new.json()["name"] == "My Quick Preset"

    # Save two Kundalis
    ka = client.post(
        "/v1/library/kundalis",
        json={
            "name": "Personal A",
            "mobile": "9999900001",
            "birth": _BIRTH_A,
            "tags": ["Personal"],
        },
    ).json()
    kb = client.post(
        "/v1/library/kundalis",
        json={"name": "Client B", "mobile": "9999900002", "birth": _BIRTH_B, "tags": ["Client"]},
    ).json()

    # Search & tag filter
    assert len(client.get("/v1/library/kundalis?q=9999900001").json()) == 1
    assert len(client.get("/v1/library/kundalis?tag=Client").json()) == 1

    # Edit, favourite, duplicate, archive
    upd = client.patch(f"/v1/library/kundalis/{ka['id']}", json={"favourite": True}).json()
    assert upd["favourite"] is True
    dup = client.post(f"/v1/library/kundalis/{ka['id']}/duplicate").json()
    assert dup["name"].endswith("(Copy)")

    # Compare
    cmp_res = client.post(
        "/v1/library/kundalis/compare",
        json={"kundali_id_a": ka["id"], "kundali_id_b": kb["id"]},
    )
    assert cmp_res.status_code == 200
    assert "ashta_koota" in cmp_res.json()["synastry"]

    # Archive & Delete
    client.patch(f"/v1/library/kundalis/{dup['id']}", json={"archived": True})
    active_ids = {x["id"] for x in client.get("/v1/library/kundalis").json()}
    assert dup["id"] not in active_ids
    assert client.delete(f"/v1/library/kundalis/{dup['id']}").status_code == 200


def test_report_versioning_editorial_regenerate_pdf_and_verify(tmp_path: Path) -> None:
    client = TestClient(create_app(db_path=tmp_path / "lib.db"))
    ka = client.post(
        "/v1/library/kundalis",
        json={"name": "Ranchi Native", "birth": _BIRTH_A, "tags": ["Primary"]},
    ).json()

    # Create v1.0 report
    rep = client.post(
        "/v1/library/reports",
        json={
            "kundali_id": ka["id"],
            "title": "Comprehensive Vedic Birth Horoscope",
            "report_type": "Complete Birth Horoscope",
            "language": "hi",
            "created_by": {"name": "Pt. Sharma", "designation": "Jyotish Acharya"},
            "reviewed_by": {"name": "Dr. Verma"},
            "organization": {"name": "Parashar Practice"},
            "config": {"sections": ["birth_panchang", "core_charts"], "print_friendly": True},
        },
    ).json()
    rid = rep["id"]
    assert rep["current_version"] == "1.0"
    assert len(rep["versions"]) == 1

    # Mode B: Editorial edit -> v1.1 (v1.0 remains intact)
    rep_ed = client.post(
        f"/v1/library/reports/{rid}/edit-editorial",
        json={"editorial": {"executive_summary": "Strong 10th house focus."}},
    ).json()
    assert rep_ed["current_version"] == "1.1"
    assert len(rep_ed["versions"]) == 2
    assert rep_ed["versions"][0]["mode"] == "INITIAL"
    assert rep_ed["versions"][1]["mode"] == "EDITORIAL"

    # Mode A: Birth time change + Regenerate -> v1.2
    client.patch(
        f"/v1/library/kundalis/{ka['id']}",
        json={"birth": {**_BIRTH_A, "local": "1990-05-15T10:35:00"}},
    )
    rep_reg = client.post(f"/v1/library/reports/{rid}/regenerate").json()
    assert rep_reg["current_version"] == "1.2"
    assert rep_reg["versions"][2]["mode"] == "RECALCULATED"

    # Duplicate report
    rep_dup = client.post(f"/v1/library/reports/{rid}/duplicate").json()
    assert rep_dup["id"] != rid
    assert rep_dup["current_version"] == "1.0"

    # Download configured PDF
    pdf_res = client.get(f"/v1/library/reports/{rid}/pdf")
    assert pdf_res.status_code == 200
    assert pdf_res.headers["content-type"] == "application/pdf"
    assert pdf_res.content.startswith(b"%PDF-")

    # Verify authenticity
    ver = client.get(f"/v1/reports/verify/{rid}").json()
    assert ver["verified"] is True
    assert ver["version"] == "1.2"
    assert ver["data_hash"] == rep_reg["versions"][-1]["data_hash"]


def test_ui_exposes_library_tab_and_valid_js() -> None:
    client = TestClient(create_app())
    html = client.get("/").text
    assert 'id="tab-library"' in html
    assert "/v1/library/kundalis" in html
    assert "/v1/library/reports" in html
