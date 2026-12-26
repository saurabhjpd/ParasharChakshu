"""V54-V60 Master Acceptance Guard — verifies live PostgreSQL, V53->V60 UNKNOWN drop & zero regressions."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from fastapi.testclient import TestClient

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "src"))

from sqlalchemy import text

from parashar.api.app import create_app
from parashar.persistence.config import load_persistence_config
from parashar.persistence.database import create_db_engine


def run_guard(refresh: bool = False) -> dict[str, Any]:
    checks: dict[str, dict[str, Any]] = {}

    def rec(name: str, ok: bool, detail: Any) -> None:
        checks[name] = {"pass": bool(ok), "detail": detail}

    cfg = load_persistence_config()
    eng = create_db_engine(cfg.url_for("app"), pool_size=2)
    try:
        with eng.connect() as conn:
            rels = dict(
                conn.execute(
                    text("SELECT release_code, rule_count FROM knowledge.knowledge_releases")
                ).all()
            )
            for rc, exp in [
                ("v36.0.0", 10632),
                ("v45_candidate_01", 1960),
                ("v45_candidate_02_complete", 2892),
                ("v51_candidate_03_verified", 2892),
                ("v52_research_01", 2892),
                ("v53_legacy_research_01", 30),
            ]:
                rec(f"release_{rc}", rels.get(rc) == exp, rels.get(rc))
            rec(
                "zero_unapproved_scoring",
                conn.execute(
                    text(
                        "SELECT count(*) FROM knowledge.rules WHERE scoring_eligibility=TRUE AND expert_review_status<>'APPROVED'"
                    )
                ).scalar_one()
                == 0,
                0,
            )
    finally:
        eng.dispose()

    directory = REPO_ROOT / "docs/v54_v60"
    audit = json.loads((REPO_ROOT / "docs/v53/RANCHI_RULE_AUDIT.json").read_text())
    cohort = {rid for rid, item in audit.items() if item["status"] == "UNKNOWN"}
    rec("baseline", len(cohort) == 792, len(cohort))
    ranchi = ("1985-07-04T09:10:00", 23.3432, 85.3094, "Asia/Kolkata")
    charts = {
        "ranchi_1200": (*ranchi, "2026-07-04T06:30:00Z"),
        "ranchi_1209": (*ranchi, "2026-07-04T06:39:00Z"),
        "singapore": (
            "1990-05-15T13:00:00",
            1.35,
            103.82,
            "Asia/Singapore",
            "2015-11-03T00:00:00Z",
        ),
        "london": ("1990-05-15T06:00:00", 51.5, -0.12, "Europe/London", "2015-11-03T00:00:00Z"),
    }
    rc = {}
    remaining = {}
    with TestClient(create_app(enable_candidate_research=True)) as client:
        for name, (local, lat, lon, zone, instant) in charts.items():
            resp = client.post(
                "/v1/kundali/predict",
                params={"as_of_utc": instant},
                json={
                    "local": local,
                    "latitude": lat,
                    "longitude": lon,
                    "zone": zone,
                    "gender": "M",
                },
            )
            resp.raise_for_status()
            d = resp.json()["candidate_research"]
            sc = d["status_counts"]
            rc[name] = {"period": d["period"], "status_counts": sc}
            rec(
                name + "_total",
                sum(sc.values()) == 2892
                and not set(sc) - {"MATCH", "NO_MATCH", "UNKNOWN", "NOT_APPLICABLE"}
                and not d["missing_outcomes"],
                sc,
            )
            legacy = d["legacy_research"]
            rec(
                name + "_legacy",
                len(legacy["states"]) == 30
                and set(legacy["states"].values()) <= {"MATCH", "NO_MATCH"}
                and not legacy["affects_score"],
                len(legacy["states"]),
            )
            rec(
                name + "_research",
                not d["affects_score"]
                and not d["scoring_eligibility"]
                and d["release_code"] == "v52_research_01",
                d["release_code"],
            )
            if name == "ranchi_1200":
                remaining = d["unresolved"]
                rec(
                    "unknown_ledger",
                    len(remaining) == sc["UNKNOWN"] and all(remaining.values()),
                    len(remaining),
                )
    rec(
        "sukshma_transition",
        rc["ranchi_1200"]["period"][3] == "VE" and rc["ranchi_1209"]["period"][3] == "SU",
        True,
    )
    resolved = sorted(cohort - remaining.keys())
    new = sorted(remaining.keys() - cohort)
    tm = {
        "v53_unknown_count": len(cohort),
        "v60_unknown_count": len(remaining),
        "resolved_count": len(resolved),
        "new_unknown_count": len(new),
        "resolved_rule_ids": resolved,
        "new_unknown_rule_ids": new,
    }
    rec("unknown_reduction", bool(resolved) and not new, len(resolved))
    for filename, data in (
        ("REAL_CHART_RESULTS.json", rc),
        ("UNKNOWN_TRANSITION_MATRIX.json", tm),
        ("REMAINING_UNKNOWN.json", remaining),
    ):
        path = directory / filename
        if refresh and all(v["pass"] for v in checks.values()):
            path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
        rec(filename, path.exists() and json.loads(path.read_text()) == data, "live comparison")
    ok = all(c["pass"] for c in checks.values())
    return {"guard": "V54_V60_MASTER", "status": "PASS" if ok else "FAIL", "checks": checks}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--refresh", action="store_true")
    res = run_guard(parser.parse_args().refresh)
    print(json.dumps(res, indent=2))
    sys.exit(0 if res["status"] == "PASS" else 1)
