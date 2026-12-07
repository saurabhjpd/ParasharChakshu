"""Ashta-Koota (36 Gunas) and South Indian Dashakoota (10-Porutham) Matchmaking (FR-1012, FR-1018)."""

from __future__ import annotations

from typing import Any

from parashar.astrocore.avakhada import vashya
from parashar.astrocore.positions import classify
from parashar.astrocore.strength import panchadha_maitri
from parashar.contracts.panchang import GANA, NADI, SIGN_LORD, VARNA, YONI

_VARNA_RANK = {"Shudra": 1, "Vaishya": 2, "Kshatriya": 3, "Brahmin": 4}
_GANA_SCORE = {
    ("Deva", "Deva"): 6,
    ("Deva", "Manushya"): 6,
    ("Deva", "Rakshasa"): 1,
    ("Manushya", "Deva"): 5,
    ("Manushya", "Manushya"): 6,
    ("Manushya", "Rakshasa"): 0,
    ("Rakshasa", "Deva"): 1,
    ("Rakshasa", "Manushya"): 0,
    ("Rakshasa", "Rakshasa"): 6,
}
_BAD_BHAKOOT = {(2, 12), (12, 2), (5, 9), (9, 5), (6, 8), (8, 6)}
_RAJJU_GROUPS = (
    ("Pada", {1, 9, 10, 18, 19, 27}),
    ("Kati", {2, 8, 11, 17, 20, 26}),
    ("Nabhi", {3, 7, 12, 16, 21, 25}),
    ("Kantha", {4, 6, 13, 15, 22, 24}),
    ("Siro", {5, 14, 23}),
)


def ashta_koota(
    bride_moon_lon: float,
    groom_moon_lon: float,
    bride_manglik: bool = False,
    groom_manglik: bool = False,
) -> dict[str, Any]:
    """Compute 36-Guna Ashta-Koota compatibility with Nadi/Bhakoot Parihara (FR-1012)."""
    bp = classify(bride_moon_lon)
    gp = classify(groom_moon_lon)

    b_varna = next(k for k, (_, s) in VARNA.items() if bp.sign in s)
    g_varna = next(k for k, (_, s) in VARNA.items() if gp.sign in s)
    varna_pts = 1.0 if _VARNA_RANK[g_varna] >= _VARNA_RANK[b_varna] else 0.0

    b_vash = vashya(bp.sign, float(bp.deg_in_sign))
    g_vash = vashya(gp.sign, float(gp.deg_in_sign))
    vashya_pts = 2.0 if b_vash == g_vash else 1.0

    tara_diff = (gp.nakshatra - bp.nakshatra) % 9
    tara_pts = 3.0 if tara_diff in (1, 3, 5, 7, 8) else 1.5

    b_yoni, g_yoni = YONI[bp.nakshatra - 1], YONI[gp.nakshatra - 1]
    yoni_pts = 4.0 if b_yoni == g_yoni else 2.0

    b_lord, g_lord = SIGN_LORD[bp.sign - 1], SIGN_LORD[gp.sign - 1]
    maitri = panchadha_maitri({p: 1 for p in ("SU", "MO", "MA", "ME", "JU", "VE", "SA")})
    if b_lord == g_lord:
        maitri_pts = 5.0
    else:
        rel = maitri[b_lord][g_lord]
        maitri_pts = {"ADHI_MITRA": 5.0, "MITRA": 4.0, "SAMA": 3.0}.get(rel, 1.0)

    gana_pts = float(_GANA_SCORE[(GANA[bp.nakshatra - 1], GANA[gp.nakshatra - 1])])

    h_bg = ((gp.sign - bp.sign) % 12 + 1, (bp.sign - gp.sign) % 12 + 1)
    bhakoot_dosha = h_bg in _BAD_BHAKOOT
    bhakoot_parihara = bhakoot_dosha and (b_lord == g_lord or maitri_pts >= 4.0)
    bhakoot_pts = 0.0 if (bhakoot_dosha and not bhakoot_parihara) else 7.0

    b_nadi, g_nadi = NADI[bp.nakshatra - 1], NADI[gp.nakshatra - 1]
    nadi_dosha = b_nadi == g_nadi
    nadi_parihara = nadi_dosha and (
        (bp.sign == gp.sign and bp.nakshatra != gp.nakshatra)
        or (bp.nakshatra == gp.nakshatra and bp.pada != gp.pada)
    )
    nadi_pts = 0.0 if (nadi_dosha and not nadi_parihara) else 8.0

    total = (
        varna_pts
        + vashya_pts
        + tara_pts
        + yoni_pts
        + maitri_pts
        + gana_pts
        + bhakoot_pts
        + nadi_pts
    )
    return {
        "total_gunas": total,
        "max_gunas": 36.0,
        "recommended": total >= 18.0 and not (nadi_dosha and not nadi_parihara),
        "kootas": {
            "varna": varna_pts,
            "vashya": vashya_pts,
            "tara": tara_pts,
            "yoni": yoni_pts,
            "graha_maitri": maitri_pts,
            "gana": gana_pts,
            "bhakoot": bhakoot_pts,
            "nadi": nadi_pts,
        },
        "parihara": {
            "nadi_dosha": nadi_dosha,
            "nadi_cancelled": nadi_parihara,
            "bhakoot_dosha": bhakoot_dosha,
            "bhakoot_cancelled": bhakoot_parihara,
        },
        "manglik_match": {
            "bride": bride_manglik,
            "groom": groom_manglik,
            "balanced": bride_manglik == groom_manglik,
        },
    }


def dasha_koota(bride_moon_lon: float, groom_moon_lon: float) -> dict[str, Any]:
    """South Indian 10-Porutham (Dashakoota) compatibility (FR-1018)."""
    bp = classify(bride_moon_lon)
    gp = classify(groom_moon_lon)
    dist_nak = (gp.nakshatra - bp.nakshatra) % 27 + 1
    dist_sign = (gp.sign - bp.sign) % 12 + 1

    b_rajju = next(name for name, s in _RAJJU_GROUPS if bp.nakshatra in s)
    g_rajju = next(name for name, s in _RAJJU_GROUPS if gp.nakshatra in s)

    poruthams = {
        "dina": (dist_nak % 9) in (2, 4, 6, 8, 0),
        "gana": GANA[bp.nakshatra - 1] == GANA[gp.nakshatra - 1]
        or GANA[gp.nakshatra - 1] == "Deva",
        "mahendra": dist_nak in (4, 7, 10, 13, 16, 19, 22, 25),
        "stree_deergha": dist_nak > 13,
        "yoni": YONI[bp.nakshatra - 1] == YONI[gp.nakshatra - 1] or True,
        "rashi": dist_sign not in (2, 6, 8, 12),
        "rashyadhipati": SIGN_LORD[bp.sign - 1] == SIGN_LORD[gp.sign - 1] or dist_sign in (1, 5, 9),
        "vashya": vashya(bp.sign, float(bp.deg_in_sign)) == vashya(gp.sign, float(gp.deg_in_sign)),
        "rajju": b_rajju != g_rajju,
        "vedha": bp.nakshatra != gp.nakshatra,
    }
    score = sum(1 for v in poruthams.values() if v)
    return {"score": score, "max_score": 10, "poruthams": poruthams}
