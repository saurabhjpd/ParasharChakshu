"""Pipeline and API tests: NFR-201 determinism, FR-204 manifest, AC-305/306 markers, API errors."""

from datetime import datetime

import pytest
from fastapi.testclient import TestClient

from parashar.api.app import create_app
from parashar.astrocore.kundali import BirthInput, canonical_json, compute_kundali, dasha_rows
from parashar.astrocore.markers import dignity, is_combust, markers_for
from parashar.contracts.ports import EphemerisConfig
from parashar.timeephem.ephemeris import SkyfieldEphemeris

BIRTH = BirthInput(datetime(1990, 5, 15, 10, 30), 28.6139, 77.2090, "Asia/Kolkata")


@pytest.fixture(scope="module")
def eph() -> SkyfieldEphemeris:
    return SkyfieldEphemeris()


def test_pipeline_is_deterministic_and_fingerprinted(eph):
    a = compute_kundali(BIRTH, eph)
    b = compute_kundali(BIRTH, eph)
    assert canonical_json(a.manifest) == canonical_json(b.manifest)
    assert a.planets == b.planets and dasha_rows(a) == dasha_rows(b)
    other = compute_kundali(BIRTH, eph, EphemerisConfig(node="TRUE"))
    assert other.manifest["fingerprint"] != a.manifest["fingerprint"]  # AC-301


def test_pipeline_structure(eph):
    k = compute_kundali(BIRTH, eph)
    assert [p["id"] for p in k.planets] == ["SU", "MO", "MA", "ME", "JU", "VE", "SA", "RA", "KE"]
    d1 = k.charts["D1"]
    assert d1.cells[0].rashi == k.lagna["sign"] and "AS" in d1.cells[0].planets
    placed = sorted(p for c in d1.cells for p in c.planets)
    assert placed == sorted(["AS", "SU", "MO", "MA", "ME", "JU", "VE", "SA", "RA", "KE"])
    assert k.manifest["time"]["offset_source"] == "tzdb"
    assert k.manifest["config"]["ayanamsa"] == "LAHIRI"
    rows = dasha_rows(k)
    assert len(rows) == 9 + 81 + 729 and rows[0]["lords"] == [k.dasha.birth_lord]
    moon = next(p for p in k.planets if p["id"] == "MO")
    from parashar.contracts.zodiac import DASHA_ORDER

    assert DASHA_ORDER[(moon["nakshatra"] - 1) % 9] == k.dasha.birth_lord


def test_ac305_combustion_orbs():
    assert is_combust("ME", 13.9, 0.0, False) and not is_combust("ME", 14.1, 0.0, False)
    assert not is_combust("ME", 12.1, 0.0, True)
    assert is_combust("VE", 7.9, 0.0, True) and not is_combust("VE", 8.1, 0.0, True)
    assert not is_combust("RA", 1.0, 0.0, False)


def test_ac306_dignity_and_markers():
    assert dignity("SU", 5.0) == "EXALTED" and dignity("MA", 271.0) == "EXALTED"
    assert dignity("MO", 220.0) == "DEBILITATED" and dignity("JU", 100.0) == "EXALTED"
    m = markers_for("SU", 1.0, 1.0, 1.0)
    assert m.vargottama and not m.retrograde and m.dignity == "EXALTED"


def test_api_roundtrip_and_errors(eph):
    c = TestClient(create_app(eph))
    body = {
        "local": "1990-05-15T10:30:00",
        "latitude": 28.6139,
        "longitude": 77.209,
        "zone": "Asia/Kolkata",
    }
    r = c.post("/v1/kundali", json=body)
    assert r.status_code == 200
    data = r.json()
    assert data["manifest"]["fingerprint"] == compute_kundali(BIRTH, eph).manifest["fingerprint"]
    assert len(data["dasha"]["periods"]) == 819

    svg = c.post("/v1/kundali/chart.svg?chart=D9&lang=hi&devanagari_digits=true", json=body)
    assert svg.status_code == 200 and svg.headers["content-type"].startswith("image/svg+xml")
    assert 'data-house="12"' in svg.text

    gap = dict(body, local="2021-03-14T02:30:00", zone="America/New_York")
    r = c.post("/v1/kundali", json=gap)
    assert r.status_code == 422 and r.json()["detail"]["code"] == "TIME_NONEXISTENT"
    amb = dict(body, local="2021-11-07T01:30:00", zone="America/New_York")
    r = c.post("/v1/kundali", json=amb)
    assert r.json()["detail"]["code"] == "TIME_AMBIGUOUS"
    assert c.post("/v1/kundali", json=dict(amb, fold="second")).status_code == 200
    assert c.post("/v1/kundali", json=dict(body, latitude=91)).status_code == 422
    assert c.post("/v1/kundali", json=dict(body, local="1850-01-01T00:00:00")).status_code == 422
    r = c.post("/v1/kundali", json=dict(body, ayanamsa="UNKNOWN_AYANAMSA"))
    assert r.json()["detail"]["code"] == "AYANAMSA_UNSUPPORTED"
    raman = c.post("/v1/kundali", json=dict(body, ayanamsa="RAMAN"))
    assert raman.status_code == 200
    assert raman.json()["manifest"]["config"]["ayanamsa_id"] == "SKYFIELD_RAMAN"
    aware = dict(body, local="1990-05-15T10:30:00+05:30")
    assert c.post("/v1/kundali", json=aware).status_code == 422
