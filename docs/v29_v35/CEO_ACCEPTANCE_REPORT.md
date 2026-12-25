# CEO Acceptance Report — V29–V35 Classical Knowledge Engineering (Final Engineering Wave)

- **Baseline SHA:** `6cee36cffa075b02cd2be6e1f788f97021ba8419` (synced with merged `develop` `9424f1f`)
- **Branch / Worktree:** `feature/v29-v35-classical-knowledge-engine` (`/tmp/pc_v29_v35`)
- **Bundle Version:** `V29-V35.3`
- **Final Permitted Status:** `PARTIALLY_COMPLETE_WITH_OUTSTANDING_ENGINEERING` *(every technically achievable Phase 1–2 / Batch 1–2 wave is complete; full visual OCR of 395 low-conf pages, SME approval, PDF redistribution rights, and 100+ verified historical subjects remain external/human gates)*

## Consolidated Before / After Table
| Measurement | Before | After | Pending / External Gate |
|---|---:|---:|---|
| Books / PDFs verified | 5 / 6 | 5 / 6 | Verified with SHA-256 |
| Pages / OCR blocks dispositioned | 1,429 / 16,063 | **1,429 / 16,063** | All indexed & dispositioned |
| Real chapters verified | Unverified | **DD: 26, BR: 12 Lagna, PH: 28, UK: Kanda I–II, SC: 17** | DD scan ends at Ch. 26 (no Ch. 27) |
| Canonical schema-validated rules | 54 legacy | **394 (`0` errors, `0` orphans)** | **>7× expansion** |
| — Dashaphal Darpan (`DD`) | 39 (Ch.17 only) | **222 (`9/9` MDs + `81/81` MD–AD + `100/100` Ch.17 closure)** | Non-priority Ch.1–3/13/26 commentary |
| — Bhavartha Ratnakara (`BR`) | 7 (Leo only) | **66 (all `12/12` Ascendants)** | Ch. II+ optional expansion |
| — Phaladeepika (`PH`) | 5 | **63 (`8` priority Adhyayas) + `651`-rule legacy audit** | Printed pp. 82–83 missing in scan |
| — Uttara Kalamrita (`UK`) | 2 | **2 canonical + `1,138` EN / `521` HI Karakatva terms** | `170` OCR tokens flagged |
| — Sarvartha Chintamani (`SC`) | 1 | **41 (`25` clean pages; `0` guessed on `187` unresolved)** | Visual review of `274` low-conf pages |
| Predicates supported | 53 / 61 | **58 / 61** | `BHAVA_BALA`, `VIMSHOPAKA`, `VAISHESHIKAMSHA` remain `UNSUPPORTED` |
| Opt-in `pipeline_v20` overlay | Missing | **Wired (`enable_classical_v35=False` default)** | Zero change to BPHS scores |
| OSS allowlist / docs | 0 | **14 allowlisted files + 10 OSS docs (`0` private leaks)** | Owner license sign-off |
| Human SME approvals / scoring-eligible | 0 / 0 | **0 / 0** | Human SME review required |
| Empirical accuracy (new 5 books) | Unproven | **`NOT_MEASURED`** | `100+` verified subjects pending |

## Real Chart Execution Across All 394 Rules (`0` `INVALID`, `0` `UNSUPPORTED`)
- **Singapore (`L4`, `RA-JU-VE`):** `22 MATCH`, `147 NO_MATCH`, `7 UNKNOWN`, `205` conflicts, `26` confirmations
- **London (`L2`, `RA-JU-VE`):** `19 MATCH`, `153 NO_MATCH`, `4 UNKNOWN`, `142` conflicts, `29` confirmations
- **Ranchi 2026 (`L5`, `JU-ME-VE/MA/JU`):** `23 MATCH`, `149 NO_MATCH`, `7 UNKNOWN`, `217` conflicts, `58` confirmations

## Explicit External / Human Gates
1. Visual OCR verification of **`395` low-confidence pages** (`274` in Sarvartha Chintamani) and **`31` mismatched `BPHS-*` `source_id` entries** in legacy Phaladeepika citations.
2. Human Jyotish SME review and provenance before flipping `scoring_eligibility: true` (`0` approved).
3. `100+` lawfully sourced, birth-time-verified historical subjects with frozen holdout evaluation (`NOT_MEASURED` for new 5 books; prior pilot `-2.56 pp` `REJECT`).
4. Third-party PDF redistribution rights review (`.local-books/` remains Git-excluded) and GitHub email verification (HTTP `403`).
