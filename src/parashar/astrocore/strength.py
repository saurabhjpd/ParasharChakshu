"""Planetary strength & functional analysis: Ashtakavarga, Maitri, Avasthas, Shadbala (FR-902..906)."""

from __future__ import annotations

import math
from typing import Any

from parashar.astrocore.source2_tables import AVASTHA_SHAYANADI_12
from parashar.contracts.panchang import SIGN_LORD, whole_sign_lordships
from parashar.contracts.ports import EphemerisConfig, EphemerisPort

GRAHAS_7 = ("SU", "MO", "MA", "ME", "JU", "VE", "SA")

# Naisargika (natural) friendship: +1 Friend, 0 Neutral, -1 Enemy (BPHS Ch. 3)
_NATURAL_FRIENDS: dict[str, set[str]] = {
    "SU": {"MO", "MA", "JU"},
    "MO": {"SU", "ME"},
    "MA": {"SU", "MO", "JU"},
    "ME": {"SU", "VE"},
    "JU": {"SU", "MO", "MA"},
    "VE": {"ME", "SA"},
    "SA": {"ME", "VE"},
}
_NATURAL_ENEMIES: dict[str, set[str]] = {
    "SU": {"VE", "SA"},
    "MO": set(),
    "MA": {"ME"},
    "ME": {"MO"},
    "JU": {"ME", "VE"},
    "VE": {"SU", "MO"},
    "SA": {"SU", "MO", "MA"},
}

# Classical Parashari Bhinna Ashtakavarga benefic house offsets (1..12) from each contributor.
# Totals: SU=48, MO=49, MA=39, ME=54, JU=56, VE=52, SA=39 -> SAV = 337 bindus.
_BAV_TABLES: dict[str, dict[str, tuple[int, ...]]] = {
    "SU": {
        "SU": (1, 2, 4, 7, 8, 9, 10, 11),
        "MO": (3, 6, 10, 11),
        "MA": (1, 2, 4, 7, 8, 9, 10, 11),
        "ME": (3, 5, 6, 9, 10, 11, 12),
        "JU": (5, 6, 9, 11),
        "VE": (6, 7, 12),
        "SA": (1, 2, 4, 7, 8, 9, 10, 11),
        "AS": (3, 4, 6, 10, 11, 12),
    },
    "MO": {
        "SU": (3, 6, 7, 8, 10, 11),
        "MO": (1, 3, 6, 7, 10, 11),
        "MA": (2, 3, 5, 6, 9, 10, 11),
        "ME": (1, 3, 4, 5, 7, 8, 10, 11),
        "JU": (1, 4, 7, 8, 10, 11, 12),
        "VE": (3, 4, 5, 7, 9, 10, 11),
        "SA": (3, 5, 6, 11),
        "AS": (3, 6, 10, 11),
    },
    "MA": {
        "SU": (3, 5, 6, 10, 11),
        "MO": (3, 6, 11),
        "MA": (1, 2, 4, 7, 8, 10, 11),
        "ME": (3, 5, 6, 11),
        "JU": (6, 10, 11, 12),
        "VE": (6, 8, 11, 12),
        "SA": (1, 4, 7, 8, 9, 10, 11),
        "AS": (1, 3, 6, 10, 11),
    },
    "ME": {
        "SU": (5, 6, 9, 11, 12),
        "MO": (2, 4, 6, 8, 10, 11),
        "MA": (1, 2, 4, 7, 8, 9, 10, 11),
        "ME": (1, 3, 5, 6, 9, 10, 11, 12),
        "JU": (6, 8, 11, 12),
        "VE": (1, 2, 3, 4, 5, 8, 9, 11),
        "SA": (1, 2, 4, 7, 8, 9, 10, 11),
        "AS": (1, 2, 4, 6, 8, 10, 11),
    },
    "JU": {
        "SU": (1, 2, 3, 4, 7, 8, 9, 10, 11),
        "MO": (2, 5, 7, 9, 11),
        "MA": (1, 2, 4, 7, 8, 10, 11),
        "ME": (1, 2, 4, 5, 6, 9, 10, 11),
        "JU": (1, 2, 3, 4, 7, 8, 10, 11),
        "VE": (2, 5, 6, 9, 10, 11),
        "SA": (3, 5, 6, 12),
        "AS": (1, 2, 4, 5, 6, 7, 9, 10, 11),
    },
    "VE": {
        "SU": (8, 11, 12),
        "MO": (1, 2, 3, 4, 5, 8, 9, 11, 12),
        "MA": (3, 5, 6, 9, 11, 12),
        "ME": (3, 5, 6, 9, 11),
        "JU": (5, 8, 9, 10, 11),
        "VE": (1, 2, 3, 4, 5, 8, 9, 10, 11),
        "SA": (3, 4, 5, 8, 9, 10, 11),
        "AS": (1, 2, 3, 4, 5, 8, 9, 11),
    },
    "SA": {
        "SU": (1, 2, 4, 7, 8, 10, 11),
        "MO": (3, 6, 11),
        "MA": (3, 5, 6, 10, 11, 12),
        "ME": (6, 8, 9, 10, 11, 12),
        "JU": (5, 6, 11, 12),
        "VE": (6, 11, 12),
        "SA": (3, 5, 6, 11),
        "AS": (1, 3, 4, 6, 10, 11),
    },
}

_NAISARGIKA_BALA = {
    "SU": 60.0,
    "MO": 51.43,
    "VE": 42.86,
    "JU": 34.29,
    "ME": 25.71,
    "MA": 17.14,
    "SA": 8.57,
}
REQUIRED_SHADBALA_RUPAS = {
    "SU": 6.5,
    "MO": 6.0,
    "MA": 5.0,
    "ME": 7.0,
    "JU": 6.5,
    "VE": 5.5,
    "SA": 5.0,
}
# Digbala strongest house (1..12)
_DIG_BEST_HOUSE = {"JU": 1, "ME": 1, "MO": 4, "VE": 4, "SA": 7, "SU": 10, "MA": 10}


def panchadha_maitri(planet_signs: dict[str, int]) -> dict[str, dict[str, str]]:
    """5-fold compound friendship matrix (FR-902): ADHI_MITRA | MITRA | SAMA | SHATRU | ADHI_SHATRU."""
    out: dict[str, dict[str, str]] = {}
    for p1 in GRAHAS_7:
        row: dict[str, str] = {}
        s1 = planet_signs[p1]
        for p2 in GRAHAS_7:
            if p1 == p2:
                continue
            nat = 1 if p2 in _NATURAL_FRIENDS[p1] else (-1 if p2 in _NATURAL_ENEMIES[p1] else 0)
            dist = (planet_signs[p2] - s1) % 12 + 1
            tat = 1 if dist in (2, 3, 4, 10, 11, 12) else -1
            score = nat + tat
            row[p2] = {
                2: "ADHI_MITRA",
                1: "MITRA",
                0: "SAMA",
                -1: "SHATRU",
                -2: "ADHI_SHATRU",
            }[score]
        out[p1] = row
    return out


def functional_nature(lagna_sign: int) -> dict[str, dict[str, Any]]:
    """Lagna-specific functional nature, Maraka, and Badhaka classification (FR-903)."""
    lords_by_house: dict[int, str] = {h: SIGN_LORD[(lagna_sign + h - 2) % 12] for h in range(1, 13)}
    planet_houses = whole_sign_lordships(lagna_sign)

    # Badhaka house: 11th for movable (1,4,7,10), 9th for fixed (2,5,8,11), 7th for dual (3,6,9,12)
    mod3 = (lagna_sign - 1) % 3
    badhaka_house = {0: 11, 1: 9, 2: 7}[mod3]
    badhaka_lord = lords_by_house[badhaka_house]

    res: dict[str, dict[str, Any]] = {}
    for p in GRAHAS_7:
        hs = planet_houses[p]
        has_kendra = any(h in (4, 7, 10) for h in hs)
        has_trikona = any(h in (1, 5, 9) for h in hs)
        has_dusthana = any(h in (3, 6, 8, 11, 12) for h in hs)
        if has_kendra and has_trikona and 1 not in hs:
            role = "YOGAKARAKA"
        elif has_trikona and not any(h in (6, 8, 12) for h in hs):
            role = "BENEFIC"
        elif (
            any(h in (6, 8, 12) for h in hs) and not has_trikona or has_dusthana and not has_trikona
        ):
            role = "MALEFIC"
        else:
            role = "NEUTRAL"
        res[p] = {
            "houses": hs,
            "role": role,
            "maraka": any(h in (2, 7) for h in hs),
            "badhaka": p == badhaka_lord,
        }
    return res


def avasthas(sign: int, deg_in_sign: float, dignity: str | None) -> dict[str, str]:
    """Baladi and Jagradadi planetary Avasthas (FR-904)."""
    idx = min(4, int(deg_in_sign // 6.0))
    states = ("BALA", "KUMARA", "YUVA", "VRIDDHA", "MRITA")
    baladi = states[idx] if sign % 2 == 1 else states[4 - idx]
    if dignity in ("EXALTED", "OWN", "MOOLATRIKONA"):
        jagradadi = "JAGRATA"
    elif dignity == "DEBILITATED":
        jagradadi = "SUSHUPTA"
    else:
        jagradadi = "SWAPNA"
    return {"baladi": baladi, "jagradadi": jagradadi}


def contributor_bindu(target: str, contributor: str, origin: int, destination: int) -> bool:
    """One unreduced prastara mark, before summing contributors into BAV."""
    if origin not in range(1,13) or destination not in range(1,13):
        raise ValueError("BAV needs one-based signs")
    return (destination-origin)%12+1 in _BAV_TABLES[target][contributor]


def ashtakavarga(asc_sign: int, planet_signs: dict[str, int]) -> dict[str, Any]:
    """Compute Bhinna Ashtakavarga (BAV) and Sarvashtakavarga (SAV) across signs 1..12 (FR-905)."""
    locs = {p: planet_signs[p] for p in GRAHAS_7}
    locs["AS"] = asc_sign
    bav: dict[str, list[int]] = {}
    for target in GRAHAS_7:
        counts = [0] * 12
        for contrib, offsets in _BAV_TABLES[target].items():
            base = locs[contrib]
            for off in offsets:
                sign_idx = (base + off - 2) % 12
                counts[sign_idx] += 1
        bav[target] = counts

    sav = [sum(bav[p][i] for p in GRAHAS_7) for i in range(12)]
    return {"bav": bav, "sav": sav, "total_sav": sum(sav)}


_EXALT_DEG = {
    "SU": 10.0,  # Aries 10
    "MO": 33.0,  # Taurus 3
    "MA": 298.0,  # Capricorn 28
    "ME": 165.0,  # Virgo 15
    "JU": 95.0,  # Cancer 5
    "VE": 357.0,  # Pisces 27
    "SA": 200.0,  # Libra 20
}

# Saptavargaja (BPHS Ch. 27): the seven vargas and the virupas per compound relationship.
_SAPTAVARGA = (1, 2, 3, 7, 9, 12, 30)
_SAPTAVARGAJA_VIRUPAS = {
    "ADHI_MITRA": 22.5,
    "MITRA": 15.0,
    "SAMA": 7.5,
    "SHATRU": 3.75,
    "ADHI_SHATRU": 1.875,
}
# Drekkana Bala (BPHS Ch. 27): male planets in the 1st, female in the 2nd, neuter in the 3rd.
_DREKKANA_PART = {"SU": 0, "MA": 0, "JU": 0, "MO": 1, "VE": 1, "ME": 2, "SA": 2}
# Planetary disc diameters used by Yuddha Bala (BPHS Ch. 27; same table as PyJHora).
_DISC_DIAMETER = {"MA": 9.4, "ME": 6.6, "JU": 190.4, "VE": 16.6, "SA": 158.0}
# Weekday index 0 = Sunday .. 6 = Saturday -> lord.
_WEEKDAY_LORD = ("SU", "MO", "MA", "ME", "JU", "VE", "SA")
# Ahargana epoch used for Abda and Masa lords: B.V. Raman's Table I base as used by PyJHora
# 5.0.8 (`_days_elapsed_since_base(…, 1951, 174)`), expressed as a fixed Julian Day Number so
# that dates before 1951 use the same epoch (PyJHora's leap-year count drifts there).
_RAMAN_AHARGANA_JDN = 2433838
# Mean heliocentric longitudes, mean equinox of date (Meeus, Astronomical Algorithms, Table
# 31.A): (L0, rate per Julian century). Used for Cheshta Kendra (BPHS Ch. 27).
_MEAN_LONGITUDE = {
    "ME": (252.250906, 149474.0722491),
    "VE": (181.979801, 58519.2130302),
    "EARTH": (100.466457, 36000.7698278),
    "MA": (355.433000, 19141.6964471),
    "JU": (34.351519, 3036.3027748),
    "SA": (50.077444, 1223.5110686),
}
_BPHS_OBLIQUITY = 24.0  # BPHS uses 24 deg as the greatest declination (Kranti)


def _angdist(a: float, b: float) -> float:
    """Shortest arc between two longitudes, 0..180."""
    return abs(((a - b + 180.0) % 360.0) - 180.0)


def _drik_aspect_virupas(aspecting: str, angle: float) -> float:
    """Sphuta Drishti (BPHS Ch. 26) in Virupas for the arc aspecting -> aspected (0..360).

    Base curve for all planets plus the special additions: Saturn +45 in 60-90 and 270-300,
    Jupiter +30 in 120-150 and 240-270, Mars +15 in 90-120 and 210-240.
    """
    a = angle % 360.0
    if a < 30.0:
        val = 0.0
    elif a < 60.0:
        val = (a - 30.0) / 2.0
    elif a < 90.0:
        val = (a - 60.0) + 15.0
    elif a < 120.0:
        val = (120.0 - a) / 2.0 + 30.0
    elif a < 150.0:
        val = 150.0 - a
    elif a < 180.0:
        val = (a - 150.0) * 2.0
    elif a < 300.0:
        val = (300.0 - a) / 2.0
    else:
        val = 0.0
    if aspecting == "SA" and (60.0 <= a < 90.0 or 270.0 <= a < 300.0):
        val += 45.0
    elif aspecting == "JU" and (120.0 <= a < 150.0 or 240.0 <= a < 270.0):
        val += 30.0
    elif aspecting == "MA" and (90.0 <= a < 120.0 or 210.0 <= a < 240.0):
        val += 15.0
    return max(0.0, val)


def _shadbala_benefics(lons: dict[str, float]) -> set[str]:
    """Benefics for Paksha and Drik Bala: Jupiter, Venus, waxing Moon, well-associated Mercury.

    Mercury is benefic when alone or with more benefics than malefics in its sign, malefic with
    more malefics; on a tie the nearest co-tenant decides (same rule as PyJHora method 2).
    """
    waxing = (lons["MO"] - lons["SU"]) % 360.0 < 180.0
    ben = {"JU", "VE"} | ({"MO"} if waxing else set())
    me_sign = int(lons["ME"] // 30.0)
    mates = [g for g in GRAHAS_7 if g != "ME" and int(lons[g] // 30.0) == me_sign]
    b = sum(1 for g in mates if g in ben)
    m = len(mates) - b
    if b > m or (b == 0 and m == 0):
        ben.add("ME")
    elif b == m:
        nearest = min(mates, key=lambda g: _angdist(lons[g], lons["ME"]))
        if nearest in ben:
            ben.add("ME")
    return ben


def _saptavargaja(
    pid: str, lon: float, maitri: dict[str, dict[str, str]]
) -> tuple[float, dict[str, float]]:
    """Saptavargaja Bala (BPHS Ch. 27) with the compound (Panchadha) relationship."""
    from parashar.astrocore.vargas import varga_sign
    from parashar.contracts.dignity import MOOLATRIKONA

    parts: dict[str, float] = {}
    for d in _SAPTAVARGA:
        vs = int(lon // 30.0) + 1 if d == 1 else varga_sign(lon, d)
        lord = SIGN_LORD[vs - 1]
        mt = MOOLATRIKONA[pid]
        if d == 1 and vs == mt[0] and mt[1] <= lon % 30.0 < mt[2]:
            v = 45.0
        elif lord == pid:
            v = 30.0
        else:
            v = _SAPTAVARGAJA_VIRUPAS[maitri[pid][lord]]
        parts[f"D{d}"] = v
    return sum(parts.values()), parts


def _mean_longitudes_sidereal(jd_ut: float, ayanamsa: float) -> dict[str, float]:
    t = (jd_ut - 2451545.0) / 36525.0
    out = {k: (l0 + rate * t - ayanamsa) % 360.0 for k, (l0, rate) in _MEAN_LONGITUDE.items()}
    out["SU"] = (out.pop("EARTH") + 180.0) % 360.0
    return out


def _cheshta_tara(pid: str, true_lon: float, mean: dict[str, float]) -> float:
    """Cheshta Bala of Mars..Saturn: Cheshta Kendra = Seeghrochcha - (mean + true) / 2, /3."""
    if pid in ("ME", "VE"):
        seeghrochcha, madhya = mean[pid], mean["SU"]
    else:
        seeghrochcha, madhya = mean["SU"], mean[pid]
    avg = (madhya + true_lon) / 2.0
    if abs(madhya - true_lon) > 180.0:  # average across 0 deg Aries
        avg = (avg + 180.0) % 360.0
    return _angdist(seeghrochcha, avg) / 3.0


def _time_frame(events: list[tuple[float, str]], jd: float, lon_east: float) -> dict[str, Any]:
    """Sunrise before birth, day/night segment and nearest midnight from rise/set events."""
    ev = sorted(events)
    lmt_frac = (jd + 0.5 + lon_east / 360.0) % 1.0  # local mean time as fraction of day
    rises = [t for t, k in ev if k == "rise" and t <= jd]
    before = [(t, k) for t, k in ev if t <= jd]
    after = [(t, k) for t, k in ev if t > jd]
    frame: dict[str, Any] = {"polar_fallback": False}
    if rises and before and after:
        frame["sunrise"] = max(rises)
        start, kind = before[-1]
        end = after[0][0]
        frame["is_day"] = kind == "rise"
        frame["seg_start"], frame["seg_end"] = start, end
    else:  # no rise/set nearby (polar day/night): use 06:00-18:00 local mean time
        frame["polar_fallback"] = True
        frame["sunrise"] = jd - ((lmt_frac - 0.25) % 1.0)
        frame["is_day"] = 0.25 <= lmt_frac < 0.75
        frame["seg_start"] = jd - ((lmt_frac - (0.25 if frame["is_day"] else 0.75)) % 1.0)
        frame["seg_end"] = frame["seg_start"] + 0.5
    mids = [
        (t + ev[i + 1][0]) / 2.0
        for i, (t, k) in enumerate(ev[:-1])
        if k == "set" and ev[i + 1][1] == "rise"
    ]
    if mids:
        frame["hours_from_midnight"] = min(12.0, min(abs(jd - m) for m in mids) * 24.0)
    else:
        frame["hours_from_midnight"] = min(lmt_frac, 1.0 - lmt_frac) * 24.0
    return frame


def _kala_and_cheshta(
    lons: dict[str, float],
    benefics: set[str],
    jd_ut: float,
    lon_east: float,
    ayanamsa: float,
    events: list[tuple[float, str]],
) -> tuple[dict[str, dict[str, float]], dict[str, float], dict[str, Any]]:
    """Kala Bala sub-components (without Yuddha) and Cheshta Bala, BPHS Ch. 27."""
    frame = _time_frame(events, jd_ut, lon_east)
    elong = _angdist(lons["MO"], lons["SU"])
    sunrise = float(frame["sunrise"])
    # Vara day = local (mean-time) civil date of the sunrise before birth (day starts at sunrise).
    jdn = int((sunrise + 0.5 + lon_east / 360.0) // 1)
    weekday = (jdn + 1) % 7
    ah = jdn - _RAMAN_AHARGANA_JDN
    abda_lord = _WEEKDAY_LORD[(3 * (ah // 360) + 3) % 7]
    masa_lord = _WEEKDAY_LORD[(2 * (ah // 30) + 3) % 7]
    vara_lord = _WEEKDAY_LORD[weekday]
    hora_n = int(((jd_ut - sunrise) * 24.0) // 1)
    hora_lord = _WEEKDAY_LORD[(weekday + 5 * hora_n) % 7]
    seg_len = float(frame["seg_end"]) - float(frame["seg_start"])
    third = min(2, int(3.0 * (jd_ut - float(frame["seg_start"])) / seg_len)) if seg_len else 0
    tri_lord = (("ME", "SU", "SA") if frame["is_day"] else ("MO", "VE", "MA"))[third]
    diva = min(60.0, float(frame["hours_from_midnight"]) * 5.0)
    mean = _mean_longitudes_sidereal(jd_ut, ayanamsa)

    kala: dict[str, dict[str, float]] = {}
    cheshta: dict[str, float] = {}
    for pid in GRAHAS_7:
        if pid == "ME":
            nath = 60.0
        elif pid in ("SU", "JU", "VE"):
            nath = diva
        else:
            nath = 60.0 - diva
        paksha = elong / 3.0 if pid in benefics else 60.0 - elong / 3.0
        trop = math.radians((lons[pid] + ayanamsa) % 360.0)
        kranti = math.degrees(math.asin(math.sin(math.radians(_BPHS_OBLIQUITY)) * math.sin(trop)))
        if pid == "ME":
            ayana = (24.0 + abs(kranti)) * 1.25
        elif pid in ("MO", "SA"):
            ayana = (24.0 - kranti) * 1.25
        else:
            ayana = (24.0 + kranti) * 1.25
        kala[pid] = {
            "nathonnatha": round(nath, 2),
            "paksha": round(paksha, 2),
            "tribhaga": 60.0 if pid in ("JU", tri_lord) else 0.0,
            "abda": 15.0 if pid == abda_lord else 0.0,
            "masa": 30.0 if pid == masa_lord else 0.0,
            "vara": 45.0 if pid == vara_lord else 0.0,
            "hora": 60.0 if pid == hora_lord else 0.0,
            "ayana": round(ayana, 2),
            "yuddha": 0.0,
        }
        # BPHS: the Sun's Cheshta Bala is its Ayana Bala and the Moon's is its Paksha Bala.
        if pid == "SU":
            cheshta[pid] = round(ayana, 2)
        elif pid == "MO":
            cheshta[pid] = round(paksha, 2)
        else:
            cheshta[pid] = round(_cheshta_tara(pid, lons[pid], mean), 2)
    meta = {
        "vara_lord": vara_lord,
        "hora_lord": hora_lord,
        "abda_lord": abda_lord,
        "masa_lord": masa_lord,
        "tribhaga_lord": tri_lord,
        "is_day_birth": bool(frame["is_day"]),
        "sunrise_fallback_lmt": bool(frame["polar_fallback"]),
    }
    return kala, cheshta, meta


def _birth_context(
    kundali: Any, eph: EphemerisPort, config: EphemerisConfig | None
) -> tuple[float, float, float, float, float, list[tuple[float, str]]]:
    man = kundali.manifest
    jd_ut = float(man["time"]["jd_ut"])
    lat = float(man["input"]["latitude"])
    lon_east = float(man["input"]["longitude"])
    cfg = config or EphemerisConfig(
        ayanamsa=str(man["config"].get("ayanamsa", "LAHIRI")),
        node=str(man["config"].get("node", "MEAN")),
    )
    ayanamsa = eph.ayanamsa_value(jd_ut, cfg)
    asc_lon = float(kundali.lagna["longitude"])
    mc_lon = float(eph.midheaven(jd_ut, lon_east, cfg))
    events = eph.sun_rise_set(jd_ut - 1.5, jd_ut + 1.5, lat, lon_east)
    return jd_ut, lon_east, ayanamsa, asc_lon, mc_lon, events


def shadbala_summary(
    planets: list[dict[str, Any]],
    asc_sign: int,
    *,
    kundali: Any = None,
    eph: EphemerisPort | None = None,
    config: EphemerisConfig | None = None,
) -> dict[str, dict[str, Any]]:
    """Classical 6-fold Shadbala (BPHS Ch. 27) in Virupas and Rupas (FR-906).

    Sthana (Uchcha, exact Saptavargaja, Ojhayugma, Kendradi, Drekkana), Naisargika and Drik
    Bala need only the planets. Dig, Kala (Nathonnatha, Paksha, Tribhaga, Abda, Masa, Vara,
    Hora, Ayana, Yuddha) and Cheshta Bala need the birth moment: pass ``kundali`` (from
    ``compute_kundali``) and ``eph``. Without them the earlier approximations are used for
    Dig, Kala and Cheshta and ``validation_status`` says so.
    """
    pmap = {p["id"]: p for p in planets if p["id"] in GRAHAS_7}
    lons = {pid: float(pmap[pid]["longitude"]) % 360.0 for pid in GRAHAS_7}
    signs = {pid: int(lons[pid] // 30.0) + 1 for pid in GRAHAS_7}
    maitri = panchadha_maitri(signs)
    benefics = _shadbala_benefics(lons)
    elong = _angdist(lons["MO"], lons["SU"])

    full = kundali is not None and eph is not None
    kala_parts: dict[str, dict[str, float]] = {}
    cheshta_full: dict[str, float] = {}
    meta: dict[str, Any] = {}
    asc_lon = mc_lon = 0.0
    if kundali is not None and eph is not None:
        jd_ut, lon_east, ayanamsa, asc_lon, mc_lon, events = _birth_context(kundali, eph, config)
        kala_parts, cheshta_full, meta = _kala_and_cheshta(
            lons, benefics, jd_ut, lon_east, ayanamsa, events
        )

    sthana_c: dict[str, dict[str, float]] = {}
    svb_parts: dict[str, dict[str, float]] = {}
    dig_v: dict[str, float] = {}
    for pid in GRAHAS_7:
        lon = lons[pid]
        sign = signs[pid]
        uchcha = round(_angdist(lon, (_EXALT_DEG[pid] + 180.0) % 360.0) / 3.0, 2)
        svb, svb_parts[pid] = _saptavargaja(pid, lon, maitri)
        nav_sign = int((lon * 9.0) // 30.0) % 12 + 1  # BPHS Navamsa: continuous from Aries
        female = pid in ("MO", "VE")
        ojha = sum(15.0 for s in (sign, nav_sign) if (s % 2 == 0) == female)
        h = (sign - asc_sign) % 12 + 1
        kendradi = 60.0 if h in (1, 4, 7, 10) else (30.0 if h in (2, 5, 8, 11) else 15.0)
        drekkana = 15.0 if int((lon % 30.0) // 10.0) == _DREKKANA_PART[pid] else 0.0
        sthana_c[pid] = {
            "uchcha": uchcha,
            "saptavargaja": round(svb, 3),
            "ojayugma": ojha,
            "kendradi": kendradi,
            "drekkana": drekkana,
        }
        if full:
            weak = {
                "SU": mc_lon + 180.0,
                "MA": mc_lon + 180.0,
                "MO": mc_lon,
                "VE": mc_lon,
                "ME": asc_lon + 180.0,
                "JU": asc_lon + 180.0,
                "SA": asc_lon,
            }[pid] % 360.0
            dig_v[pid] = round(_angdist(lon, weak) / 3.0, 2)
        else:
            best_h = _DIG_BEST_HOUSE[pid]
            weakest_h = ((best_h + 5) % 12) + 1
            hw = int(pmap[pid].get("house_whole") or h)
            dig_v[pid] = round(min((hw - weakest_h) % 12, (weakest_h - hw) % 12) * 10.0, 2)

    if full:  # Yuddha Bala: Mars..Saturn within 1 deg (BPHS Ch. 27)
        tara = ("MA", "ME", "JU", "VE", "SA")
        pre = {
            g: sum(sthana_c[g].values())
            + dig_v[g]
            + sum(v for k, v in kala_parts[g].items() if k not in ("ayana", "yuddha"))
            for g in tara
        }
        for i, a in enumerate(tara):
            for b in tara[i + 1 :]:
                if _angdist(lons[a], lons[b]) > 1.0:
                    continue
                y = abs(pre[a] - pre[b]) / abs(_DISC_DIAMETER[a] - _DISC_DIAMETER[b])
                win, lose = (a, b) if pre[a] >= pre[b] else (b, a)
                kala_parts[win]["yuddha"] = round(kala_parts[win]["yuddha"] + y, 2)
                kala_parts[lose]["yuddha"] = round(kala_parts[lose]["yuddha"] - y, 2)

    out: dict[str, dict[str, Any]] = {}
    for pid in GRAHAS_7:
        p = pmap[pid]
        sc = sthana_c[pid]
        uchcha = sc["uchcha"]
        sthana = round(sum(sc.values()), 2)
        dig = dig_v[pid]

        if full:
            kala = round(sum(kala_parts[pid].values()), 2)
            cheshta = cheshta_full[pid]
        else:  # legacy approximation (no birth moment): Paksha + fixed diurnal bonus
            paksha_raw = elong / 3.0
            paksha_bala = paksha_raw if pid in ("JU", "VE", "MO", "ME") else 60.0 - paksha_raw
            diurnal_bonus = 30.0 if pid in ("SU", "JU", "VE", "ME") else 15.0
            kala = round(paksha_bala + diurnal_bonus, 2)
            if pid == "SU":
                cheshta = uchcha
            elif pid == "MO":
                cheshta = round(paksha_raw, 2)
            else:
                cheshta = 60.0 if p.get("retrograde") else 30.0

        naisargika = _NAISARGIKA_BALA[pid]

        # Drik Bala: (sum of benefic aspects - sum of malefic aspects) / 4
        drik_sum = 0.0
        for other_id in GRAHAS_7:
            if other_id == pid:
                continue
            asp = _drik_aspect_virupas(other_id, (lons[pid] - lons[other_id]) % 360.0)
            drik_sum += asp if other_id in benefics else -asp
        drik = round(drik_sum / 4.0, 2)

        total_virupas = round(sthana + dig + kala + cheshta + naisargika + drik, 2)
        rupas = round(total_virupas / 60.0, 2)
        req = REQUIRED_SHADBALA_RUPAS[pid]
        # Ishta / Kashta Phala (BPHS Ch. 30): sqrt(Uchcha * Cheshta), sqrt of the complements
        ch_c = max(0.0, min(60.0, cheshta))
        ishta = round((max(0.0, uchcha) * ch_c) ** 0.5, 2)
        kashta = round((max(0.0, 60.0 - uchcha) * (60.0 - ch_c)) ** 0.5, 2)
        row: dict[str, Any] = {
            "sthana": sthana,
            "sthana_components": sc,
            "saptavargaja_by_varga": svb_parts[pid],
            "dig": dig,
            "kala": kala,
            "cheshta": cheshta,
            "naisargika": naisargika,
            "drik": drik,
            "total_virupas": total_virupas,
            "rupas": rupas,
            "required_rupas": req,
            "strong": rupas >= req,
            "ishta_phala": ishta,
            "kashta_phala": kashta,
            "benefic_for_bala": pid in benefics,
            "validation_status": (
                "BPHS_CH27_FULL_PYJHORA_CROSSCHECKED"
                if full
                else "PARTIAL_NO_BIRTH_MOMENT_DIG_KALA_CHESHTA_APPROX"
            ),
        }
        if full:
            row["kala_components"] = kala_parts[pid]
            row["kala_lords"] = meta
        out[pid] = row
    return out


_RASHI_MULTIPLIERS = (7, 10, 8, 4, 10, 5, 7, 8, 9, 5, 11, 12)
_GRAHA_MULTIPLIERS = {"SU": 5, "MO": 5, "MA": 8, "ME": 5, "JU": 10, "VE": 7, "SA": 5}
_KAKSHYA_LORDS = ("SA", "JU", "MA", "SU", "VE", "ME", "MO", "AS")


def ekadhipatya_pair(a: int, b: int, occ_a: bool, occ_b: bool) -> tuple[int, int]:
    """Ekadhipatya Shodhana for one pair of signs owned by the same planet (Santhanam rules).

    Applied after Trikona Shodhana to the pairs owned by Mars, Venus, Mercury, Jupiter and
    Saturn (Cancer and Leo are excluded). Both occupied: no change. Both unoccupied: equal ->
    both 0, unequal -> both become the smaller. One occupied: if the values are equal or the
    occupied sign has more, the unoccupied sign becomes 0; if the occupied sign has fewer, the
    unoccupied sign is reduced to the occupied sign's value.
    """
    if occ_a and occ_b:
        return a, b
    if not occ_a and not occ_b:
        if a == b:
            return 0, 0
        mn = min(a, b)
        return mn, mn
    occ, free = (a, b) if occ_a else (b, a)
    free = 0 if occ >= free else occ
    return (occ, free) if occ_a else (free, occ)


def shodhana_and_pinda(
    bav: dict[str, list[int]], planet_signs: dict[str, int]
) -> dict[str, dict[str, Any]]:
    """Trikona Shodhana, Ekadhipatya Shodhana, and Sodhya Pinda per planet (FR-1005)."""
    occupied = set(planet_signs.values())
    dual_sign_pairs = ((1, 8), (2, 7), (3, 6), (9, 12), (10, 11))
    out: dict[str, dict[str, Any]] = {}

    for pid in GRAHAS_7:
        arr = list(bav[pid])
        # 1. Trikona Shodhana: subtract min of each trine group (0,4,8), (1,5,9), (2,6,10), (3,7,11)
        for base in range(4):
            idxs = (base, base + 4, base + 8)
            mn = min(arr[i] for i in idxs)
            for i in idxs:
                arr[i] -= mn

        # 2. Ekadhipatya Shodhana: dual-owned signs
        for s1, s2 in dual_sign_pairs:
            arr[s1 - 1], arr[s2 - 1] = ekadhipatya_pair(
                arr[s1 - 1], arr[s2 - 1], s1 in occupied, s2 in occupied
            )

        rashi_pinda = sum(arr[i] * _RASHI_MULTIPLIERS[i] for i in range(12))
        graha_pinda = sum(arr[planet_signs[p] - 1] * _GRAHA_MULTIPLIERS[p] for p in GRAHAS_7)
        out[pid] = {
            "reduced": arr,
            "rashi_pinda": rashi_pinda,
            "graha_pinda": graha_pinda,
            "sodhya_pinda": rashi_pinda + graha_pinda,
        }
    return out


def kakshya_for(longitude: float) -> dict[str, Any]:
    """Kakshya (1..8, 3°45' each) and its ruler SA..AS for a sidereal longitude (FR-1006)."""
    deg_in_sign = longitude % 30.0
    idx = min(7, int(deg_in_sign // 3.75))
    return {"kakshya": idx + 1, "lord": _KAKSHYA_LORDS[idx], "deg_in_sign": round(deg_in_sign, 4)}


def compute_avasthas(planets: list[dict[str, Any]]) -> dict[str, dict[str, str]]:
    """Compute Baladi, Jagradadi, and Deeptadi Avasthas (BPHS Ch. 45)."""
    baladi_odd = ("BALA", "KUMARA", "YUVA", "VRIDDHA", "MRITA")
    baladi_even = ("MRITA", "VRIDDHA", "YUVA", "KUMARA", "BALA")
    out: dict[str, dict[str, str]] = {}
    for p in planets:
        pid = str(p["id"])
        if pid not in GRAHAS_7:
            continue
        sign = int(p["sign"])
        deg = float(p["longitude"]) % 30.0
        seg = min(4, int(deg // 6.0))
        baladi = (baladi_odd if sign % 2 == 1 else baladi_even)[seg]

        dig = str(p.get("dignity") or "NEUTRAL")
        if dig in ("EXALTED", "OWN_SIGN"):
            jag = "JAGRATA"
        elif dig in ("FRIEND", "NEUTRAL"):
            jag = "SWAPNA"
        else:
            jag = "SUSHUPTA"

        if dig == "EXALTED":
            deept = "DEEPTA"
        elif dig == "OWN_SIGN":
            deept = "SWASTHA"
        elif dig == "FRIEND":
            deept = "MUDITA"
        elif dig == "NEUTRAL":
            deept = "SHANTA"
        elif bool(p.get("combust")):
            deept = "VIKALA"
        elif dig == "DEBILITATED":
            deept = "KHALA"
        else:
            deept = "DUKHI"

        # Lajjitadi (6-fold, BPHS Ch. 45 / Source 2 Ava6)
        house_num = int(p.get("house") or 1)
        if bool(p.get("combust")):
            lajjitadi = "Kshobhita"
        elif dig in ("EXALTED", "MOOLATRIKONA", "OWN_SIGN"):
            lajjitadi = "Garvita"
        elif dig in ("ENEMY", "DEBILITATED"):
            lajjitadi = "Trishita" if sign in (4, 8, 12) else "Kshudhita"
        elif house_num == 5 and pid in ("SU", "MA", "SA"):
            lajjitadi = "Lajjita"
        else:
            lajjitadi = "Mudita"

        # Shayanadi (12-fold, BPHS Ch. 45 / Source 2 Ava12)
        p_idx = GRAHAS_7.index(pid) + 1
        nak = int(float(p["longitude"]) // (360.0 / 27.0)) + 1
        nav = int(deg // (30.0 / 9.0)) + 1
        shay_idx = ((nak * p_idx * nav + house_num) % 12) or 12
        shayanadi = AVASTHA_SHAYANADI_12[shay_idx]

        out[pid] = {
            "baladi": baladi,
            "jagradadi": jag,
            "deeptadi": deept,
            "lajjitadi": lajjitadi,
            "shayanadi": shayanadi,
        }
    return out


def compute_bhava_bala(
    asc_sign: int,
    lords_by_house: dict[int, str],
    shadbala: dict[str, dict[str, Any]],
    sav: list[int],
) -> dict[int, dict[str, Any]]:
    """Compute Bhava Bala composite (Bhavadhipati + Bhava-Digbala + SAV support)."""
    dig_peak = {
        1: 1,
        2: 1,
        3: 3,
        4: 4,
        5: 5,
        6: 6,
        7: 7,
        8: 8,
        9: 9,
        10: 10,
        11: 11,
        12: 12,
    }
    out: dict[int, dict[str, Any]] = {}
    for h in range(1, 13):
        lord = lords_by_house[h]
        lord_ratio = float(shadbala[lord]["rupas"]) / float(shadbala[lord]["required_rupas"])
        sav_pts = int(sav[(asc_sign + h - 2) % 12])
        dig_bonus = 0.15 if dig_peak[h] in (1, 4, 7, 10) else 0.05
        score = round(min(1.5, 0.55 * lord_ratio + 0.35 * (sav_pts / 28.0) + dig_bonus), 3)
        tier = "STRONG" if score >= 0.95 else ("MODERATE" if score >= 0.72 else "WEAK")
        out[h] = {"lord": lord, "sav": sav_pts, "score": score, "tier": tier}
    return out


_YUDDHA_PLANETS = ("MA", "ME", "JU", "VE", "SA")
_YUDDHA_BRIGHTNESS = {"VE": 5, "JU": 4, "MA": 3, "ME": 2, "SA": 1}
_SIGN_LORDS_12: tuple[str, ...] = (
    "MA",
    "VE",
    "ME",
    "MO",
    "SU",
    "ME",
    "VE",
    "MA",
    "JU",
    "SA",
    "SA",
    "JU",
)


def compute_graha_yuddha(planets: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    """Detect Planetary War (Graha Yuddha, <= 1 deg) among MA/ME/JU/VE/SA."""
    pmap = {p["id"]: p for p in planets if p["id"] in _YUDDHA_PLANETS}
    res: dict[str, dict[str, Any]] = {
        pid: {"in_war": False, "result": "NONE", "opponent": None, "separation_deg": None}
        for pid in GRAHAS_7
    }
    ids = list(pmap.keys())
    for i in range(len(ids)):
        for j in range(i + 1, len(ids)):
            a, b = ids[i], ids[j]
            la, lb = float(pmap[a]["longitude"]), float(pmap[b]["longitude"])
            diff = abs(la - lb) % 360.0
            sep = min(diff, 360.0 - diff)
            if sep <= 1.0:
                lat_a = float(pmap[a].get("latitude", 0.0))
                lat_b = float(pmap[b].get("latitude", 0.0))
                if abs(lat_a - lat_b) > 1e-4:
                    winner, loser = (a, b) if lat_a > lat_b else (b, a)
                else:
                    winner, loser = (
                        (a, b) if _YUDDHA_BRIGHTNESS[a] >= _YUDDHA_BRIGHTNESS[b] else (b, a)
                    )
                res[winner] = {
                    "in_war": True,
                    "result": "WINNER",
                    "opponent": loser,
                    "separation_deg": round(sep, 4),
                }
                res[loser] = {
                    "in_war": True,
                    "result": "LOSER",
                    "opponent": winner,
                    "separation_deg": round(sep, 4),
                }
    return res


def moon_paksha(su_lon: float, mo_lon: float) -> str:
    """Return qualitative Moon Paksha strength without duplicating Shadbala."""
    diff = (mo_lon - su_lon) % 360.0
    if 60.0 <= diff <= 180.0:
        return "SHUKLA_STRONG"
    if diff < 60.0:
        return "SHUKLA_EARLY"
    if diff <= 240.0:
        return "KRISHNA_EARLY"
    return "KRISHNA_DARK"


def compute_dispositor_graph(planets: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    """Build sign-dispositor & Nakshatra-lord relationships plus cycle detection."""
    pmap = {p["id"]: p for p in planets}
    out: dict[str, dict[str, Any]] = {}
    for pid, p in pmap.items():
        sign = int(p["sign"])
        disp = _SIGN_LORDS_12[sign - 1]
        dp = pmap.get(disp, p)
        nak = int(p.get("nakshatra", 1))
        nak_lord = ("KE", "VE", "SU", "MO", "MA", "RA", "JU", "SA", "ME")[(nak - 1) % 9]
        np_obj = pmap.get(nak_lord, p)

        # Cycle detection up to 9 steps
        visited = {pid}
        cur = disp
        in_cycle = False
        for _ in range(9):
            if cur in visited:
                in_cycle = cur == pid
                break
            visited.add(cur)
            if cur not in pmap:
                break
            cur = _SIGN_LORDS_12[int(pmap[cur]["sign"]) - 1]

        out[pid] = {
            "dispositor": disp,
            "dispositor_house": int(dp["house_whole"]),
            "dispositor_dignity": str(dp.get("dignity") or "NEUTRAL"),
            "dispositor_cycle": in_cycle,
            "nakshatra_lord": nak_lord,
            "nakshatra_lord_house": int(np_obj["house_whole"]),
        }
    return out


def compute_badhakesh(asc_sign: int, planets: list[dict[str, Any]]) -> dict[str, Any]:
    """Identify Badhakesh (11th for Chara, 9th for Sthira, 7th for Dwiswabhava Lagna)."""
    mod = (asc_sign - 1) % 3
    if mod == 0:
        b_house, m_name = 11, "CHARA"
    elif mod == 1:
        b_house, m_name = 9, "STHIRA"
    else:
        b_house, m_name = 7, "DWISWABHAVA"
    b_sign = ((asc_sign + b_house - 2) % 12) + 1
    b_lord = _SIGN_LORDS_12[b_sign - 1]
    bp = next((p for p in planets if p["id"] == b_lord), None)
    return {
        "lord": b_lord,
        "house": int(bp["house_whole"]) if bp else b_house,
        "badha_bhava": b_house,
        "modality": m_name,
    }


def detect_parivartana(asc_sign: int, planets: list[dict[str, Any]]) -> dict[str, Any]:
    """Classify mutual sign exchanges (Parivartana) into Maha, Khala, and Dainya."""
    pmap = {p["id"]: p for p in planets if p["id"] in GRAHAS_7}
    lords_by_house = {h: _SIGN_LORDS_12[((asc_sign + h - 2) % 12)] for h in range(1, 13)}
    house_of_lord: dict[str, list[int]] = {g: [] for g in GRAHAS_7}
    for h, lord in lords_by_house.items():
        house_of_lord[lord].append(h)

    exchanges: list[dict[str, Any]] = []
    maha = khala = dainya = False
    ids = list(pmap.keys())
    for i in range(len(ids)):
        for j in range(i + 1, len(ids)):
            a, b = ids[i], ids[j]
            sa, sb = int(pmap[a]["sign"]), int(pmap[b]["sign"])
            if _SIGN_LORDS_12[sa - 1] == b and _SIGN_LORDS_12[sb - 1] == a:
                ha, hb = int(pmap[a]["house_whole"]), int(pmap[b]["house_whole"])
                involved = set(house_of_lord[a] + house_of_lord[b] + [ha, hb])
                if involved & {6, 8, 12}:
                    kind = "DAINYA"
                    dainya = True
                elif 3 in involved:
                    kind = "KHALA"
                    khala = True
                else:
                    kind = "MAHA"
                    maha = True
                exchanges.append({"planets": [a, b], "houses": [ha, hb], "type": kind})
    return {"maha": maha, "khala": khala, "dainya": dainya, "exchanges": exchanges}
