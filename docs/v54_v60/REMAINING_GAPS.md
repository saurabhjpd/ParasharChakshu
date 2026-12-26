# V54–V60 Remaining Gaps

Overall status: **`PARTIALLY_COMPLETE`**.

## 1. Remaining UNKNOWN Candidate Rules (Ranchi 12:00 IST)

- **V53 baseline:** `792` UNKNOWN
- **V60 verified (`60c11df`):** `682` UNKNOWN (`−110` resolved, `0` new UNKNOWN, `0` INVALID)
- **Distinct missing fact keys:** `1,040` (see `FACT_REGISTRY.json` and `WORK_QUEUE.jsonl`)
- Top remaining keys include `disease_indicator.planet` (8), `tenth_lord_anchor.d9_lord` (8), `tenth_lord_from_strongest.navamsha_lord` (7), `unresolved.prose_exception` (7), `bhava_lord.house_from_lagna` (6), `transit.sign_navamsha_or_trine_of` (6), `transit.sign_or_trine_of` (6).

## 2. Independent Classical Source Review

- D60 classifications, divisional dignity counting, Avastha precedence, and `374` `sources.ambiguities` rows require independent scholarly review against the original scans.
- Earlier `d5ba56d` heuristic classification of `632` remaining UNKNOWNs is superseded and archived under `docs/v54_v60/archive/d5ba56d/`.

## 3. Expert Approval & Scoring Gate

- `expert_approved_rules`: **`0`**
- `scoring_eligible_rules`: **`0`**
- All candidate releases (`v45_*`, `v51_*`, `v52_*`, `v53_legacy_*`, `v60_*`) remain `is_active=FALSE` and excluded from production scoring.

## 4. Empirical Predictive Accuracy

- **First marriage pilot:** `−2.56 pp` vs age baseline (`95% CI [-9.38, 4.55]`, `decision="REJECT"`).
- **36-subject benchmark:** calibration ROC AUC `0.5045` (M1) / `0.5207` (M2).
- Empirical superiority over simple baselines remains **unproven**.
