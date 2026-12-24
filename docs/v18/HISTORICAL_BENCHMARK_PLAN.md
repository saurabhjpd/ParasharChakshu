# V18 — Independent Historical Validation Benchmark Plan

- **Objective:** Measure whether ParasharChakshu predictions outperform a simple base-rate baseline on **100+ lawful Rodden AA/A documented birth records** with independently verified life events.
- **Current status:** `NOT_MEASURED` (0 newly fabricated subjects; **an 80% accuracy claim is unsupported**).
- **Protocol:**
  1. Freeze subject-level split (**60% dev / 40% strict holdout** — never tune rules against holdout).
  2. Pre-register event labels (marriage, career promotion, job change, property acquisition, higher education, foreign relocation, financial gain/pressure) with ±12-month timing windows and matched negative control windows.
  3. Evaluate via `parashar.decision_intelligence.validation_calibration.evaluate_prediction_calibration()` (reports `holdout_sample_size`, `accuracy`, `brier_score`, `baseline_rate`, `lift_vs_baseline`).
  4. Report event-weighted and subject-macro metrics separately alongside abstention rates.
