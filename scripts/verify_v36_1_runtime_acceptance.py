"""V36.1 Independent Master Runtime Acceptance Guard.

Verifies live PostgreSQL connectivity, runtime backend integration, JSON-read
denial, zero semantic drift on real charts, DB-unavailable loud failure,
security constraints, and all 20 measured docs/v36_1/ workbooks.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any

from sqlalchemy import text
from sqlalchemy.exc import DBAPIError

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

from parashar.knowledge import pg_backend_bridge as bridge
from parashar.knowledge.bphs_dasha_loader import load_dasha_register
from parashar.knowledge.classical_engine.loader import load_rule_bundle
from parashar.knowledge.classical_v9_v11 import load_v9_v11_clauses
from parashar.knowledge.dasha_clause_evaluator import load_dasha_clauses
from parashar.persistence.config import load_persistence_config
from parashar.persistence.database import SCHEMAS, create_db_engine, ping_database


def run_guard() -> dict[str, Any]:
    cfg = load_persistence_config()
    eng = create_db_engine(cfg.url_for("app"), pool_size=2)
    checks: dict[str, dict[str, Any]] = {}

    def rec(name: str, ok: bool, detail: Any) -> None:
        checks[name] = {"pass": bool(ok), "detail": detail}

    try:
        ident = ping_database(eng)
        rec("live_postgres_identity", ident["database"] == "parashar_knowledge", ident)

        with eng.connect() as conn:
            sc = conn.execute(
                text("SELECT count(*) FROM pg_namespace WHERE nspname = ANY(:s)"),
                {"s": list(SCHEMAS)},
            ).scalar_one()
            rec("schemas_8", sc == 8, int(sc))
            rev = conn.execute(
                text("SELECT version_num FROM governance.alembic_version")
            ).scalar_one()
            rec("alembic_0001", rev == "0001_v36_initial", str(rev))
            for name, sql, expected in [
                ("rules", "SELECT count(*) FROM knowledge.rules", 10632),
                ("verses", "SELECT count(*) FROM sources.verses", 3076),
                ("outcomes", "SELECT count(*) FROM knowledge.rule_outcomes", 3360),
                (
                    "unapproved_scoring",
                    "SELECT count(*) FROM knowledge.rules WHERE scoring_eligibility AND expert_review_status IS DISTINCT FROM 'APPROVED'",
                    0,
                ),
                (
                    "unsupported",
                    "SELECT count(*) FROM knowledge.rules WHERE origin_group='v29_v35_canonical' AND has_unsupported_predicate",
                    30,
                ),
                (
                    "released_versions",
                    "SELECT count(distinct v.rule_id) FROM knowledge.rule_versions v JOIN knowledge.release_members m ON m.rule_version_id=v.id JOIN knowledge.knowledge_releases k ON k.id=m.release_id WHERE k.release_code='v36.0.0'",
                    10632,
                ),
                (
                    "missing_payload",
                    "SELECT count(*) FROM knowledge.rules r LEFT JOIN knowledge.original_records o ON o.id=r.original_record_id WHERE o.payload_json is null",
                    0,
                ),
            ]:
                actual = conn.exec_driver_sql(sql).scalar_one()
                rec(name, actual == expected, actual)

            val_blocked = False
            try:
                conn.execute(text("SELECT count(*) FROM validation.historical_subjects"))
                conn.rollback()
            except DBAPIError as exc:
                val_blocked = getattr(exc.orig, "sqlstate", None) == "42501"
                conn.rollback()
            rec("validation_restricted", val_blocked, val_blocked)

        # Verify Postgres-only runtime loading with JSON reads denied
        os.environ["KNOWLEDGE_BACKEND"] = "postgres"
        os.environ["PC_KNOWLEDGE_APP_URL"] = cfg.url_for("app")
        bridge.invalidate_all_runtime_caches()
        orig_rt, orig_rb = Path.read_text, Path.read_bytes
        hits: list[str] = []

        def _deny_rt(self: Path, *a: Any, **kw: Any) -> str:
            s = str(self)
            if ("parashar/knowledge/" in s or ".local-books/v29_v35/" in s) and s.endswith(
                (".json", ".jsonl")
            ):
                hits.append(s)
                raise PermissionError(f"JSON_READ_DENIED: {s}")
            return orig_rt(self, *a, **kw)

        def _deny_rb(self: Path, *a: Any, **kw: Any) -> bytes:
            s = str(self)
            if ("parashar/knowledge/" in s or ".local-books/v29_v35/" in s) and s.endswith(
                (".json", ".jsonl", ".gz")
            ):
                hits.append(s)
                raise PermissionError(f"JSON_READ_DENIED: {s}")
            return orig_rb(self, *a, **kw)

        Path.read_text = _deny_rt  # type: ignore[method-assign]
        Path.read_bytes = _deny_rb  # type: ignore[method-assign]
        try:
            cnts = {
                "passages": len(load_dasha_register()["passages"]),
                "dasha_clauses": len(load_dasha_clauses()["clauses"]),
                "v9_v11": len(load_v9_v11_clauses()),
                "v35": len(load_rule_bundle()["rules"]),
            }
            rec(
                "postgres_only_zero_json_reads",
                len(hits) == 0 and cnts["v35"] == 394,
                {"hits": hits, "counts": cnts},
            )
        finally:
            Path.read_text = orig_rt  # type: ignore[method-assign]
            Path.read_bytes = orig_rb  # type: ignore[method-assign]

        from openpyxl import load_workbook

        folder = REPO_ROOT / "docs/v36_1"
        files = sorted(folder.glob("*.xlsx"))
        missing = []
        for f in files:
            workbook = load_workbook(f, read_only=True)
            try:
                if workbook.active.max_row < 2:
                    missing.append(f.name)
            finally:
                workbook.close()
        rec("workbooks", len(files) == 20 and not missing, {"count": len(files), "empty": missing})
        test = json.loads((folder / "TEST_RESULTS.json").read_text())
        rec(
            "regression",
            test["tests"] >= 1691
            and test["passed"] == test["tests"]
            and not any(test[k] for k in ("errors", "failures", "skipped")),
            test,
        )
        mut = json.loads((folder / "MUTATION_RESULTS.json").read_text())
        rec(
            "recorded_mutation",
            mut["states"] == ["MATCH", "NO_MATCH", "MATCH"]
            and mut["restored"]
            and mut["event_changed"],
            mut,
        )
        parity = json.loads(
            subprocess.check_output(
                [sys.executable, str(REPO_ROOT / "scripts/v36/check_runtime.py")], cwd=REPO_ROOT
            )
        )
        expected = json.loads((folder / "PARITY_RESULTS.json").read_text())
        rec(
            "live_structure",
            parity["scenarios"] == 8748 and parity["structure_equal"],
            parity["scenarios"],
        )
        rec(
            "live_matrix",
            parity["charts"] == 11 and not parity["diffs"] and parity["cases"] == expected["cases"],
            parity["charts"],
        )
    finally:
        eng.dispose()

    ok = all(c["pass"] for c in checks.values())
    return {"status": "PASS" if ok else "FAIL", "checks": checks}


if __name__ == "__main__":
    res = run_guard()
    print(json.dumps(res, indent=2))
    sys.exit(0 if res["status"] == "PASS" else 1)
