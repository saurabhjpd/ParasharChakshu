"""Astronomical chart storage tables (schema: astrology)."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from parashar.persistence.database import Base

_S = {"schema": "astrology"}


class _TS:
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


class Subject(Base, _TS):
    __tablename__ = "subjects"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    subject_uid: Mapped[str] = mapped_column(String(128), unique=True, nullable=False)
    is_synthetic: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    label: Mapped[str] = mapped_column(String(128), nullable=False)


class BirthDetail(Base, _TS):
    __tablename__ = "birth_details"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    subject_id: Mapped[int] = mapped_column(ForeignKey("astrology.subjects.id"), nullable=False)
    birth_utc: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    timezone_name: Mapped[str] = mapped_column(String(64), nullable=False)
    latitude: Mapped[float] = mapped_column(Float, nullable=False)
    longitude: Mapped[float] = mapped_column(Float, nullable=False)
    gender: Mapped[str | None] = mapped_column(String(16))


class CalculationProfile(Base, _TS):
    __tablename__ = "calculation_profiles"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    profile_code: Mapped[str] = mapped_column(String(96), unique=True, nullable=False)
    ayanamsha: Mapped[str] = mapped_column(String(48), nullable=False)
    node_mode: Mapped[str] = mapped_column(String(24), nullable=False)
    ephemeris_version: Mapped[str] = mapped_column(String(64), nullable=False)
    algorithm_version: Mapped[str] = mapped_column(String(64), nullable=False)


class ChartSnapshot(Base, _TS):
    __tablename__ = "chart_snapshots"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    snapshot_uid: Mapped[str] = mapped_column(String(128), unique=True, nullable=False)
    subject_id: Mapped[int] = mapped_column(ForeignKey("astrology.subjects.id"), nullable=False)
    profile_id: Mapped[int] = mapped_column(
        ForeignKey("astrology.calculation_profiles.id"), nullable=False
    )
    lagna_deg: Mapped[float] = mapped_column(Float, nullable=False)
    lagna_rashi_id: Mapped[int] = mapped_column(Integer, nullable=False)
    payload: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict, nullable=False)


class PlanetPosition(Base, _TS):
    __tablename__ = "planet_positions"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    snapshot_id: Mapped[int] = mapped_column(ForeignKey("astrology.chart_snapshots.id"), nullable=False)
    graha_code: Mapped[str] = mapped_column(String(8), nullable=False)
    sidereal_lon: Mapped[float] = mapped_column(Float, nullable=False)
    rashi_id: Mapped[int] = mapped_column(Integer, nullable=False)
    house_no: Mapped[int] = mapped_column(Integer, nullable=False)
    is_retrograde: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_combust: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)


class HousePosition(Base, _TS):
    __tablename__ = "house_positions"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    snapshot_id: Mapped[int] = mapped_column(ForeignKey("astrology.chart_snapshots.id"), nullable=False)
    house_no: Mapped[int] = mapped_column(Integer, nullable=False)
    rashi_id: Mapped[int] = mapped_column(Integer, nullable=False)
    cusp_deg: Mapped[float | None] = mapped_column(Float)


class HouseLordship(Base, _TS):
    __tablename__ = "house_lordships"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    snapshot_id: Mapped[int] = mapped_column(ForeignKey("astrology.chart_snapshots.id"), nullable=False)
    house_no: Mapped[int] = mapped_column(Integer, nullable=False)
    lord_code: Mapped[str] = mapped_column(String(8), nullable=False)
    placed_house: Mapped[int] = mapped_column(Integer, nullable=False)


class PlanetaryRelationship(Base, _TS):
    __tablename__ = "planetary_relationships"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    snapshot_id: Mapped[int] = mapped_column(ForeignKey("astrology.chart_snapshots.id"), nullable=False)
    graha_code: Mapped[str] = mapped_column(String(8), nullable=False)
    other_graha_code: Mapped[str] = mapped_column(String(8), nullable=False)
    panchadha_rel: Mapped[str] = mapped_column(String(24), nullable=False)


class PlanetaryAspect(Base, _TS):
    __tablename__ = "planetary_aspects"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    snapshot_id: Mapped[int] = mapped_column(ForeignKey("astrology.chart_snapshots.id"), nullable=False)
    from_graha: Mapped[str] = mapped_column(String(8), nullable=False)
    target_type: Mapped[str] = mapped_column(String(16), nullable=False)
    target_code: Mapped[str] = mapped_column(String(16), nullable=False)
    strength: Mapped[float] = mapped_column(Float, nullable=False)


class DivisionalPosition(Base, _TS):
    __tablename__ = "divisional_positions"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    snapshot_id: Mapped[int] = mapped_column(ForeignKey("astrology.chart_snapshots.id"), nullable=False)
    varga_code: Mapped[str] = mapped_column(String(8), nullable=False)
    graha_code: Mapped[str] = mapped_column(String(8), nullable=False)
    rashi_id: Mapped[int] = mapped_column(Integer, nullable=False)


class Shadbala(Base, _TS):
    __tablename__ = "shadbala"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    snapshot_id: Mapped[int] = mapped_column(ForeignKey("astrology.chart_snapshots.id"), nullable=False)
    graha_code: Mapped[str] = mapped_column(String(8), nullable=False)
    total_rupas: Mapped[float] = mapped_column(Float, nullable=False)
    components: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict, nullable=False)


class Bhavabala(Base, _TS):
    __tablename__ = "bhavabala"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    snapshot_id: Mapped[int] = mapped_column(ForeignKey("astrology.chart_snapshots.id"), nullable=False)
    house_no: Mapped[int] = mapped_column(Integer, nullable=False)
    total_rupas: Mapped[float] = mapped_column(Float, nullable=False)
    components: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict, nullable=False)


class ChartAvastha(Base, _TS):
    __tablename__ = "avasthas"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    snapshot_id: Mapped[int] = mapped_column(ForeignKey("astrology.chart_snapshots.id"), nullable=False)
    graha_code: Mapped[str] = mapped_column(String(8), nullable=False)
    avastha_system: Mapped[str] = mapped_column(String(32), nullable=False)
    avastha_code: Mapped[str] = mapped_column(String(48), nullable=False)


class ChartYoga(Base, _TS):
    __tablename__ = "yogas"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    snapshot_id: Mapped[int] = mapped_column(ForeignKey("astrology.chart_snapshots.id"), nullable=False)
    yoga_code: Mapped[str] = mapped_column(String(64), nullable=False)
    is_cancelled: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    details: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict, nullable=False)


class Ashtakavarga(Base, _TS):
    __tablename__ = "ashtakavarga"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    snapshot_id: Mapped[int] = mapped_column(ForeignKey("astrology.chart_snapshots.id"), nullable=False)
    table_type: Mapped[str] = mapped_column(String(16), nullable=False)  # SAV / BAV
    graha_code: Mapped[str | None] = mapped_column(String(8))
    bindus: Mapped[list[int]] = mapped_column(JSONB, nullable=False)


class DashaPeriod(Base, _TS):
    __tablename__ = "dasha_periods"
    __table_args__ = (
        CheckConstraint("end_utc > start_utc", name="dasha_interval_valid"),
        _S,
    )
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    snapshot_id: Mapped[int] = mapped_column(ForeignKey("astrology.chart_snapshots.id"), nullable=False)
    parent_period_id: Mapped[int | None] = mapped_column(ForeignKey("astrology.dasha_periods.id"))
    dasha_system: Mapped[str] = mapped_column(String(32), default="VIMSHOTTARI", nullable=False)
    level_code: Mapped[str] = mapped_column(String(24), nullable=False)
    lord_code: Mapped[str] = mapped_column(String(8), nullable=False)
    start_utc: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    end_utc: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class TransitSnapshot(Base, _TS):
    __tablename__ = "transit_snapshots"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    snapshot_id: Mapped[int] = mapped_column(ForeignKey("astrology.chart_snapshots.id"), nullable=False)
    instant_utc: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    positions: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict, nullable=False)


class ChartFact(Base, _TS):
    __tablename__ = "chart_facts"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    snapshot_id: Mapped[int] = mapped_column(ForeignKey("astrology.chart_snapshots.id"), nullable=False)
    fact_code: Mapped[str] = mapped_column(String(96), nullable=False)
    fact_value: Mapped[Any] = mapped_column(JSONB)
    notes: Mapped[str | None] = mapped_column(Text)
