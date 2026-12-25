# V36 PostgreSQL Knowledge Bank — Setup, Operations & Runtime Integration

## Local Setup
1. Copy `.env.example` to `.env.v36.local` (`chmod 0600`, git-ignored).
2. Generate unique strong passwords for `pc_knowledge_migrator`, `pc_knowledge_app`, and `pc_knowledge_reader`.
3. Run Alembic: `alembic upgrade head`.
4. Run idempotent full migration: `python scripts/v36/run_full_migration.py`.
5. Run guard: `python scripts/verify_v36_postgres_migration.py`.

## Runtime Backend Modes
- `KNOWLEDGE_BACKEND=json`: Existing file-based repository (`JsonKnowledgeRepository`, production default).
- `KNOWLEDGE_BACKEND=postgres`: Loads versioned release from PostgreSQL (`PostgresKnowledgeRepository`). Fails loudly if DB is unavailable — never silently falls back to JSON.
- `KNOWLEDGE_BACKEND=shadow`: Runs both repositories side by side and populates `last_diff` without altering user-visible predictions.
