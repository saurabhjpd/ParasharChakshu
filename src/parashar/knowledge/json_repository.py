"""File-based JSON/JSON.GZ knowledge repository (existing default behaviour)."""

from __future__ import annotations

import gzip
import json
from pathlib import Path
from typing import Any

from parashar.knowledge.repository import LoadedRule

_KB_DIR = Path(__file__).resolve().parent


class JsonKnowledgeRepository:
    backend_name = "json"

    def __init__(self, kb_dir: Path | None = None, private_bundle: Path | None = None) -> None:
        self._kb_dir = kb_dir or _KB_DIR
        self._private_bundle = private_bundle
        self._cache: list[LoadedRule] | None = None

    def _load_all(self) -> list[LoadedRule]:
        if self._cache is not None:
            return self._cache
        loaded: list[LoadedRule] = []

        cb = self._kb_dir / "compiled_kb_bundle.json.gz"
        if cb.exists():
            data = json.loads(gzip.decompress(cb.read_bytes()).decode("utf-8"))
            for idx, r in enumerate(data.get("rules", [])):
                rid = str(r.get("id") or r.get("rule_id") or f"KB-{idx:05d}")
                cond = r.get("conditions") if isinstance(r.get("conditions"), dict) else {"raw": r.get("when") or r.get("condition") or {}}
                loaded.append(
                    LoadedRule(
                        rule_id=rid,
                        origin_group="compiled_kb_8082",
                        book_code="BPHS",
                        source_id=str(r.get("source_id") or "") or None,
                        version_no=1,
                        condition_tree=cond,
                        outcomes=[],
                        rule_kind=str(r.get("kind") or r.get("rule_type") or "LEGACY_KB"),
                        is_executable=bool(r.get("when") or r.get("conditions")),
                        has_unsupported_predicate=False,
                        is_reference_only=False,
                        runtime_status="INACTIVE",
                        expert_review_status="PENDING",
                        scoring_eligibility=False,
                    )
                )

        if self._private_bundle and self._private_bundle.exists():
            cr = json.loads(self._private_bundle.read_text(encoding="utf-8"))
            for r in cr.get("rules", []):
                src = r.get("source") if isinstance(r.get("source"), dict) else {}
                bcode = str(src.get("book") or src.get("book_code") or "UNKNOWN")
                conds = r.get("conditions") or {}
                cond_tree: dict[str, Any] = conds if isinstance(conds, dict) else {"all": conds}
                has_unsup = "UNSUPPORTED" in json.dumps(r, ensure_ascii=False)
                is_ref = bcode == "UTTARA_KALAMRITA" and not r.get("outcomes")
                loaded.append(
                    LoadedRule(
                        rule_id=str(r["rule_id"]),
                        origin_group="v29_v35_canonical",
                        book_code=bcode,
                        source_id=str(src.get("source_id") or src.get("chapter") or "") or None,
                        version_no=1,
                        condition_tree=cond_tree,
                        outcomes=list(r.get("outcomes") or []),
                        rule_kind="REFERENCE_ONLY" if is_ref else "CONDITIONAL",
                        is_executable=not has_unsup and not is_ref,
                        has_unsupported_predicate=has_unsup,
                        is_reference_only=is_ref,
                        runtime_status="OPT_IN_V35",
                        expert_review_status="PENDING",
                        scoring_eligibility=False,
                    )
                )

        self._cache = loaded
        return loaded

    def load_rules(
        self,
        *,
        origin_groups: tuple[str, ...] | None = None,
        release_code: str | None = None,
        executable_only: bool = False,
    ) -> list[LoadedRule]:
        _ = release_code
        rules = self._load_all()
        if origin_groups:
            allowed = set(origin_groups)
            rules = [r for r in rules if r.origin_group in allowed]
        if executable_only:
            rules = [r for r in rules if r.is_executable]
        return rules

    def count_rules(self, *, release_code: str | None = None) -> int:
        _ = release_code
        return len(self._load_all())

    def invalidate_cache(self) -> None:
        self._cache = None
