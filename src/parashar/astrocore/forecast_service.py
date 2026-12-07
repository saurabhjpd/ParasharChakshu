"""Forecast records: events with time, uncertainty bound and fingerprint (FR-513..FR-516)."""

from __future__ import annotations

import math
from datetime import timedelta, timezone
from typing import Any
from zoneinfo import ZoneInfo

from parashar.astrocore.forecast import (
    Event,
    HitEvent,
    jd_to_utc,
    saturn_phase_intervals,
    scan_events,
    scan_hits,
)
from parashar.astrocore.kundali import BirthInput, Kundali, fingerprint
from parashar.contracts.ports import EphemerisConfig, EphemerisPort

MAX_SYNC_DAYS = 731  # FR-516: windows up to 2 years run synchronously
SOLVER_TOLERANCE_S = 0.01
EPHEMERIS_BOUND_ARCSEC = 0.1  # NFR-101 target; ASSUMED until Horizons fixtures exist
STATION_BOUND_S = 600.0  # NFR-104: speed is near zero at a station


class WindowTooLong(ValueError):
    code = "WINDOW_TOO_LONG"


def _local(inp: BirthInput, kundali: Kundali, jd: float) -> str:
    utc = jd_to_utc(jd)
    if inp.zone and inp.manual_offset_seconds is None and not inp.use_lmt:
        return utc.astimezone(ZoneInfo(inp.zone)).isoformat(timespec="seconds")
    offset = int(float(kundali.manifest["time"]["offset_seconds"]))
    return utc.astimezone(timezone(timedelta(seconds=offset))).isoformat(timespec="seconds")


def _speeds(eph: EphemerisPort, cfg: EphemerisConfig, body: str, jds: list[float]) -> list[float]:
    h = 0.01
    pts = [j + s for j in jds for s in (-h, h)]
    lons = eph.longitudes(pts, cfg, [body])[body]
    return [
        (((lons[2 * i + 1] - lons[2 * i] + 180.0) % 360.0) - 180.0) / (2 * h)
        for i in range(len(jds))
    ]


def _uncertainty(dt_unc: float, speed_deg_per_day: float, is_station: bool) -> float:
    if is_station:
        eph_s = STATION_BOUND_S
    else:
        arcsec_per_s = abs(speed_deg_per_day) * 3600.0 / 86400.0
        eph_s = EPHEMERIS_BOUND_ARCSEC / arcsec_per_s if arcsec_per_s > 0 else STATION_BOUND_S
    return math.sqrt(SOLVER_TOLERANCE_S**2 + dt_unc**2 + eph_s**2)


def compute_forecast(
    inp: BirthInput,
    kundali: Kundali,
    eph: EphemerisPort,
    cfg: EphemerisConfig,
    jd0: float,
    jd1: float,
) -> dict[str, Any]:
    if jd1 - jd0 > MAX_SYNC_DAYS:
        raise WindowTooLong(f"window exceeds {MAX_SYNC_DAYS} days; use an asynchronous job")
    lagna_sign = int(kundali.lagna["sign"])
    moon_sign = int(next(p["sign"] for p in kundali.planets if p["id"] == "MO"))
    natal = {p["id"]: float(p["longitude"]) for p in kundali.planets}
    natal["AS"] = float(kundali.lagna["longitude"])
    base_fp = kundali.manifest["fingerprint"]
    window = {"jd0": f"{jd0:.6f}", "jd1": f"{jd1:.6f}"}

    raw: list[tuple[str, str, str | None, float, dict[str, Any], bool]] = []
    for e in scan_events(
        eph, cfg, jd0, jd1, natal_lagna_sign=lagna_sign, natal_moon_sign=moon_sign
    ):
        raw.append((e.type, e.body, None, e.jd_ut, _event_detail(e), e.type.startswith("STATION")))
    for h in scan_hits(
        eph, cfg, jd0, jd1, natal, natal_lagna_sign=lagna_sign, natal_moon_sign=moon_sign
    ):
        raw.append((h.type, h.body, h.target, h.jd_ut, _hit_detail(h), False))
    raw.sort(key=lambda r: (r[3], r[1], r[0], r[2] or ""))

    speeds: dict[tuple[str, int], float] = {}
    for body in {r[1] for r in raw}:
        idx = [i for i, r in enumerate(raw) if r[1] == body]
        for i, v in zip(idx, _speeds(eph, cfg, body, [raw[i][3] for i in idx]), strict=True):
            speeds[(body, i)] = v
    dt_unc = {i: eph.delta_t_uncertainty(r[3]) for i, r in enumerate(raw)}

    events = []
    for i, (etype, body, target, jd, detail, is_station) in enumerate(raw):
        rec = {
            "type": etype,
            "body": body,
            "target": target,
            "utc": jd_to_utc(jd).isoformat(timespec="seconds"),
            "local": _local(inp, kundali, jd),
            "uncertainty_s": f"{_uncertainty(dt_unc[i], speeds[(body, i)], is_station):.1f}",
            **detail,
        }
        rec["fingerprint"] = fingerprint({"birth": base_fp, "window": window, "event": rec})
        events.append(rec)

    phases = [
        {
            "phase": iv.phase,
            "start_utc": jd_to_utc(iv.start_jd).isoformat(timespec="seconds")
            if iv.start_jd
            else None,
            "end_utc": jd_to_utc(iv.end_jd).isoformat(timespec="seconds") if iv.end_jd else None,
        }
        for iv in saturn_phase_intervals(eph, cfg, jd0, jd1, moon_sign)
    ]
    return {
        "window": window,
        "birth_fingerprint": base_fp,
        "events": events,
        "saturn_phases": phases,
    }


def _event_detail(e: Event) -> dict[str, Any]:
    return {
        "sign": e.sign,
        "retrograde_motion": e.retrograde_motion,
        "house_from_lagna": e.house_from_lagna,
        "house_from_moon": e.house_from_moon,
    }


def _hit_detail(h: HitEvent) -> dict[str, Any]:
    return {
        "sign": None,
        "retrograde_motion": h.retrograde_motion,
        "house_from_lagna": h.house_from_lagna,
        "house_from_moon": h.house_from_moon,
    }
