"""Trace the V63 feature manifest to PostgreSQL Sanskrit rows and observed replay states."""

import hashlib
import json
from collections import Counter
from pathlib import Path

from parashar.decision_intelligence.v63_features import RULE_GROUPS
from parashar.knowledge.pg_backend_bridge import get_engine
from parashar.knowledge.v45_chart_facts import _release_rows

ROOT = Path(__file__).resolve().parents[2]


def audit():
    manifest = {}
    for line in (ROOT / "docs/v63/FEATURES.md").read_text().splitlines():
        if line.startswith("| FIRST"):
            event, group, rid, outcome, polarity = [v.strip() for v in line.strip("|").split("|")]
            manifest[rid] = (event, group, outcome, polarity)
    with get_engine().connect() as c:
        c.exec_driver_sql("SET TRANSACTION READ ONLY")
        verses = {
            row[0]: row[1:]
            for row in c.exec_driver_sql(
                "select verse_uid, chapter_label, verse_start, sanskrit_text, confidence, review_status from sources.verses"
            )
        }
    rules = {r[0]: r for r in _release_rows("v52_research_01")}
    matched = Counter()
    unknown = Counter()
    seen = set()
    with (Path.home() / ".local/share/parashar-v62/v63/windows.jsonl").open() as f:
        for row in map(json.loads, f):
            key = (row["case_id"], row["year"])
            if key in seen:
                raise ValueError("Repeated chart-year")
            seen.add(key)
            matched.update(set(row["matched"]))
            unknown.update(set(row["unresolved"]))
    if len(seen) != 2486:
        raise ValueError("Incomplete V63 replay")
    result = []
    for event, groups in RULE_GROUPS.items():
        for group, ids in groups.items():
            for rid in ids:
                rule = rules[rid]
                chapter, num, verse, confidence, status = verses[rule[1]]
                e, g, oid, polarity = manifest[rid]
                outcomes = [o for o in rule[8] if o["outcome_id"] == oid]
                if (
                    (e, g) != (event, group)
                    or len(outcomes) != 1
                    or outcomes[0]["polarity"] != polarity
                    or not verse.strip()
                ):
                    raise ValueError(rid)
                result.append(
                    {
                        "rule": rid,
                        "source": rule[1],
                        "locator": f"{chapter}.{num}",
                        "confidence": confidence,
                        "source_review": status,
                        "rule_review": rule[6],
                        "sha256": hashlib.sha256(verse.encode()).hexdigest(),
                        "group": group,
                        "root": next((k for k in ("any", "all", "not") if k in rule[3]), "leaf"),
                        "event_tags": outcomes[0]["events"],
                        "matched": matched[rid],
                        "unknown": unknown[rid],
                    }
                )
    if len(result) != len(manifest):
        raise ValueError("Mapping changed")
    return result


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2))
