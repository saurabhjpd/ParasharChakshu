# Independent Validation Summary — ParasharChakshu

1. **Dasha Parser & Bootstrap:** `validation_suite/run_validation.py` uses flattened `periods` (`level == 1, 2, 3`) and 5,000-resample subject-clustered bootstrap without tuning on holdout subjects.
2. **Strict Fail-Closed Gates:**
   - `schema.is_scoring_eligible()` rejects string `"false"`, `1`, `0`, `None`, and requires `sme_reviewed is True` + full SME provenance + `chapter:verse` locator.
   - `evidence.py` requires `formed is True` and exact `YOGA_DOMAIN_ALLOWLIST` IDs.
3. **Birth-Time Sensitivity Gate:** `dasha_reading()` automatically withholds conditional MD/AD interpretations (`status="UNSTABLE"`) whenever Lagna or active AD flips within `birth_time_interval_minutes`.
