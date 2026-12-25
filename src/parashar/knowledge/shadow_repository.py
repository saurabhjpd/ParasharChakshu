"""Shadow knowledge repository executing JSON and PostgreSQL paths side by side."""

from __future__ import annotations

from dataclasses import dataclass

from parashar.knowledge.json_repository import JsonKnowledgeRepository
from parashar.knowledge.postgres_repository import PostgresKnowledgeRepository
from parashar.knowledge.repository import LoadedRule


@dataclass(frozen=True)
class ShadowDiff:
    json_count: int
    postgres_count: int
    only_in_json: list[str]
    only_in_postgres: list[str]


class ShadowKnowledgeRepository:
    backend_name = "shadow"

    def __init__(
        self,
        json_repo: JsonKnowledgeRepository,
        pg_repo: PostgresKnowledgeRepository,
    ) -> None:
        self._json = json_repo
        self._pg = pg_repo
        self.last_diff: ShadowDiff | None = None

    def load_rules(
        self,
        *,
        origin_groups: tuple[str, ...] | None = None,
        release_code: str | None = None,
        executable_only: bool = False,
    ) -> list[LoadedRule]:
        jr = self._json.load_rules(
            origin_groups=origin_groups, release_code=release_code, executable_only=executable_only
        )
        pr = self._pg.load_rules(
            origin_groups=origin_groups, release_code=release_code, executable_only=executable_only
        )
        j_ids = {r.rule_id for r in jr}
        p_ids = {r.rule_id for r in pr}
        self.last_diff = ShadowDiff(
            json_count=len(jr),
            postgres_count=len(pr),
            only_in_json=sorted(j_ids - p_ids),
            only_in_postgres=sorted(p_ids - j_ids),
        )
        return jr

    def count_rules(self, *, release_code: str | None = None) -> int:
        return self._json.count_rules(release_code=release_code)

    def invalidate_cache(self) -> None:
        self._json.invalidate_cache()
        self._pg.invalidate_cache()
