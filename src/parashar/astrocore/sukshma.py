"""Sukshma Ganita: Upagrahas, Gandanta, Pushkara, Mrityu Bhaga, Bhrigu Bindu, Yogi, SBC, Balarishta (FR-1008..1010, FR-1016, FR-1017, FR-1020)."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from parashar.astrocore.vargas import navamsa_sign
from parashar.contracts.panchang import GANA, NADI, YONI
from parashar.contracts.zodiac import DASHA_ORDER, NAKSHATRAS

# Pushkara Navamsa signs/parts (20' each -> 1..9 per sign) by element
_PUSHKARA_NAVAMSA_PARTS: dict[int, tuple[int, ...]] = {
    0: (7, 9),  # Fire (1,5,9): 7th & 9th navamsa
    1: (3, 5),  # Earth (2,6,10): 3rd & 5th
    2: (6, 8),  # Air (3,7,11): 6th & 8th
    3: (1, 3),  # Water (4,8,12): 1st & 3rd
}
_PUSHKARA_BHAGA_DEG = {
    1: 21,
    2: 14,
    3: 18,
    4: 8,
    5: 19,
    6: 9,
    7: 24,
    8: 11,
    9: 23,
    10: 14,
    11: 19,
    12: 9,
}
# Mrityu Bhaga degrees per planet across signs 1..12 (standard Phaladeepika / Jataka Parijata)
_MRITYU_BHAGA: dict[str, tuple[int, ...]] = {
    "SU": (20, 9, 12, 6, 8, 24, 16, 17, 22, 2, 3, 23),
    "MO": (26, 12, 13, 25, 24, 11, 26, 14, 13, 25, 5, 12),
    "MA": (19, 28, 25, 23, 29, 28, 14, 21, 2, 15, 11, 6),
    "ME": (15, 14, 13, 12, 8, 18, 20, 10, 21, 22, 7, 5),
    "JU": (19, 29, 12, 27, 6, 4, 13, 10, 17, 11, 15, 28),
    "VE": (28, 15, 11, 17, 10, 13, 4, 6, 27, 12, 29, 19),
    "SA": (10, 4, 7, 9, 12, 16, 3, 18, 28, 14, 13, 15),
}
_NAK_DEITIES = (
    "Ashwini Kumaras",
    "Yama",
    "Agni",
    "Brahma",
    "Soma",
    "Rudra",
    "Aditi",
    "Brihaspati",
    "Sarpa",
    "Pitris",
    "Bhaga",
    "Aryaman",
    "Savitr",
    "Tvastar",
    "Vayu",
    "Indragni",
    "Mitra",
    "Indra",
    "Nirriti",
    "Apah",
    "Vishvedevas",
    "Vishnu",
    "Vasus",
    "Varuna",
    "Aja Ekapada",
    "Ahir Budhnya",
    "Pushan",
)
_NAK_DIRECTIONS = ("East", "South", "West", "North")


def upagrahas(
    sunrise_utc: str | None,
    sunset_utc: str | None,
    weekday_mon0: int,
    asc_lon: float,
    sun_lon: float,
) -> dict[str, Any]:
    """Compute Upagrahas: Gulika, Mandi, Yamaghantaka, Kala, Mrityu, Ardhaprahara (FR-1008)."""
    # Aprakasha Grahas from Sun longitude (classical formulas)
    dhuma = (sun_lon + 133.3333) % 360.0
    vyatipata = (360.0 - dhuma) % 360.0
    parivesha = (vyatipata + 180.0) % 360.0
    indrachapa = (360.0 - parivesha) % 360.0
    upaketu = (indrachapa + 16.6667) % 360.0

    # Day-eighth slots for Gulika (Saturn's part) by Sun=0..Sat=6 weekday
    sun0 = (weekday_mon0 + 1) % 7
    gulika_slot = {0: 7, 1: 6, 2: 5, 3: 4, 4: 3, 5: 2, 6: 1}[sun0]
    yam_slot = {0: 5, 1: 4, 2: 3, 3: 2, 4: 1, 5: 7, 6: 6}[sun0]
    kala_slot = {0: 1, 1: 7, 2: 6, 3: 5, 4: 4, 5: 3, 6: 2}[sun0]
    mrityu_slot = {0: 3, 1: 2, 2: 1, 3: 7, 4: 6, 5: 5, 6: 4}[sun0]
    ardha_slot = {0: 4, 1: 3, 2: 2, 3: 1, 4: 7, 5: 6, 6: 5}[sun0]

    def slot_lon(slot: int) -> float:
        # Approximate Ascendant advance (~15 deg/hr) across 8 daytime slots from sunrise
        if sunrise_utc and sunset_utc:
            hrs = (
                datetime.fromisoformat(sunset_utc) - datetime.fromisoformat(sunrise_utc)
            ).total_seconds() / 3600.0
        else:
            hrs = 12.0
        return (asc_lon + ((slot - 1) * (hrs / 8.0) * 15.0)) % 360.0

    gulika_lon = slot_lon(gulika_slot)
    return {
        "gulika": {"longitude": round(gulika_lon, 4), "sign": int(gulika_lon // 30) + 1},
        "mandi": {"longitude": round(gulika_lon, 4), "sign": int(gulika_lon // 30) + 1},
        "yamaghantaka": {
            "longitude": round(slot_lon(yam_slot), 4),
            "sign": int(slot_lon(yam_slot) // 30) + 1,
        },
        "kala": {
            "longitude": round(slot_lon(kala_slot), 4),
            "sign": int(slot_lon(kala_slot) // 30) + 1,
        },
        "mrityu": {
            "longitude": round(slot_lon(mrityu_slot), 4),
            "sign": int(slot_lon(mrityu_slot) // 30) + 1,
        },
        "ardhaprahara": {
            "longitude": round(slot_lon(ardha_slot), 4),
            "sign": int(slot_lon(ardha_slot) // 30) + 1,
        },
        "aprakasha": {
            "dhuma": round(dhuma, 4),
            "vyatipata": round(vyatipata, 4),
            "parivesha": round(parivesha, 4),
            "indrachapa": round(indrachapa, 4),
            "upaketu": round(upaketu, 4),
        },
    }


def sensitive_points(planets: list[dict[str, Any]], asc_lon: float) -> dict[str, Any]:
    """Gandanta, Pushkara, Mrityu Bhaga, 64th Navamsa, 22nd Drekkana, Bhrigu Bindu, Yogi (FR-1009, FR-1010)."""
    pmap = {p["id"]: p for p in planets}
    gandanta: list[str] = []
    pushkara_navamsa: list[str] = []
    pushkara_bhaga: list[str] = []
    mrityu_bhaga: list[str] = []

    for pid in ("SU", "MO", "MA", "ME", "JU", "VE", "SA", "RA", "KE"):
        lon = float(pmap[pid]["longitude"])
        sign = int(lon // 30) + 1
        deg = lon % 30.0
        # Gandanta: last 3°20' of water signs (4,8,12) or first 3°20' of fire signs (1,5,9)
        if (sign in (4, 8, 12) and deg >= 26.6667) or (sign in (1, 5, 9) and deg <= 3.3333):
            gandanta.append(pid)
        nav_part = int(deg // (30.0 / 9.0)) + 1
        if nav_part in _PUSHKARA_NAVAMSA_PARTS[(sign - 1) % 4]:
            pushkara_navamsa.append(pid)
        if abs(deg - _PUSHKARA_BHAGA_DEG[sign]) <= 0.5:
            pushkara_bhaga.append(pid)
        if pid in _MRITYU_BHAGA and abs(deg - _MRITYU_BHAGA[pid][sign - 1]) <= 0.5:
            mrityu_bhaga.append(pid)

    asc_d9 = navamsa_sign(asc_lon)
    navamsa_64th_sign = (asc_d9 + 3) % 12 + 1  # 4th from D9 Lagna (64th navamsa)
    drekkana_22nd_sign = (int(asc_lon // 30) + 7) % 12 + 1  # 8th sign (22nd drekkana / Khara)

    # Bhrigu Bindu: midpoint of Rahu and Moon
    ra_lon = float(pmap["RA"]["longitude"])
    mo_lon = float(pmap["MO"]["longitude"])
    bhrigu_bindu = (ra_lon + ((mo_lon - ra_lon) % 360.0) / 2.0) % 360.0

    # Yogi, Avayogi, Sahayogi from (Sun + Moon + 93°20')
    su_lon = float(pmap["SU"]["longitude"])
    yogi_pt = (su_lon + mo_lon + 93.333333) % 360.0
    yogi_nak = int(yogi_pt // (360.0 / 27.0))
    yogi_lord = DASHA_ORDER[yogi_nak % 9]
    avayogi_lord = DASHA_ORDER[(yogi_nak + 5) % 9]

    return {
        "gandanta": gandanta,
        "pushkara_navamsa": pushkara_navamsa,
        "pushkara_bhaga": pushkara_bhaga,
        "mrityu_bhaga": mrityu_bhaga,
        "navamsa_64th_sign": navamsa_64th_sign,
        "drekkana_22nd_sign": drekkana_22nd_sign,
        "bhrigu_bindu": {"longitude": round(bhrigu_bindu, 4), "sign": int(bhrigu_bindu // 30) + 1},
        "yogi": {
            "point_longitude": round(yogi_pt, 4),
            "yogi_lord": yogi_lord,
            "avayogi_lord": avayogi_lord,
        },
    }


def balarishta_check(planets: list[dict[str, Any]], asc_sign: int) -> dict[str, Any]:
    """Balarishta and Arishta-Bhanga protective cancellations (FR-1020, R-03 safe)."""
    pmap = {p["id"]: p for p in planets}
    mo_h = pmap["MO"]["house_whole"]
    arishta_signals: list[str] = []
    if mo_h in (6, 8, 12):
        arishta_signals.append(f"Moon in Dusthana house {mo_h}")
    if any(pmap[m]["house_whole"] in (1, 7) for m in ("SA", "MA", "RA")):
        arishta_signals.append("Malefic influence on Lagna/7th axis")

    bhanga_signals: list[str] = []
    if pmap["JU"]["house_whole"] in (1, 4, 5, 7, 9, 10):
        bhanga_signals.append(f"Jupiter in Kendra/Trikona house {pmap['JU']['house_whole']}")
    if pmap["MO"]["dignity"] in ("EXALTED", "OWN") or pmap["MO"]["sign"] == pmap["JU"]["sign"]:
        bhanga_signals.append("Strong/Jupiter-associated Moon")

    return {
        "arishta_indicators": arishta_signals,
        "arishta_bhanga_protections": bhanga_signals,
        "protected": bool(bhanga_signals),
    }


def sarvatobhadra_vedha(natal_nakshatra: int, transit_nakshatras: dict[str, int]) -> dict[str, Any]:
    """Sarvatobhadra Chakra (SBC) nakshatra Vedha check (FR-1016)."""
    # Simplified 28-nakshatra / 27-nakshatra diagonal & straight Vedha offsets
    vedha_offsets = (0, 6, 13, 20)
    obstructed = []
    for body, tn in transit_nakshatras.items():
        if body in ("SA", "MA", "RA", "KE", "SU") and (
            (tn - natal_nakshatra) % 27 in vedha_offsets
        ):
            obstructed.append({"body": body, "transit_nakshatra": tn})
    return {"natal_nakshatra": natal_nakshatra, "sbc_vedha_hits": obstructed}


def nakshatra_metadata(nakshatra: int) -> dict[str, Any]:
    """Full 27-Nakshatra metadata (FR-1017)."""
    idx = nakshatra - 1
    return {
        "number": nakshatra,
        "name": {"en": NAKSHATRAS[idx][0], "hi": NAKSHATRAS[idx][1]},
        "lord": DASHA_ORDER[idx % 9],
        "deity": _NAK_DEITIES[idx],
        "gana": GANA[idx],
        "yoni": YONI[idx],
        "nadi": NADI[idx],
        "direction": _NAK_DIRECTIONS[idx % 4],
    }
