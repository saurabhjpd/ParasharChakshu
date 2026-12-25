"""Offline, resumable page OCR. Run from .local-books with PYTHONPATH=deps."""

import hashlib
import json
import os
import re
import sys
import unicodedata
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

os.environ["OMP_THREAD_LIMIT"] = "1"
import cv2
import numpy as np
import pymupdf
import tesserocr as tess
from PIL import Image

cv2.setNumThreads(1)
OUT = Path("converted")
engines = {}
docs = {}


def digest(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def deskew(img):
    small = cv2.resize(img, (800, int(800 * img.shape[0] / img.shape[1])))
    lines = cv2.HoughLinesP(
        cv2.Canny(small, 60, 170), 1, np.pi / 360, 55, minLineLength=65, maxLineGap=12
    )
    if lines is None:
        return img, 0
    a, b, c, d = lines.reshape(-1, 4).T
    angles = np.degrees(np.arctan2(d - b, c - a))
    good = angles[abs(angles) < 4]
    angle = float(np.median(good)) if len(good) >= 6 else 0
    if abs(angle) < 0.3:
        return img, 0
    h, w = img.shape
    matrix = cv2.getRotationMatrix2D((w / 2, h / 2), angle, 1)
    return cv2.warpAffine(img, matrix, (w, h), borderValue=255), angle


def read(img, lang, mode):
    if lang not in engines:
        engines[lang] = tess.PyTessBaseAPI(path=str(Path("models").resolve()), lang=lang)
    api = engines[lang]
    api.ClearAdaptiveClassifier()
    api.SetPageSegMode(mode)
    api.SetImage(Image.fromarray(img))
    api.SetSourceResolution(300)
    raw = api.GetUTF8Text()
    conf = api.AllWordConfidences()
    return dict(
        raw=raw,
        confidence=api.MeanTextConf(),
        words=len(conf),
        uncertain_words=sum(c < 60 for c in conf),
        psm=int(mode),
    )


def process(job):
    name, sha, n, lang, version = job
    target = OUT / name / f"{n:04}.json"
    if target.exists() and json.loads(target.read_text()).get("version") == version:
        return
    if name not in docs:
        docs[name] = pymupdf.open(f"pdf/{name}.pdf")
    page = docs[name][n - 1]
    pix = page.get_pixmap(
        matrix=pymupdf.Matrix(*([2200 / max(page.rect.width, page.rect.height)] * 2)),
        colorspace=pymupdf.csGRAY,
        alpha=False,
    )
    img = np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width)
    img, angle = deskew(img)
    results = [read(img, lang, tess.PSM.AUTO)]
    if results[0]["confidence"] < 68 or results[0]["words"] < 12:
        alt = cv2.adaptiveThreshold(
            img, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 51, 18
        )
        results.append(read(alt, lang, tess.PSM.SINGLE_BLOCK))
    best = max(
        results,
        key=lambda r: r["confidence"] * min(1, r["words"] / max(12, results[0]["words"] * 0.65)),
    )
    text = unicodedata.normalize("NFC", best["raw"]).strip()
    flags = []
    if len(text) < 80:
        flags.append("SPARSE_OR_BLANK")
    if best["confidence"] < 75 or best["uncertain_words"] > 0.25 * best["words"]:
        flags.append("LOW_CONFIDENCE")
    if (
        re.search(r"chart\b|कुण्डली|कुंडली|तालिका|table\b", text, re.I)
        or cv2.HoughLinesP(
            cv2.Canny(img, 80, 200),
            1,
            np.pi / 180,
            130,
            minLineLength=img.shape[1] * 0.38,
            maxLineGap=3,
        )
        is not None
    ):
        flags.append("CHECK_LAYOUT")
    row = dict(
        book_id=name,
        pdf_page=n,
        page_id=f"{name}:{n}",
        sha256=sha,
        url="https://archive.org/details/" + name,
        language=lang,
        deskew_degrees=angle,
        version=version,
        text=text,
        confidence=best["confidence"],
        selected_psm=best["psm"],
        attempts=results,
        flags=flags,
        expert_review_status="NOT_REVIEWED",
        scoring_eligibility=False,
        production_enabled=False,
    )
    tmp = target.with_suffix(".tmp")
    tmp.write_text(json.dumps(row, ensure_ascii=False))
    tmp.replace(target)


def main():
    jobs = []
    config = (
        digest(Path(__file__))
        + tess.tesseract_version()
        + "".join(digest(p) for p in sorted(Path("models").glob("*.traineddata")))
    )
    for file in sorted(Path("pdf").glob("*.pdf")):
        name = file.stem
        if len(sys.argv) > 2 and not name.startswith(tuple(sys.argv[2:])):
            continue
        meta = json.loads(Path(f"metadata/{name}.json").read_text())
        src = next(
            x for x in meta["files"] if x["name"].endswith(".pdf") and x["source"] == "original"
        )
        if hashlib.md5(file.read_bytes()).hexdigest() != src["md5"]:
            raise ValueError(f"Incomplete PDF {file}")
        lang = (
            "hin"
            if name.startswith(("dash", "sarv"))
            else "eng"
            if name.startswith("Bhav")
            else "eng+hin"
        )
        sha = digest(file)
        version = hashlib.sha256((config + sha + lang).encode()).hexdigest()
        (OUT / name).mkdir(parents=True, exist_ok=True)
        with pymupdf.open(file) as doc:
            print(name, len(doc), flush=True)
            jobs.extend((name, sha, n, lang, version) for n in range(1, len(doc) + 1))
    with ProcessPoolExecutor(int(sys.argv[1]) if len(sys.argv) > 1 else 6) as pool:
        for i, _ in enumerate(pool.map(process, jobs), 1):
            if i % 50 == 0:
                print(i, len(jobs), flush=True)


if __name__ == "__main__":
    main()
