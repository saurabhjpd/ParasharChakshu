from datetime import UTC, datetime, timedelta
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

from parashar.api.app import create_app
from parashar.astrocore import predictor
from parashar.astrocore.annual_timing import PredictionDateError, annual_periods, offset
from parashar.astrocore.dasha import build_dasha, running_at
from parashar.astrocore.yearly_narrative import enrich_yearly_outlook_with_narratives


def test_coverage_and_half_open_boundaries():
    birth = datetime(2000, 2, 29, 1, 2, 3, 987654, tzinfo=UTC)
    tree = build_dasha(31.12345)
    assert not annual_periods(tree, birth, 1999)
    assert not annual_periods(tree, birth, 2121)
    for year in (2000, 2024):
        windows = annual_periods(tree, birth, year)
        cursor = max(birth, datetime(year, 1, 1, tzinfo=UTC))
        for window in windows:
            assert window["start_utc"] == cursor.isoformat()
            end = datetime.fromisoformat(window["end_utc_exclusive"])
            assert cursor < end
            for dt in (cursor, end - timedelta(microseconds=1)):
                path = running_at(tree, offset(dt, birth))
                assert path[-1].lords == tuple(window[key] for key in ("md", "ad", "pd"))
            cursor = end
        assert cursor == datetime(year + 1, 1, 1, tzinfo=UTC)


def test_prebirth_and_unavailable_periods(monkeypatch):
    birth = datetime(2024, 7, 1, 12, 0, 1, tzinfo=UTC)
    chart = SimpleNamespace(birth_utc=birth, planets=[], dasha=build_dasha(0, levels=1))
    monkeypatch.setattr(predictor, "chara_dasha", lambda *a, **kw: [])
    pos = [SimpleNamespace(body=b, longitude=2) for b in ("JU", "SA")]
    eph = SimpleNamespace(positions=lambda *_: pos)
    ak = {"bav": {"JU": [3], "SA": [4]}, "sav": [29]}
    raw = predictor.compute_10yr_outlook(chart, eph, None, ak, 1, 2024, 2)
    before, after = enrich_yearly_outlook_with_narratives(
        raw, current_year=2024, birth_date=birth.date()
    )
    assert before["narrative_basis"]["prebirth"]
    assert before["md"] is before["ju_bav"] is None
    assert before["vimshottari_periods"][0]["start_utc"] == birth.isoformat()
    assert after["chara_sign"] is None
    assert after["md"] and after["ad"] is after["pd"] is None
    assert after["snapshot_status"] == "INCOMPLETE_DASHA"


def test_api_prebirth_and_birth_year():
    client = TestClient(create_app())
    birth = dict(local="2024-09-15T10:30:00", latitude=28.61, longitude=77.21, zone="Asia/Kolkata")
    url = "/v1/kundali/predict?as_of_utc="
    bad = client.post(url + "2024-09-15T04:59:59Z", json=birth)
    assert bad.status_code == 422
    assert bad.json()["detail"]["code"] == "PREDICTION_DATE_OUT_OF_RANGE"
    ok = client.post(url + "2024-09-15T05:00:00Z", json=birth)
    assert ok.status_code == 200
    rows = ok.json()["yearly_outlook"]
    assert all(r["snapshot_status"] == "PREBIRTH" for r in rows[:4])
    assert all(r["activated_domains"] == [] and r["md"] is None for r in rows[:4])
    assert rows[3]["period_starts"]["hi"][0].startswith("2024-09-15")
    assert rows[4]["period_starts"]["en"][0].startswith("2025-01-01")


def test_request_cannot_reuse_birth_lord_after_period_table_ends():
    chart = SimpleNamespace(
        birth_utc=datetime(1900, 1, 1, tzinfo=UTC), dasha=build_dasha(0)
    )
    with pytest.raises(PredictionDateError):
        predictor.predict_comprehensive(chart, None, None, 0, 0, datetime(2022, 1, 1, tzinfo=UTC))
