"""Gochara house formulas, Sade Sati, Vedha, Tara Bala, and Chandrabala (FR-502, FR-503, FR-509, FR-910)."""

from __future__ import annotations

from typing import Any

from parashar.astrocore.forecast import jd_to_utc
from parashar.astrocore.vargas import whole_sign_house
from parashar.contracts.ports import EphemerisConfig, EphemerisPort

# Classical Gochara benefic houses from Moon and their Vedha (obstruction) houses
_VEDHA_PAIRS: dict[str, dict[int, int]] = {
    "SU": {3: 9, 6: 12, 10: 4, 11: 5},
    "MO": {1: 5, 3: 9, 6: 12, 7: 2, 10: 4, 11: 8},
    "MA": {3: 12, 6: 9, 11: 5},
    "ME": {2: 5, 4: 3, 6: 9, 8: 1, 10: 8, 11: 12},
    "JU": {2: 12, 5: 4, 7: 3, 9: 10, 11: 8},
    "VE": {1: 8, 2: 7, 3: 1, 4: 10, 5: 9, 8: 5, 9: 11, 11: 6, 12: 3},
    "SA": {3: 12, 6: 9, 11: 5},
}
_TARA_NAMES = (
    ("Janma", "जन्म", False),
    ("Sampat", "सम्पत्", True),
    ("Vipat", "विपत्", False),
    ("Kshema", "क्षेम", True),
    ("Pratyari", "प्रत्यरि", False),
    ("Sadhaka", "साधक", True),
    ("Vadha", "वध", False),
    ("Mitra", "मित्र", True),
    ("Atimitra", "अतिमित्र", True),
)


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


def vedha_check(transit_signs: dict[str, int], natal_moon_sign: int) -> dict[str, dict[str, Any]]:
    """Evaluate Gochara benefic status and Vedha obstruction from natal Moon (FR-910)."""
    houses = {b: gochara_house(s, natal_moon_sign) for b, s in transit_signs.items()}
    out: dict[str, dict[str, Any]] = {}
    for body, pairs in _VEDHA_PAIRS.items():
        if body not in houses:
            continue
        h = houses[body]
        benefic = h in pairs
        obstructed_by: list[str] = []
        if benefic:
            vedha_h = pairs[h]
            for other, oh in houses.items():
                if other == body or oh != vedha_h:
                    continue
                # Classical mutual immunity: Sun-Saturn and Moon-Mercury
                if {body, other} in ({"SU", "SA"}, {"MO", "ME"}):
                    continue
                obstructed_by.append(other)
        out[body] = {
            "house_from_moon": h,
            "benefic": benefic,
            "obstructed_by": sorted(obstructed_by),
            "effective_benefic": benefic and not obstructed_by,
        }
    return out


def tara_bala(transit_nakshatra: int, natal_nakshatra: int) -> dict[str, Any]:
    """Tara Bala (1..9) from birth Moon nakshatra (FR-910)."""
    idx = (transit_nakshatra - natal_nakshatra) % 9
    en, hi, auspicious = _TARA_NAMES[idx]
    return {"tara": idx + 1, "name": {"en": en, "hi": hi}, "auspicious": auspicious}


def chandrabala(transit_moon_sign: int, natal_moon_sign: int) -> dict[str, Any]:
    """Chandrabala: Moon transit house from natal Moon; 1,3,6,7,10,11 are auspicious (FR-910)."""
    h = gochara_house(transit_moon_sign, natal_moon_sign)
    return {"house_from_moon": h, "auspicious": h in (1, 3, 6, 7, 10, 11)}


def compute_sadesati_windows(
    eph: EphemerisPort,
    config: EphemerisConfig,
    natal_moon_sign: int,
    start_jd: float,
    years: int = 30,
) -> list[dict[str, Any]]:
    """Compute Saturn Sade Sati & Dhaiyya transit windows over a multi-year horizon."""
    step_days = 15.0
    total_steps = max(2, int((years * 365.25) / step_days))
    jd_min = getattr(eph, "jd_min", None)
    jd_max = getattr(eph, "jd_max", None)
    jds = [start_jd + i * step_days for i in range(total_steps + 1)]
    if isinstance(jd_min, (int, float)):
        jds = [j for j in jds if j >= float(jd_min) + 1.0]
    if isinstance(jd_max, (int, float)):
        jds = [j for j in jds if j <= float(jd_max) - 1.0]
    if not jds:
        return []
    sa_lons = eph.longitudes(jds, config, ["SA"])["SA"]

    windows: list[dict[str, Any]] = []
    cur_phase: str | None = None
    cur_sign: int | None = None
    cur_start_jd: float | None = None

    for jd, lon in zip(jds, sa_lons, strict=True):
        s_sign = int(lon // 30.0) + 1
        phase = saturn_phase(s_sign, natal_moon_sign)
        if phase != cur_phase or s_sign != cur_sign:
            if cur_phase is not None and cur_start_jd is not None and cur_sign is not None:
                windows.append(
                    {
                        "phase": cur_phase,
                        "saturn_sign": cur_sign,
                        "ayanamsa": config.ayanamsa,
                        "entry_utc": jd_to_utc(cur_start_jd).isoformat(),
                        "exit_utc": jd_to_utc(jd).isoformat(),
                    }
                )
            cur_phase = phase
            cur_sign = s_sign
            cur_start_jd = jd

    if cur_phase is not None and cur_start_jd is not None and cur_sign is not None:
        windows.append(
            {
                "phase": cur_phase,
                "saturn_sign": cur_sign,
                "ayanamsa": config.ayanamsa,
                "entry_utc": jd_to_utc(cur_start_jd).isoformat(),
                "exit_utc": jd_to_utc(jds[-1]).isoformat(),
            }
        )
    return windows
