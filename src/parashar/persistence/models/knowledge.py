"""Core predictive rule bank tables (schema: knowledge)."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from parashar.persistence.database import Base

_S = {"schema": "knowledge"}


class _TS:
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


class RuleCategory(Base, _TS):
    __tablename__ = "rule_categories"
    __table_args__ = (_S,)
    code: Mapped[str] = mapped_column(String(32), primary_key=True)  # R01..R25
    name_en: Mapped[str] = mapped_column(String(96), nullable=False)
    description: Mapped[str] = mapped_column(Text, default="", nullable=False)


class FactDefinition(Base, _TS):
    __tablename__ = "fact_definitions"
    __table_args__ = (_S,)
    code: Mapped[str] = mapped_column(String(96), primary_key=True)
    entity_type: Mapped[str] = mapped_column(String(32), nullable=False)
    value_type: Mapped[str] = mapped_column(String(32), nullable=False)
    is_calculated: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    description: Mapped[str] = mapped_column(Text, default="", nullable=False)


class OperatorDefinition(Base, _TS):
    __tablename__ = "operator_definitions"
    __table_args__ = (_S,)
    code: Mapped[str] = mapped_column(String(48), primary_key=True)
    category: Mapped[str] = mapped_column(String(32), nullable=False)
    is_supported: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    description: Mapped[str] = mapped_column(Text, default="", nullable=False)


class OriginalRecord(Base, _TS):
    """Immutable snapshot of each imported raw JSON/JSONL record (when permitted)."""

    __tablename__ = "original_records"
    __table_args__ = (UniqueConstraint("artifact_id", "original_key"), _S)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    artifact_id: Mapped[str] = mapped_column(String(128), nullable=False, index=True)
    original_key: Mapped[str] = mapped_column(String(256), nullable=False)
    record_sha256: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    payload_json: Mapped[dict[str, Any] | None] = mapped_column(JSONB)
    is_restricted: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)


class Rule(Base, _TS):
    __tablename__ = "rules"
    __table_args__ = (
        CheckConstraint(
            "NOT (scoring_eligibility = TRUE AND expert_review_status <> 'APPROVED')",
            name="scoring_requires_approval",
        ),
        Index("ix_knowledge_rules_origin_group", "origin_group"),
        Index("ix_knowledge_rules_runtime_status", "runtime_status"),
        Index("ix_knowledge_rules_engineering_status", "engineering_status"),
        _S,
    )
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    rule_id: Mapped[str] = mapped_column(String(192), unique=True, nullable=False)
    original_rule_id: Mapped[str] = mapped_column(String(192), nullable=False, index=True)
    origin_group: Mapped[str] = mapped_column(String(64), nullable=False)
    book_code: Mapped[str | None] = mapped_column(String(64), index=True)
    source_id: Mapped[str | None] = mapped_column(String(128), index=True)
    current_version: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    rule_kind: Mapped[str] = mapped_column(String(48), default="CONDITIONAL", nullable=False)
    source_verification_status: Mapped[str] = mapped_column(
        String(48), default="UNVERIFIED", nullable=False
    )
    engineering_status: Mapped[str] = mapped_column(
        String(48), default="IMPORTED", nullable=False
    )
    runtime_status: Mapped[str] = mapped_column(String(48), default="INACTIVE", nullable=False)
    expert_review_status: Mapped[str] = mapped_column(
        String(32), default="PENDING", nullable=False
    )
    scoring_eligibility: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_executable: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    has_unsupported_predicate: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_reference_only: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_restricted: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    original_record_id: Mapped[int | None] = mapped_column(
        ForeignKey("knowledge.original_records.id")
    )
    superseded_by_rule_id: Mapped[str | None] = mapped_column(String(192))
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )


class RuleVersion(Base, _TS):
    """Immutable rule version holding the single authoritative canonical condition tree."""

    __tablename__ = "rule_versions"
    __table_args__ = (
        UniqueConstraint("rule_id", "version_no"),
        Index("ix_knowledge_rv_cond_gin", "condition_tree", postgresql_using="gin"),
        _S,
    )
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    rule_id: Mapped[int] = mapped_column(ForeignKey("knowledge.rules.id"), nullable=False)
    version_no: Mapped[int] = mapped_column(Integer, nullable=False)
    condition_schema_version: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    condition_tree: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict, nullable=False)
    summary_en: Mapped[str | None] = mapped_column(Text)
    summary_hi: Mapped[str | None] = mapped_column(Text)
    interpretation_en: Mapped[str | None] = mapped_column(Text)
    interpretation_hi: Mapped[str | None] = mapped_column(Text)
    ambiguities: Mapped[list[Any]] = mapped_column(JSONB, default=list, nullable=False)
    qualifies: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict, nullable=False)
    version_sha256: Mapped[str] = mapped_column(String(64), nullable=False)
    change_reason: Mapped[str] = mapped_column(String(256), default="initial_migration", nullable=False)


class RuleSource(Base, _TS):
    __tablename__ = "rule_sources"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    rule_id: Mapped[int] = mapped_column(ForeignKey("knowledge.rules.id"), nullable=False, index=True)
    book_id: Mapped[int | None] = mapped_column(ForeignKey("sources.books.id"))
    verse_id: Mapped[int | None] = mapped_column(ForeignKey("sources.verses.id"))
    passage_id: Mapped[int | None] = mapped_column(ForeignKey("sources.passages.id"))
    citation_text: Mapped[str | None] = mapped_column(Text)
    chapter_ref: Mapped[str | None] = mapped_column(String(96))
    verse_ref: Mapped[str | None] = mapped_column(String(64))
    page_ref: Mapped[str | None] = mapped_column(String(64))


class RuleScope(Base, _TS):
    __tablename__ = "rule_scopes"
    __table_args__ = (
        Index("ix_knowledge_scope_dasha", "dasha_system", "md_lord", "ad_lord", "pd_lord"),
        Index("ix_knowledge_scope_lagna", "lagna_rashi_id"),
        _S,
    )
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    rule_version_id: Mapped[int] = mapped_column(
        ForeignKey("knowledge.rule_versions.id"), nullable=False, index=True
    )
    lagna_rashi_id: Mapped[int | None] = mapped_column(Integer)
    dasha_system: Mapped[str | None] = mapped_column(String(32))
    md_lord: Mapped[str | None] = mapped_column(String(8))
    ad_lord: Mapped[str | None] = mapped_column(String(8))
    pd_lord: Mapped[str | None] = mapped_column(String(8))
    sukshma_lord: Mapped[str | None] = mapped_column(String(8))
    prana_lord: Mapped[str | None] = mapped_column(String(8))
    planets: Mapped[list[str]] = mapped_column(JSONB, default=list, nullable=False)
    houses: Mapped[list[int]] = mapped_column(JSONB, default=list, nullable=False)
    vargas: Mapped[list[str]] = mapped_column(JSONB, default=list, nullable=False)
    is_wildcard: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class RuleCategoryMember(Base):
    __tablename__ = "rule_category_members"
    __table_args__ = (_S,)
    rule_id: Mapped[int] = mapped_column(ForeignKey("knowledge.rules.id"), primary_key=True)
    category_code: Mapped[str] = mapped_column(
        ForeignKey("knowledge.rule_categories.code"), primary_key=True
    )


class RuleCondition(Base, _TS):
    """Normalized index projection of leaves from rule_versions.condition_tree (non-authoritative)."""

    __tablename__ = "rule_conditions"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    rule_version_id: Mapped[int] = mapped_column(
        ForeignKey("knowledge.rule_versions.id"), nullable=False, index=True
    )
    condition_key: Mapped[str] = mapped_column(String(96), nullable=False)
    parent_key: Mapped[str | None] = mapped_column(String(96))
    logic_op: Mapped[str | None] = mapped_column(String(16))  # ALL/ANY/NOT/LEAF
    predicate: Mapped[str | None] = mapped_column(String(96), index=True)
    operator: Mapped[str | None] = mapped_column(String(48), index=True)
    target_planet: Mapped[str | None] = mapped_column(String(24))
    reference_point: Mapped[str | None] = mapped_column(String(32))
    expected_value: Mapped[Any] = mapped_column(JSONB)
    is_supported: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    unsupported_reason: Mapped[str | None] = mapped_column(Text)


class RuleOutcome(Base, _TS):
    __tablename__ = "rule_outcomes"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    rule_version_id: Mapped[int] = mapped_column(
        ForeignKey("knowledge.rule_versions.id"), nullable=False, index=True
    )
    outcome_key: Mapped[str] = mapped_column(String(192), nullable=False)
    polarity: Mapped[str] = mapped_column(String(24), default="NEUTRAL", nullable=False)
    text_en: Mapped[str | None] = mapped_column(Text)
    text_hi: Mapped[str | None] = mapped_column(Text)
    domain_codes: Mapped[list[str]] = mapped_column(JSONB, default=list, nullable=False)
    event_codes: Mapped[list[str]] = mapped_column(JSONB, default=list, nullable=False)
    extra: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict, nullable=False)


class RuleException(Base, _TS):
    __tablename__ = "rule_exceptions"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    rule_version_id: Mapped[int] = mapped_column(
        ForeignKey("knowledge.rule_versions.id"), nullable=False, index=True
    )
    exception_key: Mapped[str] = mapped_column(String(128), nullable=False)
    condition_json: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict, nullable=False)
    description: Mapped[str | None] = mapped_column(Text)


class RuleCancellation(Base, _TS):
    __tablename__ = "rule_cancellations"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    rule_version_id: Mapped[int] = mapped_column(
        ForeignKey("knowledge.rule_versions.id"), nullable=False, index=True
    )
    cancellation_key: Mapped[str] = mapped_column(String(128), nullable=False)
    condition_json: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict, nullable=False)
    effect: Mapped[str] = mapped_column(String(64), default="SUPPRESS", nullable=False)
    description: Mapped[str | None] = mapped_column(Text)


class RuleDependency(Base, _TS):
    __tablename__ = "rule_dependencies"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    rule_id: Mapped[int] = mapped_column(ForeignKey("knowledge.rules.id"), nullable=False)
    depends_on_rule_id: Mapped[int] = mapped_column(ForeignKey("knowledge.rules.id"), nullable=False)
    dependency_type: Mapped[str] = mapped_column(String(48), nullable=False)


class RuleRelationship(Base, _TS):
    __tablename__ = "rule_relationships"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    from_rule_id: Mapped[int] = mapped_column(ForeignKey("knowledge.rules.id"), nullable=False)
    to_rule_id: Mapped[int] = mapped_column(ForeignKey("knowledge.rules.id"), nullable=False)
    relationship_type: Mapped[str] = mapped_column(String(48), nullable=False)
    notes: Mapped[str | None] = mapped_column(Text)


class RuleConflict(Base, _TS):
    __tablename__ = "rule_conflicts"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    rule_a_id: Mapped[int] = mapped_column(ForeignKey("knowledge.rules.id"), nullable=False)
    rule_b_id: Mapped[int] = mapped_column(ForeignKey("knowledge.rules.id"), nullable=False)
    conflict_type: Mapped[str] = mapped_column(String(48), nullable=False)
    resolution_notes: Mapped[str | None] = mapped_column(Text)


class RuleEquivalence(Base, _TS):
    __tablename__ = "rule_equivalences"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    rule_a_id: Mapped[int] = mapped_column(ForeignKey("knowledge.rules.id"), nullable=False)
    rule_b_id: Mapped[int] = mapped_column(ForeignKey("knowledge.rules.id"), nullable=False)
    equivalence_type: Mapped[str] = mapped_column(String(48), nullable=False)


class RuleDomain(Base):
    __tablename__ = "rule_domains"
    __table_args__ = (_S,)
    rule_id: Mapped[int] = mapped_column(ForeignKey("knowledge.rules.id"), primary_key=True)
    domain_code: Mapped[str] = mapped_column(String(64), primary_key=True)


class RuleEvent(Base):
    __tablename__ = "rule_events"
    __table_args__ = (_S,)
    rule_id: Mapped[int] = mapped_column(ForeignKey("knowledge.rules.id"), primary_key=True)
    event_code: Mapped[str] = mapped_column(String(64), primary_key=True)


class RuleRequiredFact(Base):
    __tablename__ = "rule_required_facts"
    __table_args__ = (_S,)
    rule_version_id: Mapped[int] = mapped_column(
        ForeignKey("knowledge.rule_versions.id"), primary_key=True
    )
    fact_code: Mapped[str] = mapped_column(String(96), primary_key=True)


class RuleTiming(Base, _TS):
    __tablename__ = "rule_timing"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    rule_version_id: Mapped[int] = mapped_column(
        ForeignKey("knowledge.rule_versions.id"), nullable=False, index=True
    )
    timing_type: Mapped[str] = mapped_column(String(48), nullable=False)
    subdivision: Mapped[str | None] = mapped_column(String(64))
    spec: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict, nullable=False)


class RuleTestCase(Base, _TS):
    __tablename__ = "rule_test_cases"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    rule_id: Mapped[int] = mapped_column(ForeignKey("knowledge.rules.id"), nullable=False)
    case_type: Mapped[str] = mapped_column(String(24), nullable=False)  # POSITIVE/NEGATIVE/MISSING
    input_facts: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict, nullable=False)
    expected_status: Mapped[str] = mapped_column(String(32), nullable=False)


class KnowledgeRelease(Base, _TS):
    __tablename__ = "knowledge_releases"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    release_code: Mapped[str] = mapped_column(String(96), unique=True, nullable=False)
    description: Mapped[str] = mapped_column(Text, default="", nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    manifest_sha256: Mapped[str] = mapped_column(String(64), default="", nullable=False)
    rule_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)


class ReleaseMember(Base):
    __tablename__ = "release_members"
    __table_args__ = (_S,)
    release_id: Mapped[int] = mapped_column(
        ForeignKey("knowledge.knowledge_releases.id"), primary_key=True
    )
    rule_version_id: Mapped[int] = mapped_column(
        ForeignKey("knowledge.rule_versions.id"), primary_key=True
    )
