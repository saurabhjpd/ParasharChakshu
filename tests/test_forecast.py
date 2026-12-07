"""AC-511 (completeness vs 1-minute brute force), AC-504/505 consistency checks."""

from datetime import UTC, datetime

import pytest

from parashar.astrocore.forecast import (
    double_transit_windows,
    forecast_report,
    sade_sati_intervals,
    scan_events,
)
from parashar.contracts.ports import EphemerisConfig
from parashar.timeephem.ephemeris import SkyfieldEphemeris
from parashar.timeephem.timeconv import julian_day_ut

CFG = EphemerisConfig()


@pytest.fixture(scope="module")
def eph() -> SkyfieldEphemeris:
    return SkyfieldEphemeris()


def jd(y, m, d):
    return float(julian_day_ut(datetime(y, m, d, tzinfo=UTC)))


def brute(eph, body, j0, j1):
    n = int((j1 - j0) * 1440) + 1
    jds = [j0 + i / 1440 for i in range(n)]
    lons = eph.longitudes(jds, CFG, [body])[body]
    ingress, stations = [], []
    signs = [int(x // 30) for x in lons]
    for i in range(n - 1):
        if signs[i] != signs[i + 1]:
            ingress.append(jds[i + 1])
    d = [((lons[i + 1] - lons[i] + 180) % 360) - 180 for i in range(n - 1)]
    for i in range(len(d) - 1):
        if (d[i] < 0) != (d[i + 1] < 0) and d[i] != 0:
            stations.append(jds[i + 1])
    return ingress, stations


@pytest.mark.parametrize(
    ("start", "days"), [((2026, 12, 1), 45), ((2027, 3, 1), 45)], ids=["dec2026", "mar2027"]
)
def test_ac511_matches_bruteforce(eph, start, days):
    j0 = jd(*start)
    j1 = j0 + days
    found = scan_events(eph, CFG, j0, j1)
    for body in ("SU", "MO", "ME", "VE", "MA", "JU", "SA", "RA", "KE"):
        b_ing, b_sta = brute(eph, body, j0, j1)
        s_ing = [e.jd_ut for e in found if e.body == body and e.type == "INGRESS"]
        s_sta = [e.jd_ut for e in found if e.body == body and e.type.startswith("STATION")]
        assert len(s_ing) == len(b_ing), (body, len(s_ing), len(b_ing))
        for a, b in zip(s_ing, b_ing, strict=True):
            assert abs(a - b) * 86400 <= 60, (body, "ingress", (a - b) * 86400)
        if body in ("ME", "VE", "MA", "JU", "SA"):
            assert len(s_sta) == len(b_sta), (body, "stations")
            for a, b in zip(s_sta, b_sta, strict=True):
                assert abs(a - b) * 86400 <= 900, (body, "station", (a - b) * 86400)


def test_events_sorted_and_houses(eph):
    j0 = jd(2026, 12, 6)
    ev = scan_events(eph, CFG, j0, j0 + 60, natal_lagna_sign=5, natal_moon_sign=10)
    assert [e.jd_ut for e in ev] == sorted(e.jd_ut for e in ev)
    sat = [e for e in ev if e.body == "SA"]
    assert sat and sat[0].type == "STATION_DIRECT"
    assert sat[0].house_from_lagna == (12 - 5) % 12 + 1  # Saturn in Meena, Lagna Simha: house 8
    assert all(e.house_from_moon is not None for e in ev)
    with pytest.raises(ValueError):
        scan_events(eph, CFG, j0, j0)


def test_forecast_conjunctions_aspects_intervals_and_speed(eph):
    import time

    j0 = jd(2026, 1, 1)
    t0 = time.monotonic()
    rep = forecast_report(
        eph,
        CFG,
        j0,
        j0 + 365,
        natal_lagna_sign=5,
        natal_moon_sign=10,
        natal_lons={"SU": 30.0, "MO": 120.0},
        include_aspects=True,
    )
    elapsed = time.monotonic() - t0
    assert elapsed < 4.0, f"1-year scan took {elapsed:.2f}s (NFR-303 target <= 4s)"
    types = {e["type"] for e in rep["events"]}
    assert {"INGRESS", "CONJUNCTION", "RETURN", "ASPECT"} <= types
    assert len(rep["fingerprint"]) == 64
    assert isinstance(sade_sati_intervals(eph, CFG, j0, j0 + 365, 10), list)
    assert isinstance(double_transit_windows(eph, CFG, j0, j0 + 365, 5), list)
