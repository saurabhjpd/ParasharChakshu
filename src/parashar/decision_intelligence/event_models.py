"""V5 Dedicated 20-Event Judgement Pathways (Priority Group A + Group B)."""

from __future__ import annotations

from typing import Any

TWENTY_EVENTS: tuple[tuple[str, str, str, str, tuple[str, ...], str], ...] = (
    # Priority Group A
    ("employment", "A", "Employment", "रोज़गार / नौकरी", ("career",), "D10"),
    ("promotion", "A", "Promotion", "पदोन्नति", ("career", "public_status"), "D10"),
    ("job_change", "A", "Job Change", "कार्य परिवर्तन", ("career", "foreign_travel"), "D10"),
    (
        "career_setbacks",
        "A",
        "Career Setbacks",
        "कार्यक्षेत्र में बाधा",
        ("career", "legal_disputes"),
        "D10",
    ),
    ("financial_gain", "A", "Financial Gain", "धन लाभ", ("finance",), "D2"),
    ("financial_pressure", "A", "Financial Pressure", "आर्थिक दबाव", ("finance",), "D2"),
    ("marriage_opportunity", "A", "Marriage Opportunity", "विवाह का अवसर", ("marriage",), "D9"),
    (
        "relationship_difficulties",
        "A",
        "Relationship Difficulties",
        "संबंधों में तनाव",
        ("marriage", "relationships"),
        "D9",
    ),
    ("property_acquisition", "A", "Property Acquisition", "संपत्ति प्राप्ति", ("property",), "D4"),
    ("foreign_travel", "A", "Foreign Travel", "विदेश यात्रा", ("foreign_travel",), "D9"),
    # Priority Group B
    ("business_establishment", "B", "Business Establishment", "व्यापार प्रारंभ", ("business",), "D10"),
    (
        "business_expansion",
        "B",
        "Business Expansion",
        "व्यापार विस्तार",
        ("business", "finance"),
        "D10",
    ),
    ("debt_repayment", "B", "Debt Repayment", "ऋण मुक्ति", ("finance", "legal_disputes"), "D2"),
    ("higher_education", "B", "Higher Education", "उच्च शिक्षा", ("education",), "D24"),
    (
        "foreign_settlement",
        "B",
        "Foreign Settlement",
        "विदेश प्रवास / बसावट",
        ("foreign_travel", "property"),
        "D9",
    ),
    ("vehicle_acquisition", "B", "Vehicle Acquisition", "वाहन सुख", ("property",), "D4"),
    (
        "family_responsibilities",
        "B",
        "Family Responsibilities",
        "पारिवारिक दायित्व",
        ("family",),
        "D4",
    ),
    (
        "professional_recognition",
        "B",
        "Professional Recognition",
        "व्यावसायिक सम्मान",
        ("public_status", "career"),
        "D10",
    ),
    (
        "spiritual_development",
        "B",
        "Spiritual Development",
        "आध्यात्मिक उन्नति",
        ("spiritual_growth",),
        "D20",
    ),
    ("relocation", "B", "Relocation", "स्थान परिवर्तन", ("property", "foreign_travel"), "D4"),
)

_CAUTION_EVENTS = frozenset(
    {
        "career_setbacks",
        "financial_pressure",
        "relationship_difficulties",
        "family_responsibilities",
    }
)


def evaluate_20_events(domain_judgements: dict[str, Any]) -> dict[str, Any]:
    """Compute dedicated event-level states from 15-domain evidence graphs."""
    doms = domain_judgements.get("domains") or {}
    period = domain_judgements.get("active_period") or {}
    events: dict[str, dict[str, Any]] = {}
    for key, group, en_label, hi_label, src_domains, varga in TWENTY_EVENTS:
        sup: list[str] = []
        opp: list[str] = []
        canc: list[str] = []
        for dk in src_domains:
            d = doms.get(dk) or {}
            sup.extend(d.get("supporting_evidence") or ())
            opp.extend(d.get("opposing_evidence") or ())
            canc.extend(d.get("cancellations") or ())
        sup = list(dict.fromkeys(sup))
        opp = list(dict.fromkeys(opp))
        canc = list(dict.fromkeys(canc))

        if key in _CAUTION_EVENTS:
            if opp and sup:
                state = "MIXED"
            elif opp:
                state = "CAUTIONARY"
            else:
                state = "INSUFFICIENT_EVIDENCE"
        else:
            if sup and opp:
                state = "MIXED"
            elif sup and canc:
                state = "CONDITIONALLY_SUPPORTED"
            elif sup:
                state = "SUPPORTED"
            elif opp:
                state = "CAUTIONARY"
            else:
                state = "INSUFFICIENT_EVIDENCE"

        events[key] = {
            "event": key,
            "priority_group": group,
            "label": {"en": en_label, "hi": hi_label},
            "source_domains": list(src_domains),
            "varga": varga,
            "active_period": period,
            "state": state,
            "supporting_evidence": sup,
            "opposing_evidence": opp,
            "cancellations": canc,
            "affects_score": False,
        }
    return {"event_count": len(events), "events": events}
