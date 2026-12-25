"""V35.1: Traceable end-to-end evidence graph for classical predictions."""

from __future__ import annotations

from typing import Any


def build_evidence_graph(
    rules: list[dict[str, Any]],
    evaluations: list[dict[str, Any]],
) -> dict[str, Any]:
    """Build Source -> Passage -> Clause -> Fact -> Outcome -> Domain -> Event trace."""
    r_map = {str(r.get("rule_id")): r for r in rules}
    nodes: list[dict[str, Any]] = []
    supporting_ids: list[str] = []
    opposing_ids: list[str] = []

    for ev in evaluations:
        rid = str(ev.get("rule_id") or "")
        rule = r_map.get(rid) or {}
        src = rule.get("source") or {}
        st = ev.get("state")
        for out in ev.get("activated_outcomes") or []:
            direction = str(out.get("direction") or "NEUTRAL")
            if st == "MATCH":
                if direction == "SUPPORT" and rid not in supporting_ids:
                    supporting_ids.append(rid)
                elif direction == "CAUTION" and rid not in opposing_ids:
                    opposing_ids.append(rid)
            nodes.append({
                "source_book": src.get("book_id"),
                "passage_id": src.get("passage_id"),
                "rule_id": rid,
                "state": st,
                "outcome_id": out.get("outcome_id"),
                "domain": out.get("domain"),
                "event_keys": list(out.get("event_keys") or []),
                "direction": direction,
                "condition_trace": ev.get("trace") or [],
            })
    return {
        "nodes": nodes,
        "supporting_source_ids": supporting_ids,
        "opposing_source_ids": opposing_ids,
    }
