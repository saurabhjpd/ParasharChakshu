"""PostgreSQL-backed knowledge repository.

Never silently falls back to JSON if the database is unavailable.
Loads versioned rule bundles in bulk and caches them per release_code.
"""

from __future__ import annotations

from sqlalchemy import func, select
from sqlalchemy.engine import Engine

from parashar.knowledge.repository import LoadedRule
from parashar.persistence.config import load_persistence_config
from parashar.persistence.database import create_db_engine, create_session_factory
from parashar.persistence.models import knowledge as km


class PostgresKnowledgeRepository:
    backend_name = "postgres"

    def __init__(
        self,
        *,
        engine: Engine | None = None,
        default_release: str | None = "v36.0.0",
    ) -> None:
        self._owns_engine = engine is None
        if engine is not None:
            self._engine = engine
        else:
            cfg = load_persistence_config()
            self._engine = create_db_engine(cfg.url_for("app"))
        self._session_factory = create_session_factory(self._engine)
        self._default_release = default_release
        self._cache: dict[str, list[LoadedRule]] = {}

    def _load_release(self, release_code: str | None) -> list[LoadedRule]:
        key = release_code or self._default_release or "__active__"
        if key in self._cache:
            return self._cache[key]

        with self._session_factory() as session:
            stmt = (
                select(km.Rule, km.RuleVersion)
                .join(km.RuleVersion, km.RuleVersion.rule_id == km.Rule.id)
                .where(km.RuleVersion.version_no == km.Rule.current_version)
            )
            if release_code or self._default_release:
                rel_code = release_code or self._default_release
                stmt = (
                    stmt.join(km.ReleaseMember, km.ReleaseMember.rule_version_id == km.RuleVersion.id)
                    .join(km.KnowledgeRelease, km.KnowledgeRelease.id == km.ReleaseMember.release_id)
                    .where(km.KnowledgeRelease.release_code == rel_code)
                )
            rows = session.execute(stmt).all()
            rv_ids = [rv.id for _, rv in rows]
            outcomes_by_rv: dict[int, list[dict[str, object]]] = {}
            if rv_ids:
                out_rows = session.execute(
                    select(km.RuleOutcome).where(km.RuleOutcome.rule_version_id.in_(rv_ids))
                ).scalars().all()
                for o in out_rows:
                    outcomes_by_rv.setdefault(o.rule_version_id, []).append(
                        {
                            "outcome_id": o.outcome_key,
                            "polarity": o.polarity,
                            "en": o.text_en,
                            "hi": o.text_hi,
                            "domains": o.domain_codes,
                            "events": o.event_codes,
                        }
                    )

        loaded = [
            LoadedRule(
                rule_id=r.rule_id,
                origin_group=r.origin_group,
                book_code=r.book_code,
                source_id=r.source_id,
                version_no=rv.version_no,
                condition_tree=rv.condition_tree,
                outcomes=outcomes_by_rv.get(rv.id, []),
                rule_kind=r.rule_kind,
                is_executable=r.is_executable,
                has_unsupported_predicate=r.has_unsupported_predicate,
                is_reference_only=r.is_reference_only,
                runtime_status=r.runtime_status,
                expert_review_status=r.expert_review_status,
                scoring_eligibility=r.scoring_eligibility,
            )
            for r, rv in rows
        ]
        self._cache[key] = loaded
        return loaded

    def load_rules(
        self,
        *,
        origin_groups: tuple[str, ...] | None = None,
        release_code: str | None = None,
        executable_only: bool = False,
    ) -> list[LoadedRule]:
        rules = self._load_release(release_code)
        if origin_groups:
            allowed = set(origin_groups)
            rules = [r for r in rules if r.origin_group in allowed]
        if executable_only:
            rules = [r for r in rules if r.is_executable]
        return rules

    def count_rules(self, *, release_code: str | None = None) -> int:
        with self._session_factory() as session:
            if release_code or self._default_release:
                rel_code = release_code or self._default_release
                cnt = session.execute(
                    select(func.count(km.ReleaseMember.rule_version_id))
                    .join(km.KnowledgeRelease, km.KnowledgeRelease.id == km.ReleaseMember.release_id)
                    .where(km.KnowledgeRelease.release_code == rel_code)
                ).scalar_one()
                return int(cnt)
            return int(session.execute(select(func.count(km.Rule.id))).scalar_one())

    def invalidate_cache(self) -> None:
        self._cache.clear()

    def close(self) -> None:
        if self._owns_engine:
            self._engine.dispose()
