"""Real PostgreSQL V36 integration, security, idempotency, and negative guard tests."""

from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

from parashar.knowledge.json_repository import JsonKnowledgeRepository
from parashar.knowledge.postgres_repository import PostgresKnowledgeRepository
from parashar.knowledge.shadow_repository import ShadowKnowledgeRepository
from parashar.persistence.config import load_persistence_config
from parashar.persistence.database import SCHEMAS, create_db_engine, ping_database


def _cfg():
    env_file = REPO_ROOT / ".env.v36.local"
    if not env_file.is_file() and not os.environ.get("PC_KNOWLEDGE_APP_URL"):
        pytest.fail("Real PostgreSQL credentials (.env.v36.local) missing; SQLite substitutes prohibited.")
    return load_persistence_config(env_file if env_file.is_file() else None)


def test_postgres_connection_and_identity() -> None:
    cfg = _cfg()
    eng = create_db_engine(cfg.url_for("app"), pool_size=2)
    try:
        ident = ping_database(eng)
        assert ident["database"] == "parashar_knowledge"
        assert ident["role"] == "pc_knowledge_app"
        assert "PostgreSQL 16" in ident["version"]
    finally:
        eng.dispose()


def test_alembic_revision_and_8_schemas() -> None:
    cfg = _cfg()
    eng = create_db_engine(cfg.url_for("app"), pool_size=2)
    try:
        with eng.connect() as conn:
            rev = conn.execute(text("SELECT version_num FROM governance.alembic_version")).scalar_one()
            assert rev == "0001_v36_initial"
            sc = conn.execute(
                text("SELECT count(*) FROM pg_namespace WHERE nspname = ANY(:s)"),
                {"s": list(SCHEMAS)},
            ).scalar_one()
            assert sc == 8
    finally:
        eng.dispose()


def test_migrated_counts_and_unicode_preservation() -> None:
    cfg = _cfg()
    eng = create_db_engine(cfg.url_for("app"), pool_size=2)
    try:
        with eng.connect() as conn:
            assert conn.execute(text("SELECT count(*) FROM sources.verses")).scalar_one() == 3076
            assert conn.execute(text("SELECT count(*) FROM sources.passages")).scalar_one() == 171
            assert conn.execute(text("SELECT count(*) FROM knowledge.rules WHERE origin_group='v29_v35_canonical'")).scalar_one() == 394
            assert conn.execute(text("SELECT count(*) FROM knowledge.rules WHERE origin_group='compiled_kb_8082'")).scalar_one() == 8082
            assert conn.execute(text("SELECT count(*) FROM knowledge.rules WHERE origin_group='bphs_wave'")).scalar_one() == 819
            # Sanskrit Devanagari preserved
            sample_sa = conn.execute(
                text("SELECT sanskrit_text FROM sources.verses WHERE confidence='HIGH' LIMIT 1")
            ).scalar_one()
            assert any("\u0900" <= ch <= "\u097f" for ch in sample_sa)
            # Hindi preserved in reference.grahas
            hi_sun = conn.execute(text("SELECT name_hi FROM reference.grahas WHERE code='SU'")).scalar_one()
            assert hi_sun == "सूर्य"
    finally:
        eng.dispose()


def test_scoring_protection_check_constraint() -> None:
    cfg = _cfg()
    eng = create_db_engine(cfg.url_for("migrator"), pool_size=1)
    try:
        with eng.connect() as conn:
            conn.execute(text("SET LOCAL ROLE pc_knowledge_owner;"))
            with pytest.raises(DBAPIError):
                conn.execute(
                    text(
                        "INSERT INTO knowledge.rules "
                        "(rule_id, original_rule_id, origin_group, expert_review_status, scoring_eligibility) "
                        "VALUES ('_TEST_BLOCK_SCORING', '_TEST_BLOCK_SCORING', 'test', 'PENDING', TRUE)"
                    )
                )
            conn.rollback()
    finally:
        eng.dispose()


def test_least_privilege_app_and_reader_roles() -> None:
    cfg = _cfg()
    app_eng = create_db_engine(cfg.url_for("app"), pool_size=1)
    rdr_eng = create_db_engine(cfg.url_for("reader"), pool_size=1)
    try:
        with app_eng.connect() as conn:
            with pytest.raises(DBAPIError):
                conn.execute(text("CREATE TABLE knowledge._app_ddl_forbidden(id int)"))
            conn.rollback()
            with pytest.raises(DBAPIError):
                conn.execute(text("SELECT count(*) FROM validation.historical_subjects"))
            conn.rollback()
        with rdr_eng.connect() as conn:
            assert conn.execute(text("SELECT count(*) FROM knowledge.rules")).scalar_one() >= 9000
            with pytest.raises(DBAPIError):
                conn.execute(text("DELETE FROM knowledge.rules WHERE rule_id = '_NOPE'"))
            conn.rollback()
            with pytest.raises(DBAPIError):
                conn.execute(text("SELECT count(*) FROM sources.source_documents"))
            conn.rollback()
    finally:
        app_eng.dispose()
        rdr_eng.dispose()


def test_shadow_parity_and_cache_invalidation() -> None:
    cfg = _cfg()
    eng = create_db_engine(cfg.url_for("app"), pool_size=2)
    try:
        jr = JsonKnowledgeRepository(private_bundle=REPO_ROOT / ".local-books/v29_v35/canonical_rules.json")
        pr = PostgresKnowledgeRepository(engine=eng, default_release="v36.0.0")
        sh = ShadowKnowledgeRepository(jr, pr)
        rules = sh.load_rules(origin_groups=("v29_v35_canonical",))
        assert len(rules) == 394
        assert sh.last_diff is not None
        assert sh.last_diff.only_in_json == []
        assert sh.last_diff.only_in_postgres == []
        pr.invalidate_cache()
        assert pr.count_rules(release_code="v36.0.0") >= 9000
    finally:
        eng.dispose()


def test_postgres_backend_fails_loudly_when_unavailable() -> None:
    bad_eng = create_db_engine("postgresql+psycopg://bad:bad@127.0.0.1:59999/nonexistent", pool_size=1)
    try:
        repo = PostgresKnowledgeRepository(engine=bad_eng)
        with pytest.raises(DBAPIError):
            repo.load_rules()
    finally:
        bad_eng.dispose()
