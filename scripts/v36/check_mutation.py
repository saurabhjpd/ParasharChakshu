"""Verify that an isolated QA release changes event evidence and resets on rollback."""

import json
import os
import re
import sys

from sqlalchemy.engine import make_url

from parashar.persistence.config import load_persistence_config


def main(database):
    if not re.fullmatch(r"pc361qa_\d+", database):
        raise ValueError("Pass the isolated database restored for test_release.sql")
    os.environ["KNOWLEDGE_BACKEND"] = "postgres"
    url = make_url(load_persistence_config().url_for("app")).set(database=database)
    os.environ["PC_KNOWLEDGE_APP_URL"] = url.render_as_string(hide_password=False)
    from fastapi.testclient import TestClient

    from parashar.api.app import create_app
    from parashar.knowledge.pg_backend_bridge import set_release_override
    from parashar.timeephem.ephemeris import SkyfieldEphemeris

    payload = {
        "local": "1985-07-04T09:10:00",
        "latitude": 23.3432,
        "longitude": 85.3094,
        "zone": "Asia/Kolkata",
        "gender": "M",
    }
    results = []
    with TestClient(create_app(SkyfieldEphemeris())) as client:
        for release in ("v36.0.0", "qa_mutation", "v36.0.0"):
            set_release_override(release)
            r = client.post(
                "/v1/kundali/predictive-matrix?as_of_utc=2026-07-04T06:30:00Z", json=payload
            )
            r.raise_for_status()
            x = r.json()
            state = next(
                row["status"] for row in x["matrix"]["rows"] if row["rule_id"] == "JU-ME-C03-O1"
            )
            event = x["event_judgements_20"]["events"]["financial_gain"]
            results.append((state, event))
    states = [r[0] for r in results]
    print(
        json.dumps(
            {
                "rule": "JU-ME-C03-O1",
                "states": states,
                "event_states": [e["final_event_state"] for _, e in results],
                "event_changed": results[0][1] != results[1][1],
                "restored": results[0] == results[2],
            }
        )
    )
    if (
        states != ["MATCH", "NO_MATCH", "MATCH"]
        or results[0] != results[2]
        or results[0][1] == results[1][1]
    ):
        raise RuntimeError("Rule version did not alter and restore API evidence")


if __name__ == "__main__":
    main(sys.argv[1])
