# Predictive Accuracy Report — ParasharChakshu

## 1. Honest Empirical Status

- **Calculation Accuracy:** Astronomical positions match Swiss Ephemeris within `0.1–1.6"` (verified across benchmark subjects and polar edge cases).
- **Rule Eligibility Gate:** `0 / 8,082` rules currently pass strict SME + `chapter:verse` approval (`sme_approved_scoring_rules = 0`). Unverified rules never alter numerical domain scores (`affects_score = False`).
- **Empirical Timing Lift:** Earlier independent validation (`36`-subject benchmark with fixed flattened dasha parser and 5,000-resample subject-clustered bootstrap, plus `1,748`-sample frozen marriage timing pilot) did **not** demonstrate positive out-of-sample predictive lift over baseline. Accordingly, ParasharChakshu withholds unsupported exact-date event claims and clearly labels all conditional readings as `UNVERIFIED` / `DERIVED_CLASSICAL`.
