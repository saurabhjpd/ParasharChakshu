"""Sprint 5 Acceptance Tests: Decision Intelligence, Response Modes, R-03 & Chat Assistant."""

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


def test_sprint5_decision_investigate_modes_and_r03(tmp_path: Path) -> None:
    client = TestClient(create_app(db_path=tmp_path / "s5.db"))

    # Simple / Detailed / Scholar modes
    for mode, lang in (("simple", "hi"), ("detailed", "en"), ("scholar", "en")):
        res = client.post(
            "/v1/decision/investigate",
            json={
                **_BIRTH,
                "question": "Should I consider changing my career?",
                "mode": mode,
                "lang": lang,
                "birth_time_interval_minutes": 15,
            },
        )
        assert res.status_code == 200
        d = res.json()
        assert d["domain"] == "career"
        assert d["intent"] == "career_change"
        assert d["formatted"]["mode"] == mode
        assert "evidence_trace" in d
        assert "supporting_evidence" in d and "opposing_evidence" in d

    # R-03 safety block
    r03 = client.post(
        "/v1/decision/investigate",
        json={**_BIRTH, "question": "What is my lifespan or death date?"},
    )
    assert r03.status_code == 200
    assert r03.json()["r03_blocked"] is True


def test_sprint5_conversational_assistant_with_saved_kundali(tmp_path: Path) -> None:
    client = TestClient(create_app(db_path=tmp_path / "s5_chat.db"))
    saved = client.post(
        "/v1/library/kundalis",
        json={"name": "Saved Native", "birth": _BIRTH},
    ).json()

    t1 = client.post(
        "/v1/decision/chat",
        json={
            "kundali_id": saved["id"],
            "message": "How is my career?",
            "mode": "simple",
            "lang": "en",
        },
    )
    assert t1.status_code == 200
    d1 = t1.json()
    assert d1["turn_count"] == 1
    sid = d1["session_id"]

    t2 = client.post(
        "/v1/decision/chat",
        json={
            "session_id": sid,
            "kundali_id": saved["id"],
            "message": "विवाह कब होगा?",
            "mode": "simple",
            "lang": "hi",
        },
    )
    assert t2.status_code == 200
    d2 = t2.json()
    assert d2["turn_count"] == 2
    assert len(d2["history"]) == 2
