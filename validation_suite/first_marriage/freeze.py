"""Produce the locked pilot forecasts from birth inputs only. No outcome file access."""

from __future__ import annotations

import argparse
import csv
import json
from concurrent.futures import ProcessPoolExecutor
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from parashar.astrocore.evidence import parashari_aspect_strength
from parashar.astrocore.kundali import BirthInput, compute_kundali
from parashar.astrocore.predictor import predict_comprehensive
from parashar.contracts.ports import EphemerisConfig
from parashar.timeephem.ephemeris import SkyfieldEphemeris

ROOT = Path(__file__).resolve().parent
OFFSETS = range(18, 41)
MONTHS = (2, 5, 8, 11)


def births() -> dict[str, BirthInput]:
    subjects = {}
    seen = set()
    with (ROOT / "births.csv").open() as f:
        for row in csv.DictReader(f):
            key = row["id"]
            if key in seen or not row["source"]:
                raise ValueError("Duplicate ID or missing birth source")
            seen.add(key)
            if row["rating"] not in ("A", "AA"):
                continue
            subjects[key] = BirthInput(
                local=datetime.fromisoformat(row["local"]),
                latitude=float(row["latitude"]),
                longitude=float(row["longitude"]),
                manual_offset_seconds=3600 * int(row["utc_offset_hours"]),
            )
    if not subjects or len(set(subjects.values())) != len(subjects):
        raise ValueError("Missing or repeated charts")
    return subjects


def features(pred: dict[str, Any]) -> tuple[int, int, int]:
    facts = pred["normalized_facts"]
    linked = {
        "VE",
        facts["karaka.dk.graha"],
        facts["house.7.lord"],
        *facts["house.7.rashi_occupants"],
    }
    period = pred["dasha_convergence"]["vimshottari"]
    if len(period) != 3 or not all(period) or not all(linked):
        raise ValueError("Incomplete period or natal facts")
    contacts = 0
    for planet in ("JU", "SA"):
        house = pred["transit_gate"]["planets"][planet]["house_from_lagna"]
        if house not in range(1, 13):
            raise ValueError("Invalid transit")
        contacts += int(house == 7 or parashari_aspect_strength(planet, house, 7) == 1)
    timing = next(
        d["timing_activation_score"] for d in pred["domains"] if d["domain"] == "relationships"
    )
    # Integer tenths keep equal quarterly sums tied.
    return round(10 * timing), sum(p in linked for p in period), contacts


def forecast(birth: BirthInput) -> list[list[int]]:
    eph = SkyfieldEphemeris(ROOT.parents[1] / "data/de440s.bsp")
    cfg = EphemerisConfig()
    k = compute_kundali(birth, eph, cfg)
    series = []
    for offset in OFFSETS:
        samples = [
            features(
                predict_comprehensive(
                    k,
                    eph,
                    cfg,
                    birth.latitude,
                    birth.longitude,
                    as_of_utc=datetime(birth.local.year + offset, month, 15, 12, tzinfo=UTC),
                )
            )
            for month in MONTHS
        ]
        series.append([sum(col) for col in zip(*samples, strict=True)])
    return series


def ranks(values: list[int]) -> list[int]:
    """Twice the number beaten, with one unit for each tied alternative."""
    return [sum(2 * (v > w) + (v == w) for w in values) - 1 for v in values]


def methods(series: list[list[int]]) -> dict[str, list[int]]:
    if len(series) != len(OFFSETS) or any(len(row) != 3 for row in series):
        raise ValueError("Incomplete year grid")
    age = ranks([-abs(i - 28) for i in OFFSETS])
    timing, period, transit = [ranks(list(col)) for col in zip(*series, strict=True)]
    chart = [sum(row) for row in zip(timing, period, transit, strict=True)]
    # All ranks have the same denominator. Match the two component weights exactly.
    combined = [3 * a + c for a, c in zip(age, chart, strict=True)]
    return {"age": age, "existing": timing, "chart": chart, "combined": combined}


def run(output: Path, workers: int) -> None:
    subjects = births()
    with ProcessPoolExecutor(max_workers=workers) as pool:
        data = dict(zip(subjects, pool.map(forecast, subjects.values()), strict=True))
    with output.open("x") as f:
        json.dump(data, f, separators=(",", ":"))
        f.write("\n")
    print(f"Frozen {len(subjects)} people, {len(subjects) * len(OFFSETS) * len(MONTHS)} snapshots")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    run(args.output, args.workers)
