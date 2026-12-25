# V43.1–V49 Classical Predictive Completion — CEO Acceptance Report

- **Branch:** `codex/v43-1-v49-classical-predictive-completion` (from `d43d540`)
- **Baseline release (untouched):** `v36.0.0` (`is_active=TRUE`, `10,632` rules)
- **Candidate release (immutable research-only):** `v45_candidate_01` (`is_active=FALSE`, **`35` brand-new Sanskrit-derived rules**, `35` bilingual atomic outcomes, `scoring_eligibility=FALSE`, `expert_review_status='PENDING'`)
- **Final Status:** **`PARTIALLY_COMPLETE`**

## Key Verified Deliverables in This Phase
1. **V43.1 `POST /v1/kundali/dasha-reading` & Fixed-Instant Parity:**
   - Root cause of earlier `422` resolved: route requires query param `as_of_utc`.
   - Verified **`200 OK`** across **`json`, `postgres`, and `shadow`** at both `2026-07-04T06:30:00Z` (`12:00 IST`) and `2026-07-04T06:39:00Z` (`12:09 IST`): **`eq_jp=True`, `eq_js=True`**, `md=JU ad=ME pd=MA status=DERIVED_CLASSICAL groups=4 title_hi=गुरु / बुध / मंगल` (`187.0ms` on PostgreSQL).
   - `POST /v1/kundali/predict?as_of_utc=2026-07-04T06:30:00Z`: **`exact_equal=True`** across `json`, `postgres`, and `shadow`.
2. **V43.1 `specialist_engine.py` Complete Audit:**
   - Audited all 383 lines: zero `.jsonl` reads; cleanly categorized into `SPECIALIST` (`rules_prasna/muhurta/tajika/samhita.json`), `EXPERIMENTAL` (`rules_kp_nadi.json`, opt-in), `MIXED` (`connective_rules_*.json`), and `LEGACY` (`legacy_imported_corpus.json.gz`, isolated).
3. **V44.1 All 30 `UNSUPPORTED_LEGACY` Rules Mapped + Typed Nature Engine:**
   - Every single rule (`BR1–BR3`, 26 `DD*`, `SC2`) individually traced to its original `raw_when` string and PDF page.
   - Found structured conjunction counterpart `BR-LE-01` for `BR1–BR3` in `.local-books/v29_v35/br_12_ascendants.json`.
   - Added [planetary_nature_v44.py](file:///tmp/pc_v36/src/parashar/knowledge/planetary_nature_v44.py) implementing all **9 explicit typed concepts** (`NATURAL_BENEFIC`, `NATURAL_MALEFIC`, `FUNCTIONAL_BENEFIC`, `FUNCTIONAL_MALEFIC`, `FUNCTIONAL_NEUTRAL`, `YOGAKARAKA`, `MARAKA`, `CONDITIONAL_BENEFIC`, `CONDITIONAL_MALEFIC`) without conflating natural and functional nature.
4. **V45 Sanskrit-to-Rule Conversion (Batch 1 Complete — 35 New Executable Draft Rules):**
   - `ph_ch15_bhava_chinta.json`: **10** rules from Phaladeepika Adhyaya 15 (vv. 1, 2, 3, 4, 5, 9, 12, 13, 18, 19)
   - `uk_k1_ch6_dashas.json`: **18** rules from Uttara Kalamrita Kanda I Ch. 6 (vv. 6–14, all 9 planets × positive/negative)
   - `sc_ch13_dashas_avasthas.json`: **7** rules from Sarvartha Chintamani Adhyaya 13 (vv. 1–5, exalted/Arohini/Avarohini/debilitated D9)
   - All **35** rules persisted via [load_v45_candidate_batch.py](file:///tmp/pc_v36/scripts/v43_1_v49/load_v45_candidate_batch.py) into immutable candidate release **`v45_candidate_01`**.
5. **V49.1 Empirical Benchmark Recovery (SUCCESS — Honest Negative Results Preserved):**
   - **36-subject benchmark (`validation_suite/`):** `36` subjects, `156` documented events (`141` mapped/scored), `calibration` ROC AUC **`0.5045`** (M1) / **`0.5207`** (M2).
   - **First marriage year pilot (`validation_suite/first_marriage/`):** `19` eligible A/AA births, `16` scored, `437` annual rows, `1,748` quarterly snapshots, **`-2.56 pp`** vs age baseline (`95% CI [-9.38, 4.55]`, `decision="REJECT"`). All 12 tests in `tests/test_first_marriage_validation.py` **PASS**.

## Remaining Open Work
- **3,041 remaining Sanskrit verses** across SC (1,935), PH (841), and UK (265) to convert in subsequent resumable batches into `v45_candidate_*`.
- **SME policy sign-off** on `ad.nature` (8 rules: `DD1, DD2, DD3, DD7, DD9, DD11, DD13, DD16`), nodal benefic/malefic policy (`DD20, DD22, DD58`), and Shadbala cutoff (`DD46, DD63, SC2`).
- **Playwright** is not installed locally (Google Chrome `/usr/bin/google-chrome` is available for headless capture).
- **Human expert approval:** `0 / 10,667` rules (`scoring_eligibility = FALSE`).
- **100+ subject independent empirical dataset:** Still needed (currently `36` + `19` recovered subjects).
