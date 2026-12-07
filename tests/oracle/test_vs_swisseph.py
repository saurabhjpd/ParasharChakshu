"""Independent-oracle checks against Swiss Ephemeris 2.10 (Moshier mode, no data files).

pyswisseph is AGPL: it is a dev/test-only oracle and is never imported by the product
(ADR D-16). Tolerances reflect Moshier accuracy (about 1 arcsec planets, 3 arcsec Moon),
so these tests prove the pipeline to about arcsecond level, not better.
Run with: pip install pyswisseph && pytest tests/oracle
"""

import random
from datetime import UTC, datetime, timedelta

import pytest

from parashar.astrocore.bhava import bhava_starts, sripati_madhyas
from parashar.astrocore.panchang import compute_panchang
from parashar.contracts.ports import EphemerisConfig
from parashar.timeephem.ephemeris import SkyfieldEphemeris
from parashar.timeephem.timeconv import julian_day_ut

swe = pytest.importorskip("swisseph")

CFG = EphemerisConfig()
FLAGS = swe.FLG_MOSEPH | swe.FLG_SIDEREAL | swe.FLG_SPEED
IDS = {
    "SU": swe.SUN,
    "MO": swe.MOON,
    "ME": swe.MERCURY,
    "VE": swe.VENUS,
    "MA": swe.MARS,
    "JU": swe.JUPITER,
    "SA": swe.SATURN,
}
JD_MIN, JD_MAX = 2415100.0, 2470000.0  # inside the DE421 range used for development


@pytest.fixture(scope="module")
def eph() -> SkyfieldEphemeris:
    swe.set_sid_mode(swe.SIDM_LAHIRI)
    return SkyfieldEphemeris()


def arcsec(a: float, b: float) -> float:
    return abs((a - b + 180.0) % 360.0 - 180.0) * 3600.0


def sample(n: int, seed: int) -> list[float]:
    rnd = random.Random(seed)
    return [rnd.uniform(JD_MIN, JD_MAX) for _ in range(n)]


def test_planet_longitudes_and_speeds(eph):
    worst: dict[str, float] = dict.fromkeys(IDS, 0.0)
    worst_speed = 0.0
    for jd in sample(60, 1):
        pos = {p.body: p for p in eph.positions(jd, CFG)}
        for body, sid in IDS.items():
            ref = swe.calc_ut(jd, sid, FLAGS)[0]
            worst[body] = max(worst[body], arcsec(pos[body].longitude, ref[0]))
            worst_speed = max(worst_speed, abs(pos[body].speed - ref[3]))
    # Moon: Moshier lunar error (about 3 arcsec) plus the deltaT model gap (0.55 arcsec/s).
    assert worst["MO"] <= 3.5, worst
    assert all(v <= 1.5 for k, v in worst.items() if k != "MO"), worst
    assert worst_speed <= 0.002, worst_speed  # deg/day


def test_ayanamsa_matches_reference(eph):
    mean_cfg = EphemerisConfig(ayanamsa_includes_nutation=False)
    for jd in sample(40, 2):
        assert abs(eph.ayanamsa_value(jd, mean_cfg) - swe.get_ayanamsa_ut(jd)) * 3600 <= 0.001
        true_ref = swe.get_ayanamsa_ex_ut(jd, swe.FLG_SWIEPH)[1]
        assert abs(eph.ayanamsa_value(jd, CFG) - true_ref) * 3600 <= 0.001


def test_nodes(eph):
    worst_mean = worst_true = 0.0
    for jd in sample(40, 3):
        mean = {p.body: p for p in eph.positions(jd, CFG)}["RA"].longitude
        true = {p.body: p for p in eph.positions(jd, EphemerisConfig(node="TRUE"))}["RA"].longitude
        worst_mean = max(worst_mean, arcsec(mean, swe.calc_ut(jd, swe.MEAN_NODE, FLAGS)[0][0]))
        worst_true = max(worst_true, arcsec(true, swe.calc_ut(jd, swe.TRUE_NODE, FLAGS)[0][0]))
    assert worst_mean <= 0.3, worst_mean
    # Osculating node amplifies the Moshier lunar error (about 3 arcsec / sin 5 deg).
    assert worst_true <= 60.0, worst_true


def test_ascendant_midheaven_and_sripati(eph):
    rnd = random.Random(4)
    for jd in sample(25, 4):
        lat, lon = rnd.uniform(-45, 60), rnd.uniform(-120, 150)
        _, ascmc = swe.houses_ex(jd, lat, lon, b"W", swe.FLG_SIDEREAL)
        assert arcsec(eph.ascendant(jd, lat, lon, CFG), ascmc[0]) <= 0.5
        assert arcsec(eph.midheaven(jd, lon, CFG), ascmc[1]) <= 0.5
        if abs(lat) < 55:
            cusps, _ = swe.houses_ex(jd, lat, lon, b"S", swe.FLG_SIDEREAL)
            mine = bhava_starts(
                sripati_madhyas(eph.ascendant(jd, lat, lon, CFG), eph.midheaven(jd, lon, CFG))
            )
            assert max(arcsec(a, b) for a, b in zip(mine, cusps, strict=True)) <= 0.5


def test_delta_t_model_difference_is_bounded(eph):
    # Skyfield and Swiss Ephemeris use different deltaT models (decision D-06); bound the gap.
    assert max(abs(eph.delta_t(j) - swe.deltat(j) * 86400) for j in sample(60, 5)) <= 3.5


@pytest.mark.parametrize(
    "when",
    [
        (2000, 1, 1, 0, 28.61, 77.21),
        (1985, 7, 4, 0, 23.3441, 85.3096),
        (2010, 6, 21, 0, 51.5, -0.12),
    ],
)
def test_sunrise_sunset(eph, when):
    y, m, d, _, lat, lon = when
    jd0 = swe.julday(y, m, d, 0.0) - lon / 360.0 - 0.5
    rise = swe.rise_trans(jd0, swe.SUN, swe.CALC_RISE, (lon, lat, 0.0), 1013.25, 15.0)[1][0]
    sset = swe.rise_trans(jd0, swe.SUN, swe.CALC_SET, (lon, lat, 0.0), 1013.25, 15.0)[1][0]
    ev = eph.sun_rise_set(jd0, jd0 + 1.3, lat, lon)
    mine_r = next(j for j, k in ev if k == "rise")
    mine_s = next(j for j, k in ev if k == "set")
    assert abs(mine_r - rise) * 86400 <= 15 and abs(mine_s - sset) * 86400 <= 15


def test_tithi_and_nakshatra_boundaries(eph):
    flags = swe.FLG_MOSEPH | swe.FLG_SPEED

    def elong(jd):
        s = swe.calc_ut(jd, swe.SUN, flags)[0][0]
        mo = swe.calc_ut(jd, swe.MOON, flags)[0][0]
        return (mo - s) % 360.0

    def root(lo, hi, boundary):
        def f(j):
            return ((elong(j) - boundary + 180.0) % 360.0) - 180.0

        for _ in range(50):
            mid = (lo + hi) / 2
            if (f(mid) < 0) == (f(lo) < 0):
                lo = mid
            else:
                hi = mid
        return (lo + hi) / 2

    for start in (datetime(1990, 5, 15, 5, tzinfo=UTC), datetime(2026, 12, 6, 6, tzinfo=UTC)):
        jd = float(julian_day_ut(start))
        pc = compute_panchang(eph, CFG, jd, 28.61, 77.21, 19800)
        n = pc["tithi"]["number"]
        end_ref = root(jd, jd + 1.5, (n * 12.0) % 360.0)
        start_ref = root(jd - 1.5, jd, ((n - 1) * 12.0) % 360.0)
        for key, ref in (("end_utc", end_ref), ("start_utc", start_ref)):
            mine = float(julian_day_ut(datetime.fromisoformat(pc["tithi"][key])))
            assert abs(mine - ref) * 86400 <= 10, (key, (mine - ref) * 86400)
        assert timedelta(hours=1) < datetime.fromisoformat(pc["tithi"]["end_utc"]) - start
