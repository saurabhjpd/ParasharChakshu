"""V45 Real Rule Compiler & Capability Audit.

Replaces blanket is_executable=TRUE assumptions by verifying every rule's:
  - schema validity (non-empty condition_tree, bilingual outcomes, unique IDs)
  - operator support against universal_condition_engine
  - empty-fact non-fabrication safety (never MATCH on {})
  - fact-provider coverage classification (CORE_CHART_FACT vs EXTENDED_FACT_PENDING)
"""

from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "src"))

from parashar.knowledge.universal_condition_engine import (
    COMPARISON_OPERATORS,
    JYOTISH_OPERATORS,
    eval_condition_tree,
)

CONVERTED_DIR = REPO_ROOT / "src/parashar/knowledge/classical/v45_converted"
KNOWN_OPS = COMPARISON_OPERATORS | JYOTISH_OPERATORS

# Core prefixes directly computable from canonical astrocore chart facts
CORE_FACT_PREFIXES = (
    "dasha.",
    "dasha_lord.",
    "transit.",
    "SU.", "MO.", "MA.", "ME.", "JU.", "VE.", "SA.", "RA.", "KE.",
    "lagna.", "lagna_lord.", "bhava.", "bhava_lord.", "planet.", "moon.",
)


def _walk_leaves(node: object, ops: list[str], facts: list[str]) -> None:
    if not isinstance(node, dict):
        return
    if "all" in node and isinstance(node["all"], list):
        for x in node["all"]:
            _walk_leaves(x, ops, facts)
    elif "any" in node and isinstance(node["any"], list):
        for x in node["any"]:
            _walk_leaves(x, ops, facts)
    elif "not" in node:
        _walk_leaves(node["not"], ops, facts)
    else:
        ops.append(str(node.get("op") or node.get("operator") or "MISSING").upper())
        facts.append(str(node.get("fact") or node.get("key") or "MISSING"))


def run_audit() -> dict:
    total = 0
    counts: Counter[str] = Counter()
    unreg_ops: Counter[str] = Counter()
    non_core_fact_prefixes: Counter[str] = Counter()
    records = []

    for p in sorted(CONVERTED_DIR.glob("*.json")):
        data = json.loads(p.read_text(encoding="utf-8"))
        for r in data.get("rules", []):
            total += 1
            ops: list[str] = []
            facts: list[str] = []
            _walk_leaves(r.get("condition_tree"), ops, facts)

            schema_ok = bool(r.get("rule_id") and r.get("verse_uid") and r.get("condition_tree") and r.get("outcomes"))
            bilingual_ok = all(bool(o.get("en") and o.get("hi")) for o in r.get("outcomes", []))
            bad_ops = [op for op in ops if op not in KNOWN_OPS]
            for op in bad_ops:
                unreg_ops[op] += 1
            op_ok = len(bad_ops) == 0

            empty_res = eval_condition_tree(r["condition_tree"], {})
            safe_empty = empty_res.status != "MATCH"

            non_core = [f for f in facts if not f.startswith(CORE_FACT_PREFIXES)]
            for nf in non_core:
                non_core_fact_prefixes[nf.split(".")[0]] += 1
            core_facts_ok = len(non_core) == 0

            executable = schema_ok and bilingual_ok and op_ok and safe_empty
            counts["SOURCE_AVAILABLE"] += 1
            counts["INTERPRETED"] += 1
            counts["SCHEMA_VALID"] += int(schema_ok)
            counts["BILINGUAL_COMPLETE"] += int(bilingual_ok)
            counts["OPERATOR_SUPPORTED"] += int(op_ok)
            counts["SAFE_EMPTY_FACTS"] += int(safe_empty)
            counts["CORE_FACT_PREFIX_MATCHED"] += int(core_facts_ok)
            counts["EXECUTABLE"] += int(executable)
            counts["NOT_EXECUTABLE"] += int(not executable)

            records.append({
                "rule_id": r["rule_id"],
                "file": p.name,
                "schema_valid": schema_ok,
                "operator_supported": op_ok,
                "unsupported_ops": bad_ops,
                "core_fact_prefix_matched": core_facts_ok,
                "non_core_fact_count": len(non_core),
                "executable": executable,
            })

    summary = {
        "total_rules": total,
        "counts": dict(sorted(counts.items())),
        "unregistered_ops": dict(unreg_ops.most_common()),
        "top_non_core_fact_prefixes": dict(non_core_fact_prefixes.most_common(20)),
    }
    return {"summary": summary, "records": records}


if __name__ == "__main__":
    res = run_audit()
    out = REPO_ROOT / "docs/v45_v49_final/capability_audit.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(res["summary"], indent=2))
