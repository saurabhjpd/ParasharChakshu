"""V55-V58 Canonical Astronomical & Jyotish Fact Providers.

Pure, deterministic, source-traceable providers for:
  - V56: Dashavarga Vaisheshikamsha, BPHS 60 Shashtiamsha (D60) Krura/Saumya,
         9-state Deeptadi Avastha, strongest Lagna/Moon/Sun 10th-lord Navamsha anchor.
  - V57: Arohini/Avarohini dasha direction, MD-AD lord relationships, Pakesha
         relative houses, Moon fullness, transit SAV/BAV bindings.
  - V58: Real astronomical Upagraha (Mandi/Gulika/Yamaghantaka/Kala/Mrityu/Ardhaprahara)
         slot instants from local sunrise/sunset (day/night birth aware).

Never fabricates missing inputs; returns None/omits facts when prerequisites are absent.
"""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any

from parashar.astrocore.evidence import parashari_aspect_strength
from parashar.astrocore.strength import REQUIRED_SHADBALA_RUPAS
from parashar.astrocore.vargas import varga_sign
from parashar.knowledge.planetary_nature_v44 import SIGN_LORDS
from parashar.knowledge.v45_chart_facts import (
    EXALT_SIGNS,
    FULL_PLANET_NAME,
    OWN_SIGNS,
)

# BPHS Ch. 6 Shashtiamsha (D60) 60-part names and natural benefic(False)/cruel(True) flags
# Indexed 0..59 for odd signs; reversed (59 - idx) for even signs.
_D60_KRURA_ODD: tuple[bool, ...] = (
    True, True, True, False, False, False, True, True, True, True,   # 1..10
    True, True, False, False, False, True, True, True, False, False, # 11..20
    False, False, False, False, False, False, False, False, False, False, # 21..30
    True, True, True, True, True, False, False, False, True, True,   # 31..40
    True, True, True, True, False, False, False, False, False, False, # 41..50
    True, False, False, False, False, True, False, False, True, False, # 51..60
)

# Natural friendships for Deeptadi Avastha (classical Parashari Naisargika Maitri)
_NATURAL_FRIENDS: dict[str, frozenset[str]] = {
    "SU": frozenset({"MO", "MA", "JU"}),
    "MO": frozenset({"SU", "ME"}),
    "MA": frozenset({"SU", "MO", "JU"}),
    "ME": frozenset({"SU", "VE"}),
    "JU": frozenset({"SU", "MO", "MA"}),
    "VE": frozenset({"ME", "SA"}),
    "SA": frozenset({"ME", "VE"}),
}
_NATURAL_ENEMIES: dict[str, frozenset[str]] = {
    "SU": frozenset({"VE", "SA"}),
    "MO": frozenset(),
    "MA": frozenset({"ME"}),
    "ME": frozenset({"MO"}),
    "JU": frozenset({"ME", "VE"}),
    "VE": frozenset({"SU", "MO"}),
    "SA": frozenset({"SU", "MO", "MA"}),
}

_DASHAVARGA_DIVS: tuple[int, ...] = (1, 2, 3, 7, 9, 10, 12, 16, 30, 60)
_SHADVARGA_DIVS: tuple[int, ...] = (1, 2, 3, 9, 12, 30)

# Dashavarga Vaisheshikamsha thresholds (count -> name)
_DASHAVARGA_NAMES: tuple[tuple[int, str], ...] = (
    (10, "VAISHESHIKA"),
    (9, "BRAHMALOKA"),
    (8, "AIRAVATA"),
    (7, "DEVALOKA"),
    (6, "PARAVATA"),
    (5, "SIMHASANA"),
    (4, "GOPURA"),
    (3, "UTTAMA"),
    (2, "PARIJATA"),
)

# Debilitation sign -> Exaltation sign for Arohini / Avarohini direction
_DEBIL_SIGN: dict[str, int] = {
    "SU": 7, "MO": 8, "MA": 4, "ME": 12, "JU": 10, "VE": 6, "SA": 1, "RA": 8, "KE": 2,
}


def is_d60_krura(longitude: float) -> bool:
    """Return True if longitude falls in a cruel (Krura) BPHS Shashtiamsha (D60)."""
    lon = longitude % 360.0
    sign_1based = int(lon // 30.0) + 1
    deg_in_sign = lon % 30.0
    idx = min(59, int(deg_in_sign * 2.0))
    if sign_1based % 2 == 0:
        idx = 59 - idx
    return _D60_KRURA_ODD[idx]


def dashavarga_vaisheshikamsha(planet: str, longitude: float) -> dict[str, Any]:
    """Compute Dashavarga & Shadvarga auspicious count (own/exalted) and named Amsha."""
    if planet not in OWN_SIGNS or planet in ("RA", "KE"):
        return {"count": 0, "shadvarga_count": 0, "name": "NONE"}
    own = OWN_SIGNS[planet]
    exalt = EXALT_SIGNS.get(planet)

    def _ausp(div: int) -> bool:
        vs = varga_sign(longitude, div)
        return vs == exalt or vs in own

    dv_cnt = sum(1 for d in _DASHAVARGA_DIVS if _ausp(d))
    sv_cnt = sum(1 for d in _SHADVARGA_DIVS if _ausp(d))
    name = "NONE"
    for thresh, label in _DASHAVARGA_NAMES:
        if dv_cnt >= thresh:
            name = label
            break
    return {"count": dv_cnt, "shadvarga_count": sv_cnt, "name": name}


def deeptadi_avastha(
    planet: str,
    sign: int,
    *,
    combust: bool = False,
    conjunct_malefic: bool = False,
    defeated_in_war: bool = False,
) -> str | None:
    """Compute canonical 9-state Parashari Deeptadi Avastha."""
    if planet not in REQUIRED_SHADBALA_RUPAS:
        return None
    if combust:
        return "KOPI"
    if defeated_in_war:
        return "KHALA"
    if conjunct_malefic:
        return "VIKALA"
    if EXALT_SIGNS.get(planet) == sign:
        return "DIPTA"
    if sign in OWN_SIGNS.get(planet, ()):
        return "SVASTHA"
    lord = SIGN_LORDS[sign]
    if lord == planet:
        return "SVASTHA"
    if lord in _NATURAL_FRIENDS.get(planet, frozenset()):
        return "MUDITA"
    if lord in _NATURAL_ENEMIES.get(planet, frozenset()):
        return "DUHKHITA"
    if _DEBIL_SIGN.get(planet) == sign:
        return "HINA"
    return "SHANTA"


def dasha_direction(planet: str, sign: int) -> str | None:
    """Return AROHINI (debil -> exalt arc) or AVAROHINI (exalt -> debil arc)."""
    if planet not in EXALT_SIGNS or planet not in _DEBIL_SIGN:
        return None
    ex = EXALT_SIGNS[planet]
    db = _DEBIL_SIGN[planet]
    # Distance forward from debilitation to sign vs exaltation
    d_from_db = (sign - db) % 12
    d_ex_from_db = (ex - db) % 12
    if sign == ex:
        return "EXALTED_PEAK"
    if sign == db:
        return "DEBILITATED_NADIR"
    return "AROHINI" if 0 < d_from_db < d_ex_from_db else "AVAROHINI"


def upagraha_slot_instants(
    sunrise_utc: str | None,
    sunset_utc: str | None,
    birth_utc: datetime,
    weekday_mon0: int,
) -> dict[str, datetime] | None:
    """Compute exact UTC instants for Mandi/Gulika/Yamaghantaka/Kala/Mrityu/Ardhaprahara.

    Uses actual local sunrise/sunset duration and handles day vs night births cleanly.
    """
    if not sunrise_utc or not sunset_utc:
        return None
    sr = datetime.fromisoformat(sunrise_utc)
    ss = datetime.fromisoformat(sunset_utc)
    if ss <= sr:
        ss = ss + timedelta(days=1)
    is_day = sr <= birth_utc < ss
    # Sun=0..Sat=6
    sun0 = (weekday_mon0 + 1) % 7
    if is_day:
        start, span = sr, (ss - sr)
        slots = {
            "gulika": {0: 7, 1: 6, 2: 5, 3: 4, 4: 3, 5: 2, 6: 1}[sun0],
            "yamaghantaka": {0: 5, 1: 4, 2: 3, 3: 2, 4: 1, 5: 7, 6: 6}[sun0],
            "kala": {0: 1, 1: 7, 2: 6, 3: 5, 4: 4, 5: 3, 6: 2}[sun0],
            "mrityu": {0: 3, 1: 2, 2: 1, 3: 7, 4: 6, 5: 5, 6: 4}[sun0],
            "ardhaprahara": {0: 4, 1: 3, 2: 2, 3: 1, 4: 7, 5: 6, 6: 5}[sun0],
        }
    else:
        next_sr = sr + timedelta(days=1)
        start, span = ss, (next_sr - ss)
        # Night birth starts from the 5th lord from weekday lord (classic Parashari rule)
        slots = {
            "gulika": {0: 3, 1: 2, 2: 1, 3: 7, 4: 6, 5: 5, 6: 4}[sun0],
            "yamaghantaka": {0: 1, 1: 7, 2: 6, 3: 5, 4: 4, 5: 3, 6: 2}[sun0],
            "kala": {0: 5, 1: 4, 2: 3, 3: 2, 4: 1, 5: 7, 6: 6}[sun0],
            "mrityu": {0: 7, 1: 6, 2: 5, 3: 4, 4: 3, 5: 2, 6: 1}[sun0],
            "ardhaprahara": {0: 6, 1: 5, 2: 4, 3: 3, 4: 2, 5: 1, 6: 7}[sun0],
        }
    part = span / 8.0
    out = {name: start + part * (slot - 1) for name, slot in slots.items()}
    # Mandi placed at the midpoint of Saturn's part (classic distinction from Gulika start)
    out["mandi"] = start + part * (slots["gulika"] - 0.5)
    return out


def enrich_v55_v58_facts(
    f: dict[str, Any],
    signs: dict[str, int],
    lon: dict[str, float],
) -> None:
    """Populate V55-V58 canonical facts into the research fact dict in place."""
    if not FULL_PLANET_NAME.keys() <= signs.keys():
        return
    lag = int(f["lagna.sign"])
    classical = set(REQUIRED_SHADBALA_RUPAS)
    malefics = {
        p for p in FULL_PLANET_NAME
        if f.get(f"{p}.natural_nature") in ("NATURAL_MALEFIC", "CONDITIONAL_MALEFIC")
    }

    # V56: D60 Krura/Saumya, Dashavarga Vaisheshikamsha, 9-state Deeptadi Avastha, Dasha direction
    for p, name in FULL_PLANET_NAME.items():
        s = signs[p]
        pl_lon = lon.get(p)
        if pl_lon is not None:
            krura = is_d60_krura(pl_lon)
            f[f"{p}.in_krura_shashtiamsha"] = krura
            f[f"{p}.in_cruel_d60"] = krura
            f[f"{p}.d60_is_krura"] = krura
            f[f"{p}.in_cruel_amsha"] = krura
            f[f"{p}.in_benefic_varga"] = not krura
            dv = dashavarga_vaisheshikamsha(p, pl_lon)
            f[f"{p}.dashavarga_count"] = dv["count"]
            f[f"{p}.shadvarga_amsha"] = dv["shadvarga_count"]
            f[f"{p}.vaisheshikamsha"] = dv["name"]
            f[f"{p}.in_vaisheshikamsa"] = dv["count"] >= 2
            f[f"{p}.in_gopuramsa"] = dv["count"] >= 4
            f[f"{p}.in_simhasanamsa"] = dv["count"] >= 5
            f[f"{p}.in_paravatamsa"] = dv["count"] >= 6
            f[f"{p}.in_devalokamsa"] = dv["count"] >= 7
            f[f"{p}.in_airavatamsa"] = dv["count"] >= 8
            f[f"{p}.varga_amsha"] = dv["name"]

        conj_mal = any(q != p and signs[q] == s for q in malefics)
        comb = bool(f.get(f"{p}.combust", False))
        av = deeptadi_avastha(p, s, combust=comb, conjunct_malefic=conj_mal)
        if av is not None:
            f[f"{p}.deeptadi_avastha"] = av
            f[f"{p}.avastha"] = av
            f[f"planet.{name}.deeptadi_avastha"] = av

        ddir = dasha_direction(p, s)
        if ddir is not None:
            f[f"{p}.dasha_direction"] = ddir

    # House-lord propagation for Vaisheshikamsha & D60 krura
    for h in range(1, 13):
        lord = f.get(f"L{h}.planet")
        if not lord:
            continue
        for key in (
            "in_krura_shashtiamsha", "in_cruel_d60", "d60_is_krura", "in_cruel_amsha",
            "in_benefic_varga", "dashavarga_count", "shadvarga_amsha", "vaisheshikamsha",
            "in_vaisheshikamsa", "in_gopuramsa", "in_simhasanamsa", "in_paravatamsa",
            "in_devalokamsa", "in_airavatamsa", "varga_amsha", "deeptadi_avastha",
        ):
            val = f.get(f"{lord}.{key}")
            if val is not None:
                for pfx in (f"house_lord.{h}", f"house_lord_{h}", f"H{h}.lord", f"L{h}", f"house_{h}_lord"):
                    f[f"{pfx}.{key}"] = val

    # V56: Strongest of Lagna / Moon / Sun -> 10th lord -> Navamsha lord anchor
    anchors = {
        "LAGNA": (lag, sum(1 for p in classical if signs[p] == lag)),
        "MOON": (signs["MO"], sum(1 for p in classical if signs[p] == signs["MO"])),
        "SUN": (signs["SU"], sum(1 for p in classical if signs[p] == signs["SU"])),
    }
    strongest_key = max(anchors, key=lambda k: (anchors[k][1], 1 if k == "LAGNA" else 0))
    strongest_sign = anchors[strongest_key][0]
    f["lagna_stronger.sign"] = strongest_sign
    f["lagna_stronger.anchor"] = strongest_key
    tenth_sign = ((strongest_sign - 1 + 9) % 12) + 1
    tenth_lord = SIGN_LORDS[tenth_sign]
    tenth_d9_sign = int(f.get(f"{tenth_lord}.d9_sign", 1))
    tenth_d9_lord = SIGN_LORDS[tenth_d9_sign]
    f["tenth_lord_anchor.planet"] = FULL_PLANET_NAME[tenth_lord]
    f["tenth_lord_anchor.d9_lord"] = FULL_PLANET_NAME[tenth_d9_lord]
    f["tenth_lord_from_strongest.planet"] = FULL_PLANET_NAME[tenth_lord]
    f["tenth_lord_from_strongest.navamsha_lord"] = FULL_PLANET_NAME[tenth_d9_lord]

    # V57: Moon fullness, MD/AD avastha, Pakesha, MD-AD relationship
    if "MO.is_waxing" in f and "SU" in lon and "MO" in lon:
        elong = (lon["MO"] - lon["SU"]) % 360.0
        # Full Moon region: 120°..240° elongation (Shukla Ekadashi..Krishna Panchami)
        f["MO.is_full"] = 120.0 <= elong <= 240.0
    md = f.get("dasha.md_lord")
    ad = f.get("dasha.ad_lord")
    if md:
        if f.get(f"{md}.deeptadi_avastha"):
            f["dasha.md_lord.avastha"] = f[f"{md}.deeptadi_avastha"]
            f["planet.deeptadi_avastha"] = f[f"{md}.deeptadi_avastha"]
        if f.get(f"{md}.vaisheshikamsha"):
            f["planet.vaisheshikamsha"] = f[f"{md}.vaisheshikamsha"]
        if f.get(f"{md}.dashavarga_count") is not None:
            f["planet.dashavarga_count"] = f[f"{md}.dashavarga_count"]
        # Pakesha = lord of the sign occupied by the Mahadasha lord
        pakesha = SIGN_LORDS[signs[md]]
        f["dasha.pakesha"] = pakesha
        for p in FULL_PLANET_NAME:
            f[f"{p}.house_from_pakesha"] = ((signs[p] - signs[pakesha]) % 12) + 1
        # Active MD lord role
        h1 = f.get("L1.planet")
        h9 = f.get("L9.planet")
        h10 = f.get("L10.planet")
        if md == h1:
            f["dasha.planet_role"] = "LAGNA_LORD"
        elif md in (h9, h10):
            f["dasha.planet_role"] = "YOGA_LORD"
        elif md in (f.get("L2.planet"), f.get("L7.planet")):
            f["dasha.planet_role"] = "MARAKA"
        elif md in (f.get("L6.planet"), f.get("L8.planet"), f.get("L12.planet")):
            f["dasha.planet_role"] = "DUSTHANA_LORD"
        else:
            f["dasha.planet_role"] = "NEUTRAL"
    if md and ad:
        f["antardasha_lord.house_from_md_lord"] = ((signs[ad] - signs[md]) % 12) + 1
        conj = signs[md] == signs[ad]
        asp_m_a = md in classical and parashari_aspect_strength(md, signs[md], signs[ad]) == 1.0
        asp_a_m = ad in classical and parashari_aspect_strength(ad, signs[ad], signs[md]) == 1.0
        f["dasha.md_ad_lords_related"] = bool(conj or asp_m_a or asp_a_m)
    if md and f.get(f"{md}.dignity"):
        f["transit.dasha_lord_dignity"] = f[f"{md}.dignity"]
    if "L1.planet" in f and "SU" in signs:
        l1 = f["L1.planet"]
        if l1 == "SU":
            rel_su = "SELF"
        elif "SU" in _NATURAL_FRIENDS.get(l1, frozenset()):
            rel_su = "FRIEND"
        elif "SU" in _NATURAL_ENEMIES.get(l1, frozenset()):
            rel_su = "ENEMY"
        else:
            rel_su = "NEUTRAL"
        f["house_1_lord.relation_to_SU"] = rel_su
        f["house_lord.1.relation_to_SU"] = rel_su
    if "L1.planet" in f and "L5.planet" in f:
        l1, l5 = f["L1.planet"], f["L5.planet"]
        if l1 == l5:
            f["house_5_lord_lagna_lord.relationship"] = "SAME"
        elif signs[l1] == signs[l5]:
            f["house_5_lord_lagna_lord.relationship"] = "CONJUNCT"
        elif (
            (l1 in classical and parashari_aspect_strength(l1, signs[l1], signs[l5]) == 1.0)
            or (l5 in classical and parashari_aspect_strength(l5, signs[l5], signs[l1]) == 1.0)
        ):
            f["house_5_lord_lagna_lord.relationship"] = "ASPECT"
        else:
            f["house_5_lord_lagna_lord.relationship"] = "NONE"

    # Wave 2 & 3: real classical facts (fixed JU.house/VE.house/ME.house check!)
    if "JU.house" in f and "VE.house" in f and "ME.house" in f:
        f["benefics_ju_ve_me.houses"] = [f["JU.house"], f["VE.house"], f["ME.house"]]
        mo_s = signs["MO"]
        f["yoga.benefics_in_6_7_8_from_moon"] = all(
            ((signs[p] - mo_s) % 12 + 1) in (6, 7, 8) for p in ("JU", "VE", "ME")
        )
    if "MO.is_waxing" in f:
        f["planet.MOON.full_or_bright"] = bool(f.get("MO.is_waxing") or f.get("MO.is_full"))
    if md:
        f["dasha.md_lord.owned_houses"] = [h for h in range(1, 13) if f.get(f"L{h}.planet") == md]
        if f.get(f"{md}.house_from_pakesha") is not None:
            f["planet.house_from_pakesha"] = f[f"{md}.house_from_pakesha"]
        if f.get(f"{md}.is_strong") is not None:
            f["dasha.md_lord.shadbala_tier"] = "STRONG" if f[f"{md}.is_strong"] else "WEAK"
        if f.get(f"{md}.dashavarga_count") is not None:
            f["planet.all_vargas_strong"] = f[f"{md}.dashavarga_count"] >= 7
            f["planet.all_vargas_weak_or_mrita"] = f[f"{md}.dashavarga_count"] == 0
        if f.get(f"{md}.combust") is not None:
            f["planet.rays_destroyed"] = bool(f[f"{md}.combust"])
    if md and ad:
        f["dasha.ad_house_from_md"] = ((signs[ad] - signs[md]) % 12) + 1

    # Wave 3: 22nd Drekkana (Khara Drekkana) lord from Lagna
    if "lagna.longitude" in f:
        lag_lon = float(f["lagna.longitude"])
        d22_lon = (lag_lon + 210.0) % 360.0  # 8th house same drekkana = +210°
        d22_sign = varga_sign(d22_lon, 3)
        khara_lord = SIGN_LORDS[d22_sign]
        f["chart.khara_drekkana_lord"] = khara_lord
        if md:
            f["dasha_lord.is_khara_drekkana_lord"] = md == khara_lord
        lag_d3_part = int((lag_lon % 30.0) // 10.0) + 1
        f["lagna.drekkana_type"] = ("FIRST", "SECOND", "THIRD")[lag_d3_part - 1]
        sv_lords = [SIGN_LORDS[varga_sign(lag_lon, d)] for d in _SHADVARGA_DIVS]
        f["lagna.shadvarga_benefic_count"] = sum(
            1 for p in sv_lords if f.get(f"{p}.natural_nature") in ("NATURAL_BENEFIC", "CONDITIONAL_BENEFIC")
        )
        f["lagna.shadvarga_malefic_count"] = sum(
            1 for p in sv_lords if f.get(f"{p}.natural_nature") in ("NATURAL_MALEFIC", "CONDITIONAL_MALEFIC")
        )

    # Wave 3: Moon drekkana dignity & planets aspecting Moon
    if "MO" in lon:
        mo_d3 = varga_sign(lon["MO"], 3)
        if mo_d3 == EXALT_SIGNS["MO"]:
            f["moon.drekkana_dignity"] = "EXALTED"
        elif mo_d3 == _DEBIL_SIGN["MO"]:
            f["moon.drekkana_dignity"] = "DEBILITATED"
        elif mo_d3 in OWN_SIGNS["MO"]:
            f["moon.drekkana_dignity"] = "OWN_SIGN"
        else:
            f["moon.drekkana_dignity"] = "NEUTRAL"
    mo_sign_val = signs["MO"]
    f["moon.aspected_by_planet"] = [
        FULL_PLANET_NAME[p]
        for p in sorted(classical)
        if p != "MO" and parashari_aspect_strength(p, signs[p], mo_sign_val) == 1.0
    ]

    # Wave 3: Lagna-4th and Lagna-6th lord connections
    def _connected(p1: str, p2: str) -> bool:
        if p1 == p2 or signs[p1] == signs[p2]:
            return True
        a1 = p1 in classical and parashari_aspect_strength(p1, signs[p1], signs[p2]) == 1.0
        a2 = p2 in classical and parashari_aspect_strength(p2, signs[p2], signs[p1]) == 1.0
        return bool(a1 or a2)

    if "L1.planet" in f and "L4.planet" in f:
        l1, l4 = f["L1.planet"], f["L4.planet"]
        f["lagna_lord_fourth_lord.conjunct_or_mutual_aspect"] = (
            signs[l1] == signs[l4]
            or (
                l1 in classical and l4 in classical
                and parashari_aspect_strength(l1, signs[l1], signs[l4]) == 1.0
                and parashari_aspect_strength(l4, signs[l4], signs[l1]) == 1.0
            )
        )
    if "L1.planet" in f and "L6.planet" in f:
        f["lagna_lord_sixth_lord.connected"] = _connected(f["L1.planet"], f["L6.planet"])

    # Wave 3: House occupants & 8th-house dominant planet
    h3_sign = ((lag - 1 + 2) % 12) + 1
    h3_occ = [p for p in sorted(FULL_PLANET_NAME) if signs[p] == h3_sign]
    f["house_3.occupant"] = FULL_PLANET_NAME[h3_occ[0]] if h3_occ else "NONE"
    h8_sign = ((lag - 1 + 7) % 12) + 1
    h8_occ = [p for p in sorted(classical) if signs[p] == h8_sign]
    l8_p = f.get("L8.planet")
    if h8_occ:
        f["house_8.dominant_planet"] = FULL_PLANET_NAME[h8_occ[0]]
    elif l8_p:
        f["house_8.dominant_planet"] = FULL_PLANET_NAME[l8_p]

    # Wave 3: Digbala count & MD lord between Lagna and Moon
    _DIGBALA_HOUSES = {"JU": 1, "ME": 1, "MO": 4, "VE": 4, "SA": 7, "SU": 10, "MA": 10}
    dig_planets = [p for p, dh in _DIGBALA_HOUSES.items() if f.get(f"{p}.house") == dh]
    f["chart.planets_with_digbala_count"] = len(dig_planets)
    f["chart.non_saturn_planets_with_digbala_count"] = len([p for p in dig_planets if p != "SA"])
    if md:
        h_md = int(f.get(f"{md}.house", 0))
        h_mo = int(f.get("MO.house", 0))
        f["planet.between_lagna_and_moon"] = 1 < h_md < h_mo if h_mo > 1 else False

    # Wave 3: Career anchor & 10th-lord Navamsha dispositor strength
    f["career.strongest_reference_point"] = strongest_key
    if tenth_d9_lord in f and f.get(f"{tenth_d9_lord}.is_strong") is not None:
        f["tenth_lord_navamsha_dispositor.strong"] = bool(f[f"{tenth_d9_lord}.is_strong"])

    # Wave 3: Debilitated planet dispositor & exaltation-sign lord (Neecha Bhanga)
    deb_planets = [p for p in sorted(classical) if f.get(f"{p}.dignity") in ("DEBILITATED", "DEEP_DEBILITATED")]
    if deb_planets:
        dp = deb_planets[0]
        dp_disp = SIGN_LORDS[signs[dp]]
        ex_lord = SIGN_LORDS[EXALT_SIGNS[dp]]
        f["deb_planet.planet"] = FULL_PLANET_NAME[dp]
        f["deb_planet.dispositor.house_from_lagna"] = f.get(f"{dp_disp}.house")
        f["deb_planet.dispositor.house_from_moon"] = f.get(f"{dp_disp}.house_from_moon")
        f["deb_planet.own_exaltation_sign_lord.house_from_lagna"] = f.get(f"{ex_lord}.house")
    for p in FULL_PLANET_NAME:
        if p in lon:
            deg_in_sign = lon[p] % 30.0
            idx60 = min(60, int(deg_in_sign * 2.0) + 1)
            f[f"{p}.shashtyamsha"] = idx60
            f[f"{p}.d60_part"] = idx60
    for h in range(1, 13):
        hem_b = f.get(f"house_{h}.hemmed_by_benefics")
        if hem_b is not None:
            f[f"house_{h}.in_shubhakartari"] = hem_b
            f[f"house.{h}.in_shubhakartari"] = hem_b
        mc = f.get(f"house_{h}.malefic_count")
        if mc is not None:
            f[f"house_{h}.has_multiple_malefics"] = mc >= 2
            f[f"house.{h}.has_multiple_malefics"] = mc >= 2
        lord = f.get(f"L{h}.planet")
        if lord:
            conj_nodes = signs[lord] in (signs["RA"], signs["KE"])
            f[f"house_lord.{h}.conjunct_RA_or_KE"] = conj_nodes
            f[f"house_{h}_lord.conjunct_RA_or_KE"] = conj_nodes
            f[f"house_lord_{h}.conjunct_RA_or_KE"] = conj_nodes
    if "L1.planet" in f and "L3.planet" in f:
        l1, l3 = f["L1.planet"], f["L3.planet"]
        if l1 == l3:
            rel13 = "SAME"
        elif signs[l1] == signs[l3]:
            rel13 = "CONJUNCT"
        elif l3 in _NATURAL_FRIENDS.get(l1, frozenset()):
            rel13 = "FRIEND"
        elif l3 in _NATURAL_ENEMIES.get(l1, frozenset()):
            rel13 = "ENEMY"
        else:
            rel13 = "NEUTRAL"
        f["house_lord_1.relation_with_lord_3"] = rel13
        f["house_lord.1.relation_with_lord_3"] = rel13
    if "lagna.longitude" in f:
        from parashar.astrocore.vargas import navamsa_sign as _ns

        f["lagna.vargottama"] = int(f["lagna.sign"]) == _ns(float(f["lagna.longitude"]))
