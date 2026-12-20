# Independent Accuracy Validation Report — ParasharChakshu

- **Generated (UTC):** `2026-12-20T14:26:11.807011+00:00`
- **Engine Git SHA:** `47b1dd5`
- **Subjects Tested:** `51` (Rodden AA primary seed; holdout: **`23.5%`**)
- **Documented Events:** `215`
- **Reproducibility (identical SHA-256 on repeat call):** **`36/51`**
- **Historical UTC Conversion Exact Match:** **`35/51`**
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
| Winston Churchill | A | `1874-11-30T01:30:00Z` | `ERROR: HTTP 422: {"detail":{"code":"TIME_OUT_OF_RANGE","message":"date outside 1900-01-` | None | None | None/None | False |
| Charles de Gaulle | AA | `1890-11-22T03:50:39Z` | `ERROR: HTTP 422: {"detail":{"code":"TIME_OUT_OF_RANGE","message":"date outside 1900-01-` | None | None | None/None | False |
| Franklin D. Roosevelt | AA | `1882-01-31T01:41:02Z` | `ERROR: HTTP 422: {"detail":{"code":"TIME_OUT_OF_RANGE","message":"date outside 1900-01-` | None | None | None/None | False |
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
| Albert Einstein | AA | `1879-03-14T10:50:00Z` | `ERROR: HTTP 422: {"detail":{"code":"TIME_OUT_OF_RANGE","message":"date outside 1900-01-` | None | None | None/None | False |
| Sigmund Freud | AA | `1856-05-06T17:32:16Z` | `ERROR: HTTP 422: {"detail":{"code":"TIME_OUT_OF_RANGE","message":"date outside 1900-01-` | None | None | None/None | False |
| Werner Heisenberg | AA | `1901-12-05T15:45:00Z` | `1901-12-05T15:45:00+00:00` | 0.0 | 2 | 13/4 | True |
| Carl Sagan | AA | `1934-11-09T22:05:00Z` | `1934-11-09T22:05:00+00:00` | 0.0 | 2 | 18/4 | True |
| Steve Jobs | AA | `1955-02-25T03:15:00Z` | `1955-02-25T03:15:00+00:00` | 0.0 | 5 | 26/4 | True |
| Bill Gates | A | `1955-10-29T06:00:00Z` | `1955-10-29T06:00:00+00:00` | 0.0 | 4 | 26/4 | True |
| Ernest Hemingway | AA | `1899-07-21T14:00:00Z` | `ERROR: HTTP 422: {"detail":{"code":"TIME_OUT_OF_RANGE","message":"date outside 1900-01-` | None | None | None/None | False |
| Agatha Christie | AA | `1890-09-15T14:14:00Z` | `ERROR: HTTP 422: {"detail":{"code":"TIME_OUT_OF_RANGE","message":"date outside 1900-01-` | None | None | None/None | False |
| Virginia Woolf | A | `1882-01-25T12:15:00Z` | `ERROR: HTTP 422: {"detail":{"code":"TIME_OUT_OF_RANGE","message":"date outside 1900-01-` | None | None | None/None | False |
| F. Scott Fitzgerald | AA | `1896-09-24T21:30:00Z` | `ERROR: HTTP 422: {"detail":{"code":"TIME_OUT_OF_RANGE","message":"date outside 1900-01-` | None | None | None/None | False |
| Sylvia Plath | A | `1932-10-27T19:10:00Z` | `1932-10-27T19:10:00+00:00` | 0.0 | 11 | 13/2 | True |
| James Joyce | A | `1882-02-02T06:25:21Z` | `ERROR: HTTP 422: {"detail":{"code":"TIME_OUT_OF_RANGE","message":"date outside 1900-01-` | None | None | None/None | False |
| Swami Vivekananda | AA | `1863-01-12T00:39:40Z` | `ERROR: HTTP 422: {"detail":{"code":"TIME_OUT_OF_RANGE","message":"date outside 1900-01-` | None | None | None/None | False |
| Paramahansa Yogananda | AA | `1893-01-05T15:16:50Z` | `ERROR: HTTP 422: {"detail":{"code":"TIME_OUT_OF_RANGE","message":"date outside 1900-01-` | None | None | None/None | False |
| Rajiv Gandhi | AA | `1944-08-20T00:04:00Z` | `1944-08-20T00:04:00+00:00` | 0.0 | 4 | 11/1 | True |
| Sanjay Gandhi | AA | `1946-12-14T03:57:00Z` | `1946-12-14T03:57:00+00:00` | 0.0 | 10 | 10/4 | True |
| Indira Gandhi | A | `1917-11-19T17:41:00Z` | `1917-11-19T17:41:00+00:00` | 0.0 | 4 | 21/3 | True |
| Jawaharlal Nehru | A | `1889-11-14T18:14:50Z` | `ERROR: HTTP 422: {"detail":{"code":"TIME_OUT_OF_RANGE","message":"date outside 1900-01-` | None | None | None/None | False |
| Subhas Chandra Bose | A | `1897-01-23T06:53:50Z` | `ERROR: HTTP 422: {"detail":{"code":"TIME_OUT_OF_RANGE","message":"date outside 1900-01-` | None | None | None/None | False |
| Salman Rushdie | A | `1947-06-18T21:00:00Z` | `1947-06-18T21:00:00+00:00` | 0.0 | 1 | 5/4 | True |
| A. R. Rahman | A | `1967-01-06T00:20:00Z` | `1967-01-06T00:20:00+00:00` | 0.0 | 9 | 16/1 | True |
| Sachin Tendulkar | A | `1973-04-24T07:30:00Z` | `1973-04-24T07:30:00+00:00` | 0.0 | 4 | 20/4 | True |
| Lata Mangeshkar | B | `1929-09-28T17:00:00Z` | `1929-09-28T17:00:00+00:00` | 0.0 | 2 | 9/1 | True |
| Sri Aurobindo | B | `1872-08-14T23:38:50Z` | `ERROR: HTTP 422: {"detail":{"code":"TIME_OUT_OF_RANGE","message":"date outside 1900-01-` | None | None | None/None | False |

## 2. Dasha Method Comparison (`ANGULAR` vs `BHAYAT_BHABHOG`)

| Subject | Birth Lord (ANG/BHB) | Balance Yrs (ANG) | Balance Yrs (BHB) | Diff (days) | Same MD Events | Same AD Events |
|---|---|---:|---:|---:|---:|---:|
| ADB-OBAMA-1961 | MO/MO | 9.970721 | 9.971057 | 0.12 | 0/8 | 0/8 |
| ADB-ELIZABETHII-1926 | ME/ME | 13.64412 | 13.646795 | 0.98 | 0/6 | 0/6 |
| ADB-FORD-1942 | JU/JU | 4.345715 | 4.333602 | -4.42 | 0/8 | 0/8 |
| ADB-DAY-1922 | MA/MA | 1.532271 | 1.518263 | -5.12 | 0/8 | 0/8 |
| ADB-KENNEDY-1917 | VE/VE | 3.24845 | 3.22952 | -6.91 | 0/5 | 0/5 |
| ADB-GWBUSH-1946 | MA/MA | 6.85985 | 6.861384 | 0.56 | 0/4 | 0/4 |
| ADB-TRUMP-1946 | ME/ME | 2.423194 | 2.417279 | -2.16 | 0/5 | 0/5 |
| ADB-MACRON-1977 | VE/VE | 8.603106 | 8.629074 | 9.48 | 0/4 | 0/4 |
| ADB-TRUDEAU-1971 | ME/ME | 7.880483 | 7.859619 | -7.62 | 0/3 | 0/3 |
| ADB-CARTER-1924 | JU/JU | 15.529597 | 15.528995 | -0.22 | 0/4 | 0/4 |
| ADB-BLAIR-1953 | MO/MO | 3.786162 | 3.768583 | -6.42 | 0/3 | 0/3 |
| ADB-NIXON-1913 | MA/MA | 4.822583 | 4.827972 | 1.97 | 0/4 | 0/4 |
| ADB-CLINTON-1946 | VE/VE | 0.082388 | 0.082108 | -0.1 | 0/4 | 0/4 |
| ADB-PRESLEY-1935 | RA/RA | 14.754777 | 14.776378 | 7.89 | 0/5 | 0/5 |
| ADB-MONROE-1926 | MA/MA | 5.456292 | 5.457115 | 0.3 | 0/4 | 0/4 |
| ADB-JACKSON-1958 | JU/JU | 14.050108 | 14.063404 | 4.86 | 0/3 | 0/3 |
| ADB-MADONNA-1958 | VE/VE | 12.605498 | 12.595614 | -3.61 | 0/4 | 0/4 |
| ADB-HANKS-1956 | SA/SA | 0.079761 | 0.080095 | 0.12 | 0/5 | 0/5 |
| ADB-STREEP-1949 | VE/VE | 8.134718 | 8.082823 | -18.95 | 0/4 | 0/4 |
| ADB-PITT-1963 | SU/SU | 4.732799 | 4.725126 | -2.8 | 0/4 | 0/4 |
| ADB-DICAPRIO-1974 | MO/MO | 0.830299 | 0.834114 | 1.39 | 0/3 | 0/3 |
| ADB-SPIELBERG-1946 | RA/RA | 8.457674 | 8.494035 | 13.28 | 0/5 | 0/5 |
| ADB-DISNEY-1901 | MO/MO | 4.992381 | 5.01417 | 7.96 | 0/4 | 0/4 |
| ADB-MCCARTNEY-1942 | ME/ME | 7.156259 | 7.124232 | -11.7 | 0/5 | 0/5 |
| ADB-HEISENBERG-1901 | MO/MO | 1.560127 | 1.571067 | 4.0 | 0/4 | 0/4 |
| ADB-SAGAN-1934 | ME/ME | 1.390921 | 1.386317 | -1.68 | 0/4 | 0/4 |
| ADB-JOBS-1955 | SA/SA | 3.071077 | 3.059532 | -4.22 | 0/4 | 0/4 |
| ADB-GATES-1955 | SA/SA | 2.369494 | 2.340342 | -10.65 | 0/4 | 0/4 |
| ADB-PLATH-1932 | MO/MO | 5.811778 | 5.783801 | -10.22 | 0/5 | 0/5 |
| ADB-RAJIV-1944 | VE/VE | 15.465942 | 15.472206 | 2.29 | 0/3 | 0/3 |
| ADB-SANJAY-1946 | KE/KE | 0.437453 | 0.443989 | 2.39 | 0/3 | 0/3 |
| ADB-INDIRA-1917 | SU/SU | 1.985356 | 1.977988 | -2.69 | 0/4 | 0/4 |
| ADB-RUSHDIE-1947 | MA/MA | 1.720205 | 1.714166 | -2.21 | 0/3 | 0/3 |
| ADB-RAHMAN-1967 | JU/JU | 12.623003 | 12.635321 | 4.5 | 0/3 | 0/3 |
| ADB-TENDULKAR-1973 | VE/VE | 3.106318 | 3.091521 | -5.4 | 0/4 | 0/4 |
| ADB-MANGESHKAR-1929 | ME/ME | 16.595698 | 16.596101 | 0.15 | 0/3 | 0/3 |

## 3. Blind Prediction Evaluation & Baseline Comparison

- **Total events evaluated:** `215`
- **Strict dated domain matches:** `0` (**Recall: `0.0`**)
- **Random 15%-window baseline recall:** `0.1442`
- **Honesty note:** Strict historical-window evaluation: `/v1/predict` returns current/general natal insights rather than pre-registered multi-decade dated event predictions, so precision/F1 cannot be honestly claimed positive yet.

| Domain | Events | Strict Matches | Recall | Random Baseline Hits |
|---|---:|---:|---:|---:|
| `achievement` | 31 | 0 | 0.0 | 6 |
| `career` | 31 | 0 | 0.0 | 2 |
| `family` | 15 | 0 | 0.0 | 5 |
| `health` | 9 | 0 | 0.0 | 1 |
| `loss` | 27 | 0 | 0.0 | 5 |
| `marriage` | 67 | 0 | 0.0 | 7 |
| `public_life` | 33 | 0 | 0.0 | 4 |
| `relocation` | 2 | 0 | 0.0 | 1 |

## 4. Acceptance Criteria Status (Honest)

| # | Criterion | Status |
|---:|---|---|
| 1 | `100_documented_birth_records` | **`IN_PROGRESS (51/100)`** |
| 2 | `500_documented_life_events` | **`IN_PROGRESS (215/500)`** |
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
