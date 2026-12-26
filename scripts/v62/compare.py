"""Paired replay diagnostics only. An occurrence file cannot measure accuracy."""

import argparse
import json
from collections import Counter
from pathlib import Path

from psycopg.types.json import Jsonb

from scripts.v62.import_cases import connect


def index(records, expected):
    result = {}
    for r in records:
        key = r["case"], r["year"]
        if key in result or "error" in r:
            raise ValueError("Duplicate or failed prediction")
        if len(r["events"]) != 20 or len(r["scores"]) != 5 or not r["matrix"]:
            raise ValueError("Incomplete signals")
        result[key] = r
    if result.keys() != expected:
        raise ValueError("Missing or unexpected windows")
    return result


def compare(folder, prefix, expected):
    def read(mode):
        with (folder / (prefix + mode + ".jsonl")).open() as f:
            return index(map(json.loads, f), expected)

    j = read("json")
    pg = read("postgres")
    diff = {k: sum(j[i][k] != pg[i][k] for i in expected) for k in ("scores", "matrix", "events")}
    counts = Counter()
    for r in pg.values():
        research = r["research"]
        if sum(research.values()) != 2892 or set(research) - {
            "MATCH",
            "NO_MATCH",
            "UNKNOWN",
            "NOT_APPLICABLE",
        }:
            raise ValueError("Invalid research count")
        counts.update(research)
    return j, pg, {"windows": len(expected), "differences": diff, "v61_evaluations": dict(counts)}


def save(groups):
    inserts = []
    for label, results in groups.items():
        for (case, year), r in results.items():
            inserts.append((case, year, label, Jsonb(r)))
    with connect("loader") as c, c.cursor() as cur:
        cur.executemany(
            "INSERT INTO validation.replays VALUES (%s,%s,%s,%s) ON CONFLICT DO NOTHING", inserts
        )
        n = cur.rowcount
        actual = {(a, b, k): r for a, b, k, r in cur.execute("SELECT * FROM validation.replays")}
        if actual != {(a, b, k): r.obj for a, b, k, r in inserts}:
            raise ValueError("Stored replay differs")
    return n


def trend(rows, prior, keys):
    hist = Counter()
    for cid, year in keys:
        current = rows[cid, year]["scores"]["relationships"]
        earlier = prior[cid, year - 1]["scores"]["relationships"]
        hist["higher" if current > earlier else "lower" if current < earlier else "equal"] += 1
    return dict(hist)


def report(folder, store):
    with connect("evaluator") as c:
        events = c.execute(
            "SELECT case_id,year,event_code,audit FROM validation.observations"
        ).fetchall()
        flagged = set(
            c.execute("""SELECT case_id,year FROM validation.cases JOIN validation.observations USING(case_id)
         WHERE (cases.audit->>'local_match'='false' OR cases.audit->>'time_status'='DISCREPANCY') AND cases.audit->>'ogdb_ut'<>''""").fetchall()
        )
    targets = {(i, y) for i, y, _, _ in events}
    marriages = {(i, y) for i, y, e, _ in events if e == "FIRST_MARRIAGE"}
    corroborated = {
        (i, y)
        for i, y, e, a in events
        if e == "FIRST_MARRIAGE" and a["date_check"] == "DATE_PRESENT"
    }
    j, pg, main = compare(folder, "", targets)
    a, b, previous = compare(folder, "prior_", {(i, y - 1) for i, y in marriages})
    m, n, alt = compare(folder, "alt_", flagged)
    result = {
        "status": "NOT_MEASURED",
        "subjects": len({i for i, y in targets}),
        "observations": len(events),
        "nominal": main,
        "prior_year": previous,
        "alternate_UT": alt,
        "alternate_UT_score_vector_changes": sum(j[k]["scores"] != m[k]["scores"] for k in flagged),
        "alternate_UT_event_vector_changes": sum(j[k]["events"] != m[k]["events"] for k in flagged),
        "relationship_score_vs_prior": {
            "json": trend(j, a, marriages),
            "postgres": trend(pg, b, marriages),
            "date_present_subset": trend(pg, b, corroborated),
        },
        "marriage_opportunity_states": dict(
            Counter(pg[k]["events"]["marriage_opportunity"] for k in marriages)
        ),
        "v61_scoring": False,
    }
    if store:
        groups = {
            "json": j,
            "postgres_v61": pg,
            "prior_json": a,
            "prior_postgres_v61": b,
            "alt_json": m,
            "alt_postgres_v61": n,
        }
        save(groups)
        if save(groups) != 0:
            raise ValueError("Not idempotent")
        result["records_persisted"] = sum(map(len, groups.values()))
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    parser.add_argument("--store", action="store_true")
    opts = parser.parse_args()
    print(json.dumps(report(opts.folder, opts.store), indent=2))
