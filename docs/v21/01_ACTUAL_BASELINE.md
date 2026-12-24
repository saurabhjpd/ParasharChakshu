# V21 Actual Baseline Audit (`c802150c73bacbcafb84694be7f85f74b26b09d3`)

- **Complete repo pytest baseline (1,314 collected):** **`1,313 passed, 1 failed, 0 skipped`** (`docs/v21/evidence/baseline-pytest.xml`).
  - *Note:* The prior V20 claim of "213 tests" covered only 16.2% of the repository suite!
  - *Pre-existing failing test:* `tests/test_master_m4.py::test_m4_api_endpoints_and_extended_pdf` crashed with `EphemerisRangeError` for 2026 newborn charts because `compute_sadesati_windows` extrapolated past DE440s `2053` limit.
- **Standalone / Disconnected V14–V20 Claim:** `pipeline_v20.py`, `unified_synthesis.py`, `conflict_reconciler.py`, `validation_calibration.py`, and `bilingual_synthesis.py` had **0 callers** in `src/parashar/api/` at `c802150`.
- **V13 Contribution Inflation:** `487 / 487` domain change relied on metadata lists (`cross_domain_context`, `neutral_modifier_context`) rather than material prediction changes.
- **Historical Validation Reality:** `36` subjects / `156` events (`hit_rate_lift: +0.0425`, `mean_score_lift: -0.01`) + First Marriage Pilot (`-2.56 pp`, `REJECT`). **80% accuracy claim is UNSUPPORTED.**
