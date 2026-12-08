"""Career Domain Human-Astrologer Judgement (2nd, 6th, 10th, 11th + D10 + AmK + Dasha)."""

from __future__ import annotations

from typing import Any


def judge_career(
    bhavas: dict[int, dict[str, Any]],
    grahas: dict[str, dict[str, Any]],
    varga_conc: dict[str, dict[str, Any]],
    dasha_j: dict[str, Any],
    nf: dict[str, Any],
) -> dict[str, Any]:
    h2, h6, h10, h11, h9, h12 = (bhavas[h] for h in (2, 6, 10, 11, 9, 12))
    supporting = [
        *h10["evidence_groups"]["supporting"],
        *h6["evidence_groups"]["supporting"],
        *h11["evidence_groups"]["supporting"],
    ]
    opposing = [
        *h10["evidence_groups"]["opposing"],
        *h6["evidence_groups"]["opposing"],
    ]
    employment_sup = len(h6["evidence_groups"]["supporting"]) + len(
        h10["evidence_groups"]["supporting"]
    )
    business_sup = len(bhavas[7]["evidence_groups"]["supporting"]) + len(
        h11["evidence_groups"]["supporting"]
    )
    foreign_ind = len(h9["evidence_groups"]["supporting"]) + (1 if int(h12["sav"]) >= 26 else 0)
    leadership_ind = (
        1
        if grahas.get("SU", {}).get("dignity", {}).get("rashi_dignity") in ("EXALTED", "OWN_SIGN")
        else 0
    )

    return {
        "domain": "career",
        "houses_examined": [2, 6, 10, 11],
        "karakas": {
            "SU": grahas.get("SU", {}).get("strength", {}),
            "SA": grahas.get("SA", {}).get("strength", {}),
            "ME": grahas.get("ME", {}).get("strength", {}),
            "AmK": nf.get("karaka.amk.graha"),
        },
        "d10_concordance": varga_conc.get("D10", {}),
        "orientations": {
            "employment": {
                "support_count": employment_sup,
                "note": "6th & 10th house service alignment",
            },
            "business": {
                "support_count": business_sup,
                "note": "7th & 11th house independent enterprise",
            },
            "professional_practice": {
                "support_count": len(h10["evidence_groups"]["supporting"])
                + len(h2["evidence_groups"]["supporting"])
            },
            "foreign_work": {
                "support_count": foreign_ind,
                "note": "9th & 12th house/SAV alignment",
            },
            "leadership": {"support_count": leadership_ind},
        },
        "supporting": supporting,
        "opposing": opposing,
        "dasha_tone": dasha_j.get("overall_tone"),
    }
