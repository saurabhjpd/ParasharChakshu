"""Run positive chart fixtures twice, with and without the clause under review."""

from pathlib import Path
from runpy import run_path
from types import SimpleNamespace

from parashar.decision_intelligence.domain_judgement import evaluate_15_domains
from parashar.decision_intelligence.event_models import evaluate_20_events
from parashar.decision_intelligence.matrix import build_predictive_matrix
from parashar.knowledge.dasha_clause_evaluator import (
    evaluate_period_clauses,
    load_sun_classical_clauses,
)

ROOT = Path(__file__).resolve().parents[1]


def examples():
    fixtures = {"SU-KE-C01": (1, [{"id": "SU", "sign": 1}, {"id": "KE", "sign": 4}])}
    for name in ("test_sun_classical_v82.py", "test_sun_late.py"):
        path = ROOT / "tests" / name
        if path.exists():
            for cid, lagna, pos, _, _ in run_path(str(path))["_FIXTURES"]:
                fixtures[cid] = (lagna, pos)
    return fixtures


def evidence(chart, pred, matrix):
    domains = evaluate_15_domains(chart, pred, matrix=matrix)
    events = evaluate_20_events(domains, matrix=matrix)["events"]
    domain_ids = {
        (key, r["rule_id"]) for key, d in domains["domains"].items() for r in d["evidence_graph"]
    }
    event_ids = {
        (key, r["outcome_id"]) for key, e in events.items() for r in e["clause_event_evidence"]
    }
    return domain_ids, event_ids


def measure(c, lagna, planets):
    cid = c["clause_id"]
    ad = c["period"]["ad"] or "SU"

    def active(disabled):
        result = evaluate_period_clauses(
            "SU", ad, "VE", planets, lagna_sign=lagna, disabled_clause_ids=disabled
        )
        return {o["outcome_id"] for o in result["matched_outcomes"]}

    before = active(set())
    after = active({cid})
    expected = {o["outcome_id"] for o in c["outcomes"]}
    assert before - after == expected and not after - before, (cid, before - after, expected)
    chart = SimpleNamespace(lagna={"sign": lagna}, planets=planets)
    pred = {"dasha_convergence": {"vimshottari": ["SU", ad, "VE"]}}
    matrix = build_predictive_matrix(chart, pred, include_bphs_waves=False)
    actual = {
        r["rule_id"] for r in matrix["rows"] if r.get("clause_id") == cid and r["status"] == "MATCH"
    }
    assert actual == expected, (cid, actual, expected)
    # Isolate the same rows at the domain/event boundary.
    reduced = {**matrix, "rows": [r for r in matrix["rows"] if r.get("clause_id") != cid]}
    d, e = evidence(chart, pred, matrix)
    d0, e0 = evidence(chart, pred, reduced)
    assert e - e0 == {(key, o["outcome_id"]) for o in c["outcomes"] for key in o["event_keys"]}, (
        cid,
        e - e0,
    )
    assert not (e0 - e or d0 - d)
    return {
        "id": cid,
        "lagna": lagna,
        "before": len(before),
        "after": len(after),
        "removed": sorted(expected),
        "domains": sorted(d - d0),
        "events": sorted(e - e0),
    }


def audit():
    fixtures = examples()
    clauses = load_sun_classical_clauses()
    assert set(fixtures) == {c["clause_id"] for c in clauses}
    return [measure(c, *fixtures[c["clause_id"]]) for c in clauses]
