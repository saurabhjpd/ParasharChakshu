"""Prediction & narrative template tables (schema: prediction)."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, Text, UniqueConstraint, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from parashar.persistence.database import Base

_S = {"schema": "prediction"}


class _TS:
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


class PredictionRun(Base, _TS):
    __tablename__ = "runs"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    run_uid: Mapped[str] = mapped_column(String(128), unique=True, nullable=False)
    evaluation_run_id: Mapped[int | None] = mapped_column(ForeignKey("evaluation.runs.id"))
    backend_mode: Mapped[str] = mapped_column(String(24), nullable=False)
    meta: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict, nullable=False)


class DomainJudgement(Base, _TS):
    __tablename__ = "domain_judgements"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    run_id: Mapped[int] = mapped_column(ForeignKey("prediction.runs.id"), nullable=False)
    domain_code: Mapped[str] = mapped_column(String(64), nullable=False)
    status: Mapped[str] = mapped_column(String(48), nullable=False)
    confidence: Mapped[float | None] = mapped_column(Float)
    details: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict, nullable=False)


class EventJudgement(Base, _TS):
    __tablename__ = "event_judgements"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    run_id: Mapped[int] = mapped_column(ForeignKey("prediction.runs.id"), nullable=False)
    event_code: Mapped[str] = mapped_column(String(64), nullable=False)
    status: Mapped[str] = mapped_column(String(48), nullable=False)
    details: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict, nullable=False)


class EventWindow(Base, _TS):
    __tablename__ = "event_windows"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    event_judgement_id: Mapped[int] = mapped_column(
        ForeignKey("prediction.event_judgements.id"), nullable=False
    )
    start_utc: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    end_utc: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class NatalPromise(Base, _TS):
    __tablename__ = "natal_promises"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    run_id: Mapped[int] = mapped_column(ForeignKey("prediction.runs.id"), nullable=False)
    target_code: Mapped[str] = mapped_column(String(64), nullable=False)
    promise_state: Mapped[str] = mapped_column(String(48), nullable=False)


class PlanetaryCapacity(Base, _TS):
    __tablename__ = "planetary_capacity"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    run_id: Mapped[int] = mapped_column(ForeignKey("prediction.runs.id"), nullable=False)
    graha_code: Mapped[str] = mapped_column(String(8), nullable=False)
    capacity_score: Mapped[float | None] = mapped_column(Float)
    factors: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict, nullable=False)


class DashaActivation(Base, _TS):
    __tablename__ = "dasha_activations"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    run_id: Mapped[int] = mapped_column(ForeignKey("prediction.runs.id"), nullable=False)
    level_code: Mapped[str] = mapped_column(String(24), nullable=False)
    lord_code: Mapped[str] = mapped_column(String(8), nullable=False)
    details: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict, nullable=False)


class TransitConfirmation(Base, _TS):
    __tablename__ = "transit_confirmations"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    run_id: Mapped[int] = mapped_column(ForeignKey("prediction.runs.id"), nullable=False)
    event_code: Mapped[str] = mapped_column(String(64), nullable=False)
    status: Mapped[str] = mapped_column(String(32), nullable=False)


class ConflictResolution(Base, _TS):
    __tablename__ = "conflict_resolution"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    run_id: Mapped[int] = mapped_column(ForeignKey("prediction.runs.id"), nullable=False)
    target_code: Mapped[str] = mapped_column(String(64), nullable=False)
    outcome: Mapped[str] = mapped_column(String(48), nullable=False)


class FinalDecision(Base, _TS):
    __tablename__ = "final_decisions"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    run_id: Mapped[int] = mapped_column(ForeignKey("prediction.runs.id"), nullable=False)
    decision_type: Mapped[str] = mapped_column(String(48), nullable=False)
    payload: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict, nullable=False)


class NarrativeTemplate(Base, _TS):
    __tablename__ = "narrative_templates"
    __table_args__ = (UniqueConstraint("namespace", "template_key", "lang_code"), _S)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    namespace: Mapped[str] = mapped_column(String(64), nullable=False)
    template_key: Mapped[str] = mapped_column(String(128), nullable=False)
    lang_code: Mapped[str] = mapped_column(String(16), nullable=False)
    template_text: Mapped[str] = mapped_column(Text, nullable=False)
    extra: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict, nullable=False)


class LocalizedPrediction(Base, _TS):
    __tablename__ = "localized_predictions"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    run_id: Mapped[int] = mapped_column(ForeignKey("prediction.runs.id"), nullable=False)
    lang_code: Mapped[str] = mapped_column(String(16), nullable=False)
    section_key: Mapped[str] = mapped_column(String(64), nullable=False)
    rendered_text: Mapped[str] = mapped_column(Text, nullable=False)


class GeneratedReport(Base, _TS):
    __tablename__ = "generated_reports"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    run_id: Mapped[int] = mapped_column(ForeignKey("prediction.runs.id"), nullable=False)
    format: Mapped[str] = mapped_column(String(24), nullable=False)
    sha256: Mapped[str] = mapped_column(String(64), nullable=False)
