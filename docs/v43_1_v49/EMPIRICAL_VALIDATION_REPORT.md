# V49 Empirical Validation Report (Recovered Benchmarks)

Both previously referenced empirical validation benchmarks were **recovered intact** in `validation_suite/` and reproduced cleanly:

## 1. First Marriage Year Pilot (`validation_suite/first_marriage/`)
- Eligible A/AA births: **`19`** · Scored: **`16`** (`3` excluded: P10/P19 outside horizon, P18 conflicting years)
- Annual rows: **`437`** · Quarterly snapshots: **`1,748`**
- Age baseline mean percentile: **`70.31`** (`6/16` top-3)
- Combined model mean percentile: **`67.76`** (`4/16` top-3)
- **`combined_minus_age_pp`: `-2.56` (`95% CI [-9.38, 4.55]`, `better=7, tied=0, worse=9`, `decision="REJECT"`)**

## 2. 36-Subject Historical Benchmark (`validation_suite/`)
- Subjects: **`36`** (`27` calibration / `9` holdout)
- Documented events: **`156`** (`141` mapped/scored, `15` unmapped excluded)
- Calibration ROC AUC: **`0.5045`** (M1 natal+timing) · **`0.5207`** (M2 timing-only)

**Honest conclusion:** Empirical predictive improvement over baselines is **NOT YET DEMONSTRATED**. Production scoring remains disabled for all rules (`0 / 10,667` approved).
