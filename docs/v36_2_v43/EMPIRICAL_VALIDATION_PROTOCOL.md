# V43 Empirical Validation Protocol

- **Minimum Cohort Requirement:** 100+ independently documented historical subjects with verified birth times (Rodden AA/A equivalent) and dated life events.
- **Privacy Rule:** Zero real individuals' birth data may be committed to Git. Store anonymized hashed cohorts outside the repo with explicit provenance.
- **Anti-Leakage Rule:** Prediction logic and weights must be frozen before evaluation against the holdout cohort.
- **Required Metrics:** Per-event precision, recall, F1, Brier score, calibration curve, and comparison against a naive base-rate baseline.
- **Current Cohort Status:** **0 subjects loaded** (`NOT_MEASURED`).
