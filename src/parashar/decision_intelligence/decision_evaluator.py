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

    domain = ic["domain"]
    plan = plan_evidence(ic["intent"], domain)
    eg = build_integrated_evidence_graph(k, pred, stability)
    dom_j = eg["domains"].get(domain, eg["domains"]["career"])
    dom_pcat = next((d for d in pred["domains"] if d["domain"] == domain), pred["domains"][0])

    supporting_ev = (
        list(dom_j.get("supporting", []))
        + [
            r["text"][lang]
            for r in ranked_insights
            if r.get("presentation_category") != "QUALIFICATION"
        ][:4]
    )
    qualifying_ev = [
        r["text"][lang]
        for r in ranked_insights
        if r.get("presentation_category") == "QUALIFICATION"
    ][:4]
    opposing_ev = list(dom_j.get("opposing", []))

    varga_key = plan["varga"]
    varga_conf = eg["varga_concordance"].get(varga_key, {"status": "UNAVAILABLE"})

    min_bt = min(
        float(stability.get("lagna", 1.0)),
        float(stability.get("bhava_chalit", 1.0)),
        float(stability.get("d9", 1.0)),
    )
    windows = [
        y
        for y in yearly_outlook
        if y.get("snapshot_status", "AVAILABLE") == "AVAILABLE"
        if not (y.get("narrative_basis") or {}).get("prebirth")
        if (y.get("narrative_basis") or {}).get("house_interpretations_available") is not False
        if domain in y.get("activated_domains", []) or int(y.get("ju_bav", 0)) >= 5
    ][:5]

    p_pct = round(float(dom_pcat["natal_promise_score"]) * 100)
    c_pct = round(float(dom_pcat["delivery_capacity_score"]) * 100)
    t_pct = round(float(dom_pcat["activation_score"]) * 100)

    brief: dict[str, Any] = {
        "question_id": f"Q-{uuid.uuid4().hex[:6].upper()}",
        "question": question,
        "intent": ic["intent"],
        "domain": domain,
        "analysis_profile": "PARASHARI_JAIMINI",
        "evidence_plan": plan,
        "natal_promise": {
            "promise_score": dom_pcat["natal_promise_score"],
            "capacity_score": dom_pcat["delivery_capacity_score"],
            "affliction_load": dom_pcat["affliction_load"],
            "activation_score": dom_pcat["activation_score"],
        },
        "supporting_evidence": supporting_ev,
        "qualifying_evidence": qualifying_ev,
        "opposing_evidence": opposing_ev,
        "varga_confirmation": {varga_key: varga_conf},
        "current_period": eg["dasha_judgement"],
        "timing_windows": windows,
        "alternative_interpretations": [
            f"Dasha tone is {eg['dasha_judgement']['overall_tone']}; outcomes remain sensitive to effort and context.",
            f"Birth-time stability for {varga_key} is {varga_conf.get('confidence', 1.0)} ({varga_conf.get('status')}).",
        ],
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
            "calculation": 0.99,
            "birth_time": round(min_bt, 4),
            "interpretation_evidence": round(min(0.95, 0.55 + 0.08 * len(supporting_ev)), 2),
        },
        "evidence_trace": [
            {"rule_id": r["rule_id"], "provenance": r.get("provenance", {})}
            for r in ranked_insights
        ],
        "summary": {
            "en": f"For {domain} ({ic['intent']}): natal promise {p_pct}%, capacity {c_pct}%, current activation {t_pct}%. Examine both supporting and opposing factors.",
            "hi": f"{domain} ({ic['intent']}) विषय में मूल योग {p_pct}%, वितरण क्षमता {c_pct}% और सक्रियता {t_pct}% है। सहायक व संतुलन दोनों कारकों पर विचार करें।",
        },
    }
    brief["formatted"] = format_response_mode(brief, mode=mode, lang=lang)
    return brief
