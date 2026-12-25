"""Classical source preservation tables (schema: sources)."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from sqlalchemy import (
    Boolean,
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

_S = {"schema": "sources"}


class _TS:
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


class Author(Base, _TS):
    __tablename__ = "authors"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    name_en: Mapped[str] = mapped_column(String(128), nullable=False)
    name_sa: Mapped[str | None] = mapped_column(String(128))
    era: Mapped[str | None] = mapped_column(String(64))


class Book(Base, _TS):
    __tablename__ = "books"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    title_en: Mapped[str] = mapped_column(String(256), nullable=False)
    title_hi: Mapped[str | None] = mapped_column(String(256))
    title_sa: Mapped[str | None] = mapped_column(String(256))
    author_id: Mapped[int | None] = mapped_column(ForeignKey("sources.authors.id"))
    tradition: Mapped[str] = mapped_column(String(64), default="Parashari", nullable=False)
    declared_chapters: Mapped[int | None] = mapped_column(Integer)
    access_class: Mapped[str] = mapped_column(String(32), default="PUBLIC_METADATA", nullable=False)
    extra: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict, nullable=False)


class Edition(Base, _TS):
    __tablename__ = "editions"
    __table_args__ = (UniqueConstraint("book_id", "edition_code"), _S)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    book_id: Mapped[int] = mapped_column(ForeignKey("sources.books.id"), nullable=False)
    edition_code: Mapped[str] = mapped_column(String(128), nullable=False)
    label: Mapped[str] = mapped_column(String(256), nullable=False)
    editor_or_translator: Mapped[str | None] = mapped_column(String(256))
    publisher: Mapped[str | None] = mapped_column(String(256))
    year: Mapped[int | None] = mapped_column(Integer)
    isbn: Mapped[str | None] = mapped_column(String(64))
    language: Mapped[str] = mapped_column(String(16), default="sa", nullable=False)
    license: Mapped[str] = mapped_column(String(128), default="UNSPECIFIED", nullable=False)
    is_restricted: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)


class Chapter(Base, _TS):
    __tablename__ = "chapters"
    __table_args__ = (UniqueConstraint("book_id", "chapter_code"), _S)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    book_id: Mapped[int] = mapped_column(ForeignKey("sources.books.id"), nullable=False)
    chapter_code: Mapped[str] = mapped_column(String(64), nullable=False)
    chapter_no: Mapped[int | None] = mapped_column(Integer)
    title_en: Mapped[str | None] = mapped_column(String(256))
    title_hi: Mapped[str | None] = mapped_column(String(256))
    title_sa: Mapped[str | None] = mapped_column(String(256))
    section_group: Mapped[str | None] = mapped_column(String(128))


class SourceDocument(Base, _TS):
    __tablename__ = "source_documents"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    artifact_id: Mapped[str] = mapped_column(String(128), unique=True, nullable=False)
    book_id: Mapped[int | None] = mapped_column(ForeignKey("sources.books.id"))
    edition_id: Mapped[int | None] = mapped_column(ForeignKey("sources.editions.id"))
    relative_path: Mapped[str] = mapped_column(Text, nullable=False)
    file_format: Mapped[str] = mapped_column(String(32), nullable=False)
    file_size_bytes: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    sha256: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    encoding: Mapped[str | None] = mapped_column(String(32))
    record_count: Mapped[int | None] = mapped_column(Integer)
    authority_class: Mapped[str] = mapped_column(String(48), nullable=False)
    privacy_class: Mapped[str] = mapped_column(String(32), default="PUBLIC", nullable=False)
    extra: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict, nullable=False)


class SourcePage(Base, _TS):
    __tablename__ = "source_pages"
    __table_args__ = (UniqueConstraint("document_id", "pdf_page"), _S)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    document_id: Mapped[int] = mapped_column(ForeignKey("sources.source_documents.id"), nullable=False)
    pdf_page: Mapped[int] = mapped_column(Integer, nullable=False)
    printed_page: Mapped[int | None] = mapped_column(Integer)
    ocr_confidence: Mapped[int | None] = mapped_column(Integer)
    ocr_status: Mapped[str] = mapped_column(String(32), default="UNVERIFIED", nullable=False)
    flags: Mapped[list[str]] = mapped_column(JSONB, default=list, nullable=False)


class Passage(Base, _TS):
    __tablename__ = "passages"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    passage_uid: Mapped[str] = mapped_column(String(128), unique=True, nullable=False)
    book_id: Mapped[int] = mapped_column(ForeignKey("sources.books.id"), nullable=False)
    chapter_id: Mapped[int | None] = mapped_column(ForeignKey("sources.chapters.id"))
    source_document_id: Mapped[int | None] = mapped_column(ForeignKey("sources.source_documents.id"))
    period_group: Mapped[str | None] = mapped_column(String(64))
    md_lord: Mapped[str | None] = mapped_column(String(8))
    ad_lord: Mapped[str | None] = mapped_column(String(8))
    pd_lord: Mapped[str | None] = mapped_column(String(8))
    verse_start: Mapped[str | None] = mapped_column(String(32))
    verse_end: Mapped[str | None] = mapped_column(String(32))
    page_ref: Mapped[str | None] = mapped_column(String(64))
    extraction_status: Mapped[str] = mapped_column(String(48), default="EXTRACTED", nullable=False)
    excerpt_text: Mapped[str | None] = mapped_column(Text)
    extra: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict, nullable=False)


class Verse(Base, _TS):
    """Stores verses across editions/sections without global uniqueness on book+chapter+verse."""

    __tablename__ = "verses"
    __table_args__ = (
        Index("ix_sources_verses_book_chapter", "book_id", "chapter_label"),
        Index("ix_sources_verses_confidence", "confidence"),
        _S,
    )
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    verse_uid: Mapped[str] = mapped_column(String(160), unique=True, nullable=False)
    book_id: Mapped[int] = mapped_column(ForeignKey("sources.books.id"), nullable=False)
    edition_id: Mapped[int | None] = mapped_column(ForeignKey("sources.editions.id"))
    chapter_id: Mapped[int | None] = mapped_column(ForeignKey("sources.chapters.id"))
    source_document_id: Mapped[int | None] = mapped_column(ForeignKey("sources.source_documents.id"))
    chapter_label: Mapped[str] = mapped_column(String(96), nullable=False)
    section_label: Mapped[str | None] = mapped_column(String(96))
    verse_start: Mapped[str | None] = mapped_column(String(32))
    verse_end: Mapped[str | None] = mapped_column(String(32))
    pdf_page: Mapped[int | None] = mapped_column(Integer)
    printed_page: Mapped[int | None] = mapped_column(Integer)
    disposition: Mapped[str] = mapped_column(String(48), default="PREDICTIVE_RULE", nullable=False)
    language: Mapped[str] = mapped_column(String(16), default="sa", nullable=False)
    sanskrit_text: Mapped[str | None] = mapped_column(Text)
    commentary_text: Mapped[str | None] = mapped_column(Text)
    confidence: Mapped[str] = mapped_column(String(16), default="MEDIUM", nullable=False)
    ocr_status: Mapped[str] = mapped_column(String(32), default="VERIFIED_SCAN", nullable=False)
    unclear_spans: Mapped[list[str]] = mapped_column(JSONB, default=list, nullable=False)
    record_sha256: Mapped[str] = mapped_column(String(64), nullable=False)
    access_class: Mapped[str] = mapped_column(String(32), default="PUBLIC_CLASSICAL", nullable=False)
    review_status: Mapped[str] = mapped_column(String(32), default="PENDING", nullable=False)
    extra: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict, nullable=False)


class VerseSegment(Base, _TS):
    __tablename__ = "verse_segments"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    verse_id: Mapped[int] = mapped_column(ForeignKey("sources.verses.id"), nullable=False)
    segment_no: Mapped[int] = mapped_column(Integer, nullable=False)
    segment_text: Mapped[str] = mapped_column(Text, nullable=False)
    role: Mapped[str] = mapped_column(String(32), default="PADA", nullable=False)


class Transcription(Base, _TS):
    __tablename__ = "transcriptions"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    verse_id: Mapped[int] = mapped_column(ForeignKey("sources.verses.id"), nullable=False)
    source_document_id: Mapped[int | None] = mapped_column(ForeignKey("sources.source_documents.id"))
    method: Mapped[str] = mapped_column(String(48), nullable=False)  # VISUAL_SCAN / WIKISOURCE / OCR
    confidence: Mapped[str] = mapped_column(String(16), nullable=False)
    text_sa: Mapped[str] = mapped_column(Text, nullable=False)
    notes: Mapped[str | None] = mapped_column(Text)


class Translation(Base, _TS):
    __tablename__ = "translations"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    verse_id: Mapped[int] = mapped_column(ForeignKey("sources.verses.id"), nullable=False)
    lang_code: Mapped[str] = mapped_column(String(16), nullable=False)
    translated_text: Mapped[str] = mapped_column(Text, nullable=False)
    license: Mapped[str] = mapped_column(String(128), nullable=False)
    is_restricted: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class Interpretation(Base, _TS):
    __tablename__ = "interpretations"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    verse_id: Mapped[int | None] = mapped_column(ForeignKey("sources.verses.id"))
    passage_id: Mapped[int | None] = mapped_column(ForeignKey("sources.passages.id"))
    lang_code: Mapped[str] = mapped_column(String(16), nullable=False)
    interpretation_text: Mapped[str] = mapped_column(Text, nullable=False)
    author_label: Mapped[str | None] = mapped_column(String(128))
    review_status: Mapped[str] = mapped_column(String(32), default="UNVERIFIED", nullable=False)


class SourceVariant(Base, _TS):
    __tablename__ = "source_variants"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    primary_verse_id: Mapped[int] = mapped_column(ForeignKey("sources.verses.id"), nullable=False)
    variant_verse_id: Mapped[int] = mapped_column(ForeignKey("sources.verses.id"), nullable=False)
    variant_type: Mapped[str] = mapped_column(String(48), nullable=False)
    notes: Mapped[str | None] = mapped_column(Text)


class Ambiguity(Base, _TS):
    __tablename__ = "ambiguities"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    verse_id: Mapped[int | None] = mapped_column(ForeignKey("sources.verses.id"))
    passage_id: Mapped[int | None] = mapped_column(ForeignKey("sources.passages.id"))
    ambiguity_type: Mapped[str] = mapped_column(String(48), nullable=False)
    span_text: Mapped[str] = mapped_column(Text, nullable=False)
    resolution_status: Mapped[str] = mapped_column(String(32), default="OPEN", nullable=False)
    notes: Mapped[str | None] = mapped_column(Text)


class SourceLocator(Base, _TS):
    __tablename__ = "source_locators"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    source_document_id: Mapped[int] = mapped_column(
        ForeignKey("sources.source_documents.id"), nullable=False
    )
    locator_type: Mapped[str] = mapped_column(String(32), nullable=False)
    locator_value: Mapped[str] = mapped_column(Text, nullable=False)


class SourceRights(Base, _TS):
    __tablename__ = "source_rights"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    edition_id: Mapped[int | None] = mapped_column(ForeignKey("sources.editions.id"))
    source_document_id: Mapped[int | None] = mapped_column(
        ForeignKey("sources.source_documents.id")
    )
    license: Mapped[str] = mapped_column(String(128), nullable=False)
    redistribution_allowed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    commit_allowed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    notes: Mapped[str | None] = mapped_column(Text)


class SourceReview(Base, _TS):
    __tablename__ = "source_reviews"
    __table_args__ = (_S,)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    verse_id: Mapped[int | None] = mapped_column(ForeignKey("sources.verses.id"))
    passage_id: Mapped[int | None] = mapped_column(ForeignKey("sources.passages.id"))
    reviewer: Mapped[str] = mapped_column(String(128), nullable=False)
    status: Mapped[str] = mapped_column(String(32), nullable=False)
    comments: Mapped[str | None] = mapped_column(Text)
