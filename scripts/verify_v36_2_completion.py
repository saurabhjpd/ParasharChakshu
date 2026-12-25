"""V36.2 Completion Guard — verifies PostgreSQL-only runtime loading and release isolation."""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

from sqlalchemy import text

from parashar.knowledge import (
    bphs_dasha_loader,
    classical_v9_v11,
    dasha_clause_evaluator,
    pg_backend_bridge,
)
from parashar.knowledge.classical_engine import loader as v35_loader
from parashar.persistence.config import load_persistence_config
from parashar.persistence.database import create_db_engine


def run_guard() -> dict[str, Any]:
    prev = os.environ.get("KNOWLEDGE_BACKEND")
    os.environ["KNOWLEDGE_BACKEND"] = "postgres"
    pg_backend_bridge.invalidate_all_runtime_caches()
    checks: dict[str, dict[str, Any]] = {}

    def rec(name: str, ok: bool, detail: Any) -> None:
        checks[name] = {"pass": bool(ok), "detail": detail}

    try:
        cfg = load_persistence_config()
        eng = create_db_engine(cfg.url_for("app"), pool_size=2)
        try:
            with eng.connect() as conn:
                rel = conn.execute(
                    text("SELECT release_code, is_active FROM knowledge.knowledge_releases WHERE release_code='v36.0.0'")
                ).one_or_none()
                rec("v36_release_active", rel is not None and bool(rel[1]), str(rel))
                cnt = conn.execute(text("SELECT count(*) FROM knowledge.rules")).scalar_one()
                rec("rules_count_10632", cnt == 10632, cnt)
        finally:
            eng.dispose()

        rec("mode_postgres", pg_backend_bridge.active_backend_mode() == "postgres", pg_backend_bridge.active_backend_mode())
        reg = bphs_dasha_loader.load_dasha_register()
        passages = reg.get("passages", reg.get("records", [])) if isinstance(reg, dict) else []
        rec("dasha_passages_171", len(passages) == 171, len(passages))

        waves = pg_backend_bridge.pg_load_bphs_wave_rules()
        rec("bphs_waves_819", len(waves) == 819, len(waves))

        dc = dasha_clause_evaluator.load_dasha_clauses()
        clauses = dc.get("clauses", []) if isinstance(dc, dict) else []
        rec("dasha_clauses_262", len(clauses) == 262, len(clauses))

        v9 = classical_v9_v11.load_v9_v11_clauses()
        rec("v9_v11_clauses_583", len(v9) == 583, len(v9))

        v35 = v35_loader.load_rule_bundle()
        rec("v35_rules_394", len(v35.get("rules", [])) == 394, len(v35.get("rules", [])))
        rec("v35_pg_path", str(v35.get("path", "")).startswith("postgresql://"), v35.get("path"))

        wb = REPO_ROOT / "docs/v36_2_v43/02_DATABASE_RUNTIME_COVERAGE.xlsx"
        rec("workbook_02_present", wb.is_file(), str(wb))
    finally:
        if prev is None:
            os.environ.pop("KNOWLEDGE_BACKEND", None)
        else:
            os.environ["KNOWLEDGE_BACKEND"] = prev

    ok = all(c["pass"] for c in checks.values())
    return {"guard": "V36.2", "status": "PASS" if ok else "FAIL", "checks": checks}


if __name__ == "__main__":
    res = run_guard()
    print(json.dumps(res, indent=2))
    sys.exit(0 if res["status"] == "PASS" else 1)
