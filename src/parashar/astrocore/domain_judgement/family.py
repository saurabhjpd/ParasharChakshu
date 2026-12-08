"""Family & Personal Life Domain Judgement (2nd, 3rd, 4th, 9th + MO/SU/MA)."""

from __future__ import annotations

from typing import Any


def judge_family(
    bhavas: dict[int, dict[str, Any]],
    grahas: dict[str, dict[str, Any]],
    dasha_j: dict[str, Any],
) -> dict[str, Any]:
    h2, h3, h4, h9 = (bhavas[h] for h in (2, 3, 4, 9))
    return {
        "domain": "family",
        "houses_examined": [2, 3, 4, 9],
        "karakas": {
            "MO": grahas.get("MO", {}).get("dignity", {}),
            "SU": grahas.get("SU", {}).get("dignity", {}),
        },
        "supporting": h2["evidence_groups"]["supporting"]
        + h4["evidence_groups"]["supporting"]
        + h9["evidence_groups"]["supporting"],
        "opposing": h2["evidence_groups"]["opposing"]
        + h3["evidence_groups"]["opposing"]
        + h4["evidence_groups"]["opposing"],
        "dasha_tone": dasha_j.get("overall_tone"),
    }
