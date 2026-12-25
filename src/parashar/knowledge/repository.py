"""Pluggable knowledge repository contract supporting json / postgres / shadow modes."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Protocol


@dataclass(frozen=True)
class LoadedRule:
    rule_id: str
    origin_group: str
    book_code: str | None
    source_id: str | None
    version_no: int
    condition_tree: dict[str, Any]
    outcomes: list[dict[str, Any]]
    rule_kind: str
    is_executable: bool
    has_unsupported_predicate: bool
    is_reference_only: bool
    runtime_status: str
    expert_review_status: str
    scoring_eligibility: bool


class KnowledgeRepository(Protocol):
    backend_name: str

    def load_rules(
        self,
        *,
        origin_groups: tuple[str, ...] | None = None,
        release_code: str | None = None,
        executable_only: bool = False,
    ) -> list[LoadedRule]: ...

    def count_rules(self, *, release_code: str | None = None) -> int: ...

    def invalidate_cache(self) -> None: ...
