"""V43 Master Acceptance Guard (honest, live DB + 43 workbooks check)."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

from sqlalchemy import text

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

from parashar.knowledge.hindi_prediction_glossary import HINDI_PREDICTION_GLOSSARY
from parashar.persistence.config import load_persistence_config
from parashar.persistence.database import create_db_engine


def run_guard() -> dict[str, Any]:
    cfg = load_persistence_config()
    eng = create_db_engine(cfg.url_for("app"), pool_size=2)
    checks: dict[str, dict[str, Any]] = {}

    def rec(name: str, ok: bool, detail: Any) -> None:
        checks[name] = {"pass": bool(ok), "detail": detail}

    try:
        with eng.connect() as conn:
            rec("rules_10632", conn.execute(text("SELECT count(*) FROM knowledge.rules")).scalar_one() == 10632, 10632)
            rec("verses_3076", conn.execute(text("SELECT count(*) FROM sources.verses")).scalar_one() == 3076, 3076)
            rec("unsupported_30_preserved", conn.execute(text("SELECT count(*) FROM knowledge.rules WHERE origin_group='v29_v35_canonical' AND has_unsupported_predicate=TRUE")).scalar_one() == 30, 30)
            rec("zero_unapproved_scoring", conn.execute(text("SELECT count(*) FROM knowledge.rules WHERE scoring_eligibility=TRUE AND expert_review_status<>'APPROVED'")).scalar_one() == 0, 0)

        wdir = REPO_ROOT / "docs/v36_2_v43"
        xlsx_cnt = len(list(wdir.glob("*.xlsx"))) if wdir.is_dir() else 0
        rec("workbooks_43", xlsx_cnt == 43, xlsx_cnt)
        rec("hindi_glossary_23", len(HINDI_PREDICTION_GLOSSARY) == 23, len(HINDI_PREDICTION_GLOSSARY))

        ma_path = wdir / "MASTER_ACCEPTANCE.json"
        rec("master_json_present", ma_path.is_file(), str(ma_path))
        if ma_path.is_file():
            ma = json.loads(ma_path.read_text(encoding="utf-8"))
            rec("ranchi_july4_sukshma_ve_to_su", ma.get("ranchi_july4_1200_ist", [None]*4)[3] == "VE" and ma.get("ranchi_july4_1209_ist", [None]*4)[3] == "SU", {"before": ma.get("ranchi_july4_1200_ist"), "after": ma.get("ranchi_july4_1209_ist")})
    finally:
        eng.dispose()

    ok = all(c["pass"] for c in checks.values())
    return {"status": "PASS" if ok else "FAIL", "checks": checks}


if __name__ == "__main__":
    res = run_guard()
    print(json.dumps(res, indent=2))
    sys.exit(0 if res["status"] == "PASS" else 1)
