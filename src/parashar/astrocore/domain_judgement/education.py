"""Education Domain Human-Astrologer Judgement (2nd, 4th, 5th, 9th + ME/JU + D24)."""

from __future__ import annotations

from typing import Any


def judge_education(
    bhavas: dict[int, dict[str, Any]],
    grahas: dict[str, dict[str, Any]],
    varga_conc: dict[str, dict[str, Any]],
    dasha_j: dict[str, Any],
) -> dict[str, Any]:
    h2, h4, h5, h9 = (bhavas[h] for h in (2, 4, 5, 9))
    return {
        "domain": "education",
        "houses_examined": [2, 4, 5, 9],
        "karakas": {
            "ME": grahas.get("ME", {}).get("dignity", {}),
            "JU": grahas.get("JU", {}).get("dignity", {}),
        },
        "d24_concordance": varga_conc.get("D24", {}),
        "supporting": h4["evidence_groups"]["supporting"]
        + h5["evidence_groups"]["supporting"]
        + h9["evidence_groups"]["supporting"]
        + h2["evidence_groups"]["supporting"],
        "opposing": h4["evidence_groups"]["opposing"] + h5["evidence_groups"]["opposing"],
        "dasha_tone": dasha_j.get("overall_tone"),
    }
