# ParasharChakshu — Audit Remediation Sprint Report (Deliverables 1–9)

**Branch:** `fix/audit-remediation-sprint` (based on `main` at `a52ac2f`)  
**Date:** 2026-12-08

---

## 1. Remediation Summary (Priority 1–6)
- **No knowledge-bank inflation:** Kept the exact `513` natal rules; fixed defective conditions, added centralized enum validation, and upgraded ranking/judgement/specialist engines.
- **Earlier Exit-Code-1 Root-Cause Investigation:**
  - `task-2289` failed with `RuleError: ENUM_VALUE: graha.ma.combust.state: invalid enum value(s) ['YES']; allowed=('NO', 'MODERATE', 'DEEP')`. Inspection of `evidence.py:96` showed `combust_map[pid]["state"]` emits `"YES"` or `"NO"` (`"YES" if severity > 0.0 else "NO"`), while `rules_brihat_jataka.json` (`R-BJ-0006`, `R-BJ-0009`) and `rules_hora_sara.json` (`R-HS-0004`) checked `"CLEAR"`. Both were reconciled: `FACT_ENUMS["combust.state"] = ("NO", "YES")` in `schema.py`, and `"CLEAR"` -> `"NO"` in those 3 rules. This was a **genuine data/contract defect**, not a flaky test.

## 2. Corrected Fact-Key Contracts (`schema.py`, `evidence.py`, `corpus.py`)
- Centralized `FACT_ENUMS` in `src/parashar/knowledge/schema.py` validates `combust.state` (`NO`, `YES`), `motion.state` (`DIRECT`, `RETROGRADE`), `functional_nature` (`YOGAKARAKA`, `BENEFIC`, `NEUTRAL`, `MALEFIC`), `bala_tier` (`STRONG`, `MODERATE`, `WEAK`), `baladi`, `jagradadi`, `deeptadi`, `paksha`, `yuddha_result`, and `house_ownership_profile` at `parse_rule()` load time.
- Added `RULE_ROLES = ("FACT", "EVIDENCE", "INTERPRETATION", "SYNTHESIS")` on `Rule`.

## 3. Dasha Functional-Role Implementation (`rules_bphs.json`, `corpus.py`)
- Added `dasha.maha_lord.functional_nature` in `DEFAULT_REGISTRY` and `facts_from_chart_data()`.
- Updated `R-BPHS-0013` and `R-BPHS-0014` (`rules_bphs.json`) to require `dasha.maha_lord.functional_nature in ["YOGAKARAKA", "BENEFIC"]` and `== "MALEFIC"` respectively, eliminating unconditional natural-planet Dasha assumptions.

## 4. Confidence-Gating & Top-N Diversity (`ranker.py`, `app.py`)
- `rank_statements()` now filters out `rule_role in ("FACT", "EVIDENCE")` before Top-N selection.
- `_required_confidence_keys()` gates `R-VAR-*` and `d9`/`d10`/`d60` facts when stability falls below cutoff (`< 0.85` for D9/D10, `< 0.95` for D60).
- Added per-prefix cap (`max 2` from `R-JAI-*` / `R-SYN-*` in Top-8) to prevent `R-JAI-0005`/`R-SYN-0007` from crowding out chart-specific rules.
- `_build_pdf_bytes()` in `app.py` now passes `confidence_map` into `evaluate_ranked_knowledge_bank`.

## 5. Graha Yuddha, Paksha, Dispositor, Badhakesh & Parivartana (`strength.py`, `evidence.py`)
- `compute_graha_yuddha(planets)`: detects `<= 1.0°` war among `MA, ME, JU, VE, SA` without duplicating Shadbala.
- `moon_paksha(su_lon, mo_lon)`: `SHUKLA_STRONG`, `SHUKLA_EARLY`, `KRISHNA_EARLY`, `KRISHNA_DARK`.
- `compute_dispositor_graph(planets)`: sign-dispositor house & dignity, Nakshatra-lord house, and cycle detection (`dispositor_cycle`).
- `compute_badhakesh(asc_sign, planets)`: Chara (11th), Sthira (9th), Dwiswabhava (7th).
- `detect_parivartana(asc_sign, planets)`: `MAHA`, `KHALA`, and `DAINYA` classification.

## 6. Connected Evaluators, Domain Models & Specialist Engines
- `src/parashar/astrocore/judgement_eval.py`: `evaluate_graha_connected`, `evaluate_bhava_connected`, `evaluate_dasha_connected`, `evaluate_divisional_confirmation`, and `evaluate_domain_evidence` (Career: employment/business/practice/foreign; Wealth: earning/accumulation/assets/drain; Marriage: promise/compatibility/maintenance/timing — all retaining supporting & opposing evidence). Wired into `decision.py`.
- `src/parashar/astrocore/prasna.py` & `varshaphal.py`: Decoupled `evaluate_prasna` (`POST /v1/prasna/evaluate`) and `evaluate_tajika_varshaphal` (`POST /v1/varshaphal/evaluate`).

## 7. Before / After Adversarial Results (6 Charts, ±15m Confidence-Gated)

| Chart | Before (Audit Baseline) | After (Remediated) |
|---|---|---|
| **C1 Delhi 1990** | `R-BJ-0006/0009`, `R-HS-0004` dead (`CLEAR` bug) | `R-HS-0004` fires & ranks #2; `Paksha=KRISHNA_EARLY`, `Badhakesh=VE` |
| **C2 Aries 1990** | `R-BJ-0005` (D10) ranked Top 4 despite `D10=0.32` | `R-BJ-0005` suppressed by confidence gate; `R-SUBJ-0001` surfaced |
| **C3 Libra 1988** | Lagna at `2.02°` (`L=0.78`) still emitted Top 4 | Cleanly suppressed (`[]`) due to `L < 0.80`; `Dainya` Parivartana detected |
| **C4 Taurus 1995** | `R-BPHS-0013` treated JU MD unconditionally good | `Paksha=SHUKLA_STRONG`, `Badhakesh=SA`, `R-HS-0004` fires |
| **C5 Pisces 1991** | `R-JAI-0005` dominated Top 4 | `R-BJ-0009` fires; `R-JAI` capped |
| **C6 Aquarius 1993** | `R-VAR-0005` (D10) ranked Top 4 despite `D10=0.32` | `R-VAR-0005` suppressed; `R-BJ-0006` & `R-HS-0004` fire |

## 8. Regression & CI Verification
- `ruff format --check src tests` & `ruff check src tests`: 92 files, 0 issues.
- `mypy src`: 0 issues across 59 source files.
- `PYTHONPATH=src lint-imports`: `Layered architecture (NFR-601, NFR-602) KEPT` (59 files, 178 dependencies).
- `pytest -q`: **34 passed** in 66.56s (`test_remediation_sprint.py` + all existing suites).
