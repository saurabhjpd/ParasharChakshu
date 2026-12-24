"""V20: Professional Bilingual (EN/HI) Prediction Synthesis Composer.

Produces clean, human-readable English and Hindi summaries from unified_synthesis outputs
without raw enum codes leaking into Hindi prose.
"""

from __future__ import annotations

from typing import Any

_TIER_LABELS: dict[str, tuple[str, str]] = {
    "FULL_CONFLUENCE_CONFIRMED": ("Strong alignment (Natal + Varga + Dasha + Double Transit)", "मजबूत समन्वय (जन्म कुंडली + वर्ग + दशा + दोहरा गोचर)"),
    "DASHA_PLUS_DOUBLE_TRANSIT": ("Active timing (Dasha + Double Transit)", "सक्रिय समय (दशा + दोहरा गोचर)"),
    "DASHA_PLUS_VARGA_CONFIRMED": ("Confirmed active period (Dasha + Varga)", "पुष्ट सक्रिय अवधि (दशा + वर्ग पुष्टि)"),
    "DASHA_ACTIVE": ("Active Dasha indication", "सक्रिय दशा संकेत"),
    "NATAL_PLUS_VARGA": ("Natal potential confirmed by divisional chart (timing unconfirmed)", "वर्ग कुंडली से पुष्ट जन्मगत संभावना (समय अभी अपुष्ट)"),
    "NATAL_ONLY": ("Natal tendency only (timing unconfirmed)", "केवल जन्मगत प्रवृत्ति (समय अभी अपुष्ट)"),
    "CONFLICTING_SIGNALS": ("Mixed / conflicting classical signals — balanced approach advised", "मिश्रित / परस्पर विरोधी शास्त्रीय संकेत — संतुलित निर्णय उचित"),
    "INSUFFICIENT_DATA": ("Insufficient event-specific evidence", "पर्याप्त घटना-विशेष प्रमाण उपलब्ध नहीं"),
}

_CAP_HI = {
    "FULL": "पूर्ण क्षमता",
    "MODERATE": "मध्यम क्षमता",
    "QUARTER": "सीमित (चतुर्थांश) क्षमता",
    "MINIMAL": "अल्प क्षमता",
    "DORMANT": "सुप्त / अत्यंत अल्प क्षमता",
    "UNAVAILABLE": "अनुपलब्ध",
}

_VARGA_HI = {
    "CONFIRMS": "पुष्टि करता है",
    "QUALIFIES": "आंशिक रूप से संशोधित करता है",
    "CONTRADICTS": "विरोधी संकेत देता है",
    "CONFIRMS_CAUTION": "सतर्कता की पुष्टि करता है",
    "UNSTABLE": "जन्म-समय के प्रति अस्थिर",
    "STABILITY_UNAVAILABLE": "स्थिरता आँकड़ा अनुपलब्ध",
    "D1_UNAVAILABLE": "मूल कुंडली आधार अनुपलब्ध",
    "UNAVAILABLE": "उपलब्ध नहीं",
}


def compose_bilingual_prediction(synthesis: dict[str, Any]) -> dict[str, Any]:
    """Render EN/HI prediction cards from a unified_synthesis record with zero raw Hindi enums."""
    lbl = synthesis.get("label") or {}
    en_title = str(lbl.get("en") or synthesis.get("event") or "Event")
    hi_title = str(lbl.get("hi") or en_title)
    tier = str(synthesis.get("synthesis_tier") or "INSUFFICIENT_DATA")
    tier_en, tier_hi = _TIER_LABELS.get(tier, _TIER_LABELS["INSUFFICIENT_DATA"])
    cap = str(synthesis.get("capacity_tier") or "UNAVAILABLE")
    v_st = str(synthesis.get("varga_status") or "UNAVAILABLE")
    period = synthesis.get("active_period") or {}
    p_str = "/".join(str(period.get(k) or "—") for k in ("md", "ad", "pd"))
    hindi = dict(zip("SU MO MA ME JU VE SA RA KE".split(),
                     "सूर्य चन्द्र मंगल बुध गुरु शुक्र शनि राहु केतु".split(), strict=True))
    hi_period = "/".join(hindi.get(str(period.get(k)), "—") for k in ("md", "ad", "pd"))
    transit = synthesis.get("transit_timing") or {}
    t_reason = str(transit.get("reason") or "")

    en_body = (
        f"{en_title} ({p_str}): {tier_en}. "
        f"Planetary delivery capacity: {cap.lower()}. "
        f"Divisional chart: {v_st.replace('_', ' ').lower()}. "
        f"{t_reason}"
    ).strip()
    hi_body = (
        f"{hi_title} ({hi_period}): {tier_hi}। "
        f"ग्रह की फल-प्रदान क्षमता: {_CAP_HI.get(cap, 'अनुपलब्ध')}। "
        f"वर्ग कुंडली स्थिति: {_VARGA_HI.get(v_st, 'उपलब्ध नहीं')}।"
    )
    return {
        "event": synthesis.get("event"),
        "synthesis_tier": tier,
        "title": {"en": en_title, "hi": hi_title},
        "summary": {"en": en_body, "hi": hi_body},
        "honest_disclaimer": {
            "en": "Traditional classical interpretation; not yet empirically validated or SME-approved.",
            "hi": "यह पारंपरिक शास्त्रीय व्याख्या है; अभी स्वतंत्र ऐतिहासिक परीक्षण व विशेषज्ञ स्वीकृति लंबित है।",
        },
        "affects_score": False,
    }
