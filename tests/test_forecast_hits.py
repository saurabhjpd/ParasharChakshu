"""AC-506 (natal conjunctions, returns), AC-509 (Sade Sati / Dhaiya intervals)."""

from datetime import UTC, datetime

import pytest

from parashar.astrocore.forecast import saturn_phase_intervals, scan_hits
from parashar.astrocore.gochara import saturn_phase
from parashar.astrocore.kundali import BirthInput, compute_kundali
from parashar.contracts.ports import EphemerisConfig
from parashar.timeephem.ephemeris import SkyfieldEphemeris
from parashar.timeephem.timeconv import julian_day_ut

CFG = EphemerisConfig()


@pytest.fixture(scope="module")
def eph() -> SkyfieldEphemeris:
    return SkyfieldEphemeris()


@pytest.fixture(scope="module")
def natal(eph):
    k = compute_kundali(
        BirthInput(datetime(1990, 5, 15, 10, 30), 28.6139, 77.209, "Asia/Kolkata"), eph
    )
    pts = {p["id"]: float(p["longitude"]) for p in k.planets}
    pts["AS"] = float(k.lagna["longitude"])
    return pts


def jd(y, m, d):
    return float(julian_day_ut(datetime(y, m, d, tzinfo=UTC)))


def test_hits_match_bruteforce(eph, natal):
    j0, j1 = jd(2026, 12, 6), jd(2026, 12, 6) + 60
    n = int((j1 - j0) * 1440) + 1
    grid = [j0 + i / 1440 for i in range(n)]
    found = scan_hits(eph, CFG, j0, j1, natal)
    bodies = ("SU", "MO", "ME", "VE", "MA", "JU", "SA", "RA", "KE")
    lons = eph.longitudes(grid, CFG, bodies)
    total = 0
    for body in bodies:
        for tid, tlon in natal.items():
            f = [((x - tlon + 180) % 360) - 180 for x in lons[body]]
            ref = [
                grid[i + 1]
                for i in range(n - 1)
                if (f[i] < 0) != (f[i + 1] < 0) and abs(f[i]) < 90 and abs(f[i + 1]) < 90
            ]
            mine = [h.jd_ut for h in found if h.body == body and h.target == tid]
            assert len(mine) == len(ref), (body, tid, len(mine), len(ref))
            for a, b in zip(sorted(mine), ref, strict=True):
                assert abs(a - b) * 86400 <= 60
            total += len(ref)
    assert total > 20  # the window must actually exercise the logic


def test_returns_are_self_hits(eph, natal):
    j0 = jd(2026, 12, 6)
    hits = scan_hits(eph, CFG, j0, j0 + 60, natal, bodies=("MO",))
    moon_returns = [h for h in hits if h.type == "RETURN"]
    assert moon_returns and all(h.target == "MO" for h in moon_returns)
    gap = moon_returns[1].jd_ut - moon_returns[0].jd_ut if len(moon_returns) > 1 else 27.3
    assert 26.5 < gap < 28.0  # sidereal lunar return


def test_saturn_intervals_consistent(eph):
    j0, j1 = jd(2026, 12, 6), jd(2026, 12, 6) + 3650
    moon_sign = 10
    intervals = saturn_phase_intervals(eph, CFG, j0, j1, moon_sign)
    assert intervals
    sat = lambda t: int(eph.longitudes([t], CFG, ["SA"])["SA"][0] // 30) + 1
    for iv in intervals:
        lo = iv.start_jd if iv.start_jd is not None else j0
        hi = iv.end_jd if iv.end_jd is not None else j1
        mid = (lo + hi) / 2
        assert saturn_phase(sat(mid), moon_sign) == iv.phase
        if iv.start_jd is not None:  # just before the start the phase is different
            assert saturn_phase(sat(iv.start_jd - 0.5), moon_sign) != iv.phase
