"""Rule evaluation traceability tables (schema: evaluation)."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from parashar.persistence.database import Base

_S = {"schema": "evaluation"}
_VALID_STATUSES = "'MATCH','NO_MATCH','PARTIAL','UNKNOWN','NOT_APPLICABLE','UNSUPPORTED','INVALID','DISABLED'"


class _TS:
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


class EvaluationRun(Base, _TS):
    __tablename__ = "runs"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    run_uid: Mapped[str] = mapped_column(String(128), unique=True, nullable=False)
    release_id: Mapped[int | None] = mapped_column(ForeignKey("knowledge.knowledge_releases.id"))
    backend_mode: Mapped[str] = mapped_column(String(24), nullable=False)
    meta: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict, nullable=False)


class EvaluationSnapshot(Base, _TS):
    __tablename__ = "snapshots"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    run_id: Mapped[int] = mapped_column(ForeignKey("evaluation.runs.id"), nullable=False)
    chart_snapshot_id: Mapped[int | None] = mapped_column(ForeignKey("astrology.chart_snapshots.id"))
    eval_instant_utc: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class CandidateRule(Base, _TS):
    __tablename__ = "candidate_rules"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    run_id: Mapped[int] = mapped_column(ForeignKey("evaluation.runs.id"), nullable=False)
    rule_version_id: Mapped[int] = mapped_column(ForeignKey("knowledge.rule_versions.id"), nullable=False)
    reason: Mapped[str] = mapped_column(String(128), default="scope_match", nullable=False)


class RuleResult(Base, _TS):
    __tablename__ = "rule_results"
    __table_args__ = (
        CheckConstraint(f"status IN ({_VALID_STATUSES})", name="valid_eval_status"),
        _S,
    )
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    run_id: Mapped[int] = mapped_column(ForeignKey("evaluation.runs.id"), nullable=False)
    rule_version_id: Mapped[int] = mapped_column(ForeignKey("knowledge.rule_versions.id"), nullable=False)
    status: Mapped[str] = mapped_column(String(24), nullable=False)
    explanation: Mapped[str | None] = mapped_column(Text)


class ConditionResult(Base, _TS):
    __tablename__ = "condition_results"
    __table_args__ = (
        CheckConstraint(f"result_status IN ({_VALID_STATUSES})", name="valid_cond_status"),
        _S,
    )
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    rule_result_id: Mapped[int] = mapped_column(ForeignKey("evaluation.rule_results.id"), nullable=False)
    condition_key: Mapped[str] = mapped_column(String(96), nullable=False)
    expected_value: Mapped[Any] = mapped_column(JSONB)
    actual_value: Mapped[Any] = mapped_column(JSONB)
    reference_planet: Mapped[str | None] = mapped_column(String(24))
    reference_house: Mapped[int | None] = mapped_column(Integer)
    reference_varga: Mapped[str | None] = mapped_column(String(8))
    operator: Mapped[str | None] = mapped_column(String(48))
    result_status: Mapped[str] = mapped_column(String(24), nullable=False)
    missing_calculation: Mapped[str | None] = mapped_column(String(96))
    explanation: Mapped[str | None] = mapped_column(Text)


class MissingFact(Base, _TS):
    __tablename__ = "missing_facts"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    rule_result_id: Mapped[int] = mapped_column(ForeignKey("evaluation.rule_results.id"), nullable=False)
    fact_code: Mapped[str] = mapped_column(String(96), nullable=False)


class ActivatedOutcome(Base, _TS):
    __tablename__ = "activated_outcomes"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    rule_result_id: Mapped[int] = mapped_column(ForeignKey("evaluation.rule_results.id"), nullable=False)
    outcome_id: Mapped[int] = mapped_column(ForeignKey("knowledge.rule_outcomes.id"), nullable=False)


class SuppressedOutcome(Base, _TS):
    __tablename__ = "suppressed_outcomes"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    rule_result_id: Mapped[int] = mapped_column(ForeignKey("evaluation.rule_results.id"), nullable=False)
    outcome_id: Mapped[int] = mapped_column(ForeignKey("knowledge.rule_outcomes.id"), nullable=False)
    reason: Mapped[str] = mapped_column(Text, default="", nullable=False)


class CancellationResult(Base, _TS):
    __tablename__ = "cancellation_results"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    rule_result_id: Mapped[int] = mapped_column(ForeignKey("evaluation.rule_results.id"), nullable=False)
    cancellation_key: Mapped[str] = mapped_column(String(128), nullable=False)
    result_status: Mapped[str] = mapped_column(String(24), nullable=False)


class ConflictResult(Base, _TS):
    __tablename__ = "conflict_results"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    run_id: Mapped[int] = mapped_column(ForeignKey("evaluation.runs.id"), nullable=False)
    conflict_type: Mapped[str] = mapped_column(String(48), nullable=False)
    details: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict, nullable=False)


class EvidenceNode(Base, _TS):
    __tablename__ = "evidence_nodes"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    run_id: Mapped[int] = mapped_column(ForeignKey("evaluation.runs.id"), nullable=False)
    node_key: Mapped[str] = mapped_column(String(128), nullable=False)
    node_type: Mapped[str] = mapped_column(String(48), nullable=False)
    payload: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict, nullable=False)


class EvidenceEdge(Base, _TS):
    __tablename__ = "evidence_edges"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    from_node_id: Mapped[int] = mapped_column(ForeignKey("evaluation.evidence_nodes.id"), nullable=False)
    to_node_id: Mapped[int] = mapped_column(ForeignKey("evaluation.evidence_nodes.id"), nullable=False)
    edge_type: Mapped[str] = mapped_column(String(48), nullable=False)


class RuleContribution(Base, _TS):
    __tablename__ = "rule_contributions"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    rule_result_id: Mapped[int] = mapped_column(ForeignKey("evaluation.rule_results.id"), nullable=False)
    target_type: Mapped[str] = mapped_column(String(24), nullable=False)  # DOMAIN / EVENT
    target_code: Mapped[str] = mapped_column(String(64), nullable=False)
    polarity: Mapped[str] = mapped_column(String(24), nullable=False)
