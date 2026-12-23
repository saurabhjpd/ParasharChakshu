# False-Positive Condition Audit (V2)

## 1. False Positives Identified & Eliminated

In `src/parashar/knowledge/bphs_condition_map.py`, the following general methodological principles previously returned `MATCH` merely because `planets` or `dasha.vimshottari.md` existed:
- `natural_benefics_occupying_or_aspecting_house` (Ch. 11 general principle, no specific target house)
- `vimshottari_nakshatra_120_year_cycle` (Ch. 46 definition)
- `vimshottari_birth_balance_by_moon_degree` (Ch. 46 calculation definition)
- `vimshottari_activates_natal_promise` (Ch. 46 methodology)
- `vimshottari_dignity_and_functional_role` (Ch. 46 methodology)
- `house_lord_strong_and_well_placed` (Ch. 11 general principle)
- `"Overview of ..."` descriptive headings

## 2. V2 Enforcement (`evaluate_bphs_wave_trace`)

- All non-event principles now return **`NOT_APPLICABLE`** (`22` rules on the live test chart), **never `MATCH`**.
- All 8 evaluation states are supported (`MATCH`, `NO_MATCH`, `PARTIAL`, `UNKNOWN`, `PROSE_ONLY`, `NOT_APPLICABLE`, `UNSUPPORTED`, `INVALID`).
- Every evaluation records `expected_condition`, `actual_value`, `operator`, `reference_planet`, `reference_house`, `reference_chart`, `result`, `missing_facts`, and `reason`.
- Verified by `test_zero_false_positives_on_819_bphs_principles()` in [test_predictive_v2_comprehensive.py](file:///home/ubuntu/ParasharChakshu/tests/test_predictive_v2_comprehensive.py).
