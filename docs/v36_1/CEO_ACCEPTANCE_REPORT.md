# V36.1 PostgreSQL acceptance

**Predictive matrix ready for review. Broader cutover partially complete.**

PostgreSQL release `v36.0.0` in `parashar_knowledge` retains 10,632 rule rows. The 9,813 distinct payload hashes measure byte-level deduplication within the migration. They cannot establish semantic uniqueness. The database flags 1,268 rows executable. That flag misses some runtime paths and is insufficient for a count of contributing rules. Thirty legacy predicates remain unsupported. No scoring approvals were granted.

## Verified

- Both backends produced identical complete matrix API response digests at nine Ranchi instants and one each for Singapore and London. The PostgreSQL process blocked predictive JSON, JSONL and compressed JSON reads before importing the application. Input order is defined in `scripts/v36/check_runtime.py`.
- All 8,748 Dasha and Lagna scenario objects matched, including passage IDs and condition and outcome counts. This checks structure only.
- In a restored copy, a new version of JU-ME-C03 removed financial gain evidence for the July test. The event label remained SUPPORTED_ACTIVE_PERIOD. Returning to the original release restored identical event evidence. No change was made to canonical release membership.
- The isolated app failed startup with OperationalError on an unreachable database. The backup restored with matching record hashes, verse text, condition trees and outcome keys. See RESTORE_RESULTS.json.
- All 1,691 tests passed with zero skips, failures or errors. The sharded test inventory matched the original full-suite JUnit case list. All 17 runtime guard checks passed. The guard reruns the matrix and structural comparisons and reads recorded mutation and regression evidence.
- The two earlier parity workbooks now contain measured comparisons. PHASE_E_RESULTS.json preserves the earlier agent's separate loader tests. MUTATION_RESULTS.json covers the API-level release change.

## Limits

The comparison covers the predictive matrix with standard options. Annual, monthly, daily, PDF and opt-in five-book output parity remain unverified. Passage and compiled metadata snapshots are stored separately from release membership. Some rule families still use original outcome payloads. Shadow mode performs loader count checks and does not replace full response comparisons. Semantic overlap, incomplete source conversion, expert review and empirical accuracy remain open. Production continues with its existing configuration.

## Reproduce

Use the configured Python environment, PostgreSQL credentials, local ephemeris and private bundle. Set PYTHONPATH to src:. from the project root. On an existing migrated V36 database run the additive import before switching to PostgreSQL mode.

```sh
python scripts/v36/import_runtime_files.py
python scripts/v36/check_runtime.py
python scripts/verify_v36_1_runtime_acceptance.py
python scripts/v36/generate_v36_1_deliverables.py
pytest -q --junitxml=/tmp/v36-current.xml
```

For the mutation check, restore a current backup into a disposable database named pc361qa_ followed by digits. Apply scripts/v36/test_release.sql with psql and ON_ERROR_STOP enabled only to that copy. Run scripts/v36/check_mutation.py with the disposable database name as its argument. Remove the test copy after verification.
