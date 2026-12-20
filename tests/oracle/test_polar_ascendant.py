"""Polar-latitude Ascendant and MC checks (review finding A-1).

The Ascendant must be the ecliptic point on the EASTERN horizon at every latitude, including
inside the polar circles where the naive atan2 formula can return the descendant. The regression
cases were produced by Swiss Ephemeris 2.10 (`swe.houses_ex`, Lahiri, sidereal) and run without
pyswisseph; the oracle tests skip cleanly when it is missing (pyswisseph is AGPL, dev-only).
"""

from __future__ import annotations

import math
import random

import pytest

from parashar.contracts.ports import EphemerisConfig
from parashar.timeephem.ephemeris import SkyfieldEphemeris

CFG = EphemerisConfig()
TOL_DEG = 2.0 / 3600.0  # 2 arcsec; measured worst case vs Swiss Ephemeris is 0.02 arcsec

# (jd_ut, latitude, east longitude, swe sidereal Ascendant, swe sidereal MC)
SWE_CASES = (
    (2439483.25793, -70.6357, 152.7158, 286.7846, 132.2070),
    (2440198.53878, 69.649, 31.4585, 172.6887, 96.6613),
    (2425053.19253, -69.7263, 46.7578, 305.3921, 184.0460),
    (2457841.45343, 61.7883, -70.7755, 161.3287, 74.1732),
    (2419987.14197, -75.3832, 69.6379, 331.7489, 234.7329),
    (2417357.35013, 78.6617, 167.3128, 130.1495, 334.0211),
    (2450346.42456, -71.6957, -123.3021, 308.0603, 186.9380),
    (2415908.53972, 70.0392, -158.5616, 168.0126, 87.1072),
)
TROMSO = (69.6496, 18.9560)
TROMSO_JD = 2446420.958333333  # 1985-12-21 11:00 UT


@pytest.fixture(scope="module")
def eph() -> SkyfieldEphemeris:
    return SkyfieldEphemeris()


def _diff(a: float, b: float) -> float:
    return abs((a - b + 180.0) % 360.0 - 180.0)


def _east_altitude(
    eph: SkyfieldEphemeris, jd: float, lat: float, lon: float
) -> tuple[float, float]:
    """(dot with local East, altitude in deg) of the tropical Ascendant point, from first principles."""
    asc_trop = (eph.ascendant(jd, lat, lon, CFG) + eph.ayanamsa_value(jd, CFG)) % 360.0
    t = eph._time(jd)
    from skyfield import nutationlib

    eps = math.radians(float(nutationlib.mean_obliquity(t.tdb)) / 3600.0) + float(
        nutationlib.iau2000b_radians(t)[1]
    )
    lst = math.radians((float(t.gast) * 15.0 + lon) % 360.0)
    lam = math.radians(asc_trop)
    x, y, z = math.cos(lam), math.sin(lam) * math.cos(eps), math.sin(lam) * math.sin(eps)
    east = -math.sin(lst) * x + math.cos(lst) * y
    phi = math.radians(lat)
    zenith = (math.cos(phi) * math.cos(lst), math.cos(phi) * math.sin(lst), math.sin(phi))
    alt = math.degrees(math.asin(x * zenith[0] + y * zenith[1] + z * zenith[2]))
    return east, alt


def test_tromso_ascendant_is_aquarius(eph):
    lat, lon = TROMSO
    asc = eph.ascendant(TROMSO_JD, lat, lon, CFG)
    assert int(asc // 30) + 1 == 11  # Kumbha / Aquarius
    assert _diff(asc, 312.8707) <= TOL_DEG
    east, alt = _east_altitude(eph, TROMSO_JD, lat, lon)
    assert east > 0.0 and abs(alt) < 1e-6


@pytest.mark.parametrize(("jd", "lat", "lon", "asc", "mc"), SWE_CASES)
def test_polar_regression_vs_recorded_swe(eph, jd, lat, lon, asc, mc):
    # Recorded values are rounded to 1e-4 deg (0.36 arcsec).
    assert _diff(eph.ascendant(jd, lat, lon, CFG), asc) <= TOL_DEG
    assert _diff(eph.midheaven(jd, lon, CFG), mc) <= TOL_DEG
    east, alt = _east_altitude(eph, jd, lat, lon)
    assert east > 0.0 and abs(alt) < 1e-6


def test_ascendant_on_eastern_horizon_random_polar(eph):
    rnd = random.Random(3)
    for i in range(500):
        jd = rnd.uniform(2415100.0, 2469000.0)
        lat = rnd.uniform(55.0, 80.0) * (1 if i % 2 else -1)
        lon = rnd.uniform(-180.0, 180.0)
        east, alt = _east_altitude(eph, jd, lat, lon)
        assert east > 0.0 and abs(alt) < 1e-6, (jd, lat, lon)


def test_polar_2000_instants_vs_swisseph(eph):
    swe = pytest.importorskip("swisseph")
    swe.set_sid_mode(swe.SIDM_LAHIRI)
    rnd = random.Random(7)
    worst_asc = worst_mc = 0.0
    for i in range(2000):
        jd = rnd.uniform(2415100.0, 2469000.0)
        lat = rnd.uniform(55.0, 80.0) * (1 if i % 2 == 0 else -1)
        lon = rnd.uniform(-180.0, 180.0)
        _, ascmc = swe.houses_ex(jd, lat, lon, b"W", swe.FLG_SIDEREAL)
        asc = eph.ascendant(jd, lat, lon, CFG)
        worst_asc = max(worst_asc, _diff(asc, ascmc[0]))
        worst_mc = max(worst_mc, _diff(eph.midheaven(jd, lon, CFG), ascmc[1]))
        # Independent horizon check: Swiss Ephemeris azimuth is from south, westward, so the
        # eastern half of the horizon is 180..360 deg.
        az, alt, _ = swe.azalt(
            jd,
            swe.ECL2HOR,
            (lon, lat, 0.0),
            0.0,
            0.0,
            ((asc + swe.get_ayanamsa_ut(jd)) % 360, 0.0, 1.0),
        )
        assert 180.0 < az < 360.0, (jd, lat, lon, az)
        assert abs(alt) < 0.01  # swe.azalt frame/nutation differences are about 15 arcsec
    assert worst_asc <= TOL_DEG, worst_asc * 3600
    assert worst_mc <= TOL_DEG, worst_mc * 3600
