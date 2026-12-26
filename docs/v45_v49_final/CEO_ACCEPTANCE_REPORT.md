# V45–V49 Final CEO Acceptance Report

- **Branch:** `codex/v43-1-v49-classical-predictive-completion`
- **Database:** `parashar_knowledge` (`PostgreSQL 16.16`, `127.0.0.1:5432`)
- **Verified Backup:** `~/.parashar_secure/backups/parashar_knowledge_v45_20261226T010033Z.dump` (`6.7M`, `0600`)
- **Permitted Status:** **`PARTIALLY_COMPLETE`** *(All 54/54 chapters across all 3 Sanskrit books are individually read and converted/dispositioned into immutable release `v45_candidate_02_complete` with **2,892** real bilingual executable rules, `0` unregistered ops, and `0` `INVALID` real-chart evaluations. Human SME review `0/13,524`, extended fact-provider wiring for 1,375 rules, independent second-reading review of the existing corpus, and empirical predictive improvement over baselines remain open.)*

## Table A — Source Completion (All 54 / 54 Chapters Read)
| Book | Chapters Read | Total Verses | Converted Verses | Rules in `v45_candidate_02_complete` | Def/Math/Non-Pred | Remaining/OCR |
|---|---|---:|---:|---:|---:|---:|
| Sarvartha Chintamani | **17 / 17** | 1,942 | **1,567** | **1,682** | 160 | 215 |
| Phaladeepika | **28 / 28** | 851 | **575** | **956** | 4 | 272 |
| Uttara Kalamrita | **9 / 9** | 283 | **117** | **254** | 137 | 29 |
| **Total** | **54 / 54** | **3,076** | **2,259** | **2,892** | **301** | **516** |

## Table B — PostgreSQL Immutable Releases
| Release | `is_active` | Rules | Scoring Eligible |
|---|---|---:|---:|
| `v36.0.0` (baseline) | `TRUE` | 10,632 | `0` |
| `v45_candidate_01` | `FALSE` | 1,960 | `0` |
| **`v45_candidate_02_complete`** | `FALSE` | **2,892** | `0` |

## Table C — Operator & Capability Audit (`v45_candidate_02_complete`)
- **`SCHEMA_VALID`:** `2,892 / 2,892`
- **`BILINGUAL_COMPLETE`:** `2,892 / 2,892`
- **`OPERATOR_SUPPORTED`:** `2,892 / 2,892` *(fixed `HOUSE`, `DISPOSITOR`, `KENDRA_OR_TRIKONA`, `GE`, `GT_FACT`, `LT_FACT`; `unregistered_ops: {}`)*
- **`SAFE_EMPTY_FACTS`:** `2,892 / 2,892`
- **`CORE_FACT_PREFIX_MATCHED`:** `1,517 / 2,892` *(remaining 1,375 use extended fact keys such as `house_lord.*`, `H2.*`, `prasna.*`, `upagraha.*`)*
- **Human expert approvals:** `0` · **Scoring eligible:** `0`

## Table D — Real-Chart Execution (`real_chart_v45_evaluation.json`)
- **Ranchi 2026-07-04 12:00 IST (`Simha`, `JU-ME-MA-VE-KE`):** **`8` matched**, `828` NO_MATCH, `2,056` UNKNOWN, **`0` INVALID**
- **Ranchi 2026-07-04 12:09 IST (`Simha`, `JU-ME-MA-SU-SU`):** **`8` matched** *(honest result: no pairwise/MD-AD rule shifts at the 5th-level Sukshma `VE → SU` boundary)*
- **Singapore (`Karka`, `RA-JU-VE`) vs London (`Vrishabha`, `RA-JU-VE`):** Shared **`3`**, SG-only **`5`**, London-only **`6`**, **`0` INVALID**

## Table E — Recovered Empirical Benchmarks
- **First Marriage Pilot (`validation_suite/first_marriage/`):** `19` eligible, `16` scored, **`-2.56 pp`** vs age baseline (`95% CI [-9.38, 4.55]`, `decision="REJECT"`).
- **36-Subject Benchmark (`validation_suite/`):** `36` subjects, `156` events (`141` scored), calibration ROC AUC **`0.5045`** (M1) / **`0.5207`** (M2).

## Remaining Gaps
1. Extended fact-provider wiring for `1,375 / 2,892` rules (`house_lord.*`, `H2.*`, `prasna.*`, `upagraha.*`).
2. `36` OCR-uncertain + `480` skipped/deferred/corrupted/redundant/definition verses awaiting printed-scan or SME review.
3. SME sign-off on `ad.nature` (8 rules), nodal benefic/malefic policy, and Shadbala cutoffs for the 30 `UNSUPPORTED_LEGACY` rules.
4. Independent human expert approval (`0`) and 100+ subject empirical validation dataset.
