"""Module-boundary interfaces (NFR-603). Versioned; breaking changes need a major bump."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

PORTS_VERSION = "0.1.0"


@dataclass(frozen=True)
class BodyPosition:
    """Sidereal position of one body. Longitude in degrees [0, 360)."""

    body: str
    longitude: float
    speed: float  # degrees/day, signed


class EphemerisPort(Protocol):
    """Adapter boundary for the ephemeris library (decision D-05, license D-16)."""

    def positions(self, jd_tt: float, ayanamsa: str, node: str) -> list[BodyPosition]: ...

    def ascendant(self, jd_ut: float, lat: float, lon: float, ayanamsa: str) -> float: ...
