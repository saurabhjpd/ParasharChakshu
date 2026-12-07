"""Planetary strength & functional analysis: Ashtakavarga, Maitri, Avasthas, Shadbala (FR-902..906)."""

from __future__ import annotations

from typing import Any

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
        elif any(h in (6, 8, 12) for h in hs) and not has_trikona:
            role = "MALEFIC"
        elif has_dusthana and not has_trikona:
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


def shadbala_summary(
    planets: list[dict[str, Any]],
    asc_sign: int,
) -> dict[str, dict[str, Any]]:
    """Compute 6-fold Shadbala summary in Virupas and Rupas (FR-906)."""
    pmap = {p["id"]: p for p in planets if p["id"] in GRAHAS_7}
    out: dict[str, dict[str, Any]] = {}
    for pid in GRAHAS_7:
        p = pmap[pid]
        dig_score = {
            "EXALTED": 60.0,
            "MOOLATRIKONA": 45.0,
            "OWN": 30.0,
            "DEBILITATED": 5.0,
        }.get(p["dignity"] or "", 20.0)
        sthana = dig_score + (30.0 if p["vargottama"] else 0.0) + 30.0

        h = int(p["house_whole"])
        best_h = _DIG_BEST_HOUSE[pid]
        dist_from_best = min((h - best_h) % 12, (best_h - h) % 12)
        dig = max(0.0, 60.0 - dist_from_best * 10.0)

        cheshta = 60.0 if p["retrograde"] else 30.0
        kala = 45.0 if pid in ("SU", "JU", "VE") else 35.0
        naisargika = _NAISARGIKA_BALA[pid]
        drik = 20.0
        total_virupas = round(sthana + dig + kala + cheshta + naisargika + drik, 2)
        rupas = round(total_virupas / 60.0, 2)
        req = _REQUIRED_SHADBALA_RUPAS[pid]
        ishta = round((sthana + cheshta) / 2.0, 2)
        kashta = round(max(0.0, 60.0 - ishta), 2)
        out[pid] = {
            "sthana": sthana,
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
        }
    return out
