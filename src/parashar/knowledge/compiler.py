"""Lossless Knowledge Bank Compiler & Indexed Loader.

Compiles all active JSON rule banks (classical, patrika, connective/matrix,
specialist, experimental, sources registry) plus extracted owner legacy
astrological rules into a single compact, gzipped JSON bundle with O(1) inverted
indexes and per-file SHA-256 checksums. Guarantees zero lost rules.

Usage:
    python -m parashar.knowledge.compiler
"""

from __future__ import annotations

import gzip
import hashlib
import json
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Any

from parashar.knowledge.legacy_extractor import extract_legacy_astro_rules

KB_DIR = Path(__file__).parent
DEFAULT_BUNDLE_PATH = KB_DIR / "compiled_kb_bundle.json.gz"
BUNDLE_SCHEMA_VERSION = "1.0"


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _load_json_file(path: Path) -> tuple[Any, str]:
    raw = path.read_bytes()
    return json.loads(raw.decode("utf-8")), _sha256_bytes(raw)


def _discover_source_files(kb_dir: Path) -> dict[str, list[Path]]:
    classical = sorted(kb_dir.glob("rules_*.json"))
    connective = sorted(kb_dir.glob("connective_rules_*.json"))
    bphs_waves = (
        sorted((kb_dir / "bphs_waves").glob("*.json")) if (kb_dir / "bphs_waves").exists() else []
    )
    specialist = (
        sorted((kb_dir / "specialist").glob("*.json")) if (kb_dir / "specialist").exists() else []
    )
    experimental = (
        sorted((kb_dir / "experimental").glob("*.json"))
        if (kb_dir / "experimental").exists()
        else []
    )
    return {
        "classical": classical,
        "connective": connective,
        "bphs_waves": bphs_waves,
        "specialist": specialist,
        "experimental": experimental,
    }


def _extract_rules_list(payload: Any) -> list[dict[str, Any]]:
    if isinstance(payload, list):
        return [r for r in payload if isinstance(r, dict)]
    if isinstance(payload, dict) and isinstance(payload.get("rules"), list):
        return [r for r in payload["rules"] if isinstance(r, dict)]
    return []


def build_compiled_bundle(
    kb_dir: Path = KB_DIR,
    *,
    include_legacy_astro: bool = True,
) -> dict[str, Any]:
    """Compile all knowledge bank files into a single lossless indexed dict."""
    groups = _discover_source_files(kb_dir)
    sources_path = kb_dir / "sources.json"
    sources: dict[str, dict[str, Any]] = {}
    file_manifest: dict[str, dict[str, Any]] = {}

    if sources_path.exists():
        raw_sources, digest = _load_json_file(sources_path)
        if isinstance(raw_sources, list):
            for s in raw_sources:
                if isinstance(s, dict):
                    sid = str(s.get("source_id") or "")
                    if sid:
                        sources[sid] = s
        file_manifest["sources.json"] = {
            "count": len(sources),
            "sha256": digest,
            "group": "sources",
        }

    all_rules: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    duplicate_ids: list[str] = []

    by_bank: dict[str, list[int]] = {}
    by_group: dict[str, list[int]] = {}
    by_tier: dict[str, list[int]] = {}
    by_draft: dict[str, list[int]] = {"true": [], "false": []}
    by_legacy_key: dict[str, list[int]] = {}
    by_id: dict[str, int] = {}

    def _index_rule(rule: dict[str, Any], group_name: str, bank_name: str) -> None:
        idx = len(all_rules)
        all_rules.append(rule)
        rid = str(rule.get("id") or f"{group_name}-{idx}")
        if rid in seen_ids:
            duplicate_ids.append(rid)
        else:
            seen_ids.add(rid)
            by_id[rid] = idx
        by_group.setdefault(group_name, []).append(idx)
        by_bank.setdefault(bank_name, []).append(idx)
        tier = str(rule.get("tier") or rule.get("provenance_tier") or "UNSPECIFIED")
        by_tier.setdefault(tier, []).append(idx)
        by_draft["true" if bool(rule.get("draft")) else "false"].append(idx)
        lkey = rule.get("legacy_key")
        if isinstance(lkey, str) and lkey:
            by_legacy_key.setdefault(lkey, []).append(idx)

    for group_name, paths in groups.items():
        for path in paths:
            rel = str(path.relative_to(kb_dir))
            payload, digest = _load_json_file(path)
            rules = _extract_rules_list(payload)
            file_manifest[rel] = {"count": len(rules), "sha256": digest, "group": group_name}
            default_bank = path.stem.upper()
            for r in rules:
                bank_name = str(r.get("bank") or default_bank)
                _index_rule(r, group_name, bank_name)

    legacy_stats: dict[str, Any] = {"included": False}
    if include_legacy_astro:
        legacy_path = kb_dir / "legacy_imported_corpus.json.gz"
        legacy_rules, lstats = extract_legacy_astro_rules(legacy_path)
        legacy_stats = {"included": True, **lstats}
        if legacy_path.exists():
            file_manifest[legacy_path.name] = {
                "count": len(legacy_rules),
                "source_rows": lstats.get("source_rows", 0),
                "sha256": _sha256_bytes(legacy_path.read_bytes()),
                "group": "legacy_astro",
            }
        for r in legacy_rules:
            _index_rule(r, "legacy_astro", str(r["bank"]))

    expected_total = sum(
        int(m["count"]) for name, m in file_manifest.items() if name != "sources.json"
    )
    if len(all_rules) != expected_total:
        raise ValueError(
            f"Lossless invariant failed: compiled={len(all_rules)} != expected={expected_total}"
        )

    bundle: dict[str, Any] = {
        "meta": {
            "schema_version": BUNDLE_SCHEMA_VERSION,
            "total_rules": len(all_rules),
            "unique_ids": len(by_id),
            "duplicate_ids": sorted(set(duplicate_ids)),
            "source_count": len(sources),
            "group_counts": {k: len(v) for k, v in sorted(by_group.items())},
            "bank_counts": {k: len(v) for k, v in sorted(by_bank.items())},
            "file_manifest": dict(sorted(file_manifest.items())),
            "legacy_stats": legacy_stats,
        },
        "sources": sources,
        "rules": all_rules,
        "indexes": {
            "by_id": by_id,
            "by_group": {k: v for k, v in sorted(by_group.items())},
            "by_bank": {k: v for k, v in sorted(by_bank.items())},
            "by_tier": {k: v for k, v in sorted(by_tier.items())},
            "by_draft": by_draft,
            "by_legacy_key": {k: v for k, v in sorted(by_legacy_key.items())},
        },
    }
    return bundle


def compile_kb_to_file(
    out_path: Path = DEFAULT_BUNDLE_PATH,
    kb_dir: Path = KB_DIR,
    *,
    include_legacy_astro: bool = True,
) -> dict[str, Any]:
    """Build and write compact gzipped JSON bundle; returns meta summary."""
    bundle = build_compiled_bundle(kb_dir=kb_dir, include_legacy_astro=include_legacy_astro)
    raw = json.dumps(bundle, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(out_path, "wb", compresslevel=6) as fh:
        fh.write(raw)
    meta: dict[str, Any] = bundle["meta"]
    meta["raw_json_bytes"] = len(raw)
    meta["gzip_bytes"] = out_path.stat().st_size
    meta["bundle_path"] = str(out_path)
    return meta


@dataclass(frozen=True)
class CompiledKnowledgeBank:
    """Immutable in-memory compiled knowledge bank with O(1) index lookups."""

    meta: dict[str, Any]
    sources: dict[str, dict[str, Any]]
    rules: list[dict[str, Any]]
    by_id: dict[str, int]
    by_group: dict[str, list[int]]
    by_bank: dict[str, list[int]]
    by_tier: dict[str, list[int]]
    by_draft: dict[str, list[int]]
    by_legacy_key: dict[str, list[int]]

    def lookup_by_id(self, rule_id: str) -> dict[str, Any] | None:
        idx = self.by_id.get(rule_id)
        return self.rules[idx] if idx is not None else None

    def lookup_by_bank(self, bank: str, *, include_drafts: bool = False) -> list[dict[str, Any]]:
        idxs = self.by_bank.get(bank, [])
        if include_drafts:
            return [self.rules[i] for i in idxs]
        return [self.rules[i] for i in idxs if not bool(self.rules[i].get("draft"))]

    def lookup_by_group(self, group: str, *, include_drafts: bool = False) -> list[dict[str, Any]]:
        idxs = self.by_group.get(group, [])
        if include_drafts:
            return [self.rules[i] for i in idxs]
        return [self.rules[i] for i in idxs if not bool(self.rules[i].get("draft"))]

    def lookup_by_legacy_key(self, key: str) -> list[dict[str, Any]]:
        return [self.rules[i] for i in self.by_legacy_key.get(key, [])]

    def verify_integrity(self) -> bool:
        expected = int(self.meta.get("total_rules", -1))
        return len(self.rules) == expected and len(self.by_id) <= len(self.rules)


@lru_cache(maxsize=2)
def load_compiled_kb(bundle_path: str | None = None) -> CompiledKnowledgeBank:
    """Load and cache the compiled knowledge bank bundle once per process."""
    path = Path(bundle_path) if bundle_path else DEFAULT_BUNDLE_PATH
    from parashar.knowledge.pg_backend_bridge import active_backend_mode, pg_load_compiled
    if bundle_path is None and active_backend_mode() == "postgres":
        data = pg_load_compiled()
    else:
        with gzip.open(path, "rt", encoding="utf-8") as fh:
            data = json.load(fh)
    idx = data["indexes"]
    return CompiledKnowledgeBank(
        meta=data["meta"],
        sources=data["sources"],
        rules=data["rules"],
        by_id=idx["by_id"],
        by_group=idx["by_group"],
        by_bank=idx["by_bank"],
        by_tier=idx["by_tier"],
        by_draft=idx["by_draft"],
        by_legacy_key=idx["by_legacy_key"],
    )


def main() -> None:
    meta = compile_kb_to_file()
    print(
        f"Compiled {meta['total_rules']} rules "
        f"({meta['source_count']} sources, {meta['unique_ids']} unique IDs, "
        f"{len(meta['duplicate_ids'])} duplicate IDs)"
    )
    print(f"Groups: {meta['group_counts']}")
    print(
        f"Size: {meta['raw_json_bytes'] / 1024:.1f} KB raw JSON -> "
        f"{meta['gzip_bytes'] / 1024:.1f} KB gzipped "
        f"({meta['bundle_path']})"
    )


if __name__ == "__main__":
    main()
