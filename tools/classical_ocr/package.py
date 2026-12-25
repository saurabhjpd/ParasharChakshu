"""Package only named source files, never a working directory."""

from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

HERE = Path(__file__).resolve().parent
CODE = HERE.parents[1] / "scripts"
FILES = [
    CODE / filename
    for filename in (
        "classical_book_ocr.py",
        "refine_classical_ocr.py",
        "classical_reader.py",
        "classical_book_reader.html",
        "export_classical_books.py",
        "verify_classical_books.py",
    )
] + [HERE / "README.md", HERE / "requirements.txt"]


def build(target):
    with ZipFile(target, "w", compression=ZIP_DEFLATED) as out:
        for source in FILES:
            if not source.is_file() or source.is_symlink():
                raise ValueError(source)
            out.write(source, source.name)
    with ZipFile(target) as archive:
        if archive.testzip() or archive.namelist() != [p.name for p in FILES]:
            raise ValueError("Unexpected package contents")


if __name__ == "__main__":
    build("classical-ocr-preview.zip")
