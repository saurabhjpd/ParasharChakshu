"""Recheck all V52 unknown IDs on the fixed Ranchi chart without storing chart text."""

import json
from pathlib import Path

from fastapi.testclient import TestClient

from parashar.api.app import create_app


def verify():
    audit = json.loads(Path("docs/v53/RANCHI_RULE_AUDIT.json").read_text())
    if len(audit) != 1185:
        raise ValueError("Wrong V52 cohort")
    with TestClient(create_app(enable_candidate_research=True)) as client:
        response = client.post(
            "/v1/kundali/predict?as_of_utc=2026-07-04T06:30:00Z",
            json={
                "local": "1985-07-04T09:10:00",
                "latitude": 23.3432,
                "longitude": 85.3094,
                "zone": "Asia/Kolkata",
                "gender": "M",
            },
        )
        response.raise_for_status()
        result = response.json()["candidate_research"]
    unknown = result["unresolved"]
    matches = {row["rule_id"] for row in result["matched"]}
    legacy = result["legacy_research"]
    if (
        result["status_counts"]
        != {"MATCH": 152, "NO_MATCH": 1893, "NOT_APPLICABLE": 55, "UNKNOWN": 792}
        or result["missing_outcomes"]
        or result["affects_score"]
    ):
        raise ValueError("Unexpected status, outcome or score change")
    if (
        len(legacy["states"]) != 30
        or set(legacy["states"].values()) - {"MATCH", "NO_MATCH"}
        or legacy["affects_score"]
    ):
        raise ValueError("Legacy release incomplete")
    if set(unknown) - audit.keys():
        raise ValueError("New unknowns")
    for rid, item in audit.items():
        actual = "UNKNOWN" if rid in unknown else "MATCH" if rid in matches else "NO_MATCH"
        if item != {"status": actual, "missing": unknown.get(rid, [])}:
            raise ValueError(rid)
    print(
        json.dumps(
            {
                "status": "PARTIALLY_COMPLETE",
                "legacy_evaluations": len(legacy["states"]),
                "original_unknowns": len(audit),
                "remaining": len(unknown),
                "resolved": len(audit) - len(unknown),
            }
        )
    )


if __name__ == "__main__":
    verify()
