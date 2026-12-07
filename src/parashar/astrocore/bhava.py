"""Bhava Chalit systems: Sripati, Equal, and Placidus (FR-308, FR-354, FR-115)."""

from __future__ import annotations

import math
from typing import Literal

from parashar.astrocore.charts import Chart, HouseCell
from parashar.astrocore.positions import classify

BhavaSystem = Literal["SRIPATI", "EQUAL", "PLACIDUS"]
_OBLIQUITY_DEG = 23.4392911  # J2000 mean obliquity


def _arc(a: float, b: float) -> float:
    return (b - a) % 360.0


def sripati_madhyas(asc: float, mc: float) -> list[float]:
    """Bhava madhya (centre) longitudes for houses 1..12.

    H1 = Ascendant, H10 = MC, H4 = IC, H7 = descendant; the arcs between them are trisected.
    """
    ic = (mc + 180.0) % 360.0
    desc = (asc + 180.0) % 360.0
    m = [0.0] * 12
    m[0], m[9], m[3], m[6] = asc, mc, ic, desc
    for start, first in ((mc, 10), (asc, 1), (ic, 4), (desc, 7)):
        end = {10: asc, 1: ic, 4: desc, 7: mc}[first]
        third = _arc(start, end) / 3.0
        m[(first) % 12] = (start + third) % 360.0
        m[(first + 1) % 12] = (start + 2 * third) % 360.0
    return m


def equal_madhyas(asc: float) -> list[float]:
    """Equal house madhyas: 30-degree steps from the Ascendant."""
    return [(asc + h * 30.0) % 360.0 for h in range(12)]


def bhava_starts(madhyas: list[float]) -> list[float]:
    """Start (sandhi) of each house: angular midpoint between previous and own madhya."""
    out = []
    for h in range(12):
        prev = madhyas[h - 1]
        out.append((prev + _arc(prev, madhyas[h]) / 2.0) % 360.0)
    return out


def placidus_starts(
    asc: float, mc: float, lat_deg: float, ayanamsa_deg: float
) -> tuple[list[float], bool]:
    """Placidus house cusps (starts) for houses 1..12.

    At |latitude| > 66.5 degrees, falls back to Sripati sandhis and sets fallback=True (FR-115).
    """
    if abs(lat_deg) > 66.5:
        return bhava_starts(sripati_madhyas(asc, mc)), True

    eps = math.radians(_OBLIQUITY_DEG)
    phi = math.radians(lat_deg)
    mc_trop = math.radians((mc + ayanamsa_deg) % 360.0)
    ramc = math.atan2(math.sin(mc_trop) * math.cos(eps), math.cos(mc_trop)) % (2.0 * math.pi)

    def ra_to_sidereal(ra_rad: float) -> float:
        lam = math.atan2(math.sin(ra_rad), math.cos(ra_rad) * math.cos(eps))
        return (math.degrees(lam) - ayanamsa_deg) % 360.0

    def iterate_cusp(offset_from_mc: float, factor: float, nocturnal: bool) -> float:
        # Diurnal cusps (H11: 1/3, H12: 2/3 from MC); nocturnal (H2: 2/3, H3: 1/3 from IC)
        ra = (ramc + offset_from_mc) % (2.0 * math.pi)
        for _ in range(16):
            lam = math.atan2(math.sin(ra), math.cos(ra) * math.cos(eps))
            sin_d = math.sin(eps) * math.sin(lam)
            d = math.asin(max(-1.0, min(1.0, sin_d)))
            tan_prod = math.tan(phi) * math.tan(d)
            if abs(tan_prod) >= 1.0:
                return float("nan")
            ad = math.asin(tan_prod)
            if not nocturnal:
                ra = ramc + factor * (math.pi / 2.0 + ad)
            else:
                ra = (ramc + math.pi) - factor * (math.pi / 2.0 - ad)
        return ra_to_sidereal(ra)

    c11 = iterate_cusp(math.radians(30.0), 1.0 / 3.0, nocturnal=False)
    c12 = iterate_cusp(math.radians(60.0), 2.0 / 3.0, nocturnal=False)
    c2 = iterate_cusp(math.radians(120.0), 2.0 / 3.0, nocturnal=True)
    c3 = iterate_cusp(math.radians(150.0), 1.0 / 3.0, nocturnal=True)
    if any(math.isnan(c) for c in (c11, c12, c2, c3)):
        return bhava_starts(sripati_madhyas(asc, mc)), True

    cusps = [0.0] * 12
    cusps[0] = asc % 360.0
    cusps[1] = c2
    cusps[2] = c3
    cusps[3] = (mc + 180.0) % 360.0
    cusps[4] = (c11 + 180.0) % 360.0
    cusps[5] = (c12 + 180.0) % 360.0
    cusps[6] = (asc + 180.0) % 360.0
    cusps[7] = (c2 + 180.0) % 360.0
    cusps[8] = (c3 + 180.0) % 360.0
    cusps[9] = mc % 360.0
    cusps[10] = c11
    cusps[11] = c12
    return cusps, False


def resolve_bhava(
    system: BhavaSystem,
    asc: float,
    mc: float,
    lat_deg: float,
    ayanamsa_deg: float,
) -> tuple[list[float], list[float], bool]:
    """Return (madhyas, starts, fallback_used) for the requested Bhava system."""
    if system == "SRIPATI":
        m = sripati_madhyas(asc, mc)
        return m, bhava_starts(m), False
    if system == "EQUAL":
        m = equal_madhyas(asc)
        return m, bhava_starts(m), False
    if system == "PLACIDUS":
        starts, fallback = placidus_starts(asc, mc, lat_deg, ayanamsa_deg)
        if fallback:
            m = sripati_madhyas(asc, mc)
            return m, starts, True
        return starts, starts, False
    raise ValueError(f"unsupported bhava_system: {system}")


def chalit_house_from_starts(longitude: float, starts: list[float]) -> int:
    lon = longitude % 360.0
    for h in range(12):
        nxt = starts[(h + 1) % 12]
        if _arc(starts[h], lon) < _arc(starts[h], nxt):
            return h + 1
    return 12  # numerical edge: unreachable for valid input


def chalit_house(longitude: float, madhyas: list[float]) -> int:
    return chalit_house_from_starts(longitude, bhava_starts(madhyas))


def build_chalit_from_starts(
    madhyas: list[float], starts: list[float], planet_lons: dict[str, float]
) -> Chart:
    cells = []
    for h in range(1, 13):
        planets = tuple(
            sorted(
                p for p, lon in planet_lons.items() if chalit_house_from_starts(lon, starts) == h
            )
        )
        cells.append(HouseCell(h, classify(madhyas[h - 1]).sign, planets))
    return Chart("CHALIT", tuple(cells))


def build_chalit(madhyas: list[float], planet_lons: dict[str, float]) -> Chart:
    return build_chalit_from_starts(madhyas, bhava_starts(madhyas), planet_lons)
