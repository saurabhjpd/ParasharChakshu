"""Alembic migration environment for ParasharChakshu V36 PostgreSQL knowledge bank."""

from __future__ import annotations

from logging.config import fileConfig

from alembic import context
from sqlalchemy import text

from parashar.persistence import models as _models  # noqa: F401
from parashar.persistence.config import load_persistence_config
from parashar.persistence.database import Base, create_db_engine

config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def _get_url() -> str:
    override = config.get_main_option("sqlalchemy.url")
    if override:
        return override
    return load_persistence_config().url_for("migrator")


def run_migrations_offline() -> None:
    context.configure(
        url=_get_url(),
        target_metadata=target_metadata,
        literal_binds=True,
        include_schemas=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    engine = create_db_engine(_get_url(), pool_size=2)
    try:
        with engine.connect() as connection:
            connection.execute(text("SET ROLE pc_knowledge_owner;"))
            context.configure(
                connection=connection,
                target_metadata=target_metadata,
                include_schemas=True,
                version_table_schema="governance",
                compare_type=True,
            )
            with context.begin_transaction():
                context.run_migrations()
            connection.commit()
    finally:
        engine.dispose()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
