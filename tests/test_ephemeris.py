"""Sanity tests for the Skyfield adapter (FR-301..307, FR-311, NFR-203).

These are plausibility checks against well-known J2000 values and retrograde periods. The
formal AC-302 comparison against Horizons / Swiss Ephemeris golden files is still pending
(Lane 2 backlog) because those oracles are not reachable from the development sandbox.
"""

from datetime import UTC, datetime

import pytest

from parashar.contracts.ports import EphemerisConfig
from parashar.timeephem.ephemeris import (
    EphemerisMissing,
    EphemerisRangeError,
    SkyfieldEphemeris,
    UnsupportedAyanamsa,
    mean_node_longitude,
)
from parashar.timeephem.timeconv import julian_day_ut

CFG = EphemerisConfig()


@pytest.fixture(scope="module")
def eph() -> SkyfieldEphemeris:
    return SkyfieldEphemeris()


def jd(y, m, d, h=12) -> float:
    return float(julian_day_ut(datetime(y, m, d, h, tzinfo=UTC)))


def by_body(eph, when, cfg=CFG):
    return {p.body: p for p in eph.positions(when, cfg)}


def test_delta_t_j2000(eph):
    assert abs(eph.delta_t(2451545.0) - 63.83) < 0.1  # AC-113 reference value


def test_ayanamsa_lahiri_j2000(eph):
    mean = eph.ayanamsa_value(2451545.0, EphemerisConfig(ayanamsa_includes_nutation=False))
    assert abs(mean - 23.8571) < 0.001
    assert eph.ayanamsa_value(2451545.0, CFG) < mean  # nutation in longitude is negative here


def test_all_ayanamsas_supported(eph):
    lahiri = eph.ayanamsa_value(2451545.0, EphemerisConfig(ayanamsa="LAHIRI"))
    raman = eph.ayanamsa_value(2451545.0, EphemerisConfig(ayanamsa="RAMAN"))
    kp = eph.ayanamsa_value(2451545.0, EphemerisConfig(ayanamsa="KP"))
    krish = eph.ayanamsa_value(2451545.0, EphemerisConfig(ayanamsa="KRISHNAMURTI"))
    fb = eph.ayanamsa_value(2451545.0, EphemerisConfig(ayanamsa="FAGAN_BRADLEY"))
    tc = eph.ayanamsa_value(2451545.0, EphemerisConfig(ayanamsa="TRUE_CHITRAPAKSHA"))
    assert kp == krish
    assert raman < kp < lahiri < fb
    assert abs(tc - lahiri) < 0.02


def test_unsupported_ayanamsa_is_loud(eph):
    with pytest.raises(UnsupportedAyanamsa):
        eph.ayanamsa_value(2451545.0, EphemerisConfig(ayanamsa="UNKNOWN_AYANAMSA"))


def test_j2000_tropical_plausibility(eph):
    when = jd(2000, 1, 1)
    ay = eph.ayanamsa_value(when, CFG)
    pos = by_body(eph, when)
    expected_tropical = {
        "SU": 280.369,
        "MO": 223.324,
        "ME": 271.89,
        "VE": 241.57,
        "MA": 327.96,
        "JU": 25.25,
        "SA": 40.40,
    }
    for b, trop in expected_tropical.items():
        got = (pos[b].longitude + ay) % 360
        assert abs(got - trop) < 0.02, (b, got, trop)


def test_nodes(eph):
    when = jd(2000, 1, 1)
    pos = by_body(eph, when)
    assert abs((pos["KE"].longitude - pos["RA"].longitude) % 360 - 180) < 1e-9  # FR-307
    assert pos["RA"].speed == pos["KE"].speed
    assert abs(mean_node_longitude(2451545.0) - 125.0445479) < 1e-9
    true = by_body(eph, when, EphemerisConfig(node="TRUE"))["RA"].longitude
    assert abs(true - pos["RA"].longitude) < 3.0  # true node stays near the mean node


def test_retrograde_flags(eph):
    assert by_body(eph, jd(2025, 1, 15))["MA"].speed < 0  # Mars retrograde Dec 2024 - Feb 2025
    assert by_body(eph, jd(2025, 12, 15))["JU"].speed < 0  # Jupiter retrograde Oct 2025 - Feb 2026
    assert by_body(eph, jd(2025, 11, 20))["ME"].speed < 0  # Mercury retrograde Nov 2025
    pos = by_body(eph, jd(2025, 11, 20))
    assert pos["SU"].speed > 0 and pos["MO"].speed > 0  # FR-304


def test_range_guard_and_missing_kernel(eph, tmp_path):
    with pytest.raises(EphemerisRangeError):
        eph.positions(jd(1850, 1, 1), CFG)
    with pytest.raises(EphemerisMissing):
        SkyfieldEphemeris(tmp_path / "nope.bsp")


def test_ascendant_delhi(eph):
    when = jd(2000, 1, 1)
    asc = eph.ascendant(when, 28.61, 77.21, CFG)
    sun = by_body(eph, when)["SU"].longitude
    # About sunset in Delhi: Ascendant opposite the Sun within a few degrees.
    assert abs(((asc - sun) % 360) - 180) < 12


def test_determinism(eph):
    a = eph.positions(jd(2026, 12, 3), CFG)
    b = eph.positions(jd(2026, 12, 3), CFG)
    assert a == b  # NFR-201 for identical input/config in one process


def test_delta_t_uncertainty_is_monotone_after_2026(eph):
    now = eph.delta_t_uncertainty(2461000.0)  # about 2026
    later = eph.delta_t_uncertainty(2469000.0)  # about 2048
    assert now == 0.1 and later > 2.5 and eph.delta_t_uncertainty(2435000.0) == 0.7
