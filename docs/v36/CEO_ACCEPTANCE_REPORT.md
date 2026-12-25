# V36 PostgreSQL Knowledge Bank — CEO Acceptance Report

- **Branch:** `codex/v36-postgresql-knowledge-bank` (branched from `develop` `6bd67fd`)
- **Final Status:** **`PARTIALLY_COMPLETE`** *(PostgreSQL 16.16 `parashar_knowledge` database created, 8 schemas / 133 tables / 187 indexes live at `0001_v36_initial`, all eligible existing knowledge migrated & idempotency-verified, backup & restore verified, runtime repository layer built & shadow-verified, 20 XLSX deliverables & 18/18 guard checks PASS; remaining open gates: full repository test-suite run across unrelated modules, human SME review `0/10,632`, `30` `UNSUPPORTED_LEGACY` rules awaiting new calculators, empirical validation `NOT_MEASURED`, and full semantic rule conversion of the `3,076` Sanskrit records.)*

## A. Database Status
| Measurement | Actual |
|---|---|
| PostgreSQL version | PostgreSQL 16.16 (Ubuntu 24.04) |
| Service status | `active` |
| Database name | `parashar_knowledge` |
| Host / port | `127.0.0.1:5432` |
| Database owner | `pc_knowledge_owner` (`NOLOGIN`) |
| Application role | `pc_knowledge_app` (`LOGIN`, no DDL, `validation` revoked) |
| Read-only role | `pc_knowledge_reader` (`LOGIN`, `SELECT`-only, restricted tables revoked) |
| Alembic revision | `0001_v36_initial` |
| Total schemas | `8` (`reference, sources, knowledge, astrology, evaluation, prediction, validation, governance`) |
| Total tables | `133` (`122` visible to `pc_knowledge_app`; `11` in restricted `validation`) |
| Total indexes | `187` (incl. GIN on `knowledge.rule_versions.condition_tree`) |
| Database size | `50 MB` |
| Backup status | `/tmp/parashar_knowledge_v36.dump` (`4.9M`, `chmod 0600`, outside Git) |
| Restore test | **PASS** (`rules=10632/10632`, `verses=3076/3076`, `outcomes=3360/3360`) |
| Runtime connection | `PostgresKnowledgeRepository` (`cold=1213.31ms`, `warm=0.0183ms`, `EXPLAIN=0.412ms`) |

## B. Knowledge Migration Summary
- **BPHS compiled bundle:** `8,082` migrated (`compiled_kb_8082`)
- **BPHS wave records:** `819` migrated (`bphs_wave`)
- **Dasha passages:** `171` migrated (`sources.passages`)
- **Dasha clauses:** `262` migrated (`dasha_clause_v7_v8`)
- **Classical 133 JSON files:** `1,075` records migrated
- **V29–V35 canonical rules:** `394` migrated (`30` `UNSUPPORTED_LEGACY` preserved verbatim)
- **Total rules in release `v36.0.0`:** **`10,632`** (`3,360` atomic outcomes, `0` orphans, `0` SME-approved, `0` scoring-eligible)
- **Sanskrit corpus (`sources.verses`):** **`3,076`** (`SC: 1,942`, `PH: 851`, `UK: 283`; `2,228` `HIGH`, `848` `MEDIUM`, `374` ambiguity span rows)
- **Uttara Kalamrita Karakatvas (`reference.karakas`):** **`1,659`** (`1,138` EN + `521` HI)
- **OCR low-confidence pages (`sources.source_pages`):** **`395`**
- **Hindi dictionary entries (`reference.dictionary_entries`):** **`37`**

## C. Security & Isolation
- `pc_knowledge_owner` is `NOLOGIN`.
- `pc_knowledge_app` cannot execute DDL and cannot read `validation.*`.
- `pc_knowledge_reader` cannot modify/delete rows and cannot read `sources.source_documents`, `validation.*`, or `governance.*`.
- DB-level CHECK constraint enforces `NOT (scoring_eligibility = TRUE AND expert_review_status <> 'APPROVED')`.
- Credentials stored solely in git-excluded `.env.v36.local` (`chmod 0600`). Zero credentials committed.
