"""Replay Jan 1 snapshots for supplied case-years. No labels enter model calls."""

import argparse
import hashlib
import json
import os
from datetime import UTC, datetime
from multiprocessing import Pool
from pathlib import Path
from zoneinfo import ZoneInfo

from parashar.astrocore.kundali import BirthInput, compute_kundali
from parashar.astrocore.predictor import predict_comprehensive
from parashar.astrocore.sensitivity import calculate_stability
from parashar.contracts.ports import EphemerisConfig
from parashar.decision_intelligence.candidate_research import research_snapshot
from parashar.decision_intelligence.matrix import build_predictive_matrix
from parashar.decision_intelligence.pipeline_v20 import run_unified_predictive_pipeline
from parashar.timeephem.ephemeris import SkyfieldEphemeris


def start():
    global eph
    eph = SkyfieldEphemeris()


def run(row):
    try:
        return predict(row)
    except Exception as exc:  # noqa: BLE001 - preserve failures for the fail-closed comparison
        return {
            "case": row[0],
            "year": row[-1],
            "error": type(exc).__name__,
            "detail": str(exc)[:150],
        }


def predict(row):
    case, local, lat, lon, zone, gender, year = row
    req = BirthInput(local=datetime.fromisoformat(local), latitude=lat, longitude=lon, zone=zone)
    cfg = EphemerisConfig()
    instant = datetime(year, 1, 1, tzinfo=ZoneInfo(zone)).astimezone(UTC)
    chart = compute_kundali(req, eph, cfg, historical_research=True)
    pred = predict_comprehensive(chart, eph, cfg, lat, lon, as_of_utc=instant, gender=gender)
    pred["varga_stability"] = calculate_stability(req, eph, cfg, 0)
    matrix = build_predictive_matrix(chart, pred)
    out = run_unified_predictive_pipeline(chart, pred, matrix=matrix)

    def signals():
        return {
            "scores": {d["domain"]: d["activation_score"] for d in pred["domains"]},
            "events": {k: v["final_event_state"] for k, v in out["events"].items()},
            "matrix": hashlib.sha256(
                json.dumps(matrix, sort_keys=True, default=str).encode()
            ).hexdigest(),
        }

    record = {"case": case, "year": year, **signals()}
    if os.environ["KNOWLEDGE_BACKEND"] == "postgres":
        before = signals()
        snapshot = research_snapshot(chart, pred, instant, eph, cfg, gender)
        if signals() != before or snapshot["affects_score"] or snapshot["scoring_eligibility"]:
            raise ValueError("Unexpected change in scored output")
        counts = snapshot["status_counts"]
        if sum(counts.values()) != 2892 or counts.get("INVALID"):
            raise ValueError("Invalid research evidence")
        record["research"] = counts
    return record


def inputs(cases):
    return [
        (x["case_id"], b["local_time"], b["latitude"], b["longitude"], b["zone"], x["gender"], y)
        for x in cases
        for b in [x["birth"]]
        for y in sorted({o["year"] for o in x["observations"]})
    ]


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cases", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--workers", type=int, default=6)
    p.add_argument("--limit", type=int)
    p.add_argument(
        "--previous-marriage-year",
        action="store_true",
        help="Diagnostic reference year, never a verified negative",
    )
    args = p.parse_args()
    if os.environ.get("KNOWLEDGE_BACKEND") not in {"json", "postgres"}:
        p.error("Select a backend")
    os.umask(0o077)
    cases = json.loads(args.cases.read_text())
    if args.previous_marriage_year:
        cases = [
            {
                **c,
                "observations": [
                    {"year": o["year"] - 1}
                    for o in c["observations"]
                    if o["event_code"] == "FIRST_MARRIAGE"
                ],
            }
            for c in cases
        ]
    data = inputs(cases)[: args.limit]
    with args.out.open("x") as dest, Pool(args.workers, initializer=start) as pool:
        for result in pool.imap_unordered(run, data):
            print(json.dumps(result), file=dest, flush=True)
