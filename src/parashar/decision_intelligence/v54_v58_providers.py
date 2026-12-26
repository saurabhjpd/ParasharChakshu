"""V55-V58 Canonical Astronomical & Jyotish Fact Providers.

Pure, deterministic, source-traceable providers for:
  - V56: Dashavarga Vaisheshikamsha, BPHS 60 Shashtiamsha (D60) Krura/Saumya,
         Deeptadi Avastha under the research convention.
  - V57: Arohini/Avarohini dasha direction, MD-AD lord relationships, Pakesha
         relative houses.
  - V58: Real astronomical Upagraha (Mandi/Gulika/Yamaghantaka/Kala/Mrityu/Ardhaprahara)
         slot instants from local sunrise/sunset (day/night birth aware).

Never fabricates missing inputs; returns None/omits facts when prerequisites are absent.
"""

from __future__ import annotations

from collections.abc import Iterable
from datetime import datetime
from math import isfinite
from typing import Any

from parashar.astrocore.evidence import parashari_aspect_strength
from parashar.astrocore.strength import REQUIRED_SHADBALA_RUPAS
from parashar.astrocore.vargas import varga_sign
from parashar.contracts.zodiac import DASHA_ORDER
from parashar.knowledge.planetary_nature_v44 import SIGN_LORDS
from parashar.knowledge.v45_chart_facts import (
    EXALT_SIGNS,
    FULL_PLANET_NAME,
    OWN_SIGNS,
)

# BPHS Ch. 6 Shashtiamsha (D60) 60-part names and natural benefic(False)/cruel(True) flags
# Indexed 0..59 for odd signs; reversed (59 - idx) for even signs.
_D60_KRURA_ODD: tuple[bool, ...] = (
    True,
    True,
    True,
    False,
    False,
    False,
    True,
    True,
    True,
    True,  # 1..10
    True,
    True,
    False,
    False,
    False,
    True,
    True,
    True,
    False,
    False,  # 11..20
    False,
    False,
    False,
    False,
    False,
    False,
    False,
    False,
    False,
    False,  # 21..30
    True,
    True,
    True,
    True,
    True,
    False,
    False,
    False,
    True,
    True,  # 31..40
    True,
    True,
    True,
    True,
    False,
    False,
    False,
    False,
    False,
    False,  # 41..50
    True,
    False,
    False,
    False,
    False,
    True,
    False,
    False,
    True,
    False,  # 51..60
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
    "SU": 7,
    "MO": 8,
    "MA": 4,
    "ME": 12,
    "JU": 10,
    "VE": 6,
    "SA": 1,
    "RA": 8,
    "KE": 2,
}


def unique_strongest(candidates: Iterable[str], values: dict[str,float]) -> str|None:
    """A winner requires every candidate's measurement and a strict maximum."""
    ids=set(candidates)
    if not ids or not ids <= values.keys() or any(
        not isinstance(values[p], (int,float)) or isinstance(values[p],bool) or not isfinite(values[p]) for p in ids
    ):
        return None
    peak=max(values[p] for p in ids)
    winners=[p for p in ids if values[p]==peak]
    return winners[0] if len(winners)==1 else None


def _any_strength(candidates:Iterable[str|None],strong:dict[str,bool],want:bool=True)->bool|None:
    candidates=list(candidates)
    ids={p for p in candidates if p is not None}
    if any(strong.get(p) is want for p in ids):
        return True
    return False if None not in candidates and all(strong.get(p) is not None for p in ids) else None


def _record_targets(ctx:dict[str,Any],targets:list[tuple[int,str]],*keys:str)->None:
    """Keep evaluated labels separate from the subset that actually hit."""
    for key in keys:
        ctx.setdefault("_target_coverage",{})["transit."+key]=[label for _,label in targets]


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
    next_sunrise_utc: datetime | None = None,
) -> dict[str, datetime] | None:
    """Compute exact UTC instants for Mandi/Gulika/Yamaghantaka/Kala/Mrityu/Ardhaprahara.

    Uses actual local sunrise/sunset duration and handles day vs night births cleanly.
    """
    if not sunrise_utc or not sunset_utc:
        return None
    sr = datetime.fromisoformat(sunrise_utc)
    ss = datetime.fromisoformat(sunset_utc)
    if ss <= sr or birth_utc < sr:
        return None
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
        if next_sunrise_utc is None or not ss <= birth_utc < next_sunrise_utc:
            return None
        start, span = ss, next_sunrise_utc - ss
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
        p
        for p in FULL_PLANET_NAME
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
        if pl_lon is not None and p in classical:
            dv = dashavarga_vaisheshikamsha(p, pl_lon)
            f[f"{p}.dashavarga_count"] = dv["count"]
            f[f"{p}.shadvarga_amsha"] = dv["shadvarga_count"]
            f[f"{p}.vaisheshikamsha"] = dv["name"]
            f[f"{p}.in_vaisheshikamsa"] = dv["count"] >= 2
            f[f"{p}.in_gopuramsa"] = dv["count"] == 4
            f[f"{p}.in_simhasanamsa"] = dv["count"] == 5
            f[f"{p}.in_paravatamsa"] = dv["count"] == 6
            f[f"{p}.in_devalokamsa"] = dv["count"] == 7
            f[f"{p}.in_airavatamsa"] = dv["count"] == 8
            f[f"{p}.varga_amsha"] = dv["name"]

        conj_mal = any(q != p and signs[q] == s for q in malefics)
        comb = f.get(f"{p}.combust")
        av = (
            deeptadi_avastha(p, s, combust=comb, conjunct_malefic=conj_mal)
            if isinstance(comb, bool)
            else None
        )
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
            "in_krura_shashtiamsha",
            "in_cruel_d60",
            "d60_is_krura",
            "in_cruel_amsha",
            "in_benefic_varga",
            "dashavarga_count",
            "shadvarga_amsha",
            "vaisheshikamsha",
            "in_vaisheshikamsa",
            "in_gopuramsa",
            "in_simhasanamsa",
            "in_paravatamsa",
            "in_devalokamsa",
            "in_airavatamsa",
            "varga_amsha",
            "deeptadi_avastha",
        ):
            val = f.get(f"{lord}.{key}")
            if val is not None:
                for pfx in (
                    f"house_lord.{h}",
                    f"house_lord_{h}",
                    f"H{h}.lord",
                    f"L{h}",
                    f"house_{h}_lord",
                ):
                    f[f"{pfx}.{key}"] = val

    # Keep generic graha conditions bound to their own evaluation context.
    for ctx in f.get("planet.contexts", []):
        pid = ctx["planet.code"]
        for attr in ("dashavarga_count", "vaisheshikamsha", "deeptadi_avastha"):
            if pid + "." + attr in f:
                ctx["planet." + attr] = f[pid + "." + attr]
    md = f.get("dasha.md_lord")
    ad = f.get("dasha.ad_lord")
    if md:
        if f.get(f"{md}.deeptadi_avastha"):
            f["dasha.md_lord.avastha"] = f[f"{md}.deeptadi_avastha"]
        # Pakesha = lord of the sign occupied by the Mahadasha lord
        pakesha = SIGN_LORDS[signs[md]]
        f["dasha.pakesha"] = pakesha
        for p in FULL_PLANET_NAME:
            f[f"{p}.house_from_pakesha"] = ((signs[p] - signs[pakesha]) % 12) + 1
    if md and ad:
        f["antardasha_lord.house_from_md_lord"] = ((signs[ad] - signs[md]) % 12) + 1
        conj = signs[md] == signs[ad]
        asp_m_a = md in classical and parashari_aspect_strength(md, signs[md], signs[ad]) == 1.0
        asp_a_m = ad in classical and parashari_aspect_strength(ad, signs[ad], signs[md]) == 1.0
        f["dasha.md_ad_lords_related"] = bool(conj or asp_m_a or asp_a_m)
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
        elif (l1 in classical and parashari_aspect_strength(l1, signs[l1], signs[l5]) == 1.0) or (
            l5 in classical and parashari_aspect_strength(l5, signs[l5], signs[l1]) == 1.0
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
            1
            for p in sv_lords
            if f.get(f"{p}.natural_nature") in ("NATURAL_BENEFIC", "CONDITIONAL_BENEFIC")
        )
        f["lagna.shadvarga_malefic_count"] = sum(
            1
            for p in sv_lords
            if f.get(f"{p}.natural_nature") in ("NATURAL_MALEFIC", "CONDITIONAL_MALEFIC")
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
    f["moon.aspected_by_planet"] = any(
        p != "MO" and parashari_aspect_strength(p, signs[p], mo_sign_val) == 1.0 for p in classical
    )

    # Wave 3: Lagna-4th and Lagna-6th lord connections
    def _connected(p1: str, p2: str) -> bool:
        if p1 == p2 or signs[p1] == signs[p2]:
            return True
        a1 = p1 in classical and parashari_aspect_strength(p1, signs[p1], signs[p2]) == 1.0
        a2 = p2 in classical and parashari_aspect_strength(p2, signs[p2], signs[p1]) == 1.0
        return bool(a1 or a2)

    if "L1.planet" in f and "L4.planet" in f:
        l1, l4 = f["L1.planet"], f["L4.planet"]
        f["lagna_lord_fourth_lord.conjunct_or_mutual_aspect"] = signs[l1] == signs[l4] or (
            l1 in classical
            and l4 in classical
            and parashari_aspect_strength(l1, signs[l1], signs[l4]) == 1.0
            and parashari_aspect_strength(l4, signs[l4], signs[l1]) == 1.0
        )
    if "L1.planet" in f and "L6.planet" in f:
        f["lagna_lord_sixth_lord.connected"] = _connected(f["L1.planet"], f["L6.planet"])

    # Wave 3: House occupants & 8th-house dominant planet
    h3_sign = ((lag - 1 + 2) % 12) + 1
    h3_occ = [p for p in sorted(FULL_PLANET_NAME) if signs[p] == h3_sign]
    if len(h3_occ) <= 1:
        f["house_3.occupant"] = FULL_PLANET_NAME[h3_occ[0]] if h3_occ else "NONE"

    # Wave 3: Debilitated planet dispositor & exaltation-sign lord (Neecha Bhanga)
    deb_planets = [
        p for p in sorted(classical) if f.get(f"{p}.dignity") in ("DEBILITATED", "DEEP_DEBILITATED")
    ]
    if len(deb_planets) == 1:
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


_FAVOURABLE_DEEPTADI: frozenset[str] = frozenset({"DIPTA", "SVASTHA", "MUDITA", "SHANTA"})
_AFFLICTED_DEEPTADI: frozenset[str] = frozenset({"DUHKHITA", "VIKALA", "KHALA", "KOPI", "HINA"})
_AUSPICIOUS_DIGNITIES: frozenset[str] = frozenset(
    {"EXALTED", "DEEP_EXALTED", "OWN", "OWN_SIGN", "MOOLATRIKONA", "FRIEND"}
)


def enrich_dasha_timing_facts(
    f: dict[str, Any],
    signs: dict[str, int],
    current: dict[str, float],
    *,
    md: str | None,
    ad: str | None,
) -> None:
    """Populate exact Parashari Dasha timing, role, and MD-relative transit facts."""
    classical = set(REQUIRED_SHADBALA_RUPAS)
    if md:
        f["dasha.md_lord.owned_houses"] = [h for h in range(1, 13) if f.get(f"L{h}.planet") == md]
        md_av = f.get(f"{md}.deeptadi_avastha")
        if md_av in _FAVOURABLE_DEEPTADI or md_av in _AFFLICTED_DEEPTADI:
            f[f"{md}.avastha_favourable"] = md_av in _FAVOURABLE_DEEPTADI
            f[f"{md}.avastha_afflicted"] = md_av in _AFFLICTED_DEEPTADI
        f["dasha_lord.house_from_lagna"] = f.get(f"{md}.house")
        h8_sign = (int(f["lagna.sign"]) + 6) % 12 + 1
        if md in classical:
            f["dasha_lord.aspects_house_8"] = (
                parashari_aspect_strength(md, signs[md], h8_sign) == 1.0
            )
        owned = f["dasha.md_lord.owned_houses"]
        if owned:
            f["dasha_lord.house_lord_of"] = owned[0] if len(owned) == 1 else owned
        if f.get(f"{md}.is_strong") is not None:
            f["dasha_lord.strong_natal"] = bool(f[f"{md}.is_strong"])
        if f.get("dasha.md_lord.shadbala_tier") is not None:
            f["dasha_lord.very_weak"] = f["dasha.md_lord.shadbala_tier"] == "LOW"
        mandi_sign = f.get("upagraha.mandi.sign")
        if mandi_sign is not None:
            f["dasha_lord.is_mandi_dispositor"] = md == SIGN_LORDS[int(mandi_sign)]
        ddir = dasha_direction(md, signs[md])
        if ddir == "AROHINI":
            f["dasha_lord.motion_from_exaltation"] = "AROHI"
        elif ddir == "AVAROHINI":
            f["dasha_lord.motion_from_exaltation"] = "AVAROHI"
        f["dasha_lord.has_auspicious_sign_or_navamsha"] = (
            f.get(f"{md}.dignity") in _AUSPICIOUS_DIGNITIES
            or f.get(f"{md}.d9_dignity") in _AUSPICIOUS_DIGNITIES
        )
        # Transit Sun / Jupiter / Moon relative to active MD lord
        if md in classical:
            md_own = OWN_SIGNS.get(md, ())
            md_ex = EXALT_SIGNS.get(md)
            md_deb = _DEBIL_SIGN.get(md)
            if "SU" in current:
                su_tr = int(current["SU"] // 30.0) + 1
                f["transit.sun_in_md_lord_own_or_exaltation_sign"] = (
                    su_tr in md_own or su_tr == md_ex
                )
                su_lord = SIGN_LORDS[su_tr]
                f["transit.sun_in_md_lord_debil_or_enemy_sign"] = (
                    su_tr == md_deb or su_lord in _NATURAL_ENEMIES.get(md, frozenset())
                )
            if "JU" in current:
                ju_tr = int(current["JU"] // 30.0) + 1
                f["transit.jupiter_in_md_lord_own_or_exaltation_sign"] = (
                    ju_tr in md_own or ju_tr == md_ex
                )
            if "MO" in current:
                mo_tr = int(current["MO"] // 30.0) + 1
                mo_h_from_md = ((mo_tr - signs[md]) % 12) + 1
                f["transit.moon_house_from_md_lord"] = mo_h_from_md
                if mo_tr == md_ex:
                    d_vs = "MD_EXALTATION_SIGN"
                elif mo_tr in md_own:
                    d_vs = "MD_OWN_SIGN"
                elif mo_tr == md_deb:
                    d_vs = "MD_DEBILITATION_SIGN"
                elif SIGN_LORDS[mo_tr] in _NATURAL_FRIENDS.get(md, frozenset()):
                    d_vs = "MD_FRIEND_SIGN"
                elif SIGN_LORDS[mo_tr] in _NATURAL_ENEMIES.get(md, frozenset()):
                    d_vs = "MD_ENEMY_SIGN"
                else:
                    d_vs = "MD_NEUTRAL_SIGN"
                f["transit.moon_sign_dignity_vs_md_lord"] = d_vs
    if ad:
        f["dasha.ad_lord.owned_houses"] = [h for h in range(1, 13) if f.get(f"L{h}.planet") == ad]
        f["antardasha_lord.is_maraka"] = ad in {f.get("L2.planet"), f.get("L7.planet")}
    if md and ad:
        f["dasha.is_sva_bhukti"] = md == ad
        conj = signs[md] == signs[ad]
        asp_ma = md in classical and parashari_aspect_strength(md, signs[md], signs[ad]) == 1.0
        asp_am = ad in classical and parashari_aspect_strength(ad, signs[ad], signs[md]) == 1.0
        pariv = (
            md in classical
            and ad in classical
            and signs[md] in OWN_SIGNS.get(ad, ())
            and signs[ad] in OWN_SIGNS.get(md, ())
        )
        f["antardasha_lord.has_sambandha_with_md_lord"] = bool(conj or asp_ma or asp_am or pariv)
        md_nat = f.get(f"{md}.natural_nature")
        ad_nat = f.get(f"{ad}.natural_nature")
        if md_nat and ad_nat:
            md_ben = md_nat in ("NATURAL_BENEFIC", "CONDITIONAL_BENEFIC")
            ad_ben = ad_nat in ("NATURAL_BENEFIC", "CONDITIONAL_BENEFIC")
            f["antardasha_lord.same_functional_nature_as_md_lord"] = md_ben == ad_ben


def enrich_ph16_facts(
    f: dict[str, Any],
    signs: dict[str, int],
    lon: dict[str, float],
    strong: dict[str, bool],
    shadbala_rupas: dict[str, float],
) -> None:
    """Populate exact Phaladeepika Ch. 16 bhava-lord and planetary relationship facts."""
    if not FULL_PLANET_NAME.keys() <= signs.keys():
        return
    lag = int(f["lagna.sign"])
    classical = set(REQUIRED_SHADBALA_RUPAS)
    benefics = {
        p
        for p in FULL_PLANET_NAME
        if f.get(f"{p}.natural_nature") in ("NATURAL_BENEFIC", "CONDITIONAL_BENEFIC")
    }

    def _related(p1: str, p2: str) -> bool:
        if p1 == p2 or signs[p1] == signs[p2]:
            return True
        asp1 = p1 in classical and parashari_aspect_strength(p1, signs[p1], signs[p2]) == 1.0
        asp2 = p2 in classical and parashari_aspect_strength(p2, signs[p2], signs[p1]) == 1.0
        pariv = (
            p1 in classical
            and p2 in classical
            and signs[p1] in OWN_SIGNS.get(p2, ())
            and signs[p2] in OWN_SIGNS.get(p1, ())
        )
        return bool(asp1 or asp2 or pariv)

    def _well_placed(p: str) -> bool:
        h = f.get(f"{p}.house")
        dig = f.get(f"{p}.dignity")
        comb = f.get(f"{p}.combust")
        return (
            h in (1, 2, 4, 5, 7, 9, 10, 11)
            and dig not in ("DEBILITATED", "DEEP_DEBILITATED")
            and comb is not True
        )

    def _house_sign(h: int) -> int:
        return (lag + h - 2) % 12 + 1

    l1 = f.get("L1.planet")
    l2 = f.get("L2.planet")
    l3 = f.get("L3.planet")
    l4 = f.get("L4.planet")
    l5 = f.get("L5.planet")
    l6 = f.get("L6.planet")
    l8 = f.get("L8.planet")
    l10 = f.get("L10.planet")

    if l1:
        f["lagna_lord.well_placed"] = _well_placed(l1)
        f["lagna_lord.conjunct_strong_planet"] = _any_strength((q for q in classical if q != l1 and signs[q] == signs[l1]),strong)
        if l1 in strong:
            f["lagna_lord.strong"] = strong[l1]
    if l2:
        f["second_lord.well_placed"] = _well_placed(l2)
        f["second_lord.benefic_association_or_aspect"] = any(
            q != l2
            and (
                signs[q] == signs[l2]
                or (q in classical and parashari_aspect_strength(q, signs[q], signs[l2]) == 1.0)
            )
            for q in benefics
        )
        for p, name in FULL_PLANET_NAME.items():
            f[f"second_lord.related_to_{name.lower()}"] = _related(l2, p)
    if l3:
        if l3 in strong:
            f["third_lord.strong"] = strong[l3]
        if l1:
            f["lagna_lord_third_lord.mutual_exchange"] = (
                l1 != l3
                and l1 in classical
                and l3 in classical
                and signs[l1] in OWN_SIGNS.get(l3, ())
                and signs[l3] in OWN_SIGNS.get(l1, ())
            )
        f["house_3.is_odd_sign"] = _house_sign(3) % 2 == 1
        f["mars.in_odd_sign"] = signs["MA"] % 2 == 1
        f["third_lord.in_odd_sign"] = signs[l3] % 2 == 1
        f["third_lord_and_mars.aspected_by_jupiter_sun_or_mars"] = all(
            any(
                q != target and parashari_aspect_strength(q, signs[q], signs[target]) == 1.0
                for q in ("JU", "SU", "MA")
            )
            for target in (l3, "MA")
        )
    if l4:
        h4_s = _house_sign(4)
        f["fourth_lord.well_placed"] = _well_placed(l4)
        f["venus.well_placed"] = _well_placed("VE")
        f["fourth_lord_and_venus.linked_to_lagna_or_4th"] = all(
            f.get(f"{p}.house") in (1, 4)
            or (l1 is not None and _related(p, l1))
            or _related(p, l4)
            for p in (l4, "VE")
        )
        f["fourth_lord.conjunct_rahu_and_saturn"] = (
            signs[l4] == signs["RA"] and signs[l4] == signs["SA"]
        )
        f["house_4.occupied_by_rahu_and_saturn"] = signs["RA"] == h4_s and signs["SA"] == h4_s
        if l6:
            f["fourth_lord.conjunct_sixth_lord"] = signs[l4] == signs[l6]
            f["house_4.occupied_by_sixth_lord"] = signs[l6] == h4_s
    if l5:
        h5_s = _house_sign(5)
        h5_lord_nat = SIGN_LORDS[h5_s]
        h5_d9_lord = SIGN_LORDS[f[f"{l5}.d9_sign"]]
        f["house_5.in_benefic_sign_or_navamsha"] = h5_lord_nat in benefics or h5_d9_lord in benefics
        f["fifth_lord.in_benefic_sign_or_navamsha"] = (
            SIGN_LORDS[signs[l5]] in benefics or h5_d9_lord in benefics
        )
        if f.get(f"{l5}.in_vaisheshikamsa") is not None:
            f["fifth_lord.in_vaisheshikamsha"] = bool(f[f"{l5}.in_vaisheshikamsa"])
        if f.get(f"{l5}.with_benefic") is not None:
            f["fifth_lord.benefic_associated"] = bool(f[f"{l5}.with_benefic"])
    if l1 and l8 and l1 in shadbala_rupas and l8 in shadbala_rupas:
        f["eighth_lord.weaker_than_lagna_lord"] = shadbala_rupas[l8] < shadbala_rupas[l1]
    h10_s = _house_sign(10)
    f["house_10.occupied_by_sun_or_mars"] = signs["SU"] == h10_s or signs["MA"] == h10_s
    f["house_10.occupied_by_rahu_saturn_or_ketu"] = any(
        signs[q] == h10_s for q in ("RA", "SA", "KE")
    )
    if l10:
        f["tenth_lord.well_placed"] = _well_placed(l10)


_NAKSHATRA_NAMES_UPPER: tuple[str, ...] = (
    "ASHWINI", "BHARANI", "KRITTIKA", "ROHINI", "MRIGASHIRA", "ARDRA",
    "PUNARVASU", "PUSHYA", "ASHLESHA", "MAGHA", "PURVAPHALGUNI", "UTTARAPHALGUNI",
    "HASTA", "CHITRA", "SWATI", "VISHAKHA", "ANURADHA", "JYESHTHA",
    "MULA", "PURVASHADHA", "UTTARASHADHA", "SHRAVANA", "DHANISHTA", "SHATABHISHA",
    "PURVABHADRAPADA", "UTTARABHADRAPADA", "REVATI",
)


def _in_gandanta(longitude: float) -> bool:
    """True within 3°20' of Pisces-Aries (360/0), Cancer-Leo (120), or Scorpio-Sagittarius (240)."""
    lon = longitude % 360.0
    span = 10.0 / 3.0
    for junction in (0.0, 120.0, 240.0, 360.0):
        if abs(lon - junction) <= span:
            return True
    return False


def enrich_ph07_ph13_facts(
    f: dict[str, Any],
    signs: dict[str, int],
    lon: dict[str, float],
    strong: dict[str, bool],
    shadbala_rupas: dict[str, float],
) -> None:
    """Populate exact Phaladeepika Ch. 7 (Raja Yoga) & Ch. 13 (Longevity/Arishta) facts."""
    if not FULL_PLANET_NAME.keys() <= signs.keys():
        return
    lag = int(f["lagna.sign"])
    classical = set(REQUIRED_SHADBALA_RUPAS)
    benefics = {
        p
        for p in FULL_PLANET_NAME
        if f.get(f"{p}.natural_nature") in ("NATURAL_BENEFIC", "CONDITIONAL_BENEFIC")
    }
    malefics = {
        p
        for p in FULL_PLANET_NAME
        if f.get(f"{p}.natural_nature") in ("NATURAL_MALEFIC", "CONDITIONAL_MALEFIC")
    }

    def _ben_inf(target_sign: int, exclude: str | None = None) -> bool:
        return any(
            q != exclude
            and (
                signs[q] == target_sign
                or (q in classical and parashari_aspect_strength(q, signs[q], target_sign) == 1.0)
            )
            for q in benefics
        )

    # PH-07 exact facts
    f["chart.exalted_planet_aspected_by_friend_count"] = sum(
        1
        for p in classical
        if f.get(f"{p}.dignity") in ("EXALTED", "DEEP_EXALTED")
        and any(
            q in _NATURAL_FRIENDS.get(p, frozenset())
            and parashari_aspect_strength(q, signs[q], signs[p]) == 1.0
            for q in classical
            if q != p
        )
    )
    f["chart.malefics_in_3_or_6_from_moon"] = any(
        ((signs[p] - signs["MO"]) % 12 + 1) in (3, 6) for p in malefics
    )
    f["planet.JUPITER.lords_any_of_2_5_11"] = any(
        f.get(f"L{h}.planet") == "JU" for h in (2, 5, 11)
    )
    deb_planets = [
        p for p in sorted(classical) if f.get(f"{p}.dignity") in ("DEBILITATED", "DEEP_DEBILITATED")
    ]
    if len(deb_planets) == 1:
        dp = deb_planets[0]
        ex_in_same = [q for q in classical if EXALT_SIGNS.get(q) == signs[dp]]
        if len(ex_in_same) == 1:
            f["deb_planet.exaltation_sign_planet.house_from_lagna"] = f.get(
                f"{ex_in_same[0]}.house"
            )

    # PH-13 exact facts
    if "MO" in lon:
        nak_idx = int((lon["MO"] % 360.0) * 27.0 / 360.0) % 27
        f["moon.nakshatra"] = _NAKSHATRA_NAMES_UPPER[nak_idx]
        f["moon.in_gandanta"] = _in_gandanta(lon["MO"])
    if "lagna.longitude" in f:
        lag_lon = float(f["lagna.longitude"])
        lag_deg = lag_lon % 30.0
        f["lagna.in_rashi_sandhi"] = lag_deg < 1.0 or lag_deg > 29.0
        f["lagna.in_gandanta"] = _in_gandanta(lag_lon)
    f["lagna.benefic_association_or_aspect"] = _ben_inf(lag)
    kendra_signs = {(lag + h - 2) % 12 + 1 for h in (1, 4, 7, 10)}
    apoklima_signs = {(lag + h - 2) % 12 + 1 for h in (3, 6, 9, 12)}
    f["kendras.malefic_occupied"] = any(signs[p] in kendra_signs for p in malefics)
    f["kendras.benefic_occupied_or_aspected"] = any(_ben_inf(ks) for ks in kendra_signs)
    f["benefics.in_kendras"] = any(signs[p] in kendra_signs for p in benefics)
    f["malefics.in_apoklima"] = any(signs[p] in apoklima_signs for p in malefics)
    h5_s = (lag + 3) % 12 + 1
    h8_s = (lag + 6) % 12 + 1
    f["houses_5_8.malefic_occupied"] = any(signs[p] in (h5_s, h8_s) for p in malefics)
    f["moon.house_from_lagna"] = f.get("MO.house")
    if "MO" in strong:
        f["moon.weak"] = not strong["MO"]
        f["moon.strong_and_benefic_influenced"] = strong["MO"] and _ben_inf(signs["MO"], "MO")
    mo_prev, mo_next = (signs["MO"] - 2) % 12 + 1, signs["MO"] % 12 + 1
    mal_signs = {signs[p] for p in malefics}
    f["moon.in_papakartari_lagna"] = mo_prev in mal_signs and mo_next in mal_signs

    l1 = f.get("L1.planet")
    l8 = f.get("L8.planet")
    mo_lord = SIGN_LORDS[signs["MO"]]
    if l1:
        if l1 in strong:
            f["lagna_lord.weak"] = not strong[l1]
            f["lagna_lord.strong_and_benefic_influenced"] = strong[l1] and _ben_inf(
                signs[l1], l1
            )
        if l1 in shadbala_rupas:
            f["lagna_lord.strength"] = shadbala_rupas[l1]
    if l8:
        f["eighth_lord.house_from_lagna"] = f.get(f"{l8}.house")
        if l8 in shadbala_rupas:
            f["eighth_lord_from_lagna.strength"] = shadbala_rupas[l8]
    if mo_lord:
        f["moon_sign_lord.house_from_lagna"] = f.get(f"{mo_lord}.house")
        if mo_lord in strong:
            f["moon_sign_lord.weak"] = not strong[mo_lord]
            f["moon_sign_lord.strong_and_benefic_influenced"] = strong[mo_lord] and _ben_inf(
                signs[mo_lord], mo_lord
            )
        if mo_lord in shadbala_rupas:
            f["moon_sign_lord.strength"] = shadbala_rupas[mo_lord]
    mo_8l = SIGN_LORDS[(signs["MO"] + 6) % 12 + 1]
    if mo_8l in shadbala_rupas:
        f["eighth_lord_from_moon.strength"] = shadbala_rupas[mo_8l]
    if "lagna.longitude" in f:
        from parashar.astrocore.vargas import navamsa_sign as _ns

        lag_d9 = _ns(float(f["lagna.longitude"]))
        lag_d9_l = SIGN_LORDS[lag_d9]
        lag_d9_8l = SIGN_LORDS[(lag_d9 + 6) % 12 + 1]
        if lag_d9_l in shadbala_rupas:
            f["lagna_navamsa_lord.strength"] = shadbala_rupas[lag_d9_l]
        if lag_d9_8l in shadbala_rupas:
            f["eighth_lord_from_lagna_navamsha.strength"] = shadbala_rupas[lag_d9_8l]
    if "MO" in lon:
        mo_d9 = f["MO.d9_sign"]
        mo_d9_l = SIGN_LORDS[mo_d9]
        mo_d9_8l = SIGN_LORDS[(mo_d9 + 6) % 12 + 1]
        if mo_d9_l in shadbala_rupas:
            f["moon_navamsa_lord.strength"] = shadbala_rupas[mo_d9_l]
        if mo_d9_8l in shadbala_rupas:
            f["eighth_lord_from_moon_navamsa.strength"] = shadbala_rupas[mo_d9_8l]


def enrich_sc08_and_house_lord_facts(
    f: dict[str, Any],
    signs: dict[str, int],
    lon: dict[str, float],
) -> None:
    """Populate exact SC-08 and house_lord/house_lord_<h> facts with zero heuristics."""
    if not FULL_PLANET_NAME.keys() <= signs.keys():
        return
    lag = int(f["lagna.sign"])
    classical = set(REQUIRED_SHADBALA_RUPAS)
    benefics = {
        p
        for p in FULL_PLANET_NAME
        if f.get(f"{p}.natural_nature") in ("NATURAL_BENEFIC", "CONDITIONAL_BENEFIC")
    }
    malefics = {
        p
        for p in FULL_PLANET_NAME
        if f.get(f"{p}.natural_nature") in ("NATURAL_MALEFIC", "CONDITIONAL_MALEFIC")
    }
    mandi_sign = f.get("upagraha.mandi.sign")
    gulika_sign = f.get("upagraha.gulika.sign")
    deb_planets = {
        p for p in classical if f.get(f"{p}.dignity") in ("DEBILITATED", "DEEP_DEBILITATED")
    }

    def _asp(p: str, target_sign: int) -> bool:
        return p in classical and parashari_aspect_strength(p, signs[p], target_sign) == 1.0

    def _assoc_or_asp_planet(target_sign: int, p: str, exclude: str | None = None) -> bool:
        if p == exclude:
            return False
        return signs[p] == target_sign or _asp(p, target_sign)

    def _hemmed_by(target_sign: int, bodies: set[str]) -> bool:
        prev_s, next_s = (target_sign - 2) % 12 + 1, target_sign % 12 + 1
        b_signs = {signs[q] for q in bodies}
        return prev_s in b_signs and next_s in b_signs

    def _house_sign(h: int) -> int:
        return (lag + h - 2) % 12 + 1

    # SC-08-04A: ME/JU/VE dispositors and navamsha lords in house 8
    h8_s = _house_sign(8)
    f["ME_JU_VE.sign_dispositors_in_house_8"] = all(
        signs[SIGN_LORDS[signs[p]]] == h8_s for p in ("ME", "JU", "VE")
    )
    f["ME_JU_VE.navamsha_lords_in_house_8"] = all(
        signs[SIGN_LORDS[f[f"{p}.d9_sign"]]] == h8_s for p in ("ME", "JU", "VE")
    )

    # SC-08-33: max planets in any kendra house
    f["chart.max_planets_in_kendra"] = max(
        sum(1 for p in classical if signs[p] == _house_sign(h)) for h in (1, 4, 7, 10)
    )

    # SC-08-75: house 12 exalted benefic
    h12_s = _house_sign(12)
    f["house_12.has_exalted_benefic"] = any(
        signs[p] == h12_s and f.get(f"{p}.dignity") in ("EXALTED", "DEEP_EXALTED")
        for p in benefics
    )

    for h in range(1, 13):
        hs = _house_sign(h)
        lord = f.get(f"L{h}.planet")
        if not lord:
            continue
        ls = signs[lord]
        d9_s = f[f"{lord}.d9_sign"]
        d9_lord = SIGN_LORDS[d9_s]
        d3_lord = SIGN_LORDS[varga_sign(lon[lord], 3)] if lord in lon else None
        disp = SIGN_LORDS[ls]
        krura = f.get(f"{lord}.in_krura_shashtiamsha")
        ben_occ_h = any(signs[q] == hs for q in benefics)
        mal_occ_h = any(signs[q] == hs for q in malefics)
        ben_assoc_l = any(q != lord and signs[q] == ls for q in benefics)
        mal_assoc_l = any(q != lord and signs[q] == ls for q in malefics)
        ben_asp_l = any(q != lord and _asp(q, ls) for q in benefics)
        mal_asp_l = any(q != lord and _asp(q, ls) for q in malefics)
        mal_asp_h = any(_asp(q, hs) for q in malefics)
        mal_cnt_h = sum(1 for q in malefics if signs[q] == hs)
        mal_cnt_l = sum(1 for q in malefics if q != lord and signs[q] == ls)

        f[f"house_{h}.occupied_by_masculine_planet"] = any(
            signs[q] == hs for q in ("SU", "MA", "JU")
        )
        for p in FULL_PLANET_NAME:
            f[f"house_{h}.associated_with_{p}"] = signs[p] == hs
            f[f"house_{h}.associated_or_aspected_by_{p}"] = signs[p] == hs or _asp(p, hs)
            f[f"house_{h}_lord.associated_with_{p}"] = _assoc_or_asp_planet(ls, p, lord)
            f[f"house_lord_{h}.conjunct_{p}"] = p != lord and signs[p] == ls

        f[f"house_{h}_lord.present"] = True
        f[f"house_{h}_lord.in_kendra_or_trikona"] = f.get(f"{lord}.house") in (1, 4, 5, 7, 9, 10)
        f[f"house_{h}_lord.d9_in_benefic_sign"] = d9_lord in benefics
        f[f"house_{h}_lord.benefic_associated_or_aspected"] = bool(ben_assoc_l or ben_asp_l)
        if krura is not None:
            f[f"house_{h}_lord.in_cruel_shashtyamsha"] = bool(krura)
            f[f"house_{h}_lord.in_benefic_shashtyamsha"] = not bool(krura)
            f[f"house_{h}_lord.in_auspicious_amsha"] = not bool(krura)
        if lord in classical:
            if f.get(f"{lord}.in_gopuramsa") is not None:
                f[f"house_{h}_lord.in_gopuramsha"] = bool(f[f"{lord}.in_gopuramsa"])
            if f.get(f"{lord}.in_vaisheshikamsa") is not None:
                f[f"house_lord_{h}.in_vaisheshikamsha"] = bool(f[f"{lord}.in_vaisheshikamsa"])
            f[f"house_lord_{h}.aspects_own_sign"] = _asp(lord, hs)
        f[f"house_lord_{h}.in_papakartari"] = _hemmed_by(ls, malefics)
        f[f"house_lord_{h}.d9_sign_parity"] = "ODD" if d9_s % 2 == 1 else "EVEN"
        f[f"house_lord_{h}.in_benefic_navamsha"] = d9_lord in benefics
        f[f"house_lord.{h}.with_debilitated"] = any(q != lord and signs[q] == ls for q in deb_planets)
        if mandi_sign is not None:
            f[f"house_lord_{h}.conjunct_mandi"] = ls == int(mandi_sign)
        f[f"house_{h}_or_lord.benefic_associated"] = bool(ben_occ_h or ben_assoc_l)
        f[f"house_{h}_or_lord.malefic_associated"] = bool(mal_occ_h or mal_assoc_l)
        f[f"house_{h}_or_lord.aspected_by_malefic"] = bool(mal_asp_h or mal_asp_l)
        f[f"house_{h}_or_lord.multiple_malefics_associated"] = (mal_cnt_h >= 2) or (mal_cnt_l >= 2)
        if krura is not None:
            f[f"house_{h}_or_lord.in_cruel_amsha"] = bool(krura)
        if mandi_sign is not None or gulika_sign is not None:
            smg = {signs["SA"]}
            if mandi_sign is not None:
                smg.add(int(mandi_sign))
            if gulika_sign is not None:
                smg.add(int(gulika_sign))
            f[f"house_{h}_or_lord.conjunct_SA_MANDI_GULIKA"] = hs in smg or ls in smg

        # Lord's dispositor / d9_lord / d3_lord facts
        for link_name, link_p in (("dispositor", disp), ("d9_lord", d9_lord), ("d3_lord", d3_lord)):
            if not link_p:
                continue
            lps = signs[link_p]
            f[f"house_{h}_lord.{link_name}.is_natural_benefic"] = link_p in benefics
            f[f"house_{h}_lord.{link_name}.aspected_by_benefic"] = any(
                q != link_p and _asp(q, lps) for q in benefics
            )
            f[f"house_{h}_lord.{link_name}.hemmed_by_benefics"] = _hemmed_by(lps, benefics)
            lp_krura = f.get(f"{link_p}.in_krura_shashtiamsha")
            if lp_krura is not None:
                f[f"house_{h}_lord.{link_name}.in_benefic_amsha"] = not bool(lp_krura)
            f[f"house_lord.{h}.{link_name}.aspected_by_benefic"] = f[
                f"house_{h}_lord.{link_name}.aspected_by_benefic"
            ]
            for p in FULL_PLANET_NAME:
                f[f"house_{h}_lord.{link_name}.associated_with_{p}"] = _assoc_or_asp_planet(
                    lps, p, link_p
                )
            for k in range(1, 13):
                other = f.get(f"L{k}.planet")
                if not other:
                    continue
                f[f"house_{h}_lord.{link_name}.associated_with_house_{k}_lord"] = (
                    _assoc_or_asp_planet(lps, other, link_p)
                )
                f[f"house_{h}_lord.{link_name}.aspected_by_house_{k}_lord"] = (
                    other != link_p and _asp(other, lps)
                )

        # Pairwise lord-to-lord relations
        for k in range(1, 13):
            other = f.get(f"L{k}.planet")
            if not other:
                continue
            f[f"house_{h}_lord.associated_with_house_{k}_lord"] = _assoc_or_asp_planet(
                ls, other, lord
            )
            f[f"house_{h}_lord.aspected_by_house_{k}_lord"] = other != lord and _asp(other, ls)
            f[f"house_lord_{h}.conjunct_lord_{k}"] = other != lord and ls == signs[other]
            f[f"house_lord.{h}.mutual_aspect_with_house_lord_{k}"] = (
                other != lord and _asp(lord, signs[other]) and _asp(other, ls)
            )
            f[f"house_lord.{h}.parivartana_with_house_lord_{k}"] = (
                other != lord
                and lord in classical
                and other in classical
                and ls in OWN_SIGNS.get(other, ())
                and signs[other] in OWN_SIGNS.get(lord, ())
            )

    f["house_11_or_3_lord.benefic_associated"] = bool(
        f.get("house_11_or_lord.benefic_associated") or f.get("house_3_or_lord.benefic_associated")
    )
    f["house_11_or_3_lord.malefic_associated"] = bool(
        f.get("house_11_or_lord.malefic_associated") or f.get("house_3_or_lord.malefic_associated")
    )


def enrich_sc04_to_sc07_facts(
    f: dict[str, Any],
    signs: dict[str, int],
    lon: dict[str, float],
    strong: dict[str, bool],
    *,
    md: str | None = None,
    ad: str | None = None,
) -> None:
    """Populate exact SC-04..SC-07 facts (occupants, karaka, group checks, 1-2 hop chains)."""
    if not FULL_PLANET_NAME.keys() <= signs.keys():
        return
    lag = int(f["lagna.sign"])
    classical = set(REQUIRED_SHADBALA_RUPAS)
    benefics = {
        p
        for p in FULL_PLANET_NAME
        if f.get(f"{p}.natural_nature") in ("NATURAL_BENEFIC", "CONDITIONAL_BENEFIC")
    }
    malefics = {
        p
        for p in FULL_PLANET_NAME
        if f.get(f"{p}.natural_nature") in ("NATURAL_MALEFIC", "CONDITIONAL_MALEFIC")
    }
    water_signs = {4, 8, 12}

    def _asp(p: str, target_sign: int) -> bool:
        return p in classical and parashari_aspect_strength(p, signs[p], target_sign) == 1.0

    def _hemmed_by(target_sign: int, bodies: set[str]) -> bool:
        b_signs = {signs[q] for q in bodies}
        return ((target_sign - 2) % 12 + 1) in b_signs and (target_sign % 12 + 1) in b_signs

    def _hs(h: int) -> int:
        return (lag + h - 2) % 12 + 1

    # Planet-level helpers
    for p in FULL_PLANET_NAME:
        krura = f.get(f"{p}.in_krura_shashtiamsha")
        if krura is not None:
            mridu = not bool(krura)
            f[f"{p}.d60_is_mridu"] = mridu
            f[f"{p}.in_mridvamsa"] = mridu
            f[f"{p}.in_mridu_shashtiamsha"] = mridu
            f[f"planet.{p}.d60_is_mridu"] = mridu
        if p in classical:
            if f.get(f"{p}.in_gopuramsa") is not None:
                f[f"{p}.in_gopuramsha"] = bool(f[f"{p}.in_gopuramsa"])
                f[f"planet.{p}.in_gopuramsha"] = bool(f[f"{p}.in_gopuramsa"])
            if f.get(f"{p}.in_paravatamsa") is not None:
                f[f"{p}.in_paravatamsha"] = bool(f[f"{p}.in_paravatamsa"])
        f[f"{p}.conjunct_strong_malefic"] = _any_strength((q for q in malefics if q != p and signs[q] == signs[p]),strong)
        d9_l = SIGN_LORDS[f[f"{p}.d9_sign"]]
        f[f"{p}.in_benefic_navamsha"] = d9_l in benefics
        f[f"{p}.in_benefic_varga"] = d9_l in benefics

    f["SA.conjunct_RA_or_KE"] = signs["SA"] in (signs["RA"], signs["KE"])
    f["MO.conjunct_MA_RA_or_SA"] = signs["MO"] in (signs["MA"], signs["RA"], signs["SA"])

    # Marriage karaka = Venus (classical Parashari Naisargika Karaka)
    ve_s = signs["VE"]
    f["karaka.marriage.dignity"] = f.get("VE.dignity")
    f["karaka.marriage.d9_dignity"] = f.get("VE.d9_dignity")
    f["karaka.marriage.with_malefic"] = any(q != "VE" and signs[q] == ve_s for q in malefics)
    f["karaka.marriage.aspected_by_malefic"] = any(q != "VE" and _asp(q, ve_s) for q in malefics)
    f["karaka.marriage.aspected_by_JU"] = _asp("JU", ve_s)
    f["karaka.marriage.conjunct_JU"] = signs["JU"] == ve_s
    if f.get("VE.in_benefic_varga") is not None:
        f["karaka.marriage.in_benefic_varga"] = bool(f["VE.in_benefic_varga"])

    # SC-07 group predicates
    sa_s = signs["SA"]
    kendra_s = {_hs(h) for h in (1, 4, 7, 10)}
    kt_s = {_hs(h) for h in (1, 4, 5, 7, 9, 10)}
    tri_s = {_hs(h) for h in (1, 5, 9)}
    f["planets.in_kendra_with_saturn_count"] = (
        sum(1 for p in classical if signs[p] == sa_s) if sa_s in kendra_s else 0
    )
    f["planets.in_own_or_trikona_count"] = sum(
        1 for p in classical if signs[p] in OWN_SIGNS.get(p, ()) or signs[p] in tri_s
    )
    f["planets.benefics_in_kendra_or_trikona"] = any(signs[p] in kt_s for p in benefics)
    f["planets.malefics_in_3_6_11"] = any(
        signs[p] in {_hs(h) for h in (3, 6, 11)} for p in malefics
    )
    f["planets.in_kendra_or_trikona"] = any(signs[p] in kt_s for p in classical)
    if all(f.get(f"{p}.dashavarga_count") is not None for p in classical):
        f["planets.in_paravatamsha_or_higher"] = any(
            int(f[f"{p}.dashavarga_count"]) >= 6 for p in classical
        )
    f["houses.6_7_8.occupied_by_benefic"] = any(
        signs[p] in {_hs(h) for h in (6, 7, 8)} for p in benefics
    )
    f["houses.2_and_12.with_malefic"] = any(signs[p] in {_hs(2), _hs(12)} for p in malefics)
    f["houses.2_and_12.aspected_by_benefic"] = any(
        _asp(p, _hs(2)) or _asp(p, _hs(12)) for p in benefics
    )
    f["houses.4_and_8.occupied_by_malefic"] = any(
        signs[p] in {_hs(4), _hs(8)} for p in malefics
    )
    f["houses.trines.all_malefics"] = all(any(signs[p] == ts for p in malefics) for ts in tri_s)
    f["moon_chart.house.8.has_malefic"] = any(
        signs[p] == ((signs["MO"] + 6) % 12 + 1) for p in malefics
    )
    f["upachaya_3_6_11.has_malefic"] = f["planets.malefics_in_3_6_11"]
    f["house.8.dignified_planets_count"] = sum(
        1
        for p in classical
        if signs[p] == _hs(8)
        and f.get(f"{p}.dignity") in ("EXALTED", "DEEP_EXALTED", "OWN", "OWN_SIGN", "MOOLATRIKONA")
    )

    # Relative positions to H1L / H7L / H8L
    l1, l4, l6, l7, l8, l9 = (f.get(f"L{h}.planet") for h in (1, 4, 6, 7, 8, 9))
    if l1:
        f["planet.ME.house_from_H1L"] = ((signs["ME"] - signs[l1]) % 12) + 1
        f["house_10.aspected_by_lord_1"] = _asp(l1, _hs(10))
    if l7:
        f["planet.MO.house_from_H7L"] = ((signs["MO"] - signs[l7]) % 12) + 1
    if l9:
        f["house_10.aspected_by_lord_9"] = _asp(l9, _hs(10))
    if l6:
        f["house_lord.6"] = l6
    if l1 and l4 and l8:
        f["house_lord.8_and_1.conjunct_house_lord_4"] = (
            signs[l8] == signs[l4] and signs[l1] == signs[l4]
        )
    if l8 and (md or ad):
        f["dasha.md_or_ad_lord_connected_to_H8L"] = any(
            p is not None
            and (
                p == l8
                or signs[p] == signs[l8]
                or _asp(p, signs[l8])
                or _asp(l8, signs[p])
            )
            for p in (md, ad)
        )

    # House-level & 1-2 hop dispositor chains for all 12 houses
    for h in range(1, 13):
        hs = _hs(h)
        lord = f.get(f"L{h}.planet")
        if not lord:
            continue
        ls = signs[lord]
        d9_s = f[f"{lord}.d9_sign"]
        d9_l = SIGN_LORDS[d9_s]
        d3_l = SIGN_LORDS[varga_sign(lon[lord], 3)] if lord in lon else None
        r_disp = SIGN_LORDS[ls]
        d9_d9_l = SIGN_LORDS[f[f"{d9_l}.d9_sign"]]
        r_d9_l = SIGN_LORDS[f[f"{r_disp}.d9_sign"]]
        r_d9_d9_l = SIGN_LORDS[f[f"{r_d9_l}.d9_sign"]]

        f[f"house_{h}.is_water_sign"] = hs in water_signs
        f[f"house_{h}.in_benefic_sign"] = SIGN_LORDS[hs] in benefics
        f[f"house_{h}.has_debilitated_planet"] = any(
            signs[p] == hs and f.get(f"{p}.dignity") in ("DEBILITATED", "DEEP_DEBILITATED")
            for p in classical
        )
        f[f"house_{h}.has_combust_planet"] = any(
            signs[p] == hs and f.get(f"{p}.combust") is True for p in classical
        )
        f[f"house_{h}.has_exalted_planet"] = any(
            signs[p] == hs and f.get(f"{p}.dignity") in ("EXALTED", "DEEP_EXALTED")
            for p in classical
        )
        f[f"house_{h}.has_strong_malefic"] = _any_strength((p for p in malefics if signs[p] == hs),strong)
        f[f"house.{h}.has_JU"] = signs["JU"] == hs
        f[f"house.{h}.papakartari"] = _hemmed_by(hs, malefics)
        f[f"house.{h}.in_papa_kartari"] = _hemmed_by(hs, malefics)
        f[f"house.{h}.shubhakartari"] = _hemmed_by(hs, benefics)
        f[f"house.{h}.all_malefics"] = any(signs[p] == hs for p in malefics) and not any(
            signs[p] == hs for p in benefics
        )
        f[f"house.{h}.aspected_by_house_lord_{h}"] = _asp(lord, hs)

        f[f"house_lord.{h}.papakartari"] = _hemmed_by(ls, malefics)
        f[f"house_lord.{h}.in_papa_kartari"] = _hemmed_by(ls, malefics)
        f[f"house_lord.{h}.in_shubha_kartari"] = _hemmed_by(ls, benefics)
        f[f"house_lord.{h}.in_odd_sign"] = ls % 2 == 1
        f[f"house_lord.{h}.in_even_sign"] = ls % 2 == 0
        f[f"house_lord.{h}.in_odd_d9"] = d9_s % 2 == 1
        f[f"house_lord.{h}.in_even_d9"] = d9_s % 2 == 0
        if f.get(f"{lord}.in_krura_shashtiamsha") is not None:
            f[f"house_lord.{h}.in_cruel_amsa"] = bool(f[f"{lord}.in_krura_shashtiamsha"])
        if f.get(f"{lord}.d60_is_mridu") is not None:
            f[f"house_lord.{h}.d60_is_mridu"] = bool(f[f"{lord}.d60_is_mridu"])
            f[f"house_lord_{h}.in_mridu_shashtiamsha"] = bool(f[f"{lord}.d60_is_mridu"])
        if f.get(f"{lord}.in_mridvamsa") is not None:
            f[f"house_lord.{h}.in_mridvamsa"] = bool(f[f"{lord}.in_mridvamsa"])
        if f.get(f"{lord}.in_paravatamsha") is not None:
            f[f"house_lord.{h}.in_paravatamsha"] = bool(f[f"{lord}.in_paravatamsha"])
        if f.get(f"{lord}.in_benefic_varga") is not None:
            f[f"house_lord.{h}.in_benefic_varga"] = bool(f[f"{lord}.in_benefic_varga"])
        f[f"house_lord_{h}.in_benefic_navamsha"] = d9_l in benefics
        if l1:
            f[f"house_lord_{h}.house_from_lord_1"] = ((ls - signs[l1]) % 12) + 1
            if lord == l1:
                rel_l1 = "SAME"
            elif ls == signs[l1]:
                rel_l1 = "CONJUNCT"
            elif l1 in _NATURAL_FRIENDS.get(lord, frozenset()):
                rel_l1 = "FRIEND"
            elif l1 in _NATURAL_ENEMIES.get(lord, frozenset()):
                rel_l1 = "ENEMY"
            else:
                rel_l1 = "NEUTRAL"
            f[f"house_lord_{h}.relation_with_lord_1"] = rel_l1

        for p in FULL_PLANET_NAME:
            f[f"house_lord.{h}.conjunct_{p}"] = p != lord and signs[p] == ls
        for k in range(1, 13):
            other = f.get(f"L{k}.planet")
            if not other:
                continue
            f[f"house_lord.{h}.conjunct_house_lord_{k}"] = other != lord and ls == signs[other]
            f[f"house_lord.{h}.mutual_aspect_house_lord_{k}"] = (
                other != lord and _asp(lord, signs[other]) and _asp(other, ls)
            )

        # 1-hop & 2-hop dispositor chain keys
        for cname, cp in (
            ("rashi_dispositor", r_disp),
            ("d9_dispositor", d9_l),
            ("d9_dispositor.d9_dispositor", d9_d9_l),
            ("rashi_d9_dispositor.d9_dispositor", r_d9_d9_l),
            ("d9_lord", d9_l),
        ):
            cps = signs[cp]
            f[f"house_lord_{h}.{cname}.house"] = f.get(f"{cp}.house")
            f[f"house_lord_{h}.{cname}.dignity"] = f.get(f"{cp}.dignity")
            f[f"house_lord_{h}.{cname}.is_combust"] = f.get(f"{cp}.combust")
            f[f"house_lord_{h}.{cname}.is_strong"] = strong.get(cp)
            f[f"house_lord_{h}.{cname}.conjunct_lord_{h}"] = cp != lord and cps == ls
            f[f"house_lord_{h}.{cname}.aspected_by_lord_{h}"] = cp != lord and _asp(lord, cps)
            f[f"house_lord.{h}.{cname}.is_combust"] = f.get(f"{cp}.combust")
            f[f"house_lord.{h}.{cname}.in_papa_kartari"] = _hemmed_by(cps, malefics)
            f[f"house_lord.{h}.{cname}.aspected_by_malefic"] = any(
                q != cp and _asp(q, cps) for q in malefics
            )
        if d3_l:
            f[f"house_lord.{h}.d3_lord.house"] = f.get(f"{d3_l}.house")
            f[f"house_lord.{h}.d3_lord.is_benefic"] = d3_l in benefics


def enrich_sc09_sc10_sc12_ukc4_facts(
    f: dict[str, Any],
    signs: dict[str, int],
    lon: dict[str, float],
    strong: dict[str, bool],
) -> None:
    """Populate exact SC-09, SC-10, SC-12, and UK-K1C4 facts with zero heuristics."""
    if not FULL_PLANET_NAME.keys() <= signs.keys():
        return
    lag = int(f["lagna.sign"])
    classical = set(REQUIRED_SHADBALA_RUPAS)
    benefics = {
        p
        for p in FULL_PLANET_NAME
        if f.get(f"{p}.natural_nature") in ("NATURAL_BENEFIC", "CONDITIONAL_BENEFIC")
    }
    malefics = {
        p
        for p in FULL_PLANET_NAME
        if f.get(f"{p}.natural_nature") in ("NATURAL_MALEFIC", "CONDITIONAL_MALEFIC")
    }

    def _asp(p: str, target_sign: int) -> bool:
        return p in classical and parashari_aspect_strength(p, signs[p], target_sign) == 1.0

    def _hs(h: int) -> int:
        return (lag + h - 2) % 12 + 1

    def _h_from(s: int, ref_s: int) -> int:
        return ((s - ref_s) % 12) + 1

    kendra_s = {_hs(h) for h in (1, 4, 7, 10)}
    tri_s = {_hs(h) for h in (1, 5, 9)}
    kt_s = kendra_s | tri_s
    apo_s = {_hs(h) for h in (3, 6, 9, 12)}
    dust_s = {_hs(h) for h in (6, 8, 12)}
    h1_6_s = {_hs(h) for h in range(1, 7)}
    h7_12_s = {_hs(h) for h in range(7, 13)}

    # SC-09 exact facts
    f["chart.debilitated_navamsha_count"] = sum(
        1 for p in classical if f.get(f"{p}.d9_dignity") in ("DEBILITATED", "DEEP_DEBILITATED")
    )
    if f.get("chart.exalted_planet_aspected_by_friend_count") is not None:
        f["chart.exalted_planet_aspected_by_friend"] = (
            int(f["chart.exalted_planet_aspected_by_friend_count"]) >= 1
        )
    f["chart.benefics_in_houses_10_11_12_1_2_3"] = any(
        signs[p] in {_hs(h) for h in (10, 11, 12, 1, 2, 3)} for p in benefics
    )
    f["chart.benefics_in_kendra_or_trikona"] = any(signs[p] in kt_s for p in benefics)
    f["chart.malefics_in_3_6_11"] = any(
        signs[p] in {_hs(h) for h in (3, 6, 11)} for p in malefics
    )
    f["ME.aspects_JU"] = _asp("ME", signs["JU"])
    deb_c = [p for p in classical if f.get(f"{p}.dignity") in ("DEBILITATED", "DEEP_DEBILITATED")]
    f["chart.debilitated_planet_sign_lord_in_kendra"] = any(
        signs[SIGN_LORDS[signs[p]]] in kendra_s for p in deb_c
    )
    f["chart.debilitated_planet_exaltation_lord_in_kendra"] = any(
        signs[SIGN_LORDS[EXALT_SIGNS[p]]] in kendra_s for p in deb_c
    )
    f["chart.debilitated_rashi_exalted_d9"] = any(
        f.get(f"{p}.dignity") in ("DEBILITATED", "DEEP_DEBILITATED")
        and f.get(f"{p}.d9_dignity") in ("EXALTED", "DEEP_EXALTED")
        for p in classical
    )
    f["chart.exalted_rashi_debilitated_d9"] = any(
        f.get(f"{p}.dignity") in ("EXALTED", "DEEP_EXALTED")
        and f.get(f"{p}.d9_dignity") in ("DEBILITATED", "DEEP_DEBILITATED")
        for p in classical
    )
    f["chart.exalted_planets_in_houses_1_to_6"] = sum(
        1
        for p in classical
        if f.get(f"{p}.dignity") in ("EXALTED", "DEEP_EXALTED") and signs[p] in h1_6_s
    )
    f["MO.adhi_yoga_benefics_6_7_8"] = sum(
        1 for p in ("JU", "VE", "ME") if _h_from(signs[p], signs["MO"]) in (6, 7, 8)
    )
    f["MO.in_kendra_from_lagna"] = signs["MO"] in kendra_s
    f["MO.conjunct_non_sun_planet"] = any(
        p not in ("MO", "SU") and signs[p] == signs["MO"] for p in classical
    )
    mo_prev, mo_next = (signs["MO"] - 2) % 12 + 1, signs["MO"] % 12 + 1
    non_sun = {signs[p] for p in classical if p not in ("MO", "SU")}
    f["MO.flanked_excluding_sun"] = mo_prev in non_sun or mo_next in non_sun

    # SC-10 exact facts
    if f.get("lagna.in_gandanta") is not None:
        f["lagna.is_in_gandanta"] = bool(f["lagna.in_gandanta"])
    f["lagna.aspected_by_JU"] = _asp("JU", lag)
    f["lagna.has_benefic"] = any(signs[p] == lag for p in benefics)
    f["MA.house_from_MO"] = _h_from(signs["MA"], signs["MO"])
    f["SU.house_from_MO"] = _h_from(signs["SU"], signs["MO"])
    f["chart.all_planets_in_apoklima"] = all(signs[p] in apo_s for p in classical)
    if all(p in strong for p in classical):
        f["chart.all_planets_weak"] = all(not strong[p] for p in classical)
    f["benefics_in_6_8_12"] = any(signs[p] in dust_s for p in benefics)
    f["kendra_or_trikona.has_malefic"] = any(signs[p] in kt_s for p in malefics)
    mo_kendra_s = {(signs["MO"] + h - 2) % 12 + 1 for h in (1, 4, 7, 10)}
    f["kendra_from_MO.has_malefic"] = any(signs[p] in mo_kendra_s for p in malefics)
    f["chart.conjunction_MA_JU_SA_MO"] = len({signs[p] for p in ("MA", "JU", "SA", "MO")}) == 1
    f["chart.conjunction_SU_MO_MA_JU"] = len({signs[p] for p in ("SU", "MO", "MA", "JU")}) == 1
    f["chart.conjunction_SU_SA_MA_MO"] = len({signs[p] for p in ("SU", "SA", "MA", "MO")}) == 1

    # SC-12 exact facts
    mo_lord = SIGN_LORDS[signs["MO"]]
    f["MO_sign_lord.house"] = f.get(f"{mo_lord}.house")
    f["MO_sign_lord.conjunct_malefic"] = any(
        q != mo_lord and signs[q] == signs[mo_lord] for q in malefics
    )
    f["chart.all_planets_in_houses_1_to_6"] = all(signs[p] in h1_6_s for p in classical)
    f["chart.all_planets_in_houses_7_to_12"] = all(signs[p] in h7_12_s for p in classical)
    f["chart.malefics_in_7_to_12"] = all(signs[p] in h7_12_s for p in malefics)
    f["chart.strong_benefics_in_1_to_6"] = _any_strength((p for p in benefics if signs[p] in h1_6_s),strong)
    f["chart.benefics_in_kendra"] = any(signs[p] in kendra_s for p in benefics)
    f["chart.count_in_1_4_5_7_8_9_10_11"] = sum(
        1 for p in classical if _h_from(signs[p], lag) in (1, 4, 5, 7, 8, 9, 10, 11)
    )
    l1, l9, l10, l11 = (f.get(f"L{h}.planet") for h in (1, 9, 10, 11))
    if l1:
        f["JU.in_kendra_from_L1"] = _h_from(signs["JU"], signs[l1]) in (1, 4, 7, 10)
        f["house_1_lord.conjunct_SU"] = signs[l1] == signs["SU"]
    f["chart.malefics_outside_kendra_trikona"] = all(signs[p] not in kt_s for p in malefics)
    f["chart.planets_in_trikona_count"] = sum(1 for p in classical if signs[p] in tri_s)
    f["chart.all_planets_in_one_sign"] = len({signs[p] for p in classical}) == 1
    f["chart.kendras_free_of_benefics"] = not any(signs[p] in kendra_s for p in benefics)
    f["chart.trikonas_free_of_malefics"] = not any(signs[p] in tri_s for p in malefics)
    jsmv = ("JU", "SA", "MA", "VE")
    f["chart.JU_SA_MA_VE_mutual_kendra_or_trikona"] = all(
        _h_from(signs[a], signs[b]) in (1, 4, 5, 7, 9, 10) for a in jsmv for b in jsmv if a != b
    )
    f["chart.benefics_in_all_4_kendras"] = all(
        any(signs[p] == ks for p in benefics) for ks in kendra_s
    )
    f["chart.all_planets_deeply_exalted"] = all(
        f.get(f"{p}.dignity") == "DEEP_EXALTED" for p in classical
    )
    if all(f.get(f"{p}.in_vaisheshikamsa") is not None for p in benefics):
        f["chart.benefics_in_vaisheshikamsha"] = any(
            bool(f[f"{p}.in_vaisheshikamsa"]) for p in benefics
        )

    # UK-K1C4 exact facts
    ju_houses = {h for h in range(1, 13) if f.get(f"L{h}.planet") == "JU"}
    f["JU.lord_of_H3_or_H12"] = bool(ju_houses & {3, 12})
    f["JU.lord_of_H8"] = 8 in ju_houses
    if l1:
        f["L1.exalted"] = f.get(f"{l1}.dignity") in ("EXALTED", "DEEP_EXALTED")
        f["L1.in_house"] = f.get(f"{l1}.house")
    if l9 and l10:
        conj910 = signs[l9] == signs[l10]
        f["H9_H10.lords_conjunct_in_9_or_10"] = conj910 and signs[l9] in {_hs(9), _hs(10)}
        mut910 = l9 != l10 and _asp(l9, signs[l10]) and _asp(l10, signs[l9])
        f["H9_H10.lords_mutual_aspect"] = mut910
        pariv910 = (
            l9 != l10
            and l9 in classical
            and l10 in classical
            and signs[l9] in OWN_SIGNS.get(l10, ())
            and signs[l10] in OWN_SIGNS.get(l9, ())
        )
        f["H9_H10.lords_parivartana"] = pariv910
        f["H9_H10.lords_threefold_sambandha"] = bool(conj910 and mut910 and pariv910)
        f["H9_H10.lords_in_mutual_kendra"] = _h_from(signs[l9], signs[l10]) in (1, 4, 7, 10)
        if l9 in strong and l10 in strong:
            f["H9_H10.lords_strong"] = strong[l9] and strong[l10]
        if l11:
            f["H9_H10.lords_free_from_11th_lordship"] = l9 != l11 and l10 != l11
        kt_other = {f.get(f"L{h}.planet") for h in (1, 4, 5, 7)}
        f["H9_H10.connected_with_H1_H4_H5_H7_lords"] = any(
            kp is not None
            and (
                signs[lp] == signs[kp]
                or _asp(lp, signs[kp])
                or _asp(kp, signs[lp])
            )
            for lp in (l9, l10)
            for kp in kt_other
        )


def enrich_sc03_chain_facts(
    f: dict[str, Any],
    signs: dict[str, int],
    lon: dict[str, float],
    strong: dict[str, bool],
) -> None:
    """Resolve exact SC-03 recursive dispositor/D3/D7/D9 chain facts with zero heuristics."""
    if not FULL_PLANET_NAME.keys() <= signs.keys():
        return
    lag = int(f["lagna.sign"])
    classical = set(REQUIRED_SHADBALA_RUPAS)
    benefics = {
        p
        for p in FULL_PLANET_NAME
        if f.get(f"{p}.natural_nature") in ("NATURAL_BENEFIC", "CONDITIONAL_BENEFIC")
    }
    malefics = {
        p
        for p in FULL_PLANET_NAME
        if f.get(f"{p}.natural_nature") in ("NATURAL_MALEFIC", "CONDITIONAL_MALEFIC")
    }
    deb_planets = {
        p for p in classical if f.get(f"{p}.dignity") in ("DEBILITATED", "DEEP_DEBILITATED")
    }
    gulika_sign = f.get("upagraha.gulika.sign")

    def _asp(p: str, target_sign: int) -> bool:
        return p in classical and parashari_aspect_strength(p, signs[p], target_sign) == 1.0

    def _step(planet: str, link: str) -> str | None:
        if link == "sign_lord":
            return SIGN_LORDS[signs[planet]]
        div_map = {"d3_lord": 3, "d7_lord": 7, "d9_lord": 9, "d10_lord": 10, "d12_lord": 12}
        div = div_map.get(link)
        if div is None or planet not in lon:
            return None
        return SIGN_LORDS[varga_sign(lon[planet], div)]

    def _populate_terminal(prefix: str, cur: str) -> None:
        cs = signs[cur]
        f[prefix] = cur
        f[f"{prefix}.house"] = f.get(f"{cur}.house")
        f[f"{prefix}.dignity"] = f.get(f"{cur}.dignity")
        if cur in strong:
            f[f"{prefix}.is_strong"] = strong[cur]
            f[f"{prefix}.is_weak"] = not strong[cur]
        f[f"{prefix}.with_benefic"] = any(q != cur and signs[q] == cs for q in benefics)
        f[f"{prefix}.with_malefic"] = any(q != cur and signs[q] == cs for q in malefics)
        f[f"{prefix}.multiple_malefics"] = (
            sum(1 for q in malefics if q != cur and signs[q] == cs) >= 2
        )
        f[f"{prefix}.aspected_by_benefic"] = any(q != cur and _asp(q, cs) for q in benefics)
        f[f"{prefix}.aspected_by_debilitated"] = any(
            q != cur and _asp(q, cs) for q in deb_planets
        )
        if gulika_sign is not None:
            f[f"{prefix}.conjoined_with_gulika"] = cs == int(gulika_sign)
        krura = f.get(f"{cur}.in_krura_shashtiamsha")
        if krura is not None:
            f[f"{prefix}.in_cruel_d60"] = bool(krura)
            f[f"{prefix}.in_benefic_d60"] = not bool(krura)
            f[f"{prefix}.in_mridvamsa"] = not bool(krura)
        if cur in classical:
            if f.get(f"{cur}.in_vaisheshikamsa") is not None:
                f[f"{prefix}.in_vaisheshikamsa"] = bool(f[f"{cur}.in_vaisheshikamsa"])
            if f.get(f"{cur}.in_gopuramsa") is not None:
                f[f"{prefix}.in_gopuramsa"] = bool(f[f"{cur}.in_gopuramsa"])
            if f.get(f"{cur}.in_airavatamsa") is not None:
                f[f"{prefix}.in_airavatamsa"] = bool(f[f"{cur}.in_airavatamsa"])
        f[f"{prefix}.in_cruel_d9"] = SIGN_LORDS[f[f"{cur}.d9_sign"]] in malefics
        l2 = f.get("L2.planet")
        if l2:
            f[f"{prefix}.is_friend_of_H2_lord"] = l2 in _NATURAL_FRIENDS.get(cur, frozenset())
        for p in FULL_PLANET_NAME:
            f[f"{prefix}.aspected_by_{p}"] = p != cur and _asp(p, cs)
            f[f"{prefix}.conjoined_with_{p}"] = p != cur and signs[p] == cs
        for k in range(1, 13):
            other = f.get(f"L{k}.planet")
            if not other:
                continue
            f[f"{prefix}.aspected_by_house_lord_{k}"] = other != cur and _asp(other, cs)
            f[f"{prefix}.conjoined_with_house_lord_{k}"] = other != cur and signs[other] == cs

    chains: list[tuple[int, str, tuple[str, ...]]] = [
        (1, "lord", ()),
        (1, "lord", ("d9_lord",)),
        (1, "lord", ("d9_lord", "sign_lord")),
        (1, "lord", ("d9_lord", "sign_lord", "d9_lord")),
        (1, "lord", ("d3_lord", "d7_lord")),
        (2, "lord", ()),
        (2, "lord", ("d9_lord",)),
        (2, "lord", ("sign_lord", "d9_lord")),
        (2, "lord", ("d3_lord", "d9_lord")),
        (2, "d9_lord", ("d9_lord",)),
        (10, "lord", ("d9_lord", "d7_lord")),
        (10, "lord", ("d3_lord", "d7_lord")),
        (11, "lord", ()),
        (11, "lord", ("d9_lord", "sign_lord")),
        (12, "lord", ("d9_lord",)),
    ]
    for h, start_kind, links in chains:
        if start_kind == "lord":
            cur: str | None = f.get(f"L{h}.planet")
            prefix = f"H{h}.lord"
        else:
            hs = (lag + h - 2) % 12 + 1
            lord = f.get(f"L{h}.planet")
            cur = SIGN_LORDS[f[f"{lord}.d9_sign"]] if lord else None
            prefix = f"H{h}.d9_lord"
            if hs and not cur:
                continue
        for link in links:
            if not cur:
                break
            cur = _step(cur, link)
            prefix = f"{prefix}.{link}"
        if cur:
            _populate_terminal(prefix, cur)

    l10 = f.get("L10.planet")
    l11 = f.get("L11.planet")
    if l10 and l11:
        h10_d9_l = SIGN_LORDS[f[f"{l10}.d9_sign"]]
        f["H11.lord.conjoined_with_H10_d9_lord"] = signs[l11] == signs[h10_d9_l]


_SHIRSHODAYA_SIGNS: frozenset[int] = frozenset({3, 5, 6, 7, 8, 11})


def enrich_sc11_sc15_ph24_uk2_facts(
    f: dict[str, Any],
    signs: dict[str, int],
    lon: dict[str, float],
    shadbala_full: dict[str, dict[str, Any]],
) -> None:
    """Populate exact SC-11, SC-15, PH-24 (AV/SAV), and UK-K2C2 facts."""
    if not FULL_PLANET_NAME.keys() <= signs.keys():
        return
    from parashar.astrocore.strength import ashtakavarga as _av

    lag = int(f["lagna.sign"])
    classical = set(REQUIRED_SHADBALA_RUPAS)
    benefics = {
        p
        for p in FULL_PLANET_NAME
        if f.get(f"{p}.natural_nature") in ("NATURAL_BENEFIC", "CONDITIONAL_BENEFIC")
    }
    malefics = {
        p
        for p in FULL_PLANET_NAME
        if f.get(f"{p}.natural_nature") in ("NATURAL_MALEFIC", "CONDITIONAL_MALEFIC")
    }
    deb_c = {p for p in classical if f.get(f"{p}.dignity") in ("DEBILITATED", "DEEP_DEBILITATED")}
    ex_c = {p for p in classical if f.get(f"{p}.dignity") in ("EXALTED", "DEEP_EXALTED")}

    def _asp(p: str, target_sign: int) -> bool:
        return p in classical and parashari_aspect_strength(p, signs[p], target_sign) == 1.0

    def _hemmed_by(target_sign: int, bodies: set[str]) -> bool:
        b_signs = {signs[q] for q in bodies}
        return ((target_sign - 2) % 12 + 1) in b_signs and (target_sign % 12 + 1) in b_signs

    def _h_from(s: int, ref_s: int) -> int:
        return ((s - ref_s) % 12) + 1

    # PH-24 exact BAV / SAV
    av = _av(lag, signs)
    bav = av["bav"]
    sav = av["sav"]
    for h in range(1, 13):
        hs = (lag + h - 2) % 12 + 1
        f[f"sav.house_{h}_bindus"] = int(sav[hs - 1])
    if "MA" in bav:
        ma_3rd_sign = (signs["MA"] + 1) % 12 + 1
        f["ashtakavarga.mars.bindus_in_3rd_from_mars"] = int(bav["MA"][ma_3rd_sign - 1])
    if "ME" in bav:
        me_4th_sign = (signs["ME"] + 2) % 12 + 1
        f["ashtakavarga.mercury.bindus_in_4th_from_mercury"] = int(bav["ME"][me_4th_sign - 1])

    # SC-11 exact facts
    mo_s = signs["MO"]
    mo_disp = SIGN_LORDS[mo_s]
    f["MO.in_benefic_d9"] = SIGN_LORDS[f["MO.d9_sign"]] in benefics
    if "MO" in lon:
        f["MO.in_benefic_d3"] = SIGN_LORDS[varga_sign(lon["MO"], 3)] in benefics
    if f.get("MO.is_waxing") is not None:
        waxing = bool(f["MO.is_waxing"])
        f["MO.is_bright"] = waxing
        f["chart.paksha"] = "SHUKLA" if waxing else "KRISHNA"
    if f.get("natal.birth_time_period") in ("DAY", "NIGHT"):
        f["chart.is_night_birth"] = f["natal.birth_time_period"] == "NIGHT"
    f["MO.aspected_by_dispositor"] = _asp(mo_disp, mo_s)
    f["MO.dispositor.house"] = f.get(f"{mo_disp}.house")
    f["MO.dispositor.aspected_by_benefic"] = any(
        q != mo_disp and _asp(q, signs[mo_disp]) for q in benefics
    )
    f["house_lord_8.code"] = f.get("L8.planet")
    for bp in ("JU", "ME", "VE"):
        f[f"{bp}.afflicted_by_malefic"] = any(
            q != bp and (signs[q] == signs[bp] or _asp(q, signs[bp])) for q in malefics
        )
    f["benefics.in_benefic_d9"] = all(
        SIGN_LORDS[f[f"{bp}.d9_sign"]] in benefics for bp in ("JU", "VE", "ME")
    )
    f["benefics.house_from_MO"] = [_h_from(signs[bp], mo_s) for bp in ("JU", "VE", "ME")]
    f["all_planets.in_shirshodaya_and_benefic_d9"] = all(
        signs[p] in _SHIRSHODAYA_SIGNS and SIGN_LORDS[f[f"{p}.d9_sign"]] in benefics
        for p in classical
    )

    # SC-15 Jupiter exact Shadbala components & states
    ju_s = signs["JU"]
    f["JU.conjunct_debilitated"] = any(q != "JU" and signs[q] == ju_s for q in deb_c)
    f["JU.conjunct_exalted"] = any(q != "JU" and signs[q] == ju_s for q in ex_c)
    if f.get("JU.dashavarga_count") is not None:
        f["JU.varga_status"] = (
            "PARAVATADI" if int(f["JU.dashavarga_count"]) >= 6 else "ORDINARY"
        )
    ju_sb = shadbala_full.get("JU") or {}
    if ju_sb:
        # BPHS Ch. 27 virupa benchmarks (Jupiter)
        for col, key, thresh in (
            ("sthana", "JU.sthana_bala", 165.0),
            ("dig", "JU.dig_bala", 35.0),
            ("kala", "JU.kala_bala", 50.0),
            ("naisargika", "JU.naisargika_bala", 30.0),
            ("drik", "JU.drik_bala", 0.0),
        ):
            val = ju_sb.get(col)
            if val is not None:
                f[key] = "STRONG" if float(val) >= thresh else "WEAK"

    # UK-K2C2 exact facts
    l7 = f.get("L7.planet")
    l9 = f.get("L9.planet")
    if l9:
        f["SA.house_from_lord_9"] = _h_from(signs["SA"], signs[l9])
        l9_8th_s = (signs[l9] + 6) % 12 + 1
        l9_8th_l = SIGN_LORDS[l9_8th_s]
        f["house_lord_from_9_8th.conjunct_nodes"] = signs[l9_8th_l] in (signs["RA"], signs["KE"])
    f["SA.navamsha_parity"] = "ODD" if f["SA.d9_sign"] % 2 == 1 else "EVEN"
    f["VE.conjunct_nodes"] = signs["VE"] in (signs["RA"], signs["KE"])
    f["VE.malefics_in_4_8_from"] = any(
        _h_from(signs[q], signs["VE"]) in (4, 8) for q in malefics
    )
    if l7:
        f["lord_7_and_VE.benefic_aspect"] = any(
            q != l7 and _asp(q, signs[l7]) for q in benefics
        ) and any(q != "VE" and _asp(q, signs["VE"]) for q in benefics)
        f["lord_7_and_VE.papakartari"] = _hemmed_by(signs[l7], malefics) and _hemmed_by(
            signs["VE"], malefics
        )


def enrich_ph06_ph10_ukc3_ukc8_facts(
    f: dict[str, Any],
    signs: dict[str, int],
    lon: dict[str, float],
    strong: dict[str, bool],
) -> None:
    """Populate exact PH-06, PH-10, UK-K1C3, and natal UK-K1C8 facts with zero heuristics."""
    if not FULL_PLANET_NAME.keys() <= signs.keys():
        return
    lag = int(f["lagna.sign"])
    classical = set(REQUIRED_SHADBALA_RUPAS)
    benefics = {
        p
        for p in FULL_PLANET_NAME
        if f.get(f"{p}.natural_nature") in ("NATURAL_BENEFIC", "CONDITIONAL_BENEFIC")
    }
    malefics = {
        p
        for p in FULL_PLANET_NAME
        if f.get(f"{p}.natural_nature") in ("NATURAL_MALEFIC", "CONDITIONAL_MALEFIC")
    }

    def _asp(p: str, target_sign: int) -> bool:
        return p in classical and parashari_aspect_strength(p, signs[p], target_sign) == 1.0

    def _hs(h: int) -> int:
        return (lag + h - 2) % 12 + 1

    def _h_from(s: int, ref_s: int) -> int:
        return ((s - ref_s) % 12) + 1

    # PH-06 exact yoga facts
    mo_s = signs["MO"]
    f["lunar_yoga.planet_in_kendra_from_moon"] = any(
        p not in ("MO", "SU") and _h_from(signs[p], mo_s) in (1, 4, 7, 10) for p in classical
    )
    f["moon.in_kendra_with_planet"] = any(
        p not in ("MO", "SU") and signs[p] == mo_s for p in classical
    )
    if f.get("MO.in_kendra_from_lagna") is not None:
        f["lunar_yoga.kemadruma_cancelled"] = (
            f["lunar_yoga.planet_in_kendra_from_moon"]
            or f["moon.in_kendra_with_planet"]
            or bool(f["MO.in_kendra_from_lagna"])
        )
    upachaya_lag = {_hs(h) for h in (3, 6, 10, 11)}
    upachaya_mo = {(mo_s + h - 2) % 12 + 1 for h in (3, 6, 10, 11)}
    f["yoga.all_benefics_in_upachaya_from_lagna"] = all(
        signs[p] in upachaya_lag for p in ("JU", "VE", "ME")
    )
    f["yoga.all_benefics_in_upachaya_from_moon"] = all(
        signs[p] in upachaya_mo for p in ("JU", "VE", "ME")
    )
    f["yoga.benefics_in_6_7_8_from_lagna"] = all(
        _h_from(signs[p], lag) in (6, 7, 8) for p in ("JU", "VE", "ME")
    )
    ben_houses = sorted({_h_from(signs[p], lag) for p in ("JU", "VE", "ME")})
    f["yoga.benefics_span_house_count"] = len(ben_houses)
    f["yoga.benefics_consecutive_houses"] = ben_houses == list(
        range(ben_houses[0], ben_houses[0] + len(ben_houses))
    )
    dust_s = {_hs(h) for h in (6, 8, 12)}
    kt_s = {_hs(h) for h in (1, 4, 5, 7, 9, 10)}
    dust_lords = {f.get(f"L{h}.planet") for h in (6, 8, 12)}
    kt_lords = {f.get(f"L{h}.planet") for h in (1, 4, 5, 7, 9, 10)}
    f["yoga.dusthana_lords_strong_in_kendra_trikona"] = _any_strength((p for p in dust_lords if p is None or signs[p] in kt_s), strong,True)
    f["yoga.kendra_trikona_lords_weak_in_dusthana"] = _any_strength((p for p in kt_lords if p is None or signs[p] in dust_s), strong,False)
    f["yoga.dusthana_lords_weak_in_dusthana"] = _any_strength((p for p in dust_lords if p is None or signs[p] in dust_s), strong,False)
    f["yoga.kendra_trikona_lords_strong_in_kendra_trikona"] = _any_strength((p for p in kt_lords if p is None or signs[p] in kt_s), strong,True)

    l1, l2, l7, l8, l12 = (f.get(f"L{h}.planet") for h in (1, 2, 7, 8, 12))
    if l1:
        d1 = SIGN_LORDS[signs[l1]]
        d2 = SIGN_LORDS[signs[d1]]
        f["lagna_lord.dispositor.dignity"] = f.get(f"{d1}.dignity")
        f["lagna_lord.dispositor.house_from_lagna"] = f.get(f"{d1}.house")
        f["lagna_lord.dispositor_dispositor.dignity"] = f.get(f"{d2}.dignity")
        f["lagna_lord.dispositor_dispositor.house_from_lagna"] = f.get(f"{d2}.house")
        f["lagna_lord.exalted"] = f.get(f"{l1}.dignity") in ("EXALTED", "DEEP_EXALTED")
        f["lagna.conjunct_or_aspected_by_own_lord"] = signs[l1] == lag or _asp(l1, lag)
        f["lagna_lord.aspected_by_kendra_trikona_benefic"] = any(
            q is not None and q != l1 and q in benefics and _asp(q, signs[l1]) for q in kt_lords
        )
        f["lagna_lord_dispositor.aspected_by_benefic"] = any(
            q != d1 and _asp(q, signs[d1]) for q in benefics
        )
    f["lagna.conjunct_or_aspected_by_benefic"] = any(
        signs[q] == lag or _asp(q, lag) for q in benefics
    )

    # PH-10 exact facts
    f["venus.aspected_by_mars_or_saturn"] = _asp("MA", signs["VE"]) or _asp("SA", signs["VE"])
    if "VE" in lon:
        f["venus.in_mars_or_saturn_varga"] = any(
            SIGN_LORDS[varga_sign(lon["VE"], d)] in ("MA", "SA") for d in (1, 9)
        )
    f["house_7.occupied_by_neuter_planet"] = any(signs[q] == _hs(7) for q in ("ME", "SA"))
    l_2712 = [p for p in (l2, l7, l12) if p]
    if l_2712:
        f["lords_2_7_12.aspected_by_jupiter"] = all(_asp("JU", signs[p]) for p in l_2712)
        f["lords_2_7_12.in_kendra_or_trikona"] = all(signs[p] in kt_s for p in l_2712)

    # UK-K1C3 exact facts
    f["malefics.houses"] = [_h_from(signs[q], lag) for q in malefics]
    if l8:
        f["L8.aspects_lagna"] = _asp(l8, lag)
        f["L8.aspects_moon"] = _asp(l8, mo_s)
        targets = {signs[l8], mo_s} | ({signs[l1]} if l1 else set())
        f["MA.aspects_L1_MO_or_L8"] = any(_asp("MA", ts) for ts in targets)
        f["SA.aspects_L1_MO_or_L8"] = any(_asp("SA", ts) for ts in targets)

    # UK-K1C8 exact natal Moon facts (external menarche/remedy/eclipse stay honest UNKNOWN)
    f["MO.birth_nakshatra"] = f.get("moon.nakshatra")
    f["MO.birth_in_gandanta"] = f.get("moon.in_gandanta")


def enrich_wave_a_sc_facts(
    f: dict[str, Any],
    signs: dict[str, int],
    lon: dict[str, float],
    strong: dict[str, bool],
    shadbala_rupas: dict[str, float],
) -> None:
    """Wave A: exact SC-04/05/06/07/08/09/10 predicates with zero heuristics."""
    if not FULL_PLANET_NAME.keys() <= signs.keys():
        return
    lag = int(f["lagna.sign"])
    classical = set(REQUIRED_SHADBALA_RUPAS)
    benefics = {
        p
        for p in FULL_PLANET_NAME
        if f.get(f"{p}.natural_nature") in ("NATURAL_BENEFIC", "CONDITIONAL_BENEFIC")
    }
    malefics = {
        p
        for p in FULL_PLANET_NAME
        if f.get(f"{p}.natural_nature") in ("NATURAL_MALEFIC", "CONDITIONAL_MALEFIC")
    }
    water_signs = {4, 8, 12}
    mandi_sign = f.get("upagraha.mandi.sign")
    gulika_sign = f.get("upagraha.gulika.sign")
    deb_c = {p for p in classical if f.get(f"{p}.dignity") in ("DEBILITATED", "DEEP_DEBILITATED")}
    comb_c = {p for p in classical if f.get(f"{p}.combust") is True}

    def _asp(p: str, target_sign: int) -> bool:
        return p in classical and parashari_aspect_strength(p, signs[p], target_sign) == 1.0

    def _hemmed_by(target_sign: int, bodies: set[str]) -> bool:
        b_signs = {signs[q] for q in bodies}
        return ((target_sign - 2) % 12 + 1) in b_signs and (target_sign % 12 + 1) in b_signs

    def _hs(h: int) -> int:
        return (lag + h - 2) % 12 + 1

    def _h_from(s: int, ref_s: int) -> int:
        return ((s - ref_s) % 12) + 1

    def _rel(p1: str, p2: str) -> str:
        if p1 == p2:
            return "SAME"
        if p2 in _NATURAL_FRIENDS.get(p1, frozenset()):
            return "FRIEND"
        if p2 in _NATURAL_ENEMIES.get(p1, frozenset()):
            return "ENEMY"
        return "NEUTRAL"

    def _pariv(p1: str, p2: str) -> bool:
        return (
            p1 != p2
            and p1 in classical
            and p2 in classical
            and signs[p1] in OWN_SIGNS.get(p2, ())
            and signs[p2] in OWN_SIGNS.get(p1, ())
        )

    def _d9_pariv(p1: str, p2: str) -> bool:
        return (
            p1 != p2
            and p1 in classical
            and p2 in classical
            and f[f"{p1}.d9_sign"] in OWN_SIGNS.get(p2, ())
            and f[f"{p2}.d9_sign"] in OWN_SIGNS.get(p1, ())
        )

    l1, l2, l4, l5, l6, l7, l8, l9, l10, l11, l12 = (
        f.get(f"L{h}.planet") for h in (1, 2, 4, 5, 6, 7, 8, 9, 10, 11, 12)
    )
    dust_lords = {p for p in (l6, l8, l12) if p}
    mal_signs = {signs[q] for q in malefics}

    # --- SC-04 ---
    f["MA.d9_sign_parity"] = "ODD" if f["MA.d9_sign"] % 2 == 1 else "EVEN"
    f["MA.in_papakartari"] = _hemmed_by(signs["MA"], malefics)
    f["lagna.is_water_sign"] = lag in water_signs
    h3_s = _hs(3)
    f["house_3.sign_parity"] = "ODD" if h3_s % 2 == 1 else "EVEN"
    f["house_3.in_malefic_sign"] = SIGN_LORDS[h3_s] in malefics
    if mandi_sign is not None:
        f["house_3.has_mandi"] = int(mandi_sign) == h3_s
    if l4:
        f["house_lord_4.conjunct_combust"] = any(q != l4 and signs[q] == signs[l4] for q in comb_c)
        f["house_lord_4.conjunct_debilitated"] = any(
            q != l4 and signs[q] == signs[l4] for q in deb_c
        )
        d9_1 = SIGN_LORDS[f[f"{l4}.d9_sign"]]
        d9_2 = SIGN_LORDS[f[f"{d9_1}.d9_sign"]]
        f["house_lord_4.d9_chain_lord.house"] = f.get(f"{d9_2}.house")
    if "MO" in strong:
        f["house_4_karaka.is_strong"] = strong["MO"]

    # --- SC-05 ---
    if l1 and l5:
        f["house_lord.1.relationship_with_house_lord_5"] = _rel(l1, l5)
        f["house_lord.1.d9_parivartana_with_house_lord_5"] = _d9_pariv(l1, l5)
        f["house_lord.5.aspects_house_1"] = _asp(l5, lag)
        f["house.1.contains_all_other_planets"] = all(
            signs[p] == lag for p in classical if p != l1
        )
    if l5:
        h5_d9_l = SIGN_LORDS[f[f"{l5}.d9_sign"]]
        if f.get(f"{h5_d9_l}.in_krura_shashtiamsha") is not None:
            f["house_lord.5.d9_lord.in_cruel_d60"] = bool(f[f"{h5_d9_l}.in_krura_shashtiamsha"])
    if l6:
        f["house_lord.6.in_cruel_d9"] = SIGN_LORDS[f[f"{l6}.d9_sign"]] in malefics
        f["house_lord.6.in_MA_sign"] = signs[l6] in OWN_SIGNS["MA"]
    f["SU.mutual_aspect_with_MA"] = _asp("SU", signs["MA"]) and _asp("MA", signs["SU"])
    f["SU.parivartana_with_MA"] = _pariv("SU", "MA")
    f["SU.d9_parivartana_with_MA"] = _d9_pariv("SU", "MA")
    f["ME.in_water_sign"] = signs["ME"] in water_signs
    f["MO.in_water_sign"] = signs["MO"] in water_signs
    mo_disp = SIGN_LORDS[signs["MO"]]
    f["MO.sign_lord.aspected_by_ME"] = _asp("ME", signs[mo_disp])
    if gulika_sign is not None:
        f["SA.conjoined_with_gulika"] = signs["SA"] == int(gulika_sign)
    if l8 and l8 in lon:
        h8_d3_l = SIGN_LORDS[varga_sign(lon[l8], 3)]
        f["house_lord.8.d3_lord.conjoined_with_SA"] = signs[h8_d3_l] == signs["SA"]
        f["house_lord.8.d3_lord.conjoined_with_MA"] = signs[h8_d3_l] == signs["MA"]
        f["house_lord.8.d3_lord.aspected_by_MA"] = _asp("MA", signs[h8_d3_l])
        f["house_lord.8.d3_lord.in_MA_sign_or_d9"] = (
            signs[h8_d3_l] in OWN_SIGNS["MA"] or f[f"{h8_d3_l}.d9_sign"] in OWN_SIGNS["MA"]
        )
        if gulika_sign is not None:
            f["house_lord.8.d3_lord.conjoined_with_gulika"] = signs[h8_d3_l] == int(gulika_sign)
    if {"JU","VE","ME"}<=strong.keys():
        f["benefics.all_weak_or_afflicted"] = all(
            (strong.get(p) is False) or any(q != p and signs[q] == signs[p] for q in malefics)
            for p in ("JU", "VE", "ME")
        )
    f["SA.is_afflicted"] = any(
        q != "SA" and (signs[q] == signs["SA"] or _asp(q, signs["SA"])) for q in malefics
    )

    # --- SC-06 ---
    if l1 and l7:
        if l1 in shadbala_rupas and l7 in shadbala_rupas:
            f["house_lord.1.weaker_than_H7L"] = shadbala_rupas[l1] < shadbala_rupas[l7]
            f["house_lord.1.equal_strength_H7L"] = (
                abs(shadbala_rupas[l1] - shadbala_rupas[l7]) < 0.25
            )
        f["house_lord.7.is_enemy_of_H1L"] = _rel(l7, l1) == "ENEMY"
        f["house_lord.7.is_friend_of_H1L"] = _rel(l7, l1) == "FRIEND"
        f["house_lord.1.is_enemy_of_H7L"] = _rel(l1, l7) == "ENEMY"
        h7_d9_1 = SIGN_LORDS[f[f"{l7}.d9_sign"]]
        h7_d9_2 = SIGN_LORDS[f[f"{h7_d9_1}.d9_sign"]]
        if f.get(f"{h7_d9_2}.in_paravatamsa") is not None:
            f["house_lord.7.d9_chain_lord.in_paravatamsha"] = bool(f[f"{h7_d9_2}.in_paravatamsa"])
        f["house_lord.7.d9_chain_lord.is_strong"] = strong.get(h7_d9_2)
        f["house_lord.7.d9_chain_lord.with_benefic"] = any(
            q != h7_d9_2 and signs[q] == signs[h7_d9_2] for q in benefics
        )
    ve_s = signs["VE"]
    if f.get("VE.in_krura_shashtiamsha") is not None:
        f["karaka.marriage.d60_is_krura"] = bool(f["VE.in_krura_shashtiamsha"])
    f["karaka.marriage.with_benefic"] = any(q != "VE" and signs[q] == ve_s for q in benefics)
    f["karaka.marriage.aspected_by_benefic"] = any(q != "VE" and _asp(q, ve_s) for q in benefics)
    ve_d9_1 = SIGN_LORDS[f["VE.d9_sign"]]
    ve_d9_2 = SIGN_LORDS[f[f"{ve_d9_1}.d9_sign"]]
    f["karaka.marriage.d9_chain_lord.house"] = f.get(f"{ve_d9_2}.house")
    if f.get(f"{ve_d9_2}.in_gopuramsa") is not None:
        f["karaka.marriage.d9_chain_lord.in_gopuramsha"] = bool(f[f"{ve_d9_2}.in_gopuramsa"])
    if f.get(f"{ve_d9_2}.d60_is_mridu") is not None:
        f["karaka.marriage.d9_chain_lord.d60_is_mridu"] = bool(f[f"{ve_d9_2}.d60_is_mridu"])

    # --- SC-07 ---
    h8_s, h9_s = _hs(8), _hs(9)
    f["house.8.in_malefic_sign"] = SIGN_LORDS[h8_s] in malefics
    f["house.8.influenced_by_benefic"] = any(signs[q] == h8_s or _asp(q, h8_s) for q in benefics)
    f["house.8.influenced_by_malefic"] = any(signs[q] == h8_s or _asp(q, h8_s) for q in malefics)
    f["house.9.with_own_lord_or_benefic"] = (l9 is not None and signs[l9] == h9_s) or any(
        signs[q] == h9_s for q in benefics
    )
    f["planets.malefic_houses"] = [_h_from(signs[q], lag) for q in malefics]
    f["SU.in_papakartari"] = _hemmed_by(signs["SU"], malefics)
    f["SU.influenced_by_malefic"] = any(
        q != "SU" and (signs[q] == signs["SU"] or _asp(q, signs["SU"])) for q in malefics
    )
    if f.get("SU.dashavarga_count") is not None:
        f["SU.in_paravatamsha_or_higher"] = int(f["SU.dashavarga_count"]) >= 6
    if l9:
        l9s = signs[l9]
        l9_d9_l = SIGN_LORDS[f[f"{l9}.d9_sign"]]
        f["house_lord.9.in_papakartari"] = _hemmed_by(l9s, malefics)
        f["house_lord.9.in_benefic_d9"] = l9_d9_l in benefics
        f["house_lord.9.in_malefic_d9"] = l9_d9_l in malefics
        f["house_lord.9.influenced_by_JU_or_VE"] = any(
            q != l9 and (signs[q] == l9s or _asp(q, l9s)) for q in ("JU", "VE")
        )
        f["house_lord.9.influenced_by_malefic"] = any(
            q != l9 and (signs[q] == l9s or _asp(q, l9s)) for q in malefics
        )
        if f.get(f"{l9}.dashavarga_count") is not None:
            f["house_lord.9.in_paravatamsha_or_higher"] = int(f[f"{l9}.dashavarga_count"]) >= 6
        f["house_lord.9.d9_lord_aspected_by_JU_or_VE"] = any(
            q != l9_d9_l and _asp(q, signs[l9_d9_l]) for q in ("JU", "VE")
        )
        smg = {signs["SA"]}
        if mandi_sign is not None:
            smg.add(int(mandi_sign))
        if gulika_sign is not None:
            smg.add(int(gulika_sign))
        f["house_lord.9.conjunct_SA_mandi_or_gulika"] = l9s in smg
        f["house_lord.9.conjunct_dusthana_lord"] = any(
            q != l9 and signs[q] == l9s for q in dust_lords
        )
        f["house_lord.9.connected_with_enemy_lord"] = any(
            q != l9
            and _rel(l9, q) == "ENEMY"
            and (signs[q] == l9s or _asp(q, l9s) or _asp(l9, signs[q]))
            for q in classical
        )
        f["house_lord.9.conjunct_debilitated_or_enemy"] = any(
            q != l9 and signs[q] == l9s and (q in deb_c or _rel(l9, q) == "ENEMY")
            for q in classical
        )
    if l10:
        l10_d = SIGN_LORDS[signs[l10]]
        f["house_lord.10.dispositor_is_strong"] = strong.get(l10_d)
        f["house_lord.10.dispositor_connected_to_H9"] = (
            signs[l10_d] == h9_s or _asp(l10_d, h9_s) or (l9 is not None and l10_d == l9)
        )
        if f.get(f"{l10}.in_krura_shashtiamsha") is not None:
            f["house_lord.10.in_malefic_sign_or_amsha"] = (
                SIGN_LORDS[signs[l10]] in malefics or bool(f[f"{l10}.in_krura_shashtiamsha"])
            )

    # --- SC-09 ---
    f["chart.all_planets_debilitated_or_enemy"] = all(
        f.get(f"{p}.dignity") in ("DEBILITATED", "DEEP_DEBILITATED", "ENEMY") for p in classical
    )
    f["chart.malefics_in_10_or_2"] = any(signs[q] in {_hs(10), _hs(2)} for q in malefics)
    f["chart.benefic_aspect_absent"] = not any(
        _asp(q, _hs(h)) for q in benefics for h in (10, 2)
    )
    f["MO.house_from_SU"] = _h_from(signs["MO"], signs["SU"])
    f["MO.dispositor_in_kendra_from_ME"] = _h_from(signs[mo_disp], signs["ME"]) in (1, 4, 7, 10)
    f["JU.in_debilitated_navamsha"] = f.get("JU.d9_dignity") in ("DEBILITATED", "DEEP_DEBILITATED")
    if f.get("SU.in_krura_shashtiamsha") is not None:
        f["SU.in_benefic_d60"] = not bool(f["SU.in_krura_shashtiamsha"])
    if f.get("MO.dashavarga_count") is not None:
        f["MO.in_superior_amsha"] = int(f["MO.dashavarga_count"]) >= 3
    f["SU_MO.both_in_sun_or_moon_sign"] = all(signs[p] in (4, 5) for p in ("SU", "MO"))
    f["SU_MO.mutual_sign_or_d9_exchange"] = _pariv("SU", "MO") or _d9_pariv("SU", "MO")
    if l1:
        f["L1.malefics_in_6_8_12_from_lord"] = any(
            _h_from(signs[q], signs[l1]) in (6, 8, 12) for q in malefics
        )
        if l2:
            f["L2.is_friend_of_L1"] = _rel(l2, l1) == "FRIEND"
        if l11:
            f["L11.is_friend_of_L1"] = _rel(l11, l1) == "FRIEND"

    # --- SC-10 ---
    if l1 and l8:
        f["house_1_lord.exchange_with_L8"] = _pariv(l1, l8)
        f["house_1_lord.conjunct_L8"] = signs[l1] == signs[l8]
        f["house_1_lord.is_papakartari"] = _hemmed_by(signs[l1], malefics)
        f["house_8_lord.aspected_by_JU"] = _asp("JU", signs[l8])
    f["MO_sign_lord.house_from_lagna"] = f.get(f"{mo_disp}.house")
    if mal_signs:
        f["chart.planets_predominantly_in_enemy_or_debilitation"] = (
            sum(
                1
                for p in classical
                if f.get(f"{p}.dignity") in ("DEBILITATED", "DEEP_DEBILITATED", "ENEMY")
            )
            >= 4
        )


def enrich_wave_b_ph_facts(
    f: dict[str, Any],
    signs: dict[str, int],
    lon: dict[str, float],
    strong: dict[str, bool],
    *,
    md: str | None = None,
    ad: str | None = None,
) -> None:
    """Wave B: exact PH-12, PH-14, PH-20, PH-25, and PH-27 predicates with zero heuristics."""
    if not FULL_PLANET_NAME.keys() <= signs.keys():
        return
    lag = int(f["lagna.sign"])
    classical = set(REQUIRED_SHADBALA_RUPAS)
    benefics = {
        p
        for p in FULL_PLANET_NAME
        if f.get(f"{p}.natural_nature") in ("NATURAL_BENEFIC", "CONDITIONAL_BENEFIC")
    }
    malefics = {
        p
        for p in FULL_PLANET_NAME
        if f.get(f"{p}.natural_nature") in ("NATURAL_MALEFIC", "CONDITIONAL_MALEFIC")
    }
    mandi_sign = f.get("upagraha.mandi.sign")
    gulika_sign = f.get("upagraha.gulika.sign")

    def _asp(p: str, target_sign: int) -> bool:
        return p in classical and parashari_aspect_strength(p, signs[p], target_sign) == 1.0

    def _hemmed_by(target_sign: int, bodies: set[str]) -> bool:
        b_signs = {signs[q] for q in bodies}
        return ((target_sign - 2) % 12 + 1) in b_signs and (target_sign % 12 + 1) in b_signs

    def _hs(h: int) -> int:
        return (lag + h - 2) % 12 + 1

    def _h_from(s: int, ref_s: int) -> int:
        return ((s - ref_s) % 12) + 1

    def _rel(p1: str, p2: str) -> str:
        if p1 == p2:
            return "SAME"
        if p2 in _NATURAL_FRIENDS.get(p1, frozenset()):
            return "FRIEND"
        if p2 in _NATURAL_ENEMIES.get(p1, frozenset()):
            return "ENEMY"
        return "NEUTRAL"

    def _pariv(p1: str, p2: str) -> bool:
        return (
            p1 != p2
            and p1 in classical
            and p2 in classical
            and signs[p1] in OWN_SIGNS.get(p2, ())
            and signs[p2] in OWN_SIGNS.get(p1, ())
        )

    l1, l4, l5, l7, l9, l10 = (f.get(f"L{h}.planet") for h in (1, 4, 5, 7, 9, 10))
    mo_s = signs["MO"]
    ju_s = signs["JU"]
    kt_lords = [p for p in (l1, l4, l5, l7, l9, l10) if p]
    kendra_lords = {p for p in (l1, l4, l7, l10) if p}
    tri_lords = {p for p in (l1, l5, l9) if p}
    has_raja_yoga = any(
        kp != tp
        and (
            signs[kp] == signs[tp]
            or _asp(kp, signs[tp])
            or _asp(tp, signs[kp])
            or _pariv(kp, tp)
        )
        for kp in kendra_lords
        for tp in tri_lords
    )
    f["chart.has_raja_yoga"] = has_raja_yoga
    f["yoga.raja_yoga.present"] = has_raja_yoga
    f["yogas.raja_yoga"] = has_raja_yoga

    # --- PH-12 (Progeny / Beeja & Kshetra Sphuta) ---
    h5_s = _hs(5)
    f["house_5.sign_lord"] = FULL_PLANET_NAME[SIGN_LORDS[h5_s]]
    f["house_5.saturn_and_mandi_influence"] = (
        signs["SA"] == h5_s or _asp("SA", h5_s)
    ) and (mandi_sign is not None and int(mandi_sign) == h5_s)
    if l5:
        f["house_5_lord.connected_to_lagna_or_7th_lord"] = any(
            lp is not None
            and (signs[l5] == signs[lp] or _asp(l5, signs[lp]) or _asp(lp, signs[l5]))
            for lp in (l1, l7)
        )
        f["house_5_lord.well_placed_from_lagna_and_moon"] = (
            _h_from(signs[l5], lag) not in (6, 8, 12)
            and _h_from(signs[l5], mo_s) not in (6, 8, 12)
        )
        f["house_5.benefic_or_well_placed_lord_influence"] = (
            any(signs[q] == h5_s or _asp(q, h5_s) for q in benefics)
            or signs[l5] == h5_s
            or _asp(l5, h5_s)
        )
        f["house_5_lord.navamsha_gender"] = (
            "MASCULINE" if f[f"{l5}.d9_sign"] % 2 == 1 else "FEMININE"
        )
        f["rahu.conjunct_with_5th_lord"] = signs["RA"] == signs[l5]
        if l1:
            f["lagna_lord_and_5th_lord.conjunct_mutual_aspect_or_exchange"] = (
                signs[l1] == signs[l5]
                or (_asp(l1, signs[l5]) and _asp(l5, signs[l1]))
                or _pariv(l1, l5)
            )
    f["jupiter.well_placed_from_lagna_and_moon"] = (
        _h_from(ju_s, lag) not in (6, 8, 12) and _h_from(ju_s, mo_s) not in (6, 8, 12)
    )
    h5_three = [h5_s, (ju_s + 3) % 12 + 1, (mo_s + 3) % 12 + 1]
    f["houses_5_from_lagna_jupiter_moon.hemmed_by_malefics"] = all(
        _hemmed_by(s, malefics) for s in h5_three
    )
    f["houses_5_from_lagna_jupiter_moon.malefic_influence_only"] = all(
        any(signs[q] == s or _asp(q, s) for q in malefics)
        and not any(signs[q] == s or _asp(q, s) for q in benefics)
        for s in h5_three
    )
    f["lords_5_from_lagna_jupiter_moon.in_dusthana"] = all(
        _h_from(signs[SIGN_LORDS[s]], lag) in (6, 8, 12) for s in h5_three
    )
    f["houses_12_8_5_1.occupied_by_malefics"] = all(
        any(signs[q] == _hs(h) for q in malefics) for h in (12, 8, 5, 1)
    )
    f["houses_4_7_10.occupied_by_malefics_venus_moon"] = all(
        any(signs[q] == _hs(h) for q in (malefics | {"VE", "MO"})) for h in (4, 7, 10)
    )
    for p, name in (("JU", "jupiter"), ("MA", "mars"), ("SU", "sun")):
        f[f"{name}.navamsha_gender"] = "MASCULINE" if f[f"{p}.d9_sign"] % 2 == 1 else "FEMININE"
    if {"SU", "JU", "VE"} <= lon.keys():
        beeja = (lon["SU"] + lon["JU"] + lon["VE"]) % 360.0
        f["beeja_sphuta.sign_parity"] = "ODD" if (int(beeja // 30.0) + 1) % 2 == 1 else "EVEN"
        f["beeja_sphuta.navamsha_parity"] = "ODD" if varga_sign(beeja, 9) % 2 == 1 else "EVEN"
    if {"MO", "MA", "JU"} <= lon.keys():
        kshetra = (lon["MO"] + lon["MA"] + lon["JU"]) % 360.0
        f["kshetra_sphuta.sign_parity"] = "ODD" if (int(kshetra // 30.0) + 1) % 2 == 1 else "EVEN"
        f["kshetra_sphuta.navamsha_parity"] = "ODD" if varga_sign(kshetra, 9) % 2 == 1 else "EVEN"
    if gulika_sign is not None:
        f["gulika.house_from_lagna"] = _h_from(int(gulika_sign), lag)
    upachaya_s = {_hs(h) for h in (3, 6, 10, 11)}
    if {"SU","VE"}<=strong.keys():
        f["sun_and_venus.strong_own_sign_navamsha_upachaya"] = all(
            strong.get(p) is True
            and signs[p] in upachaya_s
            and (signs[p] in OWN_SIGNS[p] or f[f"{p}.d9_sign"] in OWN_SIGNS[p])
            for p in ("SU", "VE")
        )
    if {"MA","MO"}<=strong.keys():
        f["mars_and_moon.strong_own_sign_navamsha_upachaya"] = all(
            strong.get(p) is True
            and signs[p] in upachaya_s
            and (signs[p] in OWN_SIGNS[p] or f[f"{p}.d9_sign"] in OWN_SIGNS[p])
            for p in ("MA", "MO")
        )

    # --- PH-14 ---
    h8_s = _hs(8)
    f["house_8.malefic_sign"] = SIGN_LORDS[h8_s] in malefics
    kendra_s = {_hs(h) for h in (1, 4, 7, 10)}
    mal_k = [q for q in malefics if q in classical and signs[q] in kendra_s]
    f["kendras.two_malefics_mutually_aspecting"] = any(
        a != b and _asp(a, signs[b]) and _asp(b, signs[a]) for a in mal_k for b in mal_k
    )

    # --- PH-20 ---
    if ad:
        ad_owned = [h for h in range(1, 13) if f.get(f"L{h}.planet") == ad]
        if ad_owned:
            f["antardasha_lord.house_lord_of"] = ad_owned[0] if len(ad_owned) == 1 else ad_owned
        if l1:
            f["antardasha_lord.relationship_to_lagna_lord"] = _rel(ad, l1)
        if md:
            f["antardasha_lord.relationship_to_md_lord"] = _rel(ad, md)
    if md:
        f["dasha_lord.is_mandi_or_gulika_dispositor"] = (
            (mandi_sign is not None and md == SIGN_LORDS[int(mandi_sign)])
            or (gulika_sign is not None and md == SIGN_LORDS[int(gulika_sign)])
        )
        mds = signs[md]
        f["dasha_lord.sign_rising_type"] = (
            "UBHAYODAYA"
            if mds == 12
            else ("SHIRSHODAYA" if mds in _SHIRSHODAYA_SIGNS else "PRISHTHODAYA")
        )
        f["planet.is_jupiter_or_moon_lord_or_lagna_lord"] = md in {
            "JU",
            SIGN_LORDS[mo_s],
            l1,
        }

    # --- PH-25 (Mandi / Upagraha conjunctions) ---
    if mandi_sign is not None:
        ms = int(mandi_sign)
        for p, name in FULL_PLANET_NAME.items():
            f[f"upagraha.mandi.conjunct_{name.lower()}"] = signs[p] == ms
        f["upagraha.mandi.active_association"] = any(signs[p] == ms for p in FULL_PLANET_NAME)
    yama_sign = f.get("upagraha.yamakantaka.sign")
    if yama_sign is not None:
        f["upagraha.yamakantaka.active_association"] = any(
            signs[p] == int(yama_sign) for p in FULL_PLANET_NAME
        )
    ardha_sign = f.get("upagraha.ardhaprahara.sign")
    if ardha_sign is not None:
        f["upagraha.ardhaprahara.benefic_associated"] = any(
            signs[p] == int(ardha_sign) for p in benefics
        )
    for un in ("dhooma", "vyatipata", "parivesha", "indrachapa"):
        uh = f.get(f"upagraha.{un}.house_from_lagna")
        if uh is not None:
            us = _hs(int(uh))
            f[f"upagraha.{un}.active_affliction"] = any(
                signs[p] == us or _asp(p, us) for p in malefics
            )

    # --- PH-27 (Pravrajya / Renunciation) ---
    stellium = max(sum(1 for p in classical if signs[p] == s) for s in range(1, 13))
    f["stellium.max_planets_in_single_sign"] = stellium
    f["yoga.pravrajya.present"] = stellium >= 4
    f["planet.moon.aspected_by_mars"] = _asp("MA", mo_s)
    f["planet.moon.aspected_by_saturn"] = _asp("SA", mo_s)
    if "MO" in lon:
        f["planet.moon.drekkana_lord"] = FULL_PLANET_NAME[SIGN_LORDS[varga_sign(lon["MO"], 3)]]
    mo_disp = SIGN_LORDS[mo_s]
    f["moon_sign_lord.aspected_by_saturn"] = _asp("SA", signs[mo_disp])
    f["moon_sign_lord.aspected_by_other_planets"] = any(
        q != mo_disp and _asp(q, signs[mo_disp]) for q in classical
    )
    if "lagna.longitude" in f:
        from parashar.astrocore.vargas import navamsa_sign as _ns

        lag_lon = float(f["lagna.longitude"])
        lag_d9_l = SIGN_LORDS[_ns(lag_lon)]
        f["lagna.in_last_part_benefic_navamsha"] = (lag_lon % 30.0) >= 20.0 and lag_d9_l in benefics
    if l10:
        kt_s = {_hs(h) for h in (1, 4, 5, 7, 9, 10)}
        f["yoga.pravrajya.planets_with_10th_lord_in_kendra_or_trikona"] = (
            sum(1 for p in classical if p != l10 and signs[p] == signs[l10])
            if signs[l10] in kt_s
            else 0
        )
    if classical<=strong.keys():
        f["yoga.pravrajya.strong_planets_in_auspicious_houses"] = sum(
            1
            for p in classical
            if strong.get(p) is True and _h_from(signs[p], lag) in (1, 4, 5, 7, 9, 10)
        )
    _ = kt_lords


_INDU_KALAS: dict[str, int] = {"SU": 30, "MO": 16, "MA": 6, "ME": 8, "JU": 10, "VE": 12, "SA": 1}


def _arudha_sign(house_sign: int, lord_sign: int) -> int:
    """Classical Jaimini Arudha Pada with 1st/7th exception (moves +9 houses -> 10th)."""
    dist = (lord_sign - house_sign) % 12
    raw = (lord_sign + dist) % 12 + 1
    diff = (raw - house_sign) % 12
    if diff in (0, 6):
        return (raw + 9 - 1) % 12 + 1
    return raw


def enrich_wave_c_facts(
    f: dict[str, Any],
    signs: dict[str, int],
    lon: dict[str, float],
    strong: dict[str, bool],
    shadbala_rupas: dict[str, float],
    current: dict[str, float],
    *,
    md: str | None = None,
    ad: str | None = None,
) -> None:
    """Wave C: exact UK-K1C4 (AL/UL/Indu), SC-02, PH-05 (Shadbala anchor), and PH-17 facts."""
    if not FULL_PLANET_NAME.keys() <= signs.keys():
        return
    lag = int(f["lagna.sign"])
    classical = set(REQUIRED_SHADBALA_RUPAS)
    benefics = {
        p
        for p in FULL_PLANET_NAME
        if f.get(f"{p}.natural_nature") in ("NATURAL_BENEFIC", "CONDITIONAL_BENEFIC")
    }
    malefics = {
        p
        for p in FULL_PLANET_NAME
        if f.get(f"{p}.natural_nature") in ("NATURAL_MALEFIC", "CONDITIONAL_MALEFIC")
    }
    gulika_sign = f.get("upagraha.gulika.sign")
    mo_s = signs["MO"]

    def _asp(p: str, target_sign: int) -> bool:
        return p in classical and parashari_aspect_strength(p, signs[p], target_sign) == 1.0

    def _hs(h: int) -> int:
        return (lag + h - 2) % 12 + 1

    def _h_from(s: int, ref_s: int) -> int:
        return ((s - ref_s) % 12) + 1

    def _pariv(p1: str, p2: str) -> bool:
        return (
            p1 != p2
            and p1 in classical
            and p2 in classical
            and signs[p1] in OWN_SIGNS.get(p2, ())
            and signs[p2] in OWN_SIGNS.get(p1, ())
        )

    def _is_trine(s1: int, s2: int) -> bool:
        return (s1 - s2) % 4 == 0

    def _dignified(p: str) -> bool:
        return f.get(f"{p}.dignity") in (
            "EXALTED", "DEEP_EXALTED", "OWN", "OWN_SIGN", "MOOLATRIKONA", "FRIEND",
        )

    l1, l2, l4, l5, l6, l7, l8, l9, l10, l11, l12 = (
        f.get(f"L{h}.planet") for h in (1, 2, 4, 5, 6, 7, 8, 9, 10, 11, 12)
    )
    dust_lords = {p for p in (l6, l8, l12) if p}
    kt_lords = [p for p in (l1, l4, l5, l7, l9, l10) if p]
    kendra_lords = {p for p in (l1, l4, l7, l10) if p}
    tri_lords = {p for p in (l1, l5, l9) if p}

    # --- UK-K1C4: Arudha Lagna (AL), Upapada (UL), Indu Lagna (IL) ---
    if l1:
        al_s = _arudha_sign(lag, signs[l1])
        al_kendra_tri = {(al_s + h - 2) % 12 + 1 for h in (1, 4, 5, 7, 9, 10)}
        al_dust = {(al_s + h - 2) % 12 + 1 for h in (6, 8, 12)}
        f["arudha_lagna.conjunct_benefic"] = any(signs[q] == al_s for q in benefics)
        f["arudha_lagna.benefic_in_kendra_or_trikona"] = any(
            signs[q] in al_kendra_tri for q in benefics
        )
        f["arudha_lagna.malefic_in_kendra_or_trikona"] = any(
            signs[q] in al_kendra_tri for q in malefics
        )
        f["arudha_lagna.malefic_in_6_8_12"] = any(signs[q] in al_dust for q in malefics)
    if l12:
        ul_s = _arudha_sign(_hs(12), signs[l12])
        f["upapada.occupied_by_benefic"] = any(signs[q] == ul_s for q in benefics)
        f["upapada.occupied_by_debilitated_malefic"] = any(
            signs[q] == ul_s
            and f.get(f"{q}.dignity") in ("DEBILITATED", "DEEP_DEBILITATED")
            for q in malefics
        )
    if l9:
        mo_9l = SIGN_LORDS[(mo_s + 7) % 12 + 1]
        total_kalas = _INDU_KALAS.get(l9, 0) + _INDU_KALAS.get(mo_9l, 0)
        rem = total_kalas % 12 or 12
        il_s = (mo_s + rem - 2) % 12 + 1
        f["indu_lagna.occupied_by_malefic"] = any(signs[q] == il_s for q in malefics)
        f["indu_lagna.occupied_by_unafflicted_benefic"] = any(
            signs[q] == il_s and not any(m != q and signs[m] == il_s for m in malefics)
            for q in benefics
        )

    # --- UK-K1C4 remaining exact checks ---
    if f.get("chart.has_raja_yoga") is not None:
        f["yoga.kendra_trikona_mutual_relation"] = bool(f["chart.has_raja_yoga"])
    f["yoga.kendra_trikona_lords_dignified"] = any(_dignified(p) for p in kt_lords)
    f["yoga.kendra_trikona_benefic_support"] = any(
        any(q != p and (signs[q] == signs[p] or _asp(q, signs[p])) for q in benefics)
        for p in kt_lords
    )
    f["yoga.kendra_trikona_bhavarohana"] = any(
        _h_from(signs[p], lag) in (1, 4, 5, 7, 9, 10) for p in kt_lords
    )
    f["yoga.kendra_trikona_conjunct_dusthana_lords"] = any(
        p != d and signs[p] == signs[d] for p in kt_lords for d in dust_lords
    )
    f["yoga.kendra_trikona_lords_afflicted"] = any(
        any(q != p and (signs[q] == signs[p] or _asp(q, signs[p])) for q in malefics)
        for p in kt_lords
    )
    f["yoga.kendra_trikona_lords_in_bhavasandhi"] = any(
        p in lon and (lon[p] % 30.0 < 1.0 or lon[p] % 30.0 > 29.0) for p in kt_lords
    )
    wealth_lords = [p for p in (l1, l2, l5, l9, l11) if p]
    f["chart.key_lords_dignified_in_friend_own_exalt"] = any(_dignified(p) for p in wealth_lords)
    f["chart.key_lords_mutually_linked"] = any(
        a != b and (signs[a] == signs[b] or _asp(a, signs[b]) or _pariv(a, b))
        for a in wealth_lords
        for b in wealth_lords
    )
    f["chart.wealth_lords_connected_with_dusthana_lords"] = any(
        a != b and (signs[a] == signs[b] or _asp(a, signs[b]) or _asp(b, signs[a]))
        for a in wealth_lords
        for b in dust_lords
    )
    if md:
        f["dasha.running_linked_planet"] = md in (set(wealth_lords) | dust_lords)
    kp_s = {_hs(h) for h in (1, 4, 7, 10, 2, 5, 8, 11)}
    apo_s = {_hs(h) for h in (3, 6, 9, 12)}
    f["chart.all_planets_in_kendra_or_panaphara"] = all(signs[p] in kp_s for p in classical)
    f["chart.any_planet_in_apoklima"] = any(signs[p] in apo_s for p in classical)
    h2_s, h8_s = _hs(2), _hs(8)
    f["H2.has_exalted_planet"] = any(
        signs[p] == h2_s and f.get(f"{p}.dignity") in ("EXALTED", "DEEP_EXALTED")
        for p in classical
    )
    f["H2.aspected_by_exalted_planet"] = any(
        _asp(p, h2_s) and f.get(f"{p}.dignity") in ("EXALTED", "DEEP_EXALTED")
        for p in classical
    )
    f["H2.aspected_by_own_sign_planet"] = any(
        _asp(p, h2_s) and signs[p] in OWN_SIGNS[p] for p in classical
    )
    f["H8.conj_or_aspected_by_JU"] = signs["JU"] == h8_s or _asp("JU", h8_s)
    f["H8.occupied_by_benefics"] = any(signs[p] == h8_s for p in benefics)
    if l1:
        f["L1.connected_with_VE_JU_ME"] = any(
            signs[l1] == signs[q] or _asp(q, signs[l1]) or _asp(l1, signs[q])
            for q in ("VE", "JU", "ME")
        )
        if f.get(f"{l1}.shadvarga_amsha") is not None:
            f["L1.in_benefic_vargas"] = int(f[f"{l1}.shadvarga_amsha"]) >= 2
    if l1 and l7:
        a5 = _arudha_sign(_hs(5), signs[l5]) if l5 else _hs(5)
        f["progeny_padas.benefic_conj_or_aspect"] = any(
            signs[q] == a5 or _asp(q, a5) for q in benefics
        )
        f["progeny_reference.conj_or_aspected_by_SA"] = signs["SA"] == a5 or _asp("SA", a5)
        a5l = SIGN_LORDS[a5]
        f["progeny_reference_lord.conj_or_aspected_by_SA"] = (
            signs["SA"] == signs[a5l] or _asp("SA", signs[a5l])
        )
        f["progeny_padas.linked_with_SA_JU_conj"] = (
            signs["SA"] == signs["JU"] and signs["SA"] == a5
        )
        f["progeny_padas.linked_with_ME_SA_MA_mutual"] = any(
            signs[q] == a5 or _asp(q, a5) for q in ("ME", "SA", "MA")
        )
    _ = kendra_lords, tri_lords  # keep explicit

    # --- SC-02 exact facts ---
    f["chart.all_planets_in_1_4_7_10_9_2"] = all(
        _h_from(signs[p], lag) in (1, 4, 7, 10, 9, 2) for p in classical
    )
    f["chart.all_planets_in_JU_d9"] = all(
        f[f"{p}.d9_sign"] in OWN_SIGNS["JU"] for p in classical
    )
    if l1 and f.get(f"{l1}.vaisheshikamsha") is not None:
        f["lord_1.shadvarga_amsha"] = f[f"{l1}.vaisheshikamsha"]
    if md and ad:
        f["dasha.md_ad_mutual_6_8"] = _h_from(signs[ad], signs[md]) in (6, 8)
    if md:
        marakas = {l2, l7}
        f["dasha.md_lord_in_maraka_group"] = md in marakas or md == "SA"
    if "SA" in current:
        sa_tr_s = int(current["SA"] // 30.0) + 1
        f["transit.SA_in_difficult_sign"] = (
            sa_tr_s == _DEBIL_SIGN["SA"]
            or SIGN_LORDS[sa_tr_s] in _NATURAL_ENEMIES["SA"]
            or _h_from(sa_tr_s, mo_s) in (12, 1, 2, 4, 8)
        )
    kendra_s = {_hs(h) for h in (1, 4, 7, 10)}
    f["kendra.RA_and_GU_conjunct"] = (
        gulika_sign is not None
        and signs["RA"] == int(gulika_sign)
        and signs["RA"] in kendra_s
    )
    if "lagna.longitude" in f:
        f["lagna.malefic_drekkana"] = SIGN_LORDS[varga_sign(float(f["lagna.longitude"]), 3)] in malefics

    # --- Career 10th-lord Navamsha anchor (EXPLICIT Shadbala convention: max rupas among L1, MO, SU) ---
    anchor_code=unique_strongest((l1,"MO","SU"),shadbala_rupas) if l1 else None
    if anchor_code:
        anchor_sign = lag if anchor_code == l1 else signs[anchor_code]
        tenth_from_anchor = (anchor_sign + 8) % 12 + 1
        tenth_lord = SIGN_LORDS[tenth_from_anchor]
        tenth_d9_lord = SIGN_LORDS[f[f"{tenth_lord}.d9_sign"]]
        f["tenth_lord_anchor.d9_lord"] = tenth_d9_lord
        f["tenth_lord_from_strongest.navamsha_lord"] = FULL_PLANET_NAME[tenth_d9_lord]

    # --- PH-17 exact transit-to-natal sign/D9/trine facts ---
    if l8 and "SA" in current:
        sa_tr_s = int(current["SA"] // 30.0) + 1
        sa_tr_d9 = varga_sign(current["SA"], 9)
        l8_d9 = f[f"{l8}.d9_sign"]
        khara = f.get("chart.khara_drekkana_lord")
        sa_targets = [
            (l8_d9, "natal.8th_lord"),
            (f["SA.d9_sign"], "natal.saturn"),
        ]
        if gulika_sign is not None:
            sa_targets.append((int(gulika_sign), "natal.gulika"))
        if khara:
            sa_targets.append((f[f"{khara}.d9_sign"], "natal.khara_drekkana_lord"))
        matched_sa = [
            label
            for ts, label in sa_targets
            if sa_tr_s == ts or sa_tr_d9 == ts or _is_trine(sa_tr_s, ts)
        ]
        ctx = f["transit.contexts"]["SATURN"]
        _record_targets(ctx,sa_targets,"navamsha_or_trine_of")
        ctx["transit.navamsha_or_trine_of"] = matched_sa
    if l8 and "JU" in current:
        ju_tr_s = int(current["JU"] // 30.0) + 1
        ju_tr_d9 = varga_sign(current["JU"], 9)
        khara = f.get("chart.khara_drekkana_lord")
        d3_l = SIGN_LORDS[varga_sign(float(f["lagna.longitude"]), 3)] if "lagna.longitude" in f else None
        ju_targets = [(signs[l8], "natal.8th_lord")]
        if d3_l:
            ju_targets.append((signs[d3_l], "natal.rising_drekkana_lord"))
        if khara:
            ju_targets.append((signs[khara], "natal.22nd_drekkana_lord"))
        matched_ju = [
            label
            for ts, label in ju_targets
            if ju_tr_s == ts or ju_tr_d9 == ts or _is_trine(ju_tr_s, ts)
        ]
        ctx = f["transit.contexts"]["JUPITER"]
        _record_targets(ctx,ju_targets,"sign_navamsha_or_trine_of")
        ctx["transit.sign_navamsha_or_trine_of"] = matched_ju
    if l8:
        f["natal.8th_lord_house"] = f.get(f"{l8}.house")
    if "lagna.longitude" in f and "MO" in current and "SU" in current:
        f["transit.house_from_lagna"] = _h_from(int(current["SU"] // 30.0) + 1, lag)


# Classical Jataka Parijata / Phaladeepika Mrityubhaga degrees (sign 1..12 -> degree)
_MRITYUBHAGA_MO: dict[int, float] = {
    1: 26.0, 2: 12.0, 3: 13.0, 4: 25.0, 5: 24.0, 6: 11.0,
    7: 26.0, 8: 14.0, 9: 13.0, 10: 25.0, 11: 5.0, 12: 12.0,
}
_MRITYUBHAGA_LAGNA: dict[int, float] = {
    1: 1.0, 2: 9.0, 3: 22.0, 4: 22.0, 5: 25.0, 6: 2.0,
    7: 4.0, 8: 23.0, 9: 18.0, 10: 20.0, 11: 24.0, 12: 10.0,
}
_DIGBALA_HOUSE: dict[str, int] = {
    "JU": 1, "ME": 1, "MO": 4, "VE": 4, "SA": 7, "SU": 10, "MA": 10,
}


def enrich_wave_d_facts(
    f: dict[str, Any],
    signs: dict[str, int],
    lon: dict[str, float],
    strong: dict[str, bool],
    shadbala_rupas: dict[str, float],
    current: dict[str, float],
    *,
    md: str | None = None,
    ad: str | None = None,
) -> None:
    """Wave D: Atmakaraka, Mrityubhaga, Digbala, Shadbala-based dominance & 1-key exact facts."""
    if not FULL_PLANET_NAME.keys() <= signs.keys():
        return
    lag = int(f["lagna.sign"])
    classical = set(REQUIRED_SHADBALA_RUPAS)
    benefics = {
        p
        for p in FULL_PLANET_NAME
        if f.get(f"{p}.natural_nature") in ("NATURAL_BENEFIC", "CONDITIONAL_BENEFIC")
    }
    malefics = {
        p
        for p in FULL_PLANET_NAME
        if f.get(f"{p}.natural_nature") in ("NATURAL_MALEFIC", "CONDITIONAL_MALEFIC")
    }

    def _asp(p: str, target_sign: int) -> bool:
        return p in classical and parashari_aspect_strength(p, signs[p], target_sign) == 1.0

    def _hs(h: int) -> int:
        return (lag + h - 2) % 12 + 1

    def _h_from(s: int, ref_s: int) -> int:
        return ((s - ref_s) % 12) + 1

    def _pariv(p1: str, p2: str) -> bool:
        return (
            p1 != p2
            and p1 in classical
            and p2 in classical
            and signs[p1] in OWN_SIGNS.get(p2, ())
            and signs[p2] in OWN_SIGNS.get(p1, ())
        )

    l1, l5, l7, l8, l9, l10, l12 = (f.get(f"L{h}.planet") for h in (1, 5, 7, 8, 9, 10, 12))
    mo_s = signs["MO"]

    # --- Atmakaraka (7-karaka classical scheme: highest deg in sign among SU..SA) ---
    ak=unique_strongest(classical,{p:v%30.0 for p,v in lon.items()})
    if ak:
        ak_s = signs[ak]
        ak_h2 = (ak_s % 12) + 1
        ak_h3 = ((ak_s + 1) % 12) + 1
        for q in ("MA", "SU", "JU", "KE", "ME", "VE", "MO", "SA", "RA"):
            f[f"atmakaraka.conjunct_{q}"] = q != ak and signs[q] == ak_s
        f["atmakaraka_H2.linked_with_SU_VE"] = any(
            signs[q] == ak_h2 or _asp(q, ak_h2) for q in ("SU", "VE")
        )
        f["atmakaraka_H3.occupied_by_benefic"] = any(signs[q] == ak_h3 for q in benefics)
        f["atmakaraka_H3.occupied_by_malefic"] = any(signs[q] == ak_h3 for q in malefics)

    # --- UL & A7 benefic predominance ---
    if l7 and l12:
        ul_s = _arudha_sign(_hs(12), signs[l12])
        a7_s = _arudha_sign(_hs(7), signs[l7])
        ben_cnt = sum(1 for q in benefics if signs[q] in (ul_s, a7_s))
        mal_cnt = sum(1 for q in malefics if signs[q] in (ul_s, a7_s))
        f["upapada_darapada.benefic_predominates"] = ben_cnt > mal_cnt

    # --- Career Shadbala anchor extra facts ---
    anchor_code=unique_strongest((l1,"MO","SU"),shadbala_rupas) if l1 else None
    if anchor_code:
        f["career.strongest_reference_point"] = (
            "LAGNA" if anchor_code == l1 else FULL_PLANET_NAME[anchor_code]
        )
        anchor_sign = lag if anchor_code == l1 else signs[anchor_code]
        tenth_lord = SIGN_LORDS[(anchor_sign + 8) % 12 + 1]
        tenth_d9_lord = SIGN_LORDS[f[f"{tenth_lord}.d9_sign"]]
        if tenth_d9_lord in strong:
            f["tenth_lord_navamsha_dispositor.strong"] = strong[tenth_d9_lord]

    # --- Dominant planet by Shadbala rupas ---
    dominant=unique_strongest(classical,shadbala_rupas)
    if dominant:
        f["dominant_planet.code"] = dominant
        f["chart.strongest_planet.present"] = True

    # --- Digbala counts ---
    f["chart.planets_with_digbala_count"] = sum(
        1 for p, dh in _DIGBALA_HOUSE.items() if _h_from(signs[p], lag) == dh
    )
    f["chart.non_saturn_planets_with_digbala_count"] = sum(
        1 for p, dh in _DIGBALA_HOUSE.items() if p != "SA" and _h_from(signs[p], lag) == dh
    )

    # --- Exact degree equality & Sandhi & Mrityubhaga ---
    if "lagna.longitude" in f:
        lag_lon = float(f["lagna.longitude"])
        lag_deg = lag_lon % 30.0
        f["lagna.in_mrityubhaga"] = abs(lag_deg - _MRITYUBHAGA_LAGNA[lag]) <= 1.0
        f["planet.degree_equals_lagna_degree"] = any(
            abs((lon[p] % 30.0) - lag_deg) <= 1.0 for p in classical if p in lon
        )
        if l1:
            lag_d9_l = SIGN_LORDS[varga_sign(lag_lon, 9)]
            if l1!=lag_d9_l and unique_strongest((l1,lag_d9_l),shadbala_rupas):
                s_name = [
                    "ARIES",
                    "TAURUS",
                    "GEMINI",
                    "CANCER",
                    "LEO",
                    "VIRGO",
                    "LIBRA",
                    "SCORPIO",
                    "SAGITTARIUS",
                    "CAPRICORN",
                    "AQUARIUS",
                    "PISCES",
                ]
                stronger_s = (
                    lag if shadbala_rupas[l1] > shadbala_rupas[lag_d9_l] else varga_sign(lag_lon, 9)
                )
                f["lagna_stronger.sign"] = s_name[stronger_s - 1]
    if "MO" in lon:
        mo_deg = lon["MO"] % 30.0
        f["MO.in_mrityubhaga"] = abs(mo_deg - _MRITYUBHAGA_MO[mo_s]) <= 1.0
    f["planet.in_sandhi"] = any(
        (lon[p] % 30.0) < 1.0 or (lon[p] % 30.0) > 29.0 for p in classical if p in lon
    )

    # --- Fixed signs dominance, Lagna strength, Moon D9 lord strength ---
    f["chart.fixed_planets_dominant"] = (
        sum(1 for p in classical if signs[p] in (2, 5, 8, 11)) >= 4
    )
    if l1 and l1 in strong:
        f["lagna.strong"] = strong[l1]
        f["lagna.weak"] = not strong[l1]
    mo_d9_l = SIGN_LORDS[f["MO.d9_sign"]]
    if mo_d9_l in strong:
        f["moon.navamsha_lord.is_strong"] = strong[mo_d9_l]

    # --- SC-06 H7L benefic/malefic conjunct counts ---
    if l7:
        f["house_lord.7.malefic_conjunct_count"] = sum(
            1 for q in malefics if q != l7 and signs[q] == signs[l7]
        )
        f["house_lord.7.benefic_conjunct_count"] = sum(
            1 for q in benefics if q != l7 and signs[q] == signs[l7]
        )

    # --- SC-07 mixed KT & H9L afflicted MO/VE ---
    kt_s = {_hs(h) for h in (1, 4, 5, 7, 9, 10)}
    f["planets.mixed_in_lagna_kendra_trikona"] = any(
        signs[q] in kt_s for q in benefics
    ) and any(signs[q] in kt_s for q in malefics)
    mo_aff = any(q != "MO" and (signs[q] == mo_s or _asp(q, mo_s)) for q in malefics)
    ve_aff = any(q != "VE" and (signs[q] == signs["VE"] or _asp(q, signs["VE"])) for q in malefics)
    if l9:
        l9s = signs[l9]
        l9_d9_l = SIGN_LORDS[f[f"{l9}.d9_sign"]]
        f["house_lord.9.conjunct_afflicted_MO_or_VE"] = (
            (mo_aff and signs["MO"] == l9s) or (ve_aff and signs["VE"] == l9s)
        )
        f["house_lord.9.d9_lord_conjunct_afflicted_MO_or_VE"] = (
            (mo_aff and signs["MO"] == signs[l9_d9_l])
            or (ve_aff and signs["VE"] == signs[l9_d9_l])
        )

    # --- SC-08-28 alias ---
    if l10 and f.get("house_lord.10.in_malefic_sign_or_amsha") is not None:
        f["house_10_lord.in_malefic_sign_or_amsha"] = bool(
            f["house_lord.10.in_malefic_sign_or_amsha"]
        )

    # --- SC-09 remaining planets own/moolatrikona ---
    f["chart.remaining_planets_in_own_sign"] = (
        sum(1 for p in classical if signs[p] in OWN_SIGNS[p]) >= 1
    )
    f["chart.remaining_planets_moolatrikona_friend_or_retrograde"] = any(
        f.get(f"{p}.dignity") in ("MOOLATRIKONA", "FRIEND", "OWN", "OWN_SIGN", "EXALTED", "DEEP_EXALTED")
        or f.get(f"{p}.retrograde") is True
        for p in classical
    )

    # --- SC-10 / SC-16A / UK-K2C2 exact facts ---
    if f.get("dasha.sequence_number") is not None:
        f["dasha.ordinal_from_janma"] = f["dasha.sequence_number"]
    if md and ad:
        f["dasha.md_ad_shashtashtaka"] = _h_from(signs[ad], signs[md]) in (6, 8)
    if f.get("chart.has_raja_yoga") is not None:
        f["yoga.kendra_trikona_lord_relation"] = bool(f["chart.has_raja_yoga"])
    if l1:
        l1_disp = SIGN_LORDS[signs[l1]]
        f["yoga.lagna_sign_lord_exchange"] = _pariv(l1, l1_disp)

    # --- PH-10 / PH-14 / PH-17 exact facts ---
    h5_s, h7_s = _hs(5), _hs(7)
    f["house_5_and_7_from_lagna_or_moon.benefic_or_own_lord_influence"] = any(
        any(signs[q] == s or _asp(q, s) for q in benefics)
        or signs[SIGN_LORDS[s]] == s
        or _asp(SIGN_LORDS[s], s)
        for s in (h5_s, h7_s)
    )
    h3_s = _hs(3)
    f["house_3_or_mercury_jupiter.saturn_or_mars_association_or_aspect"] = any(
        signs[m] == t or _asp(m, t)
        for m in ("SA", "MA")
        for t in (h3_s, signs["ME"], signs["JU"])
    )
    if l1 in strong and l8 in strong:
        f["disease_indicators.converging_count"] = sum(
            [
                any(signs[q] == lag for q in malefics),
                any(signs[q] == _hs(6) for q in malefics),
                any(signs[q] == _hs(8) for q in malefics),
                bool(l1 and strong.get(l1) is False),
                bool(l8 and strong.get(l8) is False),
            ]
        )
    if l12 and l5 and l9:
        f["twelfth_or_fifth_or_ninth_lord.dignity"] = f.get(f"{l9}.dignity")
    if "VE" in current:
        f["transit.house_from_natal_venus"] = _h_from(int(current["VE"] // 30.0) + 1, signs["VE"])
    if md and f.get(f"{md}.dignity") in ("EXALTED", "DEEP_EXALTED", "OWN", "OWN_SIGN"):
        f["dasha_lord.motion_from_exaltation"] = "AVAROHI" if f.get(f"{md}.dignity") in ("EXALTED", "DEEP_EXALTED") else "AROHI"


def enrich_wave_e_facts(
    f: dict[str, Any],
    signs: dict[str, int],
    lon: dict[str, float],
    strong: dict[str, bool],
    shadbala_rupas: dict[str, float],
    current: dict[str, float],
    *,
    md: str | None = None,
    ad: str | None = None,
) -> None:
    """Wave E: pure PH-17 Sphuta/transit-to-natal math, PH-14, SC-01, PH-20 & SC-08."""
    if not FULL_PLANET_NAME.keys() <= signs.keys():
        return
    lag = int(f["lagna.sign"])
    lag_lon = f.get("lagna.longitude")
    classical = set(REQUIRED_SHADBALA_RUPAS)
    benefics = {
        p
        for p in FULL_PLANET_NAME
        if f.get(f"{p}.natural_nature") in ("NATURAL_BENEFIC", "CONDITIONAL_BENEFIC")
    }
    malefics = {
        p
        for p in FULL_PLANET_NAME
        if f.get(f"{p}.natural_nature") in ("NATURAL_MALEFIC", "CONDITIONAL_MALEFIC")
    }
    mandi_lon = f.get("upagraha.mandi.longitude")
    gulika_lon = f.get("upagraha.gulika.longitude")
    yama_lon = f.get("upagraha.yamakantaka.longitude")
    gulika_s = f.get("upagraha.gulika.sign")
    mandi_s = f.get("upagraha.mandi.sign")

    def _asp(p: str, target_sign: int) -> bool:
        return p in classical and parashari_aspect_strength(p, signs[p], target_sign) == 1.0

    def _hs(h: int) -> int:
        return (lag + h - 2) % 12 + 1

    def _h_from(s: int, ref_s: int) -> int:
        return ((s - ref_s) % 12) + 1

    def _rel(p1: str, p2: str) -> str:
        if p1 == p2:
            return "SAME"
        if p2 in _NATURAL_FRIENDS.get(p1, frozenset()):
            return "FRIEND"
        if p2 in _NATURAL_ENEMIES.get(p1, frozenset()):
            return "ENEMY"
        return "NEUTRAL"

    def _hit_sign_or_trine(tr_s: int, ts: int) -> bool:
        return (tr_s - ts) % 4 == 0

    def _hit_sign_d9_trine(tr_lon: float, ts: int) -> bool:
        tr_s = int(tr_lon // 30.0) + 1
        tr_d9 = varga_sign(tr_lon, 9)
        return tr_s == ts or tr_d9 == ts or (tr_s - ts) % 4 == 0

    def _hit_sign_d9(tr_lon: float, ts: int) -> bool:
        return (int(tr_lon // 30.0) + 1) == ts or varga_sign(tr_lon, 9) == ts

    l1, l5, l6, l8, l9, l12 = (f.get(f"L{h}.planet") for h in (1, 5, 6, 8, 9, 12))
    khara = f.get("chart.khara_drekkana_lord")
    d3_l = SIGN_LORDS[varga_sign(lag_lon, 3)] if lag_lon is not None else None

    # --- PH-17 exact mod-360° Sphuta & transit-to-natal facts ---
    ju_tr = current.get("JU")
    sa_tr = current.get("SA")
    su_tr = current.get("SU")
    mo_tr = current.get("MO")
    if ju_tr is not None:
        ju_targets: list[tuple[int, str]] = []
        if yama_lon is not None and l1 and l1 in lon:
            ju_targets.append((int(((yama_lon - lon[l1]) % 360.0) // 30.0) + 1, "sphuta.yamakantaka_minus_lagna_lord"))
            ju_targets.append((int(((lon[l1] - yama_lon) % 360.0) // 30.0) + 1, "sphuta.lagna_lord_minus_yamakantaka"))
        if "MO" in lon and "SA" in lon:
            ju_targets.append((int(((lon["MO"] - lon["SA"]) % 360.0) // 30.0) + 1, "sphuta.moon_minus_saturn"))
        if "MA" in lon and "RA" in lon:
            ju_targets.append((int(((lon["MA"] - lon["RA"]) % 360.0) // 30.0) + 1, "sphuta.mars_minus_rahu"))
        if "SU" in lon and yama_lon is not None:
            ju_targets.append((int(((lon["SU"] - yama_lon) % 360.0) // 30.0) + 1, "sphuta.sun_minus_yamakantaka"))
        if "MO" in lon and "SU" in lon:
            ju_targets.append((int(((lon["MO"] - lon["SU"]) % 360.0) // 30.0) + 1, "sphuta.moon_minus_sun"))
        if "JU" in lon and "RA" in lon:
            ju_targets.append((int(((lon["JU"] + lon["RA"]) % 360.0) // 30.0) + 1, "sphuta.jupiter_plus_rahu"))
        if l8:
            ju_targets.append((signs[l8], "natal.8th_lord"))
        if d3_l:
            ju_targets.append((signs[d3_l], "natal.rising_drekkana_lord"))
        if khara:
            ju_targets.append((signs[khara], "natal.22nd_drekkana_lord"))
        if yama_lon is not None and "MO" in lon:
            # PH 17.8: fifth star counting the natal Moon's star as one.
            pratyari=DASHA_ORDER[(int(lon["MO"]*27/360)+4)%9]
            if pratyari in lon:
                ju_targets.append((int(((lon[pratyari]-yama_lon)%360)//30)+1,"sphuta.pratyari_lord_minus_yamakantaka"))
        if lag_lon is not None and "SU" in lon and mandi_lon is not None:
            disp_lsm = SIGN_LORDS[int(((lag_lon + lon["SU"] + mandi_lon) % 360.0) // 30.0) + 1]
            ju_targets.append((signs[disp_lsm], "sphuta.dispositor_of_lagna_sun_mandi"))
        ju_ctx = f["transit.contexts"]["JUPITER"]
        _record_targets(ju_ctx,ju_targets,"sign_navamsha_or_trine_of","sign_or_trine_of","in_sign_or_navamsha_of")
        if ju_targets:
            ju_ctx["transit.sign_navamsha_or_trine_of"] = [
                lbl for ts, lbl in ju_targets if _hit_sign_d9_trine(ju_tr, ts)
            ]
            ju_ctx["transit.sign_or_trine_of"] = [
                lbl for ts, lbl in ju_targets if _hit_sign_or_trine(int(ju_tr // 30.0) + 1, ts)
            ]
            ju_ctx["transit.in_sign_or_navamsha_of"] = [
                lbl for ts, lbl in ju_targets if _hit_sign_d9(ju_tr, ts)
            ]
    if sa_tr is not None:
        sa_tr_s = int(sa_tr // 30.0) + 1
        sa_targets: list[tuple[int, str]] = []
        if gulika_lon is not None and yama_lon is not None:
            sa_targets.append((int(((gulika_lon - yama_lon) % 360.0) // 30.0) + 1, "sphuta.gulika_minus_yamakantaka"))
        if "SA" in lon and "MO" in lon:
            sa_targets.append((int(((lon["SA"] - lon["MO"]) % 360.0) // 30.0) + 1, "sphuta.saturn_minus_moon"))
        if mandi_lon is not None and "SA" in lon:
            sa_targets.append((int(((mandi_lon - lon["SA"]) % 360.0) // 30.0) + 1, "sphuta.mandi_minus_saturn"))
        if gulika_lon is not None and "SA" in lon:
            sa_targets.append((int(((9.0 * gulika_lon + 9.0 * lon["SA"]) % 360.0) // 30.0) + 1, "sphuta.nine_gulika_plus_nine_saturn"))
        if l6 and l8 and l12 and all(p in lon for p in (l6, l8, l12)):
            sa_targets.append((int(((lon[l6] + lon[l8] + lon[l12]) % 360.0) // 30.0) + 1, "sphuta.sum_6th_8th_12th_lords"))
        if khara:
            sa_targets.append((signs[khara], "natal.22nd_drekkana_lord"))
        if gulika_s is not None:
            sa_targets.append((int(gulika_s), "natal.gulika_sign"))
        if mandi_s is not None:
            sa_targets.append((int(mandi_s), "natal.mandi"))
        if lag_lon is not None and mandi_lon is not None and l8 and l8 in lon:
            m_plus = (mandi_lon + ((lon[l8] - lag_lon) % 360.0)) % 360.0
            sa_targets.append((int(m_plus // 30.0) + 1, "derived.mandi_plus_distance_from_8th_lord"))
        sa_ctx = f["transit.contexts"]["SATURN"]
        _record_targets(sa_ctx,sa_targets,"sign_navamsha_or_trine_of","sign_or_trine_of","in_sign_or_navamsha_of","in_sign_of","trine_of")
        if sa_targets:
            sa_ctx["transit.sign_navamsha_or_trine_of"] = [
                lbl for ts, lbl in sa_targets if _hit_sign_d9_trine(sa_tr, ts)
            ]
            sa_ctx["transit.sign_or_trine_of"] = [
                lbl for ts, lbl in sa_targets if _hit_sign_or_trine(sa_tr_s, ts)
            ]
            sa_ctx["transit.in_sign_or_navamsha_of"] = [
                lbl for ts, lbl in sa_targets if _hit_sign_d9(sa_tr, ts)
            ]
            sa_ctx["transit.in_sign_of"] = [lbl for ts, lbl in sa_targets if sa_tr_s == ts]
            sa_ctx["transit.trine_of"] = [
                lbl for ts, lbl in sa_targets if _hit_sign_or_trine(sa_tr_s, ts)
            ]
        # Only emit transit.in_drekkana_of when all 5 Dhuma-group aprakasha longitudes are computed
        aprakasha = f.get("_aprakasha_longitudes")
        names=("dhuma","vyatipata","parivesha","indrachapa","upaketu")
        if isinstance(aprakasha,dict) and all(aprakasha.get(n) is not None for n in names):
            dhuma_sum=sum(float(aprakasha[n]) for n in names)%360.0
            dhuma_d3_sign = varga_sign(dhuma_sum, 3)
            sa_ctx["transit.in_drekkana_of"] = (
                "sphuta.dhuma_five_upagraha_sum"
                if varga_sign(sa_tr, 3) == dhuma_d3_sign
                else ""
            )
    if mo_tr is not None and "MO" in lon:
        mo_tr_s = int(mo_tr // 30.0) + 1
        mo_khara = SIGN_LORDS[varga_sign((lon["MO"] + 210.0) % 360.0, 3)]
        mo_ctx = f["transit.contexts"]["MOON"]
        _record_targets(mo_ctx,[(signs[mo_khara],"natal.khara_drekkana_lord_from_moon")],"sign_or_trine_of")
        mo_ctx["transit.sign_or_trine_of"] = (
            "natal.khara_drekkana_lord_from_moon"
            if _hit_sign_or_trine(mo_tr_s, signs[mo_khara])
            else "NONE"
        )
        mo_ctx["transit.house_from_lagna"] = _h_from(mo_tr_s, lag)
    if su_tr is not None and "VE" in current:
        f["transit.contexts"]["SUN"]["transit.house_from_natal_venus"] = _h_from(
            int(su_tr // 30.0) + 1, signs["VE"]
        )
    if all(x is not None for x in (sa_tr, ju_tr, su_tr, mo_tr, mandi_s, khara, l6, l8, l12)):
        dust_s = {signs[p] for p in (l6, l8, l12) if p}
        if khara:
            dust_s.add(signs[khara])
        if mandi_s is not None:
            dust_s.add(int(mandi_s))
        all_hit = all(
            any(_hit_sign_d9_trine(t_lon, ts) for ts in dust_s)  # type: ignore[arg-type]
            for t_lon in (sa_tr, ju_tr, su_tr, mo_tr)
        )
        f["transit.saturn_jupiter_sun_moon_all_in"] = (
            "natal.dusthana_lords_khara_mandi_sign_navamsha_trine" if all_hit else "NONE"
        )

    # --- PH-14 exact disease & H8 dominance ---
    h6_s, h7_s, h8_s = _hs(6), _hs(7), _hs(8)
    h8_occ = [p for p in classical if signs[p] == h8_s]
    dom8=unique_strongest(h8_occ,shadbala_rupas) if h8_occ else l8
    if dom8:
        f["house_8.dominant_planet"]=FULL_PLANET_NAME[dom8]
    dis_candidates = [p for p in classical if p in (l6, l8) or signs[p] in (h6_s, h8_s)]
    dp=unique_strongest(dis_candidates,shadbala_rupas)
    if dp and l6 and l8:
        f["disease_indicator.planet"]=FULL_PLANET_NAME[dp]
    for p, name in FULL_PLANET_NAME.items():
        if p in classical:
            f[f"{name.lower()}.is_disease_indicator"] = (
                p in (l6, l8) or signs[p] in (h6_s, h8_s) or _asp(p, h6_s) or _asp(p, h8_s)
            )
    f["node_or_gulika.is_disease_indicator"] = any(
        signs[q] in (h6_s, h8_s) for q in ("RA", "KE")
    ) or (gulika_s is not None and int(gulika_s) in (h6_s, h8_s))
    f["houses_7_8.malefic_occupied"] = any(signs[q] in (h7_s, h8_s) for q in malefics)
    f["houses_7_8.lord_6_or_8_associated"] = any(
        p is not None and signs[p] in (h7_s, h8_s) for p in (l6, l8)
    )
    f["house_8.rashi_and_d9_lord_sign_evaluated"] = l8 is not None
    f["classical_rebirth.lords_9_5_evaluated"] = l9 is not None and l5 is not None
    f["house_8.death_cause_factors_present"] = (
        any(signs[q] == h8_s or _asp(q, h8_s) for q in malefics) or l8 is not None
    )

    # --- SC-01 exact gender, Pakesha & Pancha-Prakara roles ---
    if l1 and l1 in shadbala_rupas and "MO" in shadbala_rupas:
        f["lagna.is_stronger_than_MO"] = shadbala_rupas[l1] > shadbala_rupas["MO"]
    f["MO_lagna.d9_parity"] = "ODD" if f["MO.d9_sign"] % 2 == 1 else "EVEN"
    if mandi_lon is not None:
        f["mandi_lagna.d9_parity"] = "ODD" if varga_sign(float(mandi_lon), 9) % 2 == 1 else "EVEN"
    if md and ad:
        pakesha = SIGN_LORDS[signs[md]]
        h_pk = _h_from(signs[ad], signs[pakesha])
        f["planet.house_from_pakesha"] = h_pk
        f["dasha.relation_to_pakesha"] = _rel(ad, pakesha)
        if h_pk in (6, 8, 12):
            f["dasha.planet_role"] = "VEDHAKA"
        elif h_pk in (3, 11):
            f["dasha.planet_role"] = "BODHAKA"
        elif h_pk in (4, 5, 9, 10):
            f["dasha.planet_role"] = "KARAKA"
        else:
            f["dasha.planet_role"] = "PACHAKA"

    # --- PH-20 & SC-08 exact remaining facts ---
    if md:
        f["dasha_lord.is_auspicious"] = (
            md in benefics or md in {l1, l5, l9}
        )
    if f.get("transit.moon_house_from_md_lord") is not None:
        f["transit.moon_in_auspicious_md_position"] = f["transit.moon_house_from_md_lord"] in (
            3, 5, 6, 7, 9, 10, 11,
        )
    stronger_lum=unique_strongest(("SU","MO"),shadbala_rupas)
    if stronger_lum and stronger_lum in lon:
        sl_d3_lord = SIGN_LORDS[varga_sign(lon[stronger_lum], 3)]
        f["stronger_luminary.d3_lord.code"] = sl_d3_lord
        f["stronger_luminary.d3_lord.present"] = sl_d3_lord in signs
        f["stronger_luminary.d3_lord.dignity_evaluated"] = (
            f.get(f"{sl_d3_lord}.dignity") is not None
        )
    if l5:
        h5_d9_dig = f.get(f"{l5}.d9_dignity")
        f["house_5.deity_planet.present"] = l5 in signs
        if h5_d9_dig is not None:
            f["house_5.deity_planet.in_exalted_or_friend_amsha"] = h5_d9_dig in (
                "EXALTED", "DEEP_EXALTED", "OWN", "OWN_SIGN", "FRIEND",
            )
    if l9 and l9 in strong:
        f["yogas.bhagya_yoga"] = (
            strong.get(l9) is True and _h_from(signs[l9], lag) in (1, 4, 5, 7, 9, 10)
        )
    if md and md in current:
        from parashar.astrocore.strength import ashtakavarga as _av

        sav = _av(lag, signs)["sav"]
        tr_sav = int(sav[int(current[md] // 30.0)])
        f["sav.sign_bindus"] = tr_sav
        f["transit.sarvashtakavarga_bindus"] = tr_sav


def enrich_wave_f_facts(
    f: dict[str, Any],
    signs: dict[str, int],
    lon: dict[str, float],
    strong: dict[str, bool],
    shadbala_rupas: dict[str, float],
    *,
    md: str | None = None,
    ad: str | None = None,
    local_time_str: str | None = None,
) -> None:
    """Wave F: final exact computable facts (PH-03/05/07/12/14, SC-17, UK-K1C1/C4/K2C2)."""
    if not FULL_PLANET_NAME.keys() <= signs.keys():
        return
    lag = int(f["lagna.sign"])
    lag_lon = f.get("lagna.longitude")
    classical = set(REQUIRED_SHADBALA_RUPAS)
    benefics = {
        p
        for p in FULL_PLANET_NAME
        if f.get(f"{p}.natural_nature") in ("NATURAL_BENEFIC", "CONDITIONAL_BENEFIC")
    }
    malefics = {
        p
        for p in FULL_PLANET_NAME
        if f.get(f"{p}.natural_nature") in ("NATURAL_MALEFIC", "CONDITIONAL_MALEFIC")
    }
    mo_s = signs["MO"]

    def _asp(p: str, target_sign: int) -> bool:
        return p in classical and parashari_aspect_strength(p, signs[p], target_sign) == 1.0

    def _hs(h: int) -> int:
        return (lag + h - 2) % 12 + 1

    def _h_from(s: int, ref_s: int) -> int:
        return ((s - ref_s) % 12) + 1

    def _mod(s: int) -> str:
        return ("MOVABLE", "FIXED", "DUAL")[(s - 1) % 3]

    # --- PH-03 Lagna varga lords ---
    for div, name in ((2, "hora"), (3, "drekkana"), (9, "navamsha"), (12, "dwadashamsha"), (30, "trimshamsha")):
        if lag_lon is None:break
        vl = SIGN_LORDS[varga_sign(lag_lon, div)]
        if vl in strong:
            f[f"lagna_{name}_lord.strong"] = strong[vl]
            if div == 3:
                f["lagna_drekkana_lord.well_placed_or_strong"] = (
                    strong[vl] or _h_from(signs[vl], lag) in (1, 4, 5, 7, 9, 10, 11)
                )

    # --- PH-05-09-R02 ---
    l1, l2, l5, l7, l10, l12 = (f.get(f"L{h}.planet") for h in (1, 2, 5, 7, 10, 12))
    h10_s = _hs(10)
    if l10:
        f["tenth_house.lord_associates_or_aspects"] = signs[l10] == h10_s or _asp(l10, h10_s)
        l10_d9_l = SIGN_LORDS[f[f"{l10}.d9_sign"]]
        f["tenth_lord_navamsha_dispositor.navamsha_modality"] = _mod(f[f"{l10_d9_l}.d9_sign"])

    # --- PH-07 Moon & benefic-kendra counts ---
    s_names = [
        "ARIES", "TAURUS", "GEMINI", "CANCER", "LEO", "VIRGO",
        "LIBRA", "SCORPIO", "SAGITTARIUS", "CAPRICORN", "AQUARIUS", "PISCES",
    ]
    if f.get("MO.is_waxing") is not None and f.get("MO.is_full") is not None:
        wax = bool(f["MO.is_waxing"])
        f["planet.MOON.bright"] = wax
        f["planet.MOON.full_or_bright"] = wax or bool(f["MO.is_full"])
    f["planet.MOON.navamsha_sign"] = s_names[f["MO.d9_sign"] - 1]
    f["planet.MOON.aspected_by_exalted_or_own_planet"] = any(
        p != "MO"
        and _asp(p, mo_s)
        and (f.get(f"{p}.dignity") in ("EXALTED", "DEEP_EXALTED") or signs[p] in OWN_SIGNS[p])
        for p in classical
    )
    f["planet.MOON.aspected_by_strong_planet"] = _any_strength((p for p in classical if p != "MO" and _asp(p, mo_s)),strong)
    f["planet.MOON.in_auspicious_navamsha"] = SIGN_LORDS[f["MO.d9_sign"]] in benefics
    f["lagna.occupied_by_malefic"] = any(signs[q] == lag for q in malefics)
    kendra_s = {_hs(h) for h in (1, 4, 7, 10)}
    f["chart.unafflicted_benefics_in_kendra_count"] = sum(
        1
        for p in ("JU", "VE", "ME")
        if signs[p] in kendra_s
        and not any(q != p and (signs[q] == signs[p] or _asp(q, signs[p])) for q in malefics)
    )
    if classical<=strong.keys():
        f["chart.strong_own_navamsha_benefic_aspected_no_deb_enemy_count"] = sum(
            1
            for p in classical
            if strong.get(p) is True
            and f[f"{p}.d9_sign"] in OWN_SIGNS[p]
            and f.get(f"{p}.dignity") not in ("DEBILITATED", "DEEP_DEBILITATED", "ENEMY")
            and any(q != p and _asp(q, signs[p]) for q in benefics)
        )

    # --- PH-12-27-R01 ---
    h5_s = _hs(5)
    if ad:
        f["antardasha.lord_occupies_aspects_or_rules_5th"] = (
            ad == l5 or signs[ad] == h5_s or _asp(ad, h5_s)
        )
    if md:
        f["dasha.combined_lagna_7_5_mahadasha_active"] = md in {l1, l5, l7}

    # --- PH-14-10-R01 ---
    f["luminary.house_from_lagna"] = [f.get("SU.house"), f.get("MO.house")]
    f["luminary.saturn_or_mars_association_or_aspect"] = any(
        signs[m] == signs[lum] or _asp(m, signs[lum])
        for m in ("SA", "MA")
        for lum in ("SU", "MO")
    )

    # --- SC-17-09 ---
    f["benefics.house"] = [_h_from(signs[bp], lag) for bp in ("JU", "VE", "ME")]
    f["yoga.neecha_rajayoga_present"] = bool(
        f.get("chart.debilitated_planet_sign_lord_in_kendra")
        or f.get("chart.debilitated_planet_exaltation_lord_in_kendra")
    )

    # --- UK-K1C1-08 Mandi/Gulika houses ---
    gk_s = f.get("upagraha.gulika.sign")
    md_s = f.get("upagraha.mandi.sign")
    if gk_s is not None:
        f["GK.house_occupied"] = _h_from(int(gk_s), lag)
    if md_s is not None:
        f["MD.house_occupied"] = _h_from(int(md_s), lag)

    # --- UK-K1C4 AK/AL/midnight ---
    ak=unique_strongest(classical,{p:v%30.0 for p,v in lon.items()})
    if ak:
        ak_s = signs[ak]
        ak_h4 = (ak_s + 2) % 12 + 1
        if f.get("MO.is_full") is not None:
            f["atmakaraka.conjunct_full_MO"] = (
                ak != "MO" and signs["MO"] == ak_s and bool(f["MO.is_full"])
            )
        f["atmakaraka_H4.linked_with_MO_VE"] = any(
            signs[q] == ak_h4 or _asp(q, ak_h4) for q in ("MO", "VE")
        )
        f["atmakaraka_H4.watery_planet_aspected_by_VE"] = (
            any(signs[q] == ak_h4 for q in ("MO", "VE")) and _asp("VE", ak_h4)
        )
    if l1:
        al_s = _arudha_sign(lag, signs[l1])
        al_h4 = (al_s + 2) % 12 + 1
        f["arudha_lagna_H4.has_exalted_planet"] = any(
            signs[p] == al_h4 and f.get(f"{p}.dignity") in ("EXALTED", "DEEP_EXALTED")
            for p in classical
        )
        f["arudha_lagna_H4.occupied_or_aspected_by_benefic"] = any(
            signs[q] == al_h4 or _asp(q, al_h4) for q in benefics
        )
    if local_time_str and "T" in local_time_str:
        t_part = local_time_str.split("T", 1)[1]
        hh, mm = (int(x) for x in t_part.split(":")[:2])
        f["birth.within_two_ghatis_after_midnight"] = hh == 0 and mm <= 48

    # --- UK-K2C2-08 ---
    if md:
        marakas = {p for p in (l2, l7) if p}
        f["dasha.md_lord_associated_with_maraka"] = md in marakas or any(
            signs[m] == signs[md] or _asp(m, signs[md]) for m in marakas
        )
        f["dasha.md_lord_is_maraka_occupant_malefic"] = (
            md in malefics and _h_from(signs[md], lag) in (2, 7)
        )
    # --- Final exact 1-liners: SC-06-076/097a/103 & SC-15/SC-05 Drekkana ---
    if f.get("JU.in_benefic_varga") is not None:
        f["planet.JU.in_benefic_varga"] = bool(f["JU.in_benefic_varga"])
    if f.get("VE.in_benefic_varga") is not None:
        f["planet.VE.in_benefic_varga"] = bool(f["VE.in_benefic_varga"])
    if f.get("karaka.marriage.aspected_by_JU") is not None:
        f["karaka.marriage.strongest.aspected_by_JU"] = bool(f["karaka.marriage.aspected_by_JU"])
    if f.get("karaka.marriage.aspected_by_benefic") is not None:
        f["karaka.marriage.strongest.aspected_by_benefic"] = bool(
            f["karaka.marriage.aspected_by_benefic"]
        )
    if f.get("karaka.marriage.aspected_by_malefic") is not None:
        f["karaka.marriage.strongest.aspected_by_malefic"] = bool(
            f["karaka.marriage.aspected_by_malefic"]
        )
    if f.get("karaka.marriage.with_malefic") is not None:
        f["karaka.marriage.strongest.with_malefic"] = bool(f["karaka.marriage.with_malefic"])
    dry_signs = {1, 5, 9, 10}
    dry_planets = {"SU", "MA", "SA"}
    h7_s = _hs(7)
    f["house.7.in_dry_sign"] = h7_s in dry_signs
    if l7:
        f["house_lord.7.in_dry_sign"] = signs[l7] in dry_signs
        f["house_lord.7.with_dry_planet"] = any(
            q != l7 and signs[q] == signs[l7] for q in dry_planets
        )
    # Classical Sarpa/Pasha/Nigada Drekkana labels (Saravali / BPHS 36-drekkana scheme)
    # (sign_1based, part_0based_0_to_2)
    sarpa_d3 = {(4, 1), (4, 2), (8, 0), (8, 1), (12, 2)}
    pasha_d3 = {(2, 0), (3, 1), (10, 0)}
    if "JU" in lon:
        ju_key = (signs["JU"], int((lon["JU"] % 30.0) // 10.0))
        f["JU.drekkana"] = (
            "PASHA" if ju_key in pasha_d3 else ("SARPA" if ju_key in sarpa_d3 else "ORDINARY")
        )
    l8 = f.get("L8.planet")
    if l8 and l8 in lon:
        l8_key = (signs[l8], int((lon[l8] % 30.0) // 10.0))
        f["house_lord.8.d3_nature"] = (
            "PASHA" if l8_key in pasha_d3 else ("SARPA" if l8_key in sarpa_d3 else "ORDINARY")
        )
    _ = l12, shadbala_rupas
