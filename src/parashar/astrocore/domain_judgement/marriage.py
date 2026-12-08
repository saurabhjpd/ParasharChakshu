"""Marriage & Relationships Human-Astrologer Judgement (7th, VE/JU, DK, UL, D9)."""

from __future__ import annotations

from typing import Any


def judge_marriage(
    bhavas: dict[int, dict[str, Any]],
    grahas: dict[str, dict[str, Any]],
    varga_conc: dict[str, dict[str, Any]],
    dasha_j: dict[str, Any],
    nf: dict[str, Any],
) -> dict[str, Any]:
    h7, h2, h4 = bhavas[7], bhavas[2], bhavas[4]
    return {
        "domain": "relationships",
        "houses_examined": [7, 2, 4, 11],
        "promise": {
            "supporting": h7["evidence_groups"]["supporting"],
            "opposing": h7["evidence_groups"]["opposing"],
        },
        "compatibility_and_jaimini": {
            "darakaraka": nf.get("karaka.dk.graha"),
            "upapada_sign": nf.get("jaimini.ul.sign"),
            "ul_second_benefic": nf.get("jaimini.ul_second.benefic_support"),
        },
        "maintenance": {
            "supporting": h2["evidence_groups"]["supporting"] + h4["evidence_groups"]["supporting"],
            "opposing": h7["evidence_groups"]["opposing"],
        },
        "d9_concordance": varga_conc.get("D9", {}),
        "karakas": {
            "VE": grahas.get("VE", {}).get("dignity", {}),
            "JU": grahas.get("JU", {}).get("dignity", {}),
        },
        "supporting": h7["evidence_groups"]["supporting"] + h2["evidence_groups"]["supporting"],
        "opposing": h7["evidence_groups"]["opposing"],
        "dasha_tone": dasha_j.get("overall_tone"),
    }
