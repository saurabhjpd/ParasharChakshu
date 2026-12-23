"""Run separately from production. No outcome labels or event descriptions enter the API.

PYTHONPATH=src python -m validation_suite.replay_judgement --output /tmp/pc-review
Requires dev and oracle extras. This is a historical replay, not a new blind trial.
"""

from __future__ import annotations

import argparse
import json
import random
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from datetime import UTC, date, datetime
from pathlib import Path
from statistics import mean
from tempfile import TemporaryDirectory
from typing import Any
from zoneinfo import ZoneInfo

from validation_suite.run_validation import _birth_payload, _eval_date_for_precision

ROOT = Path(__file__).resolve().parent
# Focal house proxy only. Achievement/office are not necessarily promotions.
PROBES = {
    "career": "career_change",
    "public_life": "career_change",
    "achievement": "career_change",
    "marriage": "marriage_timing",
    "family": "family",
}


def comparison_years(birth_year: int, known: set[int]) -> list[int]:
    ages = range(18, 63, 4)
    return sorted(
        {
            min(2025, birth_year + age)
            for age in ages
            if min(2025, birth_year + age) > birth_year
            and all(abs(min(2025, birth_year + age) - y) > 1 for y in known)
        }
    )


def historical_offset(subject: dict[str, Any]) -> int | None:
    """Return the recorded offset only when the two independent time inputs disagree."""
    local = datetime.fromisoformat(subject["birth_local"])
    expected = datetime.fromisoformat(subject["expected_utc"]).astimezone(UTC)
    if local.replace(tzinfo=ZoneInfo(subject["timezone"])).astimezone(UTC) == expected:
        return None
    documented = datetime.fromisoformat(subject["birth_local"] + subject["expected_utc_offset"])
    if documented.astimezone(UTC) != expected:
        raise ValueError("Inconsistent reference UTC and civil offset")
    return int((local - expected.replace(tzinfo=None)).total_seconds())


def _score(job: tuple[dict[str, Any], list[str]]) -> dict[str, Any]:
    import swisseph as swe
    from fastapi.testclient import TestClient
    from parashar.api.app import create_app

    subject, dates = job
    swe.set_sid_mode(swe.SIDM_LAHIRI)
    body = _birth_payload(subject)
    offset = historical_offset(subject)

    def longitude(jd: float, body_id: int) -> float:
        return swe.calc_ut(jd, body_id, swe.FLG_MOSEPH | swe.FLG_SIDEREAL)[0][0]

    birth_jd = datetime.fromisoformat(subject["expected_utc"]).timestamp() / 86400 + 2440587.5
    natal_sun = longitude(birth_jd, swe.SUN)
    natal_moon = int(longitude(birth_jd, swe.MOON) // 30)
    bodies = {
        "JU": swe.JUPITER,
        "SA": swe.SATURN,
        "SU": swe.SUN,
        "MA": swe.MARS,
        "ME": swe.MERCURY,
        "VE": swe.VENUS,
    }
    output: dict[str, Any] = {}
    with (
        TemporaryDirectory() as folder,
        TestClient(create_app(db_path=Path(folder) / "replay.db")) as client,
    ):
        for day in dates:
            r = client.post(
                "/v1/kundali/predict",
                params={"as_of_utc": day + "T12:00:00Z", "include_evidence_audit": True},
                json=body,
            )
            r.raise_for_status()
            pred = r.json()
            zone_scores = {
                d["domain"]: [d["score"], d["timing_activation_score"]] for d in pred["domains"]
            }
            zone_start = datetime.fromisoformat(pred["varshaphal_summary"]["varsha_pravesh_utc"])
            if offset is not None:
                corrected = client.post(
                    "/v1/kundali/predict",
                    params={"as_of_utc": day + "T12:00:00Z", "include_evidence_audit": True},
                    json={**body, "zone": None, "manual_offset_seconds": offset},
                )
                corrected.raise_for_status()
                pred = corrected.json()
            dt = date.fromisoformat(day)
            jd = swe.julday(dt.year, dt.month, dt.day, 12)
            transits = pred["transit_gate"]["planets"]
            mismatches = []
            house_mismatches = []
            for name, body_id in bodies.items():
                sign = int(longitude(jd, body_id) // 30)
                if sign + 1 != transits[name]["sign"]:
                    mismatches.append(name)
                if (sign - natal_moon) % 12 + 1 != transits[name]["house_from_moon"]:
                    house_mismatches.append(name)
            start = datetime.fromisoformat(pred["varshaphal_summary"]["varsha_pravesh_utc"])
            age_days = (
                datetime(dt.year, dt.month, dt.day, 12, tzinfo=UTC) - start
            ).total_seconds() / 86400
            if not 0 <= age_days < 366:
                raise ValueError("Annual chart does not cover requested date")
            solar = longitude(start.timestamp() / 86400 + 2440587.5, swe.SUN)
            output[day] = {
                "mismatches": mismatches,
                "house_mismatches": house_mismatches,
                "zone_scores": zone_scores,
                "utc_override": offset is not None,
                "zone_solar_error_degrees": abs(
                    (
                        longitude(zone_start.timestamp() / 86400 + 2440587.5, swe.SUN)
                        - natal_sun
                        + 180
                    )
                    % 360
                    - 180
                ),
                "solar_error_degrees": abs((solar - natal_sun + 180) % 360 - 180),
                "connective": sorted(pred["event_references"]),
                "general": sorted(r["id"] for r in pred["connective_insights"]),
                "scores": {
                    d["domain"]: [d["score"], d["timing_activation_score"]] for d in pred["domains"]
                },
                "contacts": {
                    name: row.get("coincident")
                    for name, row in pred["evidence_audit"]["research_contacts"].items()
                },
                "decisions": pred["evidence_audit"]["ranking_decisions"],
            }
    return output


def paired_summary(pairs: list[dict[str, Any]]) -> dict[str, Any]:
    """Subject-balanced paired lift in percentage points. Resample whole subjects."""
    by_subject: dict[str, list[int]] = defaultdict(list)
    for pair in pairs:
        by_subject[pair["subject_id"]].append(int(pair["event"]) - int(pair["comparison"]))
    if not pairs:
        return {"pairs": 0}
    lifts = [mean(by_subject[s]) for s in sorted(by_subject)]
    rng = random.Random(42)
    draws = sorted(mean(rng.choices(lifts, k=len(lifts))) for _ in range(5000))
    return {
        "subjects": len(lifts),
        "pairs": len(pairs),
        "event_contacts": sum(p["event"] for p in pairs),
        "comparison_contacts": sum(p["comparison"] for p in pairs),
        "subject_mean_difference_pp": round(100 * mean(lifts), 2),
        "bootstrap_95_pp": [round(100 * draws[i], 2) for i in (125, 4875)]
        if len(lifts) > 1
        else None,
    }


def run(output: Path, workers: int) -> dict[str, Any]:
    subjects = json.loads((ROOT / "reference_birth_dataset/subjects.json").read_text())["subjects"]
    events = json.loads((ROOT / "documented_life_events/events.json").read_text())["events"]
    baseline = json.loads((ROOT / "prediction_evaluation/results.json").read_text())
    reference = {row["event_id"]: row for row in baseline}
    if len(reference) != len(baseline) or len(events) != len({e["event_id"] for e in events}):
        raise ValueError("Repeated event ID")
    splits = {}
    for e in events:
        ref = reference[e["event_id"]]
        sid = e["subject_id"]
        if any(ref[k] != e[k] for k in ("subject_id", "domain", "date", "precision")):
            raise ValueError("Inconsistent baseline event")
        if (
            ref["split"] not in ("calibration", "holdout")
            or splits.setdefault(sid, ref["split"]) != ref["split"]
        ):
            raise ValueError("Invalid or overlapping subject split")
    plans = {}
    dates = {}
    for s in subjects:
        sid = s["subject_id"]
        if sid in dates:
            raise ValueError("Repeated subject")
        if s["split"] != splits.get(sid):
            raise ValueError("Inconsistent subject split")
        rows = [e for e in events if e["subject_id"] == sid]
        birth = int(s["birth_local"][:4])
        years = comparison_years(birth, {int(e["date"][:4]) for e in rows})
        plans[sid] = [f"{y}-06-15" for y in years]
        grid = {f"{min(2025, birth + i)}-06-15" for i in range(18, 63, 4) if birth < 2025}
        dates[sid] = sorted(grid | {_eval_date_for_precision(e) for e in rows})
    output.mkdir(parents=True, exist_ok=False)
    jobs = [(s, dates[s["subject_id"]]) for s in subjects]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for s, data in zip(subjects, pool.map(_score, jobs), strict=True):
            (output / (s["subject_id"] + ".json")).write_text(json.dumps(data, sort_keys=True))
            print(s["subject_id"], len(data), flush=True)
    predictions = {sid: json.loads((output / (sid + ".json")).read_text()) for sid in dates}
    pairs = []
    skipped = Counter()
    checked = 0
    changed = []
    offset_effect = 0
    for e in events:
        sid = e["subject_id"]
        ref = reference[e["event_id"]]
        day = _eval_date_for_precision(e)
        row = predictions[sid][day]
        if ref["event_score"] is not None:
            checked += 1
            if row["scores"][ref["engine_domain"]] != row["zone_scores"][ref["engine_domain"]]:
                offset_effect += 1
            if row["zone_scores"][ref["engine_domain"]] != [
                ref["event_score"],
                ref["timing_score"],
            ]:
                changed.append(e["event_id"])
        probe = PROBES.get(e["domain"])
        if not probe or not plans[sid]:
            skipped["unmapped" if not probe else "no_comparison"] += 1
            continue
        control = min(plans[sid], key=lambda c: abs(int(c[:4]) - int(day[:4])))
        a, b = row["contacts"][probe], predictions[sid][control]["contacts"][probe]
        if a is None or b is None:
            skipped["unavailable"] += 1
            continue
        pairs.append(
            {
                "subject_id": sid,
                "event_id": e["event_id"],
                "split": ref["split"],
                "probe": probe,
                "date": day,
                "control_date": control,
                "event": a,
                "comparison": b,
            }
        )
    rows_flat = [x for scores in predictions.values() for x in scores.values()]
    decisions = [x["decisions"] for x in rows_flat]
    coverage = {}
    for prefix in ("R-BHAV-", "R-GRBH-", "R-YOGA-", "R-"):
        ids = [(r, v) for d in decisions for r, v in d.items() if r.startswith(prefix)]
        coverage[prefix] = {
            "distinct_matched": len({r for r, v in ids}),
            "distinct_returned": len({r for r, v in ids if v == "SELECTED"}),
            "occurrences": dict(Counter(v for r, v in ids)),
        }
    general = {rid for x in rows_flat for rid in x["general"]}
    connective = {rid for x in rows_flat for rid in x["connective"]}
    summary = {
        "subjects": len(subjects),
        "subject_dates": len(rows_flat),
        "requests": len(rows_flat) + sum(x["utc_override"] for x in rows_flat),
        "historical_offset": {
            "conflicting_subjects": sum(historical_offset(s) is not None for s in subjects),
            "replayed_dates": sum(x["utc_override"] for x in rows_flat),
            "affected_paired_scores": offset_effect,
            "zone_only_max_solar_error_degrees": round(
                max(x["zone_solar_error_degrees"] for x in rows_flat), 7
            ),
        },
        "swiss_sign_checks": 6 * len(rows_flat),
        "swiss_house_checks": 6 * len(rows_flat),
        "house_mismatches": sum(len(x["house_mismatches"]) for x in rows_flat),
        "solar_return_checks": len(rows_flat),
        "max_solar_error_degrees": round(max(x["solar_error_degrees"] for x in rows_flat), 7),
        "connective_references": {
            "general": len(general),
            "event_specific": len(connective),
            "event_only_by_bank": dict(
                sorted(Counter(rid.split("-")[0] for rid in connective - general).items())
            ),
            "combined": len(general | connective),
        },
        "sign_mismatches": sum(len(x["mismatches"]) for x in rows_flat),
        "baseline_event_pairs": checked,
        "changed_scores": changed,
        "ranking": coverage,
        "exclusions": dict(skipped),
        "splits": {
            s: paired_summary([p for p in pairs if p["split"] == s])
            for s in ("calibration", "holdout")
        },
    }
    (output / "pairs.json").write_text(json.dumps(pairs, indent=2))
    (output / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--workers", type=int, default=2)
    args = parser.parse_args()
    result = run(args.output, args.workers)
    print(json.dumps(result, indent=2))
    if (
        result["changed_scores"]
        or result["sign_mismatches"]
        or result["house_mismatches"]
        or result["max_solar_error_degrees"] > 0.01
    ):
        raise SystemExit(1)
