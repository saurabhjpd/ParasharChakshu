"""Offline source comparison. No production scores or customer text are modified."""

import json
import sys
from pathlib import Path

from parashar.knowledge.legacy_research import check, facts


def trace(tree, values):
    key, target = next(iter(tree.items()))
    if key in ("all", "any"):
        return {key: [trace(t, values) for t in target], "result": check(tree, values)}
    return {
        "fact": key,
        "actual": values.get(key),
        "allowed": target,
        "result": check(tree, values),
    }


def compare(chart, rules):
    values = facts(chart)
    rows = []
    for rule in rules:
        if rule["production_enabled"] is not False or rule["scoring_eligibility"] is not False:
            raise ValueError("Review-only sources required")
        outcome = check(rule["when"], values) if rule.get("when") else None
        status = (
            "REFERENCE"
            if not rule.get("when")
            else {True: "MATCH", False: "NO_MATCH", None: "UNKNOWN"}[outcome]
        )
        peers = []
        if outcome and rule.get("event"):
            for row in chart["bphs"]:
                if rule["event"] in (row.get("event_keys") or []) and row.get("direction") in (
                    "SUPPORT",
                    "CAUTION",
                ):
                    peers.append(
                        {
                            "id": row["rule_id"],
                            "relation": "SAME_DIRECTION"
                            if row["direction"] == rule["direction"]
                            else "OPPOSED",
                        }
                    )
        rows.append(
            {
                "id": rule["id"],
                "status": status,
                "bphs": peers,
                "source": rule["source"],
                "direction": rule["direction"],
                "event": rule.get("event"),
                "trace": trace(rule["when"], values) if rule.get("when") else None,
            }
        )
    matches = {row["id"] for row in rows if row["status"] == "MATCH"}
    return {
        "affects_score": False,
        "rows": rows,
        "mixed_events": sorted(
            {
                r["event"]
                for r in rows
                if r["event"] and r["id"] in matches and r["direction"] == "SUPPORT"
            }
            & {
                r["event"]
                for r in rows
                if r["event"] and r["id"] in matches and r["direction"] == "CAUTION"
            }
        ),
        "interpretation_tension": sorted(
            [rule["id"], peer]
            for rule in rules
            if rule["id"] in matches
            for peer in rule.get("qualifies", [])
            if peer in matches
        ),
    }


if __name__ == "__main__":
    root = Path(sys.argv[1])
    rules = json.loads((root / "rules.json").read_text())
    for name in sys.argv[2:]:
        result = compare(json.loads((root / f"{name}.json").read_text()), rules)
        (root / f"{name}-comparison.json").write_text(json.dumps(result, indent=2))
        print(
            name,
            [r["id"] for r in result["rows"] if r["status"] == "MATCH"],
            result["interpretation_tension"],
        )
