"""Empirical validation & benchmark tables (schema: validation)."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String, Text, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from parashar.persistence.database import Base

_S = {"schema": "validation"}


class _TS:
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


class HistoricalSubject(Base, _TS):
    __tablename__ = "historical_subjects"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    subject_code: Mapped[str] = mapped_column(String(96), unique=True, nullable=False)
    rodden_rating: Mapped[str | None] = mapped_column(String(16))
    is_restricted: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    meta: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict, nullable=False)


class ActualLifeEvent(Base, _TS):
    __tablename__ = "actual_life_events"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    subject_id: Mapped[int] = mapped_column(
        ForeignKey("validation.historical_subjects.id"), nullable=False
    )
    event_code: Mapped[str] = mapped_column(String(64), nullable=False)
    event_date_iso: Mapped[str | None] = mapped_column(String(32))
    verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)


class EventEvidence(Base, _TS):
    __tablename__ = "event_evidence"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    event_id: Mapped[int] = mapped_column(
        ForeignKey("validation.actual_life_events.id"), nullable=False
    )
    source_note: Mapped[str] = mapped_column(Text, nullable=False)


class BenchmarkDataset(Base, _TS):
    __tablename__ = "benchmark_datasets"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    dataset_code: Mapped[str] = mapped_column(String(96), unique=True, nullable=False)
    description: Mapped[str] = mapped_column(Text, default="", nullable=False)


class BenchmarkVersion(Base, _TS):
    __tablename__ = "benchmark_versions"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    dataset_id: Mapped[int] = mapped_column(
        ForeignKey("validation.benchmark_datasets.id"), nullable=False
    )
    version_tag: Mapped[str] = mapped_column(String(64), nullable=False)
    manifest_sha256: Mapped[str] = mapped_column(String(64), default="", nullable=False)


class DatasetPartition(Base, _TS):
    __tablename__ = "dataset_partitions"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    version_id: Mapped[int] = mapped_column(
        ForeignKey("validation.benchmark_versions.id"), nullable=False
    )
    partition_name: Mapped[str] = mapped_column(String(32), nullable=False)  # TRAIN/HOLDOUT
    subject_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)


class PredictedEvent(Base, _TS):
    __tablename__ = "predicted_events"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    version_id: Mapped[int] = mapped_column(
        ForeignKey("validation.benchmark_versions.id"), nullable=False
    )
    subject_id: Mapped[int] = mapped_column(
        ForeignKey("validation.historical_subjects.id"), nullable=False
    )
    event_code: Mapped[str] = mapped_column(String(64), nullable=False)
    predicted_status: Mapped[str] = mapped_column(String(48), nullable=False)


class EventComparison(Base, _TS):
    __tablename__ = "event_comparisons"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    predicted_event_id: Mapped[int] = mapped_column(
        ForeignKey("validation.predicted_events.id"), nullable=False
    )
    actual_event_id: Mapped[int | None] = mapped_column(
        ForeignKey("validation.actual_life_events.id")
    )
    outcome_label: Mapped[str] = mapped_column(String(32), nullable=False)


class AccuracyMetric(Base, _TS):
    __tablename__ = "accuracy_metrics"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    version_id: Mapped[int] = mapped_column(
        ForeignKey("validation.benchmark_versions.id"), nullable=False
    )
    metric_name: Mapped[str] = mapped_column(String(64), nullable=False)
    metric_value: Mapped[float | None] = mapped_column(Float)
    status: Mapped[str] = mapped_column(String(32), default="NOT_MEASURED", nullable=False)


class BaselineMetric(Base, _TS):
    __tablename__ = "baseline_metrics"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    version_id: Mapped[int] = mapped_column(
        ForeignKey("validation.benchmark_versions.id"), nullable=False
    )
    metric_name: Mapped[str] = mapped_column(String(64), nullable=False)
    metric_value: Mapped[float | None] = mapped_column(Float)


class RuleAblation(Base, _TS):
    __tablename__ = "rule_ablation"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    rule_id: Mapped[int | None] = mapped_column(ForeignKey("knowledge.rules.id"))
    run_label: Mapped[str] = mapped_column(String(96), nullable=False)
    delta_summary: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict, nullable=False)
