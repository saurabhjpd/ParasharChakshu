"""Sprint 5.3: Full Decision Investigation Pipeline."""

from __future__ import annotations

import uuid
from typing import Any, Literal

from parashar.astrocore.evidence_graph import build_integrated_evidence_graph
from parashar.astrocore.kundali import Kundali
from parashar.decision_intelligence.evidence_planner import plan_evidence
from parashar.decision_intelligence.intent_classifier import classify_intent
from parashar.decision_intelligence.response_builder import format_response_mode


def investigate_question(
    *,
    question: str,
    k: Kundali,
    pred: dict[str, Any],
    stability: dict[str, Any],
    yearly_outlook: list[dict[str, Any]],
    ranked_insights: list[dict[str, Any]],
    domain_override: str | None = None,
    mode: Literal["simple", "detailed", "scholar"] = "detailed",
    lang: Literal["en", "hi"] = "en",
) -> dict[str, Any]:
    """Run Question -> Intent -> Evidence Plan -> Graph -> Decision Brief pipeline."""
    ic = classify_intent(question)
    if ic["r03_restricted"]:
        return {
            "question_id": f"Q-{uuid.uuid4().hex[:6].upper()}",
            "question": question,
            "domain": ic["domain"],
            "r03_blocked": True,
            "message": ic["safety_note"],
            "practical_considerations": [
                "Consult a qualified medical or healthcare professional for clinical, lifespan, or pregnancy questions."
            ],
        }

    domain = domain_override or ic["domain"]
    if domain != ic["domain"]:
        ic["intent"] = domain
    plan = plan_evidence(ic["intent"], domain)
    eg = build_integrated_evidence_graph(k, pred, stability)
    event = pred.get("event_judgement") or {}
    stable = stability.get("lagna") == 1.0
    dom_j = eg["domains"].get(domain, {}) if stable else {}
    dom_pcat = next((d for d in pred["domains"] if d["domain"] == domain), None)
    if not stable:
        dom_pcat = None
    # An interpretation is context. Its presentation category is not a vote
    # that the requested event will happen.
    related = [r for r in ranked_insights if r.get("domain") == domain and stable]
    groups = event.get("focal_house_evidence") or dom_j
    supporting_ev = list(dict.fromkeys(groups.get("supporting", []) + groups.get("protective", [])))
    opposing_ev = list(dict.fromkeys(groups.get("opposing", [])))
    qualifying_ev = list(
        dict.fromkeys(
            groups.get("qualifying", [])
            + [
                r["text"][lang]
                for r in related
                if r.get("presentation_category") == "QUALIFICATION"
            ]
        )
    )
    varga_key = plan["varga"]
    varga_conf = event.get("concordance", {"status": "UNAVAILABLE"})
    min_bt = min(
        float(stability.get("lagna", 0.0)),
        float(stability.get("bhava_chalit", 0.0)),
        float(stability.get(str(varga_key).lower(), 1.0)),
    )
    windows = [
        y
        for y in yearly_outlook
        if stable and domain in y.get("activated_domains", [])
        if y.get("phase") != "PAST"
        if y.get("snapshot_status", "AVAILABLE") == "AVAILABLE"
        if not (y.get("narrative_basis") or {}).get("prebirth")
        if (y.get("narrative_basis") or {}).get("house_interpretations_available") is not False
    ][:5]
    natal: dict[str, Any] = {"status": "UNAVAILABLE"}
    if dom_pcat is not None:
        natal = {
            "status": "DOMAIN_INDEX",
            "promise_score": dom_pcat["natal_promise_score"],
            "capacity_score": dom_pcat["delivery_capacity_score"],
            "affliction_load": dom_pcat["affliction_load"],
            "activation_score": dom_pcat["activation_score"],
        }
        p_pct = round(float(natal["promise_score"]) * 100)
        c_pct = round(float(natal["capacity_score"]) * 100)
        t_pct = round(float(natal["activation_score"]) * 100)
        summary = {
            "en": f"For {domain}, the indices out of 100 are natal promise {p_pct}, capacity {c_pct} and current activation {t_pct}. They do not estimate event probability.",
            "hi": f"{domain} के लिए १०० में मूल योग {p_pct}, क्षमता {c_pct} और वर्तमान सक्रियता {t_pct} है। ये घटना की संभावना नहीं हैं।",
        }
    else:
        summary = {
            "en": "No reliable numerical index is available for this question.",
            "hi": "इस प्रश्न के लिए विश्वसनीय संख्यात्मक सूचकांक उपलब्ध नहीं है।",
        }
    if "summary" in event:
        summary = {
            language: event["summary"][language] + " " + value
            for language, value in summary.items()
        }
    elif not stable:
        summary = {
            "en": "The rising sign changes within the stated birth-time range. House-based judgement is unavailable.",
            "hi": "दिए गए जन्म समय की सीमा में लग्न बदलता है। भाव आधारित निर्णय उपलब्ध नहीं है।",
        }
    brief: dict[str, Any] = {
        "question_id": f"Q-{uuid.uuid4().hex[:6].upper()}",
        "question": question,
        "intent": ic["intent"],
        "domain": domain,
        "analysis_profile": "PARASHARI_JAIMINI",
        "evidence_plan": plan,
        "natal_promise": natal,
        "dasha_reading": pred.get("dasha_reading"),
        "event_judgement": event,
        "contextual_interpretations": [r["text"][lang] for r in related],
        "supporting_evidence": supporting_ev,
        "qualifying_evidence": qualifying_ev,
        "opposing_evidence": opposing_ev,
        "varga_confirmation": {varga_key: varga_conf},
        "current_period": eg["dasha_judgement"] if stable else {"status": "UNSTABLE"},
        "timing_windows": []
        if event.get("timing_assessment", {}).get("status") == "WITHHELD"
        else windows,
        "alternative_interpretations": [
            f"Dasha tone is {eg['dasha_judgement']['overall_tone']}. Outcomes remain sensitive to effort and context.",
            f"{varga_key} evidence is {varga_conf['status']}.",
        ]
        if stable
        else [],
        "practical_considerations": [
            "Use astrological timing as planning context alongside objective skills, finances, and counsel.",
            "Avoid irreversible commitments solely on a single transit or Dasha label.",
        ],
        "unresolved_questions": (
            [f"{varga_key} sensitivity requires ±5 min birth-time verification."]
            if varga_conf.get("status") == "UNSTABLE"
            else []
        ),
        "confidence": {
            "calculation": None,
            "birth_time": round(min_bt, 4),
            "interpretation_evidence": None,
            "calibrated": False,
        },
        "evidence_trace": [
            {"rule_id": r["rule_id"], "provenance": r.get("provenance", {})} for r in related
        ],
        "summary": summary,
    }
    brief["formatted"] = format_response_mode(brief, mode=mode, lang=lang)
    return brief
