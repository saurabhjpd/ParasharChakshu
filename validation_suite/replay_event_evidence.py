"""Positive-only coverage check. Known award dates cannot establish forecast accuracy."""

import json
from collections import Counter
from datetime import datetime
from pathlib import Path

from parashar.astrocore.kundali import BirthInput, compute_kundali
from parashar.astrocore.predictor import predict_comprehensive
from parashar.contracts.ports import EphemerisConfig
from parashar.decision_intelligence.domain_judgement import evaluate_15_domains
from parashar.decision_intelligence.event_models import evaluate_20_events
from parashar.timeephem.ephemeris import SkyfieldEphemeris

ROOT = Path(__file__).parent
# Day-precise individual awards, honours and nominations only. Exclude
# milestones, papers, openings, team wins and year-only records.
EXCLUDE = {"EV-ELIZ-06", "EV-DISNEY-03", "EV-HEISENBERG-01", "EV-HEISENBERG-02", "EV-TEND-03"}


def main() -> None:
    people = {
        s["subject_id"]: s
        for s in json.loads((ROOT / "reference_birth_dataset/subjects.json").read_text())[
            "subjects"
        ]
    }
    events = json.loads((ROOT / "documented_life_events/events.json").read_text())["events"]
    eph, cfg = SkyfieldEphemeris(), EphemerisConfig()

    def replay(birth: str, lat: float, lon: float, day: str):
        # Use the dataset's UTC instant to avoid historical local-offset ambiguity.
        k = compute_kundali(
            BirthInput(
                local=datetime.fromisoformat(birth).replace(tzinfo=None),
                latitude=lat,
                longitude=lon,
                zone="UTC",
            ),
            eph,
            cfg,
        )
        pred = predict_comprehensive(k, eph, cfg, lat, lon, as_of_utc=datetime.fromisoformat(day))
        return evaluate_20_events(evaluate_15_domains(k, pred))["events"]

    for lat, lon in [(1.35, 103.82), (51.5, -0.12)]:
        result = replay("1990-05-15T05:00:00Z", lat, lon, "2015-11-03T00:00:00Z")
        print(
            lat,
            {k: v["state"] for k, v in result.items() if v["state"] != "INSUFFICIENT_EVIDENCE"},
            flush=True,
        )
    counts: Counter[str] = Counter()
    seen = set()
    for e in events:
        if e["domain"] != "achievement" or e["precision"] != "day" or e["event_id"] in EXCLUDE:
            continue
        s = people[e["subject_id"]]
        result = replay(s["expected_utc"], s["latitude"], s["longitude"], e["date"] + "T12:00:00Z")
        outcome = result["professional_recognition"]
        counts[outcome["state"]] += 1
        seen.add(e["subject_id"])
        print(e["event_id"], s["split"], outcome["active_period"], outcome["state"], flush=True)
    print(len(seen), "people", counts)


if __name__ == "__main__":
    main()
