# Missing Knowledge & Gap Report — ParasharChakshu

## 1. Critical Gaps Identified in Phase 1

1. **79 / 81 MD–AD Conditional Combinations Missing:** Only `RA-RA` and `RA-JU` had executable conditions; `_checks()` raised `ValueError` for `SU`, `MO`, `MA`, `ME`, `VE`, `SA`, `KE`.
2. **729 MD–AD–PD Timing Resolution:** Pratyantardasha (`PD`) level was only shown as a transit/date label without conditional PD-level lordship/dignity/transit synthesis.
3. **30+ Mandatory Jyotish Conditions Partially Normalized:** Conditions such as `moolatrikona`, `friendly_sign`, `enemy_sign`, `upachaya`, `dusthana`, `maraka`, `vargottama`, `d9_dignity`, `shadbala`, `bhavabala`, `ashtakavarga`, `avastha`, `parivartana`, `neecha_bhanga`, `dashanath_sambandha`, and `transit_gochara` were not uniformly exposed in a single condition evaluator for all 9 planets.
4. **471 KrutiDev Hindi Legacy Rows:** `legacy_imported_corpus.json.gz` still contains 471 rows in legacy KrutiDev font encoding (excluded from runtime display).
5. **0 SME-Verified Tier-A Rules:** Formal Jyotish SME review is external to automated code and remains required before any rule can be promoted to `TIER_A` scoring weight.
6. **BPHS Wave Rules (`819`) & Predictive Matrix Export:** Not yet surfaced in an interactive Predictive Matching Matrix UI or Excel/CSV export.
