"""Normalized reference master tables (schema: reference)."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from sqlalchemy import (
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from parashar.persistence.database import Base

_S = {"schema": "reference"}


class _TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


class Language(Base, _TimestampMixin):
    __tablename__ = "languages"
    __table_args__ = (_S,)
    code: Mapped[str] = mapped_column(String(16), primary_key=True)
    name_en: Mapped[str] = mapped_column(String(64), nullable=False)
    name_native: Mapped[str] = mapped_column(String(64), nullable=False)
    script: Mapped[str] = mapped_column(String(32), nullable=False)


class Graha(Base, _TimestampMixin):
    __tablename__ = "grahas"
    __table_args__ = (_S,)
    code: Mapped[str] = mapped_column(String(8), primary_key=True)
    sort_order: Mapped[int] = mapped_column(Integer, nullable=False, unique=True)
    name_en: Mapped[str] = mapped_column(String(32), nullable=False)
    name_hi: Mapped[str] = mapped_column(String(64), nullable=False)
    name_sa: Mapped[str] = mapped_column(String(64), nullable=False)
    natural_nature: Mapped[str] = mapped_column(String(24), nullable=False)
    is_luminar: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_node: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    vimshottari_years: Mapped[float | None] = mapped_column(Float)
    required_shadbala_rupas: Mapped[float | None] = mapped_column(Float)
    exaltation_rashi: Mapped[int | None] = mapped_column(Integer)
    debilitation_rashi: Mapped[int | None] = mapped_column(Integer)
    deep_exaltation_deg: Mapped[float | None] = mapped_column(Float)
    extra: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict, nullable=False)


class Rashi(Base, _TimestampMixin):
    __tablename__ = "rashis"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True)  # 1..12
    code: Mapped[str] = mapped_column(String(16), nullable=False, unique=True)
    name_en: Mapped[str] = mapped_column(String(32), nullable=False)
    name_hi: Mapped[str] = mapped_column(String(64), nullable=False)
    name_sa: Mapped[str] = mapped_column(String(64), nullable=False)
    lord_code: Mapped[str] = mapped_column(ForeignKey("reference.grahas.code"), nullable=False)
    modality: Mapped[str] = mapped_column(String(16), nullable=False)
    element: Mapped[str] = mapped_column(String(16), nullable=False)
    gender: Mapped[str] = mapped_column(String(16), nullable=False)
    start_deg: Mapped[float] = mapped_column(Float, nullable=False)


class Bhava(Base, _TimestampMixin):
    __tablename__ = "bhavas"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True)  # 1..12
    code: Mapped[str] = mapped_column(String(16), nullable=False, unique=True)
    name_en: Mapped[str] = mapped_column(String(64), nullable=False)
    name_hi: Mapped[str] = mapped_column(String(64), nullable=False)
    name_sa: Mapped[str] = mapped_column(String(64), nullable=False)
    primary_karaka_code: Mapped[str | None] = mapped_column(ForeignKey("reference.grahas.code"))
    significations: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict, nullable=False)


class Nakshatra(Base, _TimestampMixin):
    __tablename__ = "nakshatras"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True)  # 1..27
    name_en: Mapped[str] = mapped_column(String(48), nullable=False, unique=True)
    name_hi: Mapped[str] = mapped_column(String(64), nullable=False)
    name_sa: Mapped[str] = mapped_column(String(64), nullable=False)
    lord_code: Mapped[str] = mapped_column(ForeignKey("reference.grahas.code"), nullable=False)
    start_deg: Mapped[float] = mapped_column(Float, nullable=False)
    end_deg: Mapped[float] = mapped_column(Float, nullable=False)


class NakshatraPada(Base, _TimestampMixin):
    __tablename__ = "nakshatra_padas"
    __table_args__ = (UniqueConstraint("nakshatra_id", "pada_no"), _S)
    id: Mapped[int] = mapped_column(Integer, primary_key=True)  # 1..108
    nakshatra_id: Mapped[int] = mapped_column(ForeignKey("reference.nakshatras.id"), nullable=False)
    pada_no: Mapped[int] = mapped_column(Integer, nullable=False)
    navamsha_rashi_id: Mapped[int] = mapped_column(ForeignKey("reference.rashis.id"), nullable=False)
    start_deg: Mapped[float] = mapped_column(Float, nullable=False)
    end_deg: Mapped[float] = mapped_column(Float, nullable=False)


class Varga(Base, _TimestampMixin):
    __tablename__ = "vargas"
    __table_args__ = (_S,)
    code: Mapped[str] = mapped_column(String(8), primary_key=True)  # D1..D60
    division: Mapped[int] = mapped_column(Integer, nullable=False, unique=True)
    name_en: Mapped[str] = mapped_column(String(64), nullable=False)
    name_hi: Mapped[str] = mapped_column(String(64), nullable=False)
    name_sa: Mapped[str] = mapped_column(String(64), nullable=False)
    purpose: Mapped[str] = mapped_column(Text, default="", nullable=False)


class Karaka(Base, _TimestampMixin):
    __tablename__ = "karakas"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    karaka_type: Mapped[str] = mapped_column(String(32), nullable=False)  # naisargika/chara/bhava/uk
    entity_type: Mapped[str] = mapped_column(String(16), nullable=False)  # GRAHA / BHAVA
    entity_code: Mapped[str] = mapped_column(String(16), nullable=False)
    term_en: Mapped[str | None] = mapped_column(Text)
    term_hi: Mapped[str | None] = mapped_column(Text)
    term_sa: Mapped[str | None] = mapped_column(Text)
    source_code: Mapped[str] = mapped_column(String(64), default="UK", nullable=False)
    is_signification_only: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class Dignity(Base, _TimestampMixin):
    __tablename__ = "dignities"
    __table_args__ = (_S,)
    code: Mapped[str] = mapped_column(String(32), primary_key=True)
    rank: Mapped[int] = mapped_column(Integer, nullable=False)
    name_en: Mapped[str] = mapped_column(String(64), nullable=False)
    name_hi: Mapped[str] = mapped_column(String(64), nullable=False)
    name_sa: Mapped[str] = mapped_column(String(64), nullable=False)


class GrahaCategory(Base, _TimestampMixin):
    __tablename__ = "graha_categories"
    __table_args__ = (_S,)
    code: Mapped[str] = mapped_column(String(32), primary_key=True)
    name_en: Mapped[str] = mapped_column(String(64), nullable=False)
    members: Mapped[list[str]] = mapped_column(JSONB, default=list, nullable=False)


class BhavaCategory(Base, _TimestampMixin):
    __tablename__ = "bhava_categories"
    __table_args__ = (_S,)
    code: Mapped[str] = mapped_column(String(32), primary_key=True)
    name_en: Mapped[str] = mapped_column(String(64), nullable=False)
    name_hi: Mapped[str] = mapped_column(String(64), default="", nullable=False)


class BhavaCategoryMember(Base):
    __tablename__ = "bhava_category_members"
    __table_args__ = (_S,)
    category_code: Mapped[str] = mapped_column(
        ForeignKey("reference.bhava_categories.code"), primary_key=True
    )
    bhava_id: Mapped[int] = mapped_column(ForeignKey("reference.bhavas.id"), primary_key=True)


class NaturalRelationship(Base, _TimestampMixin):
    __tablename__ = "natural_relationships"
    __table_args__ = (_S,)
    graha_code: Mapped[str] = mapped_column(ForeignKey("reference.grahas.code"), primary_key=True)
    other_graha_code: Mapped[str] = mapped_column(
        ForeignKey("reference.grahas.code"), primary_key=True
    )
    relationship: Mapped[str] = mapped_column(String(16), nullable=False)  # FRIEND/NEUTRAL/ENEMY


class FunctionalLordship(Base, _TimestampMixin):
    __tablename__ = "functional_lordships"
    __table_args__ = (_S,)
    lagna_rashi_id: Mapped[int] = mapped_column(
        ForeignKey("reference.rashis.id"), primary_key=True
    )
    graha_code: Mapped[str] = mapped_column(ForeignKey("reference.grahas.code"), primary_key=True)
    owned_houses: Mapped[list[int]] = mapped_column(JSONB, nullable=False)
    functional_nature: Mapped[str] = mapped_column(String(32), nullable=False)
    is_yogakaraka: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_maraka: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)


class Avastha(Base, _TimestampMixin):
    __tablename__ = "avasthas"
    __table_args__ = (_S,)
    code: Mapped[str] = mapped_column(String(48), primary_key=True)
    avastha_system: Mapped[str] = mapped_column(String(32), nullable=False)
    name_en: Mapped[str] = mapped_column(String(64), nullable=False)
    name_hi: Mapped[str] = mapped_column(String(64), nullable=False)
    name_sa: Mapped[str] = mapped_column(String(64), nullable=False)
    effect_summary: Mapped[str] = mapped_column(Text, default="", nullable=False)


class BalaType(Base, _TimestampMixin):
    __tablename__ = "bala_types"
    __table_args__ = (_S,)
    code: Mapped[str] = mapped_column(String(32), primary_key=True)
    group_name: Mapped[str] = mapped_column(String(32), nullable=False)
    name_en: Mapped[str] = mapped_column(String(64), nullable=False)
    name_hi: Mapped[str] = mapped_column(String(64), nullable=False)


class DashaSystem(Base, _TimestampMixin):
    __tablename__ = "dasha_systems"
    __table_args__ = (_S,)
    code: Mapped[str] = mapped_column(String(32), primary_key=True)
    name_en: Mapped[str] = mapped_column(String(64), nullable=False)
    name_hi: Mapped[str] = mapped_column(String(64), nullable=False)
    total_years: Mapped[float | None] = mapped_column(Float)
    is_active_default: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)


class DashaLevel(Base, _TimestampMixin):
    __tablename__ = "dasha_levels"
    __table_args__ = (_S,)
    code: Mapped[str] = mapped_column(String(24), primary_key=True)
    depth: Mapped[int] = mapped_column(Integer, nullable=False, unique=True)
    name_en: Mapped[str] = mapped_column(String(48), nullable=False)
    name_hi: Mapped[str] = mapped_column(String(48), nullable=False)
    name_sa: Mapped[str] = mapped_column(String(48), nullable=False)


class YogaType(Base, _TimestampMixin):
    __tablename__ = "yoga_types"
    __table_args__ = (_S,)
    code: Mapped[str] = mapped_column(String(48), primary_key=True)
    name_en: Mapped[str] = mapped_column(String(96), nullable=False)
    name_hi: Mapped[str] = mapped_column(String(96), default="", nullable=False)
    polarity: Mapped[str] = mapped_column(String(24), default="MIXED", nullable=False)


class AspectType(Base, _TimestampMixin):
    __tablename__ = "aspect_types"
    __table_args__ = (_S,)
    code: Mapped[str] = mapped_column(String(32), primary_key=True)
    name_en: Mapped[str] = mapped_column(String(64), nullable=False)
    offsets: Mapped[list[int]] = mapped_column(JSONB, default=list, nullable=False)
    strength_fraction: Mapped[float] = mapped_column(Float, default=1.0, nullable=False)


class LifeDomain(Base, _TimestampMixin):
    __tablename__ = "life_domains"
    __table_args__ = (_S,)
    code: Mapped[str] = mapped_column(String(48), primary_key=True)
    name_en: Mapped[str] = mapped_column(String(96), nullable=False)
    name_hi: Mapped[str] = mapped_column(String(96), nullable=False)
    primary_houses: Mapped[list[int]] = mapped_column(JSONB, default=list, nullable=False)


class EventType(Base, _TimestampMixin):
    __tablename__ = "event_types"
    __table_args__ = (_S,)
    code: Mapped[str] = mapped_column(String(64), primary_key=True)
    domain_code: Mapped[str | None] = mapped_column(ForeignKey("reference.life_domains.code"))
    name_en: Mapped[str] = mapped_column(String(96), nullable=False)
    name_hi: Mapped[str] = mapped_column(String(96), nullable=False)
    polarity: Mapped[str] = mapped_column(String(24), default="MIXED", nullable=False)


class ConditionType(Base, _TimestampMixin):
    __tablename__ = "condition_types"
    __table_args__ = (_S,)
    code: Mapped[str] = mapped_column(String(64), primary_key=True)
    name_en: Mapped[str] = mapped_column(String(96), nullable=False)
    is_supported: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    notes: Mapped[str] = mapped_column(Text, default="", nullable=False)


class ComparisonOperator(Base, _TimestampMixin):
    __tablename__ = "comparison_operators"
    __table_args__ = (_S,)
    code: Mapped[str] = mapped_column(String(48), primary_key=True)
    name_en: Mapped[str] = mapped_column(String(64), nullable=False)
    category: Mapped[str] = mapped_column(String(32), nullable=False)
    is_supported: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class DictionaryEntry(Base, _TimestampMixin):
    __tablename__ = "dictionary_entries"
    __table_args__ = (UniqueConstraint("namespace", "term_key", "lang_code"), _S)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    namespace: Mapped[str] = mapped_column(String(64), nullable=False)
    term_key: Mapped[str] = mapped_column(String(128), nullable=False)
    lang_code: Mapped[str] = mapped_column(ForeignKey("reference.languages.code"), nullable=False)
    term_value: Mapped[str] = mapped_column(Text, nullable=False)
    extra: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict, nullable=False)
