"""Parashari Shodashvarga divisional sign mappings (FR-351..353, FR-901) and whole-sign houses."""

from __future__ import annotations

from fractions import Fraction

from parashar.astrocore.positions import normalize
from parashar.contracts.zodiac import PADA_SPAN, SIGN_SPAN

# Navamsa start sign (0-based) by sign element: fire Aries, earth Capricorn, air Libra, water Cancer.
_START_BY_SIGN_MOD4 = {0: 0, 1: 9, 2: 6, 3: 3}


def navamsa_sign(longitude: float) -> int:
    """Navamsa (D9) sign (1..12) for a sidereal longitude."""
    lon = normalize(longitude)
    sign_idx = int(lon // SIGN_SPAN)
    part = int((lon - sign_idx * SIGN_SPAN) // PADA_SPAN)
    return (_START_BY_SIGN_MOD4[sign_idx % 4] + part) % 12 + 1


def _extra_varga(sign_idx: int, deg: float, division: int) -> int:
    """Shodasamsa (16), Vimsamsa (20), Nakshatramsa (27), Khavedamsa (40), Akshavedamsa (45).

    Start signs follow the common Parashari convention. The D45 start rule is ASSUMED and not yet
    validated against a reference (docs/ASTROLOGY_REVIEW_GAPS.md, AG-07).
    """
    size = {16: 30 / 16, 20: 30 / 20, 27: 30 / 27, 40: 30 / 40, 45: 30 / 45}[division]
    part = min(division - 1, int(deg // size))
    if division == 27:
        start = (0, 3, 6, 9)[
            sign_idx % 4
        ]  # fire from Aries, earth Cancer, air Libra, water Capricorn
    elif division == 40:
        start = 0 if sign_idx % 2 == 0 else 6  # odd signs from Aries, even from Libra
    elif division == 20:
        start = (0, 8, 4)[sign_idx % 3]  # movable Aries, fixed Sagittarius, dual Leo
    else:  # 16 and 45
        start = (0, 4, 8)[sign_idx % 3]  # movable Aries, fixed Leo, dual Sagittarius
    return (start + part) % 12 + 1


def varga_sign(longitude: float, division: int) -> int:
    """Compute Parashari divisional sign (1..12) for D1, D2, D3, D4, D7, D9, D10, D12, D24, D60."""
    lon = normalize(longitude)
    sign_idx = int(lon // SIGN_SPAN)
    deg = lon - sign_idx * SIGN_SPAN
    is_odd = sign_idx % 2 == 0  # sign 1 (Mesha) has sign_idx=0

    if division == 1:
        return sign_idx + 1
    if division == 2:  # Hora: Sun (Simha=5) / Moon (Karka=4)
        first_half = deg < 15.0
        return (5 if first_half else 4) if is_odd else (4 if first_half else 5)
    if division == 3:  # Drekkana: 1st, 5th, 9th
        part = min(2, int(deg // 10.0))
        return (sign_idx + part * 4) % 12 + 1
    if division == 4:  # Chaturthamsa: 1st, 4th, 7th, 10th
        part = min(3, int(deg // 7.5))
        return (sign_idx + part * 3) % 12 + 1
    if division == 5:  # Panchamsa: odd from Aries(0), even from Virgo(5)
        part = min(4, int(deg // 6.0))
        start = 0 if is_odd else 5
        return (start + part * 2) % 12 + 1
    if division == 6:  # Shashtamsha: odd from Aries(0), even from Libra(6)
        part = min(5, int(deg // 5.0))
        start = 0 if is_odd else 6
        return (start + part) % 12 + 1
    if division == 7:  # Saptamsa: odd from same, even from 7th
        part = min(6, int(deg * 7.0 / 30.0))
        start = sign_idx if is_odd else (sign_idx + 6) % 12
        return (start + part) % 12 + 1
    if division == 8:  # Ashtamsha: movable=0, fixed=8, dual=4
        part = min(7, int(deg // 3.75))
        start = (0, 8, 4)[sign_idx % 3]
        return (start + part) % 12 + 1
    if division == 9:
        return navamsa_sign(longitude)
    if division == 10:  # Dasamsa: odd from same, even from 9th
        part = min(9, int(deg // 3.0))
        start = sign_idx if is_odd else (sign_idx + 8) % 12
        return (start + part) % 12 + 1
    if division == 11:  # Rudramsha (Ekadashamsha): reverse from Aries
        part = min(10, int(deg * 11.0 / 30.0))
        return (12 - sign_idx + part) % 12 + 1
    if division == 12:  # Dwadasamsa
        part = min(11, int(deg // 2.5))
        return (sign_idx + part) % 12 + 1
    if division in (16, 20, 27, 40, 45):
        return _extra_varga(sign_idx, float(deg), division)
    if division == 24:  # Chaturvimshamsa: odd from Simha (4), even from Karka (3)
        part = min(23, int(deg // 1.25))
        start = 4 if is_odd else 3
        return (start + part) % 12 + 1
    if division == 30:  # Trishamsa (BPHS Ch. 6)
        if is_odd:
            return (
                1
                if deg < 5.0
                else (11 if deg < 10.0 else (9 if deg < 18.0 else (3 if deg < 25.0 else 7)))
            )
        return (
            2
            if deg < 5.0
            else (6 if deg < 12.0 else (12 if deg < 20.0 else (10 if deg < 25.0 else 8)))
        )
    if division == 60:  # Shashtiamsa
        part = min(59, int(deg // 0.5))
        return (sign_idx + part) % 12 + 1
    if division in (
        81,
        108,
        144,
    ):  # Nava-Navamsha (81), Ashtottaramsha (108), Dwadasa-Dwadasamsha (144)
        part = min(division - 1, int(deg * division / 30.0))
        return (sign_idx + part) % 12 + 1
    raise ValueError(f"unsupported varga division: D{division}")


def whole_sign_house(sign: int, lagna_sign: int) -> int:
    """House 1..12 from a reference sign: (sign - ref) mod 12 + 1."""
    return (sign - lagna_sign) % 12 + 1


def is_vargottama(longitude: float) -> bool:
    lon = normalize(longitude)
    return int(lon // SIGN_SPAN) + 1 == navamsa_sign(longitude)


__all__ = ["Fraction", "is_vargottama", "navamsa_sign", "varga_sign", "whole_sign_house"]
