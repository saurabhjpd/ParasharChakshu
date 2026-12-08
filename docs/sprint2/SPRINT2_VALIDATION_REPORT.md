# ParasharChakshu — Sprint 2: Predictive Integrity & Expert Validation Report

**Branch:** `feat/sprint2-predictive-integrity`  
**Date:** 2026-12-08  
**Knowledge Bank Rule Count:** `513` natal rules (unchanged; zero rule inflation)

---

## 1. Branch Review & Fact-Contract Validation (Objectives 1 & 2)

Inspected the Sprint 1 remediation diff (`a52ac2f..7b75636`, 15 files, +957/-36 lines) directly against live code:

1. **Combustion Fact Contract (`evidence.py`, `schema.py`, `corpus.py`):**
   - **Verified & Upgraded:** `combustion_metrics()` now emits all three requested representations:
     - `graha.<pk>.combust.is_combust` (`bool`: `True`/`False`)
     - `graha.<pk>.combust.severity_class` (`"NONE" | "MILD" | "MODERATE" | "DEEP"`, validated by `FACT_ENUMS`)
     - `graha.<pk>.combust.severity` (`float` in `[0.0, 1.0]`)
     - Backwards-compatible `graha.<pk>.combust.state` (`"NO" | "YES"`).
2. **Dispositor Cycle Bug Fixed (`strength.py:485`):**
   - **Defect Found & Fixed:** `compute_dispositor_graph()` previously set `in_cycle = cur == pid or cur != ...`, which falsely marked upstream planets pointing *into* a mutual exchange as `dispositor_cycle=True`. Corrected to `in_cycle = cur == pid`.
3. **Active Mahadasha Functional Role in Predictor (`predictor.py:320`):**
   - **Defect Found & Fixed:** `dasha.maha_lord` and `dasha.maha_lord.functional_nature` were emitted in `corpus.py:facts_from_chart_data`, but missing from `predictor.py`'s `normalized_facts`. Now emitted in both.

---

## 2. Classical Calculation Verification & Remaining Defect Register

| Feature | Classical Rule & Lineage | Calculation vs. Approximation | Status |
|---|---|---|---|
| **Graha Yuddha** | BPHS / Surya Siddhanta (`<= 1°`, `MA/ME/JU/VE/SA`) | Exact angular separation; uses ecliptic latitude if present, else **approximation**: Surya Siddhanta brightness order (`VE > JU > MA > ME > SA`) because `kundali.py` does not yet carry ecliptic latitude. | **VERIFIED (Approx noted)** |
| **Moon Paksha** | BPHS Ch. 3 / Phaladeepika | Exact Sun–Moon elongation (`60°–180°` = `SHUKLA_STRONG`, etc.), separate from Shadbala. | **VERIFIED** |
| **Dispositor & Nakshatra-Lord** | BPHS / Sarvartha Chintamani | Sign lordship & 27-Nakshatra Vimshottari lord; cycle detection exact (`cur == pid`). | **VERIFIED** |
| **Badhakesh** | Phaladeepika / Prasna Marga | Chara (11th), Sthira (9th), Dwiswabhava (7th) across all 12 Lagnas. | **VERIFIED** |
| **Parivartana** | Phaladeepika Ch. 6 | `MAHA` (Kendra/Trikona/2/11), `KHALA` (3rd without 6/8/12), `DAINYA` (involving 6/8/12). | **VERIFIED** |
| **D9/D10/D60 Gating** | ParasharChakshu Sensitivity | `ranker.py` suppresses `R-VAR-*` & `d9/d10/d60` facts below stability thresholds (`0.85/0.85/0.95`). | **VERIFIED** |
| **Rule Roles** | Engineering Separation | `FACT` and `EVIDENCE` roles excluded from Top-N predictions in `ranker.py`. | **VERIFIED** |

---

## 3. Prashna & Tajika Capability Verification (Objective 4)

- **`POST /v1/prasna/evaluate` (`astrocore/prasna.py`):** Verified with real ephemeris calculations (`eph.ascendant`, `eph.positions`). Varying query UTC time and location changes `prashna_lagna_sign`, `lagnesh`, `karyesha`, and `ithasala`.
  - **Unsupported (explicitly documented):** Prashna Nimitta (omens), Prashna Marga Ashtamangala/Tambula, and Arudha-number horary prompts.
- **`POST /v1/varshaphal/evaluate` (`astrocore/varshaphal.py`):** Verified exact Solar Return bisection (`varsha_pravesh_jd`), `muntha_sign`, `varshesh`, `mudda_dasha`, and `tajika_yogas`.
  - **Unsupported (explicitly documented):** Full 16 Tajika Sahamas (Punya, Vidya, Vivaha, etc.) and Patayani/Hadda Dasha.

---

## 4. Golden Benchmark Before / After (`tests/golden/reports/sprint2_remediated.json`)

| Metric | `release_462.json` (Before) | `sprint2_remediated.json` (After) | Change |
|---|---:|---:|---|
| **Mean Pairwise Jaccard (< 0.50)** | `0.2747` | **`0.2235`** | **-18.6% cross-chart repetition** |
| **Distinct Evidence Families / Chart** | `9.2` | `9.2` | Maintained |
| **Top-8 Retention (±5 min)** | `0.9556` | `0.9556` | Maintained |
| **Buckets Covered** | `MAIN, QUALIFICATION, TIMING` | `MAIN, QUALIFICATION, TIMING` | Maintained |

*(Note: Human SME blind labels `T12` on the 30-chart Golden Benchmark remain externally gated; expert-supported precision, recall, and P/C/A/T Spearman against human labels will be computed once SME labels are collected.)*

---

## 5. Next Astrologer-Grade Backlog (Objective 6)

1. Expose ecliptic latitude in `EphemerisPort.positions()` so `compute_graha_yuddha` uses exact astronomical latitude without brightness fallback.
2. Wire `evaluate_graha_connected`, `evaluate_bhava_connected`, and `evaluate_dasha_connected` directly into PDF Section 5 & `rules_synthesis` narratives.
3. Add 16 Tajika Sahamas (`varshaphal.py`) and Ashtamangala/Arudha Prashna (`prasna.py`).
4. Collect 3-reviewer blind SME labels on `tests/golden/manifest.json` (`T12`) for P/C/A/T Spearman & NDCG@10 calibration.
