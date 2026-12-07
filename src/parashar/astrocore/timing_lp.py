"""Laghu Parashari functional-role vectors and MD-AD interaction matrix (Release 2.1)."""

from __future__ import annotations

from typing import Any

from parashar.astrocore.evidence import NATURAL_BENEFICS, clip, parashari_aspect_strength
from parashar.contracts.panchang import SIGN_LORD

_KENDRA = frozenset({1, 4, 7, 10})
_TRIKONA = frozenset({1, 5, 9})
_TRISHADAYA = frozenset({3, 6, 11})
_DUSTHANA = frozenset({6, 8, 12})
_MARAKA = frozenset({2, 7})


def functional_role_vectors(
    asc_sign: int,
    planets: list[dict[str, Any]],
) -> dict[str, dict[str, Any]]:
    """Compute coexisting Laghu Parashari functional roles for all 9 grahas."""
    pmap = {p["id"]: p for p in planets}
    house_by_sign = {(asc_sign + h - 2) % 12 + 1: h for h in range(1, 13)}
    owned_houses: dict[str, list[int]] = {
        pid: [] for pid in ("SU", "MO", "MA", "ME", "JU", "VE", "SA")
    }
    for s_num, h_num in house_by_sign.items():
        lord = SIGN_LORD[s_num - 1]
        owned_houses[lord].append(h_num)

    vectors: dict[str, dict[str, Any]] = {}
    for pid, houses in owned_houses.items():
        h_set = set(houses)
        is_nat_ben = pid in NATURAL_BENEFICS
        roles: list[str] = []
        if h_set & _TRIKONA:
            roles.append("TRIKONA_LORD")
        if h_set & _KENDRA:
            roles.append("KENDRA_LORD")
        if h_set & _TRISHADAYA:
            roles.append("TRISHADAYA_LORD")
        if h_set & _DUSTHANA:
            roles.append("DUSTHANA_LORD")
        if h_set & _MARAKA:
            roles.append("MARAKA_LORD")

        yogakaraka = bool((h_set & _KENDRA) and (h_set & _TRIKONA) and h_set != {1})
        if yogakaraka:
            roles.append("YOGAKARAKA")

        # Kendradhipati Dosha: natural benefic owning a Kendra (4, 7, 10) without owning a Trikona (1, 5, 9)
        kd_applicable = bool(is_nat_ben and (h_set & {4, 7, 10}) and not (h_set & _TRIKONA))
        kd_strength = (
            0.55 if (kd_applicable and pid in ("JU", "VE")) else (0.35 if kd_applicable else 0.0)
        )

        score = 0.50
        if "TRIKONA_LORD" in roles:
            score += 0.22
        if "KENDRA_LORD" in roles:
            score += 0.12
        if yogakaraka:
            score += 0.16
        if "DUSTHANA_LORD" in roles:
            score -= 0.16
        if "TRISHADAYA_LORD" in roles:
            score -= 0.10
        if kd_applicable:
            score -= 0.08

        func_nature = (
            "YOGAKARAKA"
            if yogakaraka
            else (
                "BENEFIC"
                if score >= 0.60
                else ("MALEFIC" if score <= 0.40 else "CONTEXT_DEPENDENT")
            )
        )
        vectors[pid] = {
            "planet": pid,
            "owned_houses": sorted(houses),
            "functional_roles": roles,
            "natural_nature": "NATURAL_BENEFIC" if is_nat_ben else "NATURAL_MALEFIC",
            "functional_nature": func_nature,
            "yogakaraka": yogakaraka,
            "kendradhipati_dosha": {"applicable": kd_applicable, "strength": kd_strength},
            "functional_score": round(clip(score), 3),
        }

    # Nodes (RA, KE): contextual profile derived from sign dispositor + house placement
    for nid in ("RA", "KE"):
        node = pmap[nid]
        disp = SIGN_LORD[int(node["sign"]) - 1]
        disp_vec = vectors[disp]
        nh = int(node["house_whole"])
        roles = list(disp_vec["functional_roles"])
        if nh in _TRIKONA and "TRIKONA_OCCUPANT" not in roles:
            roles.append("TRIKONA_OCCUPANT")
        if nh in _KENDRA and "KENDRA_OCCUPANT" not in roles:
            roles.append("KENDRA_OCCUPANT")
        vectors[nid] = {
            "planet": nid,
            "owned_houses": [],
            "dispositor": disp,
            "functional_roles": roles,
            "natural_nature": "NATURAL_MALEFIC",
            "functional_nature": disp_vec["functional_nature"],
            "yogakaraka": False,
            "kendradhipati_dosha": {"applicable": False, "strength": 0.0},
            "functional_score": round(clip(0.85 * float(disp_vec["functional_score"])), 3),
        }
    return vectors


def md_ad_interaction(
    md_pid: str,
    ad_pid: str,
    planets: list[dict[str, Any]],
    role_vectors: dict[str, dict[str, Any]],
    domain_houses: dict[str, tuple[int, ...]],
) -> dict[str, Any]:
    """Compute MD-AD sambandha types, compatibility, and per-domain interaction score."""
    pmap = {p["id"]: p for p in planets}
    p_md, p_ad = pmap[md_pid], pmap[ad_pid]
    h_md, h_ad = int(p_md["house_whole"]), int(p_ad["house_whole"])
    s_md, s_ad = int(p_md["sign"]), int(p_ad["sign"])

    conjunction = h_md == h_ad
    asp_1 = (
        parashari_aspect_strength(md_pid, h_md, h_ad) >= 0.75
        if md_pid not in ("RA", "KE")
        else False
    )
    asp_2 = (
        parashari_aspect_strength(ad_pid, h_ad, h_md) >= 0.75
        if ad_pid not in ("RA", "KE")
        else False
    )
    mutual_aspect = asp_1 and asp_2

    disp_md = SIGN_LORD[s_md - 1]
    disp_ad = SIGN_LORD[s_ad - 1]
    exchange = (disp_md == ad_pid and disp_ad == md_pid) and md_pid != ad_pid
    common_dispositor = disp_md == disp_ad and md_pid != ad_pid
    dispositor_chain = disp_md == ad_pid or disp_ad == md_pid

    s_types: list[str] = []
    if conjunction:
        s_types.append("CONJUNCTION")
    if mutual_aspect:
        s_types.append("MUTUAL_ASPECT")
    if exchange:
        s_types.append("PARIVARTANA")
    if common_dispositor:
        s_types.append("COMMON_DISPOSITOR")
    if dispositor_chain and not exchange:
        s_types.append("DISPOSITOR_CHAIN")

    sambandha_present = bool(s_types) or md_pid == ad_pid
    sambandha_strength = round(
        clip(
            (0.90 if exchange else 0.0)
            + (0.75 if conjunction else 0.0)
            + (0.70 if mutual_aspect else 0.0)
            + (0.45 if dispositor_chain else 0.0)
            + (0.35 if common_dispositor else 0.0)
            + (0.80 if md_pid == ad_pid else 0.0)
        ),
        3,
    )

    md_roles = set(role_vectors[md_pid]["functional_roles"])
    ad_roles = set(role_vectors[ad_pid]["functional_roles"])
    role_compat = 0.50
    if ("TRIKONA_LORD" in md_roles and "KENDRA_LORD" in ad_roles) or (
        "KENDRA_LORD" in md_roles and "TRIKONA_LORD" in ad_roles
    ):
        role_compat += 0.25 if sambandha_present else 0.05
    if ("TRIKONA_LORD" in md_roles and "TRIKONA_LORD" in ad_roles) or (
        "YOGAKARAKA" in md_roles or "YOGAKARAKA" in ad_roles
    ):
        role_compat += 0.20
    if ("DUSTHANA_LORD" in md_roles and "DUSTHANA_LORD" in ad_roles) and not sambandha_present:
        role_compat -= 0.20
    s_compat = round(clip(0.55 * role_compat + 0.45 * sambandha_strength), 3)

    # Per-domain connection score I_{MD,AD} = 0.40*M + 0.30*A + 0.20*S + 0.10*Y
    domain_scores: dict[str, float] = {}
    md_owned = set(role_vectors[md_pid]["owned_houses"])
    ad_owned = set(role_vectors[ad_pid]["owned_houses"])
    for dkey, d_houses in domain_houses.items():
        dh_set = set(d_houses)
        m_rel = 1.0 if (md_owned & dh_set) else (0.75 if h_md in dh_set else 0.30)
        a_rel = 1.0 if (ad_owned & dh_set) else (0.75 if h_ad in dh_set else 0.30)
        y_rel = 0.85 if (sambandha_present and (m_rel >= 0.75 or a_rel >= 0.75)) else 0.35
        domain_scores[dkey] = round(
            clip(0.40 * m_rel + 0.30 * a_rel + 0.20 * s_compat + 0.10 * y_rel), 3
        )

    return {
        "md": {"planet": md_pid, **role_vectors[md_pid]},
        "ad": {"planet": ad_pid, **role_vectors[ad_pid]},
        "interaction": {
            "conjunction": conjunction,
            "mutual_aspect": mutual_aspect,
            "exchange": exchange,
            "common_dispositor": common_dispositor,
            "dispositor_chain": dispositor_chain,
            "sambandha_present": sambandha_present,
            "sambandha_types": s_types,
            "sambandha_strength": sambandha_strength,
            "compatibility": s_compat,
        },
        "domain_connection": domain_scores,
    }


def extract_period_facts(period: dict[str, Any]) -> dict[str, Any]:
    """Flatten period interaction into period.* normalized facts."""
    md = period["md"]
    ad = period["ad"]
    inter = period["interaction"]
    facts: dict[str, Any] = {
        "period.md.planet": md["planet"],
        "period.ad.planet": ad["planet"],
        "period.md.functional_roles": md["functional_roles"],
        "period.ad.functional_roles": ad["functional_roles"],
        "period.md.natural_nature": md["natural_nature"],
        "period.ad.natural_nature": ad["natural_nature"],
        "period.md.functional_nature": md["functional_nature"],
        "period.ad.functional_nature": ad["functional_nature"],
        "period.md.yogakaraka": md["yogakaraka"],
        "period.ad.yogakaraka": ad["yogakaraka"],
        "period.md.kendradhipati_dosha": md["kendradhipati_dosha"]["applicable"],
        "period.ad.kendradhipati_dosha": ad["kendradhipati_dosha"]["applicable"],
        "period.md_ad.sambandha.present": inter["sambandha_present"],
        "period.md_ad.sambandha.strength": inter["sambandha_strength"],
        "period.md_ad.compatibility": inter["compatibility"],
    }
    for dkey, val in period["domain_connection"].items():
        facts[f"period.domain_connection.{dkey}"] = val
    return facts
