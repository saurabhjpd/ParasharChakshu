"""Navamsa (D9) per FR-353 and whole-sign house mapping (FR-351, FR-352, FR-502)."""

from __future__ import annotations

from fractions import Fraction

from parashar.astrocore.positions import normalize
from parashar.contracts.zodiac import PADA_SPAN, SIGN_SPAN

# Navamsa start sign (0-based) by sign element: fire Aries, earth Capricorn, air Libra, water Cancer.
_START_BY_SIGN_MOD4 = {0: 0, 1: 9, 2: 6, 3: 3}


def navamsa_sign(longitude: float) -> int:
    """Navamsa sign (1..12) for a sidereal longitude."""
    lon = normalize(longitude)
    sign_idx = int(lon // SIGN_SPAN)
    part = int((lon - sign_idx * SIGN_SPAN) // PADA_SPAN)
    return (_START_BY_SIGN_MOD4[sign_idx % 4] + part) % 12 + 1


def whole_sign_house(sign: int, lagna_sign: int) -> int:
    """House 1..12 from a reference sign: (sign - ref) mod 12 + 1."""
    return (sign - lagna_sign) % 12 + 1


def is_vargottama(longitude: float) -> bool:
    lon = normalize(longitude)
    return int(lon // SIGN_SPAN) + 1 == navamsa_sign(longitude)


__all__ = ["Fraction", "is_vargottama", "navamsa_sign", "whole_sign_house"]
