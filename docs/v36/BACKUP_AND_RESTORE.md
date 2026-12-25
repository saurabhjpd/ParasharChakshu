# V36 Backup and Restore Runbook

## Backup (Custom Format, Outside Git)
```bash
DUMP="/path/outside/git/parashar_knowledge_v36.dump"
sudo -u postgres pg_dump -Fc -f "$DUMP" parashar_knowledge
chown "$USER:$USER" "$DUMP"
chmod 0600 "$DUMP"
```

## Isolated Restore Verification
```bash
sudo -u postgres psql -c "CREATE DATABASE parashar_knowledge_restore_test OWNER pc_knowledge_owner TEMPLATE template0;"
sudo -u postgres psql -d parashar_knowledge_restore_test -c "CREATE EXTENSION IF NOT EXISTS pgcrypto;"
sudo -u postgres pg_restore --no-owner --role=pc_knowledge_owner -d parashar_knowledge_restore_test < "$DUMP"
sudo -u postgres psql -d parashar_knowledge_restore_test -Atc "SELECT count(*) FROM knowledge.rules;"
sudo -u postgres psql -c "DROP DATABASE parashar_knowledge_restore_test;"
```
Note: `pg_restore` may emit a single benign warning on `COMMENT ON EXTENSION pgcrypto` when executed without superuser ownership of the extension; verify row counts across `knowledge.rules`, `sources.verses`, and `knowledge.rule_outcomes`.
