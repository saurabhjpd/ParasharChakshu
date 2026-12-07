"""Permanent golden-fixture tests for AC-302, AC-304, AC-F1, and AC-356."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from parashar.astrocore.forecast import scan_events
from parashar.astrocore.panchang import compute_panchang
from parashar.contracts.ports import EphemerisConfig
from parashar.timeephem.ephemeris import SkyfieldEphemeris

FIXTURES_PATH = Path(__file__).parent / "oracle" / "golden_fixtures.json"
CFG = EphemerisConfig()


@pytest.fixture(scope="module")
def eph() -> SkyfieldEphemeris:
    return SkyfieldEphemeris()


@pytest.fixture(scope="module")
def fixtures() -> dict[str, object]:
    return json.loads(FIXTURES_PATH.read_text(encoding="utf-8"))


def test_ac302_ac304_golden_positions_and_retrogrades(
    eph: SkyfieldEphemeris, fixtures: dict[str, object]
) -> None:
    rows = fixtures["ac302_positions"]
    assert isinstance(rows, list)
    for row in rows:
        pos = {p.body: p for p in eph.positions(row["jd_ut"], CFG)}
        for body, ref_lon in row["longitudes"].items():
            got = pos[body].longitude
            diff = abs(((got - ref_lon + 180.0) % 360.0) - 180.0) * 3600.0
            tol = 5.0 if body == "MO" else 2.0  # Moshier vs JPL DE421/DE440s tolerance
            assert diff < tol, (row["utc"], body, diff)
            ref_spd = row["speeds"][body]
            assert (pos[body].speed < 0) == (ref_spd < 0), (row["utc"], body)


def test_acf1_golden_sun_ingresses(eph: SkyfieldEphemeris, fixtures: dict[str, object]) -> None:
    rows = fixtures["acf1_sun_ingresses_2026"]
    assert isinstance(rows, list)
    ev = scan_events(
        eph,
        CFG,
        rows[0]["jd_ut"] - 2.0,
        rows[-1]["jd_ut"] + 2.0,
        bodies=("SU",),
    )
    ing = [e for e in ev if e.type == "INGRESS"]
    assert len(ing) == len(rows)
    for got, ref in zip(ing, rows, strict=True):
        assert got.sign == ref["sign"]
        assert abs(got.jd_ut - ref["jd_ut"]) * 86400.0 < 30.0


def test_ac356_golden_panchang(eph: SkyfieldEphemeris, fixtures: dict[str, object]) -> None:
    rows = fixtures["ac356_panchang"]
    assert isinstance(rows, list)
    for row in rows:
        pc = compute_panchang(eph, CFG, row["jd_ut"], 28.6139, 77.209, 19800)
        assert pc["tithi"]["number"] == row["tithi"]
        assert pc["nakshatra"]["number"] == row["nakshatra"]
        assert pc["yoga"]["number"] == row["yoga"]
