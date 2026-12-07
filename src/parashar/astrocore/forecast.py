"""Forecast scanner: ingress, stations, conjunctions, returns, aspects, Sade Sati, double transit.

Implements FR-504..FR-516 and NFR-303 (vectorised bisection for fast 1-year scans).
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import Any

from parashar.astrocore.vargas import whole_sign_house
from parashar.contracts.ports import PORTS_VERSION, EphemerisConfig, EphemerisPort

SCAN_BODIES = ("SU", "MO", "ME", "VE", "MA", "JU", "SA", "RA", "KE")
STATION_BODIES = ("ME", "VE", "MA", "JU", "SA")
ROOT_TOLERANCE_DAYS = 0.01 / 86400.0
_UNIX_JD = 2440587.5
_SPEED_H = 0.01

# Parashari Graha Drishti offsets (sign steps forward from transiting body -> target):
# e.g. Jupiter at sign S aspects S+4 (5th), S+6 (7th), S+8 (9th), i.e. +120, +180, +240 deg.
_ASPECT_OFFSETS: dict[str, tuple[tuple[int, float], ...]] = {
    "SU": ((7, 180.0),),
    "MO": ((7, 180.0),),
    "ME": ((7, 180.0),),
    "VE": ((7, 180.0),),
    "MA": ((4, 90.0), (7, 180.0), (8, 210.0)),
    "JU": ((5, 120.0), (7, 180.0), (9, 240.0)),
    "SA": ((3, 60.0), (7, 180.0), (10, 270.0)),
    "RA": ((5, 120.0), (7, 180.0), (9, 240.0)),
    "KE": ((5, 120.0), (7, 180.0), (9, 240.0)),
}


def jd_to_utc(jd: float) -> datetime:
    return datetime(1970, 1, 1, tzinfo=UTC) + timedelta(days=jd - _UNIX_JD)


@dataclass(frozen=True)
class Event:
    type: str  # INGRESS | STATION_RETROGRADE | STATION_DIRECT | CONJUNCTION | RETURN | ASPECT
    body: str
    jd_ut: float
    utc: datetime
    sign: int | None = None
    retrograde_motion: bool = False
    house_from_lagna: int | None = None
    house_from_moon: int | None = None
    target_body: str | None = None
    aspect_house: int | None = None
    delta_t_uncertainty_seconds: float | None = None


def _wrap(delta: float) -> float:
    return (delta + 180.0) % 360.0 - 180.0


def _step_days(body: str) -> float:
    if body == "MO":
        return 1.0 / 24.0
    if body in ("ME", "VE", "SU"):
        return 1.0 / 12.0  # 2h: well below FR-511 max; 4x fewer points than 30m
    return 0.25  # 6h for outer planets & nodes


def _grid(jd0: float, jd1: float, step: float) -> list[float]:
    n = int((jd1 - jd0) / step) + 1
    pts = [jd0 + i * step for i in range(n)]
    if pts[-1] < jd1:
        pts.append(jd1)
    return pts


def _vector_bisect_lon(
    eph: EphemerisPort,
    config: EphemerisConfig,
    body: str,
    brackets: list[tuple[float, float, float, int, bool]],
) -> list[tuple[float, int, bool]]:
    """Vectorized bisection of longitude-crossing brackets.

    Each bracket is (lo, hi, target_lon, extra_int, retrograde_motion).
    """
    if not brackets:
        return []
    lo = [b[0] for b in brackets]
    hi = [b[1] for b in brackets]
    targets = [b[2] for b in brackets]
    lo_lons = eph.longitudes(lo, config, [body])[body]
    flo = [_wrap(lon - tgt) for lon, tgt in zip(lo_lons, targets, strict=True)]

    while max(h - l_val for l_val, h in zip(lo, hi, strict=True)) > ROOT_TOLERANCE_DAYS:
        mids = [0.5 * (l_val + h) for l_val, h in zip(lo, hi, strict=True)]
        mid_lons = eph.longitudes(mids, config, [body])[body]
        for i, lon in enumerate(mid_lons):
            fm = _wrap(lon - targets[i])
            if (fm < 0) == (flo[i] < 0):
                lo[i], flo[i] = mids[i], fm
            else:
                hi[i] = mids[i]
    return [(0.5 * (lo[i] + hi[i]), brackets[i][3], brackets[i][4]) for i in range(len(brackets))]


def _vector_bisect_station(
    eph: EphemerisPort,
    config: EphemerisConfig,
    body: str,
    brackets: list[tuple[float, float, str]],
) -> list[tuple[float, str, int]]:
    """Vectorized bisection of speed==0 station brackets."""
    if not brackets:
        return []
    lo = [b[0] for b in brackets]
    hi = [b[1] for b in brackets]

    def speeds(jds: list[float]) -> list[float]:
        pts = [j - _SPEED_H for j in jds] + [j + _SPEED_H for j in jds]
        lons = eph.longitudes(pts, config, [body])[body]
        n = len(jds)
        return [_wrap(lons[n + i] - lons[i]) / (2 * _SPEED_H) for i in range(n)]

    flo = speeds(lo)
    while max(h - l_val for l_val, h in zip(lo, hi, strict=True)) > ROOT_TOLERANCE_DAYS:
        mids = [0.5 * (l_val + h) for l_val, h in zip(lo, hi, strict=True)]
        fms = speeds(mids)
        for i, fm in enumerate(fms):
            if (fm < 0) == (flo[i] < 0):
                lo[i], flo[i] = mids[i], fm
            else:
                hi[i] = mids[i]
    roots = [0.5 * (lo[i] + hi[i]) for i in range(len(brackets))]
    root_lons = eph.longitudes(roots, config, [body])[body]
    return [(roots[i], brackets[i][2], int(root_lons[i] // 30) + 1) for i in range(len(brackets))]


def scan_events(
    eph: EphemerisPort,
    config: EphemerisConfig,
    jd0: float,
    jd1: float,
    bodies: Sequence[str] = SCAN_BODIES,
    natal_lagna_sign: int | None = None,
    natal_moon_sign: int | None = None,
    natal_lons: dict[str, float] | None = None,
    include_aspects: bool = False,
) -> list[Event]:
    """All ingresses, stations, and optional natal conjunctions/returns/aspects in [jd0, jd1]."""
    if jd1 <= jd0:
        raise ValueError("window end must be after start")
    events: list[Event] = []
    dt_unc = eph.delta_t_uncertainty(0.5 * (jd0 + jd1))

    def houses(sign: int) -> tuple[int | None, int | None]:
        return (
            whole_sign_house(sign, natal_lagna_sign) if natal_lagna_sign else None,
            whole_sign_house(sign, natal_moon_sign) if natal_moon_sign else None,
        )

    # Group bodies by step size to minimize ephemeris batch calls
    by_step: dict[float, list[str]] = {}
    for body in bodies:
        by_step.setdefault(_step_days(body), []).append(body)

    for step, group in by_step.items():
        jds = _grid(jd0, jd1, step)
        lon_map = eph.longitudes(jds, config, group)
        for body in group:
            lons = lon_map[body]
            signs = [int(x // 30) for x in lons]

            ing_brackets: list[tuple[float, float, float, int, bool]] = []
            for i in range(len(jds) - 1):
                if signs[i] == signs[i + 1]:
                    continue
                forward = (signs[i + 1] - signs[i]) % 12 == 1
                boundary = (signs[i + 1] * 30.0) if forward else (signs[i] * 30.0)
                ing_brackets.append((jds[i], jds[i + 1], boundary, signs[i + 1] + 1, not forward))
            for root, sign_entered, retro in _vector_bisect_lon(eph, config, body, ing_brackets):
                hl, hm = houses(sign_entered)
                events.append(
                    Event(
                        "INGRESS",
                        body,
                        root,
                        jd_to_utc(root),
                        sign_entered,
                        retro,
                        hl,
                        hm,
                        None,
                        None,
                        dt_unc,
                    )
                )

            if body in STATION_BODIES:
                diffs = [_wrap(lons[i + 1] - lons[i]) for i in range(len(lons) - 1)]
                sta_brackets: list[tuple[float, float, str]] = []
                for i in range(len(diffs) - 1):
                    if (diffs[i] < 0) != (diffs[i + 1] < 0) and diffs[i] != 0:
                        kind = "STATION_RETROGRADE" if diffs[i] > 0 else "STATION_DIRECT"
                        sta_brackets.append((jds[i] + step / 2, jds[i + 1] + step / 2, kind))
                for root, kind, sign in _vector_bisect_station(eph, config, body, sta_brackets):
                    hl, hm = houses(sign)
                    events.append(
                        Event(
                            kind,
                            body,
                            root,
                            jd_to_utc(root),
                            sign,
                            False,
                            hl,
                            hm,
                            None,
                            None,
                            dt_unc,
                        )
                    )

            if natal_lons:
                # FR-506 & FR-507: Conjunctions & Returns
                conj_brackets: list[tuple[float, float, float, int, bool]] = []
                conj_targets: list[tuple[str, str]] = []
                for tgt_body, tgt_lon in natal_lons.items():
                    for i in range(len(jds) - 1):
                        d0 = _wrap(lons[i] - tgt_lon)
                        d1 = _wrap(lons[i + 1] - tgt_lon)
                        if d0 == 0 or ((d0 < 0) != (d1 < 0) and abs(d1 - d0) < 90.0):
                            ev_type = "RETURN" if tgt_body == body else "CONJUNCTION"
                            conj_brackets.append(
                                (jds[i], jds[i + 1], tgt_lon, int(tgt_lon // 30) + 1, d1 < d0)
                            )
                            conj_targets.append((ev_type, tgt_body))
                for idx, (root, sign, retro) in enumerate(
                    _vector_bisect_lon(eph, config, body, conj_brackets)
                ):
                    ev_type, tgt_body = conj_targets[idx]
                    hl, hm = houses(sign)
                    events.append(
                        Event(
                            ev_type,
                            body,
                            root,
                            jd_to_utc(root),
                            sign,
                            retro,
                            hl,
                            hm,
                            tgt_body,
                            None,
                            dt_unc,
                        )
                    )

                if include_aspects:
                    # FR-508: Parashari Graha Drishti aspects
                    asp_brackets: list[tuple[float, float, float, int, bool]] = []
                    asp_meta: list[tuple[str, int]] = []
                    for tgt_body, tgt_lon in natal_lons.items():
                        for asp_h, offset_deg in _ASPECT_OFFSETS.get(body, ()):
                            hit_lon = (tgt_lon - offset_deg) % 360.0
                            for i in range(len(jds) - 1):
                                d0 = _wrap(lons[i] - hit_lon)
                                d1 = _wrap(lons[i + 1] - hit_lon)
                                if d0 == 0 or ((d0 < 0) != (d1 < 0) and abs(d1 - d0) < 90.0):
                                    asp_brackets.append(
                                        (
                                            jds[i],
                                            jds[i + 1],
                                            hit_lon,
                                            int(hit_lon // 30) + 1,
                                            d1 < d0,
                                        )
                                    )
                                    asp_meta.append((tgt_body, asp_h))
                    for idx, (root, sign, retro) in enumerate(
                        _vector_bisect_lon(eph, config, body, asp_brackets)
                    ):
                        tgt_body, asp_h = asp_meta[idx]
                        hl, hm = houses(sign)
                        events.append(
                            Event(
                                "ASPECT",
                                body,
                                root,
                                jd_to_utc(root),
                                sign,
                                retro,
                                hl,
                                hm,
                                tgt_body,
                                asp_h,
                                dt_unc,
                            )
                        )

    events.sort(key=lambda e: (e.jd_ut, e.body, e.type))
    return [e for e in events if jd0 <= e.jd_ut <= jd1]


def sade_sati_intervals(
    eph: EphemerisPort,
    config: EphemerisConfig,
    jd0: float,
    jd1: float,
    natal_moon_sign: int,
) -> list[dict[str, Any]]:
    """Saturn Sade Sati (12th, 1st, 2nd from Moon) and Dhaiya (4th, 8th) intervals (FR-509)."""
    jds = _grid(jd0, jd1, 1.0)  # daily sampling is ample for Saturn (~0.05 deg/day)
    lons = eph.longitudes(jds, config, ["SA"])["SA"]

    def phase_for(lon: float) -> str | None:
        h = whole_sign_house(int(lon // 30) + 1, natal_moon_sign)
        return {
            12: "SADE_SATI_RISING",
            1: "SADE_SATI_PEAK",
            2: "SADE_SATI_SETTING",
            4: "DHAIYA_4",
            8: "DHAIYA_8",
        }.get(h)

    intervals: list[dict[str, Any]] = []
    cur_phase = phase_for(lons[0])
    cur_start = jds[0]
    for i in range(1, len(jds)):
        p = phase_for(lons[i])
        if p != cur_phase:
            if cur_phase is not None:
                intervals.append(
                    {
                        "phase": cur_phase,
                        "start_utc": jd_to_utc(cur_start).isoformat(),
                        "end_utc": jd_to_utc(jds[i]).isoformat(),
                    }
                )
            cur_phase, cur_start = p, jds[i]
    if cur_phase is not None:
        intervals.append(
            {
                "phase": cur_phase,
                "start_utc": jd_to_utc(cur_start).isoformat(),
                "end_utc": jd_to_utc(jds[-1]).isoformat(),
            }
        )
    return intervals


def double_transit_windows(
    eph: EphemerisPort,
    config: EphemerisConfig,
    jd0: float,
    jd1: float,
    natal_lagna_sign: int,
) -> list[dict[str, Any]]:
    """Intervals where both Jupiter and Saturn influence the same house/sign (FR-510)."""
    jds = _grid(jd0, jd1, 1.0)
    lons = eph.longitudes(jds, config, ["JU", "SA"])

    def influenced_signs(body: str, lon: float) -> set[int]:
        s = int(lon // 30) + 1
        out = {s}
        for asp_h, _ in _ASPECT_OFFSETS[body]:
            out.add((s + asp_h - 2) % 12 + 1)
        return out

    active: dict[int, float] = {}
    windows: list[dict[str, Any]] = []
    for i, jd in enumerate(jds):
        both = influenced_signs("JU", lons["JU"][i]) & influenced_signs("SA", lons["SA"][i])
        for sign in sorted(set(active) - both):
            windows.append(
                {
                    "sign": sign,
                    "house_from_lagna": whole_sign_house(sign, natal_lagna_sign),
                    "start_utc": jd_to_utc(active.pop(sign)).isoformat(),
                    "end_utc": jd_to_utc(jd).isoformat(),
                }
            )
        for sign in both:
            if sign not in active:
                active[sign] = jd
    for sign, start_jd in sorted(active.items()):
        windows.append(
            {
                "sign": sign,
                "house_from_lagna": whole_sign_house(sign, natal_lagna_sign),
                "start_utc": jd_to_utc(start_jd).isoformat(),
                "end_utc": jd_to_utc(jds[-1]).isoformat(),
            }
        )
    windows.sort(key=lambda w: (w["start_utc"], w["sign"]))
    return windows


def forecast_report(
    eph: EphemerisPort,
    config: EphemerisConfig,
    jd0: float,
    jd1: float,
    natal_lagna_sign: int,
    natal_moon_sign: int,
    natal_lons: dict[str, float] | None = None,
    include_aspects: bool = True,
) -> dict[str, Any]:
    """Complete forecast report with events, intervals, and deterministic fingerprint (FR-513..515)."""
    events = scan_events(
        eph,
        config,
        jd0,
        jd1,
        natal_lagna_sign=natal_lagna_sign,
        natal_moon_sign=natal_moon_sign,
        natal_lons=natal_lons,
        include_aspects=include_aspects,
    )
    event_rows = [
        {
            "type": e.type,
            "body": e.body,
            "utc": e.utc.isoformat(),
            "sign": e.sign,
            "retrograde_motion": e.retrograde_motion,
            "house_from_lagna": e.house_from_lagna,
            "house_from_moon": e.house_from_moon,
            "target_body": e.target_body,
            "aspect_house": e.aspect_house,
            "delta_t_uncertainty_seconds": e.delta_t_uncertainty_seconds,
        }
        for e in events
    ]
    sade_sati = sade_sati_intervals(eph, config, jd0, jd1, natal_moon_sign)
    double_transit = double_transit_windows(eph, config, jd0, jd1, natal_lagna_sign)
    core = {
        "window": {"jd0": f"{jd0:.6f}", "jd1": f"{jd1:.6f}"},
        "config": {"ayanamsa": config.ayanamsa, "node": config.node, "ports": PORTS_VERSION},
        "events": event_rows,
        "sade_sati_intervals": sade_sati,
        "double_transit_windows": double_transit,
    }
    fp = hashlib.sha256(
        json.dumps(core, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    ).hexdigest()
    return {**core, "fingerprint": fp}
