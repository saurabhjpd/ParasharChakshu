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


def _period_level(period: dict[str, Any] | None) -> str:
    if not isinstance(period, dict):
        return "UNKNOWN"
    if period.get("pd"):
        return "PD"
    if period.get("ad"):
        return "AD"
    if period.get("md"):
        return "MD"
    return "UNKNOWN"


def evaluate_20_events(
    domain_judgements: dict[str, Any],
    *,
    matrix: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Separate active Dasha evidence, natal classical evidence, and Baladi capacity context."""
    doms = domain_judgements.get("domains") or {}
    varga_conc = domain_judgements.get("varga_concordance") or {}
    period = domain_judgements.get("active_period") or {}
    matrix_rows = (matrix or {}).get("rows") or ()
    active_dasha_matched = [
        r
        for r in matrix_rows
        if r.get("group") == "bphs_clause_v7" and r.get("status") == "MATCH"
    ]
    natal_classical_matched = [
        r
        for r in matrix_rows
        if r.get("group") == "bphs_classical_v9_v11" and r.get("status") == "MATCH"
    ]
    events: dict[str, dict[str, Any]] = {}
    for key, group, en_label, hi_label, src_domains, varga in TWENTY_EVENTS:
        signals: dict[str, dict[str, Any]] = {}
        natal: dict[str, dict[str, Any]] = {}
        mitigations: dict[str, dict[str, Any]] = {}
        active_clause_ev: list[dict[str, Any]] = []
        natal_clause_ev: list[dict[str, Any]] = []
        domain_cap_entries: list[dict[str, Any]] = []

        sup_dom_summary: list[dict[str, Any]] = []
        for dk in src_domains:
            d = doms.get(dk) or {}
            eb = d.get("evidence_balance")
            if isinstance(eb, dict):
                sup_dom_summary.append(
                    {
                        "domain": dk,
                        "support_count": eb.get("support_count", 0),
                        "caution_count": eb.get("caution_count", 0),
                        "mixed_count": eb.get("mixed_count", 0),
                        "net_evidence_delta": eb.get("net_evidence_delta", 0),
                        "balance_tier": eb.get("balance_tier", "INSUFFICIENT"),
                    }
                )
            cap = d.get("domain_capacity")
            if isinstance(cap, dict) and cap.get("capacity_tier") not in (None, "UNAVAILABLE"):
                domain_cap_entries.append(
                    {
                        "domain": dk,
                        "capacity_tier": cap.get("capacity_tier"),
                        "active_capacity_factor": cap.get("active_capacity_factor"),
                        "baladi_clause_ids": list(cap.get("baladi_clause_ids") or ()),
                        "baladi_states": dict(cap.get("baladi_states") or {}),
                    }
                )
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
                    "evidence_layer": "ACTIVE_DASHA",
                    "period_level": "MD_AD",
                    "source_verified": False,
                    "trigger": row.get("evaluation_trace"),
                }
                for c in d.get("targeted_cancellations", ()):
                    if c["original_rule_id"] == rid:
                        mitigations[c["cancellation_id"]] = {**c, "affected_outcome": oid}

        for r in active_dasha_matched:
            explicit_keys = r.get("event_keys") or ()
            if key in explicit_keys:
                app_period = r.get("applicable_period") or period
                plevel = _period_level(app_period)
                cid = r.get("clause_id") or r.get("rule_id")
                ev_item = {
                    "parent_passage_id": r.get("parent_passage"),
                    "clause_id": cid,
                    "outcome_id": r.get("outcome_id") or r.get("rule_id"),
                    "event_key": key,
                    "evidence_layer": "ACTIVE_DASHA",
                    "period_level": plevel,
                    "source_type": r.get("source_type"),
                    "direction": r.get("direction"),
                    "applicable_period": app_period,
                    "matched_conditions": r.get("conditions") or [],
                    "exceptions": r.get("exceptions") or [],
                    "cancellation": bool(r.get("exception_applied", False)),
                    "verification_status": r.get("verification") or "UNVERIFIED",
                    "domains": list(r.get("domains") or ()),
                    "affects_score": False,
                }
                active_clause_ev.append(ev_item)
                rid = str(ev_item["outcome_id"])
                signals[rid] = {
                    "outcome_id": rid,
                    "rule_id": rid,
                    "clause_id": cid,
                    "direction": ev_item["direction"],
                    "source_type": ev_item["source_type"],
                    "evidence_layer": "ACTIVE_DASHA",
                    "period_level": plevel,
                    "applicable_period": app_period,
                    "source_verified": False,
                    "trigger": r.get("evaluation_trace"),
                }

        for r in natal_classical_matched:
            # Section 10: require EXPLICIT source-supported event_keys mapping;
            # never attach general career/finance support to arbitrary events by domain overlap.
            explicit_keys = r.get("event_keys") or ()
            if key in explicit_keys:
                natal_clause_ev.append(
                    {
                        "parent_passage_id": r.get("parent_passage"),
                        "clause_id": r.get("clause_id") or r.get("rule_id"),
                        "outcome_id": r.get("outcome_id") or r.get("rule_id"),
                        "event_key": key,
                        "evidence_layer": "NATAL_CLASSICAL",
                        "period_level": "NATAL",
                        "source_type": r.get("source_type"),
                        "direction": r.get("direction"),
                        "applicable_period": r.get("applicable_period") or {"md": None, "ad": None, "pd": None},
                        "matched_conditions": r.get("conditions") or [],
                        "exceptions": r.get("exceptions") or [],
                        "cancellation": bool(r.get("exception_applied", False)),
                        "verification_status": r.get("verification") or "UNVERIFIED",
                        "domains": list(r.get("domains") or ()),
                        "affects_score": False,
                    }
                )

        clause_ev = active_clause_ev + natal_clause_ev
        sup = [rid for rid, r in signals.items() if r["direction"] == "SUPPORT"]
        opp = [rid for rid, r in signals.items() if r["direction"] == "CAUTION"]
        n_sup = [x for x in natal_clause_ev if x.get("direction") == "SUPPORT"]
        n_opp = [x for x in natal_clause_ev if x.get("direction") == "CAUTION"]
        natal_state = (
            "MIXED"
            if (n_sup and n_opp)
            else ("SUPPORTED" if n_sup else ("CAUTIONARY" if n_opp else "NONE"))
        )
        activation_state = "ACTIVE_PERIOD_EVIDENCE" if (sup or opp) else "TIMING_UNCONFIRMED"
        conflict_state = (
            "CONFLICTING"
            if ((sup and opp) or (n_sup and n_opp) or (sup and n_opp) or (opp and n_sup))
            else "NONE"
        )
        # Aggregate Baladi planetary capacity across source domains (qualitative only)
        if domain_cap_entries:
            avg_cap = sum(
                float(x["active_capacity_factor"] or 0.0) for x in domain_cap_entries
            ) / len(domain_cap_entries)
            if avg_cap >= 0.75:
                cap_tier = "FULL"
            elif avg_cap >= 0.45:
                cap_tier = "MODERATE"
            elif avg_cap >= 0.20:
                cap_tier = "QUARTER"
            elif avg_cap > 0.0:
                cap_tier = "MINIMAL"
            else:
                cap_tier = "DORMANT"
            cap_note = (
                f"Baladi capacity across {', '.join(src_domains)}: {cap_tier} "
                f"(mean factor {avg_cap:.2f})."
            )
        else:
            avg_cap = None
            cap_tier = "UNAVAILABLE"
            cap_note = "Baladi Avastha capacity modifiers not present in matrix."

        low_cap = cap_tier in ("MINIMAL", "DORMANT")
        if sup and opp:
            state = "MIXED"
            final_event_state = "MIXED_PERIOD_EVIDENCE"
            decision_reason = (
                f"Both supporting ({len(sup)}) and cautionary ({len(opp)}) active-period rules "
                f"matched; natal state is {natal_state}."
            )
        elif sup:
            state = "SUPPORTED"
            final_event_state = (
                "SUPPORTED_ACTIVE_PERIOD_LOW_CAPACITY" if low_cap else "SUPPORTED_ACTIVE_PERIOD"
            )
            decision_reason = (
                f"{len(sup)} active-period supporting rule(s) matched"
                + (
                    f" with {len(n_sup)} natal supporting record(s)"
                    if n_sup
                    else ""
                )
                + (f"; constrained by {cap_tier} Baladi capacity." if low_cap else ".")
            )
        elif opp:
            state = "CAUTIONARY"
            final_event_state = (
                "CAUTIONARY_ACTIVE_PERIOD_LOW_CAPACITY" if low_cap else "CAUTIONARY_ACTIVE_PERIOD"
            )
            decision_reason = (
                f"{len(opp)} active-period cautionary rule(s) matched"
                + (
                    f" with {len(n_opp)} natal cautionary record(s)"
                    if n_opp
                    else ""
                )
                + (f"; moderated by {cap_tier} Baladi capacity." if low_cap else ".")
            )
        elif n_sup and n_opp:
            state = "MIXED_NATAL_POTENTIAL"
            final_event_state = "MIXED_NATAL_POTENTIAL_TIMING_UNCONFIRMED"
            decision_reason = (
                f"Natal classical evidence has {len(n_sup)} supporting and {len(n_opp)} "
                "cautionary record(s); no active-period rule matched to confirm timing."
            )
        elif n_sup:
            state = "NATAL_POTENTIAL"
            final_event_state = (
                "NATAL_POTENTIAL_LOW_CAPACITY_TIMING_UNCONFIRMED"
                if low_cap
                else "NATAL_POTENTIAL_TIMING_UNCONFIRMED"
            )
            decision_reason = (
                f"{len(n_sup)} classical natal supporting record(s) matched; "
                "no active-period rule matched to confirm timing."
                + (f" Delivery capacity is {cap_tier}." if low_cap else "")
            )
        elif n_opp:
            state = "NATAL_CAUTION"
            final_event_state = (
                "NATAL_CAUTION_LOW_CAPACITY_TIMING_UNCONFIRMED"
                if low_cap
                else "NATAL_CAUTION_TIMING_UNCONFIRMED"
            )
            decision_reason = (
                f"{len(n_opp)} classical natal cautionary record(s) matched; "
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
            "varga_confirmation": varga_conc.get(
                varga,
                {
                    "varga": varga,
                    "status": "UNAVAILABLE",
                    "confidence": None,
                    "stability_known": False,
                    "reason": f"No varga concordance entry supplied for {varga}.",
                },
            ),
            "active_period": period,
            "state": state,
            "natal_state": natal_state,
            "activation_state": activation_state,
            "conflict_state": conflict_state,
            "effective_capacity_tier": cap_tier,
            "capacity_context": {
                "capacity_tier": cap_tier,
                "mean_capacity_factor": round(avg_cap, 3) if avg_cap is not None else None,
                "domains": domain_cap_entries,
                "note": cap_note,
            },
            "final_event_state": final_event_state,
            "decision_reason": decision_reason,
            "supporting_evidence": sup,
            "opposing_evidence": opp,
            "supporting_domain_evidence_summary": sup_dom_summary,
            "period_evidence": list(signals.values()),
            "active_clause_evidence": active_clause_ev,
            "natal_clause_evidence": natal_clause_ev,
            "clause_event_evidence": clause_ev,
            "natal_context": list(natal.values()),
            "evidence_scope": (
                "ACTIVE_DASHA"
                if (active_clause_ev or any(s.get("period_level") == "MD_AD" for s in signals.values()))
                else ("NATAL_CLASSICAL" if natal_clause_ev else "NO_EVENT_SPECIFIC_PERIOD_EVIDENCE")
            ),
            "cancellations": list(dict.fromkeys(c["planet"] for c in mitigations.values())),
            "targeted_cancellations": list(mitigations.values()),
            "affects_score": False,
        }
    return {"event_count": len(events), "events": events}
