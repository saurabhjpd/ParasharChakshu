"""FR-513..FR-516: event records, uncertainty, fingerprints, window limits, API endpoint."""

from datetime import UTC, datetime

import pytest
from fastapi.testclient import TestClient

from parashar.api.app import create_app
from parashar.astrocore.forecast_service import WindowTooLong, compute_forecast
from parashar.astrocore.kundali import BirthInput, compute_kundali
from parashar.contracts.ports import EphemerisConfig
from parashar.timeephem.ephemeris import SkyfieldEphemeris
from parashar.timeephem.timeconv import julian_day_ut

CFG = EphemerisConfig()
BIRTH = BirthInput(datetime(1990, 5, 15, 10, 30), 28.6139, 77.209, "Asia/Kolkata")


@pytest.fixture(scope="module")
def eph() -> SkyfieldEphemeris:
    return SkyfieldEphemeris()


def test_records_fields_uncertainty_and_determinism(eph):
    k = compute_kundali(BIRTH, eph)
    j0 = float(julian_day_ut(datetime(2026, 12, 6, tzinfo=UTC)))
    a = compute_forecast(BIRTH, k, eph, CFG, j0, j0 + 40)
    b = compute_forecast(BIRTH, k, eph, CFG, j0, j0 + 40)
    assert a == b and len(a["events"]) > 20
    for ev in a["events"]:
        assert {"type", "body", "utc", "local", "uncertainty_s", "fingerprint"} <= set(ev)
        assert float(ev["uncertainty_s"]) >= 0.1  # at least the deltaT floor
        assert ev["local"].endswith("+05:30")
    assert len({e["fingerprint"] for e in a["events"]}) == len(a["events"])
    stations = [e for e in a["events"] if e["type"].startswith("STATION")]
    assert stations and all(float(e["uncertainty_s"]) >= 600 for e in stations)
    moon = [e for e in a["events"] if e["body"] == "MO" and e["type"] == "INGRESS"]
    assert moon and all(float(e["uncertainty_s"]) < 5 for e in moon)  # fast body: tight bound
    other = compute_forecast(BIRTH, k, eph, EphemerisConfig(node="TRUE"), j0, j0 + 40)
    assert other["birth_fingerprint"] == k.manifest["fingerprint"]


def test_window_limit(eph):
    k = compute_kundali(BIRTH, eph)
    j0 = float(julian_day_ut(datetime(2026, 12, 6, tzinfo=UTC)))
    with pytest.raises(WindowTooLong):
        compute_forecast(BIRTH, k, eph, CFG, j0, j0 + 800)


def test_api_forecast(eph):
    c = TestClient(create_app(eph))
    birth = {
        "local": "1990-05-15T10:30:00",
        "latitude": 28.6139,
        "longitude": 77.209,
        "zone": "Asia/Kolkata",
    }
    r = c.post("/v1/forecast", json={"birth": birth, "start": "2026-12-06T00:00:00Z", "days": 30})
    assert r.status_code == 200 and r.json()["events"]
    assert (
        c.post(
            "/v1/forecast", json={"birth": birth, "start": "2026-12-06T00:00:00Z", "days": 900}
        ).status_code
        == 422
    )
    far = c.post("/v1/forecast", json={"birth": birth, "start": "2090-01-01T00:00:00Z", "days": 30})
    assert far.status_code == 422 and far.json()["detail"]["code"] == "EPHEMERIS_RANGE"
