"""Produce separate second opinions for low confidence pages. Never overwrite the first reading."""

from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import json
import sys
import unicodedata

import classical_book_ocr as o


def retry(file):
    r = json.loads(file.read_text())
    if "LOW_CONFIDENCE" not in r["flags"] or not r["text"]:
        return
    name = r["book_id"]
    lang = r["language"]
    n = r["pdf_page"]
    out = Path("alternatives", name, file.name)
    out.parent.mkdir(exist_ok=True, parents=True)
    if out.exists() and json.loads(out.read_text())["version"] == r["version"]:
        return
    if lang not in o.engines:
        o.engines[lang] = o.tess.PyTessBaseAPI(path=str(Path("best").resolve()), lang=lang)
    if name not in o.docs:
        o.docs[name] = o.pymupdf.open(f"pdf/{name}.pdf")
    p = o.docs[name][n - 1]
    scale = 2600 / max(p.rect.width, p.rect.height)
    pix = p.get_pixmap(matrix=o.pymupdf.Matrix(scale, scale), colorspace=o.pymupdf.csGRAY)
    img = o.np.frombuffer(pix.samples, o.np.uint8).reshape(pix.height, pix.width)
    image, angle = o.deskew(img)
    result = o.read(image, lang, o.tess.PSM.AUTO)
    alt = dict(
        page_id=r["page_id"],
        version=r["version"],
        model="tessdata_best",
        confidence=result["confidence"],
        deskew=angle,
        text=unicodedata.normalize("NFC", result["raw"]).strip(),
    )
    tmp = out.with_suffix(".tmp")
    tmp.write_text(json.dumps(alt, ensure_ascii=False))
    tmp.replace(out)


if __name__ == "__main__":
    with ProcessPoolExecutor(int(sys.argv[1]) if len(sys.argv) > 1 else 4) as pool:
        list(pool.map(retry, sorted(Path("converted").glob("*/*.json"))))
