"""Exercise both backend modes with the same Ranchi request used for V70."""

from pathlib import Path
from tempfile import TemporaryDirectory

from fastapi.testclient import TestClient

from parashar.api.app import create_app


def check(research):
    with (
        TemporaryDirectory() as folder,
        TestClient(
            create_app(db_path=Path(folder) / "test.db", enable_candidate_research=research)
        ) as client,
    ):
        birth = {
            "local": "1985-07-04T09:10:00",
            "zone": "Asia/Kolkata",
            "latitude": 23.3432,
            "longitude": 85.3094,
            "gender": "M",
        }
        route = "/v1/kundali/predict?as_of_utc=2026-01-01T00:00:00Z"
        base = client.post(route, json=birth)
        base.raise_for_status()
        assert "event_timing_v71" not in base.json()
        response = client.post(route + "&timing_year=2026", json=birth)
        response.raise_for_status()
        body = response.json()
        assert base.json()["domains"] == body["domains"]
        old, new = body["event_timing_v70"], body["event_timing_v71"]
        assert old["events"].keys() == new["events"].keys() and len(new["events"]) == 4
        assert new["affects_score"] is False and new["probability"] is None
        assert new["v61_natal_available"] == research
        for code, annual in new["events"].items():
            assert len(annual["windows"]) == old["windows"] == 43
            for a, b in zip(annual["windows"], old["events"][code]["windows"], strict=True):
                assert a["start"] == b["start"] and a["end"] == b["end"]
                assert abs(a["score"] - sum(a["contributions"].values())) < 1e-9
            print(research, code, annual["state"], annual["peak_support"]["supported_days"])


if __name__ == "__main__":
    check(False)
    check(True)
