"""Compare a paired historical replay to the opt-in and public HTTP contracts."""

import json
import sys
from datetime import UTC, datetime
from zoneinfo import ZoneInfo

from fastapi.testclient import TestClient

from parashar.api.app import create_app
from parashar.decision_intelligence.v63_features import research_event_scores
from scripts.v63.benchmark import require
from scripts.v63.replay import schedule


def verify(path):
    cid, local, lat, lon, zone, gender, years = next(
        r for r in schedule() if r[1].year >= 1901 and len(r[-1]) == 2 and max(r[-1]) < 2025
    )
    with open(path) as stream:
        rows = {w["year"]: w for w in map(json.loads, stream) if w["case_id"] == cid}
    body = {
        "local": local.isoformat(),
        "latitude": lat,
        "longitude": lon,
        "zone": zone,
        "gender": gender,
    }
    for enabled in (False, True):
        with TestClient(create_app(enable_candidate_research=enabled)) as client:
            for year in years:
                instant = datetime(year, 1, 1, tzinfo=ZoneInfo(zone)).astimezone(UTC)
                res = client.post(
                    "/v1/kundali/predict", params={"as_of_utc": instant.isoformat()}, json=body
                )
                res.raise_for_status()
                data = res.json()
                w = rows[year]
                require(
                    {d["domain"]: d["activation_score"] for d in data["domains"]} == w["scores"],
                    "Domain drift",
                )
                require(("candidate_research" in data) == enabled, "Research flag failed")
                if enabled:
                    expected = research_event_scores(
                        {
                            "matched": [{"rule_id": x} for x in w["matched"]],
                            "unresolved": w["unresolved"],
                        }
                    )
                    require(
                        data["candidate_research"]["event_scores_v63"] == expected,
                        "Research mismatch",
                    )
    print("PASS paired HTTP replay and isolation")


if __name__ == "__main__":
    verify(sys.argv[1])
