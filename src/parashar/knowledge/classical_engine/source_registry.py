"""V29-V35 source family registry with graceful availability checks."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

SOURCE_FAMILIES: tuple[str, ...] = (
    "BPHS",
    "DASHAPHAL_DARPAN",
    "BHAVARTHA_RATNAKARA",
    "PHALADEEPIKA",
    "UTTARA_KALAMRITA",
    "SARVARTHA_CHINTAMANI",
    "USER_TRANSCRIBED_DASHA_PHAL",
)


@dataclass(frozen=True)
class SourceMetadata:
    source_id: str
    title: str
    author: str
    edition: str
    pdf_files: tuple[str, ...]
    expected_pages: int
    redistribution_rights: str = "PRIVATE_LOCAL_ONLY_RIGHTS_UNVERIFIED"
    dependent_on: tuple[str, ...] = ()


REGISTERED_SOURCES: dict[str, SourceMetadata] = {
    "BPHS": SourceMetadata(
        source_id="BPHS",
        title="Brihat Parashara Hora Shastra",
        author="Maharshi Parashara",
        edition="R. Santhanam English Translation (existing repo KB)",
        pdf_files=(),
        expected_pages=0,
    ),
    "DASHAPHAL_DARPAN": SourceMetadata(
        source_id="DASHAPHAL_DARPAN",
        title="Dashaphal Darpan (Chapters 1-27)",
        author="Dr. Suresh Chandra Mishra",
        edition="Hindi Commentary (2 scanned PDFs)",
        pdf_files=("dashaphal-darpan-ch-01-12.pdf", "dashaphal-darpan-ch-13-ch-27.pdf"),
        expected_pages=352,
        dependent_on=("BPHS",),
    ),
    "BHAVARTHA_RATNAKARA": SourceMetadata(
        source_id="BHAVARTHA_RATNAKARA",
        title="Bhavartha Ratnakara",
        author="B. V. Raman",
        edition="English Translation",
        pdf_files=("BhavarthaRatnakaraByBVRaman.pdf",),
        expected_pages=128,
    ),
    "PHALADEEPIKA": SourceMetadata(
        source_id="PHALADEEPIKA",
        title="Phaladeepika",
        author="Mantreswara / V. Subrahmanya Sastri",
        edition="2nd Ed., 1950",
        pdf_files=("Phaladeepika2ndEd.1950ByVSubrahmanyaSastri.pdf",),
        expected_pages=473,
    ),
    "UTTARA_KALAMRITA": SourceMetadata(
        source_id="UTTARA_KALAMRITA",
        title="Uttara Kalamrita",
        author="Kalidasa / S. S. Sareen",
        edition="S. S. Sareen Translation",
        pdf_files=("uttara-kalamrita-kalidas.pdf",),
        expected_pages=166,
    ),
    "SARVARTHA_CHINTAMANI": SourceMetadata(
        source_id="SARVARTHA_CHINTAMANI",
        title="Sarvartha Chintamani",
        author="Venkatesha / Mahidhar Sharma",
        edition="Mahidhar Sharma Hindi Edition",
        pdf_files=("sarvartha-chintamani-mahidhar-sharma.pdf",),
        expected_pages=310,
    ),
    "USER_TRANSCRIBED_DASHA_PHAL": SourceMetadata(
        source_id="USER_TRANSCRIBED_DASHA_PHAL",
        title="User-Transcribed Jyotish Dasha-Phal Material",
        author="Unattributed user transcription",
        edition="Separately identified; NOT attributed to Dashaphal Darpan",
        pdf_files=(),
        expected_pages=0,
    ),
}


def check_source_availability(local_books_dir: Path | None = None) -> dict[str, Any]:
    """Return explicit availability status without crashing when private files are absent."""
    root = local_books_dir if local_books_dir is not None else Path(".local-books")
    pdf_dir = root / "pdf"
    inv_path = root / "review" / "inventory.json"
    inv: dict[str, Any] = {}
    from parashar.knowledge.pg_backend_bridge import active_backend_mode
    if active_backend_mode() != "postgres" and inv_path.is_file():
        inv = json.loads(inv_path.read_text(encoding="utf-8"))

    statuses: dict[str, dict[str, Any]] = {}
    for sid, meta in REGISTERED_SOURCES.items():
        if not meta.pdf_files:
            statuses[sid] = {
                "status": "INTERNAL_REPO_ONLY" if sid == "BPHS" else "SEPARATE_REFERENCE_PENDING",
                "pdfs_present": 0,
                "pdfs_expected": 0,
                "redistribution_rights": meta.redistribution_rights,
            }
            continue
        present = [f for f in meta.pdf_files if (pdf_dir / f).is_file()]
        st = "AVAILABLE_LOCAL" if len(present) == len(meta.pdf_files) else ("PARTIAL" if present else "UNAVAILABLE")
        statuses[sid] = {
            "status": st,
            "pdfs_present": len(present),
            "pdfs_expected": len(meta.pdf_files),
            "missing_pdfs": [f for f in meta.pdf_files if f not in present],
            "expected_pages": meta.expected_pages,
            "redistribution_rights": meta.redistribution_rights,
            "dependent_on": list(meta.dependent_on),
        }
    return {
        "local_books_root_exists": root.is_dir(),
        "inventory_loaded": bool(inv),
        "sources": statuses,
    }
