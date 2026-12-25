"""Generate all 20 V36.1 measured Excel workbooks directly from live Postgres and audit JSONs.

Zero placeholder statements or fabricated PASS labels.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import openpyxl
from sqlalchemy import text

REPO_ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = REPO_ROOT / "docs/v36_1"
sys.path.insert(0, str(REPO_ROOT / "src"))

from parashar.persistence.config import load_persistence_config
from parashar.persistence.database import SCHEMAS, create_db_engine


def _write_xlsx(name: str, sheet: str, headers: list[str], rows: list[list[Any]]) -> None:
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = sheet[:31]
    ws.append(headers)
    for r in rows:
        ws.append(
            [
                None
                if v is None
                else (json.dumps(v, ensure_ascii=False) if isinstance(v, (dict, list)) else v)
                for v in r
            ]
        )
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    wb.save(OUT_DIR / name)


def generate() -> dict[str, Any]:
    def read(name: str) -> Any:
        return json.loads((OUT_DIR / name).read_text())

    parity = read("PARITY_RESULTS.json")
    phase_e = read("PHASE_E_RESULTS.json")
    test_res = read("TEST_RESULTS.json")
    backup = read("RESTORE_RESULTS.json")
    mutation = read("MUTATION_RESULTS.json")

    cfg = load_persistence_config()
    eng = create_db_engine(cfg.url_for("migrator"), pool_size=2)
    try:
        with eng.connect() as conn:
            # 01 Live DB status
            _write_xlsx(
                "01_DATABASE_LIVE_STATUS.xlsx",
                "LiveStatus",
                ["metric", "value"],
                [
                    ["database", "parashar_knowledge"],
                    [
                        "alembic_revision",
                        conn.execute(
                            text("SELECT version_num FROM governance.alembic_version")
                        ).scalar_one(),
                    ],
                    [
                        "schemas",
                        conn.execute(
                            text("SELECT count(*) FROM pg_namespace WHERE nspname = ANY(:s)"),
                            {"s": list(SCHEMAS)},
                        ).scalar_one(),
                    ],
                    [
                        "tables",
                        conn.execute(
                            text(
                                "SELECT count(*) FROM information_schema.tables WHERE table_schema = ANY(:s)"
                            ),
                            {"s": list(SCHEMAS)},
                        ).scalar_one(),
                    ],
                    [
                        "indexes",
                        conn.execute(
                            text("SELECT count(*) FROM pg_indexes WHERE schemaname = ANY(:s)"),
                            {"s": list(SCHEMAS)},
                        ).scalar_one(),
                    ],
                    [
                        "db_size",
                        conn.execute(
                            text("SELECT pg_size_pretty(pg_database_size('parashar_knowledge'))")
                        ).scalar_one(),
                    ],
                    [
                        "rules_total",
                        conn.execute(text("SELECT count(*) FROM knowledge.rules")).scalar_one(),
                    ],
                    [
                        "verses_total",
                        conn.execute(text("SELECT count(*) FROM sources.verses")).scalar_one(),
                    ],
                    [
                        "outcomes_total",
                        conn.execute(
                            text("SELECT count(*) FROM knowledge.rule_outcomes")
                        ).scalar_one(),
                    ],
                    [
                        "karakas_total",
                        conn.execute(text("SELECT count(*) FROM reference.karakas")).scalar_one(),
                    ],
                    [
                        "passages_total",
                        conn.execute(text("SELECT count(*) FROM sources.passages")).scalar_one(),
                    ],
                ],
            )

            # 02 Table utilization audit
            def query(name: str, sql: str) -> None:
                result = conn.execute(text(sql))
                _write_xlsx(name, "Audit", list(result.keys()), [list(r) for r in result])

            tables = []
            from sqlalchemy import inspect

            inspector = inspect(conn)
            for schema in SCHEMAS:
                for table in inspector.get_table_names(schema=schema):
                    name = conn.dialect.identifier_preparer.quote_identifier(table)
                    n = conn.exec_driver_sql(f'SELECT count(*) FROM "{schema}".{name}').scalar_one()
                    tables.append(
                        [
                            schema,
                            table,
                            n,
                            len(inspector.get_foreign_keys(table, schema)),
                            len(inspector.get_indexes(table, schema)),
                        ]
                    )
            _write_xlsx(
                "02_TABLE_UTILIZATION_AUDIT.xlsx",
                "Tables",
                ["schema", "table", "rows", "foreign_keys", "indexes"],
                tables,
            )
            query(
                "03_RECORD_LEVEL_RECONCILIATION.xlsx",
                "SELECT r.rule_id,r.origin_group,o.record_sha256,v.version_sha256 FROM knowledge.rules r LEFT JOIN knowledge.original_records o ON o.id=r.original_record_id LEFT JOIN knowledge.rule_versions v ON v.rule_id=r.id AND v.version_no=r.current_version ORDER BY r.rule_id",
            )
            query(
                "04_SOURCE_CONTENT_CHECKSUMS.xlsx",
                "SELECT b.code,v.verse_uid,v.record_sha256,v.confidence FROM sources.verses v JOIN sources.books b ON b.id=v.book_id ORDER BY v.id",
            )
            query(
                "05_UNIQUE_RULE_CLASSIFICATION.xlsx",
                "SELECT count(*) as rule_rows,count(distinct r.original_rule_id) as original_ids,count(distinct o.record_sha256) as distinct_payloads,count(*) filter(where is_executable) as flagged_executable,count(*) filter(where has_unsupported_predicate) as unsupported,count(*) filter(where scoring_eligibility) as scoring FROM knowledge.rules r JOIN knowledge.original_records o ON o.id=r.original_record_id",
            )
            query(
                "06_DUPLICATE_AND_SUPERSESSION.xlsx",
                "SELECT o.record_sha256, count(*) as copies,string_agg(r.rule_id,', ' ORDER BY r.rule_id) as rule_ids FROM knowledge.rules r JOIN knowledge.original_records o ON o.id=r.original_record_id GROUP BY o.record_sha256 HAVING count(*)>1 ORDER BY 1",
            )

            # 07 Executable rule audit
            ex_rows = conn.execute(
                text(
                    "SELECT origin_group, count(*), count(*) FILTER (WHERE is_executable), count(*) FILTER (WHERE has_unsupported_predicate) FROM knowledge.rules GROUP BY origin_group ORDER BY origin_group"
                )
            ).all()
            _write_xlsx(
                "07_EXECUTABLE_RULE_AUDIT.xlsx",
                "Executable",
                ["origin_group", "total", "is_executable", "has_unsupported"],
                [list(r) for r in ex_rows],
            )

            # 08 Unsupported 30 rules
            u_rows = conn.execute(
                text(
                    "SELECT rule_id, book_code, source_id, engineering_status, runtime_status FROM knowledge.rules WHERE has_unsupported_predicate=TRUE ORDER BY rule_id"
                )
            ).all()
            _write_xlsx(
                "08_UNSUPPORTED_30_RULES.xlsx",
                "Unsupported30",
                ["rule_id", "book_code", "source_id", "engineering_status", "runtime_status"],
                [list(r) for r in u_rows],
            )

            # 09 Runtime loader audit
            query(
                "09_RUNTIME_LOADER_AUDIT.xlsx",
                "SELECT r.origin_group,r.runtime_status,count(*) as release_rows FROM knowledge.rules r JOIN knowledge.rule_versions v ON r.id=v.rule_id JOIN knowledge.release_members m ON v.id=m.rule_version_id JOIN knowledge.knowledge_releases k ON m.release_id=k.id WHERE k.release_code='v36.0.0' GROUP BY 1,2 ORDER BY 1,2",
            )
            comparisons = [[i, a, b, a == b] for i, (a, b) in enumerate(parity["cases"], 1)]
            for name, rows in [
                ("10_JSON_POSTGRES_FULL_PARITY", comparisons),
                ("11_RANCHI_2026_NINE_DATES", comparisons[:9]),
                ("12_SINGAPORE_LONDON_PARITY", comparisons[9:]),
            ]:
                _write_xlsx(
                    name + ".xlsx", "API", ["case", "json_digest", "postgres_digest", "equal"], rows
                )

            def metrics(name: str, values: dict[str, Any]) -> None:
                _write_xlsx(
                    name + ".xlsx",
                    "Results",
                    ["metric", "value"],
                    [[k, v] for k, v in values.items()],
                )

            metrics(
                "13_ALL_8748_STRUCTURAL_PARITY",
                {k: parity[k] for k in ("scenarios", "structure_equal")},
            )
            metrics("14_RULE_MUTATION_RESULTS", mutation)
            metrics("15_CACHE_AND_RELEASE_ISOLATION", phase_e)
            metrics("16_FULL_REGRESSION_RESULTS", test_res)
            metrics("17_DATABASE_PERFORMANCE", parity["seconds"])
            metrics("18_BACKUP_RESTORE_VERIFICATION", backup)

            # 19 Security verification
            roles = conn.execute(
                text(
                    "SELECT rolname, rolsuper, rolcreatedb, rolcreaterole, rolcanlogin FROM pg_roles WHERE rolname LIKE 'pc_knowledge_%' ORDER BY rolname"
                )
            ).all()
            _write_xlsx(
                "19_DATABASE_SECURITY_AUDIT.xlsx",
                "Security",
                ["role", "superuser", "createdb", "createrole", "can_login"],
                [list(r) for r in roles],
            )

            # 20 Final acceptance matrix
            metrics(
                "20_FINAL_ACCEPTANCE_MATRIX",
                {
                    "database": conn.exec_driver_sql("select current_database()").scalar_one(),
                    "cases": len(comparisons),
                    "equal": sum(row[-1] for row in comparisons),
                    "structural_equal": parity["structure_equal"],
                    "mutation_changed_evidence": mutation["event_changed"],
                    "rollback": mutation["restored"],
                    "failed_tests": test_res["failures"],
                    "scoring": conn.exec_driver_sql(
                        "select count(*) from knowledge.rules where scoring_eligibility"
                    ).scalar_one(),
                },
            )
    finally:
        eng.dispose()

    return {"xlsx_written": 20, "out_dir": str(OUT_DIR)}


if __name__ == "__main__":
    print(json.dumps(generate(), indent=2))
