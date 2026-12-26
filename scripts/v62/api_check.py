"""Confirm replayed domain scores, event states and research counts against create_app."""

import argparse
import json
import os
from datetime import UTC, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from fastapi.testclient import TestClient

from parashar.api.app import create_app


def check(cases, records):
    backend = os.environ["KNOWLEDGE_BACKEND"]
    sample = next(c for c in cases if c["birth"]["local_time"][:4] > "1900")
    expected = next(r for r in records if r["case"] == sample["case_id"])
    b = sample["birth"]
    instant = datetime(expected["year"], 1, 1, tzinfo=ZoneInfo(b["zone"])).astimezone(UTC)
    payload = {
        "local": b["local_time"],
        "zone": b["zone"],
        "latitude": b["latitude"],
        "longitude": b["longitude"],
        "gender": sample["gender"],
    }
    with TestClient(create_app(enable_candidate_research=backend == "postgres")) as client:

        def request(endpoint):
            resp = client.post(
                "/v1/kundali/" + endpoint, json=payload, params={"as_of_utc": instant.isoformat()}
            )
            resp.raise_for_status()
            return resp.json()

        pred = request("predict")
        mat = request("predictive-matrix")
        scores = {d["domain"]: d["activation_score"] for d in pred["domains"]}
        states = {
            k: v["final_event_state"] for k, v in mat["event_judgements_20"]["events"].items()
        }
        if scores != expected["scores"] or states != expected["events"]:
            raise ValueError("Replay mismatch")
        if (
            backend == "postgres"
            and pred["candidate_research"]["status_counts"] != expected["research"]
        ):
            raise ValueError("Research mismatch")
        if backend == "json" and "candidate_research" in pred:
            raise ValueError("Unexpected research response")
        print(backend, "PASS", len(scores), len(states))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("cases", type=Path)
    p.add_argument("replays", type=Path)
    a = p.parse_args()
    check(json.loads(a.cases.read_text()), map(json.loads, a.replays.read_text().splitlines()))
