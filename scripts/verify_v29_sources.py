"""Verify V29: all 6 PDFs, 5 books, 1,429 pages, and 16,063 OCR block dispositions."""

from __future__ import annotations

import json
from pathlib import Path


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    lb = root / ".local-books"
    inv = json.loads((lb / "review" / "inventory.json").read_text(encoding="utf-8"))
    assert len(inv) == 6, f"expected 6 PDFs, got {len(inv)}"
    pages = sum(int(v["pages"]) for v in inv.values())
    blocks = sum(int(v["blocks"]) for v in inv.values())
    assert pages == 1429, f"expected 1429 pages, got {pages}"
    assert blocks == 16063, f"expected 16063 blocks, got {blocks}"
    disp_file = lb / "v29_v35" / "passage_disposition_register.jsonl"
    assert disp_file.is_file(), "missing passage_disposition_register.jsonl"
    n_lines = sum(1 for line in disp_file.open(encoding="utf-8") if line.strip())
    assert n_lines == 16063, f"expected 16063 dispositions, got {n_lines}"
    print(f"V29 SOURCES PASS: 6 PDFs, {pages} pages, {n_lines} dispositioned blocks")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
