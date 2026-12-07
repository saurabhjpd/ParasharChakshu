"""Forecast scanner: sign ingress and stations (FR-504, FR-505, FR-511..FR-513).

Fine fixed-step sampling (Moon 1 h, others 30 min, finer than the FR-511 maximum) brackets every
sign-index change and every speed-sign change; roots are bisected to 0.01 s. A retrograde loop
that crosses a boundary twice within one sampling step would be missed; AC-511 verifies against a
1-minute brute force on test windows.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from functools import partial

from parashar.astrocore.vargas import whole_sign_house
from parashar.contracts.ports import EphemerisConfig, EphemerisPort

SCAN_BODIES = ("SU", "MO", "ME", "VE", "MA", "JU", "SA", "RA", "KE")
STATION_BODIES = ("ME", "VE", "MA", "JU", "SA")
ROOT_TOLERANCE_DAYS = 0.01 / 86400.0
_UNIX_JD = 2440587.5
_SPEED_H = 0.01


def jd_to_utc(jd: float) -> datetime:
    return datetime(1970, 1, 1, tzinfo=UTC) + timedelta(days=jd - _UNIX_JD)


@dataclass(frozen=True)
class Event:
    type: str  # INGRESS | STATION_RETROGRADE | STATION_DIRECT
    body: str
    jd_ut: float
    utc: datetime
    sign: int | None = None  # sign entered (INGRESS) or sign of the station
    retrograde_motion: bool = False  # INGRESS made while moving backward
    house_from_lagna: int | None = None
    house_from_moon: int | None = None


def _wrap(delta: float) -> float:
    return (delta + 180.0) % 360.0 - 180.0


def _boundary_distance(
    lon_at: Callable[[str, float], float], body: str, boundary: float, jd: float
) -> float:
    return _wrap(lon_at(body, jd) - boundary)


def _step_days(body: str) -> float:
    return 1.0 / 24.0 if body == "MO" else 1.0 / 48.0


def _grid(jd0: float, jd1: float, step: float) -> list[float]:
    n = int((jd1 - jd0) / step) + 1
    pts = [jd0 + i * step for i in range(n)]
    if pts[-1] < jd1:
        pts.append(jd1)
    return pts


def scan_events(
    eph: EphemerisPort,
    config: EphemerisConfig,
    jd0: float,
    jd1: float,
    bodies: Sequence[str] = SCAN_BODIES,
    natal_lagna_sign: int | None = None,
    natal_moon_sign: int | None = None,
) -> list[Event]:
    """All ingresses and stations in [jd0, jd1], sorted by time."""
    if jd1 <= jd0:
        raise ValueError("window end must be after start")
    events: list[Event] = []

    def lon_at(body: str, jd: float) -> float:
        return eph.longitudes([jd], config, [body])[body][0]

    def speed_at(body: str, jd: float) -> float:
        a, b = eph.longitudes([jd - _SPEED_H, jd + _SPEED_H], config, [body])[body]
        return _wrap(b - a) / (2 * _SPEED_H)

    def bisect(f: Callable[[float], float], lo: float, hi: float) -> float:
        flo = f(lo)
        while hi - lo > ROOT_TOLERANCE_DAYS:
            mid = (lo + hi) / 2
            fm = f(mid)
            if (fm < 0) == (flo < 0):
                lo, flo = mid, fm
            else:
                hi = mid
        return (lo + hi) / 2

    def houses(sign: int) -> tuple[int | None, int | None]:
        return (
            whole_sign_house(sign, natal_lagna_sign) if natal_lagna_sign else None,
            whole_sign_house(sign, natal_moon_sign) if natal_moon_sign else None,
        )

    for body in bodies:
        step = _step_days(body)
        jds = _grid(jd0, jd1, step)
        lons = eph.longitudes(jds, config, [body])[body]
        signs = [int(x // 30) for x in lons]
        for i in range(len(jds) - 1):
            if signs[i] == signs[i + 1]:
                continue
            forward = (signs[i + 1] - signs[i]) % 12 == 1
            entered = signs[i + 1] + 1 if forward else signs[i] + 1
            boundary = (signs[i + 1] * 30.0) if forward else (signs[i] * 30.0)
            root = bisect(partial(_boundary_distance, lon_at, body, boundary), jds[i], jds[i + 1])
            sign_entered = entered if forward else signs[i + 1] + 1
            hl, hm = houses(sign_entered)
            events.append(
                Event("INGRESS", body, root, jd_to_utc(root), sign_entered, not forward, hl, hm)
            )
        if body in STATION_BODIES:
            diffs = [_wrap(lons[i + 1] - lons[i]) for i in range(len(lons) - 1)]
            for i in range(len(diffs) - 1):
                if (diffs[i] < 0) != (diffs[i + 1] < 0) and diffs[i] != 0:
                    lo, hi = jds[i] + step / 2, jds[i + 1] + step / 2
                    root = bisect(partial(speed_at, body), lo, hi)
                    kind = "STATION_RETROGRADE" if diffs[i] > 0 else "STATION_DIRECT"
                    sign = int(lon_at(body, root) // 30) + 1
                    hl, hm = houses(sign)
                    events.append(Event(kind, body, root, jd_to_utc(root), sign, False, hl, hm))
    events.sort(key=lambda e: (e.jd_ut, e.body, e.type))
    return [e for e in events if jd0 <= e.jd_ut <= jd1]
