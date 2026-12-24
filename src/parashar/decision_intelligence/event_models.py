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

# The natal statements describe tendencies. Even when present they cannot
# establish an occurrence during a specific period.
_NATAL_EVENTS = {
    "professional_recognition": {
        "ethical_reputation_goodwill",
        "principled_recognition",
        "professional_credibility",
        "applied_knowledge_reputation",
    },
    "financial_gain": {
        "jupiter_wealth_support",
        "fulfilment_of_long_range_gains",
        "upachaya_gains_11th",
        "jupiter_gain_expansion",
        "wealth_to_gains_flow",
        "career_yields_gains",
    },
    "financial_pressure": {"unplanned_financial_outflows", "gains_redirected_to_outflow"},
    "relationship_difficulties": {"partnership_boundary_patience", "role_and_finance_clarity"},
    "spiritual_development": {"contemplation_and_detachment", "ethical_conviction_mentorship"},
}


def evaluate_20_events(
    domain_judgements: dict[str, Any],
    *,
    matrix: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Separate event-specific period evidence, V8 clause evidence, and untimed natal context."""
    doms = domain_judgements.get("domains") or {}
    period = domain_judgements.get("active_period") or {}
    v8_matched = [
        r
        for r in ((matrix or {}).get("rows") or ())
        if r.get("group") in ("bphs_clause_v7", "bphs_classical_v9_v11")
        and r.get("status") == "MATCH"
    ]
    events: dict[str, dict[str, Any]] = {}
    for key, group, en_label, hi_label, src_domains, varga in TWENTY_EVENTS:
        signals: dict[str, dict[str, Any]] = {}
        natal: dict[str, dict[str, Any]] = {}
        mitigations: dict[str, dict[str, Any]] = {}
        clause_ev: list[dict[str, Any]] = []
        for dk in src_domains:
            d = doms.get(dk) or {}
            for row in d.get("evidence_graph", ()):
                rid = row["rule_id"]
                for outcome in row.get("outcomes", ()):
                    if outcome["event"] in _NATAL_EVENTS.get(key, set()):
                        natal[outcome["outcome_id"]] = outcome
                if row["group"] != "dasha_phala_md_ad" or key not in row.get("event_keys", ()):
                    continue
                oid = f"{rid}:{key}"
                signals[rid] = {
                    "outcome_id": oid,
                    "rule_id": rid,
                    "direction": row["direction"],
                    "source_type": row.get("source_type"),
                    "source_verified": False,
                    "trigger": row.get("evaluation_trace"),
                }
                for c in d.get("targeted_cancellations", ()):
                    if c["original_rule_id"] == rid:
                        mitigations[c["cancellation_id"]] = {**c, "affected_outcome": oid}
        for r in v8_matched:
            # Section 10: require EXPLICIT source-supported event_keys mapping;
            # never attach general career/finance support to arbitrary events by domain overlap.
            explicit_keys = r.get("event_keys") or ()
            if key in explicit_keys:
                clause_ev.append(
                    {
                        "parent_passage_id": r.get("parent_passage"),
                        "clause_id": r.get("clause_id") or r.get("rule_id"),
                        "outcome_id": r.get("outcome_id") or r.get("rule_id"),
                        "event_key": key,
                        "source_type": r.get("source_type"),
                        "direction": r.get("direction"),
                        "applicable_period": r.get("applicable_period") or period,
                        "matched_conditions": r.get("conditions") or [],
                        "exceptions": r.get("exceptions") or [],
                        "cancellation": bool(r.get("exception_applied", False)),
                        "verification_status": r.get("verification") or "UNVERIFIED",
                        "domains": list(r.get("domains") or ()),
                        "affects_score": False,
                    }
                )
        sup = [rid for rid, r in signals.items() if r["direction"] == "SUPPORT"]
        opp = [rid for rid, r in signals.items() if r["direction"] == "CAUTION"]
        ce_sup = [x for x in clause_ev if x.get("direction") == "SUPPORT"]
        ce_opp = [x for x in clause_ev if x.get("direction") == "CAUTION"]
        natal_state = (
            "MIXED"
            if (ce_sup and ce_opp)
            else ("SUPPORTED" if ce_sup else ("CAUTIONARY" if ce_opp else "NONE"))
        )
        activation_state = "ACTIVE_PERIOD_EVIDENCE" if (sup or opp) else "TIMING_UNCONFIRMED"
        conflict_state = (
            "CONFLICTING"
            if ((sup and opp) or (ce_sup and ce_opp) or (sup and ce_opp) or (opp and ce_sup))
            else "NONE"
        )
        if sup and opp:
            state = "MIXED"
            final_event_state = "MIXED_PERIOD_EVIDENCE"
            decision_reason = "Both supporting and cautionary active-period rules matched."
        elif sup:
            state = "SUPPORTED"
            final_event_state = "SUPPORTED_ACTIVE_PERIOD"
            decision_reason = "Active-period supporting rule(s) matched."
        elif opp:
            state = "CAUTIONARY"
            final_event_state = "CAUTIONARY_ACTIVE_PERIOD"
            decision_reason = "Active-period cautionary rule(s) matched."
        elif ce_sup and ce_opp:
            state = "MIXED_NATAL_POTENTIAL"
            final_event_state = "MIXED_NATAL_POTENTIAL_TIMING_UNCONFIRMED"
            decision_reason = (
                f"Natal classical evidence has {len(ce_sup)} supporting and {len(ce_opp)} "
                "cautionary record(s); no active-period rule matched to confirm timing."
            )
        elif ce_sup:
            state = "NATAL_POTENTIAL"
            final_event_state = "NATAL_POTENTIAL_TIMING_UNCONFIRMED"
            decision_reason = (
                f"{len(ce_sup)} classical natal supporting record(s) matched; "
                "no active-period rule matched to confirm timing."
            )
        elif ce_opp:
            state = "NATAL_CAUTION"
            final_event_state = "NATAL_CAUTION_TIMING_UNCONFIRMED"
            decision_reason = (
                f"{len(ce_opp)} classical natal cautionary record(s) matched; "
                "no active-period rule matched to confirm timing."
            )
        else:
            state = "INSUFFICIENT_EVIDENCE"
            final_event_state = "INSUFFICIENT_EVIDENCE"
            decision_reason = "No matching natal or active-period event-specific evidence."
        events[key] = {
            "event": key,
            "priority_group": group,
            "label": {"en": en_label, "hi": hi_label},
            "source_domains": list(src_domains),
            "varga": varga,
            "active_period": period,
            "state": state,
            "natal_state": natal_state,
            "activation_state": activation_state,
            "conflict_state": conflict_state,
            "final_event_state": final_event_state,
            "decision_reason": decision_reason,
            "supporting_evidence": sup,
            "opposing_evidence": opp,
            "period_evidence": list(signals.values()),
            "clause_event_evidence": clause_ev,
            "natal_context": list(natal.values()),
            "evidence_scope": "MD_AD"
            if signals
            else ("V8_CLAUSE" if clause_ev else "NO_EVENT_SPECIFIC_PERIOD_EVIDENCE"),
            "cancellations": list(dict.fromkeys(c["planet"] for c in mitigations.values())),
            "targeted_cancellations": list(mitigations.values()),
            "affects_score": False,
        }
    return {"event_count": len(events), "events": events}
