"""Check every page, its source, search index and review-only status."""

import csv
import json
import sqlite3
from PIL import Image
from export_classical_books import BOOKS, OUT, pages


def main():
    data = json.loads((OUT / "inventory.json").read_text())
    review = list(csv.DictReader((OUT / "review.csv").open(encoding="utf-8-sig")))
    db = sqlite3.connect(f"file:{OUT}/search.sqlite?mode=ro", uri=True)
    index = {(key, n): text for key, n, text in db.execute("select * from pages")}
    ids = set()
    blank = []
    for book in BOOKS:
        lines = (OUT / (book + ".jsonl")).read_text().splitlines()
        for source, line in zip(pages(book), lines, strict=True):
            row = json.loads(line)
            n = row["pdf_page"]
            key = row["page_id"]
            if (
                row != {k: v for k, v in source.items() if k != "attempts"}
                or index[book, n] != row["text"]
                or key in ids
            ):
                raise ValueError(key)
            ids.add(key)
            if not row["text"]:
                blank.append(key)
            with Image.open(OUT / "scans" / book / f"{n}.jpg") as scan:
                scan.load()
    if ids != {r["page_id"] for r in review} or len(ids) != len(review) or len(index) != len(ids):
        raise ValueError("Page counts differ")
    seen = set()
    with (OUT / "passages.jsonl").open() as stream:
        for line in stream:
            row = json.loads(line)
            pid = row["passage_id"]
            src = row["source"]
            if (
                pid in seen
                or pid.rsplit(":", 1)[0] not in ids
                or row["production_enabled"]
                or row["scoring_eligibility"]
                or row["text"] not in index[src["book_id"], src["pdf_page"]]
            ):
                raise ValueError(pid)
            seen.add(pid)
    if len(seen) != sum(d["blocks"] for d in data.values()):
        raise ValueError("Block counts differ")
    for keyword in ["राहु", "Venus"]:
        count = db.execute("SELECT count(*) FROM pages WHERE pages MATCH ?", (keyword,)).fetchone()[
            0
        ]
        if not count:
            raise ValueError(keyword)
        print(keyword, count)
    print("Pages", len(ids), "blocks", len(seen), "empty", blank)
    print("Flagged", sum(bool(row["flags"]) for row in review))
    db.close()


if __name__ == "__main__":
    main()
