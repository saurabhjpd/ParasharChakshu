"""Governance, audit, and migration tracking tables (schema: governance)."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, Text, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from parashar.persistence.database import Base

_S = {"schema": "governance"}


class _TS:
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


class RuleReview(Base, _TS):
    __tablename__ = "rule_reviews"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    rule_id: Mapped[int] = mapped_column(ForeignKey("knowledge.rules.id"), nullable=False)
    reviewer: Mapped[str] = mapped_column(String(128), nullable=False)
    decision: Mapped[str] = mapped_column(String(32), nullable=False)
    comments: Mapped[str | None] = mapped_column(Text)


class SourceVerification(Base, _TS):
    __tablename__ = "source_verifications"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    verse_id: Mapped[int | None] = mapped_column(ForeignKey("sources.verses.id"))
    passage_id: Mapped[int | None] = mapped_column(ForeignKey("sources.passages.id"))
    verifier: Mapped[str] = mapped_column(String(128), nullable=False)
    status: Mapped[str] = mapped_column(String(32), nullable=False)


class ExpertApproval(Base, _TS):
    __tablename__ = "expert_approvals"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    rule_id: Mapped[int] = mapped_column(ForeignKey("knowledge.rules.id"), nullable=False)
    expert_name: Mapped[str] = mapped_column(String(128), nullable=False)
    approval_status: Mapped[str] = mapped_column(String(32), nullable=False)
    evidence_note: Mapped[str | None] = mapped_column(Text)


class RuleChangeHistory(Base, _TS):
    __tablename__ = "rule_change_history"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    rule_id: Mapped[int] = mapped_column(ForeignKey("knowledge.rules.id"), nullable=False)
    from_version: Mapped[int | None] = mapped_column(Integer)
    to_version: Mapped[int] = mapped_column(Integer, nullable=False)
    actor: Mapped[str] = mapped_column(String(128), nullable=False)
    reason: Mapped[str] = mapped_column(Text, nullable=False)


class ReleaseValidation(Base, _TS):
    __tablename__ = "release_validations"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    release_id: Mapped[int] = mapped_column(
        ForeignKey("knowledge.knowledge_releases.id"), nullable=False
    )
    status: Mapped[str] = mapped_column(String(32), nullable=False)
    report: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict, nullable=False)


class RejectedInterpretation(Base, _TS):
    __tablename__ = "rejected_interpretations"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    rule_id: Mapped[int | None] = mapped_column(ForeignKey("knowledge.rules.id"))
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    payload: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict, nullable=False)


class AuditLog(Base, _TS):
    __tablename__ = "audit_logs"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    actor: Mapped[str] = mapped_column(String(128), nullable=False)
    action: Mapped[str] = mapped_column(String(96), nullable=False)
    entity_type: Mapped[str] = mapped_column(String(64), nullable=False)
    entity_id: Mapped[str] = mapped_column(String(128), nullable=False)
    details: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict, nullable=False)


class ImportRun(Base, _TS):
    __tablename__ = "import_runs"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    run_uid: Mapped[str] = mapped_column(String(128), unique=True, nullable=False)
    step_name: Mapped[str] = mapped_column(String(96), nullable=False)
    status: Mapped[str] = mapped_column(String(32), nullable=False)  # RUNNING/COMPLETED/FAILED
    inserted_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    unchanged_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    duplicate_linked_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    quarantined_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    failed_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    duration_seconds: Mapped[float | None] = mapped_column(Float)
    meta: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict, nullable=False)


class ImportRecord(Base, _TS):
    __tablename__ = "import_records"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    import_run_id: Mapped[int] = mapped_column(
        ForeignKey("governance.import_runs.id"), nullable=False, index=True
    )
    artifact_id: Mapped[str] = mapped_column(String(128), nullable=False)
    source_key: Mapped[str] = mapped_column(String(256), nullable=False)
    disposition: Mapped[str] = mapped_column(String(32), nullable=False)
    target_ref: Mapped[str | None] = mapped_column(String(192))


class ImportError(Base, _TS):
    __tablename__ = "import_errors"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    import_run_id: Mapped[int] = mapped_column(
        ForeignKey("governance.import_runs.id"), nullable=False
    )
    source_key: Mapped[str] = mapped_column(String(256), nullable=False)
    error_message: Mapped[str] = mapped_column(Text, nullable=False)


class MigrationManifest(Base, _TS):
    __tablename__ = "migration_manifest"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    manifest_uid: Mapped[str] = mapped_column(String(128), unique=True, nullable=False)
    git_sha: Mapped[str] = mapped_column(String(64), nullable=False)
    summary: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict, nullable=False)
