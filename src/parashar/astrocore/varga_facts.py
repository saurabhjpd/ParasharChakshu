"""Divisional chart confirmation facts for D9, D10, D24, D7, and D30 (Release 2.3)."""

from __future__ import annotations

from typing import Any

from parashar.astrocore.evidence import NATURAL_BENEFICS
from parashar.astrocore.varga_concordance import VARGA_CONCORDANCE_MAP
from parashar.astrocore.vargas import varga_sign, whole_sign_house
from parashar.contracts.panchang import SIGN_LORD

_GOOD_HOUSES = frozenset({1, 4, 5, 7, 9, 10, 11})


def _varga_house(lon: float, asc_lon: float, div: int) -> int:
    vl = varga_sign(asc_lon, div)
    vs = varga_sign(lon, div)
    return whole_sign_house(vs, vl)


def _varga_lord_strong(
    house_num: int,
    asc_lon: float,
    pmap: dict[str, dict[str, Any]],
    eff_scores: dict[str, float],
    div: int,
) -> bool:
    vl = varga_sign(asc_lon, div)
    h_sign = (vl + house_num - 2) % 12 + 1
    lord = SIGN_LORD[h_sign - 1]
    lh = _varga_house(float(pmap[lord]["longitude"]), asc_lon, div)
    return lh in _GOOD_HOUSES and eff_scores.get(lord, 55.0) >= 58.0


def extract_varga_facts(
    *,
    planets: list[dict[str, Any]],
    asc_lon: float,
    asc_sign: int,
    eff_scores: dict[str, float],
    yogas: list[dict[str, Any]],
    amk_pid: str,
    gender: str,
) -> dict[str, Any]:
    """Compute 16 subject-specific divisional confirmation facts across D9, D10, D24, D7, D30."""
    pmap = {p["id"]: p for p in planets}
    d1_7l = SIGN_LORD[(asc_sign + 5) % 12]
    d1_10l = SIGN_LORD[(asc_sign + 8) % 12]
    d1_5l = SIGN_LORD[(asc_sign + 3) % 12]

    # D9: Navamsha (Relationships & Dharma)
    d9_h7_ok = _varga_house(
        float(pmap[d1_7l]["longitude"]), asc_lon, 9
    ) in _GOOD_HOUSES and _varga_lord_strong(7, asc_lon, pmap, eff_scores, 9)
    yoga_pids = {pid for y in yogas for pid in y.get("planets", []) if pid in pmap}
    d9_yoga_ok = any(
        _varga_house(float(pmap[pid]["longitude"]), asc_lon, 9) in _GOOD_HOUSES
        and eff_scores.get(pid, 50.0) >= 62.0
        for pid in yoga_pids
    )
    d9_vargottama_ben = any(
        bool(p["vargottama"])
        and p["id"] in NATURAL_BENEFICS
        and eff_scores.get(p["id"], 50.0) >= 58.0
        for p in planets
    )
    spouse_karaka = "VE" if gender == "M" else ("JU" if gender == "F" else "VE")
    d9_karaka_ok = (
        _varga_house(float(pmap[spouse_karaka]["longitude"]), asc_lon, 9) in _GOOD_HOUSES
        and eff_scores.get(spouse_karaka, 50.0) >= 58.0
    )

    # D10: Dashamsha (Career & Authority)
    d10_10l_ok = _varga_house(float(pmap[d1_10l]["longitude"]), asc_lon, 10) in _GOOD_HOUSES
    d10_lagna_ok = _varga_lord_strong(1, asc_lon, pmap, eff_scores, 10)
    amk_d10_h = _varga_house(float(pmap[amk_pid]["longitude"]), asc_lon, 10)
    d10_amk_ok = amk_d10_h in (1, 5, 9, 10, 11)
    d10_concordance = d10_10l_ok and d10_lagna_ok and eff_scores.get(d1_10l, 50.0) >= 60.0

    # D24: Chaturvimshamsha (Learning & Education)
    d24_lagna_ok = _varga_lord_strong(1, asc_lon, pmap, eff_scores, 24)
    me_d24_s = varga_sign(float(pmap["ME"]["longitude"]), 24)
    ju_d24_s = varga_sign(float(pmap["JU"]["longitude"]), 24)
    d24_me_ju = me_d24_s == ju_d24_s or whole_sign_house(me_d24_s, ju_d24_s) in (1, 5, 7, 9)
    d24_study_ok = _varga_house(float(pmap["JU"]["longitude"]), asc_lon, 24) in (
        1,
        4,
        5,
        9,
    ) or _varga_house(float(pmap["ME"]["longitude"]), asc_lon, 24) in (1, 4, 5, 9)

    # D7: Saptamsha (Family & Nurturing — strictly non-fertility)
    d7_h5_ok = _varga_house(float(pmap[d1_5l]["longitude"]), asc_lon, 7) in _GOOD_HOUSES
    d7_bal_ok = _varga_lord_strong(1, asc_lon, pmap, eff_scores, 7) and d7_h5_ok

    # D30: Trishamsa (Resilience & Challenges — strictly non-medical)
    d30_lagna_ok = _varga_lord_strong(1, asc_lon, pmap, eff_scores, 30)
    d30_diff = _varga_house(float(pmap["SA"]["longitude"]), asc_lon, 30) in (
        6,
        8,
        12,
    ) or _varga_house(float(pmap["MA"]["longitude"]), asc_lon, 30) in (6, 8, 12)
    d30_mixed = d30_diff and eff_scores.get(SIGN_LORD[asc_sign - 1], 50.0) >= 60.0

    # Supplementary context only. Apply the existing lord-strength heuristic
    # to the mapped house, without inferring an event or changing a score.
    supplementary = {}
    for code, (key, tier, _) in VARGA_CONCORDANCE_MAP.items():
        if tier and code not in {"D7", "D9", "D10", "D24", "D30"}:
            div = int(code[1:])
            house = int(tier.split(".")[1])
            lord = SIGN_LORD[(varga_sign(asc_lon, div) + house - 2) % 12]
            if lord in eff_scores and lord in pmap:
                supplementary[key] = _varga_lord_strong(house, asc_lon, pmap, eff_scores, div)
    return {
        **supplementary,
        "varga.d9.h7_lord_strong": d9_h7_ok,
        "varga.d9.yoga_planet_strong": d9_yoga_ok,
        "varga.d9.vargottama_benefic": d9_vargottama_ben,
        "varga.d9.karaka_strong": d9_karaka_ok,
        "varga.d10.h10_lord_strong": d10_10l_ok,
        "varga.d10.lagna_lord_strong": d10_lagna_ok,
        "varga.d10.amk_connected": d10_amk_ok,
        "varga.d10.d1_d10_concordance": d10_concordance,
        "varga.d24.lagna_lord_strong": d24_lagna_ok,
        "varga.d24.me_ju_connected": d24_me_ju,
        "varga.d24.study_houses_strong": d24_study_ok,
        "varga.d7.h5_lord_strong": d7_h5_ok,
        "varga.d7.support_balanced": d7_bal_ok,
        "varga.d30.difficulty_confirmed": d30_diff,
        "varga.d30.lagna_lord_support": d30_lagna_ok,
        "varga.d30.strength_vs_affliction": d30_mixed,
    }
