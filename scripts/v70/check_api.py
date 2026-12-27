"""Check opt-in annual timing against a fixed Ranchi chart with PostgreSQL research."""

from pathlib import Path
from tempfile import TemporaryDirectory

from fastapi.testclient import TestClient

from parashar.api.app import create_app


def check():
    with (
        TemporaryDirectory() as folder,
        TestClient(
            create_app(db_path=Path(folder) / "test.db", enable_candidate_research=True)
        ) as c,
    ):
        birth = {
            "local": "1985-07-04T09:10:00",
            "zone": "Asia/Kolkata",
            "latitude": 23.3432,
            "longitude": 85.3094,
            "gender": "M",
        }
        path = "/v1/kundali/predict?as_of_utc=2026-01-01T00:00:00Z"
        base = c.post(path, json=birth)
        base.raise_for_status()
        res = c.post(path + "&timing_year=2026", json=birth)
        res.raise_for_status()
        body = res.json()
        annual = body.pop("event_timing_v70")
        assert body["domains"] == base.json()["domains"]
        assert annual["v61_natal_available"] and annual["affects_score"] is False
        assert set(annual["events"]) == {
            "FIRST_MARRIAGE",
            "FIRST_LIVE_CHILD",
            "EMPLOYMENT",
            "JOB_CHANGE",
        }
        for event, data in annual["events"].items():
            assert abs(data["evaluated_days"] - 365) < 1e-7
            assert len(data["windows"]) == annual["windows"] > 1
            print(event, data["state"], data["counts"])


if __name__ == "__main__":
    check()
