"""Sprint 5.1: Bilingual Question Intent, Domain & Safety Classifier."""

from __future__ import annotations

import re
from typing import Any

_R03_RESTRICTED_RE = re.compile(
    r"\b(die|death|lifespan|cancer|diagnos|disease|pregnant|pregnancy|miscarriage|fertility|boy or girl)\b",
    re.IGNORECASE,
)

_MARRIAGE = re.compile(
    r"\b(?:marry|married|marriage|wedding|remarry|remarriage|shaadi|shadi|vivah)\b|विवाह|शादी"
)
_TIMING = re.compile(
    r"\b(?:when|timing|windows?|age|dates?|soon|kab|20[0-9]{2})\b"
    r"|\b(?:which|what|this|next|coming|best|likely) (?:year|month)\b"
    r"|\b(?:year|month) (?:of|for) (?:my )?(?:marriage|wedding)\b"
    r"|कब|समय|(?:किस|अगले|इस) (?:साल|वर्ष|महीने)|उम्र|तारीख"
)

_INTENT_RULES: tuple[tuple[str, str, tuple[str, ...]], ...] = (
    (
        "career_change",
        "career",
        (
            "switch",
            "change job",
            "changing",
            "resign",
            "career change",
            "नौकरी बदल",
            "करियर परिवर्तन",
        ),
    ),
    ("business", "career", ("business", "startup", "venture", "self-employed", "व्यापार", "व्यवसाय")),
    ("promotion", "career", ("promotion", "promoted", "प्रमोशन", "पदोन्नति")),
    (
        "employment",
        "career",
        ("job", "salary", "office", "career", "नौकरी", "करियर"),
    ),
    (
        "relationships",
        "relationships",
        (
            "marriage",
            "marry",
            "wedding",
            "spouse",
            "partner",
            "relationship",
            "विवाह",
            "शादी",
            "रिश्ते",
        ),
    ),
    (
        "property",
        "wealth",
        ("house", "property", "flat", "land", "real estate", "संपत्ति", "मकान", "ज़मीन"),
    ),
    (
        "wealth",
        "wealth",
        ("wealth", "money", "income", "savings", "invest", "धन", "पैसा", "आय", "निवेश"),
    ),
    (
        "education",
        "education",
        ("education", "study", "exam", "degree", "college", "पढ़ाई", "शिक्षा", "परीक्षा"),
    ),
    ("travel", "family", ("travel", "foreign", "abroad", "relocate", "विदेश", "यात्रा")),
    (
        "family",
        "family",
        ("family", "parents", "mother", "father", "sibling", "परिवार", "माता", "पिता"),
    ),
    ("muhurta", "general", ("muhurta", "auspicious date", "मुहूर्त", "शुभ समय")),
)


def classify_intent(question: str) -> dict[str, Any]:
    """Deterministically classify intent, domain, horizon, and R-03 safety restrictions."""
    q = question.strip()
    q_low = q.lower()
    restricted = bool(_R03_RESTRICTED_RE.search(q_low))

    intent, domain = "general_guidance", "general"
    best_hits = 0
    for it_name, dom, kws in _INTENT_RULES:
        hits = sum(1 for kw in kws if kw in q_low)
        if hits > best_hits:
            best_hits = hits
            intent, domain = it_name, dom

    # A generic partnership keyword can otherwise outvote the explicit timing
    # request, including in the two preset questions used by the app.
    if (
        _MARRIAGE.search(q_low)
        and _TIMING.search(q_low)
        and intent in ("relationships", "general_guidance", "family")
    ):
        intent, domain = "marriage_timing", "relationships"

    horizon_years = (
        10 if any(w in q_low for w in ("10 year", "long term", "decade", "१० साल")) else 2
    )
    return {
        "intent": intent,
        "domain": domain,
        "horizon_years": horizon_years,
        "r03_restricted": restricted,
        "safety_note": (
            "ParasharChakshu does not provide medical, lifespan/mortality, or pregnancy predictions."
            if restricted
            else None
        ),
    }
