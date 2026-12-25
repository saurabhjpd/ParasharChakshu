"""Unified Predictive Matching Matrix & Conflict Preservation Engine.

Evaluates Dasha-Phala conditional rules (all 81 MD-AD + 729 MD-AD-PD paths),
classical declarative rules (rules_*.json), and BPHS wave rules (bphs_waves/*.json)
against live chart facts without double-counting multi-clause conditions or
inventing numerical weights for unverified rules.
"""

from __future__ import annotations

import csv
import io
import json
from functools import lru_cache
from pathlib import Path
from typing import Any

from parashar.astrocore.kundali import Kundali
from parashar.decision_intelligence.dasha_phala import judgement_planets, match_passages
from parashar.knowledge.bphs_condition_map import (
    classify_bphs_rule,
    evaluate_bphs_wave_trace,
)
from parashar.knowledge.bphs_dasha_loader import (
    get_ad_pd_passage,
    get_mahadasha_passage,
    get_md_ad_passage,
)
from parashar.knowledge.classical_v9_v11 import evaluate_v9_v11_natal
from parashar.knowledge.corpus import evaluate_knowledge_bank
from parashar.knowledge.dasha_clause_evaluator import evaluate_period_clauses
from parashar.knowledge.dasha_phala import dasha_lagna_scenario

_BPHS_WAVES_DIR = Path(__file__).resolve().parent.parent / "knowledge" / "bphs_waves"


def _load_bphs_wave_rules() -> tuple[dict[str, Any], ...]:
    from parashar.knowledge.pg_backend_bridge import (
        active_backend_mode,
        active_release_code,
        pg_load_bphs_wave_rules,
        record_shadow_diff,
    )

    mode = active_backend_mode()
    if mode == "postgres":
        return pg_load_bphs_wave_rules(active_release_code())
    rows = _load_json_waves()
    if mode == "shadow":
        pg_rows = pg_load_bphs_wave_rules(active_release_code())
        record_shadow_diff("matrix._load_bphs_wave_rules", len(rows), len(pg_rows))
    return rows


@lru_cache(maxsize=1)
def _load_json_waves() -> tuple[dict[str, Any], ...]:
    rows: list[dict[str, Any]] = []
    if _BPHS_WAVES_DIR.exists():
        for p in sorted(_BPHS_WAVES_DIR.glob("*.json")):
            data = json.loads(p.read_text(encoding="utf-8"))
            items = data.get("rules", data) if isinstance(data, dict) else data
            if isinstance(items, list):
                for r in items:
                    if isinstance(r, dict):
                        rows.append(r)
    return tuple(rows)


def _eval_condition_node(node: Any, facts: dict[str, Any]) -> tuple[bool | None, list[str]]:
    """Evaluate a declarative condition tree supporting all/any/not/in/between/eq/ne/gte/lte.

    Returns (status, referenced_keys) where status is True, False, or None (UNKNOWN).
    """
    if not isinstance(node, dict) or not node:
        return None, []
    if "all" in node:
        subs = [_eval_condition_node(c, facts) for c in node["all"]]
        keys = sorted({k for _, ks in subs for k in ks})
        if any(s is False for s, _ in subs):
            return False, keys
        if all(s is True for s, _ in subs):
            return True, keys
        return None, keys
    if "any" in node:
        subs = [_eval_condition_node(c, facts) for c in node["any"]]
        keys = sorted({k for _, ks in subs for k in ks})
        if any(s is True for s, _ in subs):
            return True, keys
        if any(s is None for s, _ in subs):
            return None, keys
        return False, keys
    if "not" in node:
        s, keys = _eval_condition_node(node["not"], facts)
        return (None if s is None else not s), keys

    key = node.get("key") or node.get("fact")
    if not key:
        return None, []
    if key not in facts or facts[key] is None:
        return None, [str(key)]
    val = facts[key]
    op = str(node.get("op") or node.get("operator") or "eq").lower()
    target = node.get("value")
    try:
        if op == "eq":
            return val == target, [str(key)]
        if op == "ne":
            return val != target, [str(key)]
        if op == "in":
            return val in (target or ()), [str(key)]
        if op == "not_in":
            return val not in (target or ()), [str(key)]
        if op == "between" and isinstance(target, (list, tuple)) and len(target) == 2:
            return target[0] <= val <= target[1], [str(key)]
        if op == "gte":
            return val >= target, [str(key)]
        if op == "lte":
            return val <= target, [str(key)]
        if op == "gt":
            return val > target, [str(key)]
        if op == "lt":
            return val < target, [str(key)]
        if op == "contains":
            return target in val, [str(key)]
    except TypeError:
        return None, [str(key)]
    return None, [str(key)]


def _period_trace(group: dict[str, Any], lord: str) -> dict[str, Any]:
    """Preserve each independent trigger for an alternative-clause reading."""
    hits = [c["key"] for c in group["conditions"] if c["matched"] is True]
    return {
        "reference_planet": lord,
        "matched_keys": hits,
        "adverse_condition": "DEBILITATED"
        if group["direction"] == "CAUTION" and "debilitated" in hits
        else None,
        "remaining_causes": [k for k in hits if k != "debilitated"],
    }


def build_predictive_matrix(
    k: Kundali,
    pred: dict[str, Any],
    *,
    include_bphs_waves: bool = True,
    disabled_natal_ids: frozenset[str] = frozenset(),
) -> dict[str, Any]:
    """Build the complete Predictive Matching Matrix for the active chart & instant."""
    md, ad, pd = pred["dasha_convergence"]["vimshottari"]
    facts: dict[str, Any] = dict(pred.get("normalized_facts") or {})
    planets = judgement_planets(k, pred)
    # The separate user-transcribed JDF passages remain independent evidence.
    # BPHS clauses replace generated DRV estimates at all three period levels.
    dasha_match = match_passages(md, ad, planets)
    groups = [g for g in dasha_match["groups"] if g["source_type"] != "DERIVED_CLASSICAL"]

    rows: list[dict[str, Any]] = []

    # 1. Independent JDF period evidence
    for g in groups:
        rows.append(
            {
                "rule_id": g["id"],
                "group": "dasha_phala_md_ad",
                "event_keys": g["event_keys"],
                "evaluation_trace": _period_trace(g, ad),
                "source_type": g.get("source_type", "BOOK_PASSAGE_UNVERIFIED"),
                "verification": "UNVERIFIED",
                "affects_score": False,
                "status": g["status"],
                "direction": g["direction"],
                "domains": list(g["topics"]),
                "conditions": [
                    f"{c['key']}={'T' if c['matched'] is True else '?' if c['matched'] is None else 'F'}"
                    for c in g["conditions"]
                ],
                "en": (g.get("reading") or {}).get("en") or g["conditions"][0]["en"],
                "hi": (g.get("reading") or {}).get("hi") or g["conditions"][0]["hi"],
            }
        )
    # 1b. V7 clause-level classical BPHS evaluation (drives domain_judgement & event_models!)
    clause_eval = evaluate_period_clauses(md, ad, pd, planets, lagna_sign=int(k.lagna["sign"]))
    for cl in clause_eval["clauses"]:
        outs = cl["activated_outcomes"] if cl["status"] == "MATCH" else cl["withheld_outcomes"]
        if not outs:
            rows.append(
                {
                    "rule_id": cl["clause_id"],
                    "group": "bphs_clause_v7",
                    "source_type": f"BPHS_CH{cl['chapter']}_V{cl['verse_start']}",
                    "verification": "UNVERIFIED",
                    "affects_score": False,
                    "status": cl["status"],
                    "direction": "NEUTRAL",
                    "domains": [],
                    "conditions": [cl["trace"].get("explanation", "")],
                    "evaluation_trace": cl["trace"],
                    "en": cl["trace"].get("explanation", ""),
                    "hi": "",
                }
            )
            continue
        for o in outs:
            rows.append(
                {
                    "rule_id": o["outcome_id"],
                    "outcome_id": o["outcome_id"],
                    "clause_id": cl["clause_id"],
                    "source_clause_id": cl["source_clause_id"],
                    "timing_notes": cl["timing_notes"],
                    "parent_passage": cl["parent_passage"],
                    "group": "bphs_clause_v7",
                    "source_type": f"BPHS_CH{cl['chapter']}_V{cl['verse_start']}",
                    "verification": "UNVERIFIED",
                    "affects_score": False,
                    "status": cl["status"],
                    "direction": o["direction"],
                    "domains": [o["domain"]],
                    "event_keys": list(o.get("event_keys") or ()),
                    "applicable_period": {
                        "md": cl.get("md"),
                        "ad": cl.get("ad"),
                        "pd": cl.get("pd"),
                    },
                    "conditions": [cl["trace"].get("explanation", "")],
                    "evaluation_trace": cl["trace"],
                    "exceptions": list(cl.get("exception_traces") or ()),
                    "exception_applied": bool(cl.get("exception_applied", False)),
                    "en": o["en"],
                    "hi": o["hi"],
                }
            )

    # 1c. V9-V11 classical natal Bhava, House-Lord, Yoga, Cancellation, Aspect, Strength rules
    v9_v11_eval = evaluate_v9_v11_natal(
        planets, lagna_sign=int(k.lagna["sign"]), disabled_clause_ids=disabled_natal_ids
    )
    for cl in v9_v11_eval["clauses"]:
        outs = cl["activated_outcomes"] if cl["status"] == "MATCH" else cl["withheld_outcomes"]
        for o in outs:
            rows.append(
                {
                    "rule_id": o["outcome_id"],
                    "outcome_id": o["outcome_id"],
                    "clause_id": cl["clause_id"],
                    "parent_passage": cl["parent_passage"],
                    "group": "bphs_classical_v9_v11",
                    "source_type": f"BPHS_CH{cl['chapter']}_V{cl['verse_start']}",
                    "verification": "UNVERIFIED",
                    "affects_score": False,
                    "status": cl["status"],
                    "direction": o["direction"],
                    "domains": [o["domain"]],
                    "event_keys": list(o.get("event_keys") or ()),
                    "applicable_period": {"md": None, "ad": None, "pd": None},
                    "conditions": [cl["trace"].get("explanation", "")],
                    "evaluation_trace": cl["trace"],
                    "exceptions": list(cl.get("exception_traces") or ()),
                    "exception_applied": bool(cl.get("exception_applied", False)),
                    "en": o["en"],
                    "hi": o["hi"],
                }
            )

    # 2. Classical declarative rules (evaluate_knowledge_bank)
    for st in evaluate_knowledge_bank(facts, include_synthesis=True):
        reading = st.get("text") or ""
        translations = reading if isinstance(reading, dict) else {"en": reading}
        rows.append(
            {
                "rule_id": st["rule_id"],
                "group": "classical",
                "source_type": st["provenance"].get("source_text", "CLASSICAL"),
                "verification": "UNVERIFIED_DISPLAY",
                "affects_score": False,
                "status": "MATCH",
                "direction": st.get("direction") or "NEUTRAL",
                "domains": [st.get("domain") or "general"],
                "conditions": st.get("evidence_trace", {}).get("matched_facts", []),
                "en": translations.get("en") or "",
                "hi": translations.get("hi") or "",
            }
        )

    # 3. BPHS Waves (819 rules)
    if include_bphs_waves:
        wave_facts = {
            **facts,
            "lagna.sign": facts.get("lagna.sign", int(k.lagna["sign"])),
            "dasha.vimshottari.md": md,
            "dasha.vimshottari.ad": ad,
            "dasha.vimshottari.pd": pd,
        }
        for w in _load_bphs_wave_rules():
            meta = classify_bphs_rule(w)
            cond = w.get("condition")
            if isinstance(cond, dict):
                status_bool, keys = _eval_condition_node(cond, wave_facts)
                status = (
                    "MATCH"
                    if status_bool is True
                    else "UNKNOWN"
                    if status_bool is None
                    else "NO_MATCH"
                )
                trace = {
                    "expected_condition": str(cond),
                    "actual_value": {k: wave_facts.get(k) for k in keys},
                    "operator": "TREE",
                    "reference_planet": None,
                    "reference_house": None,
                    "reference_chart": "D1",
                    "result": status,
                    "missing_facts": [k for k in keys if wave_facts.get(k) is None],
                    "reason": "Declarative condition tree.",
                }
            else:
                trace = evaluate_bphs_wave_trace(w, wave_facts, planets)
                status = str(trace["result"])
                keys = list(trace["matched_keys"] or ())
            rows.append(
                {
                    "rule_id": w.get("id", ""),
                    "group": "bphs_waves",
                    "rule_class": meta["rule_class"],
                    "source_type": w.get("citation_status", "EDITION_DEPENDENT_NEEDS_VERSE_CHECK"),
                    "verification": "UNVERIFIED",
                    "affects_score": False,
                    "descriptive_eligible": meta["descriptive_eligible"],
                    "status": status,
                    "direction": meta["direction"],
                    "raw_domain": w.get("domain") or "general",
                    "domains": list(meta["mapped_domains"] or ()) or [w.get("domain") or "general"],
                    "outcomes": meta.get("outcomes", []),
                    "conditions": keys,
                    "evaluation_trace": trace,
                    "en": w.get("en", ""),
                    "hi": w.get("hi", ""),
                }
            )

    matched = [r for r in rows if r["status"] == "MATCH"]
    unknown = [r for r in rows if r["status"] == "UNKNOWN"]
    no_match = [r for r in rows if r["status"] == "NO_MATCH"]
    partial = [r for r in rows if r["status"] == "PARTIAL"]
    prose_only = [r for r in rows if r["status"] == "PROSE_ONLY"]
    not_applicable = [r for r in rows if r["status"] == "NOT_APPLICABLE"]
    unsupported = [r for r in rows if r["status"] == "UNSUPPORTED"]
    invalid = [r for r in rows if r["status"] == "INVALID"]

    by_domain: dict[str, dict[str, list[str]]] = {}
    for r in matched:
        d_dir = r["direction"] if r["direction"] in ("SUPPORT", "CAUTION") else "NEUTRAL"
        for dom in r["domains"]:
            by_domain.setdefault(dom, {"SUPPORT": [], "CAUTION": [], "NEUTRAL": []})[d_dir].append(
                r["rule_id"]
            )
    conflicts = sorted(dom for dom, d in by_domain.items() if d["SUPPORT"] and d["CAUTION"])

    return {
        "active_period": {"md": md, "ad": ad, "pd": pd},
        "scenario": dasha_lagna_scenario(md, ad, pd, int(k.lagna["sign"])),
        "source_passages": {
            "md": get_mahadasha_passage(md),
            "md_ad": get_md_ad_passage(md, ad),
            "ad_pd": get_ad_pd_passage(ad, pd),
        },
        "clause_evaluation": {
            "evaluated_count": clause_eval["evaluated_count"],
            "matched_count": clause_eval["matched_count"],
            "activated_outcome_count": len(clause_eval["matched_outcomes"]),
        },
        "summary": {
            "total_evaluated": len(rows),
            "matched": len(matched),
            "no_match": len(no_match),
            "partial": len(partial),
            "unknown": len(unknown),
            "prose_only": len(prose_only),
            "not_applicable": len(not_applicable),
            "unsupported": len(unsupported),
            "invalid": len(invalid),
            "conflicting_domains": conflicts,
            "sme_verified_scoring_rules": 0,
        },
        "by_domain": by_domain,
        "rows": rows,
    }


def matrix_to_csv(matrix: dict[str, Any]) -> str:
    """Serialize the Predictive Matching Matrix rows to UTF-8 CSV."""
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(
        [
            "rule_id",
            "group",
            "source_type",
            "verification",
            "status",
            "direction",
            "domains",
            "conditions",
            "en",
            "hi",
        ]
    )
    for r in matrix.get("rows", []):
        writer.writerow(
            [
                r["rule_id"],
                r["group"],
                r["source_type"],
                r["verification"],
                r["status"],
                r["direction"],
                ",".join(r["domains"]),
                ",".join(r["conditions"]),
                r["en"],
                r["hi"],
            ]
        )
    return buf.getvalue()
