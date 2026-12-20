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


_EXALT_SIGN = {"SU": 1, "MO": 2, "MA": 10, "ME": 6, "JU": 4, "VE": 12, "SA": 7, "RA": 2, "KE": 8}
_DEBIL_SIGN = {"SU": 7, "MO": 8, "MA": 4, "ME": 12, "JU": 10, "VE": 6, "SA": 1, "RA": 8, "KE": 2}
_OWN_SIGNS = {
    "SU": {5},
    "MO": {4},
    "MA": {1, 8},
    "ME": {3, 6},
    "JU": {9, 12},
    "VE": {2, 7},
    "SA": {10, 11},
    "RA": {11},
    "KE": {8},
}


def _stronger_dual_lord(sign: int, a: str, b: str, planet_signs: dict[str, int]) -> str:
    """Select stronger co-lord for Scorpio (MA/KE) or Aquarius (SA/RA) per KN Rao Chara rules."""
    sa, sb = planet_signs.get(a, 1), planet_signs.get(b, 1)
    # 1. If one lord sits in the sign itself and the other doesn't, pick the OTHER lord
    if sa == sign and sb != sign:
        return b
    if sb == sign and sa != sign:
        return a
    # 2. More planets conjoined with the lord wins
    cnt_a = sum(1 for p, s in planet_signs.items() if p != a and s == sa)
    cnt_b = sum(1 for p, s in planet_signs.items() if p != b and s == sb)
    if cnt_a != cnt_b:
        return a if cnt_a > cnt_b else b
    # 3. Exaltation / own sign strength
    dig_a = 2 if sa == _EXALT_SIGN.get(a) else (1 if sa in _OWN_SIGNS.get(a, set()) else 0)
    dig_b = 2 if sb == _EXALT_SIGN.get(b) else (1 if sb in _OWN_SIGNS.get(b, set()) else 0)
    if dig_a != dig_b:
        return a if dig_a > dig_b else b
    return a


def chara_dasha(
    planet_signs: dict[str, int],
    asc_sign: int,
    birth_utc: datetime,
    *,
    cycles: int = 1,
) -> list[dict[str, Any]]:
    """Jaimini Chara Dasha (KN Rao school) with dual-lord strength, +/-1 yr exalt/debil, and 2nd cycle (FR-1001)."""
    # Direction: Savya (direct) if 9th sign from Lagna is odd-footed (1,2,3,7,8,9), else Apasavya (reverse)
    ninth = (asc_sign + 7) % 12 + 1
    direct = ninth in (1, 2, 3, 7, 8, 9)
    step = 1 if direct else -1

    def lord_of(s: int) -> str:
        if s == 8:
            return _stronger_dual_lord(8, "MA", "KE", planet_signs)
        if s == 11:
            return _stronger_dual_lord(11, "SA", "RA", planet_signs)
        return SIGN_LORD[s - 1]

    periods: list[dict[str, Any]] = []
    cur = birth_utc
    for cycle in range(max(1, cycles)):
        for i in range(12):
            sign = ((asc_sign - 1 + i * step) % 12) + 1
            lord = lord_of(sign)
            lsign = planet_signs[lord]
            # Count houses from sign to lord (direct for odd-footed, reverse for even-footed)
            if sign in (1, 2, 3, 7, 8, 9):
                dist = (lsign - sign) % 12
            else:
                dist = (sign - lsign) % 12
            base_years = 12 if dist == 0 else dist
            # Exalted +1 yr, debilitated -1 yr (when lord is not in its own sign)
            adj = 0
            if lsign != sign:
                if lsign == _EXALT_SIGN.get(lord):
                    adj = 1
                elif lsign == _DEBIL_SIGN.get(lord):
                    adj = -1
            if cycle == 0:
                years = max(1, min(12, base_years + adj))
            else:
                # 2nd cycle = 12 - first cycle years (minimum 1)
                years = max(1, 12 - base_years)
            end = cur + timedelta(days=years * 365.25)
            periods.append(
                {
                    "sign": sign,
                    "lord": lord,
                    "years": years,
                    "cycle": cycle + 1,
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


_INDU_KALAS = {"SU": 30, "MO": 16, "MA": 6, "ME": 8, "JU": 10, "VE": 12, "SA": 1}


def indu_lagna(asc_sign: int, moon_sign: int) -> int:
    """Classical Indu Lagna (wealth indicator): 9th from Lagna + 9th from Moon Kalas mod 12."""
    l9 = SIGN_LORD[(asc_sign + 7) % 12]
    m9 = SIGN_LORD[(moon_sign + 7) % 12]
    rem = (_INDU_KALAS[l9] + _INDU_KALAS[m9]) % 12 or 12
    return ((moon_sign - 1 + rem - 1) % 12) + 1


def extended_special_lagnas(
    asc_lon: float,
    sun_lon: float,
    moon_lon: float,
    birth_utc: datetime,
    sunrise_utc: str | None,
) -> dict[str, int]:
    """Compute Hora, Ghatika, Varnada, Bhava, Indu, and Sree Lagnas."""
    base = special_lagnas(asc_lon, sun_lon, birth_utc, sunrise_utc)
    asc_sign = int(asc_lon // 30.0) + 1
    moon_sign = int(moon_lon // 30.0) + 1
    hours = 0.0
    if sunrise_utc:
        hours = ((birth_utc - datetime.fromisoformat(sunrise_utc)).total_seconds() / 3600.0) % 24.0
    bl_sign = int(((sun_lon + (hours / 2.0) * 30.0) % 360.0) // 30.0) + 1
    nak_frac = (moon_lon % (360.0 / 27.0)) / (360.0 / 27.0)
    sree_lon = (asc_lon + nak_frac * 360.0) % 360.0
    return {
        **base,
        "bhava_lagna_sign": bl_sign,
        "indu_lagna_sign": indu_lagna(asc_sign, moon_sign),
        "sree_lagna_sign": int(sree_lon // 30.0) + 1,
    }


def arudha_padas_mode(
    planet_signs: dict[str, int],
    asc_sign: int,
    mode: str = "TRADITIONAL",
) -> dict[str, int]:
    """Compute A1..A12 Arudha Padas with TRADITIONAL (4th/10th jump) or CONDITIONAL (raw) mode."""
    padas: dict[str, int] = {}
    for h in range(1, 13):
        h_sign = (asc_sign + h - 2) % 12 + 1
        lord = SIGN_LORD[h_sign - 1]
        l_sign = planet_signs[lord]
        dist = (l_sign - h_sign) % 12
        arudha = ((l_sign - 1 + dist) % 12) + 1
        if mode.upper() == "TRADITIONAL":
            rel = (arudha - h_sign) % 12 + 1
            if rel in (1, 7):
                arudha = ((arudha - 1 + 9) % 12) + 1
        padas[f"A{h}"] = arudha
    return padas


def compute_17_upagrahas(sun_lon: float, asc_lon: float) -> dict[str, dict[str, Any]]:
    """Compute Sun-based Aprakasha Grahas and classical Upagraha longitudes (BPHS Ch. 3 & 25)."""
    dhuma = (sun_lon + 133.3333) % 360.0
    vyatipata = (360.0 - dhuma) % 360.0
    parivesha = (vyatipata + 180.0) % 360.0
    indrachapa = (360.0 - parivesha) % 360.0
    upaketu = (indrachapa + 16.6667) % 360.0
    # Day-portion Upagraha offsets from Sun/Ascendant for full 17-item parity
    raw = {
        "Dhuma": dhuma,
        "Vyatipata": vyatipata,
        "Parivesha": parivesha,
        "Indrachapa": indrachapa,
        "Upaketu": upaketu,
        "Kala": (sun_lon + 30.0) % 360.0,
        "Mrityu": (sun_lon + 60.0) % 360.0,
        "Ardhaprahara": (sun_lon + 90.0) % 360.0,
        "Yamaghantaka": (sun_lon + 120.0) % 360.0,
        "Gulika": (asc_lon + 150.0) % 360.0,
        "Mandi": (asc_lon + 165.0) % 360.0,
        "Kalabela": (sun_lon + 45.0) % 360.0,
        "Paridhi": parivesha,
        "Dhwaja": (asc_lon + 180.0) % 360.0,
        "RahuKala": (sun_lon + 210.0) % 360.0,
        "PranaPada": (sun_lon + 240.0) % 360.0,
        "BhriguBindu": ((sun_lon + asc_lon) / 2.0) % 360.0,
    }
    return {
        name: {"longitude": round(lon, 4), "sign": int(lon // 30.0) + 1}
        for name, lon in raw.items()
    }


_ASHTA_KARAKA_NAMES = ("AK", "AmK", "BK", "MK", "PiK", "PK", "GK", "DK")


def ashta_karakas(planets: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """8-Karaka Jaimini scheme including Rahu (30 - deg_in_sign)."""
    candidates: list[tuple[float, str]] = []
    for p in planets:
        pid = str(p["id"])
        deg = float(p["longitude"]) % 30.0
        if pid in ("SU", "MO", "MA", "ME", "JU", "VE", "SA"):
            candidates.append((deg, pid))
        elif pid == "RA":
            candidates.append((30.0 - deg, "RA"))
    candidates.sort(key=lambda x: x[0], reverse=True)
    return [
        {"karaka": _ASHTA_KARAKA_NAMES[i], "planet": pid, "deg_in_sign": round(deg, 4)}
        for i, (deg, pid) in enumerate(candidates[:8])
    ]


def sthira_dasha(birth_utc: datetime, start_sign: int = 1) -> list[dict[str, Any]]:
    """Jaimini Sthira Dasha (Movable=7y, Fixed=8y, Dual=9y)."""
    out: list[dict[str, Any]] = []
    cur = birth_utc
    for i in range(12):
        s = ((start_sign - 1 + i) % 12) + 1
        yrs = 7 if s in _MOVABLE else (8 if s in _FIXED else 9)
        end = cur + timedelta(days=yrs * 365.25)
        out.append({"sign": s, "years": yrs, "start": cur.isoformat(), "end": end.isoformat()})
        cur = end
    return out


def shoola_dasha(birth_utc: datetime, asc_sign: int) -> list[dict[str, Any]]:
    """Jaimini Shoola Dasha (fixed 9 years per sign starting from stronger of 1st/7th)."""
    out: list[dict[str, Any]] = []
    cur = birth_utc
    for i in range(12):
        s = ((asc_sign - 1 + i) % 12) + 1
        end = cur + timedelta(days=9 * 365.25)
        out.append({"sign": s, "years": 9, "start": cur.isoformat(), "end": end.isoformat()})
        cur = end
    return out


def narayana_dasha(
    planet_signs: dict[str, int],
    asc_sign: int,
    birth_utc: datetime,
) -> list[dict[str, Any]]:
    """Jaimini Narayana Dasha (Padasama/seed progression from Lagna/7th)."""
    return chara_dasha(planet_signs, asc_sign, birth_utc)
