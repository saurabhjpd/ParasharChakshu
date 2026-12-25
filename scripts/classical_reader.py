"""Generate an offline scan and text comparison viewer, without a web server."""

import json
import sys
from pathlib import Path
import pymupdf
from export_classical_books import BOOKS, OUT


def main():
    data = []
    for name in BOOKS:
        folder = OUT / "scans" / name
        folder.mkdir(parents=True, exist_ok=True)
        with pymupdf.open(f"pdf/{name}.pdf") as doc:
            for n, page in enumerate(doc, 1):
                target = folder / f"{n}.jpg"
                if (
                    not target.exists()
                    or target.stat().st_mtime < Path(f"pdf/{name}.pdf").stat().st_mtime
                ):
                    scale = 1650 / max(page.rect.height, page.rect.width)
                    page.get_pixmap(matrix=pymupdf.Matrix(scale, scale)).save(
                        target, jpg_quality=79
                    )
        if "--previews" not in sys.argv:
            for line in (OUT / (name + ".jsonl")).read_text().splitlines():
                row = json.loads(line)
                other = Path("alternatives", name, f"{row['pdf_page']:04}.json")
                alt = json.loads(other.read_text()) if other.exists() else {}
                if alt and (alt["version"] != row["version"] or alt["page_id"] != row["page_id"]):
                    raise ValueError(other)
                data.append(
                    [
                        name,
                        row["pdf_page"],
                        row["text"],
                        row["confidence"],
                        row["flags"],
                        alt.get("text", ""),
                        alt.get("confidence"),
                    ]
                )
    if data:
        template = Path(__file__).with_name("classical_book_reader.html").read_text()
        safe = json.dumps(data, ensure_ascii=False).replace("<", r"\u003c")
        (OUT / "index.html").write_text(template.replace("__CORPUS__", safe))


if __name__ == "__main__":
    main()
