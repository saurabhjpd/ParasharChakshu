"""Replay synthetic predicates through the production matrix and remove one clause at a time."""

import csv
from collections import defaultdict
from types import SimpleNamespace

from parashar.decision_intelligence.domain_judgement import evaluate_15_domains
from parashar.decision_intelligence.event_models import evaluate_20_events
from parashar.decision_intelligence.matrix import build_predictive_matrix
from scripts.generate_v11_2_deliverables import (
    ROOT,
    _build_diverse_fixtures,
    _load_all_clauses,
    _run_clause_level_ablation,
    write_xlsx,
)


def main():
    out = ROOT / "docs/v12"
    rows, counts = _run_clause_level_ablation(_load_all_clauses())
    if counts["NO_POSITIVE_FIXTURE_FOUND"]:
        raise ValueError(counts)
    with (out / "fixture_audit.csv").open("w", encoding="utf-8", newline="") as stream:
        csv.writer(stream, lineterminator="\n").writerows(rows)
    targets = defaultdict(set)
    for row in rows[1:]:
        targets[row[2]].add(row[0])
    report = [["Clause", "Synthetic fixture", "Matched outcomes", "Changed domain confidence",
               "Changed domain capacity", "Changed final event state", "Changed event capacity"]]
    pred = {"dasha_convergence": {"vimshottari": ["SU", "MA", "SU"]}, "normalized_facts": {}}
    for name, lagna, planets in _build_diverse_fixtures():
        if name not in targets:
            continue
        chart = SimpleNamespace(lagna={"sign": lagna}, planets=planets)
        matrix = build_predictive_matrix(chart, pred, include_bphs_waves=False)

        def project(mat, k=chart):
            dj = evaluate_15_domains(k, pred, matrix=mat)
            domains = dj["domains"]
            events = evaluate_20_events(dj, matrix=mat)["events"]
            return (
                {d: r["effective_confidence"] for d, r in domains.items()},
                {d: r["domain_capacity"]["capacity_tier"] for d, r in domains.items()},
                {e: r["final_event_state"] for e, r in events.items()},
                {e: r["effective_capacity_tier"] for e, r in events.items()},
            )

        full = project(matrix)
        for cid in sorted(targets[name]):
            removed = [r for r in matrix["rows"] if r.get("clause_id") == cid]
            if not removed or any(r["status"] != "MATCH" or r["affects_score"] for r in removed):
                raise ValueError((name, cid))
            kept = [r for r in matrix["rows"] if r.get("clause_id") != cid]
            after = project({**matrix, "rows": kept})
            changes = [", ".join(sorted(k for k in a if a[k] != b[k])) for a, b in zip(full, after, strict=True)]
            report.append([cid, name, ", ".join(r["outcome_id"] for r in removed), *changes])
    if len(report) != len(rows):
        raise ValueError("Missing matrix rows")
    write_xlsx(out / "runtime_ablation.xlsx", "Synthetic probes", report)
    print(counts, "changed by column", [sum(bool(r[i]) for r in report[1:]) for i in range(3, 7)])
    print("Any judgement change", sum(any(r[3:]) for r in report[1:]))


if __name__ == "__main__":
    main()
