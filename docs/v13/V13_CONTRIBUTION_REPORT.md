# V13 Predictive Contribution Report

- **Branch:** `feature/v13-predictive-contribution`
- **Base commit (local `develop`):** `cf84dc7`
- **Core question answered:** *Why did only `34 / 487` tested rules change measured judgements?*

## Root Causes Found (Exact Counts)

1. **`event_keys` bottleneck (`34 / 487` explicit):** `event_models.py` intentionally filters event-specific evidence by `event_keys`, so **453 / 487** executable clauses could never change event outputs (correct to prevent false event spillover, but domain-level balance was hidden from events).
2. **`general` domain drop (`159` outcomes):** `domain_judgement.py` only checked the 15 named domain aliases, silently dropping all **`159`** `"general"`-domain outcomes (Shadbala, Avasthas, Nabhasa, Functional Nature, Neecha Bhanga, Bhava 3).
3. **Coarse 4-value confidence collapse:** Once 1 `SUPPORT` and 1 `CAUTION` rule matched a domain, every subsequent rule produced **zero** change in `confidence` or `conflict_type`.
4. **Ignored `MIXED` & `NEUTRAL` modifier rows:** `3` `MIXED` outcomes and `1` non-Baladi `NEUTRAL` aspect modifier (`V11A-GDR-C01`) were silently skipped.

## Fixes Implemented (Zero Fake Scores, Zero Fake Event Spillover)

- **`src/parashar/decision_intelligence/domain_judgement.py`:**
  - Added per-domain `evidence_balance` (`support_count`, `caution_count`, `mixed_count`, `net_evidence_delta`, `balance_tier`, `affects_score: False`).
  - Added `mixed_evidence` tracking.
  - Added `cross_domain_context`, `neutral_modifier_context`, and `rule_contribution_summary` so `general` and `NEUTRAL` rows are explicitly surfaced instead of dropped.
- **`src/parashar/decision_intelligence/event_models.py`:**
  - Added `supporting_domain_evidence_summary` on every event propagating source domains' exact `support_count`, `caution_count`, `mixed_count`, `net_evidence_delta`, and `balance_tier` while keeping `event_keys` strictly gated (`changed_event_explicit_key = 34` — zero fake spillover!).
- **Independent guard & tests:** `scripts/verify_v13_contribution.py` and `tests/test_v13_contribution.py`.

## Before → After (End-to-End 487-Clause Ablation)

| Metric | Before V13 | After V13 |
| --- | ---: | ---: |
| Positive-matched executable clauses | 487 / 487 | **487 / 487** |
| Clauses changing `domain_judgement` | 34 / 487 | **487 / 487** (`100%`) |
| Clauses changing `event_models` | 34 / 487 | **328 / 487** (`67.4%`) |
| Explicit `event_keys` triggers (strict, no spillover) | 34 / 487 | **34 / 487** (honestly preserved) |
| Cross-domain `general` directional clauses surfaced | 0 | **120** |
| Neutral Baladi capacity clauses surfaced | 35 | **35** |
| Unaccounted active clauses | — | **0** |

## Verification & Honest Gates

- `scripts/verify_v13_contribution.py`: `READY_FOR_INDEPENDENT_REVIEW`, `failures: []` (`docs/v13/evidence/v13_487_contribution_audit.json`).
- Pytest: **`207 passed in 3.59s`** (`docs/v13/evidence/pytest-results.xml`).
- `ruff check`, `mypy` (2 files, 0 errors), `lint-imports` (`1 kept, 0 broken`, 116 files / 321 deps), `git diff --check`: all green.
- **Still honestly open:** Human SME approvals (**0**), empirical predictive lift (**`NOT MEASURED`** — requires V18 independent historical validation on 100+ documented individuals). **An 80% accuracy claim remains unsupported until V18 proves it out-of-sample.**
