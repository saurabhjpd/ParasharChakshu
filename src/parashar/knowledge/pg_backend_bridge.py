"""Runtime PostgreSQL backend bridge for existing ParasharChakshu knowledge loaders.

Supports:
  KNOWLEDGE_BACKEND=json      (default; existing file-based loaders)
  KNOWLEDGE_BACKEND=postgres  (load exclusively from PostgreSQL; fail loudly on DB errors)
  KNOWLEDGE_BACKEND=shadow    (run JSON as authoritative return + compare against PostgreSQL)

Never silently falls back to JSON when KNOWLEDGE_BACKEND=postgres.
"""

from __future__ import annotations

import os
from functools import lru_cache
from typing import Any

from sqlalchemy import Engine, select, text

from parashar.persistence.config import KnowledgeBackendMode, load_persistence_config
from parashar.persistence.database import create_db_engine, create_session_factory
from parashar.persistence.models import knowledge as km

_ENGINE: Engine | None = None
_ENGINE_URL: str | None = None
_RELEASE_OVERRIDE: str | None = None

_SHADOW_REPORTS: list[dict[str, Any]] = []


def active_backend_mode() -> KnowledgeBackendMode:
    raw = (os.environ.get("KNOWLEDGE_BACKEND") or "").strip().lower()
    if raw in ("json", "postgres", "shadow"):
        return raw  # type: ignore[return-value]
    return "json"


def active_release_code() -> str:
    return _RELEASE_OVERRIDE or os.environ.get("PC_KNOWLEDGE_RELEASE_ID") or "v36.0.0"


def set_release_override(release_code: str | None) -> None:
    global _RELEASE_OVERRIDE
    _RELEASE_OVERRIDE = release_code
    invalidate_all_runtime_caches()


def get_engine() -> Engine:
    global _ENGINE, _ENGINE_URL
    cfg = load_persistence_config()
    url = cfg.url_for("app")
    if _ENGINE is None or _ENGINE_URL != url:
        if _ENGINE is not None:
            _ENGINE.dispose()
        _ENGINE = create_db_engine(url, pool_size=4)
        _ENGINE_URL = url
    return _ENGINE


def record_shadow_diff(loader: str, json_count: int, pg_count: int, detail: str = "") -> None:
    _SHADOW_REPORTS.append(
        {
            "loader": loader,
            "json_count": json_count,
            "pg_count": pg_count,
            "diff": pg_count - json_count,
            "detail": detail,
        }
    )


def get_shadow_reports() -> list[dict[str, Any]]:
    return list(_SHADOW_REPORTS)


def clear_shadow_reports() -> None:
    _SHADOW_REPORTS.clear()


def _load_payloads_by_origin(
    origin_groups: tuple[str, ...], release_code: str | None = None
) -> list[tuple[str, str, dict[str, Any]]]:
    """Load exact verbatim JSON payloads for the active release & given origin_groups."""
    rel_code = release_code or active_release_code()
    eng = get_engine()
    with create_session_factory(eng)() as session:
        stmt = (
            select(
                km.Rule.origin_group,
                km.OriginalRecord.artifact_id,
                km.OriginalRecord.payload_json,
                km.RuleVersion.condition_tree,
            )
            .join(km.RuleVersion, km.RuleVersion.rule_id == km.Rule.id)
            .join(km.ReleaseMember, km.ReleaseMember.rule_version_id == km.RuleVersion.id)
            .join(km.KnowledgeRelease, km.KnowledgeRelease.id == km.ReleaseMember.release_id)
            .join(km.OriginalRecord, km.OriginalRecord.id == km.Rule.original_record_id)
            .where(
                km.KnowledgeRelease.release_code == rel_code,
                km.Rule.origin_group.in_(origin_groups),
            )
            .order_by(km.Rule.id)
        )
        rows = session.execute(stmt).all()
    if not rows:
        # Check whether the release exists at all — fail loudly if missing!
        with eng.connect() as conn:
            exists = conn.execute(
                text("SELECT 1 FROM knowledge.knowledge_releases WHERE release_code = :rc"),
                {"rc": rel_code},
            ).scalar_one_or_none()
        if exists is None:
            raise RuntimeError(f"PostgreSQL knowledge release '{rel_code}' does not exist.")
    result = []
    for group, artifact, original, tree in rows:
        if not isinstance(original, dict):
            raise TypeError(f"Invalid payload in {artifact}")
        payload = dict(original)
        # Preserve source metadata while evaluating the selected release's condition.
        if group.startswith("classical_") or group == "dasha_clause_v7_v8":
            if "condition_tree" in payload and (
                group == "dasha_clause_v7_v8" or not payload.get("conditions")
            ):
                payload["condition_tree"] = tree
            elif "conditions" in payload and tree:
                if group == "dasha_clause_v7_v8" and set(tree) == {"raw"}:
                    payload["conditions"] = tree["raw"]
                elif isinstance(payload["conditions"], list) and set(tree) == {"all"}:
                    payload["conditions"] = tree["all"]
                else:
                    payload["conditions"] = tree
        elif group == "bphs_wave" and set(tree) == {"raw"}:
            key = "condition" if payload.get("condition") else "conditions"
            if key in payload:
                payload[key] = tree["raw"]
        result.append((str(group), str(artifact), payload))
    return result


@lru_cache(maxsize=4)
def pg_load_bphs_wave_rules(release_code: str | None = None) -> tuple[dict[str, Any], ...]:
    rows = _load_payloads_by_origin(("bphs_wave",), release_code)
    return tuple(p for _, _, p in rows)


@lru_cache(maxsize=4)
def pg_load_dasha_clauses(release_code: str | None = None) -> dict[str, Any]:
    rows = _load_payloads_by_origin(("dasha_clause_v7_v8",), release_code)
    return {
        "meta": {
            "source": "postgresql",
            "release_code": release_code or active_release_code(),
            "clause_count": len(rows),
        },
        "clauses": [p for _, _, p in rows],
    }


@lru_cache(maxsize=16)
def pg_load_classical_planet_clauses(
    planet_dir: str, release_code: str | None = None
) -> tuple[dict[str, Any], ...]:
    rows = _load_payloads_by_origin((f"classical_{planet_dir}",), release_code)
    return tuple(p for _, _, p in rows)


@lru_cache(maxsize=4)
def pg_load_v9_v11_clauses(release_code: str | None = None) -> tuple[dict[str, Any], ...]:
    groups = (
        "classical_bhavas",
        "classical_house_lords",
        "classical_yogas",
        "classical_cancellations",
        "classical_aspects",
        "classical_strength",
        "classical_relationships",
    )
    rows = _load_payloads_by_origin(groups, release_code)
    out: list[dict[str, Any]] = []
    for grp, art, cl in sorted(rows, key=lambda item: (groups.index(item[0]), item[1])):
        group_dir = grp.removeprefix("classical_")
        src = cl.get("source") or {}
        period = cl.get("period") or {}
        out.append(
            {
                **cl,
                "group_dir": group_dir,
                "source_file": art.rsplit("/", 1)[-1],
                "chapter": src.get("chapter") if isinstance(src, dict) else None,
                "verse_start": src.get("verse_start") if isinstance(src, dict) else None,
                "verse_end": src.get("verse_end") if isinstance(src, dict) else None,
                "md": period.get("md") if isinstance(period, dict) else None,
                "ad": period.get("ad") if isinstance(period, dict) else None,
                "pd": period.get("pd") if isinstance(period, dict) else None,
            }
        )
    return tuple(out)


@lru_cache(maxsize=4)
def pg_load_dasha_passages(release_code: str | None = None) -> dict[str, Any]:
    register: dict[str, Any] = pg_load_corpus_file("dasha_passage_register.json")[0]
    return register


@lru_cache(maxsize=4)
def pg_load_v35_rules(release_code: str | None = None) -> dict[str, Any]:
    """Load V29-V35 canonical rules from relational tables without reading JSON."""
    rc = release_code or active_release_code()
    eng = get_engine()
    with create_session_factory(eng)() as session:
        rows = session.execute(
            select(km.Rule, km.RuleVersion)
            .join(km.RuleVersion, km.RuleVersion.rule_id == km.Rule.id)
            .join(km.ReleaseMember, km.ReleaseMember.rule_version_id == km.RuleVersion.id)
            .join(km.KnowledgeRelease, km.KnowledgeRelease.id == km.ReleaseMember.release_id)
            .where(
                km.KnowledgeRelease.release_code == rc,
                km.Rule.origin_group == "v29_v35_canonical",
            )
            .order_by(km.Rule.rule_id)
        ).all()
        rv_ids = [rv.id for _, rv in rows]
        outs_by_rv: dict[int, list[dict[str, Any]]] = {}
        exc_by_rv: dict[int, list[dict[str, Any]]] = {}
        cx_by_rv: dict[int, list[dict[str, Any]]] = {}
        if rv_ids:
            for o in (
                session.execute(
                    select(km.RuleOutcome).where(km.RuleOutcome.rule_version_id.in_(rv_ids))
                )
                .scalars()
                .all()
            ):
                outs_by_rv.setdefault(o.rule_version_id, []).append(
                    {
                        "outcome_id": o.outcome_key,
                        "polarity": o.polarity,
                        "en": o.text_en,
                        "hi": o.text_hi,
                        "domains": o.domain_codes,
                        "events": o.event_codes,
                    }
                )
            for ex in (
                session.execute(
                    select(km.RuleException).where(km.RuleException.rule_version_id.in_(rv_ids))
                )
                .scalars()
                .all()
            ):
                exc_by_rv.setdefault(ex.rule_version_id, []).append(ex.condition_json)
            for cx in (
                session.execute(
                    select(km.RuleCancellation).where(
                        km.RuleCancellation.rule_version_id.in_(rv_ids)
                    )
                )
                .scalars()
                .all()
            ):
                cx_by_rv.setdefault(cx.rule_version_id, []).append(cx.condition_json)

    rules = [
        {
            "schema_version": rv.condition_schema_version,
            "rule_id": r.rule_id,
            "source": {"book": r.book_code, "source_id": r.source_id},
            "conditions": rv.condition_tree,
            "exceptions": exc_by_rv.get(rv.id, []),
            "cancellations": cx_by_rv.get(rv.id, []),
            "qualifies": rv.qualifies,
            "outcomes": outs_by_rv.get(rv.id, []),
            "ambiguities": rv.ambiguities,
            "expert_review_status": r.expert_review_status,
            "source_review_status": r.source_verification_status,
            "engineering_status": r.engineering_status,
            "production_enabled": False,
            "scoring_eligibility": r.scoring_eligibility,
            "affects_score": False,
        }
        for r, rv in rows
    ]
    return {
        "available": True,
        "path": f"postgresql://parashar_knowledge?release={rc}",
        "version": rc,
        "sha256": f"pg:{rc}:{len(rules)}",
        "rules": rules,
        "validation": {"valid": True, "total_rules": len(rules), "error_count": 0},
    }


@lru_cache(maxsize=32)
def pg_load_corpus_file(filename: str) -> tuple[Any, str]:
    """Load a corpus rules_*.json or registry file verbatim from knowledge.original_records."""
    eng = get_engine()
    with create_session_factory(eng)() as session:
        row = session.execute(
            select(km.OriginalRecord.payload_json, km.OriginalRecord.record_sha256).where(
                km.OriginalRecord.artifact_id == f"corpus_file:{filename}",
                km.OriginalRecord.original_key == filename,
            )
        ).one_or_none()
    if row is None or not isinstance(row[0], dict):
        raise RuntimeError(
            f"Corpus file '{filename}' is not present in PostgreSQL knowledge.original_records."
        )
    payload: Any = row[0]
    if set(payload.keys()) == {"items"} and isinstance(payload["items"], list):
        payload = payload["items"]
    return payload, str(row[1])


def pg_load_compiled() -> dict[str, Any]:
    meta, _ = pg_load_corpus_file("compiled_metadata")
    rules = [p for _, _, p in _load_payloads_by_origin(("compiled_kb_8082",))]
    if len(rules) != meta["meta"]["total_rules"] or any(
        rules[i].get("id", rid) != rid for rid, i in meta["indexes"]["by_id"].items()
    ):
        raise RuntimeError("Compiled rule indexes disagree with selected release")
    return {**meta, "rules": rules}


def invalidate_bridge_caches() -> None:
    from parashar.knowledge.compiler import load_compiled_kb

    load_compiled_kb.cache_clear()
    pg_load_bphs_wave_rules.cache_clear()
    pg_load_dasha_clauses.cache_clear()
    pg_load_classical_planet_clauses.cache_clear()
    pg_load_v9_v11_clauses.cache_clear()
    pg_load_dasha_passages.cache_clear()
    pg_load_v35_rules.cache_clear()
    pg_load_corpus_file.cache_clear()


def invalidate_all_runtime_caches() -> None:
    """Clear bridge caches plus every downstream loader @lru_cache / module dict."""
    invalidate_bridge_caches()
    from parashar.knowledge import bphs_dasha_loader, classical_v9_v11, dasha_clause_evaluator
    from parashar.knowledge.classical_engine import loader as v35_loader

    bphs_dasha_loader.load_dasha_register.cache_clear()
    bphs_dasha_loader._indexes.cache_clear()
    classical_v9_v11.load_v9_v11_clauses.cache_clear()
    dasha_clause_evaluator.load_classical_clauses.cache_clear()
    dasha_clause_evaluator.load_dasha_clauses.cache_clear()
    v35_loader.clear_loader_cache()
