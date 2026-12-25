"""V36 initial 8-schema PostgreSQL knowledge bank & least-privilege grants.

Revision ID: 0001_v36_initial
Revises:
Create Date: 2026-12-25
"""

from __future__ import annotations

from alembic import op
from sqlalchemy import text

from parashar.persistence import models as _models  # noqa: F401
from parashar.persistence.database import SCHEMAS, Base

revision = "0001_v36_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    conn = op.get_bind()
    # Set role to pc_knowledge_owner so all created objects belong to NOLOGIN owner
    conn.execute(text("SET LOCAL ROLE pc_knowledge_owner;"))
    for schema in SCHEMAS:
        conn.execute(text(f"CREATE SCHEMA IF NOT EXISTS {schema} AUTHORIZATION pc_knowledge_owner;"))
    Base.metadata.create_all(bind=conn, checkfirst=True)

    # Strict least-privilege permissions for app and reader roles
    for schema in SCHEMAS:
        conn.execute(text(f"REVOKE ALL ON SCHEMA {schema} FROM PUBLIC;"))
        conn.execute(text(f"REVOKE ALL ON ALL TABLES IN SCHEMA {schema} FROM PUBLIC;"))

    # pc_knowledge_app: read reference/sources/knowledge; rw on runtime schemas; NO DDL; NO DELETE on knowledge
    for ro_schema in ("reference", "sources", "knowledge", "governance"):
        conn.execute(text(f"GRANT USAGE ON SCHEMA {ro_schema} TO pc_knowledge_app;"))
        conn.execute(text(f"GRANT SELECT ON ALL TABLES IN SCHEMA {ro_schema} TO pc_knowledge_app;"))
    for rw_schema in ("astrology", "evaluation", "prediction"):
        conn.execute(text(f"GRANT USAGE ON SCHEMA {rw_schema} TO pc_knowledge_app;"))
        conn.execute(
            text(
                f"GRANT SELECT, INSERT, UPDATE ON ALL TABLES IN SCHEMA {rw_schema} TO pc_knowledge_app;"
            )
        )
        conn.execute(
            text(
                f"GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA {rw_schema} TO pc_knowledge_app;"
            )
        )
    # Explicitly ensure app cannot access restricted validation historical subject records
    conn.execute(text("REVOKE ALL ON SCHEMA validation FROM pc_knowledge_app;"))

    # pc_knowledge_reader: strictly SELECT-only on non-restricted schemas
    for r_schema in ("reference", "sources", "knowledge", "astrology", "evaluation", "prediction"):
        conn.execute(text(f"GRANT USAGE ON SCHEMA {r_schema} TO pc_knowledge_reader;"))
        conn.execute(text(f"GRANT SELECT ON ALL TABLES IN SCHEMA {r_schema} TO pc_knowledge_reader;"))
    # Protect restricted sources documents table from reader role
    conn.execute(text("REVOKE SELECT ON sources.source_documents FROM pc_knowledge_reader;"))
    conn.execute(text("REVOKE ALL ON SCHEMA validation FROM pc_knowledge_reader;"))
    conn.execute(text("REVOKE ALL ON SCHEMA governance FROM pc_knowledge_reader;"))

    # Default privileges for future tables created by pc_knowledge_owner
    for r_schema in ("reference", "sources", "knowledge"):
        conn.execute(
            text(
                f"ALTER DEFAULT PRIVILEGES FOR ROLE pc_knowledge_owner IN SCHEMA {r_schema} "
                f"GRANT SELECT ON TABLES TO pc_knowledge_app, pc_knowledge_reader;"
            )
        )


def downgrade() -> None:
    conn = op.get_bind()
    conn.execute(text("SET LOCAL ROLE pc_knowledge_owner;"))
    Base.metadata.drop_all(bind=conn, checkfirst=True)
