"""SQLAlchemy 2.x base metadata, engine, and session helpers."""

from __future__ import annotations

from sqlalchemy import Engine, MetaData, create_engine, text
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

SCHEMAS: tuple[str, ...] = (
    "reference",
    "sources",
    "knowledge",
    "astrology",
    "evaluation",
    "prediction",
    "validation",
    "governance",
)

NAMING_CONVENTION = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}


class Base(DeclarativeBase):
    metadata = MetaData(naming_convention=NAMING_CONVENTION)


def create_db_engine(url: str, *, echo: bool = False, pool_size: int = 5) -> Engine:
    """Create a SQLAlchemy 2.x engine with pre-ping enabled."""
    return create_engine(
        url,
        echo=echo,
        pool_pre_ping=True,
        pool_size=pool_size,
        max_overflow=10,
        future=True,
    )


def create_session_factory(engine: Engine) -> sessionmaker[Session]:
    """Create a session factory bound to the given engine."""
    return sessionmaker(bind=engine, autoflush=False, expire_on_commit=False, future=True)


def ping_database(engine: Engine) -> dict[str, str]:
    """Return database identity and PostgreSQL version without exposing credentials."""
    with engine.connect() as conn:
        row = conn.execute(
            text("SELECT current_database(), current_user, version()")
        ).one()
    return {
        "database": str(row[0]),
        "role": str(row[1]),
        "version": str(row[2]),
    }
