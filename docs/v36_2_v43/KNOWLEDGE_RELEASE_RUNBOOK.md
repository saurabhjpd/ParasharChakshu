# Knowledge Release Runbook

1. Never mutate an active canonical release (`v36.0.0`).
2. Take a verified `pg_dump` backup into `~/.parashar_secure/backups/` with SHA-256 checksum before any DDL or additive migration.
3. Run additive migrations/populates using `pc_knowledge_migrator` (never `pc_knowledge_app`).
4. Publish successor rules under a new `release_code` (e.g., `v37.0.0`, `v38.0.0`).
5. Run all 9 verification guards (`scripts/verify_v36_2_completion.py` through `scripts/verify_v43_master_acceptance.py`) plus `pytest` and API parity before switching `PC_KNOWLEDGE_RELEASE_ID`.
6. Roll back immediately by pointing `PC_KNOWLEDGE_RELEASE_ID` back to `v36.0.0` (or `KNOWLEDGE_BACKEND=json`).
