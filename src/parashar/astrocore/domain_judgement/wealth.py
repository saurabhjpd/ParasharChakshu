"""Wealth Domain Human-Astrologer Judgement (Income vs Accumulation vs Expenditure)."""

from __future__ import annotations

from typing import Any


def judge_wealth(
    bhavas: dict[int, dict[str, Any]],
    grahas: dict[str, dict[str, Any]],
    dasha_j: dict[str, Any],
    nf: dict[str, Any],
) -> dict[str, Any]:
    h2, h4, h5, h9, h11, h12 = (bhavas[h] for h in (2, 4, 5, 9, 11, 12))
    return {
        "domain": "wealth",
        "houses_examined": [2, 4, 5, 9, 11, 12],
        "income": {
            "house": 11,
            "supporting": h11["evidence_groups"]["supporting"],
            "opposing": h11["evidence_groups"]["opposing"],
        },
        "accumulation_savings": {
            "house": 2,
            "supporting": h2["evidence_groups"]["supporting"],
            "opposing": h2["evidence_groups"]["opposing"],
        },
        "assets_property": {
            "house": 4,
            "supporting": h4["evidence_groups"]["supporting"],
            "opposing": h4["evidence_groups"]["opposing"],
        },
        "expenditure_obligations": {
            "house": 12,
            "sav": h12["sav"],
            "supporting": h12["evidence_groups"]["supporting"],
            "opposing": h12["evidence_groups"]["opposing"],
        },
        "indu_lagna_house": nf.get("lagna.indu_house"),
        "jupiter": grahas.get("JU", {}).get("dignity", {}),
        "d2_note": "Income (11th) and accumulation (2nd) evaluated separately from 12th expenditure.",
        "supporting": h11["evidence_groups"]["supporting"]
        + h2["evidence_groups"]["supporting"]
        + h9["evidence_groups"]["supporting"]
        + h5["evidence_groups"]["supporting"],
        "opposing": h2["evidence_groups"]["opposing"] + h12["evidence_groups"]["supporting"],
        "dasha_tone": dasha_j.get("overall_tone"),
    }
