"""Check the reviewed edition and the grouped boundaries without distributing its text."""

import argparse
import hashlib
import re
import subprocess
from pathlib import Path

SHA = "24f5bac882aaa6549a86723c05081703a8d7ec766b97e8fb46a99822efdff758"
# Chapter, first verse, last verse, period, physical PDF page.
GROUPS = [
    (47, 7, 11, "MD", 87),
    (47, 12, 15, "MD", 87),
    (52, 1, 3, "SU", 97),
    (52, 4, 6, "MO", 97),
    (52, 7, 10, "MO", 97),
    (52, 11, 12, "MO", 98),
    (52, 13, 14, "MO", 98),
    (52, 15, 18, "MA", 98),
    (52, 19, 20, "MA", 98),
    (52, 21, 22, "MA", 98),
    (52, 23, 26, "RA", 98),
    (52, 27, 29, "RA", 98),
    (52, 30, 31, "RA", 98),
    (52, 32, 33, "JU", 98),
    (52, 34, 36, "JU", 98),
    (52, 37, 39, "JU", 99),
    (52, 40, 42, "SA", 99),
    (52, 43, 44, "SA", 99),
    (52, 45, 47, "SA", 99),
    (52, 48, 49, "ME", 99),
    (52, 50, 51, "ME", 99),
    (52, 52, 53, "ME", 99),
    (52, 54, 57, "ME", 99),
    (52, 58, 59, "KE", 99),
    (52, 60, 61, "KE", 100),
    (52, 62, 64, "KE", 100),
    (52, 65, 68, "VE", 100),
    (52, 69, 73, "VE", 100),
]


def check(path: Path) -> None:
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Edition differs from the reviewed PDF")
    text = subprocess.check_output(["pdftotext", "-layout", str(path.resolve()), "-"], text=True)
    pages = text.split("\f")
    # The rendered page splits 4-6 across two lines. Preserve the hyphen.
    pages[96] = pages[96].replace(".4-\n6. Functions", ".\n4-6. Functions")
    for ch, lo, hi, _, page in GROUPS:
        if not re.search(rf"^{lo}-{hi}\. ", pages[page - 1], re.M):
            raise ValueError(f"Check chapter {ch} {lo}-{hi} p. {page}")
    for ch, start, end in [(47, "7-11. During", "16-22. O Brahmin"), (52, "1-3. Good", "CH. 53.")]:
        section = "\n".join(pages).split(f"CH. {ch}.", 1)[1]
        section = section[section.index(start) : section.index(end)]
        actual = re.findall(r"^(\d+)-(\d+)\. ", section, re.M)
        if actual != [(str(lo), str(hi)) for chapter, lo, hi, _, _ in GROUPS if chapter == ch]:
            raise ValueError(f"Unexpected source boundary in chapter {ch}")
    print(f"Reviewed edition, {len(GROUPS)} grouped ranges, 82 verse numbers")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("pdf", type=Path)
    check(parser.parse_args().pdf)
