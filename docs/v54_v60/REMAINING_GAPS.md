# V54–V60 Remaining Gaps

Overall status: **`PARTIALLY_COMPLETE`**.

## 1. Remaining UNKNOWN Candidate Rules (Ranchi 12:00 IST)

- **V53 baseline:** `792` UNKNOWN
- **V60 verified (`60c11df`):** `682` UNKNOWN (`−110` resolved)
- **Current branch (`codex/v60-independent-review`):** `674` UNKNOWN (`−118` resolved total, `0` new UNKNOWN, `0` INVALID)
  - Newly resolved via exact canonical facts: `transit.dasha_lord_combust` (using `is_combust` on live ephemeris positions & speed), `dasha.md_lord.shadbala_tier` (`FULL>=1.0x`, `MEDIUM>=0.75x`, `LOW<0.75x` from real Shadbala), and `MO.is_full` (exact Purnima tithi `168°–180°`).
- **Remaining missing fact keys:** see `FACT_REGISTRY.json` and `WORK_QUEUE.jsonl`.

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
