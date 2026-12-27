"""Aggregate-only V63/V70 comparison. No fitting or private records in output."""

import argparse
import json
from collections import Counter
from pathlib import Path

from parashar.decision_intelligence.v63_features import RULE_GROUPS
from parashar.decision_intelligence.v64_natal import FOCUS
from scripts.v62.import_cases import connect
from scripts.v63.benchmark import CHILD, MARRIAGE, benchmark, ranks, require


def compare(source, base):
    v63 = benchmark(base)
    with connect("evaluator") as c:
        obs = c.execute(
            "select case_id,event_code,year,audit->>'date_check' from validation.observations"
        ).fetchall()
    expected = {(cid, y - t) for cid, _, y, _ in obs for t in (0, 1)}
    with source.open() as stream:
        data = {}
        for row in map(json.loads, stream):
            key = row["case_id"], row["year"]
            require(
                key not in data and not row["affects_score"] and row["v61_natal_available"],
                "Bad replay",
            )
            require(
                row["events"].keys() == FOCUS.keys()
                and all(
                    sum(x["counts"].values()) == row["windows"] for x in row["events"].values()
                ),
                "Event mismatch",
            )
            data[key] = row
    require(data.keys() == expected, "Coverage mismatch")
    ids = {
        i for g in RULE_GROUPS.values() for k, rs in g.items() if k.startswith("natal_") for i in rs
    }
    natal = {}
    with (base / "windows.jsonl").open() as stream:
        for w in map(json.loads, stream):
            hits = ids.intersection(w["matched"])
            require(
                natal.setdefault(w["case_id"], hits) == hits, "Natal evidence changed across years"
            )
    negative = json.loads((base / "negatives.json").read_text())
    conflicts = {x["case_id"] for x in json.loads((base / "conflicts.json").read_text())}
    counts = Counter()
    blocked = Counter()
    static_vetoes = 0
    for x in negative:
        for label in (0, 1):
            state = data[x["case_id"], x["year"] + label]["events"][MARRIAGE]["state"]
            if label and state == "NO_SIGNAL":
                annual = data[x["case_id"], x["year"] + label]
                blocks = annual["events"][MARRIAGE]["block_counts"]
                full = [k for k, v in blocks.items() if v == annual["windows"]]
                blocked.update(full or ["NO_CONCURRENT_SUPPORT"])
                static_vetoes += int(
                    any(k.startswith(("natal:", "varga:", "NO_NATAL")) for k in full)
                )
            counts[
                "abstain"
                if state == "ABSTAIN"
                else ("tp" if label else "fp")
                if state == "SUPPORTED"
                else ("fn" if label else "tn")
            ] += 1
    n = 2 * len(negative) - counts["abstain"]
    result = {k: counts[k] for k in ("tp", "tn", "fp", "fn", "abstain")}
    result.update(
        coverage=n / (2 * len(negative)),
        sample_agreement=(counts["tp"] + counts["tn"]) / n if n else None,
    )
    ranking = {}
    for event in (MARRIAGE, CHILD):
        rows = [
            {
                "case_id": cid,
                "positive": t,
                "v61": data[cid, y - 1 + t]["events"][event]["supported_fraction"],
            }
            for cid, e, y, status in obs
            if e == event and status == "DATE_PRESENT" and not (e == MARRIAGE and cid in conflicts)
            for t in (0, 1)
        ]
        ranking[event] = ranks(rows)
        require(
            ranking[event]["pairs"] == v63["reference_year_contrasts"][event]["pairs"],
            "Unpaired cohorts",
        )
    return {
        "status": "EXPLORATORY_ONLY",
        "missed_weddings_with_static_veto": static_vetoes,
        "missed_wedding_blockers_overlapping": dict(blocked),
        "population_accuracy": None,
        "subjects": len(natal),
        "subject_years": len(data),
        "periods": sum(r["windows"] for r in data.values()),
        "year_states": {
            event: dict(Counter(r["events"][event]["state"] for r in data.values()))
            for event in FOCUS
        },
        "pilot": {**v63["source_supported_pilot"], "v70": result},
        "ranking": {"v63": v63["reference_year_contrasts"], "v70": ranking},
        "unlabelled": ["EMPLOYMENT", "JOB_CHANGE"],
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("source", type=Path)
    p.add_argument("--baseline", type=Path, default=Path.home() / ".local/share/parashar-v62/v63")
    args = p.parse_args()
    print(json.dumps(compare(args.source, args.baseline), indent=2, allow_nan=False))
