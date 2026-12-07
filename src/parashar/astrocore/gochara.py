"""Gochara house formulas (FR-502, FR-503) and Sade Sati / Dhaiya classification (FR-509)."""

from __future__ import annotations

from parashar.astrocore.vargas import whole_sign_house


def gochara_house(transit_sign: int, reference_sign: int) -> int:
    """House of a transit planet counted from Lagna sign or natal Moon sign."""
    return whole_sign_house(transit_sign, reference_sign)


def saturn_phase(saturn_sign: int, natal_moon_sign: int) -> str | None:
    """Sade Sati phase by Saturn's house from natal Moon; Dhaiya for 4th and 8th."""
    house = gochara_house(saturn_sign, natal_moon_sign)
    return {
        12: "SADE_SATI_1",
        1: "SADE_SATI_2",
        2: "SADE_SATI_3",
        4: "DHAIYA_4",
        8: "DHAIYA_8",
    }.get(house)
