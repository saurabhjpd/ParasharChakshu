"""Sprint 5.4: Three Response Modes (Simple, Detailed, Scholar) for Decision Briefs."""

from __future__ import annotations

from typing import Any, Literal


def _hinglish_headline(brief: dict[str, Any]) -> str:
    dom = str(brief.get("domain", "general"))
    cp = brief.get("current_period") or {}
    md, ad = cp.get("md", "-"), cp.get("ad", "-")
    en_sum = str((brief.get("summary") or {}).get("en", ""))
    return f"Aapki kundali ke {dom} kshetra (MD {md} / AD {ad}) ke anusar: {en_sum}"


def format_response_mode(
    brief: dict[str, Any],
    mode: Literal["simple", "detailed", "scholar"] = "simple",
    lang: Literal["en", "hi", "hinglish"] = "en",
) -> dict[str, Any]:
    """Format a structured decision brief into Simple, Detailed, or Scholar view (EN/HI/Hinglish)."""
    headline = (
        _hinglish_headline(brief)
        if lang == "hinglish"
        else brief["summary"].get(lang, brief["summary"]["en"])
    )
    if mode == "simple":
        return {
            "mode": "simple",
            "lang": lang,
            "headline": headline,
            "practical_considerations": brief["practical_considerations"],
            "timing_windows": brief["timing_windows"][:3],
            "confidence": brief["confidence"],
        }
    if mode == "detailed":
        return {
            "mode": "detailed",
            "lang": lang,
            "headline": headline,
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
        "headline": headline,
        **brief,
    }


def retrieve_classical_citations(
    evidence_trace: list[dict[str, Any]],
    sources_registry: dict[str, Any],
) -> list[dict[str, Any]]:
    """Resolve verified classical source metadata & references from evidence_trace."""
    out: list[dict[str, Any]] = []
    seen: set[str] = set()
    for item in evidence_trace:
        rid = str(item.get("rule_id", ""))
        if not rid or rid in seen:
            continue
        seen.add(rid)
        prov = item.get("provenance") or {}
        src_key = str(prov.get("source_text", ""))
        meta = sources_registry.get(src_key, {}) if isinstance(sources_registry, dict) else {}
        out.append(
            {
                "rule_id": rid,
                "source_text": src_key,
                "reference": prov.get("reference", ""),
                "edition": meta.get("edition", prov.get("edition", "")),
                "translator": meta.get("translator", ""),
            }
        )
    return out
