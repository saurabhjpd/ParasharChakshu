"""Offline only. Keep published accuracy separate from exploratory paired agreement."""

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

from psycopg.types.json import Jsonb

from parashar.decision_intelligence.v63_features import directional_score, event_features
from scripts.v62.import_cases import connect
from scripts.v63.metrics import evaluate

MARRIAGE = "FIRST_MARRIAGE"
CHILD = "FIRST_LIVE_CHILD"


def require(value, message):
    if not value:
        raise ValueError(message)


def evidence_rows(negative, conflicts, observations):
    seen = set()
    records = []
    for row in negative:
        cid = row["case_id"]
        year = row["positive_year"]
        meta = observations[(cid, MARRIAGE)]
        require(
            cid not in seen
            and row["event_code"] == MARRIAGE
            and row["outcome"] == "NO_EVENT"
            and row["year"] == year - 1
            and meta["year"] == year
            and row["year"] - meta["birth_year"] > 18
            and meta["check"] == "DATE_PRESENT"
            and row["review_status"] == "PENDING"
            and row["scoring_eligible"] is False
            and row["source_url"].startswith("https://")
            and row["supporting_evidence"].strip()
            and row["rationale"].strip(),
            "Unsupported prior-year evidence",
        )
        records.append((cid, MARRIAGE, year - 1, "PRIOR_YEAR_INFERENCE", Jsonb(row)))
        seen.add(cid)
    for row in conflicts:
        cid = row["case_id"]
        require(
            cid not in seen
            and observations[(cid, MARRIAGE)]["year"] == row["reported_year"]
            and row["earlier_marriage"] < row["reported_year"]
            and row["source_url"].startswith("https://"),
            "Ordinal conflict",
        )
        records.append((cid, MARRIAGE, row["reported_year"], "ORDINAL_CONFLICT", Jsonb(row)))
        seen.add(cid)
    return records


def classifications(record):
    count = record["v61"]
    base = record["postgres_score"] >= 0.5
    return {
        "json": record["json_score"] >= 0.5,
        "postgres": base,
        "v61": None if count is None else count >= 1,
        "both": None if count is None else base and count >= 1,
    }


def pilot(records):
    require(len(records) > 0, "No evidenced sample")
    pairs = defaultdict(set)
    for r in records:
        require(
            r["event_code"] == MARRIAGE
            and r["positive"] in (0, 1)
            and r["positive"] not in pairs[r["case_id"]],
            "Bad pilot pair",
        )
        pairs[r["case_id"]].add(r["positive"])
    require(all(p == {0, 1} for p in pairs.values()), "Unpaired pilot")
    results = {}
    for model in ("json", "postgres", "v61", "both"):
        counts = Counter()
        for r in records:
            pred = classifications(r)[model]
            label = r["positive"]
            counts[
                "abstain"
                if pred is None
                else ("tp" if label else "fp")
                if pred
                else ("fn" if label else "tn")
            ] += 1
        n = len(records) - counts["abstain"]
        results[model] = {k: counts[k] for k in ("tp", "tn", "fp", "fn", "abstain")}
        results[model].update(
            coverage=n / len(records),
            sample_agreement=(counts["tp"] + counts["tn"]) / n if n else None,
        )
    return {"subjects": len(pairs), "windows": len(records), "models": results}


def ranks(records):
    pairs = defaultdict(dict)
    for r in records:
        pairs[r["case_id"]][r["positive"]] = r["v61"]
    counts = Counter()
    for pair in pairs.values():
        pos, ref = pair[1], pair[0]
        counts[
            "abstained"
            if pos is None or ref is None
            else "higher"
            if pos > ref
            else "lower"
            if pos < ref
            else "tied"
        ] += 1
    n = len(pairs) - counts["abstained"]
    return {
        "pairs": len(pairs),
        **{k: counts[k] for k in ["higher", "lower", "tied", "abstained"]},
        "paired_concordance": (counts["higher"] + counts["tied"] / 2) / n if n else None,
    }


def save(evidence, scores):
    with connect("loader") as c, c.cursor() as cur:
        cur.executemany(
            """INSERT INTO validation.v63_evidence(case_id,event_code,year,disposition,evidence)
        VALUES(%s,%s,%s,%s,%s) ON CONFLICT DO NOTHING""",
            evidence,
        )
        a = cur.rowcount
        cur.executemany(
            """INSERT INTO validation.v63_event_scores(case_id,year,event_code,evidence)
        VALUES(%s,%s,%s,%s) ON CONFLICT DO NOTHING""",
            scores,
        )
        b = cur.rowcount
        require(
            {
                (i, e, y, d): v
                for i, e, y, d, v in cur.execute(
                    "select case_id,event_code,year,disposition,evidence from validation.v63_evidence"
                )
            }
            == {(i, e, y, d): v.obj for i, e, y, d, v in evidence},
            "Evidence drift",
        )
        require(
            {
                (i, y, e): v
                for i, y, e, v in cur.execute(
                    "select case_id,year,event_code,evidence from validation.v63_event_scores"
                )
            }
            == {(i, y, e): v.obj for i, y, e, v in scores},
            "Score drift",
        )
    return a, b


def read_windows(path, expected):
    windows = {}
    with path.open() as source:
        for line in source:
            r = json.loads(line)
            key = r["case_id"], r["year"]
            require(
                key not in windows
                and sum(r["counts"].values()) == 2892
                and not r["counts"].get("INVALID"),
                "Bad replay",
            )
            windows[key] = r
    require(windows.keys() == expected, "Incomplete coverage")
    return windows


def benchmark(folder, store=False):
    with connect("evaluator") as c:
        obs = {
            (i, e): {"year": y, "group": g, "birth_year": int(b), "check": check, "time": t}
            for i, e, y, g, b, check, t in c.execute("""SELECT case_id,event_code,year,group_id,extract(year from local_time),
             o.audit->>'date_check',c.audit->>'time_status' FROM validation.cases c JOIN validation.observations o USING(case_id)""")
        }
        past = {
            (i, y, m): r
            for i, y, m, r in c.execute(
                "SELECT case_id,year,backend,result FROM validation.replays"
            )
        }
    require(len(obs) == 1269, "Wrong cohort")
    negative = json.loads((folder / "negatives.json").read_text())
    conflicts = json.loads((folder / "conflicts.json").read_text())
    evidence = evidence_rows(negative, conflicts, obs)
    keep = {r["case_id"] for r in negative}
    excluded = {r["case_id"] for r in conflicts}
    windows = read_windows(
        folder / "windows.jsonl",
        {(i, v["year"] - offset) for (i, _), v in obs.items() for offset in (0, 1)},
    )
    all_rows = defaultdict(list)
    scores = []
    for (i, e), v in sorted(obs.items()):
        for positive in (0, 1):
            y = v["year"] - 1 + positive
            w = windows[i, y]
            if positive or e == MARRIAGE:
                prefix = "" if positive else "prior_"
                j = past[i, y, prefix + "json"]
                pg = past[i, y, prefix + "postgres_v61"]
                require(
                    j["scores"] == pg["scores"] == w["scores"] and pg["research"] == w["counts"],
                    "V62 replay drift",
                )
            if e not in (MARRIAGE, CHILD):
                continue
            if v["check"] != "DATE_PRESENT" or (e == MARRIAGE and i in excluded):
                continue
            features = event_features(
                {
                    "matched": [{"rule_id": rid} for rid in w["matched"]],
                    "unresolved": w["unresolved"],
                },
                e,
            )
            score = directional_score(features)
            row = {
                "case_id": i,
                "event_code": e,
                "year": y,
                "positive": positive,
                "group_id": v["group"],
                "age": y - v["birth_year"] - 1,
                "v61_features": features,
                "v61": score,
            }
            if e == MARRIAGE:
                row.update(
                    json_score=j["scores"]["relationships"],
                    postgres_score=pg["scores"]["relationships"],
                )
            all_rows[e].append(row)
            scores.append(
                (
                    i,
                    y,
                    e,
                    Jsonb(
                        {
                            "features": features,
                            "timing_score": score,
                            "classifications": classifications(row) if e == MARRIAGE else None,
                        }
                    ),
                )
            )
    paired = [r for r in all_rows[MARRIAGE] if r["case_id"] in keep]
    require(len(paired) == 2 * len(negative), "Missing negative comparison")
    if store:
        save(evidence, scores)
        require(save(evidence, scores) == (0, 0), "Repeated insert")
    # Only biography-backed pairs may supply outcomes to classification or fitting.
    verified_time = [
        r for r in paired if obs[r["case_id"], MARRIAGE]["time"] == "WITHIN_UNCERTAINTY"
    ]
    return {
        "population_accuracy": None,
        "status": "EXPLORATORY_ONLY",
        "windows": len(windows),
        "scores": len(scores),
        "ordinal_conflicts": len(conflicts),
        "human_approved": 0,
        "source_supported_pilot": pilot(paired),
        "within_time_tolerance": pilot(verified_time) if verified_time else None,
        "paired_models": evaluate(paired),
        "reference_year_contrasts": {k: ranks(v) for k, v in all_rows.items()},
        "public_office": "UNSUPPORTED",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    parser.add_argument("--store", action="store_true")
    args = parser.parse_args()
    print(json.dumps(benchmark(args.folder, args.store), indent=2, allow_nan=False))
