"""V37 Rule Engine Guard — verifies 3-valued logic, cycle detection, equivalences & unsupported preservation."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

from sqlalchemy import text

from parashar.knowledge.universal_condition_engine import (
    COMPARISON_OPERATORS,
    JYOTISH_OPERATORS,
    eval_condition_tree,
    topological_order,
)
from parashar.persistence.config import load_persistence_config
from parashar.persistence.database import create_db_engine


def run_guard() -> dict[str, Any]:
    checks: dict[str, dict[str, Any]] = {}

    def rec(name: str, ok: bool, detail: Any) -> None:
        checks[name] = {"pass": bool(ok), "detail": detail}

    # 3-valued logic checks
    r_unk = eval_condition_tree({"all": [{"op": "EQ", "fact": "a", "value": 1}, {"op": "EQ", "fact": "b", "value": 2}]}, {"a": 1})
    rec("all_true_unknown_is_unknown", r_unk.status == "UNKNOWN", r_unk.status)
    r_no = eval_condition_tree({"all": [{"op": "EQ", "fact": "a", "value": 1}, {"op": "EQ", "fact": "b", "value": 2}]}, {"a": 0})
    rec("all_false_unknown_is_no_match", r_no.status == "NO_MATCH", r_no.status)
    r_any = eval_condition_tree({"any": [{"op": "EQ", "fact": "a", "value": 1}, {"op": "EQ", "fact": "b", "value": 2}]}, {"a": 1})
    rec("any_true_unknown_is_match", r_any.status == "MATCH", r_any.status)
    r_not = eval_condition_tree({"not": {"op": "EQ", "fact": "missing", "value": 1}}, {})
    rec("not_unknown_is_unknown", r_not.status == "UNKNOWN", r_not.status)
    r_unsup = eval_condition_tree({"op": "UNSUPPORTED_LEGACY", "fact": "x", "value": True}, {})
    rec("unsupported_preserved", r_unsup.status == "UNSUPPORTED", r_unsup.status)

    order, cycles = topological_order(["A", "B", "C"], [("A", "B"), ("B", "C")])
    rec("topo_sort_dag", order == ["A", "B", "C"] and cycles == [], {"order": order, "cycles": cycles})
    _, cyc = topological_order(["A", "B"], [("A", "B"), ("B", "A")])
    rec("topo_sort_detects_cycle", set(cyc) == {"A", "B"}, cyc)
    rec("operator_registry_populated", len(COMPARISON_OPERATORS) >= 10 and len(JYOTISH_OPERATORS) >= 30, {"cmp": len(COMPARISON_OPERATORS), "jyotish": len(JYOTISH_OPERATORS)})

    cfg = load_persistence_config()
    eng = create_db_engine(cfg.url_for("app"), pool_size=2)
    try:
        with eng.connect() as conn:
            eq_cnt = conn.execute(text("SELECT count(*) FROM knowledge.rule_equivalences WHERE equivalence_type='EXACT_DUPLICATE'")).scalar_one()
            rel_cnt = conn.execute(text("SELECT count(*) FROM knowledge.rule_relationships WHERE relationship_type='EXACT_PAYLOAD_DUPLICATE'")).scalar_one()
            unsup_cnt = conn.execute(text("SELECT count(*) FROM knowledge.rules WHERE origin_group='v29_v35_canonical' AND has_unsupported_predicate=TRUE")).scalar_one()
            rec("db_exact_duplicates_819", eq_cnt == 819, eq_cnt)
            rec("db_dup_relationships_819", rel_cnt == 819, rel_cnt)
            rec("db_unsupported_30_preserved", unsup_cnt == 30, unsup_cnt)
    finally:
        eng.dispose()

    ok = all(c["pass"] for c in checks.values())
    return {"guard": "V37", "status": "PASS" if ok else "FAIL", "checks": checks}


if __name__ == "__main__":
    res = run_guard()
    print(json.dumps(res, indent=2))
    sys.exit(0 if res["status"] == "PASS" else 1)
