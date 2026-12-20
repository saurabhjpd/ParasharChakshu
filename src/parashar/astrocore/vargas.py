"""Parashari Shodashvarga divisional sign mappings (FR-351..353, FR-901) and whole-sign houses.

Default mappings follow Brihat Parashara Hora Shastra (BPHS) Ch. 6 ("Shodasavarga"). Verse
numbers below follow the R. Santhanam translation as best recalled; they were not re-checked
against a printed edition in this change, and other editions number them a little differently.
D5, D6, D8 and D11 are not among the sixteen vargas of BPHS Ch. 6, so their defaults follow the
Parashari tradition as implemented in Jagannatha Hora / PyJHora ("traditional Parasara").

Verified against PyJHora 5.0.8.5 (jhora.horoscope.chart.charts) on a 0.1-degree grid and on the
50 synthetic oracle charts: tests/oracle/test_oracle_varga_matching.py.
"""

from __future__ import annotations

from fractions import Fraction

from parashar.astrocore.positions import normalize
from parashar.contracts.zodiac import PADA_SPAN, SIGN_SPAN

# Navamsa start sign (0-based) by sign element: fire Aries, earth Capricorn, air Libra, water Cancer.
_START_BY_SIGN_MOD4 = {0: 0, 1: 9, 2: 6, 3: 3}

# Panchamsa (D5) signs (0-based). Odd signs take the five Trimsamsa lords' odd signs in order
# Mars-Saturn-Jupiter-Mercury-Venus (Ar, Aq, Sg, Ge, Li); even signs take their even signs
# (Ta, Vi, Pi, Cp, Sc). Same as PyJHora D5 method 1 ("traditional Parasara").
_PANCHAMSA_ODD = (0, 10, 8, 2, 6)
_PANCHAMSA_EVEN = (1, 5, 11, 9, 7)

VARGA_METHODS = ("parashara", "parivritti_cyclic", "parivritti_even_reverse", "raman", "legacy")


def navamsa_sign(longitude: float) -> int:
    """Navamsa (D9) sign (1..12) for a sidereal longitude."""
    lon = normalize(longitude)
    sign_idx = int(lon // SIGN_SPAN)
    part = int((lon - sign_idx * SIGN_SPAN) // PADA_SPAN)
    return (_START_BY_SIGN_MOD4[sign_idx % 4] + part) % 12 + 1


def _extra_varga(sign_idx: int, deg: float, division: int) -> int:
    """Shodasamsa (16), Vimsamsa (20), Nakshatramsa (27), Khavedamsa (40), Akshavedamsa (45).

    All five match PyJHora's default (traditional Parasara) charts on a 0.1-degree grid
    (tests/oracle/test_oracle_varga_matching.py).
    """
    size = {16: 30 / 16, 20: 30 / 20, 27: 30 / 27, 40: 30 / 40, 45: 30 / 45}[division]
    part = min(division - 1, int(deg // size))
    if division == 27:
        # BPHS 6.25-26 (Bhamsa): fire from Aries, earth Cancer, air Libra, water Capricorn.
        start = (0, 3, 6, 9)[sign_idx % 4]
    elif division == 40:
        # BPHS 6.29-30 (Khavedamsa): odd signs from Aries, even signs from Libra.
        start = 0 if sign_idx % 2 == 0 else 6
    elif division == 20:
        # BPHS 6.20-21 (Vimsamsa): movable from Aries, fixed Sagittarius, dual Leo.
        start = (0, 8, 4)[sign_idx % 3]
    else:
        # D16, BPHS 6.19 (Shodasamsa) and D45, BPHS 6.31-32 (Akshavedamsa): movable from Aries,
        # fixed from Leo, dual from Sagittarius.
        start = (0, 4, 8)[sign_idx % 3]
    return (start + part) % 12 + 1


def _parashara_varga(sign_idx: int, deg: Fraction | float, division: int, longitude: float) -> int:
    is_odd = sign_idx % 2 == 0  # sign 1 (Mesha) has sign_idx=0
    if division == 1:
        return sign_idx + 1
    if division == 2:  # BPHS 6.5-6 Hora: odd 0-15 Sun (Simha=5), 15-30 Moon (Karka=4); even reverse
        first_half = deg < 15.0
        return (5 if first_half else 4) if is_odd else (4 if first_half else 5)
    if division == 3:  # BPHS 6.7-8 Drekkana: 1st, 5th, 9th from the sign
        part = min(2, int(deg // 10.0))
        return (sign_idx + part * 4) % 12 + 1
    if division == 4:  # BPHS 6.9 Chaturthamsa: 1st, 4th, 7th, 10th from the sign
        part = min(3, int(deg // 7.5))
        return (sign_idx + part * 3) % 12 + 1
    if division == 5:  # Panchamsa (not in BPHS Ch. 6): Trimsamsa-lord signs, see _PANCHAMSA_*
        part = min(4, int(deg // 6.0))
        return (_PANCHAMSA_ODD if is_odd else _PANCHAMSA_EVEN)[part] + 1
    if division == 6:  # Shashtamsa (not in BPHS Ch. 6): odd from Aries, even from Libra
        part = min(5, int(deg // 5.0))
        start = 0 if is_odd else 6
        return (start + part) % 12 + 1
    if division == 7:  # BPHS 6.10 Saptamsa: odd from the sign, even from the 7th
        part = min(6, int(deg * 7.0 / 30.0))
        start = sign_idx if is_odd else (sign_idx + 6) % 12
        return (start + part) % 12 + 1
    if division == 8:  # Ashtamsa (not in BPHS Ch. 6): movable Aries, fixed Sagittarius, dual Leo
        part = min(7, int(deg // 3.75))
        start = (0, 8, 4)[sign_idx % 3]
        return (start + part) % 12 + 1
    if division == 9:  # BPHS 6.11 Navamsa: movable from same, fixed 9th, dual 5th
        return navamsa_sign(longitude)
    if division == 10:  # BPHS 6.12 Dasamsa: odd from the sign, even from the 9th
        part = min(9, int(deg // 3.0))
        start = sign_idx if is_odd else (sign_idx + 8) % 12
        return (start + part) % 12 + 1
    if division == 11:
        # Rudramsa (not in BPHS Ch. 6), Sanjay Rath / PyJHora D11 method 1: start from the sign
        # as far from Aries counted backwards (Aries->Aries, Taurus->Pisces, ...), then forwards.
        part = min(10, int(deg * 11.0 / 30.0))
        return (12 - sign_idx + part) % 12 + 1
    if division == 12:  # BPHS 6.13 Dwadasamsa: from the sign itself
        part = min(11, int(deg // 2.5))
        return (sign_idx + part) % 12 + 1
    if division in (16, 20, 27, 40, 45):
        return _extra_varga(sign_idx, float(deg), division)
    if division == 24:  # BPHS 6.22-24 Chaturvimsamsa: odd from Simha (4), even from Karka (3)
        part = min(23, int(deg // 1.25))
        start = 4 if is_odd else 3
        return (start + part) % 12 + 1
    if division == 30:
        # BPHS 6.27-28 Trimsamsa. Odd: Mars 5 Ar, Saturn 5 Aq, Jupiter 8 Sg, Mercury 7 Ge,
        # Venus 5 Li. Even signs: the same lords' even signs in reverse order of degrees.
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
    if division == 60:  # BPHS 6.33-41 Shashtiamsa: counted from the sign itself
        part = min(59, int(deg // 0.5))
        return (sign_idx + part) % 12 + 1
    if division in (81, 108, 144):
        # Nava-Navamsha (81), Ashtottaramsha (108), Dwadasa-Dwadasamsha (144): cyclic from sign.
        part = min(division - 1, int(deg * division / 30.0))
        return (sign_idx + part) % 12 + 1
    raise ValueError(f"unsupported varga division: D{division}")


def varga_sign(longitude: float, division: int, method: str = "parashara") -> int:
    """Divisional sign (1..12) of a sidereal longitude in the D-``division`` chart.

    ``method`` selects the convention (default "parashara" = BPHS Ch. 6 / traditional Parasara):

    - "parivritti_cyclic": any division; amsas run continuously through the zodiac
      (Aries amsa 1 = Aries, Taurus amsa 1 = the sign after Aries' last amsa, ...).
    - "parivritti_even_reverse": as cyclic, but even signs count their amsas backwards
      (Jagannatha Hora "Uma-Shambhu" style; PyJHora default for D2).
    - "raman": D11 only, B.V. Raman's anti-zodiacal Ekadasamsa (PyJHora D11 method 2).
    - "legacy": D5 only, the earlier ParasharChakshu rule (odd from Aries, even from Virgo,
      every other sign). It has no located classical source; kept for reproducibility.
    """
    lon = normalize(longitude)
    sign_idx = int(lon // SIGN_SPAN)
    deg = lon - sign_idx * SIGN_SPAN
    if method == "parashara":
        return _parashara_varga(sign_idx, deg, division, longitude)
    if division < 1:
        raise ValueError(f"unsupported varga division: D{division}")
    part = min(division - 1, int(deg * division / 30.0))
    if method == "parivritti_cyclic":
        return (sign_idx * division + part) % 12 + 1
    if method == "parivritti_even_reverse":
        step = part if sign_idx % 2 == 0 else division - 1 - part
        return (sign_idx * division + step) % 12 + 1
    if method == "raman" and division == 11:
        return (11 - (12 - sign_idx + part) % 12) % 12 + 1
    if method == "legacy" and division == 5:
        start = 0 if sign_idx % 2 == 0 else 5
        return (start + part * 2) % 12 + 1
    raise ValueError(f"unsupported varga method {method!r} for D{division}")


def whole_sign_house(sign: int, lagna_sign: int) -> int:
    """House 1..12 from a reference sign: (sign - ref) mod 12 + 1."""
    return (sign - lagna_sign) % 12 + 1


def is_vargottama(longitude: float) -> bool:
    lon = normalize(longitude)
    return int(lon // SIGN_SPAN) + 1 == navamsa_sign(longitude)


__all__ = [
    "VARGA_METHODS",
    "Fraction",
    "is_vargottama",
    "navamsa_sign",
    "varga_sign",
    "whole_sign_house",
]
