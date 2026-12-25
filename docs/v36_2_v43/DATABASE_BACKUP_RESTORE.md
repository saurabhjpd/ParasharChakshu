# Database Backup & Restore Runbook

- **Database:** `parashar_knowledge` (`PostgreSQL 16.16`, `127.0.0.1:5432`)
- **Credentials Config:** `~/.parashar_secure/v36.env` (`0600`) and worktree `.env.v36.local` (`0600`, git-excluded)
- **Backup Directory:** `~/.parashar_secure/backups/` (`0600`, with `.sha256` checksum files)
- **Verified Backup:** `parashar_knowledge_20261225T102933Z.dump` (restored cleanly into scratch DB: `rules=10,632`, `verses=3,076`, `outcomes=3,360`).

## Restore Command
```bash
sudo -n -u postgres pg_restore --no-owner --role=pc_knowledge_owner -d "$TARGET_DB" < "$DUMP_FILE"
```
Never drop, truncate, or reset `parashar_knowledge`.
