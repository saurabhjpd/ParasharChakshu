"""Forecast scanner: sign ingress and stations (FR-504, FR-505, FR-511..FR-513).

Coarse sampling (Moon 1 h, others 6 h, the FR-511 maxima) brackets sign-index changes and
speed-sign changes. Roots are refined in batches to 0.01 s. A planet that turns around right next
to a sign boundary can cross it three times inside one coarse step, so any station within
BOUNDARY_GUARD degrees of a boundary triggers a 15-minute rescan of the surrounding days.
AC-511 compares the result against a 1-minute brute force.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

from parashar.astrocore.roots import refine_many
from parashar.astrocore.vargas import whole_sign_house
from parashar.contracts.ports import EphemerisConfig, EphemerisPort

SCAN_BODIES = ("SU", "MO", "ME", "VE", "MA", "JU", "SA", "RA", "KE")
STATION_BODIES = ("ME", "VE", "MA", "JU", "SA")
ROOT_TOLERANCE_DAYS = 0.01 / 86400.0
BOUNDARY_GUARD = 0.5  # degrees: station this close to a sign boundary gets a dense rescan
DENSE_STEP = 1.0 / 96.0  # 15 minutes
DENSE_HALF_WINDOW = 15.0  # days either side of the station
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


def _coarse_step(body: str) -> float:
    return 1.0 / 24.0 if body == "MO" else 0.25


def _grid(jd0: float, jd1: float, step: float) -> list[float]:
    n = int((jd1 - jd0) / step) + 1
    pts = [jd0 + i * step for i in range(n)]
    if pts[-1] < jd1:
        pts.append(jd1)
    return pts


class _Scanner:
    def __init__(self, eph: EphemerisPort, config: EphemerisConfig) -> None:
        self.eph = eph
        self.config = config

    def lons(self, body: str, jds: Sequence[float]) -> list[float]:
        return self.eph.longitudes(list(jds), self.config, [body])[body]

    def ingresses(
        self, body: str, jd0: float, jd1: float, step: float
    ) -> list[tuple[float, int, bool]]:
        """(jd, sign entered, retrograde_motion) for each boundary crossing in the window."""
        jds = _grid(jd0, jd1, step)
        lons = self.lons(body, jds)
        signs = [int(x // 30) for x in lons]
        brackets: list[tuple[float, float]] = []
        meta: list[tuple[float, int, bool]] = []  # boundary, sign entered, backward
        for i in range(len(jds) - 1):
            if signs[i] == signs[i + 1]:
                continue
            forward = (signs[i + 1] - signs[i]) % 12 == 1
            boundary = signs[i + 1] * 30.0 if forward else signs[i] * 30.0
            brackets.append((jds[i], jds[i + 1]))
            meta.append((boundary, signs[i + 1] + 1, not forward))
        if not brackets:
            return []

        def f(idx: Sequence[int], jd: Sequence[float]) -> list[float]:
            vals = self.lons(body, jd)
            return [_wrap(v - meta[i][0]) for i, v in zip(idx, vals, strict=True)]

        roots = refine_many(f, brackets, ROOT_TOLERANCE_DAYS)
        return [(r, m[1], m[2]) for r, m in zip(roots, meta, strict=True)]

    def stations(self, body: str, jd0: float, jd1: float, step: float) -> list[tuple[float, bool]]:
        """(jd, becomes_retrograde) for each speed sign change."""
        jds = _grid(jd0, jd1, step)
        return self.stations_from(body, jds, self.lons(body, jds), step)

    def stations_from(
        self, body: str, jds: list[float], lons: list[float], step: float
    ) -> list[tuple[float, bool]]:
        diffs = [_wrap(lons[i + 1] - lons[i]) for i in range(len(lons) - 1)]
        brackets: list[tuple[float, float]] = []
        becomes: list[bool] = []
        for i in range(len(diffs) - 1):
            if (diffs[i] < 0) != (diffs[i + 1] < 0) and diffs[i] != 0:
                brackets.append((jds[i] + step / 2, jds[i + 1] + step / 2))
                becomes.append(diffs[i] > 0)
        if not brackets:
            return []

        def f(idx: Sequence[int], jd: Sequence[float]) -> list[float]:
            pts = [j + s for j in jd for s in (-_SPEED_H, _SPEED_H)]
            vals = self.lons(body, pts)
            return [_wrap(vals[2 * k + 1] - vals[2 * k]) for k in range(len(jd))]

        roots = refine_many(f, brackets, ROOT_TOLERANCE_DAYS)
        return list(zip(roots, becomes, strict=True))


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
    sc = _Scanner(eph, config)
    events: list[Event] = []

    def houses(sign: int) -> tuple[int | None, int | None]:
        return (
            whole_sign_house(sign, natal_lagna_sign) if natal_lagna_sign else None,
            whole_sign_house(sign, natal_moon_sign) if natal_moon_sign else None,
        )

    for body in bodies:
        step = _coarse_step(body)
        ingress = sc.ingresses(body, jd0, jd1, step)
        stations: list[tuple[float, bool]] = []
        if body in STATION_BODIES:
            stations = sc.stations(body, jd0, jd1, step)
            for st_jd, _ in stations:
                lon = sc.lons(body, [st_jd])[0]
                dist = min(lon % 30.0, 30.0 - lon % 30.0)
                if dist < BOUNDARY_GUARD:
                    a, b = max(jd0, st_jd - DENSE_HALF_WINDOW), min(jd1, st_jd + DENSE_HALF_WINDOW)
                    dense = sc.ingresses(body, a, b, DENSE_STEP)
                    ingress = [e for e in ingress if not (a <= e[0] <= b)] + dense
        for root, sign, backward in ingress:
            hl, hm = houses(sign)
            events.append(Event("INGRESS", body, root, jd_to_utc(root), sign, backward, hl, hm))
        for st_jd, retro in stations:
            sign = int(sc.lons(body, [st_jd])[0] // 30) + 1
            hl, hm = houses(sign)
            kind = "STATION_RETROGRADE" if retro else "STATION_DIRECT"
            events.append(Event(kind, body, st_jd, jd_to_utc(st_jd), sign, False, hl, hm))
    events.sort(key=lambda e: (e.jd_ut, e.body, e.type))
    return [e for e in events if jd0 <= e.jd_ut <= jd1]


@dataclass(frozen=True)
class HitEvent:
    type: str  # CONJUNCTION | RETURN
    body: str  # transit body
    target: str  # natal point id ("AS" for the Lagna)
    target_longitude: float
    jd_ut: float
    utc: datetime
    retrograde_motion: bool
    house_from_lagna: int | None = None
    house_from_moon: int | None = None


def scan_hits(
    eph: EphemerisPort,
    config: EphemerisConfig,
    jd0: float,
    jd1: float,
    natal: dict[str, float],
    bodies: Sequence[str] = SCAN_BODIES,
    natal_lagna_sign: int | None = None,
    natal_moon_sign: int | None = None,
) -> list[HitEvent]:
    """Every instant a transit body reaches the longitude of a natal point (FR-506, FR-508).

    A hit by a body on its own natal point is a RETURN. All crossings are reported, including
    the three crossings of a retrograde loop.
    """
    if jd1 <= jd0:
        raise ValueError("window end must be after start")
    sc = _Scanner(eph, config)
    out: list[HitEvent] = []

    def crossings(
        body: str, jds: list[float], lons: list[float], targets: dict[str, float]
    ) -> list[tuple[float, str, bool]]:
        brackets: list[tuple[float, float]] = []
        meta: list[tuple[str, float, bool]] = []
        for tid, tlon in targets.items():
            f = [_wrap(x - tlon) for x in lons]
            for i in range(len(jds) - 1):
                if (f[i] < 0) != (f[i + 1] < 0) and abs(f[i]) < 90 and abs(f[i + 1]) < 90:
                    brackets.append((jds[i], jds[i + 1]))
                    meta.append((tid, tlon, f[i] > 0))  # f falling => moving backward
        if not brackets:
            return []

        def fn(idx: Sequence[int], jd: Sequence[float]) -> list[float]:
            vals = sc.lons(body, jd)
            return [_wrap(v - meta[i][1]) for i, v in zip(idx, vals, strict=True)]

        roots = refine_many(fn, brackets, ROOT_TOLERANCE_DAYS)
        return [(r, m[0], m[2]) for r, m in zip(roots, meta, strict=True)]

    for body in bodies:
        step = _coarse_step(body)
        jds = _grid(jd0, jd1, step)
        lons = sc.lons(body, jds)
        found = crossings(body, jds, lons, natal)
        if body in STATION_BODIES:
            for st_jd, _ in sc.stations_from(body, jds, lons, step):
                st_lon = sc.lons(body, [st_jd])[0]
                near = {t: v for t, v in natal.items() if abs(_wrap(st_lon - v)) < BOUNDARY_GUARD}
                if near:
                    a, b = max(jd0, st_jd - DENSE_HALF_WINDOW), min(jd1, st_jd + DENSE_HALF_WINDOW)
                    djds = _grid(a, b, DENSE_STEP)
                    dense = crossings(body, djds, sc.lons(body, djds), near)
                    found = [e for e in found if not (a <= e[0] <= b and e[1] in near)] + dense
        for root, tid, backward in found:
            if not jd0 <= root <= jd1:
                continue
            sign = int(natal[tid] // 30) + 1
            out.append(
                HitEvent(
                    "RETURN" if tid == body else "CONJUNCTION",
                    body,
                    tid,
                    natal[tid],
                    root,
                    jd_to_utc(root),
                    backward,
                    whole_sign_house(sign, natal_lagna_sign) if natal_lagna_sign else None,
                    whole_sign_house(sign, natal_moon_sign) if natal_moon_sign else None,
                )
            )
    out.sort(key=lambda e: (e.jd_ut, e.body, e.target))
    return out


@dataclass(frozen=True)
class PhaseInterval:
    phase: str  # SADE_SATI_1..3 | DHAIYA_4 | DHAIYA_8
    start_jd: float | None  # None: began before the window
    end_jd: float | None  # None: continues after the window


def saturn_phase_intervals(
    eph: EphemerisPort,
    config: EphemerisConfig,
    jd0: float,
    jd1: float,
    natal_moon_sign: int,
) -> list[PhaseInterval]:
    """Sade Sati and Dhaiya intervals from Saturn's sign relative to the natal Moon (FR-509)."""
    from parashar.astrocore.gochara import saturn_phase

    sc = _Scanner(eph, config)
    start_sign = int(sc.lons("SA", [jd0])[0] // 30) + 1
    ingress = sorted(sc.ingresses("SA", jd0, jd1, _coarse_step("SA")))
    # Sign timeline: (start_jd or None, sign)
    timeline: list[tuple[float | None, int]] = [(None, start_sign)]
    timeline += [(jd, sign) for jd, sign, _ in ingress]
    intervals: list[PhaseInterval] = []
    for k, (start, sign) in enumerate(timeline):
        end = timeline[k + 1][0] if k + 1 < len(timeline) else None
        phase = saturn_phase(sign, natal_moon_sign)
        if phase is None:
            continue
        if intervals and intervals[-1].phase == phase and intervals[-1].end_jd == start:
            intervals[-1] = PhaseInterval(phase, intervals[-1].start_jd, end)
        else:
            intervals.append(PhaseInterval(phase, start, end))
    return intervals
