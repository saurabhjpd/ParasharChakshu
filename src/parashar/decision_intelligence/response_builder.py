"""Sprint 5.4: Three Response Modes (Simple, Detailed, Scholar) for Decision Briefs."""

from __future__ import annotations

from typing import Any, Literal


def format_response_mode(
    brief: dict[str, Any],
    mode: Literal["simple", "detailed", "scholar"] = "simple",
    lang: Literal["en", "hi"] = "en",
) -> dict[str, Any]:
    """Format a structured decision brief into Simple, Detailed, or Scholar view."""
    if mode == "simple":
        return {
            "mode": "simple",
            "lang": lang,
            "headline": brief["summary"].get(lang, brief["summary"]["en"]),
            "practical_considerations": brief["practical_considerations"],
            "timing_windows": brief["timing_windows"][:3],
            "confidence": brief["confidence"],
        }
    if mode == "detailed":
        return {
            "mode": "detailed",
            "lang": lang,
            "headline": brief["summary"].get(lang, brief["summary"]["en"]),
            "evidence_plan": brief["evidence_plan"],
            "natal_promise": brief["natal_promise"],
            "supporting_evidence": brief["supporting_evidence"],
            "qualifying_evidence": brief["qualifying_evidence"],
            "opposing_evidence": brief["opposing_evidence"],
            "varga_confirmation": brief["varga_confirmation"],
            "current_period": brief["current_period"],
            "timing_windows": brief["timing_windows"],
            "practical_considerations": brief["practical_considerations"],
            "confidence": brief["confidence"],
        }
    return {
        "mode": "scholar",
        "lang": lang,
        **brief,
    }
