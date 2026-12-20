"""Extract structured astrological prose rules from the owner legacy corpus.

Filters out non-astrological UI/label tables (CNVT, Dictionary, YogName, Muhu)
and preserves 100% of astrological rows with normalized bank/key metadata.
Legacy Kundli-Pro Hindi text is flagged as KRUTIDEV_LEGACY so it is never
silently rendered as broken UTF-8 Devanagari without conversion.
"""

from __future__ import annotations

import gzip
import json
import re
from pathlib import Path
from typing import Any

from parashar.knowledge.krutidev import krutidev_to_unicode

# Tables containing astrological interpretations / rules (4,869 rows total).
ASTRO_TABLES: dict[tuple[str, str], str] = {
    ("HOREXPRO_LAG1", "ASP"): "LEGACY_ASP",
    ("HOREXPRO_LAG1", "Bhava"): "LEGACY_BHAVA",
    ("HOREXPRO_LAG1", "DAILY"): "LEGACY_DAILY",
    ("HOREXPRO_LAG1", "FORTUNE"): "LEGACY_FORTUNE",
    ("HOREXPRO_LAG1", "MarMatch"): "LEGACY_MARMATCH",
    ("HOREXPRO_LAG1", "Nakshatra"): "LEGACY_NAKSHATRA",
    ("HOREXPRO_LAG1", "Transits"): "LEGACY_TRANSITS",
    ("HOREXPRO_LAG1", "VPHALA"): "LEGACY_VPHALA",
    ("HOREXPRO_LAG1", "Yogas"): "LEGACY_YOGAS",
    ("KUNDLI_PRO_DEF", "Match"): "LEGACY_MATCH",
    ("KUNDLI_PRO_DEF", "Predictions"): "LEGACY_PREDICTIONS",
    ("KUNDLI_PRO_DEF", "Varshphal"): "LEGACY_VARSHPHAL",
}

# Non-astrological UI label / dictionary tables excluded from rule compilation.
EXCLUDED_LABEL_TABLES: frozenset[tuple[str, str]] = frozenset(
    {
        ("HOREXPRO_LAG1", "CNVT"),
        ("HOREXPRO_LAG1", "YogName"),
        ("HOREXPRO_LAG1", "Muhu"),
        ("KUNDLI_PRO_DEF", "Dictionary"),
    }
)

_KV_SPLIT = re.compile(r"\s*\|\s*")
_KV_PAIR = re.compile(r"^(English|ENG|Hindi|HIN|ID)\s*=\s*(.*)$", re.IGNORECASE | re.DOTALL)


def _split_bilingual_field(raw: str) -> tuple[str, str, str]:
    """Parse pipe-separated ENG=/HIN= or English=/Hindi= fields from Kundli-Pro rows.

    Returns (en_text, hi_text, hi_encoding).
    """
    text = raw.strip()
    if not any(tag in text for tag in ("English=", "ENG=", "Hindi=", "HIN=")):
        return text, "", "NONE"

    en_parts: list[str] = []
    hi_parts: list[str] = []
    for chunk in _KV_SPLIT.split(text):
        m = _KV_PAIR.match(chunk.strip())
        if not m:
            continue
        k, v = m.group(1).lower(), m.group(2).strip()
        if k in ("english", "eng"):
            en_parts.append(v)
        elif k in ("hindi", "hin"):
            hi_parts.append(v)

    en_text = " ".join(en_parts).strip()
    hi_text = " ".join(hi_parts).strip()
    if not hi_text:
        return en_text, "", "NONE"
    # Detect Unicode Devanagari range U+0900..U+097F vs legacy KrutiDev ASCII mapping
    has_devanagari = any("\u0900" <= ch <= "\u097f" for ch in hi_text)
    hi_enc = "UNICODE" if has_devanagari else "KRUTIDEV_LEGACY"
    return en_text, hi_text, hi_enc


def _legacy_key(row: dict[str, Any]) -> str:
    cat = str(row.get("category") or "").strip()
    head = str(row.get("head") or "").strip()
    if cat and head and cat.lower() != str(row.get("table") or "").lower():
        return f"{cat}:{head}"
    return head or cat or str(row.get("id") or "")


def extract_legacy_astro_rules(
    gz_path: Path | None = None,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Extract all astrological prose rows from legacy_imported_corpus.json.gz.

    Returns (extracted_rules, stats_dict).
    """
    path = gz_path or (Path(__file__).parent / "legacy_imported_corpus.json.gz")
    if not path.exists():
        return [], {"source_exists": False, "source_rows": 0, "extracted": 0, "excluded": 0}

    with gzip.open(path, "rt", encoding="utf-8") as fh:
        payload = json.load(fh)
    rows: list[dict[str, Any]] = payload.get("rows", [])

    extracted: list[dict[str, Any]] = []
    excluded_by_table: dict[str, int] = {}
    extracted_by_bank: dict[str, int] = {}
    krutidev_count = 0

    for row in rows:
        src = str(row.get("legacy_source") or "")
        tbl = str(row.get("table") or "")
        pair = (src, tbl)
        bank = ASTRO_TABLES.get(pair)
        if bank is None:
            key = f"{src}:{tbl}"
            excluded_by_table[key] = excluded_by_table.get(key, 0) + 1
            continue

        en_text, hi_text, hi_enc = _split_bilingual_field(str(row.get("val") or ""))
        hi_raw_krutidev = ""
        if hi_enc == "KRUTIDEV_LEGACY":
            krutidev_count += 1
            hi_raw_krutidev = hi_text
            hi_text = krutidev_to_unicode(hi_text)
            hi_enc = "UNICODE_CONVERTED_FROM_KRUTIDEV"

        rule: dict[str, Any] = {
            "id": str(row.get("id") or ""),
            "bank": bank,
            "legacy_source": src,
            "table": tbl,
            "category": str(row.get("category") or ""),
            "head": str(row.get("head") or ""),
            "legacy_key": _legacy_key(row),
            "en": en_text,
            "hi": hi_text,
            "hi_encoding": hi_enc,
            "provenance_tier": "OWNER_LEGACY_CORPUS",
            "verse_cited": False,
            "draft": False,
        }
        if hi_raw_krutidev:
            rule["hi_raw_krutidev"] = hi_raw_krutidev
        extracted.append(rule)
        extracted_by_bank[bank] = extracted_by_bank.get(bank, 0) + 1

    stats = {
        "source_exists": True,
        "source_rows": len(rows),
        "extracted": len(extracted),
        "excluded": sum(excluded_by_table.values()),
        "extracted_by_bank": dict(sorted(extracted_by_bank.items())),
        "excluded_by_table": dict(sorted(excluded_by_table.items())),
        "krutidev_hindi_rows": krutidev_count,
    }
    return extracted, stats
