"""Reconcile the V60.2 review set with the current PostgreSQL research API."""

import argparse
import json
from collections import Counter
from pathlib import Path

from fastapi.testclient import TestClient
from sqlalchemy import text

from parashar.api.app import create_app
from parashar.knowledge.pg_backend_bridge import get_engine

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / "docs/v61"
QUERY = text("""
SELECT k.release_code, r.rule_id, r.source_id, v.id, s.sanskrit_text
FROM knowledge.knowledge_releases k
JOIN knowledge.release_members m ON m.release_id=k.id
JOIN knowledge.rule_versions v ON v.id=m.rule_version_id
JOIN knowledge.rules r ON v.rule_id=r.id
JOIN sources.verses s ON s.verse_uid=r.source_id
WHERE k.release_code IN ('v52_research_01','v60_integrated_research_01')
AND NOT k.is_active AND NOT r.scoring_eligibility
AND r.origin_group='v45_sanskrit_converted'
""")


def require(valid: bool, message: str) -> None:
    if not valid:
        raise ValueError(message)


def verify(refresh: bool = False) -> None:
    reviews = [
        r
        for name in ("ph_generic", "ph_special", "sc", "uk")
        for r in json.loads((DOC / (name + ".json")).read_text())
    ]
    ids = {r["rule_id"] for r in reviews}
    require(len(ids) == len(reviews) == 176, "Review coverage")
    require({r["batch"] for r in reviews} == {f"{i:03}" for i in range(1, 37)}, "Batch coverage")
    with get_engine().connect() as conn:
        records = conn.execute(QUERY).all()
    require(len(records) == 5784, "Release eligibility or source joins changed")
    versions = {
        k: {row[1]: tuple(row[2:]) for row in records if row[0] == k}
        for k in ("v52_research_01", "v60_integrated_research_01")
    }
    baseline = versions["v60_integrated_research_01"]
    require(len(baseline) == 2892 and baseline == versions["v52_research_01"], "Version drift")
    for r in reviews:
        uid, _, verse = baseline[r["rule_id"]]
        require(
            uid == r["verse_uid"] and r["anchor"].strip() and r["anchor"] in verse, r["rule_id"]
        )
        require(
            r["decision"] in {"IMPLEMENTED", "BLOCKED"} and bool(r["reason"] and r["reading"]),
            r["rule_id"],
        )
    with TestClient(create_app(enable_candidate_research=True)) as c:
        response = c.post(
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
        prediction = response.json()
        result = prediction.pop("candidate_research")
    with TestClient(create_app(enable_candidate_research=False)) as c:
        normal = c.post(
            response.request.url.raw_path.decode(),
            content=response.request.content,
            headers={"Content-Type": "application/json"},
        )
        normal.raise_for_status()
        public = normal.json()
        require("candidate_research" not in public, "Research leak")
        changed = [
            k for k in public.keys() | prediction.keys() if public.get(k) != prediction.get(k)
        ]
        require(not changed, f"Non-research output changed: {changed}")
    require(not result["affects_score"] and not result["scoring_eligibility"], "Scoring enabled")
    unknown = result["unresolved"]
    match = {x["rule_id"] for x in result["matched"]}
    traces = result["target_evaluations"]
    require(unknown.keys() <= ids and traces.keys() <= ids, "Unexpected changed rules")
    counts = result["status_counts"]
    require(
        sum(counts.values()) == 2892
        and set(counts) == {"MATCH", "NO_MATCH", "NOT_APPLICABLE", "UNKNOWN"},
        "Unexpected states",
    )
    require(len(unknown) == counts["UNKNOWN"] and len(match) == counts["MATCH"], "Missing evidence")
    audit = {}
    for r in reviews:
        rid = r["rule_id"]
        if rid in traces:
            entry = traces[rid]
            state = entry["status"]
            require(all(t["status"] in counts for t in entry["targets"]), rid)
        elif rid in unknown:
            state = "UNKNOWN"
        else:
            require(rid in ("UK-K1C8-08-LUNAR-ECL", "UK-K1C8-08-SOLAR-ECL"), rid)
            state = "NO_MATCH"
        require(
            (state == "UNKNOWN") == (rid in unknown) and (state == "MATCH") == (rid in match), rid
        )
        require(state == "UNKNOWN" or r["decision"] == "IMPLEMENTED", rid)
        audit[rid] = {
            "batch": r["batch"],
            "status": state,
            "missing": unknown.get(rid, []),
            "target_counts": dict(
                Counter(t["status"] for t in traces.get(rid, {}).get("targets", []))
            ),
        }
    totals = Counter(r["status"] for r in audit.values())
    require(
        counts["MATCH"] == 332 + totals["MATCH"]
        and counts["NO_MATCH"] == 2329 + totals["NO_MATCH"]
        and counts["NOT_APPLICABLE"] == 55,
        "Baseline drift",
    )
    payload = {
        "verse_records": len({r["verse_uid"] for r in reviews}),
        "decisions": dict(Counter(r["decision"] for r in reviews)),
        "results": dict(totals),
        "rules": audit,
    }
    out = DOC / "ranchi_review.json"
    if refresh:
        out.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n")
    require(json.loads(out.read_text()) == payload, "Stale evidence")
    print("PASS", payload["verse_records"], payload["decisions"], payload["results"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--refresh", action="store_true")
    verify(parser.parse_args().refresh)
