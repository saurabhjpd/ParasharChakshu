"""Module-boundary interfaces (NFR-603). Versioned; breaking changes need a major bump."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Protocol

PORTS_VERSION = "0.3.0"


@dataclass(frozen=True)
class EphemerisConfig:
    """Config recorded in every output (FR-301, FR-303, FR-302)."""

    ayanamsa: str = "LAHIRI"
    node: str = "MEAN"  # MEAN | TRUE
    ayanamsa_includes_nutation: bool = True  # decision D-11


@dataclass(frozen=True)
class BodyPosition:
    """Sidereal position of one body. Longitude in degrees [0, 360); speed in deg/day."""

    body: str
    longitude: float
    speed: float


class EphemerisPort(Protocol):
    """Adapter boundary for the ephemeris library (decisions D-05, D-16)."""

    def positions(self, jd_ut: float, config: EphemerisConfig) -> list[BodyPosition]: ...

    def ascendant(
        self, jd_ut: float, lat: float, lon_east: float, config: EphemerisConfig
    ) -> float: ...

    def longitudes(
        self, jd_ut: Sequence[float], config: EphemerisConfig, bodies: Sequence[str]
    ) -> dict[str, list[float]]: ...

    def ayanamsa_value(self, jd_ut: float, config: EphemerisConfig) -> float: ...

    def delta_t(self, jd_ut: float) -> float: ...
