"""Ashta-Koota (36 Gunas) and South Indian Dashakoota (10-Porutham) Matchmaking (FR-1012, FR-1018)."""

from __future__ import annotations

from typing import Any

from parashar.astrocore.avakhada import vashya
from parashar.astrocore.positions import classify
from parashar.astrocore.source2_tables import YONI_ANIMALS
from parashar.astrocore.strength import _NATURAL_ENEMIES, _NATURAL_FRIENDS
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
# Vashya groups as returned by avakhada.vashya(); order indexes _VASHYA_POINTS.
_VASHYA_GROUPS = ("Chatushpada", "Manava", "Jalachara", "Vanachara", "Keeta")
# Vashya points [bride group][groom group], the saravali.de table (same as PyJHora
# compatibility.VasiyaArray, indexed [girl][boy]). Sources disagree on the off-diagonal cells
# (e.g. astroyogi.com gives 1.5 and 1 where this table gives 0 and 0.5); this is one published
# North Indian variant, not a classical verse.
_VASHYA_POINTS: tuple[tuple[float, ...], ...] = (
    (2.0, 0.5, 1.0, 0.0, 2.0),
    (0.5, 2.0, 0.0, 0.0, 0.0),
    (1.0, 0.0, 2.0, 2.0, 2.0),
    (0.0, 0.0, 2.0, 2.0, 0.0),
    (1.0, 0.0, 1.0, 0.0, 2.0),
)
# Yoni points, symmetric, order of source2_tables.YONI_ANIMALS (Ashwa .. Simha). This is the
# standard published 14x14 table (identical to PyJHora compatibility.YoniArray): sworn-enemy
# pairs score 0 (Ashwa-Mahisha, Gaja-Simha, Mesha-Vanara, Sarpa-Nakula, Shwana-Mriga,
# Marjara-Mushaka, Gau-Vyaghra). It replaces source2_tables.YONI_MATRIX_14X14, which is not
# symmetric and scores Ashwa-Mahisha 1.
_YONI_POINTS: tuple[tuple[int, ...], ...] = (
    (4, 2, 2, 3, 2, 2, 2, 1, 0, 1, 1, 3, 2, 1),
    (2, 4, 3, 3, 2, 2, 2, 2, 3, 1, 2, 3, 2, 0),
    (2, 3, 4, 2, 1, 2, 1, 3, 3, 1, 2, 0, 3, 1),
    (3, 3, 2, 4, 2, 1, 1, 1, 1, 2, 2, 2, 0, 2),
    (2, 2, 1, 2, 4, 2, 1, 2, 2, 1, 0, 2, 1, 1),
    (2, 2, 2, 1, 2, 4, 0, 2, 2, 1, 3, 3, 2, 1),
    (2, 2, 1, 1, 1, 0, 4, 2, 2, 2, 2, 2, 1, 2),
    (1, 2, 3, 1, 2, 2, 2, 4, 3, 0, 3, 2, 2, 1),
    (0, 3, 3, 1, 2, 2, 2, 3, 4, 1, 2, 2, 2, 1),
    (1, 1, 1, 2, 1, 1, 2, 0, 1, 4, 1, 1, 2, 1),
    (1, 2, 2, 2, 0, 3, 2, 3, 2, 1, 4, 2, 2, 1),
    (3, 3, 0, 2, 2, 3, 2, 2, 2, 1, 2, 4, 3, 2),
    (2, 2, 3, 0, 1, 2, 1, 2, 2, 2, 2, 3, 4, 2),
    (1, 0, 1, 2, 1, 1, 2, 1, 1, 1, 1, 2, 2, 4),
)
_BAD_TARA = (3, 5, 7)  # Vipat, Pratyak (Pratyari), Vadha (Naidhana)
_BAD_BHAKOOT = {(2, 12), (12, 2), (5, 9), (9, 5), (6, 8), (8, 6)}
_DINA_GOOD = frozenset({2, 4, 6, 8, 9, 11, 13, 15, 18, 20, 24, 26})
# Vasya signs of each sign (1-based): Mesha -> Simha, Vrischika; Vrishabha -> Karka, Tula; ...
_SIGN_VASYA: dict[int, tuple[int, ...]] = {
    1: (5, 8),
    2: (4, 7),
    3: (6,),
    4: (8, 9),
    5: (7,),
    6: (12, 3),
    7: (10, 6),
    8: (4,),
    9: (12,),
    10: (1, 11),
    11: (1,),
    12: (10,),
}
# Vedha pairs (1-based nakshatras); Mrigashira, Chitra and Dhanishta obstruct one another.
_VEDHA_PAIRS = frozenset(
    frozenset(p)
    for p in (
        (1, 18),
        (2, 17),
        (3, 16),
        (4, 15),
        (5, 14),
        (5, 23),
        (14, 23),
        (6, 22),
        (7, 21),
        (8, 20),
        (9, 19),
        (10, 27),
        (11, 26),
        (12, 25),
        (13, 24),
    )
)
_RAJJU_GROUPS = (
    ("Pada", {1, 9, 10, 18, 19, 27}),
    ("Kati", {2, 8, 11, 17, 20, 26}),
    ("Nabhi", {3, 7, 12, 16, 21, 25}),
    ("Kantha", {4, 6, 13, 15, 22, 24}),
    ("Siro", {5, 14, 23}),
)


def _maitri_points(b_lord: str, g_lord: str) -> float:
    """Graha Maitri points (0..5) from natural friendship of the two Moon-sign lords."""
    if b_lord == g_lord:
        return 5.0

    def rel(a: str, b: str) -> int:
        return 1 if b in _NATURAL_FRIENDS[a] else (-1 if b in _NATURAL_ENEMIES[a] else 0)

    return {
        (1, 1): 5.0,
        (1, 0): 4.0,
        (0, 1): 4.0,
        (0, 0): 3.0,
        (1, -1): 1.0,
        (-1, 1): 1.0,
        (0, -1): 0.5,
        (-1, 0): 0.5,
        (-1, -1): 0.0,
    }[(rel(b_lord, g_lord), rel(g_lord, b_lord))]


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

    # Vashya by Moon sign (Dhanu/Makara split at 15 deg, see avakhada.vashya).
    b_vash = vashya(bp.sign, float(bp.deg_in_sign))
    g_vash = vashya(gp.sign, float(gp.deg_in_sign))
    vashya_pts = _VASHYA_POINTS[_VASHYA_GROUPS.index(b_vash)][_VASHYA_GROUPS.index(g_vash)]

    # Tara koota, counted both ways (bride->groom and groom->bride), inclusive count mod 9.
    # Remainders 3, 5, 7 (Vipat, Pratyak, Vadha) are malefic; every other remainder, including
    # 1 (Janma, so the same nakshatra scores 3), gives 1.5 per direction.
    tara_bg = ((gp.nakshatra - bp.nakshatra) % 27 + 1) % 9
    tara_gb = ((bp.nakshatra - gp.nakshatra) % 27 + 1) % 9
    tara_pts = (0.0 if tara_bg in _BAD_TARA else 1.5) + (0.0 if tara_gb in _BAD_TARA else 1.5)

    b_yoni, g_yoni = YONI[bp.nakshatra - 1], YONI[gp.nakshatra - 1]
    yoni_pts = float(_YONI_POINTS[YONI_ANIMALS.index(b_yoni)][YONI_ANIMALS.index(g_yoni)])

    b_lord, g_lord = SIGN_LORD[bp.sign - 1], SIGN_LORD[gp.sign - 1]
    maitri_pts = _maitri_points(b_lord, g_lord)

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
        # Scores before Bhakoot/Nadi parihara (cancellation); "kootas" holds the final scores.
        "kootas_raw": {
            "bhakoot": 0.0 if bhakoot_dosha else 7.0,
            "nadi": 0.0 if nadi_dosha else 8.0,
            "total_gunas": total
            - bhakoot_pts
            - nadi_pts
            + (0.0 if bhakoot_dosha else 7.0)
            + (0.0 if nadi_dosha else 8.0),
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
    """South Indian 10-Porutham (Dashakoota) compatibility (FR-1018).

    Stars and signs are counted from the bride's to the groom's (inclusive). South Indian
    almanacs differ on several poruthams; the variants chosen here are noted inline and compared
    with PyJHora's South Indian method in tests/oracle/test_oracle_varga_matching.py.
    """
    bp = classify(bride_moon_lon)
    gp = classify(groom_moon_lon)
    dist_nak = (gp.nakshatra - bp.nakshatra) % 27 + 1
    dist_sign = (gp.sign - bp.sign) % 12 + 1
    b_gana, g_gana = GANA[bp.nakshatra - 1], GANA[gp.nakshatra - 1]
    b_yoni = YONI_ANIMALS.index(YONI[bp.nakshatra - 1])
    g_yoni = YONI_ANIMALS.index(YONI[gp.nakshatra - 1])
    b_lord, g_lord = SIGN_LORD[bp.sign - 1], SIGN_LORD[gp.sign - 1]

    b_rajju = next(name for name, s in _RAJJU_GROUPS if bp.nakshatra in s)
    g_rajju = next(name for name, s in _RAJJU_GROUPS if gp.nakshatra in s)

    poruthams = {
        # Dina: good counts per the vysyamala.com list; 27 only when both Moons share a sign.
        # Tamil Panchangam also accepts 17, 21, 25 (PyJHora South), not done here.
        "dina": dist_nak in _DINA_GOOD or (dist_nak == 27 and bp.sign == gp.sign),
        # Gana: same gana, or a Deva-Manushya mix. Any Rakshasa with a non-Rakshasa fails.
        "gana": b_gana == g_gana or {b_gana, g_gana} == {"Deva", "Manushya"},
        "mahendra": dist_nak in (4, 7, 10, 13, 16, 19, 22, 25),
        # Stree Deergha: groom's star beyond the 13th from the bride's (PyJHora North uses >13;
        # PyJHora South uses >7).
        "stree_deergha": dist_nak > 13,
        # Yoni: fails only for sworn-enemy yonis (0 in _YONI_POINTS) and the South Indian
        # Sarpa-Mushaka pair.
        "yoni": _YONI_POINTS[b_yoni][g_yoni] > 0
        and {YONI_ANIMALS[b_yoni], YONI_ANIMALS[g_yoni]} != {"Sarpa", "Mushaka"},
        "rashi": dist_sign not in (2, 6, 8, 12),
        # Rasyadhipati: sign lords same, friendly or neutral (Graha Maitri >= 3), not enemies.
        "rashyadhipati": _maitri_points(b_lord, g_lord) >= 3.0,
        # Vasya: one Moon sign is vasya to the other (classical sign list), or the same sign.
        "vashya": bp.sign == gp.sign
        or gp.sign in _SIGN_VASYA[bp.sign]
        or bp.sign in _SIGN_VASYA[gp.sign],
        "rajju": b_rajju != g_rajju,
        # Vedha: the classical mutually-obstructing star pairs.
        "vedha": frozenset((bp.nakshatra, gp.nakshatra)) not in _VEDHA_PAIRS,
    }
    score = sum(1 for v in poruthams.values() if v)
    return {"score": score, "max_score": 10, "poruthams": poruthams}
