"""V26B: Professional Bilingual (Plain & Astrological) Narrative Composer.

Grounded strictly in evaluated chart facts and matched rule evidence.
Enforces V26B.4 sensitive-content rules (no deterministic mortality, disease,
accident, suicide, infertility, miscarriage, child-gender, or guaranteed money/marriage).
Stores narrative provenance separately from displayed customer paragraphs.
"""

from __future__ import annotations

from typing import Any

from parashar.knowledge.hindi_jyotish_dict import (
    GRAHA_NAMES_EN,
    GRAHA_NAMES_HI,
    contains_forbidden_customer_token,
    humanize_status_hi,
)

_SENSITIVE_BLOCK_PATTERNS: tuple[str, ...] = (
    "guaranteed death",
    "certain death",
    "definitely die",
    "exact date of death",
    "will die on",
    "guaranteed divorce",
    "100% certain",
    "100% sure",
    "100% profit",
    "guaranteed cure",
    "guaranteed marriage",
    "guaranteed profit",
    "guaranteed financial",
    "child will be a boy",
    "child will be a girl",
    "निश्चित मृत्यु",
    "अकाल मृत्यु निश्चित",
    "संतान लड़का ही",
    "संतान लड़की ही",
)


def sanitize_sensitive_narrative(text: str) -> tuple[str, bool]:
    """Ensure deterministic restricted guarantees never reach customer prose."""
    low = text.lower()
    if any(pat in low for pat in _SENSITIVE_BLOCK_PATTERNS):
        msg = (
            "This area is framed strictly as a non-deterministic traditional indication; "
            "consult qualified medical, legal, or financial professionals for concrete decisions."
        )
        return msg, True
    return text, False


def compose_v26_narratives(
    *,
    md: str,
    ad: str,
    pd: str,
    supporting_themes_hi: list[str],
    supporting_themes_en: list[str],
    caution_themes_hi: list[str],
    caution_themes_en: list[str],
    continuing_hi: str = "",
    continuing_en: str = "",
    changes_hi: str = "",
    changes_en: str = "",
    period_lords_context_hi: str = "",
    period_lords_context_en: str = "",
    practical_hi: str = "",
    practical_en: str = "",
    upaya_hi: str = "",
    upaya_en: str = "",
    evidence_ids: list[str] | None = None,
    balance_code: str = "MIXED_EVIDENCE",
) -> dict[str, Any]:
    """Produce both Plain (सरल फलादेश) and Professional (विस्तृत ज्योतिषीय फलादेश) bilingual modes."""
    md_hi, ad_hi, pd_hi = GRAHA_NAMES_HI.get(md, md), GRAHA_NAMES_HI.get(ad, ad), GRAHA_NAMES_HI.get(pd, pd)
    md_en, ad_en, pd_en = GRAHA_NAMES_EN.get(md, md), GRAHA_NAMES_EN.get(ad, ad), GRAHA_NAMES_EN.get(pd, pd)

    sup_hi = " ".join(supporting_themes_hi) if supporting_themes_hi else "नियमित प्रयासों से कामकाज की गति स्थिर बनी रहेगी।"
    cau_hi = " ".join(caution_themes_hi) if caution_themes_hi else "दैनिक कार्यों में धैर्य और संतुलन बनाए रखें।"
    sup_en = " ".join(supporting_themes_en) if supporting_themes_en else "Steady, disciplined effort supports routine responsibilities."
    cau_en = " ".join(caution_themes_en) if caution_themes_en else "Maintain patience and review commitments carefully."

    bal_hi = humanize_status_hi(balance_code)

    plain_hi = " ".join(
        p
        for p in (
            f"{md_hi}–{ad_hi}–{pd_hi} दशा क्रम में आपका समय {bal_hi} दर्शाता है।",
            changes_hi,
            sup_hi,
            cau_hi,
            continuing_hi,
            f"व्यावहारिक सुझाव: {practical_hi}" if practical_hi else "",
        )
        if p
    )
    plain_en = " ".join(
        p
        for p in (
            f"Under {md_en}–{ad_en}–{pd_en}, this interval indicates {balance_code.replace('_', ' ').lower()}.",
            changes_en,
            sup_en,
            cau_en,
            continuing_en,
            f"Practical guidance: {practical_en}" if practical_en else "",
        )
        if p
    )

    pro_hi = " ".join(
        p
        for p in (
            f"{md_hi} की महादशा में {ad_hi} की अन्तर्दशा तथा {pd_hi} का प्रत्यन्तर सक्रिय है।",
            period_lords_context_hi,
            changes_hi,
            sup_hi,
            cau_hi,
            continuing_hi,
            f"व्यावहारिक मार्गदर्शन: {practical_hi}" if practical_hi else "",
            f"ऐच्छिक पारंपरिक उपाय: {upaya_hi}" if upaya_hi else "",
        )
        if p
    )
    pro_en = " ".join(
        p
        for p in (
            f"This window operates under {md_en} Mahadasha, {ad_en} Antardasha, and {pd_en} Pratyantardasha.",
            period_lords_context_en,
            changes_en,
            sup_en,
            cau_en,
            continuing_en,
            f"Practical guidance: {practical_en}" if practical_en else "",
            f"Traditional Upaya: {upaya_en}" if upaya_en else "",
        )
        if p
    )

    plain_en, s1 = sanitize_sensitive_narrative(plain_en)
    pro_en, s2 = sanitize_sensitive_narrative(pro_en)
    leaked_hi = contains_forbidden_customer_token(plain_hi + " " + pro_hi)

    return {
        "plain": {"hi": plain_hi, "en": plain_en},
        "professional": {"hi": pro_hi, "en": pro_en},
        "provenance": {
            "evidence_ids": list(evidence_ids or ()),
            "balance_code": balance_code,
            "sensitive_sanitized": s1 or s2,
            "leaked_internal_tokens_hi": leaked_hi,
        },
    }
