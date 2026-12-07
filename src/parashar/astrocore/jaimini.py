"""Master Jaimini Sutras: Chara Dasha, Rashi Drishti, Argala, Special Lagnas, Ishta/Palana Devata, Chhayagraha (FR-1001, FR-1003, FR-1004, FR-1014, FR-1021)."""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any

from parashar.astrocore.vargas import navamsa_sign, whole_sign_house
from parashar.astrocore.yogas import jaimini_summary
from parashar.contracts.panchang import SIGN_LORD

_DUAL_LORDS = {8: ("MA", "KE"), 11: ("SA", "RA")}  # Scorpio (MA/KE), Aquarius (SA/RA)
_MOVABLE = {1, 4, 7, 10}
_FIXED = {2, 5, 8, 11}
_DUAL = {3, 6, 9, 12}

_ISHTA_DEVATA = {
    "SU": {"en": "Shiva / Surya", "hi": "शिव / सूर्य"},
    "MO": {"en": "Parvati / Gauri", "hi": "पार्वती / गौरी"},
    "MA": {"en": "Kartikeya / Hanuman", "hi": "कार्तिकेय / हनुमान"},
    "ME": {"en": "Vishnu", "hi": "विष्णु"},
    "JU": {"en": "Vamana / Dakshinamurti", "hi": "वामन / दक्षिणामूर्ति"},
    "VE": {"en": "Lakshmi", "hi": "लक्ष्मी"},
    "SA": {"en": "Shani / Kurma / Hanuman", "hi": "शनि / कूर्मावतार"},
}


def rashi_drishti(sign: int) -> list[int]:
    """Jaimini Rashi Drishti (sign aspects): movable->fixed, fixed->movable (except adjacent), dual->dual (FR-1003)."""
    if sign in _MOVABLE:
        adj = (sign % 12) + 1
        return sorted(s for s in _FIXED if s != adj)
    if sign in _FIXED:
        adj = ((sign - 2) % 12) + 1
        return sorted(s for s in _MOVABLE if s != adj)
    return sorted(s for s in _DUAL if s != sign)


def argala_analysis(planet_signs: dict[str, int], ref_sign: int) -> dict[str, Any]:
    """Jaimini Argala (2,4,11,5) and Virodhargala (12,10,3,9) from a reference sign (FR-1003)."""
    by_house: dict[int, list[str]] = {h: [] for h in range(1, 13)}
    for pid, s in planet_signs.items():
        by_house[whole_sign_house(s, ref_sign)].append(pid)
    pairs = ((2, 12), (4, 10), (11, 3), (5, 9))
    out: list[dict[str, Any]] = []
    for arg_h, vir_h in pairs:
        a_pl = sorted(by_house[arg_h])
        v_pl = sorted(by_house[vir_h])
        out.append(
            {
                "argala_house": arg_h,
                "argala_planets": a_pl,
                "virodha_house": vir_h,
                "virodha_planets": v_pl,
                "net_active": len(a_pl) > len(v_pl),
            }
        )
    return {"reference_sign": ref_sign, "argalas": out}


def special_lagnas(
    asc_lon: float,
    sun_lon: float,
    birth_utc: datetime,
    sunrise_utc: str | None,
) -> dict[str, int]:
    """Hora Lagna (HL), Ghatika Lagna (GL), and Varnada Lagna (VL) (FR-1004)."""
    asc_sign = int(asc_lon // 30.0) + 1
    if sunrise_utc:
        sr = datetime.fromisoformat(sunrise_utc)
        hours = ((birth_utc - sr).total_seconds() / 3600.0) % 24.0
    else:
        hours = 0.0
    # HL moves 1 sign (30 deg) per hour from Sun/Lagna; GL moves 1 sign per ghatika (24 min = 0.4h)
    hl_lon = (sun_lon + hours * 30.0) % 360.0
    gl_lon = (sun_lon + (hours / 0.4) * 30.0) % 360.0
    hl_sign = int(hl_lon // 30.0) + 1
    gl_sign = int(gl_lon // 30.0) + 1
    # Varnada Lagna: count from Aries (odd) or Pisces (even) for Lagna & HL
    l_cnt = asc_sign if asc_sign % 2 == 1 else (13 - asc_sign)
    h_cnt = hl_sign if hl_sign % 2 == 1 else (13 - hl_sign)
    vl_cnt = (l_cnt + h_cnt) if (asc_sign % 2 == hl_sign % 2) else abs(l_cnt - h_cnt) or 12
    vl_sign = ((vl_cnt - 1) % 12) + 1
    return {
        "hora_lagna_sign": hl_sign,
        "ghatika_lagna_sign": gl_sign,
        "varnada_lagna_sign": vl_sign,
    }


def chara_dasha(
    planet_signs: dict[str, int],
    asc_sign: int,
    birth_utc: datetime,
) -> list[dict[str, Any]]:
    """Jaimini Chara Dasha 12-sign cycle (FR-1001)."""
    # Direction: Savya (direct) if 9th sign from Lagna is odd-footed (1,2,3,7,8,9), else Apasavya (reverse)
    ninth = (asc_sign + 7) % 12 + 1
    direct = ninth in (1, 2, 3, 7, 8, 9)
    step = 1 if direct else -1

    def lord_of(s: int) -> str:
        if s == 8:
            # Stronger of MA / KE
            return (
                "KE" if planet_signs.get("KE", 1) != s and planet_signs.get("MA", 1) == s else "MA"
            )
        if s == 11:
            return (
                "RA" if planet_signs.get("RA", 1) != s and planet_signs.get("SA", 1) == s else "SA"
            )
        return SIGN_LORD[s - 1]

    periods: list[dict[str, Any]] = []
    cur = birth_utc
    for i in range(12):
        sign = ((asc_sign - 1 + i * step) % 12) + 1
        lord = lord_of(sign)
        lsign = planet_signs[lord]
        # Count houses from sign to lord (direct for odd-footed, reverse for even-footed)
        if sign in (1, 2, 3, 7, 8, 9):
            dist = (lsign - sign) % 12
        else:
            dist = (sign - lsign) % 12
        years = 12 if dist == 0 else dist
        end = cur + timedelta(days=years * 365.25)
        periods.append(
            {
                "sign": sign,
                "lord": lord,
                "years": years,
                "start": cur.isoformat(),
                "end": end.isoformat(),
            }
        )
        cur = end
    return periods


def devata_and_chhayagraha(planets: list[dict[str, Any]], asc_sign: int) -> dict[str, Any]:
    """Ishta Devata (12th from Karakamsa), Palana Devata (6th from AmK), and Rahu/Ketu dispositors (FR-1014, FR-1021)."""
    js = jaimini_summary(planets, asc_sign)
    km = js["karakamsa_sign"]
    twelfth_km = (km + 10) % 12 + 1
    ishta_lord = SIGN_LORD[twelfth_km - 1]

    pmap = {p["id"]: p for p in planets}
    amk_pid = js["chara_karakas"][1]["planet"]
    amk_d9 = navamsa_sign(float(pmap[amk_pid]["longitude"]))
    sixth_amk = (amk_d9 + 4) % 12 + 1
    palana_lord = SIGN_LORD[sixth_amk - 1]

    ra_disp = SIGN_LORD[int(pmap["RA"]["sign"]) - 1]
    ke_disp = SIGN_LORD[int(pmap["KE"]["sign"]) - 1]

    return {
        "ishta_devata": {
            "sign": twelfth_km,
            "lord": ishta_lord,
            "deity": _ISHTA_DEVATA[ishta_lord],
        },
        "palana_devata": {
            "sign": sixth_amk,
            "lord": palana_lord,
            "deity": _ISHTA_DEVATA[palana_lord],
        },
        "chhayagraha": {
            "RA": {
                "dispositor": ra_disp,
                "acts_like": "SA",
                "dispositor_house": pmap[ra_disp]["house_whole"],
            },
            "KE": {
                "dispositor": ke_disp,
                "acts_like": "MA",
                "dispositor_house": pmap[ke_disp]["house_whole"],
            },
        },
    }
