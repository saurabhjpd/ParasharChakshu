"""Panchang: Vara, Tithi, Nakshatra, Yoga, Karana with start/end instants (FR-356..FR-358)."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from fractions import Fraction
from typing import Any

from parashar.astrocore.forecast import jd_to_utc
from parashar.astrocore.roots import refine_many
from parashar.contracts.panchang import (
    AMAVASYA,
    KARANA_FIXED,
    KARANA_MOVABLE,
    PAKSHA,
    TITHI_NAMES,
    VARA,
    YOGA_NAMES,
)
from parashar.contracts.ports import EphemerisConfig, EphemerisPort
from parashar.contracts.zodiac import NAKSHATRA_SPAN, NAKSHATRAS

TITHI_SPAN = Fraction(12)
KARANA_SPAN = Fraction(6)
_TOL = 0.01 / 86400.0


def tithi_number(moon: float, sun: float) -> int:
    return int(((Fraction(moon) - Fraction(sun)) % 360) // TITHI_SPAN) + 1


def tithi_name(n: int) -> tuple[str, str, str]:
    """(en, hi, paksha key) for tithi 1..30."""
    if n == 30:
        return (*AMAVASYA, "KRISHNA")
    idx = (n - 1) % 15
    paksha = "SHUKLA" if n <= 15 else "KRISHNA"
    return (*TITHI_NAMES[idx], paksha)


def yoga_number(moon: float, sun: float) -> int:
    return int(((Fraction(moon) + Fraction(sun)) % 360) // NAKSHATRA_SPAN) + 1


def karana_index(moon: float, sun: float) -> int:
    """Half-tithi index 0..59."""
    return int(((Fraction(moon) - Fraction(sun)) % 360) // KARANA_SPAN)


def karana_name(k: int) -> tuple[str, str]:
    if k in KARANA_FIXED:
        return KARANA_FIXED[k]
    return KARANA_MOVABLE[(k - 1) % 7]


def nakshatra_number(moon: float) -> int:
    return int((Fraction(moon) % 360) // NAKSHATRA_SPAN) + 1


@dataclass(frozen=True)
class Element:
    number: int
    name_en: str
    name_hi: str
    start_jd: float
    end_jd: float

    def as_dict(self) -> dict[str, Any]:
        return {
            "number": self.number,
            "name": {"en": self.name_en, "hi": self.name_hi},
            "start_utc": jd_to_utc(self.start_jd).isoformat(timespec="seconds"),
            "end_utc": jd_to_utc(self.end_jd).isoformat(timespec="seconds"),
        }


def _wrap(x: float) -> float:
    return (x + 180.0) % 360.0 - 180.0


_HOURS = 96  # search +/- 4 days; the longest running element (Tithi) is about 26 hours


def _angle(kind: str, sun: float, moon: float) -> float:
    if kind == "elongation":
        return (moon - sun) % 360.0
    if kind == "yoga":
        return (moon + sun) % 360.0
    return moon % 360.0


def _segments(
    eph: EphemerisPort, config: EphemerisConfig, jd: float
) -> dict[str, tuple[float, float]]:
    """Start and end instants of the running Tithi, Nakshatra, Yoga and Karana."""
    grid = [jd + k / 24.0 for k in range(-_HOURS, _HOURS + 1)]
    lon = eph.longitudes(grid, config, ["SU", "MO"])
    # (name, angle kind, span in degrees)
    specs = [
        ("tithi", "elongation", 12.0),
        ("nakshatra", "moon", 40.0 / 3.0),
        ("yoga", "yoga", 40.0 / 3.0),
        ("karana", "elongation", 6.0),
    ]
    brackets: list[tuple[float, float]] = []
    meta: list[tuple[str, str, float, str]] = []  # name, kind, boundary, which
    for name, kind, span in specs:
        ang = [_angle(kind, lon["SU"][i], lon["MO"][i]) for i in range(len(grid))]
        idx = [int(a // span) for a in ang]
        centre = _HOURS
        cur = idx[centre]
        end_k = next((k for k in range(centre + 1, len(grid)) if idx[k] != cur), None)
        start_k = next((k for k in range(centre - 1, -1, -1) if idx[k] != cur), None)
        if end_k is None or start_k is None:
            raise RuntimeError(f"no {name} boundary within {_HOURS} hours")
        brackets.append((grid[end_k - 1], grid[end_k]))
        meta.append((name, kind, ((cur + 1) * span) % 360.0, "end"))
        brackets.append((grid[start_k], grid[start_k + 1]))
        meta.append((name, kind, (cur * span) % 360.0, "start"))

    def f(idx: Sequence[int], jds: Sequence[float]) -> list[float]:
        pts = eph.longitudes(list(jds), config, ["SU", "MO"])
        return [
            _wrap(_angle(meta[i][1], pts["SU"][k], pts["MO"][k]) - meta[i][2])
            for k, i in enumerate(idx)
        ]

    roots = refine_many(f, brackets, _TOL)
    out: dict[str, list[float]] = {}
    for (name, _, _, which), root in zip(meta, roots, strict=True):
        out.setdefault(name, [0.0, 0.0])[0 if which == "start" else 1] = root
    return {k: (v[0], v[1]) for k, v in out.items()}


def compute_panchang(
    eph: EphemerisPort,
    config: EphemerisConfig,
    jd_ut: float,
    lat: float,
    lon_east: float,
    utc_offset_seconds: int,
) -> dict[str, Any]:
    d0 = eph.longitudes([jd_ut], config, ["SU", "MO"])
    sun, moon = d0["SU"][0], d0["MO"][0]
    seg = _segments(eph, config, jd_ut)
    t_n = tithi_number(moon, sun)
    t_en, t_hi, paksha = tithi_name(t_n)
    t_s, t_e = seg["tithi"]
    n_n = nakshatra_number(moon)
    n_s, n_e = seg["nakshatra"]
    y_n = yoga_number(moon, sun)
    y_s, y_e = seg["yoga"]
    k_i = karana_index(moon, sun)
    k_en, k_hi = karana_name(k_i)
    k_s, k_e = seg["karana"]

    # Vara: the civil day begins at local sunrise (FR-358, decision D-14).
    offset_days = utc_offset_seconds / 86400.0
    rises = [
        jd
        for jd, kind in eph.sun_rise_set(jd_ut - 2.0, jd_ut + 1.0, lat, lon_east)
        if kind == "rise"
    ]
    prior = [r for r in rises if r <= jd_ut]
    vara: dict[str, Any]
    if not prior:
        vara = {"status": "NOT_DEFINED", "reason": "SUNRISE_UNDEFINED"}
    else:
        sunrise = max(prior)
        local_day = jd_to_utc(sunrise + offset_days).date()
        en, hi, lord = VARA[local_day.weekday()]
        vara = {
            "name": {"en": en, "hi": hi},
            "lord": lord,
            "sunrise_utc": jd_to_utc(sunrise).isoformat(timespec="seconds"),
        }
    sunset = None
    if prior:
        later = [
            jd
            for jd, kind in eph.sun_rise_set(max(prior), max(prior) + 1.5, lat, lon_east)
            if kind == "set"
        ]
        sunset = jd_to_utc(min(later)).isoformat(timespec="seconds") if later else None
    return {
        "vara": vara,
        "sunset_utc": sunset,
        "tithi": {**Element(t_n, t_en, t_hi, t_s, t_e).as_dict(), "paksha": PAKSHA[paksha][0]},
        "nakshatra": Element(
            n_n, NAKSHATRAS[n_n - 1][0], NAKSHATRAS[n_n - 1][1], n_s, n_e
        ).as_dict(),
        "yoga": Element(y_n, *YOGA_NAMES[y_n - 1], y_s, y_e).as_dict(),
        "karana": Element(k_i + 1, k_en, k_hi, k_s, k_e).as_dict(),
    }
