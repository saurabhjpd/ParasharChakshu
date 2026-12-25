"""V38 Knowledge Conversion Guard — verifies all 3,076 Sanskrit verses & 374 ambiguity spans tracked."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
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
            total_verses = conn.execute(text("SELECT count(*) FROM sources.verses")).scalar_one()
            by_book = dict(
                conn.execute(
                    text(
                        """
                        SELECT b.code, count(*)
                        FROM sources.verses v
                        JOIN sources.books b ON b.id = v.book_id
                        GROUP BY b.code
                        ORDER BY b.code
                        """
                    )
                ).all()
            )
            amb_rows = conn.execute(text("SELECT count(*) FROM sources.ambiguities")).scalar_one()
            amb_verses = conn.execute(text("SELECT count(DISTINCT verse_id) FROM sources.ambiguities")).scalar_one()
            karakas = conn.execute(text("SELECT count(*) FROM reference.karakas")).scalar_one()
            rec("verses_total_3076", total_verses == 3076, total_verses)
            rec(
                "verses_by_book",
                by_book.get("SARVARTHA_CHINTAMANI") == 1942
                and by_book.get("PHALADEEPIKA") == 851
                and by_book.get("UTTARA_KALAMRITA") == 283,
                by_book,
            )
            rec("ambiguity_spans_374", amb_rows == 374, amb_rows)
            rec("ambiguity_verses_348", amb_verses == 348, amb_verses)
            rec("uk_karakas_1659", karakas == 1659, karakas)
    except Exception as exc:
        # Fallback if app role cannot read sources.source_documents (least-privilege check)
        rec("db_query_error_or_role_scope", False, str(exc))
    finally:
        eng.dispose()

    wdir = REPO_ROOT / "docs/v36_2_v43"
    for num, name in [
        ("10", "10_SOURCE_VERSE_DISPOSITION.xlsx"),
        ("11", "11_OCR_AMBIGUITY_RESOLUTION.xlsx"),
        ("12", "12_BPHS_COMPLETE_COVERAGE.xlsx"),
        ("13", "13_DASHAPHAL_DARPAN_COVERAGE.xlsx"),
        ("14", "14_BHAVARTHA_RATNAKARA_COVERAGE.xlsx"),
        ("15", "15_PHALADEEPIKA_COVERAGE.xlsx"),
        ("16", "16_SARVARTHA_CHINTAMANI_COVERAGE.xlsx"),
        ("17", "17_UTTARA_KALAMRITA_COVERAGE.xlsx"),
    ]:
        rec(f"workbook_{num}_present", (wdir / name).is_file(), name)

    ok = all(c["pass"] for c in checks.values())
    return {"guard": "V38", "status": "PASS" if ok else "FAIL", "checks": checks}


if __name__ == "__main__":
    res = run_guard()
    print(json.dumps(res, indent=2))
    sys.exit(0 if res["status"] == "PASS" else 1)
