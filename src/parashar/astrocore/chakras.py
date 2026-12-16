"""Traditional Vedic Chakras & Tithi Pravesh: Kota, Ghata, Shoola, Pancha Pakshi."""

from __future__ import annotations

from typing import Any

from parashar.astrocore.forecast import jd_to_utc
from parashar.contracts.panchang import SIGN_LORD
from parashar.contracts.ports import EphemerisConfig, EphemerisPort

_GHATA_BY_MOON_SIGN: dict[int, dict[str, Any]] = {
    1: {"ghata_rashi": 1, "ghata_vara": "Sunday", "ghata_tithi": (1, 6, 11)},
    2: {"ghata_rashi": 6, "ghata_vara": "Saturday", "ghata_tithi": (5, 10, 15)},
    3: {"ghata_rashi": 11, "ghata_vara": "Monday", "ghata_tithi": (2, 7, 12)},
    4: {"ghata_rashi": 5, "ghata_vara": "Wednesday", "ghata_tithi": (2, 7, 12)},
    5: {"ghata_rashi": 10, "ghata_vara": "Saturday", "ghata_tithi": (3, 8, 13)},
    6: {"ghata_rashi": 12, "ghata_vara": "Saturday", "ghata_tithi": (5, 10, 15)},
    7: {"ghata_rashi": 4, "ghata_vara": "Thursday", "ghata_tithi": (4, 9, 14)},
    8: {"ghata_rashi": 2, "ghata_vara": "Friday", "ghata_tithi": (1, 6, 11)},
    9: {"ghata_rashi": 8, "ghata_vara": "Friday", "ghata_tithi": (3, 8, 13)},
    10: {"ghata_rashi": 4, "ghata_vara": "Tuesday", "ghata_tithi": (4, 9, 14)},
    11: {"ghata_rashi": 9, "ghata_vara": "Thursday", "ghata_tithi": (3, 8, 13)},
    12: {"ghata_rashi": 11, "ghata_vara": "Friday", "ghata_tithi": (5, 10, 15)},
}

_BIRDS = ("Vulture", "Owl", "Crow", "Cock", "Peacock")


def kota_chakra(planet_naks: dict[str, int], moon_nakshatra: int) -> dict[str, Any]:
    """Kota Chakra fortress zones (Stambha, Madhya, Prakara, Bahya) counted from Moon Nakshatra."""
    zones: dict[str, list[str]] = {"Stambha": [], "Madhya": [], "Prakara": [], "Bahya": []}
    for pid, nak in planet_naks.items():
        dist = (nak - moon_nakshatra) % 27
        if dist < 4:
            zones["Stambha"].append(pid)
        elif dist < 11:
            zones["Madhya"].append(pid)
        elif dist < 18:
            zones["Prakara"].append(pid)
        else:
            zones["Bahya"].append(pid)
    kota_swami = SIGN_LORD[((moon_nakshatra - 1) * 12 // 27) % 12]
    return {"moon_nakshatra": moon_nakshatra, "kota_swami": kota_swami, "zones": zones}


def ghata_chakra(moon_sign: int) -> dict[str, Any]:
    """Classical Ghata Chakra (inauspicious Rashi, Vara, Tithi for natal Moon sign)."""
    return {"moon_sign": moon_sign, **_GHATA_BY_MOON_SIGN[moon_sign]}


def pancha_pakshi(moon_nakshatra: int, is_shukla: bool = True) -> dict[str, Any]:
    """Pancha Pakshi (5-Bird) birth bird from Moon Nakshatra and Paksha."""
    idx = (moon_nakshatra - 1) // 6 if is_shukla else (4 - ((moon_nakshatra - 1) // 6)) % 5
    bird = _BIRDS[idx % 5]
    return {
        "birth_bird": bird,
        "paksha": "SHUKLA" if is_shukla else "KRISHNA",
        "activities": ("Rule", "Eat", "Walk", "Sleep", "Die"),
    }


def tithi_pravesh_jd(
    eph: EphemerisPort,
    config: EphemerisConfig,
    natal_sun_lon: float,
    natal_moon_lon: float,
    birth_jd: float,
    age_years: int,
) -> dict[str, Any]:
    """Compute annual Tithi Pravesh (lunar-solar angle return) JD and UTC."""
    natal_elong = (natal_moon_lon - natal_sun_lon) % 360.0
    approx_jd = birth_jd + age_years * 354.367
    # Search +-20 days around approx lunar year
    best_jd = approx_jd
    best_err = 999.0
    for off in range(-20, 21):
        jd = approx_jd + off
        lons = eph.longitudes([jd], config, ["SU", "MO"])
        el = (lons["MO"][0] - lons["SU"][0]) % 360.0
        err = abs(((el - natal_elong + 180.0) % 360.0) - 180.0)
        if err < best_err:
            best_err = err
            best_jd = jd
    return {
        "age_years": age_years,
        "tithi_pravesh_utc": jd_to_utc(best_jd).isoformat(),
        "natal_elongation_deg": round(natal_elong, 2),
    }
