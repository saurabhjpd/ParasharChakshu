"""Paired retrospective comparison, no fitting or individual data in the output."""

import argparse
import json
import math
from collections import Counter
from pathlib import Path
from random import Random

from parashar.decision_intelligence.v63_features import directional_score, event_features
from parashar.decision_intelligence.v64_natal import FOCUS
from scripts.v62.import_cases import connect
from scripts.v63.benchmark import CHILD, MARRIAGE, ranks, require
from scripts.v70.compare import compare as compare_v70

FROZEN = Path(__file__).resolve().parents[2] / "docs/v70/RESULTS.json"


def validate(event):
    state, score = event["state"], event["rank_score"]
    require(state in ("SUPPORTED", "NO_SIGNAL", "ABSTAIN"), "Invalid V71 state")
    if state == "ABSTAIN":
        require(score is None, "Abstention with score")
    else:
        require(type(score) in (int, float) and math.isfinite(score), "Invalid rank score")


def pilot(data, negatives):
    counts = Counter()
    transitions = Counter()
    for x in negatives:
        for label in (0, 1):
            row = data[x["case_id"], x["year"] + label]

            def outcome(state, positive=label):
                if state == "ABSTAIN":
                    return "abstain"
                if state == "SUPPORTED":
                    return "tp" if positive else "fp"
                return "fn" if positive else "tn"

            old = outcome(row["events"][MARRIAGE]["state"])
            new = outcome(row["v71"][MARRIAGE]["state"])
            counts[new] += 1
            transitions[f"{old}_to_{new}"] += 1
    total = 2 * len(negatives)
    n = total - counts["abstain"]
    return {
        **{k: counts[k] for k in ("tp", "tn", "fp", "fn", "abstain")},
        "coverage": n / total,
        "sample_agreement": (counts["tp"] + counts["tn"]) / n if n else None,
    }, dict(transitions)


def credit(prior, recorded):
    if prior is None or recorded is None:
        return None
    return 0.5 if recorded == prior else float(recorded > prior)


def paired_delta(diffs):
    """Percentile interval over paired subject differences, in fraction units."""
    n = len(diffs)
    if not n:
        return {"pairs": 0, "delta": None, "ci95": None}
    rng = Random(71)
    reps = 5000
    values = sorted(sum(rng.choices(diffs, k=n)) / n for _ in range(reps))
    return {
        "pairs": n,
        "delta": sum(diffs) / n,
        "ci95": [values[124], values[4874]],
        "resamples": reps,
    }


def compare(source, base):
    old = compare_v70(source, base)
    require(old == json.loads(FROZEN.read_text()), "V70 baseline mismatch")
    with source.open() as stream:
        data = {(r["case_id"], r["year"]): r for r in map(json.loads, stream)}
    for row in data.values():
        require(row["v71"].keys() == FOCUS.keys(), "V71 event coverage mismatch")
        for event in row["v71"].values():
            validate(event)
    negatives = json.loads((base / "negatives.json").read_text())
    conflicts = {x["case_id"] for x in json.loads((base / "conflicts.json").read_text())}
    with connect("evaluator") as c:
        obs = c.execute(
            "select case_id,event_code,year,audit->>'date_check' from validation.observations order by case_id,event_code"
        ).fetchall()
    stats, transitions = pilot(data, negatives)
    stats["paired_states_prior_then_wedding"] = dict(
        Counter(
            "_then_".join(
                data[x["case_id"], x["year"] + t]["v71"][MARRIAGE]["state"] for t in (0, 1)
            )
            for x in negatives
        )
    )
    ranking = {}
    deltas = {}
    prior_deltas = {}
    v63_scores = {}
    with (base / "windows.jsonl").open() as stream:
        for w in map(json.loads, stream):
            snapshot = {
                "matched": [{"rule_id": rid} for rid in w["matched"]],
                "unresolved": w["unresolved"],
            }
            for code in (MARRIAGE, CHILD):
                v63_scores[w["case_id"], w["year"], code] = directional_score(
                    event_features(snapshot, code)
                )
    for event in (MARRIAGE, CHILD):
        rows = []
        diffs = []
        prior_diffs = []
        original = []
        seen = set()
        for cid, e, y, status in obs:
            if e != event or status != "DATE_PRESENT" or (event == MARRIAGE and cid in conflicts):
                continue
            require(cid not in seen, "Repeated subject within endpoint")
            seen.add(cid)
            prev = []
            new = []
            for t in (0, 1):
                row = data[cid, y - 1 + t]
                original.append(
                    {"case_id": cid, "positive": t, "v61": v63_scores[cid, y - 1 + t, event]}
                )
                prev.append(row["events"][event]["supported_fraction"])
                value = row["v71"][event]["rank_score"]
                new.append(round(value, 10) if value is not None else None)
                rows.append({"case_id": cid, "positive": t, "v61": new[-1]})
            a, b = credit(*prev), credit(*new)
            v63_credit = credit(v63_scores[cid, y - 1, event], v63_scores[cid, y, event])
            if v63_credit is not None and b is not None:
                prior_diffs.append(b - v63_credit)
            if a is not None and b is not None:
                diffs.append(b - a)
        ranking[event] = ranks(rows)
        require(ranking[event]["pairs"] == old["ranking"]["v70"][event]["pairs"], "Unpaired cohort")
        require(ranks(original) == old["ranking"]["v63"][event], "V63 ranking mismatch")
        deltas[event] = paired_delta(diffs)
        prior_deltas[event] = paired_delta(prior_diffs)
    return {
        **{
            k: old[k]
            for k in (
                "status",
                "population_accuracy",
                "subjects",
                "subject_years",
                "periods",
                "unlabelled",
            )
        },
        "v70_baseline_verified": True,
        "year_states_v71": {
            e: dict(Counter(r["v71"][e]["state"] for r in data.values())) for e in FOCUS
        },
        "pilot": {**old["pilot"], "v71": stats, "transitions_v70_to_v71": transitions},
        "ranking": {**old["ranking"], "v71": ranking},
        "concordance_delta_vs_v70": deltas,
        "concordance_delta_vs_v63": prior_deltas,
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("source", type=Path)
    p.add_argument("--baseline", type=Path, default=Path.home() / ".local/share/parashar-v62/v63")
    args = p.parse_args()
    print(json.dumps(compare(args.source, args.baseline), indent=2, allow_nan=False))
