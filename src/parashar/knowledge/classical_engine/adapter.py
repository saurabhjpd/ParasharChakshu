"""V35 §19: Narrow, opt-in integration adapter for the classical knowledge engine."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from parashar.knowledge.classical_engine.conflict_resolver import (
    resolve_cross_book_conflicts,
)
from parashar.knowledge.classical_engine.evaluator import evaluate_rule
from parashar.knowledge.classical_engine.evidence_graph import build_evidence_graph
from parashar.knowledge.classical_engine.fact_adapter import build_fact_bundle
from parashar.knowledge.classical_engine.loader import load_rule_bundle
from parashar.knowledge.classical_engine.source_registry import check_source_availability


def evaluate_classical_overlay(
    *,
    lagna_sign: int | None,
    planets: list[dict[str, Any]],
    period: dict[str, str | None] | None = None,
    vargas: dict[str, dict[str, int]] | None = None,
    shadbala: dict[str, float] | None = None,
    rules_override: list[dict[str, Any]] | None = None,
    local_books_dir: Path | None = None,
    feature_enabled: bool = False,
) -> dict[str, Any]:
    """Opt-in classical engine adapter preserving BPHS scores & API compatibility."""
    availability = check_source_availability(local_books_dir)
    if not feature_enabled and rules_override is None:
        return {
            "enabled": False,
            "classical_source_availability": availability,
            "classical_passages": [],
            "classical_rule_evaluation": [],
            "classical_activated_outcomes": [],
            "classical_withheld_outcomes": [],
            "cross_book_evidence": {"nodes": [], "supporting_source_ids": [], "opposing_source_ids": []},
            "cross_book_conflicts": {"confirmations": [], "conflicts": [], "majority_voting_used": False},
            "classical_event_judgements": {},
            "classical_source_trace": [],
            "classical_review_status": {"sme_approved": 0, "affects_score": False},
        }

    bundle = None if rules_override is not None else load_rule_bundle()
    rules = rules_override if rules_override is not None else (bundle["rules"] if bundle else [])
    facts = build_fact_bundle(
        lagna_sign=lagna_sign,
        planets=planets,
        period=period,
        vargas=vargas,
        shadbala=shadbala,
    )

    evals: list[dict[str, Any]] = []
    activated_all: list[dict[str, Any]] = []
    withheld_all: list[dict[str, Any]] = []
    passages: list[str] = []
    event_judgements: dict[str, dict[str, list[str]]] = {}

    for rule in rules:
        src = rule.get("source") or {}
        if src.get("passage_id"):
            passages.append(str(src["passage_id"]))
        res = evaluate_rule(rule, facts)
        evals.append(res)
        for out in res.get("activated_outcomes") or []:
            item = {
                **out,
                "rule_id": rule.get("rule_id"),
                "book_id": src.get("book_id"),
                "qualifies": list(rule.get("qualifies") or ()),
                "reference_frame": rule.get("reference_frame"),
            }
            activated_all.append(item)
            for ek in out.get("event_keys") or ():
                bucket = event_judgements.setdefault(ek, {"support": [], "caution": [], "neutral": []})
                d_key = str(out.get("direction") or "NEUTRAL").lower()
                if d_key not in bucket:
                    d_key = "neutral"
                bucket[d_key].append(str(rule.get("rule_id")))
        for out in res.get("withheld_outcomes") or []:
            withheld_all.append({**out, "rule_id": rule.get("rule_id")})

    graph = build_evidence_graph(rules, evals)
    conflict_res = resolve_cross_book_conflicts(activated_all)
    return {
        "enabled": True,
        "classical_source_availability": availability,
        "classical_passages": passages,
        "classical_rule_evaluation": evals,
        "classical_activated_outcomes": activated_all,
        "classical_withheld_outcomes": withheld_all,
        "cross_book_evidence": graph,
        "cross_book_conflicts": conflict_res,
        "classical_event_judgements": event_judgements,
        "classical_source_trace": [
            {"rule_id": e["rule_id"], "state": e["state"], "trace": e.get("trace", [])}
            for e in evals
        ],
        "classical_review_status": {
            "sme_approved": 0,
            "production_enabled": False,
            "scoring_eligibility": False,
            "affects_score": False,
        },
    }
