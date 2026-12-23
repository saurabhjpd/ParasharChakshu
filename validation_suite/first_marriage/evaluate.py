"""Evaluate every locked forecast, including explicit exclusions, without running the engine."""

from __future__ import annotations

import csv
import json
import random
from pathlib import Path
from statistics import mean
from typing import Any

from validation_suite.first_marriage.freeze import OFFSETS, ROOT, births, methods


def performance(scores: list[int], index: int) -> tuple[float, float]:
    """Fraction outranked and chance of a top-three hit with random tie breaking."""
    actual = scores[index]
    higher = sum(v > actual for v in scores)
    tied = scores.count(actual)
    percentile = 1 - (higher + (tied - 1) / 2) / (len(scores) - 1)
    return percentile, min(1.0, max(0.0, (3 - higher) / tied))


def summary(rows: list[dict[str, tuple[float, float]]]) -> dict[str, Any]:
    if len(rows) < 2:
        raise ValueError("Need at least two outcomes")
    rng = random.Random(42)
    delta = [row["combined"][0] - row["age"][0] for row in rows]
    bootstrap = sorted(mean(rng.choices(delta, k=len(rows))) for _ in range(10_000))
    scores = {
        key: {
            "mean_percentile": round(100 * mean(r[key][0] for r in rows), 2),
            "top_three_hits": round(sum(r[key][1] for r in rows), 3),
        }
        for key in rows[0]
    }
    passed = bootstrap[250] > 0 and sum(row["combined"][1] - row["age"][1] for row in rows) >= 0
    return {
        "scored": len(rows),
        "methods": scores,
        "combined_minus_age_pp": round(100 * mean(delta), 2),
        "bootstrap_95_pp": [round(100 * bootstrap[i], 2) for i in (250, 9749)],
        "better": sum(x > 0 for x in delta),
        "tied": delta.count(0),
        "worse": sum(x < 0 for x in delta),
        "decision": "REPLICATION_ONLY" if passed else "REJECT",
    }


def evaluate(forecasts: Path, labels: Path) -> dict[str, Any]:
    subjects = births()
    data = json.loads(forecasts.read_text())
    with labels.open() as f:
        outcomes = list(csv.DictReader(f))
    by_id = {row["id"]: row for row in outcomes}
    if len(by_id) != len(outcomes) or set(by_id) != set(subjects) or set(data) != set(subjects):
        raise ValueError("Exactly one forecast and outcome row per eligible subject required")
    excluded = {}
    results = []
    for key, birth in subjects.items():
        label = by_id[key]
        if not label["source"].startswith("https://"):
            raise ValueError(f"Missing outcome source for {key}")
        if not label["year"]:
            if not label["note"].strip():
                raise ValueError("Unverified outcome requires an exclusion reason")
            excluded[key] = label["note"]
            continue
        offset = int(label["year"]) - birth.local.year
        if offset not in OFFSETS:
            excluded[key] = "Outside forecast horizon"
            continue
        forecasts_by_method = methods(data[key])
        results.append(
            {
                name: performance(scores, OFFSETS.index(offset))
                for name, scores in forecasts_by_method.items()
            }
        )
    return {"eligible_births": len(subjects), "excluded_outcomes": excluded, **summary(results)}


if __name__ == "__main__":
    print(json.dumps(evaluate(ROOT / "frozen.json", ROOT / "outcomes.csv"), indent=2))
