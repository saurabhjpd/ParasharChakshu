"""Normalized evidence, modifiers, and separated Promise/Capacity/Affliction/Timing vectors."""

from __future__ import annotations

import math
from typing import Any

from parashar.astrocore.jaimini import rashi_drishti
from parashar.astrocore.strength import (
    GRAHAS_7,
    avasthas,
    compute_avasthas,
    compute_badhakesh,
    compute_bhava_bala,
    compute_dispositor_graph,
    compute_graha_yuddha,
    detect_parivartana,
    moon_paksha,
)
from parashar.astrocore.vargas import varga_sign, whole_sign_house
from parashar.contracts.panchang import SIGN_LORD

NATURAL_BENEFICS = frozenset({"JU", "VE", "MO", "ME"})
NATURAL_MALEFICS = frozenset({"SU", "MA", "SA", "RA", "KE"})

_AVASTHA_WEIGHT = {"YUVA": 1.0, "KUMARA": 0.85, "VRIDDHA": 0.6, "BALA": 0.55, "MRITA": 0.3}

# Classical BPHS base combustion orbs (degrees from Sun)
COMBUSTION_ORBS_BPHS: dict[str, float] = {
    "MO": 12.0,
    "MA": 17.0,
    "ME": 14.0,
    "VE": 10.0,
    "JU": 11.0,
    "SA": 15.0,
}

COMBUSTION_ORBS_RETROGRADE: dict[str, float] = {
    **COMBUSTION_ORBS_BPHS,
    "ME": 12.0,
    "VE": 8.0,
}

# Debilitation signs (1=Aries..12=Pisces) and exaltation signs
_DEBIL_SIGN: dict[str, int] = {
    "SU": 7,
    "MO": 8,
    "MA": 4,
    "ME": 12,
    "JU": 10,
    "VE": 6,
    "SA": 1,
}
_EXALT_SIGN: dict[str, int] = {
    "SU": 1,
    "MO": 2,
    "MA": 10,
    "ME": 6,
    "JU": 4,
    "VE": 12,
    "SA": 7,
}


def clip(val: float, lo: float = 0.0, hi: float = 1.0) -> float:
    """Clamp float value into [lo, hi]."""
    return max(lo, min(hi, val))


def combustion_metrics(
    pid: str,
    lon: float,
    sun_lon: float,
    retrograde: bool = False,
    profile: str = "BPHS_BASE",
) -> dict[str, Any]:
    """Continuous quadratic combustion severity in [0, 1] with configurable orb profile."""
    if pid in ("SU", "RA", "KE"):
        return {
            "state": "NO",
            "is_combust": False,
            "severity_class": "NONE",
            "separation_deg": 0.0 if pid == "SU" else 180.0,
            "orb_deg": 0.0,
            "severity": 0.0,
            "profile": profile,
        }
    orbs = (
        COMBUSTION_ORBS_RETROGRADE
        if (profile == "BPHS_RETRO_ADJ" and retrograde)
        else COMBUSTION_ORBS_BPHS
    )
    orb = orbs.get(pid, 0.0)
    diff = abs((lon - sun_lon) % 360.0)
    sep = round(min(diff, 360.0 - diff), 2)
    severity = round((1.0 - sep / orb) ** 2, 4) if (orb > 0.0 and sep < orb) else 0.0
    if severity == 0.0:
        sev_cls = "NONE"
    elif severity < 0.25:
        sev_cls = "MILD"
    elif severity < 0.65:
        sev_cls = "MODERATE"
    else:
        sev_cls = "DEEP"
    return {
        "state": "YES" if severity > 0.0 else "NO",
        "is_combust": severity > 0.0,
        "severity_class": sev_cls,
        "separation_deg": sep,
        "orb_deg": orb,
        "severity": severity,
        "profile": profile,
    }


def parashari_aspect_strength(pid: str, from_house: int, to_house: int) -> float:
    """Graded BPHS Graha Drishti strength in [0, 1] from one house to another."""
    rel = (to_house - from_house) % 12 + 1
    if rel == 7:
        return 1.0
    if pid == "MA" and rel in (4, 8):
        return 1.0
    if pid == "JU" and rel in (5, 9):
        return 1.0
    if pid == "SA" and rel in (3, 10):
        return 1.0
    if rel in (4, 8):
        return 0.75
    if rel in (5, 9):
        return 0.50
    if rel in (3, 10):
        return 0.25
    return 0.0


def _planet_pressure(pid: str, p: dict[str, Any], sb: dict[str, dict[str, Any]]) -> float:
    """Normalized planetary weight in [0.3, 1.0] for Kartari pressure/support."""
    if pid in GRAHAS_7:
        ratio = clip(sb[pid]["rupas"] / sb[pid]["required_rupas"], 0.4, 1.3) / 1.3
        return round(0.4 + 0.6 * ratio, 3)
    return 0.65


def kartari_by_house(
    planets: list[dict[str, Any]],
    sb: dict[str, dict[str, Any]],
    use_chalit: bool = False,
) -> dict[int, dict[str, Any]]:
    """Compute Paap-Kartari and Shubha-Kartari separately for each house 1..12."""
    h_key = "house_chalit" if use_chalit else "house_whole"
    by_house: dict[int, list[dict[str, Any]]] = {h: [] for h in range(1, 13)}
    for p in planets:
        by_house[int(p[h_key])].append(p)

    out: dict[int, dict[str, Any]] = {}
    for h in range(1, 13):
        prev_h = (h - 2) % 12 + 1
        next_h = h % 12 + 1
        l_mal = max(
            (
                _planet_pressure(p["id"], p, sb)
                for p in by_house[prev_h]
                if p["id"] in NATURAL_MALEFICS
            ),
            default=0.0,
        )
        r_mal = max(
            (
                _planet_pressure(p["id"], p, sb)
                for p in by_house[next_h]
                if p["id"] in NATURAL_MALEFICS
            ),
            default=0.0,
        )
        l_ben = max(
            (
                _planet_pressure(p["id"], p, sb)
                for p in by_house[prev_h]
                if p["id"] in NATURAL_BENEFICS
            ),
            default=0.0,
        )
        r_ben = max(
            (
                _planet_pressure(p["id"], p, sb)
                for p in by_house[next_h]
                if p["id"] in NATURAL_BENEFICS
            ),
            default=0.0,
        )
        ben_support = clip(0.5 * (l_ben + r_ben))
        pk = round(clip(0.40 * l_mal + 0.40 * r_mal - 0.20 * ben_support), 3)
        sk = round(clip(0.40 * l_ben + 0.40 * r_ben), 3)
        out[h] = {
            "house": h,
            "papakartari": bool(l_mal > 0.0 and r_mal > 0.0 and pk >= 0.30),
            "shubhakartari": bool(l_ben > 0.0 and r_ben > 0.0 and sk >= 0.30),
            "left_pressure": round(l_mal, 3),
            "right_pressure": round(r_mal, 3),
            "benefic_support": round(ben_support, 3),
            "papa_severity": pk,
            "shubha_support": sk,
        }
    return out


def neecha_bhanga_status(
    planets: list[dict[str, Any]],
    asc_sign: int,
    sb: dict[str, dict[str, Any]],
) -> dict[str, dict[str, Any]]:
    """Evaluate 3 separate Neecha Bhanga flags without overwriting planet dignity."""
    pmap = {p["id"]: p for p in planets if p["id"] in GRAHAS_7}
    mo_sign = int(pmap["MO"]["sign"])
    out: dict[str, dict[str, Any]] = {}

    for pid, p in pmap.items():
        is_deb = p["dignity"] == "DEBILITATED"
        if not is_deb:
            out[pid] = {
                "is_debilitated": False,
                "has_neecha_bhanga": False,
                "has_neecha_bhanga_raja_yoga": False,
                "cancellation_strength": 0.0,
                "conditions_met": [],
            }
            continue

        debil_sign = _DEBIL_SIGN[pid]
        exalt_sign = _EXALT_SIGN[pid]
        debil_lord = SIGN_LORD[debil_sign - 1]
        exalt_lord = SIGN_LORD[exalt_sign - 1]

        conditions: list[str] = []
        cancelling_lords: list[str] = []

        for label, helper in (("DEBIT_LORD_KENDRA", debil_lord), ("EXALT_LORD_KENDRA", exalt_lord)):
            hp = pmap[helper]
            h_lagna = int(hp["house_whole"])
            h_moon = whole_sign_house(int(hp["sign"]), mo_sign)
            if h_lagna in (1, 4, 7, 10) or h_moon in (1, 4, 7, 10):
                conditions.append(label)
                cancelling_lords.append(helper)

        # Mutual aspect or conjunction between debilitated planet and its debilitation-sign lord
        if debil_lord != pid:
            dl_h = int(pmap[debil_lord]["house_whole"])
            p_h = int(p["house_whole"])
            if dl_h == p_h or parashari_aspect_strength(debil_lord, dl_h, p_h) >= 0.75:
                conditions.append("DEBIT_LORD_ASPECT_OR_CONJUNCT")
                cancelling_lords.append(debil_lord)

        # Planet itself in Kendra from Lagna or Moon (stricter Raja Yoga factor)
        in_kendra = int(p["house_whole"]) in (1, 4, 7, 10) or whole_sign_house(
            int(p["sign"]), mo_sign
        ) in (
            1,
            4,
            7,
            10,
        )

        has_nb = len(conditions) >= 1
        max_helper_ratio = max(
            (
                clip(sb[h]["rupas"] / sb[h]["required_rupas"], 0.0, 1.3) / 1.3
                for h in cancelling_lords
            ),
            default=0.0,
        )
        has_nbry = has_nb and in_kendra and max_helper_ratio >= 0.70

        out[pid] = {
            "is_debilitated": True,
            "has_neecha_bhanga": has_nb,
            "has_neecha_bhanga_raja_yoga": has_nbry,
            "cancellation_strength": round(max_helper_ratio, 3) if has_nb else 0.0,
            "conditions_met": sorted(set(conditions)),
        }
    return out


def gajakesari_status(
    planets: list[dict[str, Any]],
    sb: dict[str, dict[str, Any]],
    combust_map: dict[str, dict[str, Any]],
    nb_map: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    """Separate Gajakesari formation, qualification, and delivery strength."""
    pmap = {p["id"]: p for p in planets if p["id"] in GRAHAS_7}
    ju, mo = pmap["JU"], pmap["MO"]
    rel = whole_sign_house(int(ju["sign"]), int(mo["sign"]))
    formed = rel in (1, 4, 7, 10)
    if not formed:
        return {"formed": False, "qualified": False, "strength": 0.0}

    ju_ratio = clip(sb["JU"]["rupas"] / sb["JU"]["required_rupas"], 0.0, 1.3) / 1.3
    mo_ratio = clip(sb["MO"]["rupas"] / sb["MO"]["required_rupas"], 0.0, 1.3) / 1.3
    ju_combust = float(combust_map["JU"]["severity"])
    ju_debil_unrecovered = ju["dignity"] == "DEBILITATED" and not nb_map["JU"]["has_neecha_bhanga"]
    mo_debil_unrecovered = mo["dignity"] == "DEBILITATED" and not nb_map["MO"]["has_neecha_bhanga"]

    qualified = (not ju_debil_unrecovered) and (not mo_debil_unrecovered) and ju_combust < 0.50
    strength = round(clip((0.55 * ju_ratio + 0.45 * mo_ratio) * (1.0 - 0.5 * ju_combust)), 3)
    return {"formed": True, "qualified": qualified, "strength": strength}


def node_support(
    planets: list[dict[str, Any]],
    sb: dict[str, dict[str, Any]],
    fn: dict[str, dict[str, Any]],
) -> dict[str, dict[str, Any]]:
    """Evaluate Rahu/Ketu via dispositor, nakshatra lord, conjunctions, and aspects (no combustion)."""
    pmap = {p["id"]: p for p in planets}
    out: dict[str, dict[str, Any]] = {}
    for nid in ("RA", "KE"):
        node = pmap[nid]
        sign = int(node["sign"])
        dispositor = SIGN_LORD[sign - 1]
        disp_ratio = (
            clip(sb[dispositor]["rupas"] / sb[dispositor]["required_rupas"], 0.0, 1.3) / 1.3
        )

        conjunct = [
            p["id"]
            for p in planets
            if p["id"] != nid and int(p["house_whole"]) == int(node["house_whole"])
        ]
        ben_conj = sum(1 for c in conjunct if c in NATURAL_BENEFICS)
        mal_conj = sum(1 for c in conjunct if c in NATURAL_MALEFICS and c not in ("RA", "KE"))
        c_score = clip(0.5 + 0.2 * ben_conj - 0.15 * mal_conj)

        # Parashari aspects received by the node's house
        node_h = int(node["house_whole"])
        ben_asp = sum(
            parashari_aspect_strength(p["id"], int(p["house_whole"]), node_h)
            for p in planets
            if p["id"] in NATURAL_BENEFICS and p["id"] != nid
        )
        a_score = clip(0.4 + 0.3 * ben_asp)

        support = round(
            clip(0.50 * disp_ratio + 0.20 * disp_ratio + 0.15 * c_score + 0.15 * a_score), 3
        )
        out[nid] = {
            "sign": sign,
            "bhava_rashi": int(node["house_whole"]),
            "bhava_chalit": int(node["house_chalit"]),
            "dispositor": dispositor,
            "dispositor_strength": round(disp_ratio, 3),
            "dispositor_functional_nature": fn[dispositor]["role"],
            "conjunct_planets": conjunct,
            "support_score": support,
        }
    return out


def _graha_capacity(
    pid: str,
    p: dict[str, Any],
    sb: dict[str, dict[str, Any]],
    combust_map: dict[str, dict[str, Any]],
    nb_map: dict[str, dict[str, Any]],
    varga_div: int,
    asc_lon: float,
) -> float:
    """Normalized delivery capacity [0..1] for a graha without Drik double-counting or retrograde penalty."""
    if pid not in GRAHAS_7:
        return 0.55
    # Subtract fixed drik=20.0 from shadbala total so aspect strength is not double-counted
    non_drik_virupas = max(0.0, float(sb[pid]["total_virupas"]) - float(sb[pid]["drik"]))
    req_non_drik = max(1.0, float(sb[pid]["required_rupas"]) * 60.0 - 20.0)
    sb_norm = clip(non_drik_virupas / (req_non_drik * 1.25))

    av = avasthas(int(p["sign"]), float(p["longitude"]) % 30.0, p["dignity"])
    av_norm = _AVASTHA_WEIGHT[av["baladi"]]

    v_lagna = varga_sign(asc_lon, varga_div)
    v_house = whole_sign_house(varga_sign(float(p["longitude"]), varga_div), v_lagna)
    v_norm = 0.80 if v_house in (1, 4, 5, 7, 9, 10, 11) else 0.42
    if p["vargottama"]:
        v_norm = clip(v_norm + 0.15)

    cap = 0.55 * sb_norm + 0.30 * v_norm + 0.15 * av_norm
    # Continuous combustion penalty (affects delivery, not natal promise)
    comb_sev = float(combust_map[pid]["severity"])
    cap *= 1.0 - 0.35 * comb_sev
    # Partial recovery if debilitated with Neecha Bhanga
    if nb_map[pid]["has_neecha_bhanga"]:
        cap = clip(cap + 0.15 * float(nb_map[pid]["cancellation_strength"]))
    return round(clip(cap), 3)


def compute_domain_vectors(
    *,
    domain_key: str,
    houses: tuple[int, ...],
    varga_div: int,
    k_planets: list[dict[str, Any]],
    asc_lon: float,
    asc_sign: int,
    sb: dict[str, dict[str, Any]],
    fn: dict[str, dict[str, Any]],
    ak: dict[str, Any],
    sens: dict[str, Any],
    combust_map: dict[str, dict[str, Any]],
    kartari_map: dict[int, dict[str, Any]],
    nb_map: dict[str, dict[str, Any]],
    yogas: list[dict[str, Any]],
    gender: str,
) -> dict[str, Any]:
    """Compute separated P_d (promise), C_d (capacity), A_d (affliction), and N_d (natal index)."""
    pmap = {p["id"]: p for p in k_planets}
    lords_by_house = {h: SIGN_LORD[(asc_sign + h - 2) % 12] for h in range(1, 13)}
    primary_h = houses[0]
    lord = lords_by_house[primary_h]

    # Karakas per domain
    domain_karakas: dict[str, tuple[str, ...]] = {
        "career": ("SU", "SA"),
        "wealth": ("JU",),
        "relationships": ("VE",) if gender == "M" else (("JU",) if gender == "F" else ("VE", "JU")),
        "education": ("ME", "JU"),
        "health": ("SU", "MO"),
    }
    karakas = domain_karakas.get(domain_key, ("JU",))

    # 1. Natal Promise P_d
    lord_h = int(pmap[lord]["house_whole"])
    lord_good_h = (
        0.85 if lord_h in (1, 4, 5, 7, 9, 10, 11) else (0.35 if lord_h in (6, 8, 12) else 0.58)
    )
    lord_dignity = {
        "EXALTED": 0.95,
        "MOOLATRIKONA": 0.85,
        "OWN": 0.80,
        "DEBILITATED": 0.25,
    }.get(pmap[lord]["dignity"] or "", 0.55)
    sav_avg = sum(ak["sav"][(asc_sign + h - 2) % 12] for h in houses) / len(houses)
    sav_norm = clip((sav_avg - 20.0) / 16.0)
    house_structure = clip(0.45 * lord_good_h + 0.35 * lord_dignity + 0.20 * sav_norm)

    karaka_scores = [
        0.75 if int(pmap[kid]["house_whole"]) in (1, 4, 5, 7, 9, 10, 11) else 0.45
        for kid in karakas
    ]
    karaka_conn = sum(karaka_scores) / len(karaka_scores)

    # Domain-relevant yoga bonus (exact canonical ID allowlist + explicit formed is True).
    # Limitation: only canonical yoga IDs explicitly mapped to each domain are accepted; aliases
    # or unmapped yogas are excluded conservatively rather than matched by substring.
    _pairs = [(p1, p2) for p1 in GRAHAS_7 for p2 in GRAHAS_7 if p1 != p2]
    yoga_domain_allowlist: dict[str, frozenset[str]] = {
        "career": frozenset(
            {"AMALA", "MAHAPURUSHA_ME", "MAHAPURUSHA_JU", "MAHAPURUSHA_MA", "MAHAPURUSHA_SA"}
            | {f"RAJA_{p1}_{p2}" for p1, p2 in _pairs}
        ),
        "wealth": frozenset(
            {"LAKSHMI", "VASUMATI", "ADHI", "CHANDRA_MANGALA"}
            | {f"DHANA_{p1}_{p2}" for p1, p2 in _pairs}
        ),
        "relationships": frozenset(
            {"MAHAPURUSHA_VE"} | {f"PARIVARTANA_{p1}_{p2}" for p1, p2 in _pairs}
        ),
        "education": frozenset({"BUDHADITYA", "SARASWATI", "MAHAPURUSHA_ME"}),
        "health": frozenset({f"VIPARITA_{p}" for p in GRAHAS_7}),
    }
    allowed_ids = yoga_domain_allowlist.get(domain_key, frozenset())
    relevant_yogas = 0
    matched_yoga_ids: list[str] = []
    for y in yogas:
        if y.get("formed") is not True:
            continue
        yid = str(y.get("id") or "").strip().upper()
        if yid in allowed_ids:
            relevant_yogas += 1
            matched_yoga_ids.append(yid)
    yoga_bonus = clip(0.35 + 0.15 * min(4, relevant_yogas))
    jaimini_conn = 0.65 if fn[lord]["role"] in ("YOGAKARAKA", "BENEFIC") else 0.48
    promise = round(
        clip(0.45 * house_structure + 0.20 * karaka_conn + 0.20 * yoga_bonus + 0.15 * jaimini_conn),
        3,
    )

    # 2. Delivery Capacity C_d (no double-counted Drik, no auto retrograde penalty)
    relevant_planets = list(dict.fromkeys([lord, *karakas]))
    cap_vals = [
        _graha_capacity(pid, pmap[pid], sb, combust_map, nb_map, varga_div, asc_lon)
        for pid in relevant_planets
    ]
    capacity = round(sum(cap_vals) / len(cap_vals), 3)

    # 3. Affliction Load A_d grouped by evidence_family_id to avoid double counting
    afflictions: list[dict[str, Any]] = []
    if kartari_map[primary_h]["papakartari"]:
        afflictions.append(
            {
                "family": f"KARTARI_H{primary_h}",
                "severity": float(kartari_map[primary_h]["papa_severity"]),
                "reason": f"Paap-Kartari around house {primary_h}",
            }
        )
    for pid in relevant_planets:
        c_sev = float(combust_map[pid]["severity"])
        if c_sev > 0.15:
            afflictions.append(
                {
                    "family": f"COMBUST_{pid}",
                    "severity": round(c_sev * 0.65, 3),
                    "reason": f"{pid} combustion severity {c_sev}",
                }
            )
        if nb_map[pid]["is_debilitated"]:
            deb_sev = 0.28 if nb_map[pid]["has_neecha_bhanga"] else 0.55
            afflictions.append(
                {
                    "family": f"DEBILITY_{pid}",
                    "severity": deb_sev,
                    "reason": f"{pid} debilitated (NB={nb_map[pid]['has_neecha_bhanga']})",
                }
            )
        if pid in sens["gandanta"] or pid in sens["mrityu_bhaga"]:
            afflictions.append(
                {
                    "family": f"SENSITIVE_{pid}",
                    "severity": 0.35,
                    "reason": f"{pid} in Gandanta/Mrityu Bhaga",
                }
            )

    by_family: dict[str, float] = {}
    for item in afflictions:
        fam = str(item["family"])
        by_family[fam] = max(by_family.get(fam, 0.0), float(item["severity"]))

    affliction_load = (
        round(1.0 - math.prod(1.0 - s for s in by_family.values()), 3) if by_family else 0.0
    )
    natal_index = round(
        100.0 * (0.45 * promise + 0.35 * capacity + 0.20 * (1.0 - affliction_load)), 1
    )

    return {
        "primary_lord": lord,
        "relevant_planets": relevant_planets,
        "natal_promise_score": promise,
        "delivery_capacity_score": capacity,
        "affliction_load": affliction_load,
        "afflictions": afflictions,
        "natal_index": natal_index,
        "sav_avg": round(sav_avg, 1),
        "matched_yoga_ids": matched_yoga_ids,
        "yoga_relevance_model": "EXACT_DOMAIN_TOKEN_ALLOWLIST_V1",
    }


def compute_tri_dasha_activation(
    *,
    lord: str,
    primary_h: int,
    asc_sign: int,
    vim_lords: list[str],
    active_yogini_lord: str,
    active_chara_sign: int,
    relevant_planets: list[str],
    fn: dict[str, dict[str, Any]] | None = None,
    combust_map: dict[str, dict[str, Any]] | None = None,
    nb_map: dict[str, dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Hierarchical Tri-Dasha activation with explicit availability and polarity.

    Renormalizes weights over available dasha systems (never treats an out-of-range
    Yogini/Chara cycle as an unrelated planet with score 0.25) and separates pure
    relevance from functional support vs caution vs cancellation.
    """

    def _lord_rel(p: str) -> float:
        if not p:
            return 0.0
        if p == lord:
            return 1.0
        if p in relevant_planets:
            return 0.75
        return 0.25

    def _lord_polarity(p: str) -> tuple[float, float, float, float, str]:
        """Return (support, malefic_or_combust_caution, debility_caution, debility_cancellation, source).

        Neecha Bhanga cancels ONLY its own debility caution on the debilitated planet itself —
        never combustion or unrelated malefic lordship.
        """
        if not p or fn is None:
            return (0.5, 0.2, 0.0, 0.0, "DEFAULT_NO_FN")
        role = str((fn.get(p) or {}).get("role", "NEUTRAL")).upper()
        if role in ("YOGAKARAKA", "BENEFIC"):
            sup, base_cau = 0.85, 0.10
        elif role == "MALEFIC":
            sup, base_cau = 0.20, 0.75
        else:
            sup, base_cau = 0.50, 0.30
        deb_cau = 0.0
        deb_can = 0.0
        cancel_src = "NONE"
        if combust_map and float((combust_map.get(p) or {}).get("severity", 0.0)) > 0.35:
            base_cau = clip(base_cau + 0.20)
            sup = clip(sup - 0.15)
        if nb_map and (nb_map.get(p) or {}).get("is_debilitated"):
            if (nb_map.get(p) or {}).get("has_neecha_bhanga"):
                deb_cau = 0.25
                deb_can = 0.55
                cancel_src = f"NEECHA_BHANGA_{p}"
            else:
                deb_cau = 0.25
                sup = clip(sup - 0.20)
        return (round(sup, 3), round(base_cau, 3), round(deb_cau, 3), round(deb_can, 3), cancel_src)

    md_p = vim_lords[0] if len(vim_lords) > 0 else ""
    ad_p = vim_lords[1] if len(vim_lords) > 1 else ""
    pd_p = vim_lords[2] if len(vim_lords) > 2 else ""

    md = _lord_rel(md_p) if md_p else 0.25
    ad = _lord_rel(ad_p) if ad_p else 0.25
    pd = _lord_rel(pd_p) if pd_p else 0.25
    vim_score = round(0.50 * md + 0.30 * ad + 0.20 * pd, 3)

    yog_available = bool(active_yogini_lord)
    yog_score = round(_lord_rel(active_yogini_lord), 3) if yog_available else None

    target_sign = (asc_sign + primary_h - 2) % 12 + 1
    chara_available = active_chara_sign > 0
    if not chara_available:
        chara_score: float | None = None
    elif active_chara_sign == target_sign:
        chara_score = 1.0
    elif active_chara_sign in rashi_drishti(target_sign):
        chara_score = 0.75
    else:
        chara_score = 0.25

    w_sum = 0.70
    acc = 0.70 * vim_score
    avail_scores: list[float] = [vim_score]
    if yog_score is not None:
        w_sum += 0.15
        acc += 0.15 * yog_score
        avail_scores.append(yog_score)
    if chara_score is not None:
        w_sum += 0.15
        acc += 0.15 * chara_score
        avail_scores.append(chara_score)
    weighted = round(acc / w_sum, 3)

    # Polarity design (explicit):
    # - Vimshottari (MD 0.50, AD 0.30, PD 0.20) carries weight 0.85 when Yogini is available, else 1.00.
    # - Yogini lord carries weight 0.15 when available (in-range recurring cycle).
    # - Chara sign does NOT contribute to planet functional polarity (sign-based rashi activation only).
    md_sup, md_bc, md_dc, md_can, md_src = _lord_polarity(md_p)
    ad_sup, ad_bc, ad_dc, ad_can, ad_src = _lord_polarity(ad_p)
    pd_sup, pd_bc, pd_dc, pd_can, pd_src = _lord_polarity(pd_p)
    vim_sup = 0.50 * md_sup + 0.30 * ad_sup + 0.20 * pd_sup
    vim_cau_base = 0.50 * md_bc + 0.30 * ad_bc + 0.20 * pd_bc
    vim_cau_deb_eff = (
        0.50 * md_dc * (1.0 - 0.50 * md_can)
        + 0.30 * ad_dc * (1.0 - 0.50 * ad_can)
        + 0.20 * pd_dc * (1.0 - 0.50 * pd_can)
    )
    vim_cau_raw = clip(vim_cau_base + 0.50 * md_dc + 0.30 * ad_dc + 0.20 * pd_dc)
    vim_cau_eff = clip(vim_cau_base + vim_cau_deb_eff)
    cancel_sources = [s for s in (md_src, ad_src, pd_src) if s.startswith("NEECHA_BHANGA_")]
    cancellation_evidence = round(clip(max(md_can, ad_can, pd_can)), 3)

    if yog_available:
        yg_sup, yg_bc, yg_dc, yg_can, yg_src = _lord_polarity(active_yogini_lord)
        yg_cau_raw = clip(yg_bc + yg_dc)
        yg_cau_eff = clip(yg_bc + yg_dc * (1.0 - 0.50 * yg_can))
        support_evidence = round(clip(0.85 * vim_sup + 0.15 * yg_sup), 3)
        caution_evidence = round(clip(0.85 * vim_cau_raw + 0.15 * yg_cau_raw), 3)
        effective_caution = clip(0.85 * vim_cau_eff + 0.15 * yg_cau_eff)
        if yg_src.startswith("NEECHA_BHANGA_"):
            cancel_sources.append(yg_src)
        cancellation_evidence = round(clip(max(cancellation_evidence, yg_can)), 3)
        yog_pol: dict[str, Any] | None = {
            "lord": active_yogini_lord,
            "weight": 0.15,
            "support": yg_sup,
            "caution": yg_cau_raw,
        }
    else:
        support_evidence = round(clip(vim_sup), 3)
        caution_evidence = round(clip(vim_cau_raw), 3)
        effective_caution = vim_cau_eff
        yog_pol = None

    net_polarity = round(support_evidence - effective_caution, 3)
    polarity_label = (
        "SUPPORTIVE" if net_polarity >= 0.20 else ("CAUTIOUS" if net_polarity <= -0.15 else "MIXED")
    )

    supportive_count = sum(1 for s in avail_scores if s >= 0.60)
    conv = "HIGH" if supportive_count >= 2 else ("MODERATE" if supportive_count == 1 else "LOW")
    return {
        "vimshottari": vim_score,
        "yogini": yog_score,
        "chara": chara_score,
        "yogini_available": yog_available,
        "chara_available": chara_available,
        "weighted_activation": weighted,
        "convergence": conv,
        "support_evidence": support_evidence,
        "caution_evidence": caution_evidence,
        "effective_caution": round(effective_caution, 3),
        "cancellation_evidence": cancellation_evidence,
        "net_polarity": net_polarity,
        "polarity": polarity_label,
        "polarity_breakdown": {
            "vimshottari_weight": 0.85 if yog_available else 1.0,
            "vimshottari_support": round(vim_sup, 3),
            "vimshottari_caution": round(vim_cau_raw, 3),
            "yogini_polarity": yog_pol,
            "chara_contributes_to_polarity": False,
            "cancellation_sources": cancel_sources,
            "cancellation_scope": "DEBILITY_ONLY_ON_SAME_PLANET",
        },
    }


def compute_transit_activation(
    *,
    houses: tuple[int, ...],
    transit_quality: dict[str, Any],
    cb_good: bool,
) -> dict[str, Any]:
    """Geometric-mean Double Transit + normalized BAV/SAV + Kakshya + Vedha factor."""

    def _contact(pid: str) -> float:
        tq = transit_quality[pid]
        h_from_lagna = int(tq["house_from_lagna"])
        best = max((parashari_aspect_strength(pid, h_from_lagna, th) for th in houses), default=0.0)
        if h_from_lagna in houses:
            best = max(best, 1.0)
        return best

    ju_c = _contact("JU")
    sa_c = _contact("SA")
    dt = round(math.sqrt(ju_c * sa_c), 3)

    ju_bav_s = clip((float(transit_quality["JU"]["bav_bindus"]) - 3.0) / 4.0)
    sa_bav_s = clip((float(transit_quality["SA"]["bav_bindus"]) - 3.0) / 4.0)
    sav_s = clip((float(transit_quality["JU"]["sav_bindus"]) - 20.0) / 16.0)
    av = round((ju_bav_s + sa_bav_s + sav_s) / 3.0, 3)

    kk = 1.0 if transit_quality["JU"].get("kakshya", {}).get("favorable") else 0.4
    cb = 1.0 if cb_good else 0.4
    gd = round(0.65 * dt + 0.20 * av + 0.10 * kk + 0.05 * cb, 3)

    ju_blocked = 1.0 if transit_quality["JU"].get("vedha_obstructed") else 0.0
    vd = round(1.0 - 0.25 * ju_blocked, 3)

    return {
        "double_transit": dt,
        "ju_contact": ju_c,
        "sa_contact": sa_c,
        "av_support": av,
        "gd": gd,
        "vedha_factor": vd,
    }


def extract_normalized_facts(
    *,
    k_planets: list[dict[str, Any]],
    asc_lon: float,
    asc_sign: int,
    sb: dict[str, dict[str, Any]],
    fn: dict[str, dict[str, Any]],
    ak: dict[str, Any],
    combust_map: dict[str, dict[str, Any]],
    kartari_map: dict[int, dict[str, Any]],
    nb_map: dict[str, dict[str, Any]],
    gk_status: dict[str, Any],
    nodes: dict[str, dict[str, Any]],
    dev_ch: dict[str, Any],
    gender: str,
) -> dict[str, Any]:
    """Build normalized Phase 2 fact dictionary across house.*, graha.*, kartari.*, neecha_bhanga.*, etc."""
    pmap = {p["id"]: p for p in k_planets}
    lords_by_house = {h: SIGN_LORD[(asc_sign + h - 2) % 12] for h in range(1, 13)}
    mo_sign = int(pmap["MO"]["sign"])
    non_lum = ("MA", "ME", "JU", "VE", "SA")
    h2_mo = any(whole_sign_house(int(pmap[p]["sign"]), mo_sign) == 2 for p in non_lum)
    h12_mo = any(whole_sign_house(int(pmap[p]["sign"]), mo_sign) == 12 for p in non_lum)
    co_mo = any(int(pmap[p]["sign"]) == mo_sign for p in non_lum)
    durudhara = h2_mo and h12_mo
    sunapha = h2_mo and not h12_mo
    anapha = h12_mo and not h2_mo
    kemadruma = not h2_mo and not h12_mo and not co_mo
    mo_kendra_lagna = int(pmap["MO"]["house_whole"]) in (1, 4, 7, 10)
    ju_mo_kendra = whole_sign_house(int(pmap["JU"]["sign"]), mo_sign) in (1, 4, 7, 10)
    kemadruma_cancelled = kemadruma and (mo_kendra_lagna or ju_mo_kendra)

    facts: dict[str, Any] = {
        "confidence.birth_time": 0.95,
        "confidence.d60": 0.85,
        "yoga.gajakesari.formed": gk_status["formed"],
        "yoga.gajakesari.qualified": gk_status["qualified"],
        "yoga.gajakesari.strength": gk_status["strength"],
        "yoga.sunapha": sunapha,
        "yoga.anapha": anapha,
        "yoga.durudhara": durudhara,
        "yoga.kemadruma": kemadruma,
        "yoga.kemadruma.cancelled": kemadruma_cancelled,
    }

    avastha_map = compute_avasthas(k_planets)
    bhava_bala_map = compute_bhava_bala(asc_sign, lords_by_house, sb, ak["sav"])
    yuddha_map = compute_graha_yuddha(k_planets)
    disp_map = compute_dispositor_graph(k_planets)
    badhaka = compute_badhakesh(asc_sign, k_planets)
    pariv = detect_parivartana(asc_sign, k_planets)

    for h in range(1, 13):
        lord = lords_by_house[h]
        lp = pmap[lord]
        facts[f"house.{h}.lord"] = lord
        facts[f"house.{h}.sav"] = int(ak["sav"][(asc_sign + h - 2) % 12])
        facts[f"bhava.{h}.bala_score"] = bhava_bala_map[h]["score"]
        facts[f"bhava.{h}.bala_tier"] = bhava_bala_map[h]["tier"]
        facts[f"house.{h}.rashi_occupants"] = [
            p["id"] for p in k_planets if int(p["house_whole"]) == h
        ]
        facts[f"house.{h}.chalit_occupants"] = [
            p["id"] for p in k_planets if int(p["house_chalit"]) == h
        ]
        facts[f"lord_in_house.{h}.rashi"] = int(lp["house_whole"])
        facts[f"lord_in_house.{h}.chalit"] = int(lp["house_chalit"])
        facts[f"lord_in_house.{h}.dignity"] = lp["dignity"] or "NEUTRAL"
        facts[f"kartari.house.{h}.papa.formed"] = kartari_map[h]["papakartari"]
        facts[f"kartari.house.{h}.papa.severity"] = kartari_map[h]["papa_severity"]
        facts[f"kartari.house.{h}.shubha.formed"] = kartari_map[h]["shubhakartari"]

    for pid in GRAHAS_7:
        p = pmap[pid]
        pk = pid.lower()
        ratio = round(float(sb[pid]["rupas"]) / float(sb[pid]["required_rupas"]), 3)
        facts[f"graha.{pk}.dignity"] = p["dignity"] or "NEUTRAL"
        facts[f"graha.{pk}.house_whole"] = int(p["house_whole"])
        facts[f"graha.{pk}.nakshatra"] = int(p["nakshatra"])
        facts[f"graha.{pk}.baladi"] = avastha_map[pid]["baladi"]
        facts[f"graha.{pk}.jagradadi"] = avastha_map[pid]["jagradadi"]
        facts[f"graha.{pk}.deeptadi"] = avastha_map[pid]["deeptadi"]
        facts[f"graha.{pk}.in_graha_yuddha"] = yuddha_map[pid]["in_war"]
        facts[f"graha.{pk}.yuddha_result"] = yuddha_map[pid]["result"]
        facts[f"graha.{pk}.dispositor_house"] = disp_map[pid]["dispositor_house"]
        facts[f"graha.{pk}.dispositor_dignity"] = disp_map[pid]["dispositor_dignity"]
        facts[f"graha.{pk}.dispositor_cycle"] = disp_map[pid]["dispositor_cycle"]
        facts[f"graha.{pk}.nakshatra_lord"] = disp_map[pid]["nakshatra_lord"]
        facts[f"graha.{pk}.nakshatra_lord_house"] = disp_map[pid]["nakshatra_lord_house"]
        facts[f"graha.{pk}.motion.state"] = "RETROGRADE" if p["retrograde"] else "DIRECT"
        facts[f"graha.{pk}.chesta_bala"] = float(sb[pid]["cheshta"])
        facts[f"graha.{pk}.shadbala.ratio"] = ratio
        facts[f"graha.{pk}.functional_nature"] = fn[pid]["role"]
        facts[f"graha.{pk}.combust.state"] = combust_map[pid]["state"]
        facts[f"graha.{pk}.combust.is_combust"] = combust_map[pid]["is_combust"]
        facts[f"graha.{pk}.combust.severity_class"] = combust_map[pid]["severity_class"]
        facts[f"graha.{pk}.combust.severity"] = combust_map[pid]["severity"]
        facts[f"graha.{pk}.combust.separation_deg"] = combust_map[pid]["separation_deg"]
        facts[f"neecha_bhanga.{pk}.formed"] = nb_map[pid]["has_neecha_bhanga"]
        facts[f"neecha_bhanga.{pk}.raja_yoga"] = nb_map[pid]["has_neecha_bhanga_raja_yoga"]

        for div in (9, 10, 24, 30):
            vl = varga_sign(asc_lon, div)
            vh = whole_sign_house(varga_sign(float(p["longitude"]), div), vl)
            facts[f"varga_strength.d{div}.graha.{pk}"] = (
                0.82 if vh in (1, 4, 5, 7, 9, 10, 11) else 0.44
            )

    for nid in ("RA", "KE"):
        nk = nid.lower()
        facts[f"graha.{nk}.dispositor_strength"] = nodes[nid]["dispositor_strength"]
        facts[f"graha.{nk}.bhava_rashi"] = nodes[nid]["bhava_rashi"]
        facts[f"graha.{nk}.bhava_chalit"] = nodes[nid]["bhava_chalit"]

    ll_sign = int(pmap[lords_by_house[1]]["sign"])
    ra_from_ll = ((int(pmap["RA"]["sign"]) - ll_sign) % 12) + 1
    facts["dasha.ashtottari.applicable"] = ra_from_ll in (1, 4, 5, 7, 9, 10)

    # Indu Lagna (classical Kalas: SU=30, MO=16, MA=6, ME=8, JU=10, VE=12, SA=1)
    _kalas = {"SU": 30, "MO": 16, "MA": 6, "ME": 8, "JU": 10, "VE": 12, "SA": 1}
    l9_asc = SIGN_LORD[(asc_sign + 8 - 1) % 12]
    mo_sign = int(pmap["MO"]["sign"])
    l9_mo = SIGN_LORD[(mo_sign + 8 - 1) % 12]
    rem = (_kalas[l9_asc] + _kalas[l9_mo]) % 12 or 12
    indu_sign = ((mo_sign + rem - 2) % 12) + 1
    facts["lagna.indu_house"] = whole_sign_house(indu_sign, asc_sign)

    # Aprakasha Upagrahas (Dhooma & Upaketu) from Sun longitude
    su_lon = float(pmap["SU"]["longitude"])
    dhooma_sign = int(((su_lon + 133.3333) % 360.0) // 30.0) + 1
    upaketu_sign = (
        int((((360.0 - ((su_lon + 133.3333) % 360.0) + 180.0) % 360.0) + 16.6667) // 30.0) + 1
    )
    facts["upagraha.dhooma.house"] = whole_sign_house(dhooma_sign, asc_sign)
    facts["upagraha.upaketu.house"] = whole_sign_house(upaketu_sign, asc_sign)
    facts["graha.mo.paksha"] = moon_paksha(su_lon, float(pmap["MO"]["longitude"]))
    facts["lagna.badhaka_lord"] = badhaka["lord"]
    facts["lagna.badhaka_lord_house"] = badhaka["house"]
    facts["yoga.parivartana.maha"] = pariv["maha"]
    facts["yoga.parivartana.khala"] = pariv["khala"]
    facts["yoga.parivartana.dainya"] = pariv["dainya"]
    facts["graha.mo.nakshatra_pada"] = (
        int((float(pmap["MO"]["longitude"]) % (360.0 / 27.0)) // (360.0 / 108.0)) + 1
    )

    facts["karaka.7th.natural.primary"] = (
        "VE" if gender == "M" else ("JU" if gender == "F" else "VE/JU")
    )
    if "ishta_devata" in dev_ch:
        facts["jaimini.ishta_devata"] = dev_ch["ishta_devata"]["lord"]
    return facts
