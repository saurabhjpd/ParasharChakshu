"""Sprint 3.2: Complete 12-Bhava Connected Judgement Engine."""

from __future__ import annotations

from typing import Any

from parashar.astrocore.jaimini import rashi_drishti

_NATURAL_KARAKAS: dict[int, tuple[str, ...]] = {
    1: ("SU",),
    2: ("JU",),
    3: ("MA",),
    4: ("MO", "VE"),
    5: ("JU",),
    6: ("MA", "SA"),
    7: ("VE", "JU"),
    8: ("SA",),
    9: ("JU", "SU"),
    10: ("SU", "SA", "ME", "JU"),
    11: ("JU",),
    12: ("SA", "KE"),
}


def judge_all_bhavas(
    asc_sign: int,
    nf: dict[str, Any],
    graha_judgements: dict[str, dict[str, Any]],
    stability: dict[str, Any] | None = None,
) -> dict[int, dict[str, Any]]:
    """Evaluate all 12 Bhavas with separated supporting, opposing, qualifying, protective & unstable groups."""
    stab = stability or {}
    bhava_stab = float(stab.get("bhava_chalit", 1.0))
    out: dict[int, dict[str, Any]] = {}

    for h in range(1, 13):
        sign = ((asc_sign + h - 2) % 12) + 1
        lord = str(nf.get(f"house.{h}.lord", "SU"))
        l_house = int(nf.get(f"lord_in_house.{h}.rashi", h))
        l_dig = str(nf.get(f"lord_in_house.{h}.dignity", "NEUTRAL"))
        occupants = list(nf.get(f"house.{h}.rashi_occupants", []))
        sav = int(nf.get(f"house.{h}.sav", 28))
        bala_tier = str(nf.get(f"bhava.{h}.bala_tier", "MODERATE"))
        bala_score = float(nf.get(f"bhava.{h}.bala_score", 0.8))

        supporting: list[str] = []
        opposing: list[str] = []
        qualifying: list[str] = []
        protective: list[str] = []
        unstable: list[str] = []

        if bala_tier == "STRONG":
            supporting.append(f"Bhava Bala STRONG ({bala_score:.2f})")
        elif bala_tier == "WEAK":
            opposing.append(f"Bhava Bala WEAK ({bala_score:.2f})")
        if sav >= 30:
            supporting.append(f"High SAV ({sav} bindus)")
        elif sav <= 22:
            opposing.append(f"Low SAV ({sav} bindus)")

        if l_house in (1, 4, 5, 7, 9, 10, 11):
            supporting.append(f"Bhavesh {lord} in favorable H{l_house} ({l_dig})")
        elif l_house in (6, 8, 12):
            opposing.append(f"Bhavesh {lord} in Dusthana H{l_house}")
        else:
            qualifying.append(f"Bhavesh {lord} in H{l_house} ({l_dig})")

        if bool(nf.get(f"kartari.house.{h}.shubha.formed")):
            protective.append("Shubhakartari around Bhava")
        if bool(nf.get(f"kartari.house.{h}.papa.formed")):
            opposing.append("Papakartari flanking Bhava")

        for occ in occupants:
            gj = graha_judgements.get(occ, {})
            role = gj.get("functional_profile", {}).get("role", "NEUTRAL")
            if role in ("YOGAKARAKA", "BENEFIC"):
                supporting.append(f"Functional {role} {occ} occupies H{h}")
            elif role == "MALEFIC":
                opposing.append(f"Functional MALEFIC {occ} occupies H{h}")
            else:
                qualifying.append(f"{occ} ({role}) occupies H{h}")

        if bhava_stab < 0.85:
            unstable.append(f"Bhava Chalit stability={bhava_stab:.2f}")

        r_aspects = rashi_drishti(sign)
        out[h] = {
            "house": h,
            "sign": sign,
            "lord": lord,
            "lord_placement": {"house": l_house, "dignity": l_dig},
            "occupants": occupants,
            "natural_karakas": list(_NATURAL_KARAKAS[h]),
            "rashi_drishti_signs": r_aspects,
            "sav": sav,
            "bhava_bala": {"score": bala_score, "tier": bala_tier},
            "evidence_groups": {
                "supporting": supporting,
                "opposing": opposing,
                "qualifying": qualifying,
                "protective": protective,
                "unstable_or_unavailable": unstable,
            },
        }
    return out
