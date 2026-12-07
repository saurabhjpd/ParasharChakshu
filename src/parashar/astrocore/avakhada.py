"""Avakhada Chakra fields from the Moon's sign and nakshatra (FR-355). Tables ASSUMED."""

from __future__ import annotations

from typing import Any

from parashar.astrocore.positions import classify
from parashar.contracts.panchang import (
    GANA,
    GANA_HI,
    NADI,
    NADI_HI,
    PAYA,
    PAYA_HI,
    SIGN_LORD,
    TATVA,
    VARNA,
    VASHYA_HI,
    YONI,
    YONI_HI,
    YUNJA,
    YUNJA_HI,
)
from parashar.contracts.zodiac import PLANETS, SIGNS


def vashya(sign: int, deg_in_sign: float) -> str:
    if sign in (1, 2):
        return "Chatushpada"
    if sign in (3, 6, 7, 11):
        return "Manava"
    if sign in (4, 12):
        return "Jalachara"
    if sign == 5:
        return "Vanachara"
    if sign == 8:
        return "Keeta"
    if sign == 9:  # Dhanu: first half Manava, second half Chatushpada
        return "Manava" if deg_in_sign < 15 else "Chatushpada"
    return "Chatushpada" if deg_in_sign < 15 else "Jalachara"  # Makara


def avakhada(moon_longitude: float) -> dict[str, Any]:
    p = classify(moon_longitude)
    deg = float(p.deg_in_sign)
    varna = next(k for k, (_, signs) in VARNA.items() if p.sign in signs)
    tatva = next(k for k, (_, signs) in TATVA.items() if p.sign in signs)
    gana, nadi, yoni = GANA[p.nakshatra - 1], NADI[p.nakshatra - 1], YONI[p.nakshatra - 1]
    paya, yunja = PAYA[p.nakshatra - 1], YUNJA[p.nakshatra - 1]
    vash = vashya(p.sign, deg)
    lord = SIGN_LORD[p.sign - 1]
    return {
        "rashi": {"en": SIGNS[p.sign - 1][0], "hi": SIGNS[p.sign - 1][1]},
        "rashi_lord": {"en": PLANETS[lord][0], "hi": PLANETS[lord][1]},
        "varna": {"en": varna, "hi": VARNA[varna][0]},
        "vashya": {"en": vash, "hi": VASHYA_HI[vash]},
        "yoni": {"en": yoni, "hi": YONI_HI[yoni]},
        "gana": {"en": gana, "hi": GANA_HI[gana]},
        "nadi": {"en": nadi, "hi": NADI_HI[nadi]},
        "tatva": {"en": tatva, "hi": TATVA[tatva][0]},
        "paya": {"en": paya, "hi": PAYA_HI[paya]},
        "yunja": {"en": yunja, "hi": YUNJA_HI[yunja]},
    }
