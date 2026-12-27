import secrets
from pathlib import Path

from fastapi.testclient import TestClient

from parashar.api.app import create_app

ROOT = "/v1/account"
CHARTS = ROOT + "/library/kundalis"
WEB = {"X-PC-Client": "web"}
PROFILE = {
    "name": "Ranchi 1985",
    "birth": {
        "local": "1985-07-04T09:10:00",
        "latitude": 23.3432,
        "longitude": 85.3094,
        "zone": "Asia/Kolkata",
        "gender": "M",
        "place_name": "Ranchi, IN",
    },
}


def test_private_library(tmp_path: Path, monkeypatch):
    monkeypatch.setenv("PARASHAR_REQUIRE_SIGNED_AUTH", "true")
    path = tmp_path / "app.db"
    app = create_app(db_path=path)
    creds = {"username": "test-profile", "password": secrets.token_urlsafe(24)}
    with TestClient(app, base_url="https://testserver") as c:
        assert c.get(CHARTS).status_code == 401
        assert c.post(ROOT + "/register", json=creds).status_code == 403
        signed = c.post(ROOT + "/register", json=creds, headers=WEB)
        assert signed.status_code == 200
        assert (
            "HttpOnly" in signed.headers["set-cookie"] and "Secure" in signed.headers["set-cookie"]
        )
        assert "samesite=strict" in signed.headers["set-cookie"].lower()
        assert c.get("/v1/library/kundalis").status_code == 401
        assert c.post(CHARTS, json=PROFILE, headers=WEB).status_code == 403
        h = {**WEB, "X-Library-Owner": signed.json()["id"]}
        chart = c.post(CHARTS, json=PROFILE, headers=h).json()
        assert chart["birth"]["gender"] == "M"
        url = CHARTS + "/" + chart["id"]
        prev = c.cookies.get("pc_library_session")
        assert c.post(ROOT + "/logout", headers=WEB).is_success
        assert c.get(url, headers={"Cookie": "pc_library_session=" + prev}).status_code == 401
        other = c.post(ROOT + "/register", json={**creds, "username": "test-other"}, headers=WEB)
        assert c.get(CHARTS).json() == []
        assert c.get(url).status_code == 404
        assert c.post(CHARTS, json=PROFILE, headers=h).status_code == 403
        assert (
            c.delete(url, headers={**WEB, "X-Library-Owner": other.json()["id"]}).status_code == 404
        )
        assert c.post(ROOT + "/register", json=creds, headers=WEB).status_code == 409
    with TestClient(create_app(db_path=path)) as c:
        assert (
            c.post(
                ROOT + "/login", json={**creds, "password": "incorrect-pass"}, headers=WEB
            ).status_code
            == 401
        )
        assert c.post(ROOT + "/login", json=creds, headers=WEB).is_success
        assert c.get(url).json() == chart
        assert c.delete(url, headers=h).is_success
        assert c.get(CHARTS).json() == []
