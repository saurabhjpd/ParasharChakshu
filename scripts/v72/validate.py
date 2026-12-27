"""Read-only V72 evaluator. No observed dates enter forecast generation."""

import argparse
import json
import math
from collections import Counter
from datetime import date, datetime, time, timedelta
from pathlib import Path
from statistics import fmean
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo

from parashar.decision_intelligence.v63_features import directional_score, event_features
from scripts.v62.import_cases import connect
from scripts.v63.benchmark import CHILD, MARRIAGE, require
from scripts.v71.compare import compare, credit, paired_delta

ROOT = Path(__file__).resolve().parents[2]
MODELS = ("v63", "v70", "v71")


def source_check(note, r):
    if note["status"] in {"DATE_CONFLICT", "ORDINAL_CONFLICT"}:
        return note["status"]
    if note["status"] not in {
        "SOURCE_SUPPORTED_EXACT",
        "SOURCE_SUPPORTED_PENDING_REVIEW",
        "YEAR_ONLY",
    }:
        return "PENDING"
    urls = note.get("source_urls", [])
    if (
        not urls
        or not all(urlsplit(u).scheme == "https" and urlsplit(u).hostname for u in urls)
        or not note.get("note", "").strip()
    ):
        return "NO_CITATION"
    if note.get("first_verified") is not True:
        return "ORDER_UNVERIFIED"
    if note["status"] == "YEAR_ONLY":
        return "NO_EXACT_DATE"
    try:
        day = date.fromisoformat(note["date"])
    except (ValueError, TypeError, KeyError):
        return "NO_EXACT_DATE"
    if (
        day.isoformat() != note["date"]
        or not day.isoformat().startswith(r["given"])
        or day.year != r["year"]
    ):
        return "DATE_CONFLICT"
    if note.get("negative_year") != day.year - 1 or day.year - 1 - r["birth"] <= 18:
        return "CONTROL_INELIGIBLE"
    return "INFERRED_CONTROL"


def age_credit(record, cohort):
    train = [x["year"] - x["birth"] for x in cohort if x["group"] != record["group"]]
    age = record["year"] - record["birth"]

    def density(a):
        return math.fsum(math.exp(-0.5 * ((a - other) / 2) ** 2) for other in train) / len(train)

    return credit(density(age - 1), density(age))


def day_coverage(day, zone, spans):
    """Exact fraction of a civil day, including offset transitions."""
    tz = ZoneInfo(zone)
    start, end = [
        datetime.combine(day + timedelta(days=i), time.min, tzinfo=tz).timestamp() for i in (0, 1)
    ]
    require(end > start, "Nonexistent local date")

    def overlap(a, b):
        return max(0, min(b, end) - max(a, start)) / (end - start)

    values = [0.0, 0.0]
    covered = 0.0
    for a, b, old, new in spans["intervals"]:
        if b <= start or a >= end:
            continue
        fraction = overlap(a, b)
        require(old != "UNKNOWN" and new != "UNKNOWN", "Unobserved civil time")
        covered += fraction
        values[0] += fraction * (old == "SUPPORTED")
        values[1] += fraction * (new == "SUPPORTED")
    require(abs(covered - 1) < 1e-8 and spans["peak"], "Incomplete year trace")
    return (*values, overlap(*spans["peak"]))


def timing_row(record, peers, window):
    dt = record["date"]
    month = Counter(r["date"].month for r in peers if r["group"] != record["group"])
    sums = [[0.0] * 12 for _ in range(3)]
    days = [0] * 12
    spans = window["spans"][record["event"]]
    d = date(dt.year, 1, 1)
    while d.year == dt.year:
        m = d.month - 1
        days[m] += 1
        vals = day_coverage(d, window["zone"], spans)
        for series, value in zip(sums, vals, strict=True):
            series[m] += value
        d += timedelta(days=1)
    actual = day_coverage(dt, window["zone"], spans)
    return {
        key: (
            value,
            sum(series) / sum(days),
            sum((month[m + 1] + 1) * v / days[m] for m, v in enumerate(series))
            / (12 + month.total()),
        )
        for key, series, value in zip(
            ("v70_active", "v71_active", "v71_peak_30d"), sums, actual, strict=True
        )
    }


def date_results(records, peers, data):
    rows = [timing_row(r, peers, data[r["id"], r["year"]]) for r in records]
    results = {}
    for key in rows[0] if rows else []:
        observed, uniform, season = zip(*(row[key] for row in rows), strict=True)
        results[key] = {
            "observed": fmean(observed),
            "uniform_day": fmean(uniform),
            "seasonal": fmean(season),
            "delta_vs_seasonal": paired_delta(
                [a - b for a, b in zip(observed, season, strict=True)]
            ),
        }
    return {"subjects": len(rows), "coverage": results}


def annual_results(records, cohort, controls=False):
    if not records:
        return {"subjects": 0}
    age = [age_credit(r, cohort) for r in records]
    results = {"subjects": len(records), "constant_rank": 0.5, "age_density_rank": fmean(age)}
    for model in MODELS:
        ranks = [credit(*r[model]) for r in records]
        require(None not in ranks, "Unexpected abstention")
        results[model] = {
            "rank": fmean(ranks),
            "delta_vs_age": paired_delta([a - b for a, b in zip(ranks, age, strict=True)]),
        }
        if controls:
            results["always_no_signal_accuracy"] = 0.5
            tn = sum(not r["signals"][model][0] for r in records)
            tp = sum(r["signals"][model][1] for r in records)
            results[model].update(
                tp=tp,
                fp=len(records) - tn,
                fn=len(records) - tp,
                tn=tn,
                agreement=(tn + tp) / (2 * len(records)),
            )
    return results


def evaluate(folder, base):
    path = folder / "windows.jsonl"
    prior = compare(path, base)
    require(prior == json.loads((ROOT / "docs/v71/RESULTS.json").read_text()), "V71 drift")
    with path.open() as f:
        data = {(r["case_id"], r["year"]): r for r in map(json.loads, f)}
    with (base / "windows.jsonl").open() as f:
        old = {
            (r["case_id"], r["year"]): {
                "matched": [{"rule_id": i} for i in r["matched"]],
                "unresolved": r["unresolved"],
            }
            for r in map(json.loads, f)
        }
    with connect("evaluator") as db:
        rows = db.execute("""select case_id,event_code,year,evidence->>'event_date',group_id,extract(year from local_time),o.audit->>'date_check',evidence->>'precision'
          from validation.observations o join validation.cases c using(case_id) order by case_id,event_code""").fetchall()
    excluded = {r["case_id"] for r in json.loads((base / "conflicts.json").read_text())}
    pilot = {r["case_id"] for r in json.loads((base / "negatives.json").read_text())}
    output = {
        "status": "EXPLORATORY_ONLY",
        "population_accuracy": None,
        "human_approved": 0,
        "v63_v70_v71_reproduced": True,
        "subjects": prior["subjects"],
        "years": prior["subject_years"],
        "periods": prior["periods"],
        "unmeasured": ["EMPLOYMENT", "JOB_CHANGE", "PUBLIC_OFFICE_APPOINTMENT"],
    }
    for event, file in ((MARRIAGE, "dates.json"), (CHILD, "children.json")):
        cohort = []
        for cid, e, y, given, group, birth, check, precision in rows:
            if e != event or check != "DATE_PRESENT" or (event == MARRIAGE and cid in excluded):
                continue
            r = {
                "id": cid,
                "event": e,
                "year": y,
                "birth": int(birth),
                "group": group,
                "given": given,
                "date": date.fromisoformat(given) if precision == "day" else None,
            }
            keys = [(cid, y - 1), (cid, y)]
            r["v63"] = [directional_score(event_features(old[k], e)) for k in keys]
            r["v70"] = [data[k]["events"][e]["supported_fraction"] for k in keys]
            r["v71"] = [data[k]["v71"][e]["rank_score"] for k in keys]
            r["signals"] = {
                "v63": [v >= 1 for v in r["v63"]],
                "v70": [data[k]["events"][e]["state"] == "SUPPORTED" for k in keys],
                "v71": [data[k]["v71"][e]["state"] == "SUPPORTED" for k in keys],
            }
            cohort.append(r)
        by_id = {r["id"]: r for r in cohort}
        require(
            len(by_id) == len(cohort) == len({r["group"] for r in cohort}),
            "Repeated subject or family",
        )
        exact = [r for r in cohort if r["date"]]
        quarantined = set()
        accepted = []
        seen = set()
        disposition = Counter()
        for note in json.loads((folder / file).read_text()):
            cid = note["case_id"]
            require(cid not in seen, "Duplicate source review")
            seen.add(cid)
            if cid not in by_id:
                require(cid in excluded and event == MARRIAGE, "Unknown subject")
                disposition["PREVIOUSLY_EXCLUDED"] += 1
                continue
            r = by_id[cid]
            status = source_check(note, r)
            disposition[status] += 1
            if status in {"DATE_CONFLICT", "ORDINAL_CONFLICT", "NO_EXACT_DATE"}:
                quarantined.add(cid)
            if status == "INFERRED_CONTROL":
                accepted.append({**r, "date": date.fromisoformat(note["date"])})
        exact = [r for r in exact if r["id"] not in quarantined]
        if event == MARRIAGE:
            require(seen == pilot | excluded, "Missing marriage audit rows")
        require(accepted, "Missing corroborated date evidence")
        annual = annual_results(cohort, cohort)
        for model in MODELS:
            require(
                math.isclose(
                    annual[model]["rank"], prior["ranking"][model][event]["paired_concordance"]
                ),
                "Rank mismatch",
            )
        output[event] = {
            "annual": annual,
            "database_dates": date_results(exact, exact, data),
            "source_review": dict(disposition),
            "corroborated_dates": date_results(accepted, exact, data),
            "corroborated_pairs": annual_results(accepted, cohort, True),
        }
        if event == MARRIAGE:
            output["historical_pilot"] = annual_results(
                [r for r in cohort if r["id"] in pilot], cohort, True
            )
    return output


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path)
    p.add_argument("--baseline", type=Path, default=Path.home() / ".local/share/parashar-v62/v63")
    args = p.parse_args()
    print(json.dumps(evaluate(args.folder, args.baseline), allow_nan=False, indent=2))
