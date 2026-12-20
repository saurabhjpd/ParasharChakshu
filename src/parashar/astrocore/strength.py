"""Planetary strength & functional analysis: Ashtakavarga, Maitri, Avasthas, Shadbala (FR-902..906)."""

from __future__ import annotations

from typing import Any

from parashar.astrocore.source2_tables import AVASTHA_SHAYANADI_12
from parashar.contracts.panchang import SIGN_LORD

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
_REQUIRED_SHADBALA_RUPAS = {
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
    planet_houses: dict[str, list[int]] = {p: [] for p in GRAHAS_7}
    for h, lord in lords_by_house.items():
        planet_houses[lord].append(h)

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


def _drik_aspect_virupas(aspecting: str, angle: float) -> float:
    """Classical Parashari Drishti (BPHS Ch. 26) in Virupas (0..60) for angular separation 0..360."""
    a = angle % 360.0
    if a < 30.0 or a > 300.0:
        return 0.0
    if a < 60.0:
        val = (a - 30.0) / 2.0
    elif a < 90.0:
        val = 15.0 + (a - 60.0)
    elif a < 120.0:
        val = 45.0 - (a - 90.0) / 2.0
    elif a < 150.0:
        val = 30.0 - (a - 120.0)
    elif a < 180.0:
        val = (a - 150.0) * 2.0
    else:
        val = (300.0 - a) / 2.0
    # Special full aspects (60 virupas)
    if aspecting == "MA" and (90.0 <= a <= 120.0 or 210.0 <= a <= 240.0):
        val = max(val, 45.0 if (a < 100.0 or a > 230.0) else 60.0)
    elif aspecting == "JU" and (120.0 <= a <= 150.0 or 240.0 <= a <= 270.0):
        val = max(val, 45.0 if (a < 130.0 or a > 260.0) else 60.0)
    elif aspecting == "SA" and (60.0 <= a <= 90.0 or 270.0 <= a <= 300.0):
        val = max(val, 45.0 if (a < 70.0 or a > 290.0) else 60.0)
    return max(0.0, min(60.0, val))


def shadbala_summary(
    planets: list[dict[str, Any]],
    asc_sign: int,
) -> dict[str, dict[str, Any]]:
    """Compute classical 6-fold Shadbala (BPHS Ch. 27) in Virupas and Rupas (FR-906)."""
    pmap = {p["id"]: p for p in planets if p["id"] in GRAHAS_7}
    sun_lon = float(pmap["SU"]["longitude"]) if "SU" in pmap else 0.0
    moon_lon = float(pmap["MO"]["longitude"]) if "MO" in pmap else 0.0
    paksha_deg = abs(((moon_lon - sun_lon + 180.0) % 360.0) - 180.0)
    benefics = {"JU", "VE", "MO"} if paksha_deg > 72.0 else {"JU", "VE"}

    out: dict[str, dict[str, Any]] = {}
    for pid in GRAHAS_7:
        p = pmap[pid]
        lon = float(p["longitude"])
        sign = int(p["sign"])
        deg = lon % 30.0

        # 1. Sthana Bala = Uchcha + Saptavargaja (dignity proxy) + Ojayugma + Kendradi + Drekkana
        debil_deg = (_EXALT_DEG[pid] + 180.0) % 360.0
        arc_from_debil = abs(((lon - debil_deg + 180.0) % 360.0) - 180.0)
        uchcha = round(arc_from_debil / 3.0, 2)  # 0..60 virupas

        dig_v = {
            "EXALTED": 45.0,
            "MOOLATRIKONA": 45.0,
            "OWN": 30.0,
            "DEBILITATED": 2.0,
        }.get(p["dignity"] or "", 15.0)
        saptavargaja = dig_v * 2.5 + (30.0 if p.get("vargottama") else 0.0)
        is_odd_sign = sign % 2 == 1
        ojayugma = (
            15.0
            if (pid in ("MO", "VE") and not is_odd_sign)
            or (pid not in ("MO", "VE") and is_odd_sign)
            else 0.0
        )
        h = int(p["house_whole"])
        kendradi = 60.0 if h in (1, 4, 7, 10) else (30.0 if h in (2, 5, 8, 11) else 15.0)
        drek_part = int(deg // 10.0)
        drekkana = (
            15.0
            if (
                (pid in ("SU", "MA", "JU") and drek_part == 0)
                or (pid in ("MO", "VE") and drek_part == 1)
                or (pid in ("ME", "SA") and drek_part == 2)
            )
            else 0.0
        )
        sthana = round(uchcha + saptavargaja + ojayugma + kendradi + drekkana, 2)

        # 2. Dig Bala: continuous house arc from weakest house (0..60 virupas)
        best_h = _DIG_BEST_HOUSE[pid]
        weakest_h = ((best_h + 5) % 12) + 1
        dist_from_weak = min((h - weakest_h) % 12, (weakest_h - h) % 12)
        dig = round(dist_from_weak * 10.0, 2)

        # 3. Kala Bala: Paksha Bala + diurnal/nocturnal bonus (BPHS Ch. 27)
        paksha_raw = paksha_deg / 3.0  # 0..60 virupas
        if pid in ("JU", "VE", "MO"):
            paksha_bala = paksha_raw
        elif pid == "ME":
            paksha_bala = paksha_raw
        else:
            paksha_bala = 60.0 - paksha_raw
        diurnal_bonus = 30.0 if pid in ("SU", "JU", "VE") else (30.0 if pid == "ME" else 15.0)
        kala = round(paksha_bala + diurnal_bonus, 2)

        # 4. Chesta Bala: luminaries use Ayana/Paksha; tara-grahas use motion state
        if pid == "SU":
            cheshta = uchcha
        elif pid == "MO":
            cheshta = round(paksha_raw, 2)
        else:
            cheshta = 60.0 if p.get("retrograde") else 30.0

        # 5. Naisargika Bala (exact BPHS constant)
        naisargika = _NAISARGIKA_BALA[pid]

        # 6. Drik Bala: net benefic minus malefic Parashari Drishti / 4
        drik_sum = 0.0
        for other_id in GRAHAS_7:
            if other_id == pid:
                continue
            other_lon = float(pmap[other_id]["longitude"])
            sep = (lon - other_lon) % 360.0
            asp = _drik_aspect_virupas(other_id, sep)
            drik_sum += (asp / 4.0) if other_id in benefics else -(asp / 4.0)
        drik = round(drik_sum, 2)

        total_virupas = round(sthana + dig + kala + cheshta + naisargika + drik, 2)
        rupas = round(total_virupas / 60.0, 2)
        req = _REQUIRED_SHADBALA_RUPAS[pid]
        # Classical Ishta / Kashta Phala = sqrt(Uchcha * Chesta) and sqrt((60-Uchcha) * (60-Chesta))
        ishta = round((max(0.0, uchcha) * max(0.0, cheshta)) ** 0.5, 2)
        kashta = round((max(0.0, 60.0 - uchcha) * max(0.0, 60.0 - cheshta)) ** 0.5, 2)
        out[pid] = {
            "sthana": sthana,
            "sthana_components": {
                "uchcha": uchcha,
                "saptavargaja": round(saptavargaja, 2),
                "ojayugma": ojayugma,
                "kendradi": kendradi,
                "drekkana": drekkana,
            },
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
            "validation_status": "CLASSICAL_PARTIAL_PENDING_PYJHORA_ORACLE",
        }
    return out


_RASHI_MULTIPLIERS = (7, 10, 8, 4, 10, 5, 7, 8, 9, 5, 11, 12)
_GRAHA_MULTIPLIERS = {"SU": 5, "MO": 5, "MA": 8, "ME": 5, "JU": 10, "VE": 7, "SA": 5}
_KAKSHYA_LORDS = ("SA", "JU", "MA", "SU", "VE", "ME", "MO", "AS")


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
            i1, i2 = s1 - 1, s2 - 1
            o1, o2 = s1 in occupied, s2 in occupied
            if not o1 and not o2:
                mn = min(arr[i1], arr[i2])
                arr[i1], arr[i2] = mn, mn
            elif o1 and not o2:
                if arr[i2] < arr[i1]:
                    arr[i2] = 0
                else:
                    arr[i2] = arr[i1]
            elif o2 and not o1:
                if arr[i1] < arr[i2]:
                    arr[i1] = 0
                else:
                    arr[i1] = arr[i2]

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
