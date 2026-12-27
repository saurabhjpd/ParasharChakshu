"""Replay all endpoints without giving the timing engine outcome labels."""

import argparse
import json
from multiprocessing import Pool
from pathlib import Path

from parashar.astrocore.kundali import BirthInput, compute_kundali
from parashar.contracts.ports import EphemerisConfig
from parashar.decision_intelligence.v68_judgement import annual_timing
from parashar.timeephem.ephemeris import SkyfieldEphemeris
from scripts.v63.replay import schedule


def init():
    global eph
    eph = SkyfieldEphemeris()


def replay(task, *, weighted=False):
    cid, local, lat, lon, zone, _gender, years, prior = task
    cfg = EphemerisConfig()
    chart = compute_kundali(
        BirthInput(local=local, latitude=lat, longitude=lon, zone=zone),
        eph,
        cfg,
        historical_research=True,
    )
    results = []
    for year in years:
        annual = annual_timing(chart, eph, cfg, year, zone, prior[year], details=weighted)
        if weighted:
            from parashar.decision_intelligence.v71_annual import weighted_events

            annual["v71"] = weighted_events(annual, details=False)
            for event in annual["events"].values():
                del event["windows"], event["natal"]
        results.append({"case_id": cid, **annual})
    return results


if __name__ == "__main__":
    from functools import partial

    p = argparse.ArgumentParser()
    p.add_argument("--v71", action="store_true")
    p.add_argument("out", type=Path)
    p.add_argument("--workers", type=int, default=12)
    p.add_argument("--baseline", type=Path, default=Path.home() / ".local/share/parashar-v62/v63")
    args = p.parse_args()
    with (args.baseline / "windows.jsonl").open() as f:
        hits = {(r["case_id"], r["year"]): set(r["matched"]) for r in map(json.loads, f)}
    tasks = [(*r, {y: hits[r[0], y] for y in r[-1]}) for r in schedule()]
    with args.out.open("x") as dst, Pool(args.workers, initializer=init) as pool:
        for rows in pool.imap_unordered(partial(replay, weighted=args.v71), tasks):
            for record in rows:
                print(json.dumps(record, allow_nan=False), file=dst, flush=True)
