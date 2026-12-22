# Independent Accuracy Validation Report — ParasharChakshu

- **Generated (UTC):** `2026-12-22T02:08:44.697746+00:00`
- **Engine Git SHA:** `6125da7b0b1bce657dcab139cab8ddb3322cd82c`
- **Container Source SHA:** `c4a704d18f7e848b53b82a4de61c8fc3bb55bff3`
- **Container Image ID:** `sha256:ffb131b9edc23ce3d1de23bf582cd6868b515977e1129af214ec75c721ddb8ea`
- **Dataset SHA-256:** `subjects=f32b4f247e488ba0...`, `events=680c998120772882...`
- **Subjects Tested:** `36` (Rodden AA primary seed; holdout: **`25.0%`**)
- **Documented Events:** `156`
- **Reproducibility (identical SHA-256 on repeat call):** **`36/36`**
- **Historical UTC Conversion Exact Match:** **`35/36`**
- **Panchanga `Bhayat + Bhogya = Bhabhog` Invariant:** **`36/36`**
- **Birth-Time Sensitivity (`±1, ±5, ±15, ±30m`):** `STABLE=253`, `VARIABLE=3`, `SUPPRESSED=32`

## 1. Astronomical & Historical Timezone Audit

| Subject | Rodden | Expected UTC | Computed UTC | Diff (s) | Lagna | Moon Nak/Pada | Repro |
|---|---|---|---|---:|---:|---|---|
| Barack Obama | AA | `1961-08-05T05:24:00Z` | `1961-08-05T05:24:00+00:00` | 0.0 | 10 | 4/1 | True |
| Queen Elizabeth II | AA | `1926-04-21T01:40:00Z` | `1926-04-21T01:40:00+00:00` | 0.0 | 9 | 9/1 | True |
| Harrison Ford | AA | `1942-07-13T16:41:00Z` | `1942-07-13T16:41:00+00:00` | 0.0 | 6 | 7/3 | True |
| Doris Day | AA | `1922-04-03T21:30:00Z` | `1922-04-03T21:30:00+00:00` | 0.0 | 5 | 5/4 | True |
| John F. Kennedy | A | `1917-05-29T20:00:00Z` | `1917-05-29T20:00:00+00:00` | 0.0 | 6 | 11/4 | True |
| George W. Bush | AA | `1946-07-06T11:26:00Z` | `1946-07-06T11:26:00+00:00` | 0.0 | 4 | 14/1 | True |
| Donald Trump | AA | `1946-06-14T14:54:00Z` | `1946-06-14T14:54:00+00:00` | 0.0 | 5 | 18/4 | True |
| Emmanuel Macron | AA | `1977-12-21T09:40:00Z` | `1977-12-21T09:40:00+00:00` | 0.0 | 10 | 2/3 | True |
| Justin Trudeau | AA | `1971-12-26T02:27:00Z` | `1971-12-26T02:27:00+00:00` | 0.0 | 5 | 27/3 | True |
| Jimmy Carter | AA | `1924-10-01T12:00:00Z` | `1924-10-01T12:00:00+00:00` | 0.0 | 6 | 16/1 | True |
| Tony Blair | AA | `1953-05-06T05:10:00Z` | `1953-05-06T05:10:00+00:00` | 0.0 | 2 | 22/3 | True |
| Richard Nixon | AA | `1913-01-10T05:35:00Z` | `1913-01-10T05:35:00+00:00` | 0.0 | 5 | 23/2 | True |
| Bill Clinton | A | `1946-08-19T14:51:00Z` | `1946-08-19T13:51:00+00:00` | -3600.0 | 5 | 2/4 | True |
| Elvis Presley | AA | `1935-01-08T10:35:00Z` | `1935-01-08T10:35:00+00:00` | 0.0 | 8 | 24/1 | True |
| Marilyn Monroe | AA | `1926-06-01T17:30:00Z` | `1926-06-01T17:30:00+00:00` | 0.0 | 4 | 23/1 | True |
| Michael Jackson | A | `1958-08-30T00:33:00Z` | `1958-08-30T00:33:00+00:00` | 0.0 | 11 | 25/1 | True |
| Madonna | AA | `1958-08-16T12:05:00Z` | `1958-08-16T12:05:00+00:00` | 0.0 | 5 | 11/2 | True |
| Tom Hanks | AA | `1956-07-09T18:17:00Z` | `1956-07-09T18:17:00+00:00` | 0.0 | 5 | 8/4 | True |
| Meryl Streep | AA | `1949-06-22T12:05:00Z` | `1949-06-22T12:05:00+00:00` | 0.0 | 4 | 2/3 | True |
| Brad Pitt | A | `1963-12-18T12:31:00Z` | `1963-12-18T12:31:00+00:00` | 0.0 | 8 | 21/1 | True |
| Leonardo DiCaprio | AA | `1974-11-11T10:47:00Z` | `1974-11-11T10:47:00+00:00` | 0.0 | 6 | 13/4 | True |
| Steven Spielberg | AA | `1946-12-18T23:16:00Z` | `1946-12-18T23:16:00+00:00` | 0.0 | 3 | 15/3 | True |
| Walt Disney | A | `1901-12-05T06:35:00Z` | `1901-12-05T06:35:00+00:00` | 0.0 | 6 | 13/3 | True |
| Paul McCartney | A | `1942-06-18T12:00:00Z` | `1942-06-18T12:00:00+00:00` | 0.0 | 6 | 9/3 | True |
| Werner Heisenberg | AA | `1901-12-05T15:45:00Z` | `1901-12-05T15:45:00+00:00` | 0.0 | 2 | 13/4 | True |
| Carl Sagan | AA | `1934-11-09T22:05:00Z` | `1934-11-09T22:05:00+00:00` | 0.0 | 2 | 18/4 | True |
| Steve Jobs | AA | `1955-02-25T03:15:00Z` | `1955-02-25T03:15:00+00:00` | 0.0 | 5 | 26/4 | True |
| Bill Gates | A | `1955-10-29T06:00:00Z` | `1955-10-29T06:00:00+00:00` | 0.0 | 4 | 26/4 | True |
| Sylvia Plath | A | `1932-10-27T19:10:00Z` | `1932-10-27T19:10:00+00:00` | 0.0 | 11 | 13/2 | True |
| Rajiv Gandhi | AA | `1944-08-20T00:04:00Z` | `1944-08-20T00:04:00+00:00` | 0.0 | 4 | 11/1 | True |
| Sanjay Gandhi | AA | `1946-12-14T03:57:00Z` | `1946-12-14T03:57:00+00:00` | 0.0 | 10 | 10/4 | True |
| Indira Gandhi | A | `1917-11-19T17:41:00Z` | `1917-11-19T17:41:00+00:00` | 0.0 | 4 | 21/3 | True |
| Salman Rushdie | A | `1947-06-18T21:00:00Z` | `1947-06-18T21:00:00+00:00` | 0.0 | 1 | 5/4 | True |
| A. R. Rahman | A | `1967-01-06T00:20:00Z` | `1967-01-06T00:20:00+00:00` | 0.0 | 9 | 16/1 | True |
| Sachin Tendulkar | A | `1973-04-24T07:30:00Z` | `1973-04-24T07:30:00+00:00` | 0.0 | 4 | 20/4 | True |
| Lata Mangeshkar | B | `1929-09-28T17:00:00Z` | `1929-09-28T17:00:00+00:00` | 0.0 | 2 | 9/1 | True |

## 2. Dasha Method Comparison (`ANGULAR` vs `BHAYAT_BHABHOG`)

| Subject | Birth Lord (ANG/BHB) | Balance Yrs (ANG) | Balance Yrs (BHB) | Diff (days) | Same MD Events | Same AD Events |
|---|---|---:|---:|---:|---:|---:|
| ADB-OBAMA-1961 | MO/MO | 9.970721 | 9.971057 | 0.12 | 8/8 | 8/8 |
| ADB-ELIZABETHII-1926 | ME/ME | 13.64412 | 13.646795 | 0.98 | 6/6 | 6/6 |
| ADB-FORD-1942 | JU/JU | 4.345715 | 4.333602 | -4.42 | 8/8 | 8/8 |
| ADB-DAY-1922 | MA/MA | 1.532271 | 1.518263 | -5.12 | 8/8 | 8/8 |
| ADB-KENNEDY-1917 | VE/VE | 3.24845 | 3.22952 | -6.91 | 5/5 | 5/5 |
| ADB-GWBUSH-1946 | MA/MA | 6.85985 | 6.861384 | 0.56 | 4/4 | 4/4 |
| ADB-TRUMP-1946 | ME/ME | 2.423194 | 2.417279 | -2.16 | 5/5 | 5/5 |
| ADB-MACRON-1977 | VE/VE | 8.603106 | 8.629074 | 9.48 | 4/4 | 4/4 |
| ADB-TRUDEAU-1971 | ME/ME | 7.880483 | 7.859619 | -7.62 | 3/3 | 3/3 |
| ADB-CARTER-1924 | JU/JU | 15.529597 | 15.528995 | -0.22 | 4/4 | 4/4 |
| ADB-BLAIR-1953 | MO/MO | 3.786162 | 3.768583 | -6.42 | 3/3 | 3/3 |
| ADB-NIXON-1913 | MA/MA | 4.822583 | 4.827972 | 1.97 | 4/4 | 4/4 |
| ADB-CLINTON-1946 | VE/VE | 0.082388 | 0.082108 | -0.1 | 4/4 | 4/4 |
| ADB-PRESLEY-1935 | RA/RA | 14.754777 | 14.776378 | 7.89 | 5/5 | 5/5 |
| ADB-MONROE-1926 | MA/MA | 5.456292 | 5.457115 | 0.3 | 4/4 | 4/4 |
| ADB-JACKSON-1958 | JU/JU | 14.050108 | 14.063404 | 4.86 | 3/3 | 3/3 |
| ADB-MADONNA-1958 | VE/VE | 12.605498 | 12.595614 | -3.61 | 4/4 | 4/4 |
| ADB-HANKS-1956 | SA/SA | 0.079761 | 0.080095 | 0.12 | 5/5 | 5/5 |
| ADB-STREEP-1949 | VE/VE | 8.134718 | 8.082823 | -18.95 | 4/4 | 3/4 |
| ADB-PITT-1963 | SU/SU | 4.732799 | 4.725126 | -2.8 | 4/4 | 4/4 |
| ADB-DICAPRIO-1974 | MO/MO | 0.830299 | 0.834114 | 1.39 | 3/3 | 3/3 |
| ADB-SPIELBERG-1946 | RA/RA | 8.457674 | 8.494035 | 13.28 | 5/5 | 5/5 |
| ADB-DISNEY-1901 | MO/MO | 4.992381 | 5.01417 | 7.96 | 4/4 | 4/4 |
| ADB-MCCARTNEY-1942 | ME/ME | 7.156259 | 7.124232 | -11.7 | 5/5 | 5/5 |
| ADB-HEISENBERG-1901 | MO/MO | 1.560127 | 1.571067 | 4.0 | 4/4 | 4/4 |
| ADB-SAGAN-1934 | ME/ME | 1.390921 | 1.386317 | -1.68 | 4/4 | 4/4 |
| ADB-JOBS-1955 | SA/SA | 3.071077 | 3.059532 | -4.22 | 4/4 | 4/4 |
| ADB-GATES-1955 | SA/SA | 2.369494 | 2.340342 | -10.65 | 4/4 | 4/4 |
| ADB-PLATH-1932 | MO/MO | 5.811778 | 5.783801 | -10.22 | 5/5 | 5/5 |
| ADB-RAJIV-1944 | VE/VE | 15.465942 | 15.472206 | 2.29 | 3/3 | 3/3 |
| ADB-SANJAY-1946 | KE/KE | 0.437453 | 0.443989 | 2.39 | 3/3 | 3/3 |
| ADB-INDIRA-1917 | SU/SU | 1.985356 | 1.977988 | -2.69 | 4/4 | 4/4 |
| ADB-RUSHDIE-1947 | MA/MA | 1.720205 | 1.714166 | -2.21 | 3/3 | 3/3 |
| ADB-RAHMAN-1967 | JU/JU | 12.623003 | 12.635321 | 4.5 | 3/3 | 3/3 |
| ADB-TENDULKAR-1973 | VE/VE | 3.106318 | 3.091521 | -5.4 | 4/4 | 4/4 |
| ADB-MANGESHKAR-1929 | ME/ME | 16.595698 | 16.596101 | 0.15 | 3/3 | 3/3 |

## 3. Blind Prediction Evaluation & Baseline Comparison

- **Total events evaluated:** `156` (mapped: `141`, unmapped excluded: `15`)
- **Hit threshold score:** `>= 60.0`
- **Pooled (diagnostic only):** hit rate **`0.6879`** vs control **`0.6454`** (lift `0.0425`, mean score `62.52` vs `62.53`, mean lift `-0.01`)
- **Honesty note:** Calibration and holdout splits are reported separately (never tune on holdout). Comparison dates are UNVERIFIED_NEGATIVE (not proven event-free) with same-year/near-event and cross-event overlaps excluded.

### Split-Isolated Results (Never Tune on Holdout; 5,000-Resample Subject-Clustered Bootstrap)

| Split | Subjs | Events | Pairs M1/M2 | Hit (>=60) | Ctrl Hit | Lift | EW Pct M1/M2 | Macro Pct M1/M2 | AUC M1 (95% CI) | AUC M2 Timing (95% CI) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| `calibration` | 27 | 108 | 108/108 | 0.7037 | 0.7037 | -0.24 | 47.65/48.75 | 46.97/48.25 | 0.5045 (0.4824–0.5304) | 0.5207 (0.4523–0.58) |
| `holdout` | 9 | 33 | 33/33 | 0.6364 | 0.4545 | 0.77 | 61.37/69.96 | 59.2/66.92 | 0.5771 (0.5395–0.6605) | 0.7126 (0.6088–0.8144) |

### Domain-Wise Breakdown (Pooled Diagnostic)

| Domain | Events | Strict Matches | Recall | Control Hit Rate | Mean Event | Mean Control |
|---|---:|---:|---:|---:|---:|---:|
| `achievement` | 27 | 21 | 0.7778 | 0.6667 | 63.96 | 64.19 |
| `career` | 21 | 13 | 0.619 | 0.7143 | 61.52 | 62.18 |
| `family` | 12 | 8 | 0.6667 | 0.5833 | 62.0 | 61.25 |
| `health` | 6 | 5 | 0.8333 | 0.8333 | 64.17 | 63.5 |
| `marriage` | 50 | 31 | 0.62 | 0.62 | 61.8 | 61.73 |
| `public_life` | 25 | 19 | 0.76 | 0.6 | 63.12 | 63.01 |

## 4. Acceptance Criteria Status (Honest)

| # | Criterion | Status |
|---:|---|---|
| 1 | `100_documented_birth_records` | **`IN_PROGRESS (36/100)`** |
| 2 | `500_documented_life_events` | **`IN_PROGRESS (156/500)`** |
| 3 | `astronomical_panchanga_tested` | **`PARTIAL_INVARIANT_ONLY (needs independent Bhayat/Bhabhog oracle)`** |
| 4 | `both_dasha_methods_compared` | **`PASS_FLATTENED_PARSER_36_SUBJECTS`** |
| 5 | `predictions_frozen_before_events` | **`PASS`** |
| 6 | `blind_evaluation_completed` | **`PASS_SEED_4`** |
| 7 | `statistical_metrics_and_baselines` | **`PASS_SEED_4`** |
| 8 | `independent_human_reviewer` | **`PENDING_HUMAN_SIGNOFF`** |
| 9 | `reproducible_test_cases_for_failures` | **`PASS_RE_RUNNABLE_SUITE`** |

## 5. Limitations & Next Steps
- Dataset currently has **36/100** required verified subjects and **156/500** required documented events.
- Expand `reference_birth_dataset/subjects.json` and `documented_life_events/events.json` progressively (keeping >=20% untouched holdout).
- Add within-subject percentile rank, age-matched controls, and subject-clustered bootstrap ROC-AUC before promoting any timing rule weights.
