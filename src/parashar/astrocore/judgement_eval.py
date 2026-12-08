"""Priority 3 & 4: Connected Judgement Evaluators & Domain-Specific Evidence Models."""

from __future__ import annotations

from typing import Any


def evaluate_graha_connected(pid: str, nf: dict[str, Any]) -> dict[str, Any]:
    """Connected Graha judgement combining dignity, functional role, Shadbala, War, Dispositor."""
    pk = pid.lower()
    dig = str(nf.get(f"graha.{pk}.dignity", "NEUTRAL"))
    role = str(nf.get(f"graha.{pk}.functional_nature", "NEUTRAL"))
    ratio = float(nf.get(f"graha.{pk}.shadbala.ratio", 1.0))
    combust = str(nf.get(f"graha.{pk}.combust.state", "NO"))
    war = str(nf.get(f"graha.{pk}.yuddha_result", "NONE"))
    disp_dig = str(nf.get(f"graha.{pk}.dispositor_dignity", "NEUTRAL"))
    deept = str(nf.get(f"graha.{pk}.deeptadi", "SHANTA"))

    opposing: list[str] = []
    supporting: list[str] = []
    if dig in ("EXALTED", "OWN_SIGN", "FRIEND"):
        supporting.append(f"{pid} dignity={dig}")
    elif dig in ("DEBILITATED", "ENEMY"):
        opposing.append(f"{pid} dignity={dig}")
    if ratio >= 1.0:
        supporting.append(f"Shadbala ratio={ratio:.2f}")
    else:
        opposing.append(f"Shadbala below par ({ratio:.2f})")
    if combust != "NO":
        opposing.append(f"Combustion={combust}")
    if war == "LOSER":
        opposing.append("Lost Graha Yuddha")
    elif war == "WINNER":
        supporting.append("Won Graha Yuddha")
    if disp_dig in ("EXALTED", "OWN_SIGN"):
        supporting.append(f"Strong dispositor ({disp_dig})")

    return {
        "planet": pid,
        "functional_role": role,
        "dignity": dig,
        "deeptadi": deept,
        "shadbala_ratio": ratio,
        "delivery_qualified": len(supporting) >= len(opposing) and combust != "DEEP",
        "supporting": supporting,
        "opposing": opposing,
    }


def evaluate_bhava_connected(house: int, nf: dict[str, Any]) -> dict[str, Any]:
    """Connected Bhava judgement combining Bhava Bala, Bhavesh dignity, Kartari, and SAV."""
    lord = str(nf.get(f"house.{house}.lord", ""))
    l_house = int(nf.get(f"lord_in_house.{house}.rashi", house))
    l_dig = str(nf.get(f"lord_in_house.{house}.dignity", "NEUTRAL"))
    bala_tier = str(nf.get(f"bhava.{house}.bala_tier", "MODERATE"))
    sav = int(nf.get(f"house.{house}.sav", 28))
    papa_k = bool(nf.get(f"kartari.house.{house}.papa.formed", False))
    shubha_k = bool(nf.get(f"kartari.house.{house}.shubha.formed", False))

    supporting: list[str] = []
    opposing: list[str] = []
    if bala_tier == "STRONG":
        supporting.append(f"H{house} Bhava Bala STRONG")
    elif bala_tier == "WEAK":
        opposing.append(f"H{house} Bhava Bala WEAK")
    if sav >= 30:
        supporting.append(f"H{house} SAV={sav} (>=30)")
    elif sav <= 22:
        opposing.append(f"H{house} SAV={sav} (<=22)")
    if l_house in (1, 4, 5, 7, 9, 10, 11):
        supporting.append(f"Lord {lord} in H{l_house} ({l_dig})")
    elif l_house in (6, 8, 12):
        opposing.append(f"Lord {lord} in Dusthana H{l_house}")
    if shubha_k:
        supporting.append(f"H{house} Shubhakartari")
    if papa_k:
        opposing.append(f"H{house} Papakartari")

    return {
        "house": house,
        "lord": lord,
        "lord_house": l_house,
        "lord_dignity": l_dig,
        "bala_tier": bala_tier,
        "sav": sav,
        "supporting": supporting,
        "opposing": opposing,
    }


def evaluate_dasha_connected(
    vim_lords: list[str],
    nf: dict[str, Any],
) -> dict[str, Any]:
    """Evaluate active MD/AD/PD using Lagna-specific functional nature and Shadbala."""
    md = vim_lords[0] if len(vim_lords) > 0 else "SU"
    ad = vim_lords[1] if len(vim_lords) > 1 else md
    pd = vim_lords[2] if len(vim_lords) > 2 else ad
    md_g = (
        evaluate_graha_connected(md, nf)
        if md in ("SU", "MO", "MA", "ME", "JU", "VE", "SA")
        else None
    )
    ad_g = (
        evaluate_graha_connected(ad, nf)
        if ad in ("SU", "MO", "MA", "ME", "JU", "VE", "SA")
        else None
    )
    return {
        "md": md,
        "ad": ad,
        "pd": pd,
        "md_functional_role": md_g["functional_role"] if md_g else "NODE",
        "ad_functional_role": ad_g["functional_role"] if ad_g else "NODE",
        "md_delivery_qualified": md_g["delivery_qualified"] if md_g else True,
        "ad_delivery_qualified": ad_g["delivery_qualified"] if ad_g else True,
    }


def evaluate_divisional_confirmation(
    nf: dict[str, Any],
    stability: dict[str, Any],
) -> dict[str, Any]:
    """Report D9/D10/D24 confirmation gated by birth-time stability."""
    d9_stab = float(stability.get("d9", 1.0))
    d10_stab = float(stability.get("d10", 1.0))
    return {
        "d9_reliable": d9_stab >= 0.85,
        "d10_reliable": d10_stab >= 0.85,
        "d9_h7_strong": bool(nf.get("varga.d9.h7_lord_strong", False)) if d9_stab >= 0.85 else None,
        "d10_h10_strong": bool(nf.get("varga.d10.h10_lord_strong", False))
        if d10_stab >= 0.85
        else None,
    }


def evaluate_domain_evidence(
    nf: dict[str, Any],
    pred: dict[str, Any],
    stability: dict[str, Any],
) -> dict[str, Any]:
    """Build Priority 4 separated evidence models for Career, Wealth, and Marriage."""
    h6 = evaluate_bhava_connected(6, nf)
    h7 = evaluate_bhava_connected(7, nf)
    h10 = evaluate_bhava_connected(10, nf)
    h11 = evaluate_bhava_connected(11, nf)
    h2 = evaluate_bhava_connected(2, nf)
    h4 = evaluate_bhava_connected(4, nf)
    h9 = evaluate_bhava_connected(9, nf)
    h12 = evaluate_bhava_connected(12, nf)

    vim = pred.get("dasha_convergence", {}).get("vimshottari", ["SU", "SU", "SU"])
    dasha_conn = evaluate_dasha_connected(vim, nf)
    div_conf = evaluate_divisional_confirmation(nf, stability)

    return {
        "career": {
            "employment": {
                "supporting": h6["supporting"] + h10["supporting"],
                "opposing": h6["opposing"] + h10["opposing"],
            },
            "independent_business": {
                "supporting": h7["supporting"] + h11["supporting"],
                "opposing": h7["opposing"],
            },
            "professional_practice": {
                "supporting": h10["supporting"] + h9["supporting"],
                "opposing": h10["opposing"],
            },
            "foreign_work": {
                "supporting": h9["supporting"]
                + ([f"H12 SAV={h12['sav']}"] if h12["sav"] >= 26 else []),
                "opposing": h12["opposing"],
            },
            "dasha": dasha_conn,
            "divisional": div_conf,
        },
        "wealth": {
            "earning": {"supporting": h11["supporting"], "opposing": h11["opposing"]},
            "accumulation": {"supporting": h2["supporting"], "opposing": h2["opposing"]},
            "assets": {"supporting": h4["supporting"], "opposing": h4["opposing"]},
            "expenditure_obligations": {
                "supporting": h12["supporting"],
                "opposing": h12["opposing"],
            },
        },
        "marriage": {
            "promise": {"supporting": h7["supporting"], "opposing": h7["opposing"]},
            "compatibility": {
                "supporting": [s for s in h2["supporting"] if "SAV" in s],
                "opposing": h7["opposing"],
            },
            "maintenance": {
                "supporting": h4["supporting"] + h2["supporting"],
                "opposing": h7["opposing"] + h12["opposing"],
            },
            "timing": {"dasha": dasha_conn, "divisional": div_conf},
        },
    }
