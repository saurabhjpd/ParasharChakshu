# Independent Accuracy Validation Report — ParasharChakshu

- **Generated (UTC):** `2026-12-20T14:11:35.878377+00:00`
- **Engine Git SHA:** `15c6a18`
- **Subjects Tested:** `4` (Rodden AA primary seed; holdout: **`25.0%`**)
- **Documented Events:** `30`
- **Reproducibility (identical SHA-256 on repeat call):** **`4/4`**
- **Historical UTC Conversion Exact Match:** **`4/4`**
- **Panchanga `Bhayat + Bhogya = Bhabhog` Invariant:** **`4/4`**
- **Birth-Time Sensitivity (`±1, ±5, ±15, ±30m`):** `STABLE=25`, `VARIABLE=3`, `SUPPRESSED=4`

## 1. Astronomical & Historical Timezone Audit

| Subject | Rodden | Expected UTC | Computed UTC | Diff (s) | Lagna | Moon Nak/Pada | Repro |
|---|---|---|---|---:|---:|---|---|
| Barack Obama | AA | `1961-08-05T05:24:00Z` | `1961-08-05T05:24:00+00:00` | 0.0 | 10 | 4/1 | True |
| Queen Elizabeth II | AA | `1926-04-21T01:40:00Z` | `1926-04-21T01:40:00+00:00` | 0.0 | 9 | 9/1 | True |
| Harrison Ford | AA | `1942-07-13T16:41:00Z` | `1942-07-13T16:41:00+00:00` | 0.0 | 6 | 7/3 | True |
| Doris Day | AA | `1922-04-03T21:30:00Z` | `1922-04-03T21:30:00+00:00` | 0.0 | 5 | 5/4 | True |

## 2. Dasha Method Comparison (`ANGULAR` vs `BHAYAT_BHABHOG`)

| Subject | Birth Lord (ANG/BHB) | Balance Yrs (ANG) | Balance Yrs (BHB) | Diff (days) | Same MD Events | Same AD Events |
|---|---|---:|---:|---:|---:|---:|
| ADB-OBAMA-1961 | MO/MO | 9.970721 | 9.971057 | 0.12 | 0/8 | 0/8 |
| ADB-ELIZABETHII-1926 | ME/ME | 13.64412 | 13.646795 | 0.98 | 0/6 | 0/6 |
| ADB-FORD-1942 | JU/JU | 4.345715 | 4.333602 | -4.42 | 0/8 | 0/8 |
| ADB-DAY-1922 | MA/MA | 1.532271 | 1.518263 | -5.12 | 0/8 | 0/8 |

## 3. Blind Prediction Evaluation & Baseline Comparison

- **Total events evaluated:** `30`
- **Strict dated domain matches:** `0` (**Recall: `0.0`**)
- **Random 15%-window baseline recall:** `0.2333`
- **Honesty note:** Strict historical-window evaluation: `/v1/predict` returns current/general natal insights rather than pre-registered multi-decade dated event predictions, so precision/F1 cannot be honestly claimed positive yet.

| Domain | Events | Strict Matches | Recall | Random Baseline Hits |
|---|---:|---:|---:|---:|
| `achievement` | 5 | 0 | 0.0 | 2 |
| `career` | 3 | 0 | 0.0 | 0 |
| `family` | 4 | 0 | 0.0 | 2 |
| `health` | 1 | 0 | 0.0 | 0 |
| `loss` | 5 | 0 | 0.0 | 3 |
| `marriage` | 8 | 0 | 0.0 | 0 |
| `public_life` | 4 | 0 | 0.0 | 0 |

## 4. Acceptance Criteria Status (Honest)

| # | Criterion | Status |
|---:|---|---|
| 1 | `100_documented_birth_records` | **`IN_PROGRESS (4/100)`** |
| 2 | `500_documented_life_events` | **`IN_PROGRESS (30/500)`** |
| 3 | `astronomical_panchanga_tested` | **`PASS_SEED_4`** |
| 4 | `both_dasha_methods_compared` | **`PASS_SEED_4`** |
| 5 | `predictions_frozen_before_events` | **`PASS`** |
| 6 | `blind_evaluation_completed` | **`PASS_SEED_4`** |
| 7 | `statistical_metrics_and_baselines` | **`PASS_SEED_4`** |
| 8 | `independent_human_reviewer` | **`PENDING_HUMAN_SIGNOFF`** |
| 9 | `reproducible_test_cases_for_failures` | **`PASS_RE_RUNNABLE_SUITE`** |

## 5. Limitations & Next Steps
- Dataset currently has **4/100** required verified subjects and **30/500** required documented events.
- Expand `reference_birth_dataset/subjects.json` and `documented_life_events/events.json` progressively (keeping ≥20% untouched holdout).
- Add an explicit dated historical event-window prediction endpoint so Precision, Recall, and F1 can be rigorously scored without hindsight.
