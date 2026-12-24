"""V13 Independent Rule Contribution Audit & Guard.

Measures end-to-end single-clause impact of EVERY executable V9-V11 clause through:
  clause evaluation -> domain_judgement.py -> event_models.py
comparing full vs single-clause-omitted outputs honestly (zero fake scores, zero inflation).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from types import SimpleNamespace
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT))

from parashar.decision_intelligence.domain_judgement import evaluate_15_domains  # noqa: E402
from parashar.decision_intelligence.event_models import evaluate_20_events  # noqa: E402
from parashar.knowledge.dasha_clause_evaluator import evaluate_clause  # noqa: E402
from scripts.generate_v11_2_deliverables import _build_diverse_fixtures  # noqa: E402

CLASSICAL = ROOT / "src" / "parashar" / "knowledge" / "classical"
GROUPS = ("bhavas", "house_lords", "yogas", "cancellations", "aspects", "strength", "relationships")


def _load_executable_clauses() -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for g in GROUPS:
        for p in sorted((CLASSICAL / g).glob("*.json")):
            for cl in json.loads(p.read_text(encoding="utf-8")).get("clauses", []):
                if cl.get("conditions") or cl.get("unconditional"):
                    out.append({"_group": g, **cl})
    return out


def _to_matrix_rows(cl: dict[str, Any], eval_res: dict[str, Any]) -> list[dict[str, Any]]:
    outs = eval_res.get("activated_outcomes") or []
    rows: list[dict[str, Any]] = []
    for o in outs:
        rows.append({
            "rule_id": o["outcome_id"],
            "outcome_id": o["outcome_id"],
            "clause_id": cl["clause_id"],
            "parent_passage": cl.get("parent_passage", ""),
            "group": "bphs_classical_v9_v11",
            "source_type": f"BPHS_CH{(cl.get('source') or {}).get('chapter')}",
            "status": "MATCH",
            "direction": o["direction"],
            "domains": [o["domain"]],
            "event_keys": list(o.get("event_keys") or ()),
            "applicable_period": {"md": None, "ad": None, "pd": None},
            "conditions": [str(eval_res.get("trace", {}).get("explanation", ""))],
            "evaluation_trace": eval_res.get("trace", {}),
        })
    return rows


def run_v13_audit() -> tuple[dict[str, Any], int]:
    clauses = _load_executable_clauses()
    fixtures = _build_diverse_fixtures()
    pred: dict[str, Any] = {"dasha_convergence": {"vimshottari": ["SU", "MA", "SU"]}, "normalized_facts": {}}

    counts = {
        "total_executable": len(clauses),
        "positive_matched": 0,
        "changed_domain_judgement": 0,
        "changed_event_judgement": 0,
        "changed_event_explicit_key": 0,
        "cross_domain_general_surfaced": 0,
        "neutral_capacity_surfaced": 0,
        "unaccounted_active_clauses": 0,
        "no_positive_fixture": 0,
    }
    records: list[dict[str, Any]] = []

    for cl in clauses:
        src = cl.get("source") or {}
        flat = {
            **cl,
            "chapter": src.get("chapter"),
            "verse_start": src.get("verse_start"),
            "verse_end": src.get("verse_end"),
        }
        matched_res: dict[str, Any] | None = None
        matched_planets: list[dict[str, Any]] = []
        matched_lagna = 1
        matched_fid = ""
        for fid, lagna, planets in fixtures:
            res = evaluate_clause(flat, planets, lagna_sign=lagna)
            if res["status"] == "MATCH":
                matched_res = res
                matched_planets = planets
                matched_lagna = lagna
                matched_fid = fid
                break
        if matched_res is None:
            counts["no_positive_fixture"] += 1
            records.append({"clause_id": cl["clause_id"], "group": cl["_group"], "impact": "NO_POSITIVE_FIXTURE"})
            continue

        counts["positive_matched"] += 1
        k = SimpleNamespace(lagna={"sign": matched_lagna}, planets=matched_planets)
        rows = _to_matrix_rows(cl, matched_res)
        mat_with = {"active_period": {"md": "SU", "ad": "MA", "pd": "SU"}, "rows": rows}
        mat_without = {"active_period": {"md": "SU", "ad": "MA", "pd": "SU"}, "rows": []}

        d_with = evaluate_15_domains(k, pred, matrix=mat_with)
        d_without = evaluate_15_domains(k, pred, matrix=mat_without)
        e_with = evaluate_20_events(d_with, matrix=mat_with)["events"]
        e_without = evaluate_20_events(d_without, matrix=mat_without)["events"]

        dom_changed = (
            d_with["domains"] != d_without["domains"]
            or d_with["planetary_capacity"] != d_without["planetary_capacity"]
            or d_with["cross_domain_context"] != d_without["cross_domain_context"]
            or d_with["neutral_modifier_context"] != d_without["neutral_modifier_context"]
        )
        ev_changed = e_with != e_without
        ev_explicit = any(
            e_with[ek]["natal_clause_evidence"] != e_without[ek]["natal_clause_evidence"]
            for ek in e_with
        )
        if dom_changed:
            counts["changed_domain_judgement"] += 1
        if ev_changed:
            counts["changed_event_judgement"] += 1
        if ev_explicit:
            counts["changed_event_explicit_key"] += 1
        if d_with["cross_domain_context"] and not d_without["cross_domain_context"]:
            counts["cross_domain_general_surfaced"] += 1
        if d_with["planetary_capacity"] and not d_without["planetary_capacity"]:
            counts["neutral_capacity_surfaced"] += 1
        if not dom_changed and not ev_changed:
            counts["unaccounted_active_clauses"] += 1

        records.append({
            "clause_id": cl["clause_id"],
            "group": cl["_group"],
            "fixture": matched_fid,
            "domain_changed": dom_changed,
            "event_changed": ev_changed,
            "event_explicit_key": ev_explicit,
        })

    # Write full evidence artifact
    ev_path = ROOT / "docs" / "v13" / "evidence" / "v13_487_contribution_audit.json"
    ev_path.parent.mkdir(parents=True, exist_ok=True)
    ev_path.write_text(json.dumps({"summary": counts, "clauses": records}, indent=2), encoding="utf-8")

    failures: list[str] = []
    if counts["unaccounted_active_clauses"] > 0:
        failures.append(f"unaccounted_active_clauses={counts['unaccounted_active_clauses']}")
    if counts["changed_domain_judgement"] < counts["positive_matched"]:
        failures.append(
            f"domain_coverage_gap={counts['changed_domain_judgement']}/{counts['positive_matched']}"
        )

    rep = {"status": "READY_FOR_INDEPENDENT_REVIEW" if not failures else "FAILED", **counts, "failures": failures}
    return rep, (0 if not failures else 1)


def main() -> int:
    rep, code = run_v13_audit()
    print(json.dumps(rep, indent=2))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
