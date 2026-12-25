# CEO Acceptance Report — V29–V35 Classical Knowledge Engineering

- **Baseline SHA:** `6cee36cffa075b02cd2be6e1f788f97021ba8419`
- **Branch / Worktree:** `feature/v29-v35-classical-knowledge-engine` (`/tmp/pc_v29_v35`)
- **Final Status:** `PARTIALLY_COMPLETE_WITH_OUTSTANDING_ENGINEERING`

## Consolidated Before / After Table
| Measurement | Before | After | Pending |
|---|---:|---:|---|
| Books available / PDFs verified | 5 / 6 | 5 / 6 | Verified with SHA-256 |
| Pages accounted for | 1,429 | 1,429 | All mapped to real chapters |
| OCR blocks dispositioned | 0 | 16,063 | Private JSONL register built |
| OCR low-confidence pages | 395 | 395 flagged | Visual scan review (`274` in SC) |
| Real chapters verified | Unverified | **DD: 26, BR: 12 Lagna, PH: 28, UK: Kanda I–II, SC: 17** | Note: DD has no Ch. 27 |
| Canonical schema-validated rules | 54 legacy | **56** (`0` errors) | Full verse extraction pending |
| Explicit Phaladeepika legacy refs | 651 (est.) | **717 lines / 718 hits** measured | Reconciliation ongoing |
| Classical Hindi vocabulary bank | 0 | **18** terms | Expandable |
| OSS allowlist files / docs | 0 | **14 allowlisted files + 10 OSS docs** | 0 private leaks |
| Human expert approvals | 0 | **0** | SME review required |
| Scoring-eligible new rules | 0 | **0** | Gated behind SME approval |
| Empirical accuracy (new 5 books) | Unproven | **`NOT_MEASURED`** | 100+ verified subjects pending |

## Plain-English Answers to the 18 Mandatory Executive Questions
1. **Predictive interpretations across 5 books:** 16,063 OCR extraction units exist (not 16,063 rules); full verse-by-verse count requires visual review of the 395 low-confidence pages.
2. **Completely reconstructed:** `56` canonical schema-validated rules (`41` DD, `7` BR, `5` PH Panchamahapurusha, `2` UK signification-only, `1` SC).
3. **Partially implemented:** Ch. 17 Rahu (`39` rules covering `86/100` rows; `14` rows pending) and the remaining non-Ch.17 chapters across all 5 books.
4. **Genuinely executable:** `54` executable conditional rules + `2` signification-only (deliberately withheld from event triggers).
5. **Change an individual's interpretation:** Yes — verified on real charts (`Chart_A_Singapore` matched `PH-SA, DD31, DD35` with `2` conflicts vs `Chart_B_London` matched `DD31, DD35` with `0` conflicts under identical `RA-JU-VE`).
6. **Change a specific event judgement:** Exposed through `classical_event_judgements` in the opt-in adapter; scoring weights remain untouched (`affects_score=False`).
7. **BPHS confirmations:** Tracked via `SAME_DIRECTION_CONFIRMATION` and `DEPENDENT_SOURCE_REPETITION` (e.g. `DASHAPHAL_DARPAN` -> `BPHS`).
8. **Conflicts with BPHS / other books:** Preserved explicitly without majority voting (e.g. **Ranchi 2026** Leo Ascendant + Venus 10th matches BOTH `PH-VE` Malavya AND `BR5b` Simha-5 qualification).
9. **How conflicts are handled:** Classified into all 11 canonical types (`ASCENDANT_SPECIFIC_QUALIFICATION`, `DIFFERENT_DOMAIN_COEXISTENCE`, `DIFFERENT_REFERENCE_FRAME`, etc.); both views retained.
10. **Conditions not yet calculable:** `TEMPORAL_RELATIONSHIP`, `COMPOUND_RELATIONSHIP`, `PLANETARY_WAR`, `BHAVA_BALA`, `RASHI_DRISHTI`, `ARGALA`, `VIMSHOPAKA`, `VAISHESHIKAMSHA` (explicitly return `UNSUPPORTED`).
11. **Incorrect existing interpretations found:** Dashaphal Darpan's filename says `ch-13-ch-27`, but the actual scan ends at **Chapter 26** (p. 165). Also `legacy_extractor.py` had 1 `VPHALA` false-positive regex match.
12. **Identical Dashas → different predictions:** **Yes**, verified on real Singapore vs London charts both running `RA-JU-VE`.
13. **Ranchi 2026 result:** Real chart is **Leo Ascendant (5)** running `JU-ME-VE/MA/JU`; matches `PH-VE` (Malavya) + `BR5b` (Simha 5 qualification) with `1` preserved cross-book conflict.
14. **Predictive accuracy improved?:** **Not proven (`NOT_MEASURED`)** for the 5 newly indexed books; prior pilot remains `-2.56 pp` (`REJECT`).
15. **Dependent on human expertise:** Visual verification of `395` low-confidence OCR pages, verse boundary sign-off, and SME approval (`0` approved).
16. **Dependent on historical data:** 100+ lawfully sourced verified historical subjects with holdout isolation.
17. **Open-source candidates:** `src/parashar/knowledge/classical_engine/` (13 stdlib-only modules), `tests/test_v29_v35_classical_engine.py`, and `docs/v29_v35/oss/` (0 private leaks).
18. **Precisely what remains incomplete:** Full visual OCR review of 395 pages (`274` SC), complete verse-by-verse authoring across DD Ch. 1–16/18–26, BR Ascendants 1–4/6–12, PH 28 Adhyayas, UK Kanda I–II tables, and SC 17 Adhyayas, plus SME approval & empirical benchmark.
