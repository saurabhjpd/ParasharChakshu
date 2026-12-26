"""V45-V49 Master Acceptance Guard — verifies live PostgreSQL releases, 3,076-verse ledger, operators & scoring safety."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "src"))

from sqlalchemy import text

from parashar.knowledge.universal_condition_engine import COMPARISON_OPERATORS, JYOTISH_OPERATORS
from parashar.persistence.config import load_persistence_config
from parashar.persistence.database import create_db_engine


def run_guard() -> dict[str, Any]:
    checks: dict[str, dict[str, Any]] = {}

    def rec(name: str, ok: bool, detail: Any) -> None:
        checks[name] = {"pass": bool(ok), "detail": detail}

    manifest_path = REPO_ROOT / "docs/v45_v49_final/DATABASE_RELEASE_MANIFEST.json"
    rec("manifest_present", manifest_path.is_file(), str(manifest_path))
    expected_v45 = json.loads(manifest_path.read_text(encoding="utf-8"))["candidate_02_rules"] if manifest_path.is_file() else 0

    cfg = load_persistence_config()
    eng = create_db_engine(cfg.url_for("app"), pool_size=2)
    try:
        with eng.connect() as conn:
            rels = dict(
                conn.execute(
                    text("SELECT release_code, rule_count FROM knowledge.knowledge_releases")
                ).all()
            )
            rec("v36_baseline_10632", rels.get("v36.0.0") == 10632, rels.get("v36.0.0"))
            rec("v45_c01_preserved_1960", rels.get("v45_candidate_01") == 1960, rels.get("v45_candidate_01"))
            rec("v45_c02_matches_manifest", rels.get("v45_candidate_02_complete") == expected_v45 and expected_v45 > 0, {"db": rels.get("v45_candidate_02_complete"), "manifest": expected_v45})
            rec("zero_unapproved_scoring", conn.execute(text("SELECT count(*) FROM knowledge.rules WHERE scoring_eligibility=TRUE AND expert_review_status<>'APPROVED'")).scalar_one() == 0, 0)
            rec("verses_3076", conn.execute(text("SELECT count(*) FROM sources.verses")).scalar_one() == 3076, 3076)
    finally:
        eng.dispose()

    cap_path = REPO_ROOT / "docs/v45_v49_final/capability_audit.json"
    if cap_path.is_file():
        cap = json.loads(cap_path.read_text(encoding="utf-8"))["summary"]
        rec("zero_unregistered_ops", len(cap.get("unregistered_ops", {})) == 0, cap.get("unregistered_ops"))
        rec("all_safe_empty_facts", cap["counts"].get("SAFE_EMPTY_FACTS") == cap["total_rules"], cap["counts"].get("SAFE_EMPTY_FACTS"))
    else:
        rec("capability_audit_present", False, str(cap_path))

    rec("required_operators_present", all(op in (COMPARISON_OPERATORS | JYOTISH_OPERATORS) for op in ("HOUSE", "DISPOSITOR", "GE", "GT_FACT", "LT_FACT")), True)

    rc_path = REPO_ROOT / "docs/v45_v49_final/real_chart_v45_evaluation.json"
    if rc_path.is_file():
        rc = json.loads(rc_path.read_text(encoding="utf-8"))
        rec("zero_invalid_on_real_charts", rc["ranchi_1200"]["status_counts"].get("INVALID", 0) == 0 and rc["singapore"]["status_counts"].get("INVALID", 0) == 0 and rc["london"]["status_counts"].get("INVALID", 0) == 0, "0 INVALID")
        rec("sg_vs_ldn_personalized", len(rc["sg_vs_ldn_diff"]["sg_only"]) > 0 and len(rc["sg_vs_ldn_diff"]["ldn_only"]) > 0, {"sg_only": len(rc["sg_vs_ldn_diff"]["sg_only"]), "ldn_only": len(rc["sg_vs_ldn_diff"]["ldn_only"])})
    else:
        rec("real_chart_eval_present", False, str(rc_path))

    ok = all(c["pass"] for c in checks.values())
    return {"guard": "V45_V49_MASTER", "status": "PASS" if ok else "FAIL", "checks": checks}


if __name__ == "__main__":
    res = run_guard()
    print(json.dumps(res, indent=2))
    sys.exit(0 if res["status"] == "PASS" else 1)
