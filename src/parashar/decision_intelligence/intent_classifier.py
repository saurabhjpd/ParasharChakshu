"""Sprint 5.1: Bilingual Question Intent, Domain & Safety Classifier."""

from __future__ import annotations

import re
from typing import Any

_R03_RESTRICTED_RE = re.compile(
    r"\b(die|death|lifespan|cancer|diagnos|disease|pregnant|pregnancy|miscarriage|fertility|boy or girl)\b",
    re.IGNORECASE,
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
        "marriage_timing",
        "relationships",
        ("when will i marry", "when will i get married", "marriage timing", "विवाह कब", "शादी कब"),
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
