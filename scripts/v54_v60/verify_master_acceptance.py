"""V54-V60 Master Acceptance Guard — verifies live PostgreSQL, V53->V60 UNKNOWN drop & zero regressions."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "src"))

from sqlalchemy import text

from parashar.persistence.config import load_persistence_config
from parashar.persistence.database import create_db_engine


def run_guard() -> dict[str, Any]:
    checks: dict[str, dict[str, Any]] = {}

    def rec(name: str, ok: bool, detail: Any) -> None:
        checks[name] = {"pass": bool(ok), "detail": detail}

    cfg = load_persistence_config()
    eng = create_db_engine(cfg.url_for("app"), pool_size=2)
    try:
        with eng.connect() as conn:
            rels = dict(conn.execute(text("SELECT release_code, rule_count FROM knowledge.knowledge_releases")).all())
            for rc, exp in [
                ("v36.0.0", 10632),
                ("v45_candidate_01", 1960),
                ("v45_candidate_02_complete", 2892),
                ("v51_candidate_03_verified", 2892),
                ("v52_research_01", 2892),
                ("v53_legacy_research_01", 30),
            ]:
                rec(f"release_{rc}", rels.get(rc) == exp, rels.get(rc))
            rec("zero_unapproved_scoring", conn.execute(text("SELECT count(*) FROM knowledge.rules WHERE scoring_eligibility=TRUE AND expert_review_status<>'APPROVED'")).scalar_one() == 0, 0)
    finally:
        eng.dispose()

    tm_path = REPO_ROOT / "docs/v54_v60/UNKNOWN_TRANSITION_MATRIX.json"
    if tm_path.is_file():
        tm = json.loads(tm_path.read_text(encoding="utf-8"))
        rec("v53_unknown_reduced", tm["v60_unknown_count"] < tm["v53_unknown_count"], {"v53": tm["v53_unknown_count"], "v60": tm["v60_unknown_count"], "resolved": tm["resolved_count"]})
        rec("zero_new_unknowns", tm["new_unknown_count"] == 0, tm["new_unknown_count"])
    else:
        rec("transition_matrix_present", False, str(tm_path))

    rc_path = REPO_ROOT / "docs/v54_v60/REAL_CHART_RESULTS.json"
    if rc_path.is_file():
        rc = json.loads(rc_path.read_text(encoding="utf-8"))
        for k in ("ranchi_1200", "ranchi_1209", "singapore", "london"):
            sc = rc[k]["status_counts"]
            rec(f"{k}_zero_invalid", sc.get("INVALID", 0) == 0, sc.get("INVALID", 0))
            rec(f"{k}_total_2892", sum(sc.values()) == 2892, sum(sc.values()))
        rec("ranchi_sukshma_ve_to_su", rc["ranchi_1200"]["period"][3] == "VE" and rc["ranchi_1209"]["period"][3] == "SU", {"1200": rc["ranchi_1200"]["period"], "1209": rc["ranchi_1209"]["period"]})
    else:
        rec("real_chart_results_present", False, str(rc_path))

    ok = all(c["pass"] for c in checks.values())
    return {"guard": "V54_V60_MASTER", "status": "PASS" if ok else "FAIL", "checks": checks}


if __name__ == "__main__":
    res = run_guard()
    print(json.dumps(res, indent=2))
    sys.exit(0 if res["status"] == "PASS" else 1)
