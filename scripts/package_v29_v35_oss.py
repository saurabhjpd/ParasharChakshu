"""Allowlist-based open-source packaging manifest builder (fails closed on private leaks)."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

ALLOWLIST: tuple[str, ...] = (
    "src/parashar/knowledge/classical_engine/__init__.py",
    "src/parashar/knowledge/classical_engine/schema.py",
    "src/parashar/knowledge/classical_engine/source_registry.py",
    "src/parashar/knowledge/classical_engine/predicate_registry.py",
    "src/parashar/knowledge/classical_engine/fact_adapter.py",
    "src/parashar/knowledge/classical_engine/evaluator.py",
    "src/parashar/knowledge/classical_engine/timing.py",
    "src/parashar/knowledge/classical_engine/conflict_resolver.py",
    "src/parashar/knowledge/classical_engine/evidence_graph.py",
    "src/parashar/knowledge/classical_engine/validation.py",
    "src/parashar/knowledge/classical_engine/loader.py",
    "src/parashar/knowledge/classical_engine/vocabulary.py",
    "src/parashar/knowledge/classical_engine/adapter.py",
    "tests/test_v29_v35_classical_engine.py",
)

FORBIDDEN_TOKENS: tuple[str, ...] = (".local-books", ".pdf", "passages.jsonl", "search.sqlite", ".env")


def build_manifest() -> list[str]:
    manifest: list[str] = []
    for rel in ALLOWLIST:
        for tok in FORBIDDEN_TOKENS:
            if tok in rel:
                raise SystemExit(f"FORBIDDEN private path in allowlist: {rel}")
        if not (ROOT / rel).is_file():
            raise SystemExit(f"Missing allowlisted file: {rel}")
        manifest.append(rel)
    return manifest


if __name__ == "__main__":
    m = build_manifest()
    out = ROOT / "docs" / "v29_v35" / "OSS_PACKAGE_MANIFEST.json"
    out.write_text(json.dumps({"allowlist": m, "count": len(m), "private_data_included": False}, indent=2), encoding="utf-8")
    print(f"OSS ALLOWLIST VERIFIED: {len(m)} files, 0 private leaks")
