"""Generate paired Jan 1 research evidence, without labels or event codes in workers."""

import argparse
import json
import os
from datetime import UTC, datetime
from multiprocessing import Pool
from pathlib import Path
from zoneinfo import ZoneInfo

from parashar.astrocore.kundali import BirthInput, compute_kundali
from parashar.astrocore.predictor import predict_comprehensive
from parashar.contracts.ports import EphemerisConfig
from parashar.decision_intelligence.candidate_research import RELEASE, research_snapshot
from parashar.knowledge.v45_chart_facts import ResearchBatch
from parashar.timeephem.ephemeris import SkyfieldEphemeris
from scripts.v62.import_cases import connect


def initialize():
    global eph, batch
    eph = SkyfieldEphemeris()
    batch = ResearchBatch(RELEASE)


def replay(row):
    cid, local, lat, lon, zone, gender, years = row
    cfg = EphemerisConfig()
    birth = BirthInput(local=local, latitude=lat, longitude=lon, zone=zone)
    chart = compute_kundali(birth, eph, cfg, historical_research=True)
    out = []
    for year in years:
        instant = datetime(year, 1, 1, tzinfo=ZoneInfo(zone)).astimezone(UTC)
        pred = predict_comprehensive(chart, eph, cfg, lat, lon, as_of_utc=instant, gender=gender)
        scores = {d["domain"]: d["activation_score"] for d in pred["domains"]}
        snap = research_snapshot(chart, pred, instant, eph, cfg, gender, batch=batch)
        if (
            snap["affects_score"]
            or snap["scoring_eligibility"]
            or sum(snap["status_counts"].values()) != 2892
            or snap["status_counts"].get("INVALID")
        ):
            raise ValueError("Invalid research result")
        out.append(
            {
                "case_id": cid,
                "year": year,
                "scores": scores,
                "matched": [r["rule_id"] for r in snap["matched"]],
                "unresolved": sorted(snap["unresolved"]),
                "counts": snap["status_counts"],
            }
        )
    return out


def schedule():
    with connect("evaluator") as c:
        periods = c.execute("select case_id,year from validation.observations").fetchall()
    years = {}
    for cid, y in periods:
        years.setdefault(cid, set()).update((y - 1, y))
    with connect("predictor") as c:
        return [
            (*r, sorted(years[r[0]]))
            for r in c.execute(
                "select case_id,local_time,latitude,longitude,zone,gender from validation.forecast_inputs order by case_id"
            )
        ]


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("out", type=Path)
    p.add_argument("--workers", type=int, default=16)
    args = p.parse_args()
    if os.getenv("KNOWLEDGE_BACKEND") != "postgres":
        p.error("Postgres required")
    os.umask(0o077)
    tasks = schedule()
    with args.out.open("x") as f, Pool(args.workers, initializer=initialize) as pool:
        for results in pool.imap_unordered(replay, tasks):
            for item in results:
                print(json.dumps(item), file=f, flush=True)
