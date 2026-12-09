"""Retrograde, combustion and dignity markers (FR-304..FR-306). Defaults per spec CR-7, FR-305."""

from __future__ import annotations

from dataclasses import dataclass

from parashar.astrocore.positions import classify
from parashar.astrocore.vargas import is_vargottama
from parashar.contracts.dignity import MOOLATRIKONA, OWN_SIGNS

# Combustion orbs in degrees from the Sun: (direct, retrograde). Decision D-13, configurable.
DEFAULT_ORBS: dict[str, tuple[float, float]] = {
    "MO": (12.0, 12.0),
    "MA": (17.0, 17.0),
    "ME": (14.0, 12.0),
    "JU": (11.0, 11.0),
    "VE": (10.0, 8.0),
    "SA": (15.0, 15.0),
}

# Sign-level exaltation / debilitation (1-based sign numbers), CR-7.
EXALTED = {"SU": 1, "MO": 2, "MA": 10, "ME": 6, "JU": 4, "VE": 12, "SA": 7}
DEBILITATED = {"SU": 7, "MO": 8, "MA": 4, "ME": 12, "JU": 10, "VE": 6, "SA": 1}


@dataclass(frozen=True)
class Markers:
    retrograde: bool
    combust: bool
    dignity: str | None  # "EXALTED" | "DEBILITATED" | None
    vargottama: bool


def is_retrograde(body: str, speed: float) -> bool:
    return body not in ("SU", "MO") and speed < 0


def angular_separation(lon_a: float, lon_b: float) -> float:
    return abs((lon_a - lon_b + 180.0) % 360.0 - 180.0)


def is_combust(
    body: str,
    lon: float,
    sun_lon: float,
    retrograde: bool,
    orbs: dict[str, tuple[float, float]] = DEFAULT_ORBS,
) -> bool:
    if body not in orbs:
        return False
    direct, retro = orbs[body]
    orb = retro if retrograde else direct
    return angular_separation(lon, sun_lon) <= orb


def dignity(body: str, lon: float) -> str | None:
    """Sign-level dignity with degree-level Moolatrikona (AG-01).

    Order: exaltation, debilitation, Moolatrikona (within its degree range), own sign.
    """
    p = classify(lon)
    if EXALTED.get(body) == p.sign:
        return "EXALTED"
    if DEBILITATED.get(body) == p.sign:
        return "DEBILITATED"
    mt = MOOLATRIKONA.get(body)
    if mt is not None and mt[0] == p.sign and mt[1] <= float(p.deg_in_sign) < mt[2]:
        return "MOOLATRIKONA"
    if p.sign in OWN_SIGNS.get(body, ()):
        return "OWN"
    return None


def markers_for(
    body: str,
    lon: float,
    speed: float,
    sun_lon: float,
    orbs: dict[str, tuple[float, float]] | None = None,
) -> Markers:
    retro = is_retrograde(body, speed)
    return Markers(
        retrograde=retro,
        combust=is_combust(body, lon, sun_lon, retro, orbs or DEFAULT_ORBS),
        dignity=dignity(body, lon),
        vargottama=is_vargottama(lon),
    )
