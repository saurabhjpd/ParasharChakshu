"""Sprint 7 Production Readiness Tests: Security, HMAC Auth, E2E Workflows A-H & Backup."""

from __future__ import annotations

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from parashar.api.app import create_app
from parashar.services.auth import issue_actor_token
from parashar.services.platform import PlatformService

_BIRTH = {
    "local": "1990-05-15T10:30:00",
    "latitude": 28.6139,
    "longitude": 77.2090,
    "zone": "Asia/Kolkata",
    "name": "Test Subject",
}


def test_security_unsigned_admin_blocked_and_hmac_bearer_enforced(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    client = TestClient(create_app(db_path=tmp_path / "sec.db"))

    # astro-1 creates a private client
    cid = client.post(
        "/v1/clients",
        headers={"X-Actor-Id": "astro-1", "X-Actor-Role": "ASTROLOGER"},
        json={"name": "Private Client"},
    ).json()["id"]

    # Untrusted client trying to spoof X-Actor-Role: ADMIN must be denied (403)
    spoof = client.get(
        f"/v1/clients/{cid}",
        headers={"X-Actor-Id": "attacker", "X-Actor-Role": "ADMIN"},
    )
    assert spoof.status_code == 403

    # Signed ADMIN Bearer token succeeds
    tok_admin = issue_actor_token("super-admin", "ADMIN")
    ok_admin = client.get(
        f"/v1/clients/{cid}",
        headers={"Authorization": f"Bearer {tok_admin}"},
    )
    assert ok_admin.status_code == 200

    monkeypatch.setenv("PARASHAR_AUTH_SECRET", "local-test-only-strict-auth-signing-key")
    # Strict mode rejects unsigned requests with 401
    monkeypatch.setenv("PARASHAR_REQUIRE_SIGNED_AUTH", "true")
    assert client.get(f"/v1/clients/{cid}", headers={"X-Actor-Id": "astro-1"}).status_code == 401
    tok_a1 = issue_actor_token("astro-1", "ASTROLOGER")
    assert (
        client.get(f"/v1/clients/{cid}", headers={"Authorization": f"Bearer {tok_a1}"}).status_code
        == 200
    )


def test_e2e_workflows_a_through_h_and_backup_restore(tmp_path: Path) -> None:
    db_file = tmp_path / "e2e.db"
    client = TestClient(create_app(db_path=db_file))

    # Health & Correlation ID
    h = client.get("/v1/health/ready")
    assert h.status_code == 200
    assert h.json()["status"] == "READY"
    assert "X-Request-Id" in h.headers

    # A. Ordinary user creates and saves a Kundali
    k1 = client.post("/v1/library/kundalis", json={"name": "User K1", "birth": _BIRTH}).json()

    # B. User asks a question in EN & HI
    q_en = client.post(
        "/v1/decision/investigate",
        json={**_BIRTH, "question": "How is my career?", "lang": "en", "mode": "simple"},
    )
    q_hi = client.post(
        "/v1/decision/investigate",
        json={**_BIRTH, "question": "मेरा करियर कैसा रहेगा?", "lang": "hi", "mode": "detailed"},
    )
    assert q_en.status_code == 200 and q_hi.status_code == 200

    # C. User generates & retrieves a configured PDF report
    rep = client.post(
        "/v1/library/reports",
        json={"kundali_id": k1["id"], "title": "E2E Dossier", "language": "hi"},
    ).json()
    pdf = client.get(f"/v1/library/reports/{rep['id']}/pdf")
    assert pdf.status_code == 200 and pdf.content.startswith(b"%PDF-")

    # D & E. Astrologer creates client, multiple Kundalis, and consultation notes
    cl = client.post(
        "/v1/clients",
        headers={"X-Actor-Id": "astro-1"},
        json={"name": "Client X", "kundali_ids": [k1["id"]]},
    ).json()
    con = client.post(
        "/v1/consultations",
        headers={"X-Actor-Id": "astro-1"},
        json={"client_id": cl["id"], "kundali_id": k1["id"], "question": "Career?"},
    )
    assert con.status_code == 200

    # F. Birth-time correction & report version regeneration
    client.patch(
        f"/v1/library/kundalis/{k1['id']}",
        json={"birth": {**_BIRTH, "local": "1990-05-15T10:35:00"}},
    )
    reg = client.post(f"/v1/library/reports/{rep['id']}/regenerate").json()
    assert reg["current_version"] == "1.1"

    # G. Share & revoke (cross-actor revoke blocked with 403)
    sh = client.post(
        f"/v1/reports/{rep['id']}/share",
        headers={"X-Actor-Id": "astro-1"},
        json={"ttl_hours": 24},
    ).json()
    assert (
        client.post(
            f"/v1/share/{sh['token']}/revoke",
            headers={"X-Actor-Id": "astro-2"},
        ).status_code
        == 403
    )
    assert (
        client.post(
            f"/v1/share/{sh['token']}/revoke",
            headers={"X-Actor-Id": "astro-1"},
        ).status_code
        == 200
    )

    # H. Researcher inspects specialist source & scholar evidence
    assert client.get("/v1/knowledge/specialist/PRASNA").status_code == 200

    # Backup & Restore verification
    plat = PlatformService(db_path=db_file)
    bkp = tmp_path / "backup.db"
    plat.backup_to(bkp)
    restored = PlatformService(db_path=bkp).list_clients(actor_id="astro-1")
    assert len(restored) == 1
