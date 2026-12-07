"""Pure astronomical/astrological fact extraction for Vedic Patrika profile rules."""

from __future__ import annotations

from typing import Any

from parashar.astrocore.kundali import Kundali
from parashar.astrocore.vargas import varga_sign, whole_sign_house

SIGN_LORD: tuple[str, ...] = (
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

_SIGN_TATVA: tuple[str, ...] = (
    "fire",
    "earth",
    "air",
    "water",
    "fire",
    "earth",
    "air",
    "water",
    "fire",
    "earth",
    "air",
    "water",
)


def extract_patrika_facts(
    k: Kundali,
    eff_scores: dict[str, float],
    doshas: dict[str, Any],
    dev_ch: dict[str, Any],
    gender: str = "O",
) -> dict[str, int | str | bool]:
    """Extract deterministic Patrika profile facts from a Kundali (no prose)."""
    asc_sign = int(k.lagna["sign"])
    asc_lon = float(k.lagna["longitude"])
    pmap: dict[str, dict[str, Any]] = {p["id"]: p for p in k.planets}
    plons = {p["id"]: float(p["longitude"]) for p in k.planets}

    by_house: dict[int, list[str]] = {h: [] for h in range(1, 13)}
    for p in k.planets:
        by_house[int(p["house_whole"])].append(p["id"])

    def h_lord(h: int) -> str:
        return SIGN_LORD[(asc_sign + h - 2) % 12]

    lagnesh = h_lord(1)
    tatva = _SIGN_TATVA[asc_sign - 1]
    d3_lagna = varga_sign(asc_lon, 3)
    d9_lagna = varga_sign(asc_lon, 9)
    d12_lagna = varga_sign(asc_lon, 12)
    d24_lagna = varga_sign(asc_lon, 24)

    h1_planets = by_house[1]
    h2_planets = by_house[2]
    me = pmap["ME"]
    me_weak = bool(me["combust"]) or bool(me["retrograde"]) or me["dignity"] == "DEBILITATED"
    me_afflicted = me["dignity"] == "DEBILITATED" or (
        bool(me["combust"]) and not bool(me["retrograde"])
    )
    h2_malefic_count = sum(1 for p in ("SA", "RA", "KE", "MA") if p in h2_planets)

    voice_challenged = (me_afflicted and h2_malefic_count >= 1) or h2_malefic_count >= 2
    voice_eloquent = (not voice_challenged) and (
        "JU" in h2_planets or "VE" in h2_planets or eff_scores.get("ME", 50.0) >= 65.0
    )

    l4_score = eff_scores.get(h_lord(4), 50.0)
    mo_score = eff_scores.get("MO", 50.0)
    h4_malefics = any(p in by_house[4] for p in ("SA", "MA", "RA", "KE"))
    if (l4_score >= 68.0 and mo_score >= 62.0) and not h4_malefics:
        mother_support = "STRONG"
    elif h4_malefics or mo_score < 52.0 or l4_score < 52.0:
        mother_support = "CARE"
    else:
        mother_support = "BALANCED"

    l9_score = eff_scores.get(h_lord(9), 50.0)
    su_score = eff_scores.get("SU", 50.0)
    h9_malefics = any(p in by_house[9] for p in ("SA", "RA", "KE"))
    d12_su_house = whole_sign_house(varga_sign(plons["SU"], 12), d12_lagna)
    if (l9_score >= 68.0 and su_score >= 62.0) and not h9_malefics:
        father_support = "STRONG"
    elif h9_malefics or d12_su_house in (6, 8, 12) or l9_score < 52.0:
        father_support = "CARE"
    else:
        father_support = "BALANCED"

    l3_score = eff_scores.get(h_lord(3), 50.0)
    ma_score = eff_scores.get("MA", 50.0)
    h3_benefics = any(p in by_house[3] for p in ("JU", "VE", "ME", "MO"))
    h3_malefics = any(p in by_house[3] for p in ("SA", "RA", "KE"))
    if (l3_score >= 66.0 or h3_benefics) and not h3_malefics:
        younger_sib = "HARMONIOUS"
    elif h3_malefics or ma_score < 52.0 or l3_score < 52.0:
        younger_sib = "COMPETITIVE"
    else:
        younger_sib = "BALANCED"

    l11_score = eff_scores.get(h_lord(11), 50.0)
    elder_sib = (
        "SUPPORTIVE"
        if (l11_score >= 64.0 or "JU" in by_house[11] or "VE" in by_house[11])
        else "SELF_RELIANT"
    )

    ju_with_ke = pmap["JU"]["house_whole"] == pmap["KE"]["house_whole"]
    l5 = h_lord(5)
    d24_l5 = whole_sign_house(varga_sign(plons[l5], 24), d24_lagna)
    strongest_planet = max(
        ("SU", "MO", "MA", "ME", "JU", "VE", "SA"),
        key=lambda x: eff_scores.get(x, 0.0),
    )

    return {
        "patrika.tatva": tatva,
        "patrika.lagnesh": lagnesh,
        "patrika.lagna_group": "A"
        if asc_sign in (1, 5, 9, 11)
        else ("B" if asc_sign in (2, 4, 12) else "C"),
        "patrika.lagna_has_sa_ra": ("SA" in h1_planets or "RA" in h1_planets),
        "patrika.lagna_has_ju_ve": ("JU" in h1_planets or "VE" in h1_planets),
        "patrika.lagna_bright_aura": (
            tatva in ("fire", "air") and any(p in h1_planets for p in ("SU", "VE", "JU"))
        ),
        "patrika.lagna_serious_aura": ("SA" in h1_planets or "RA" in h1_planets or lagnesh == "SA"),
        "patrika.voice_challenged": voice_challenged,
        "patrika.voice_eloquent": voice_eloquent,
        "patrika.d3_lagna": d3_lagna,
        "patrika.mother_support": mother_support,
        "patrika.father_support": father_support,
        "patrika.parents_overall": "SUPPORTIVE" if (l4_score + l9_score) >= 126.0 else "ATTENTIVE",
        "patrika.younger_sib": younger_sib,
        "patrika.elder_sib": elder_sib,
        "patrika.h2_lord": h_lord(2),
        "patrika.h8_lord": h_lord(8),
        "patrika.childhood_restless": (
            "RA" in h1_planets or "KE" in h1_planets or int(pmap["MO"]["house_whole"]) in (6, 8, 12)
        ),
        "patrika.strongest_planet": strongest_planet,
        "patrika.study_distracted": (me_weak or ju_with_ke or "RA" in h1_planets),
        "patrika.stream_tech": (l5 in ("ME", "SA", "RA") or d24_l5 in (1, 5, 10, 11)),
        "patrika.moon_sensitive": mo_score < 62.0,
        "patrika.job_over_biz": eff_scores.get(h_lord(10), 50.0) >= eff_scores.get(h_lord(7), 50.0),
        "patrika.h4_strong": (l4_score >= 66.0 and eff_scores.get("VE", 50.0) >= 60.0),
        "patrika.distant_growth": (len(by_house[12]) > 0 or len(by_house[9]) >= 2),
        "patrika.d9_l7_house": whole_sign_house(varga_sign(plons[h_lord(7)], 9), d9_lagna),
        "patrika.manglik": bool(doshas.get("manglik", {}).get("present")),
        "patrika.children_strong": (eff_scores.get(l5, 50.0) + eff_scores.get("JU", 50.0)) >= 126.0,
        "patrika.gana": str(k.avakhada["gana"]["en"]),
        "patrika.paya": str(k.avakhada["paya"]["en"]),
        "patrika.ishta_planet": str(dev_ch["ishta_devata"]["lord"]),
        "patrika.gender": gender,
        "patrika.spouse_karaka": "VE" if gender == "M" else ("JU" if gender == "F" else "VE/JU"),
        "patrika.d30_lagna": varga_sign(asc_lon, 30),
    }
