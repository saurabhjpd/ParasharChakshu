"""Validate OCR coverage and build local search and passage-review files."""

import csv
import hashlib
import json
import re
import sqlite3
from pathlib import Path
import pymupdf
import cv2
import numpy as np
from PIL import Image

cv2.setNumThreads(1)


def check_layout(name, n, text):
    """Separate long grid lines from scan margins and ordinary printed lines."""
    if re.search(r"chart\b|कुण्डली|कुंडली|तालिका|table\b", text, re.I):
        return True
    with Image.open(OUT / "scans" / name / f"{n}.jpg") as im:
        im.draft("L", (300, 400))
        gray = np.asarray(im.convert("L"))
    h, w = gray.shape
    ink = (gray[h // 10 : 9 * h // 10, w // 10 : 9 * w // 10] < 145).astype("uint8")
    for shape in [(1, w // 4), (h // 6, 1)]:
        lines = cv2.morphologyEx(ink, cv2.MORPH_OPEN, np.ones(shape, np.uint8))
        if cv2.connectedComponents(lines)[0] >= 3:
            return True
    return False


OUT = Path("review")
BOOKS = (
    "BhavarthaRatnakaraByBVRaman",
    "Phaladeepika2ndEd.1950ByVSubrahmanyaSastri",
    "dashaphal-darpan-ch-01-12",
    "dashaphal-darpan-ch-13-ch-27",
    "sarvartha-chintamani-mahidhar-sharma",
    "uttara-kalamrita-kalidas",
)


def pages(name):
    pdf = Path("pdf", name + ".pdf")
    sha = hashlib.sha256(pdf.read_bytes()).hexdigest()
    with pymupdf.open(pdf) as doc:
        count = len(doc)
    versions = set()
    edits = Path("corrections.json")
    changes = json.loads(edits.read_text()) if edits.exists() else {}
    for n in range(1, count + 1):
        path = Path("converted", name, f"{n:04}.json")
        row = json.loads(path.read_text())
        versions.add(row["version"])
        if (
            row["page_id"] != f"{name}:{n}"
            or row["sha256"] != sha
            or len(versions) > 1
            or row["production_enabled"]
            or row["scoring_eligibility"]
        ):
            raise ValueError(path)
        row["flags"] = [flag for flag in row["flags"] if flag != "CHECK_LAYOUT"]
        if check_layout(name, n, row["text"]):
            row["flags"].append("CHECK_LAYOUT")
        patches = changes.get(row["page_id"], [])
        row["correction_count"] = len(patches)
        for before, after in patches:
            if not before or row["text"].count(before) != 1:
                raise ValueError((path, before))
            row["text"] = row["text"].replace(before, after)
        row["scan"] = f"../pdf/{pdf.name}#page={n}"
        if "�" in row["text"]:
            row["flags"].append("ENCODING")
        yield row


def main():
    OUT.mkdir(exist_ok=True)
    db = sqlite3.connect(OUT / "search.sqlite")
    db.execute("DROP TABLE IF EXISTS pages")
    db.execute(
        "CREATE VIRTUAL TABLE pages USING fts5(book_id UNINDEXED,pdf_page UNINDEXED,text, tokenize=\"unicode61 remove_diacritics 0 categories 'L* N* M*'\")"
    )
    summary = {}
    with (
        (OUT / "review.csv").open("w", encoding="utf-8-sig") as f,
        (OUT / "passages.jsonl").open("w") as parts,
    ):
        writer = csv.writer(f)
        writer.writerow(["page_id", "OCR confidence", "flags", "scan", "characters"])
        for name in BOOKS:
            rows = list(pages(name))
            count = 0
            with (
                (OUT / (name + ".txt")).open("w") as txt,
                (OUT / (name + ".jsonl")).open("w") as js,
            ):
                for r in rows:
                    n = r["pdf_page"]
                    text = r["text"]
                    db.execute("INSERT INTO pages VALUES (?,?,?)", (name, n, text))
                    writer.writerow(
                        [r["page_id"], r["confidence"], ",".join(r["flags"]), r["scan"], len(text)]
                    )
                    print(f"\n--- PDF {n} ---\n{text}", file=txt)
                    print(
                        json.dumps(
                            {k: v for k, v in r.items() if k != "attempts"}, ensure_ascii=False
                        ),
                        file=js,
                    )
                    for i, block in enumerate(filter(str.strip, re.split(r"\n\s*\n", text)), 1):
                        count += 1
                        passage = dict(
                            passage_id=f"{name}:{n}:{i}",
                            source=dict(
                                book_id=name,
                                pdf_page=n,
                                sha256=r["sha256"],
                                url=r["url"],
                                chapter=None,
                                verse_start=None,
                                verse_end=None,
                            ),
                            text=block,
                            ocr_confidence_page=r["confidence"],
                            flags=r["flags"],
                            status="OCR_ONLY",
                            expert_review_status="NOT_REVIEWED",
                            production_enabled=False,
                            scoring_eligibility=False,
                        )
                        print(json.dumps(passage, ensure_ascii=False), file=parts)
            summary[name] = dict(
                pdf_sha256=rows[0]["sha256"],
                pages=len(rows),
                blocks=count,
                flagged=sum(bool(r["flags"]) for r in rows),
                empty=sum(not r["text"] for r in rows),
                low_confidence=sum("LOW_CONFIDENCE" in r["flags"] for r in rows),
                enhanced=sum(bool(r.get("enhanced")) for r in rows),
            )
    if db.execute("SELECT count(*) FROM pages").fetchone()[0] != sum(
        x["pages"] for x in summary.values()
    ):
        raise ValueError("Search index mismatch")
    db.commit()
    db.close()
    (OUT / "inventory.json").write_text(json.dumps(summary, indent=2))
    for k, v in summary.items():
        print(k, {a: b for a, b in v.items() if a != "pdf_sha256"})


if __name__ == "__main__":
    main()
