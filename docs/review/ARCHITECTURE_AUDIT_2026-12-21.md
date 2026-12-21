# Final Independent Architecture Audit — ParasharChakshu

- **Date:** 2026-12-21
- **Inspected Commit:** `c51bc16bfc7dde87face5fa4df018938ba2e76bd`
- **Verdict:** **`APPROVE WITH CHANGES`** (Reject Match-All 8,082-rule weighted vote; approve temporal fixes, recurring Yogini/Chara fixes, holdout isolation, separate natal vs timing scores, and independent evidence-family aggregation.)

## Key Findings Recorded

| Area | Finding | Priority | Status |
|---|---|---|---|
| `as_of_utc` consistency | `app.py` used `datetime.now(UTC).year` for `cur_yr`/`age_yrs` even on historical `as_of_utc` calls; `predictor.py` defaulted `target_utc = as_of_utc or k.birth_utc` instead of current UTC; aware offsets need `.astimezone(UTC)` normalization. | **P0** | Done (Phase 1) |
| Yogini Dasha 36-yr cycle | `build_yogini_dasha()` only generated 1 cycle (36 years) and `predict_comprehensive()` silently fell back to `yogini[0]` for dates beyond age 36. | **P0** | Done (Phase 1) |
| Chara Dasha fallback | `chara_dasha()` generated 1 cycle and lookup silently fell back to `chara[0]` if out of range. | **P0** | Done (Phase 1) |
| Holdout isolation | `validation_suite/run_validation.py` defined `calibration` (27) and `holdout` (9) but pooled them together when reporting performance. Year-only events used `T12:00:00Z` on Jan 1. | **P0** | Done (Phase 1) |
| Match-All 8,082 rules | **REJECTED.** Unique ID != unique astrological principle. 60% of bundle is legacy prose, 1,826 connective rules are `GENERATED_UNCITED`, 819 BPHS wave rules are prose-only. Double-counting, correlation bias, and source-volume bias would corrupt scoring. | **Decision** | Accepted |
| Natal vs Timing formula | `S = N * (0.75 + 0.25 * T)` compresses timing into `[0.75N, 1.00N]`, explaining why mean event (`66.41`) ≈ mean control (`66.50`). Global `yoga_bonus` lifts every domain. `_lord_rel()` measures relevance, not support vs caution. | **P1** | Done (Phase 2) |
| Tier-A gate mismatch | `schema.apply_tier_gate()` vs `bphs_gate.py` (0/268 compliant with strict `chapter:verse` + `sme_reviewed=true`). Must unify before using tier as numerical weight. | **P1** | Done (Phase 2) |
| `evaluate_synthesis_rules` | Runs without birth-time confidence map (`STABLE` default). | **P1** | Done (Phase 2) |
| Benchmark metrics | Add within-subject percentile rank, age-matched comparisons, subject-clustered bootstrap ROC-AUC, and ablation `M0..M4`. | **P1** | Done (Phase 2) |
| Evidence → Narrative | Connect validated, deduplicated, confidence-qualified evidence to `yearly_narrative.py`. | **P2** | Done (Phase 3) |

## Phased Implementation Plan

1. **Phase 1 — Time Correctness & Trustworthy Benchmark:**
   - Single normalized UTC `prediction_instant` in `app.py` and `predictor.py` (default = current UTC when omitted).
   - Recurring multi-cycle `build_yogini_dasha()` + accurate active-period lookup (no silent `yogini[0]` fallback).
   - Multi-cycle / explicit `None` out-of-range handling for `chara_dasha()` (no silent `chara[0]` fallback).
   - Separate `calibration` (27) and `holdout` (9) reporting + within-subject percentile + year-precision handling in `validation_suite/run_validation.py`.
2. **Phase 2 — Validated Independent Evidence Aggregation:**
   - Extend existing declarative `schema.py` / `corpus.py` / `ranker.py` (do NOT build a competing Match-All engine).
   - Only score machine-readable, domain-mapped, polarity-tagged, strictly reviewed rules; cap contribution per evidence family.
   - Separate `natal_score` and `timing_activation_score` (`support`, `caution`, `cancellation`, `confidence`).
3. **Phase 3 — Evidence-Backed Annual Narratives:**
   - Feed winning independent claims + citations + cancellations into `yearly_narrative.py`.
