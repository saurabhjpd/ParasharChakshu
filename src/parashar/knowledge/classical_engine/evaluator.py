"""V29-V35 strict 8-state classical rule evaluator (zero eval())."""

from __future__ import annotations

from typing import Any

from parashar.knowledge.classical_engine.fact_adapter import whole_sign_house


def _compare(actual: Any, op: str, expected: Any) -> str:
    if op == "EXISTS":
        return "MATCH" if (actual is not None) == bool(expected) else "NO_MATCH"
    if actual is None:
        return "UNKNOWN"
    if op == "EQ":
        return "MATCH" if actual == expected else "NO_MATCH"
    if op == "NEQ":
        return "MATCH" if actual != expected else "NO_MATCH"
    if op == "IN":
        return "MATCH" if actual in expected else "NO_MATCH"
    if op == "NOT_IN":
        return "MATCH" if actual not in expected else "NO_MATCH"
    if op == "GT":
        return "MATCH" if actual > expected else "NO_MATCH"
    if op == "GTE":
        return "MATCH" if actual >= expected else "NO_MATCH"
    if op == "LT":
        return "MATCH" if actual < expected else "NO_MATCH"
    if op == "LTE":
        return "MATCH" if actual <= expected else "NO_MATCH"
    if op == "BETWEEN":
        lo, hi = expected[0], expected[1]
        return "MATCH" if lo <= actual <= hi else "NO_MATCH"
    return "UNSUPPORTED"


def _resolve_leaf_value(node: dict[str, Any], facts: dict[str, Any]) -> tuple[Any, str | None]:
    """Resolve leaf attribute/predicate from canonical facts; return (value, error_state)."""
    attr = str(node.get("attribute") or node.get("predicate") or "").upper()
    planet = str(node.get("planet") or "").upper()
    ref = str(node.get("reference") or "LAGNA").upper()
    p_map = facts.get("planets") or {}
    per = facts.get("period") or {}

    if attr in ("LAGNA", "ASCENDANT"):
        return facts.get("lagna"), None
    if attr == "MAHADASHA":
        return per.get("md"), None
    if attr == "ANTARDASHA":
        return per.get("ad"), None
    if attr == "PRATYANTARDASHA":
        return per.get("pd"), None
    if attr == "PERIOD_PHASE":
        return per.get("phase"), None
    if attr in ("HOUSE_LORD_PLACEMENT", "HOUSE_LORD"):
        h = int(node.get("house") or 0)
        lord = (facts.get("house_lords") or {}).get(h)
        if not lord:
            return None, None
        if attr == "HOUSE_LORD":
            return lord, None
        return (p_map.get(lord) or {}).get("house_from_lagna"), None

    # Unsupported predicates fail explicitly
    if attr in ("BHAVA_BALA", "VIMSHOPAKA", "VAISHESHIKAMSHA"):
        return None, "UNSUPPORTED"

    pinfo = p_map.get(planet)
    if pinfo is None:
        return None, None

    if attr in ("HOUSE", "HOUSE_FROM_LAGNA", "HOUSE_FROM_MOON", "HOUSE_FROM_SUN", "HOUSE_FROM_MD", "HOUSE_FROM_AD", "HOUSE_FROM_PLANET"):
        if attr == "HOUSE_FROM_MOON" or ref == "MOON":
            return pinfo.get("house_from_moon"), None
        if attr == "HOUSE_FROM_SUN" or ref == "SUN":
            return pinfo.get("house_from_sun"), None
        if attr == "HOUSE_FROM_MD" or ref == "MD":
            return pinfo.get("house_from_md"), None
        if attr == "HOUSE_FROM_AD" or ref == "AD":
            return pinfo.get("house_from_ad"), None
        if attr == "HOUSE_FROM_PLANET" or (ref not in ("LAGNA", "MOON", "SUN", "MD", "AD") and ref in p_map):
            ref_s = (p_map.get(ref) or {}).get("sign")
            return whole_sign_house(pinfo.get("sign"), ref_s), None
        return pinfo.get("house_from_lagna"), None

    if attr in ("SIGN", "D1"):
        return pinfo.get("sign"), None
    if attr == "D9":
        return pinfo.get("d9_sign"), None
    if attr.startswith("D") and attr[1:].isdigit():
        v_map = (facts.get("vargas") or {}).get(attr)
        if not v_map or planet not in v_map:
            return None, None
        return v_map[planet], None
    if attr == "DIGNITY":
        return pinfo.get("dignity"), None
    if attr == "EXALTED":
        return (pinfo.get("dignity") == "EXALTED") if pinfo.get("dignity") else None, None
    if attr == "DEBILITATED":
        return (pinfo.get("dignity") == "DEBILITATED") if pinfo.get("dignity") else None, None
    if attr == "OWN_SIGN":
        return (pinfo.get("dignity") == "OWN") if pinfo.get("dignity") else None, None
    if attr == "SIGN_LORD":
        return pinfo.get("sign_lord"), None
    if attr == "SIGN_RELATIONSHIP":
        return pinfo.get("sign_relationship"), None
    if attr == "COMBUST":
        return pinfo.get("combust"), None
    if attr == "RETROGRADE":
        return pinfo.get("retrograde"), None
    if attr == "VARGOTTAMA":
        return pinfo.get("vargottama"), None
    if attr in ("STRENGTH", "SHADBALA"):
        return pinfo.get("shadbala_rupas"), None
    if attr == "BENEFIC_CONJUNCTION":
        return pinfo.get("benefic_conjunction"), None
    if attr == "MALEFIC_CONJUNCTION":
        return pinfo.get("malefic_conjunction"), None
    if attr == "BENEFIC_ASPECT":
        return pinfo.get("benefic_aspect"), None
    if attr == "MALEFIC_ASPECT":
        return pinfo.get("malefic_aspect"), None
    if attr == "TEMPORAL_RELATIONSHIP":
        return pinfo.get("temporal_relationship"), None
    if attr == "COMPOUND_RELATIONSHIP":
        return pinfo.get("compound_relationship"), None
    if attr == "PLANETARY_WAR":
        return pinfo.get("planetary_war"), None
    if attr == "RASHI_DRISHTI":
        return pinfo.get("rashi_drishti_by"), None
    if attr == "ARGALA":
        return pinfo.get("has_argala"), None
    return None, "UNSUPPORTED"


def evaluate_node(node: dict[str, Any] | None, facts: dict[str, Any]) -> tuple[str, list[dict[str, Any]]]:
    """Evaluate a condition tree with decisive ALL/ANY short-circuiting."""
    if node is None:
        return "REFERENCE_ONLY", []
    op = str(node.get("operator") or "").upper()
    if op == "ALL":
        states: list[str] = []
        traces: list[dict[str, Any]] = []
        for ch in node.get("children") or []:
            st, tr = evaluate_node(ch, facts)
            states.append(st)
            traces.extend(tr)
        if "NO_MATCH" in states:
            return "NO_MATCH", traces
        if "INVALID" in states:
            return "INVALID", traces
        if "UNSUPPORTED" in states:
            return "UNSUPPORTED", traces
        if "UNKNOWN" in states:
            return "UNKNOWN", traces
        return "MATCH", traces
    if op == "ANY":
        states = []
        traces = []
        for ch in node.get("children") or []:
            st, tr = evaluate_node(ch, facts)
            states.append(st)
            traces.extend(tr)
        if "MATCH" in states:
            return "MATCH", traces
        if "INVALID" in states:
            return "INVALID", traces
        if "UNSUPPORTED" in states:
            return "UNSUPPORTED", traces
        if "UNKNOWN" in states:
            return "UNKNOWN", traces
        return "NO_MATCH", traces
    if op == "NOT":
        child = node.get("child") or (node.get("children") or [None])[0]
        if child is None:
            return "INVALID", []
        st, tr = evaluate_node(child, facts)
        if st == "MATCH":
            return "NO_MATCH", tr
        if st == "NO_MATCH":
            return "MATCH", tr
        return st, tr
    if op in ("AT_LEAST", "AT_MOST", "COUNT"):
        threshold = int(node.get("threshold") or 0)
        matched = 0
        unknowns = 0
        traces = []
        for ch in node.get("children") or []:
            st, tr = evaluate_node(ch, facts)
            traces.extend(tr)
            if st == "MATCH":
                matched += 1
            elif st in ("UNKNOWN", "UNSUPPORTED"):
                unknowns += 1
        if op == "AT_LEAST":
            if matched >= threshold:
                return "MATCH", traces
            return ("UNKNOWN" if matched + unknowns >= threshold else "NO_MATCH"), traces
        if op == "AT_MOST":
            if matched > threshold:
                return "NO_MATCH", traces
            return ("UNKNOWN" if matched + unknowns > threshold else "MATCH"), traces
        if unknowns > 0:
            return "UNKNOWN", traces
        return ("MATCH" if matched == threshold else "NO_MATCH"), traces

    val, err = _resolve_leaf_value(node, facts)
    if err is not None:
        return err, [{"node": node, "actual": val, "state": err}]
    st = _compare(val, op, node.get("value"))
    return st, [{"node": node, "actual": val, "state": st}]


def evaluate_rule(rule: dict[str, Any], facts: dict[str, Any]) -> dict[str, Any]:
    """Evaluate a canonical V29-V35 rule against normalized chart facts."""
    rid = str(rule.get("rule_id") or "")
    # Period gating first
    per_spec = rule.get("period") or {}
    cur_per = facts.get("period") or {}
    for lvl in ("md", "ad", "pd"):
        req = per_spec.get(lvl)
        if req:
            act = cur_per.get(lvl)
            if act is None:
                return {"rule_id": rid, "state": "UNKNOWN", "reason": f"missing active {lvl}", "trace": []}
            if str(act).upper() != str(req).upper():
                return {"rule_id": rid, "state": "NOT_APPLICABLE", "reason": f"{lvl} mismatch", "trace": []}

    cond = rule.get("conditions")
    if cond is None:
        return {
            "rule_id": rid,
            "state": "REFERENCE_ONLY",
            "activated_outcomes": [],
            "withheld_outcomes": list(rule.get("outcomes") or []),
            "trace": [],
        }

    base_state, trace = evaluate_node(cond, facts)
    if base_state != "MATCH":
        return {
            "rule_id": rid,
            "state": base_state,
            "activated_outcomes": [],
            "withheld_outcomes": list(rule.get("outcomes") or []),
            "trace": trace,
        }

    # Check explicit exceptions & cancellations
    for exc in rule.get("exceptions") or []:
        est, etr = evaluate_node(exc, facts)
        trace.extend(etr)
        if est == "MATCH":
            return {
                "rule_id": rid,
                "state": "NO_MATCH",
                "reason": "explicit_exception_matched",
                "activated_outcomes": [],
                "withheld_outcomes": list(rule.get("outcomes") or []),
                "trace": trace,
            }
        if est == "UNKNOWN":
            return {
                "rule_id": rid,
                "state": "PARTIAL",
                "reason": "exception_status_unknown",
                "activated_outcomes": [],
                "withheld_outcomes": list(rule.get("outcomes") or []),
                "trace": trace,
            }

    for can in rule.get("cancellations") or []:
        cst, ctr = evaluate_node(can, facts)
        trace.extend(ctr)
        if cst == "MATCH":
            return {
                "rule_id": rid,
                "state": "NO_MATCH",
                "reason": "explicit_cancellation_matched",
                "activated_outcomes": [],
                "withheld_outcomes": list(rule.get("outcomes") or []),
                "trace": trace,
            }

    # Prevent signification-only outcomes from binding event triggers
    activated = [
        o for o in (rule.get("outcomes") or []) if not o.get("is_signification_only")
    ]
    withheld = [
        o for o in (rule.get("outcomes") or []) if o.get("is_signification_only")
    ]
    return {
        "rule_id": rid,
        "state": "MATCH",
        "activated_outcomes": activated,
        "withheld_outcomes": withheld,
        "trace": trace,
    }
