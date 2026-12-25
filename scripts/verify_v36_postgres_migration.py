"""Master V36 PostgreSQL Knowledge Bank Acceptance Guard.

Connects to the actual running PostgreSQL database and fails hard if unavailable
or if any integrity, provenance, security, or parity check fails.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

from sqlalchemy import text
from sqlalchemy.exc import DBAPIError

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

from parashar.knowledge.postgres_repository import PostgresKnowledgeRepository
from parashar.persistence.config import load_persistence_config
from parashar.persistence.database import SCHEMAS, create_db_engine, ping_database

REQUIRED_XLSX = [f"{i:02d}_{name}.xlsx" for i, name in [
    (1, "KNOWLEDGE_INVENTORY"),
    (2, "DATABASE_SCHEMA"),
    (3, "TABLE_COLUMN_DICTIONARY"),
    (4, "SOURCE_MIGRATION_STATUS"),
    (5, "BOOK_CHAPTER_VERSE_MATRIX"),
    (6, "BPHS_MIGRATION"),
    (7, "DASHA_RULE_MIGRATION"),
    (8, "CLASSICAL_394_RULE_MIGRATION"),
    (9, "SANSKRIT_3076_MIGRATION"),
    (10, "CONDITION_OPERATOR_MATRIX"),
    (11, "RULE_OUTCOME_MAPPING"),
    (12, "RULE_DEPENDENCY_MATRIX"),
    (13, "UNSUPPORTED_RULES"),
    (14, "DUPLICATE_AND_VARIANT_REPORT"),
    (15, "DATA_RECONCILIATION"),
    (16, "JSON_POSTGRES_PARITY"),
    (17, "RUNTIME_CHART_COMPARISON"),
    (18, "PERFORMANCE_BENCHMARK"),
    (19, "DATABASE_SECURITY_AUDIT"),
    (20, "MASTER_MIGRATION_TRACKER"),
]]


def run_guard(*, check_deliverables: bool = True) -> dict[str, Any]:
    cfg = load_persistence_config()
    engine = create_db_engine(cfg.url_for("app"), pool_size=2)
    checks: dict[str, dict[str, Any]] = {}

    def record(name: str, ok: bool, detail: Any) -> None:
        checks[name] = {"pass": bool(ok), "detail": detail}

    try:
        ident = ping_database(engine)
        record("db_identity", ident["database"] == "parashar_knowledge", ident)

        with engine.connect() as conn:
            # pg_namespace shows all 8 schemas even when validation is strictly revoked from app role
            sc_count = conn.execute(
                text(
                    "SELECT count(*) FROM pg_namespace "
                    "WHERE nspname = ANY(:names)"
                ),
                {"names": list(SCHEMAS)},
            ).scalar_one()
            record("schema_count_8", sc_count == 8, int(sc_count))

            # pc_knowledge_app sees 7 schemas (122 tables); validation (11 tables) is strictly revoked
            tbl_count = conn.execute(
                text(
                    "SELECT count(*) FROM information_schema.tables "
                    "WHERE table_schema = ANY(:names)"
                ),
                {"names": list(SCHEMAS)},
            ).scalar_one()
            record("app_visible_tables_122", tbl_count == 122, int(tbl_count))

            val_blocked = False
            try:
                conn.execute(text("SELECT count(*) FROM validation.historical_subjects"))
                conn.rollback()
            except DBAPIError:
                val_blocked = True
                conn.rollback()
            record("validation_schema_restricted", val_blocked, val_blocked)

            rev = conn.execute(text("SELECT version_num FROM governance.alembic_version")).scalar_one()
            record("alembic_revision", rev == "0001_v36_initial", str(rev))

            books = conn.execute(text("SELECT count(*) FROM sources.books")).scalar_one()
            record("books_ge_6", books >= 6, int(books))

            verses = conn.execute(text("SELECT count(*) FROM sources.verses")).scalar_one()
            record("sanskrit_verses_3076", verses == 3076, int(verses))

            passages = conn.execute(text("SELECT count(*) FROM sources.passages")).scalar_one()
            record("dasha_passages_171", passages == 171, int(passages))

            rules_total = conn.execute(text("SELECT count(*) FROM knowledge.rules")).scalar_one()
            record("rules_populated", rules_total >= 9000, int(rules_total))

            v35_rules = conn.execute(
                text("SELECT count(*) FROM knowledge.rules WHERE origin_group = 'v29_v35_canonical'")
            ).scalar_one()
            record("v29_v35_rules_394", v35_rules == 394, int(v35_rules))

            v35_unsup = conn.execute(
                text(
                    "SELECT count(*) FROM knowledge.rules "
                    "WHERE origin_group = 'v29_v35_canonical' AND has_unsupported_predicate = TRUE"
                )
            ).scalar_one()
            record("v29_v35_unsupported_30", v35_unsup == 30, int(v35_unsup))

            unapproved_scoring = conn.execute(
                text(
                    "SELECT count(*) FROM knowledge.rules "
                    "WHERE scoring_eligibility = TRUE AND expert_review_status <> 'APPROVED'"
                )
            ).scalar_one()
            record("zero_unapproved_scoring", unapproved_scoring == 0, int(unapproved_scoring))

            fk_orphans = conn.execute(
                text(
                    "SELECT count(*) FROM knowledge.rule_versions rv "
                    "LEFT JOIN knowledge.rules r ON r.id = rv.rule_id WHERE r.id IS NULL"
                )
            ).scalar_one()
            record("zero_rule_version_orphans", fk_orphans == 0, int(fk_orphans))

            outcomes = conn.execute(text("SELECT count(*) FROM knowledge.rule_outcomes")).scalar_one()
            record("outcomes_populated", outcomes > 0, int(outcomes))

            # Verify app role CANNOT run DDL
            ddl_blocked = False
            try:
                conn.execute(text("CREATE TABLE knowledge._should_fail(id int);"))
                conn.rollback()
            except DBAPIError:
                ddl_blocked = True
                conn.rollback()
            record("app_role_cannot_ddl", ddl_blocked, ddl_blocked)

            mig_runs = conn.execute(
                text("SELECT count(*) FROM governance.import_runs WHERE status = 'COMPLETED'")
            ).scalar_one()
            record("completed_import_runs", mig_runs >= 1, int(mig_runs))

        # Test PostgresKnowledgeRepository live load
        repo = PostgresKnowledgeRepository(engine=engine, default_release="v36.0.0")
        loaded = repo.load_rules(origin_groups=("v29_v35_canonical",))
        record("pg_repo_loads_394_v35", len(loaded) == 394, len(loaded))

        # Check deliverables if requested
        if check_deliverables:
            v36_dir = REPO_ROOT / "docs/v36"
            missing = [fn for fn in REQUIRED_XLSX if not (v36_dir / fn).is_file()]
            record("deliverables_20_xlsx", len(missing) == 0, {"missing": missing})
    finally:
        engine.dispose()

    all_pass = all(c["pass"] for c in checks.values())
    return {"status": "PASS" if all_pass else "FAIL", "checks": checks}


if __name__ == "__main__":
    result = run_guard(check_deliverables="--skip-deliverables" not in sys.argv)
    print(json.dumps(result, indent=2))
    sys.exit(0 if result["status"] == "PASS" else 1)
