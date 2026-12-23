"""Question-Based Jyotish Decision Intelligence Engine (Wave 1 P0)."""

from __future__ import annotations

from typing import Any

from parashar.astrocore.judgement_eval import evaluate_domain_evidence

_DOMAIN_KEYWORDS: tuple[tuple[str, tuple[str, ...]], ...] = (
    (
        "career",
        (
            "career",
            "job",
            "work",
            "business",
            "promotion",
            "profession",
            "office",
            "resign",
            "switch",
            "करियर",
            "नौकरी",
            "व्यापार",
            "काम",
            "प्रमोशन",
            "व्यवसाय",
        ),
    ),
    (
        "relationships",
        (
            "marriage",
            "marry",
            "spouse",
            "partner",
            "relationship",
            "love",
            "family",
            "wedding",
            "विवाह",
            "शादी",
            "रिश्ते",
            "दांपत्य",
            "जीवनसाथी",
            "परिवार",
        ),
    ),
    (
        "education",
        (
            "education",
            "study",
            "exam",
            "college",
            "degree",
            "learn",
            "research",
            "पढ़ाई",
            "शिक्षा",
            "परीक्षा",
            "अध्ययन",
            "ज्ञान",
        ),
    ),
    (
        "wealth",
        (
            "wealth",
            "money",
            "finance",
            "salary",
            "income",
            "property",
            "house",
            "buy",
            "invest",
            "धन",
            "पैसा",
            "संपत्ति",
            "घर",
            "निवेश",
            "आर्थिक",
        ),
    ),
    (
        "health",
        (
            "health",
            "vitality",
            "energy",
            "stress",
            "peace",
            "routine",
            "स्वास्थ्य",
            "ऊर्जा",
            "तनाव",
            "शांति",
        ),
    ),
)

_DOMAIN_CONFIG: dict[str, dict[str, Any]] = {
    "career": {
        "houses": [10, 6, 11],
        "karakas": ["SU", "SA", "AMK"],
        "varga": "D10",
        "checklist_en": [
            "Evaluate role stability, growth scope, and skill alignment independently.",
            "Avoid abrupt resignations without a concrete written offer.",
        ],
        "checklist_hi": [
            "पद की स्थिरता, सीखने के अवसर और वास्तविक कार्य-संतुलन की अलग से समीक्षा करें।",
            "बिना ठोस विकल्प तय किए जल्दबाज़ी में बदलाव से बचें।",
        ],
    },
    "relationships": {
        "houses": [7, 5, 11],
        "karakas": ["VE", "JU", "DK", "UL"],
        "varga": "D9",
        "checklist_en": [
            "Discuss shared expectations, communication style, and family responsibilities openly.",
            "Treat astrological timing as supportive context alongside mutual compatibility.",
        ],
        "checklist_hi": [
            "आपसी अपेक्षाओं, संवाद शैली और पारिवारिक जिम्मेदारियों पर खुलकर बातचीत करें।",
            "ज्योतिषीय समय को आपसी समझ और सम्मान के साथ सहायक संदर्भ मानें।",
        ],
    },
    "education": {
        "houses": [4, 5, 9],
        "karakas": ["ME", "JU"],
        "varga": "D24",
        "checklist_en": [
            "Commit to a structured daily study schedule and break large syllabi into small milestones.",
            "Verify prerequisites and mentorship support before choosing a specialization.",
        ],
        "checklist_hi": [
            "नियमित दैनिक अध्ययन समय तय करें और बड़े विषयों को छोटे हिस्सों में बाँटकर दोहराएँ।",
            "विषय चुनने से पहले अपनी रुचि और मार्गदर्शन की उपलब्धता परख लें।",
        ],
    },
    "wealth": {
        "houses": [2, 11, 5, 9],
        "karakas": ["JU", "VE"],
        "varga": "D2",
        "checklist_en": [
            "Keep liquidity buffers and verify legal/financial documents carefully before commitments.",
            "Distinguish long-term asset building from short-term speculative decisions.",
        ],
        "checklist_hi": [
            "किसी भी बड़े आर्थिक निर्णय या संपत्ति सौदे से पहले कागज़ात और नकदी सुरक्षा की जाँच करें।",
            "दीर्घकालिक बचत और जोखिम वाले निवेश में स्पष्ट अंतर रखें।",
        ],
    },
    "health": {
        "houses": [1, 6, 8],
        "karakas": ["SU", "MO"],
        "varga": "D30",
        "checklist_en": [
            "Prioritize consistent sleep, hydration, and stress management habits.",
            "Consult qualified medical professionals for any physical or clinical concerns.",
        ],
        "checklist_hi": [
            "नियमित नींद, संतुलित आहार और तनाव प्रबंधन को प्राथमिकता दें।",
            "किसी भी शारीरिक या स्वास्थ्य विषय पर योग्य चिकित्सक की सलाह अवश्य लें।",
        ],
    },
}


def classify_question(question: str) -> str:
    """Deterministically classify a user question into one of the 5 core Jyotish domains."""
    q = question.strip().lower()
    best_dom = "general"
    best_hits = 0
    for dom, kws in _DOMAIN_KEYWORDS:
        hits = sum(1 for kw in kws if kw in q)
        if hits > best_hits:
            best_hits = hits
            best_dom = dom
    return best_dom


def _band_en(x: float) -> str:
    return "strong" if x >= 0.66 else ("moderate" if x >= 0.4 else "limited")


def _band_hi(x: float) -> str:
    return "मजबूत" if x >= 0.66 else ("मध्यम" if x >= 0.4 else "सीमित")


def _load_en(x: float) -> str:
    return "high" if x >= 0.5 else ("moderate" if x >= 0.25 else "low")


def _load_hi(x: float) -> str:
    return "अधिक" if x >= 0.5 else ("मध्यम" if x >= 0.25 else "कम")


def build_decision_brief(
    *,
    question: str,
    pred: dict[str, Any],
    confidence: dict[str, Any],
    yearly_outlook: list[dict[str, Any]],
    ranked_insights: list[dict[str, Any]],
    domain_override: str | None = None,
    judgement_framework: dict[str, Any] | None = None,
    contradiction_resolution: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Assemble a grounded, human-style reasoning brief following the P0 Decision contract."""
    domain = domain_override if domain_override in _DOMAIN_CONFIG else classify_question(question)
    if domain not in _DOMAIN_CONFIG:
        raise ValueError("A supported decision domain is required")
    cfg = _DOMAIN_CONFIG[domain]
    event = pred.get("event_judgement") or {}
    varga = event.get("varga", cfg["varga"])
    dom_obj = next(d for d in pred["domains"] if d["domain"] == domain)

    min_bt = min(
        float(confidence.get("lagna", 1.0)),
        float(confidence.get("bhava_chalit", 1.0)),
        float(confidence.get(varga.lower(), 1.0)),
    )
    bt_rel = "HIGH" if min_bt >= 0.95 else ("MODERATE" if min_bt >= 0.85 else "LOW")

    supporting: list[dict[str, Any]] = []
    qualifying: list[dict[str, Any]] = []
    context: list[dict[str, Any]] = []
    for st in ranked_insights:
        if st.get("domain") != domain or confidence.get("lagna") != 1.0:
            continue
        cat = st.get("presentation_category")
        entry = {
            "rule_id": st["rule_id"],
            "domain": st.get("domain", domain),
            "tier": st["tier"],
            "text": st["text"],
            "provenance": st.get("provenance", {}),
            "evidence_trace": st.get("evidence_trace", {}),
        }
        if cat == "QUALIFICATION":
            qualifying.append(entry)
        elif st.get("context_kind") or cat == "TIMING_INFLUENCE":
            context.append(entry)
        else:
            supporting.append(entry)

    # Include separated P/C/A/T & afflictions from predictor
    for aff in dom_obj.get("afflictions", []):
        qualifying.append(
            {
                "rule_id": aff["family"],
                "domain": domain,
                "tier": "B",
                "text": {"en": aff["reason"], "hi": f"ध्यान देने योग्य स्थिति: {aff['reason']}"},
                "provenance": {"source_text": "BPHS Modifiers", "reference": "Evidence Graph"},
            }
        )

    vim = pred.get("dasha_convergence", {}).get("vimshottari", ["SU", "SU", "SU"])
    p_inter = pred.get("period_interaction", {}).get("interaction", {})
    d_act = dom_obj.get("dasha_activation", {})
    t_sup = dom_obj.get("transit_support", {})

    timing_windows = [
        {
            "year": y["year"],
            "md": y["md"],
            "ad": y["ad"],
            "pd": y["pd"],
            "ju_house": y["ju_house"],
            "sa_house": y["sa_house"],
            "ju_bav": y["ju_bav"],
            "sa_bav": y["sa_bav"],
            "activated": domain in y["activated_domains"],
        }
        for y in yearly_outlook
        if y.get("snapshot_status", "AVAILABLE") == "AVAILABLE"
        if not (y.get("narrative_basis") or {}).get("prebirth")
        if (y.get("narrative_basis") or {}).get("house_interpretations_available") is not False
        if domain in y["activated_domains"] and y.get("phase") != "PAST"
    ][:5]

    p_score = float(dom_obj.get("natal_promise_score", 0.5))
    c_score = float(dom_obj.get("delivery_capacity_score", 0.5))
    a_score = float(dom_obj.get("affliction_load", 0.0))
    t_score = float(dom_obj.get("activation_score", 0.5))

    summary_en = (
        f"For '{domain}', natal promise is {_band_en(p_score)}, delivery capacity is "
        f"{_band_en(c_score)} and affliction load is {_load_en(a_score)}. "
        f"Current {vim[0]}–{vim[1]} period shows {d_act.get('convergence', 'MODERATE').lower()} "
        f"multi-dasha convergence (activation {_band_en(t_score)}). "
        "These are qualitative bands, not calibrated probabilities. "
        "Evaluate both supportive indicators and practical considerations before acting."
    )
    summary_hi = (
        f"इस विषय में कुंडली का मूल योग {_band_hi(p_score)}, वितरण क्षमता {_band_hi(c_score)} "
        f"और चुनौती भार {_load_hi(a_score)} है। वर्तमान {vim[0]}–{vim[1]} दशा में सक्रियता "
        f"{_band_hi(t_score)} है। ये गुणात्मक स्तर हैं, गणित से सिद्ध संभावनाएँ नहीं। "
        "निर्णय लेने से पहले सहायक संकेतों और व्यावहारिक बातों दोनों पर ध्यान दें।"
    )

    if "summary" in event:
        summary_en = event["summary"]["en"] + " " + summary_en
        summary_hi = event["summary"]["hi"] + " " + summary_hi

    dom_evidence = evaluate_domain_evidence(pred.get("normalized_facts", {}), pred, confidence)
    return {
        "question": question,
        "domain": domain,
        "birth_time_reliability": bt_rel,
        "domain_evidence": dom_evidence.get(
            "marriage" if domain == "relationships" else domain, {}
        ),
        "dasha_reading": pred.get("dasha_reading"),
        "event_judgement": pred.get("event_judgement"),
        "natal_indications": {
            "context": context,
            "supporting": supporting[:5],
            "qualifying": qualifying[:4],
        },
        "relevant_chart_factors": {
            "houses": event.get("houses", cfg["houses"]),
            "primary_lord": event.get("focal_lord", dom_obj["primary_lord"]),
            "karakas": list(event.get("karakas", cfg["karakas"])),
            "varga": varga,
            "score_scope": domain,
            "natal_promise_score": p_score,
            "delivery_capacity_score": c_score,
            "affliction_load": a_score,
            "activation_score": t_score,
            "double_transit": t_sup.get("double_transit", 0.0),
        },
        "current_period": {
            "md": vim[0] if len(vim) > 0 else "",
            "ad": vim[1] if len(vim) > 1 else "",
            "pd": vim[2] if len(vim) > 2 else "",
            "sambandha_present": bool(p_inter.get("sambandha_present")),
            "convergence": d_act.get("convergence", "MODERATE"),
        },
        "timing_windows": []
        if event.get("timing_assessment", {}).get("status") == "WITHHELD"
        else timing_windows,
        "practical_considerations": {
            "en": cfg["checklist_en"],
            "hi": cfg["checklist_hi"],
        },
        "confidence": {
            "calculation": None,
            "birth_time": round(min_bt, 4),
            "interpretation_evidence": None,
            "calibrated": False,
        },
        "judgement_framework": judgement_framework or {},
        "contradiction_resolution": contradiction_resolution
        or {
            "supporting_count": len(supporting),
            "qualifying_count": len(qualifying),
            "balance": ("BALANCED" if qualifying else "SUPPORTIVE")
            if supporting
            else ("CAUTIONARY" if qualifying else "INSUFFICIENT"),
        },
        "summary": {"en": summary_en, "hi": summary_hi},
    }
