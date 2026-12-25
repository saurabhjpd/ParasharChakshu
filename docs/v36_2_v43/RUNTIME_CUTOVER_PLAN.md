# Runtime Cutover Plan (`json` → `shadow` → `postgres`)

1. **Stage 1 (`json`):** Default legacy mode; unchanged behaviour.
2. **Stage 2 (`shadow`):** Enable `KNOWLEDGE_BACKEND=shadow` with `PC_KNOWLEDGE_RELEASE_ID=v36.0.0`. Monitor `pg_backend_bridge.get_shadow_reports()` for zero count/semantic diffs.
3. **Stage 3 (`postgres`):** Switch `KNOWLEDGE_BACKEND=postgres` after verifying:
   - `scripts/verify_v36_postgres_migration.py` PASS
   - `scripts/verify_v36_1_runtime_acceptance.py` PASS
   - `scripts/verify_v36_2_completion.py` PASS
   - API parity (`docs/v36_2_v43/PARITY_RESULTS.json`) shows zero unexplained diffs.
4. **Rollback:** Revert `KNOWLEDGE_BACKEND=json` and restart API workers. No database mutation occurs during rollback.
