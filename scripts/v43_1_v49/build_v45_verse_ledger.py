"""Builds the complete honest 3,076-verse V45 conversion ledger from PostgreSQL + converted JSON batches."""

from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

from sqlalchemy import text

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "src"))

from parashar.knowledge.pg_backend_bridge import get_engine

CONVERTED_DIR = REPO_ROOT / "src/parashar/knowledge/classical/v45_converted"
OUT_PATH = REPO_ROOT / "docs/v43_1_v49/v45_verse_ledger.json"


def build_ledger() -> dict:
    # Map verse_uid -> list[rule_id] from all converted JSON batches
    converted_by_uid: dict[str, list[str]] = {}
    batch_summary: list[dict] = []
    for p in sorted(CONVERTED_DIR.glob("*.json")):
        data = json.loads(p.read_text(encoding="utf-8"))
        rules = data.get("rules", [])
        batch_summary.append({
            "file": p.name,
            "batch_id": data.get("batch_id"),
            "book_code": data.get("book_code"),
            "chapter": data.get("chapter"),
            "rule_count": len(rules),
        })
        for r in rules:
            uid = r.get("verse_uid")
            if uid:
                converted_by_uid.setdefault(uid, []).append(r["rule_id"])

    eng = get_engine()
    try:
        with eng.connect() as conn:
            rows = conn.execute(
                text(
                    """
                    SELECT v.verse_uid, b.code AS book_code, v.chapter_label,
                           v.verse_start, v.verse_end, v.disposition,
                           v.confidence, v.unclear_spans
                    FROM sources.verses v
                    JOIN sources.books b ON b.id = v.book_id
                    ORDER BY b.code, v.chapter_label, v.id
                    """
                )
            ).mappings().all()
    finally:
        eng.dispose()

    entries = []
    status_counts: Counter[str] = Counter()
    by_book: dict[str, Counter[str]] = {}

    for r in rows:
        uid = r["verse_uid"]
        disp = str(r["disposition"] or "")
        spans = r["unclear_spans"] or []
        rule_ids = converted_by_uid.get(uid, [])
        if rule_ids:
            status = "CONVERTED_TO_DRAFT_RULE"
        elif disp == "NON_PREDICTIVE":
            status = "NON_PREDICTIVE_SKIPPED"
        elif disp in ("CONDITION_DEFINITION", "CALCULATION_RULE", "REMEDY"):
            status = "DEFINITION_OR_CALCULATION"
        elif len(spans) > 0:
            status = "OCR_UNCERTAIN_PENDING_REVIEW"
        else:
            status = "PENDING_SEMANTIC_CONVERSION"

        status_counts[status] += 1
        by_book.setdefault(r["book_code"], Counter())[status] += 1
        entries.append({
            "verse_uid": uid,
            "book_code": r["book_code"],
            "chapter": r["chapter_label"],
            "verse_start": r["verse_start"],
            "verse_end": r["verse_end"],
            "source_disposition": disp,
            "confidence": r["confidence"],
            "unclear_span_count": len(spans),
            "v45_status": status,
            "converted_rule_ids": rule_ids,
        })

    summary = {
        "total_verses": len(entries),
        "unique_converted_verses": len(converted_by_uid),
        "total_converted_rules": sum(b["rule_count"] for b in batch_summary),
        "status_counts": dict(sorted(status_counts.items())),
        "by_book": {k: dict(sorted(v.items())) for k, v in sorted(by_book.items())},
        "batches": batch_summary,
    }
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(
        json.dumps({"summary": summary, "entries": entries}, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    return summary


if __name__ == "__main__":
    print(json.dumps(build_ledger(), indent=2))
