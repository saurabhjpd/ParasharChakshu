"""Phase A: Complete machine-readable knowledge inventory for ParasharChakshu V36.

Never exposes private document contents or database credentials.
"""

from __future__ import annotations

import gzip
import hashlib
import json
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]
OUT_JSON = REPO_ROOT / "docs/v36/KNOWLEDGE_INVENTORY.json"
OUT_MD = REPO_ROOT / "docs/v36/BASELINE.md"

SCAN_DIRS: tuple[tuple[str, str], ...] = (
    ("src/parashar/knowledge", "PUBLIC"),
    ("research/transcriptions", "PUBLIC_CLASSICAL"),
    (".local-books/v29_v35", "PRIVATE_RESTRICTED"),
    (".local-books/pdf", "PRIVATE_RESTRICTED"),
    (".local-books/pdf_alt", "PRIVATE_RESTRICTED"),
)

EXTS = {".json", ".jsonl", ".gz", ".csv", ".yaml", ".yml", ".xlsx", ".pdf", ".py"}


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _count_records(path: Path) -> int | None:
    try:
        name = path.name
        if name.endswith(".jsonl"):
            return sum(1 for ln in path.open(encoding="utf-8", errors="ignore") if ln.strip())
        if name.endswith(".json.gz"):
            data = json.loads(gzip.decompress(path.read_bytes()).decode("utf-8"))
            if isinstance(data, dict) and "rules" in data and isinstance(data["rules"], list):
                return len(data["rules"])
            return len(data) if isinstance(data, (list, dict)) else None
        if name.endswith(".json"):
            data = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(data, list):
                return len(data)
            if isinstance(data, dict):
                for key in ("rules", "clauses", "passages", "records", "entries"):
                    if key in data and isinstance(data[key], list):
                        return len(data[key])
                return len(data)
        if name.endswith(".csv"):
            return max(0, sum(1 for _ in path.open(encoding="utf-8", errors="ignore")) - 1)
    except Exception:
        return None
    return None


def _classify(rel: str, privacy: str) -> tuple[str, str, str]:
    if privacy == "PRIVATE_RESTRICTED":
        if rel.endswith(".pdf"):
            return "SOURCE_DOCUMENT", "sources.source_documents", "METADATA_ONLY"
        if "canonical_rules.json" in rel:
            return "CANONICAL_RULE", "knowledge.rules", "ELIGIBLE"
        if "uk_significations.json" in rel:
            return "REFERENCE_DATA", "reference.karakas", "ELIGIBLE"
        if "LOW_CONFIDENCE_OCR_PAGES.csv" in rel:
            return "OCR_ARTIFACT", "sources.source_pages", "ELIGIBLE"
        return "PRIVATE_RESTRICTED", "sources.source_documents", "METADATA_ONLY"
    if rel.startswith("research/transcriptions/"):
        return "AUTHORITATIVE_SOURCE", "sources.verses", "ELIGIBLE"
    if "bphs_waves/" in rel:
        return "DERIVED_RULE", "knowledge.rules", "ELIGIBLE"
    if "compiled_kb_bundle.json.gz" in rel:
        return "CANONICAL_RULE", "knowledge.rules", "ELIGIBLE"
    if "dasha_passage_register.json" in rel:
        return "AUTHORITATIVE_SOURCE", "sources.passages", "ELIGIBLE"
    if "dasha_clauses.json" in rel:
        return "CANONICAL_RULE", "knowledge.rules", "ELIGIBLE"
    if "classical/" in rel and rel.endswith(".json"):
        return "CANONICAL_RULE", "knowledge.rules", "ELIGIBLE"
    if "hindi_jyotish_dict.py" in rel:
        return "TRANSLATION", "reference.dictionary_entries", "ELIGIBLE"
    if rel.endswith(".py"):
        return "RUNTIME_MAPPING", "reference", "REFERENCE_ONLY"
    if rel.endswith(".json"):
        return "REFERENCE_DATA", "knowledge.original_records", "ELIGIBLE"
    return "UNRESOLVED", "governance.import_records", "REVIEW"


def build_inventory() -> dict[str, Any]:
    artifacts: list[dict[str, Any]] = []
    idx = 0
    for rel_dir, privacy in SCAN_DIRS:
        base = REPO_ROOT / rel_dir
        if not base.exists():
            continue
        for fp in sorted(base.rglob("*")):
            if not fp.is_file() or fp.suffix.lower() not in EXTS:
                continue
            idx += 1
            rel = str(fp.relative_to(REPO_ROOT))
            auth, dest, elig = _classify(rel, privacy)
            rec_count = _count_records(fp) if fp.stat().st_size < 80_000_000 else None
            artifacts.append(
                {
                    "artifact_id": f"ART-{idx:04d}",
                    "relative_path": rel,
                    "logical_source": fp.parts[-2] if len(fp.parts) >= 2 else rel_dir,
                    "file_format": fp.suffix.lower().lstrip("."),
                    "file_size_bytes": fp.stat().st_size,
                    "sha256": _sha256(fp),
                    "record_count": rec_count,
                    "encoding": "binary" if fp.suffix.lower() in {".pdf", ".gz", ".xlsx"} else "utf-8",
                    "schema_type": auth,
                    "authority_classification": auth,
                    "privacy_classification": privacy,
                    "migration_eligibility": elig,
                    "migration_destination": dest,
                    "duplicate_relationship": None,
                    "migration_status": "PENDING",
                    "outstanding_reason": None if elig == "ELIGIBLE" else elig,
                }
            )
    payload = {
        "schema_version": 1,
        "artifact_count": len(artifacts),
        "artifacts": artifacts,
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")

    by_auth: dict[str, int] = {}
    for a in artifacts:
        by_auth[a["authority_classification"]] = by_auth.get(a["authority_classification"], 0) + 1
    lines = [
        "# V36 Knowledge Inventory Baseline",
        "",
        f"- **Total discovered artifacts:** `{len(artifacts)}`",
        "",
        "| Authority Classification | Artifacts |",
        "|---|---:|",
    ]
    for k, v in sorted(by_auth.items()):
        lines.append(f"| `{k}` | {v} |")
    lines.append("")
    lines.append("Generated by `scripts/v36/inventory_knowledge.py`. Zero private document contents or credentials exposed.")
    OUT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return payload


if __name__ == "__main__":
    inv = build_inventory()
    print(f"INVENTORY_WRITTEN: {inv['artifact_count']} artifacts -> {OUT_JSON}")
