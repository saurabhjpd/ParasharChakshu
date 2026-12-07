"""Naam-akshar table integrity, name validation, API name_check, sampled sensitivity scan."""

from datetime import datetime

import pytest
from fastapi.testclient import TestClient

from parashar.api.app import create_app
from parashar.astrocore.kundali import BirthInput
from parashar.astrocore.naamakshar import name_matches, syllable_for
from parashar.astrocore.sensitivity import analyze_uncertainty, scan
from parashar.contracts.naamakshar import NAAMAKSHAR
from parashar.timeephem.ephemeris import SkyfieldEphemeris


@pytest.fixture(scope="module")
def eph() -> SkyfieldEphemeris:
    return SkyfieldEphemeris()


def test_table_shape_and_spot_checks():
    assert len(NAAMAKSHAR) == 27 and all(len(r) == 4 for r in NAAMAKSHAR)
    assert syllable_for(1, 1) == ("chu", "चू")
    assert syllable_for(21, 4) == ("ji", "जी")
    assert syllable_for(27, 4) == ("chi", "ची")


def test_name_matching():
    assert name_matches("Jitendra", 21, 4) and name_matches("जीवन", 21, 4)
    assert not name_matches("Rahul", 21, 4) and not name_matches("", 21, 4)
    assert not name_matches("Jhansi", 21, 4)


def test_api_name_check(eph):
    c = TestClient(create_app(eph))
    body = {
        "local": "1990-05-15T10:30:00",
        "latitude": 28.6139,
        "longitude": 77.209,
        "zone": "Asia/Kolkata",
    }
    base = c.post("/v1/kundali", json=body).json()
    en = base["naam_akshar"]["en"]
    assert base["name_check"] is None
    ok = c.post("/v1/kundali", json=dict(body, name=en + "xyz")).json()["name_check"]
    assert ok["matches"] is True
    bad = c.post("/v1/kundali", json=dict(body, name="Zzz")).json()["name_check"]
    assert bad["matches"] is False


def test_scan_reports_changes(eph):
    inp = BirthInput(datetime(1990, 5, 15, 10, 30), 28.6139, 77.2090, "Asia/Kolkata")
    changes, samples = scan(inp, eph, minutes=30)
    assert len(samples) == 61
    assert any(c["key"] == "d9_lagna" for c in changes)
    assert all(-30 < c["offset_min"] <= 30 for c in changes)


def test_uncertainty_root_finding_and_places_api(eph):
    inp = BirthInput(datetime(1990, 5, 15, 10, 30), 28.6139, 77.2090, "Asia/Kolkata")
    approx = analyze_uncertainty(inp, eph, mode="APPROX", window_minutes=30)
    assert approx["time_mode"] == "APPROX"
    assert approx["artifacts"]["d9_lagna"]["status"] == "VARIABLE"
    fracs = [a["fraction"] for a in approx["artifacts"]["d9_lagna"]["alternatives"]]
    assert abs(sum(fracs) - 1.0) < 1e-4
    assert len(approx["dasha_intervals"]["balance_years_interval"]) == 2

    unk = analyze_uncertainty(inp, eph, mode="UNKNOWN")
    assert unk["artifacts"]["lagna_sign"]["status"] == "SUPPRESSED"
    assert unk["artifacts"]["d9_lagna"]["status"] == "SUPPRESSED"

    with pytest.raises(ValueError):
        analyze_uncertainty(inp, eph, mode="APPROX", window_minutes=721)

    c = TestClient(create_app(eph))
    places = c.get("/v1/places?q=Del").json()
    assert any(p["name"] == "Delhi" and p["zone"] == "Asia/Kolkata" for p in places)
    u = c.post(
        "/v1/kundali/uncertainty?mode=APPROX&window_minutes=15",
        json={
            "local": "1990-05-15T10:30:00",
            "latitude": 28.6139,
            "longitude": 77.209,
            "zone": "Asia/Kolkata",
        },
    )
    assert u.status_code == 200 and u.json()["time_mode"] == "APPROX"
