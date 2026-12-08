"""Sprint 6 Acceptance Tests: Client Management, Consultation Copilot, Sharing, Privacy & Dashboard."""

from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient

from parashar.api.app import create_app

_BIRTH = {
    "local": "1990-05-15T10:30:00",
    "latitude": 28.6139,
    "longitude": 77.2090,
    "zone": "Asia/Kolkata",
}


def test_sprint6_client_consultation_privacy_sharing_dashboard(tmp_path: Path) -> None:
    client = TestClient(create_app(db_path=tmp_path / "s6.db"))

    # 1. Save two Kundalis for one client
    k1 = client.post(
        "/v1/library/kundalis", json={"name": "Client Primary", "birth": _BIRTH}
    ).json()
    k2 = client.post("/v1/library/kundalis", json={"name": "Client Spouse", "birth": _BIRTH}).json()

    cl = client.post(
        "/v1/clients",
        headers={"X-Actor-Id": "astro-1"},
        json={
            "name": "Aarav",
            "contact": {"phone": "9999999999"},
            "kundali_ids": [k1["id"], k2["id"]],
        },
    )
    assert cl.status_code == 200
    cid = cl.json()["id"]
    assert len(cl.json()["kundali_ids"]) == 2

    # 2. Access control: another astrologer cannot read astro-1's private client
    assert (
        client.get(
            f"/v1/clients/{cid}", headers={"X-Actor-Id": "astro-2", "X-Actor-Role": "ASTROLOGER"}
        ).status_code
        == 403
    )
    assert (
        client.get(
            f"/v1/clients/{cid}", headers={"X-Actor-Id": "astro-1", "X-Actor-Role": "ASTROLOGER"}
        ).status_code
        == 200
    )

    # 3. Consultation Copilot: preserves engine investigation separately from private notes
    con = client.post(
        "/v1/consultations",
        headers={"X-Actor-Id": "astro-1"},
        json={
            "client_id": cid,
            "kundali_id": k1["id"],
            "question": "Should I switch my career?",
            "astrologer_notes": "Private consultation note",
            "follow_up_date": "2027-01-15",
        },
    ).json()
    con_id = con["id"]
    assert "evidence_trace" in con["investigation"]
    assert (
        client.get(f"/v1/consultations/{con_id}", headers={"X-Actor-Id": "astro-2"}).status_code
        == 403
    )

    upd = client.patch(
        f"/v1/consultations/{con_id}",
        headers={"X-Actor-Id": "astro-1"},
        json={
            "edited_summary": "Astrologer refined brief",
            "rule_feedback": {"R-SYN-0007": "accept"},
        },
    ).json()
    assert upd["edited_summary"] == "Astrologer refined brief"
    assert upd["investigation"]["domain"] == "career"

    # 4. Report Sharing & Revocation
    rep = client.post(
        "/v1/library/reports",
        json={"kundali_id": k1["id"], "title": "Career Dossier"},
    ).json()
    sh = client.post(f"/v1/reports/{rep['id']}/share", json={"ttl_hours": 24}).json()
    tok = sh["token"]
    assert client.get(f"/v1/share/{tok}").status_code == 200
    assert client.post(f"/v1/share/{tok}/revoke").status_code == 200
    assert client.get(f"/v1/share/{tok}").status_code == 410

    # 5. Workspace Dashboard
    dash = client.get("/v1/workspace/dashboard", headers={"X-Actor-Id": "astro-1"}).json()
    assert dash["modes"] == ["STANDARD", "PROFESSIONAL"]
    assert dash["counts"]["clients"] == 1
    assert dash["counts"]["consultations"] == 1
