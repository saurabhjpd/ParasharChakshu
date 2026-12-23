"""Sprint 5.2: Deterministic Question-to-Evidence Planner."""

from __future__ import annotations

from typing import Any

_EVIDENCE_PLANS: dict[str, dict[str, Any]] = {
    "career_change": {
        "houses": [10, 6, 2, 11],
        "karakas": ["SU", "SA", "ME", "AmK"],
        "varga": "D10",
        "dasha_systems": ["VIMSHOTTARI", "YOGINI", "CHARA"],
        "transits": ["JU", "SA"],
    },
    "promotion": {
        "houses": [10, 11, 6],
        "karakas": ["SU", "SA", "AmK"],
        "varga": "D10",
        "dasha_systems": ["VIMSHOTTARI", "YOGINI", "CHARA"],
        "transits": ["JU", "SA"],
    },
    "employment": {
        "houses": [6, 10, 11, 2],
        "karakas": ["SA", "SU", "AmK"],
        "varga": "D10",
        "dasha_systems": ["VIMSHOTTARI", "YOGINI"],
        "transits": ["JU", "SA"],
    },
    "business": {
        "houses": [7, 10, 11, 2],
        "karakas": ["ME", "VE", "AmK"],
        "varga": "D10",
        "dasha_systems": ["VIMSHOTTARI", "CHARA"],
        "transits": ["JU", "SA"],
    },
    "marriage_timing": {
        "houses": [7, 2, 11],
        "karakas": ["VE", "JU", "DK"],
        "varga": "D9",
        "dasha_systems": ["VIMSHOTTARI", "CHARA"],
        "transits": ["JU", "SA"],
    },
    "relationships": {
        "houses": [7, 2, 4, 11],
        "karakas": ["VE", "JU", "DK"],
        "varga": "D9",
        "dasha_systems": ["VIMSHOTTARI", "CHARA"],
        "transits": ["JU", "SA"],
    },
    "wealth": {
        "houses": [2, 11, 5, 9, 12],
        "karakas": ["JU", "VE"],
        "varga": "D2",
        "dasha_systems": ["VIMSHOTTARI", "YOGINI"],
        "transits": ["JU", "SA"],
    },
    "property": {
        "houses": [4, 11, 2],
        "karakas": ["MA", "VE", "MO"],
        "varga": "D4",
        "dasha_systems": ["VIMSHOTTARI"],
        "transits": ["JU", "SA"],
    },
    "education": {
        "houses": [4, 5, 9, 2],
        "karakas": ["ME", "JU"],
        "varga": "D24",
        "dasha_systems": ["VIMSHOTTARI"],
        "transits": ["JU"],
    },
    "family": {
        "houses": [2, 3, 4, 9],
        "karakas": ["MO", "SU", "MA"],
        "varga": "D12",
        "dasha_systems": ["VIMSHOTTARI"],
        "transits": ["JU", "SA"],
    },
    "travel": {
        "houses": [9, 12, 3],
        "karakas": ["MO", "RA"],
        "varga": "D9",
        "dasha_systems": ["VIMSHOTTARI", "CHARA"],
        "transits": ["JU", "SA"],
    },
}


def plan_evidence(intent: str, domain: str) -> dict[str, Any]:
    """Return the domain-specific evidence plan for a classified question."""
    return dict(
        _EVIDENCE_PLANS.get(intent)
        or _EVIDENCE_PLANS.get(domain)
        or (
            _EVIDENCE_PLANS["career_change"]
            if domain == "career"
            else {"houses": [], "varga": None}
        )
    )
