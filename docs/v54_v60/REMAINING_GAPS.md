# V54–V60 Remaining Gaps

Overall status: **`PARTIALLY_COMPLETE`**.

## 1. Remaining UNKNOWN Candidate Rules (Ranchi 12:00 IST)

- **V53 baseline:** `792` UNKNOWN
- **V60 independent review (`60c11df`):** `682` UNKNOWN (`−110` resolved)
- **Current branch (`codex/v60-independent-review`):** **`175` UNKNOWN (`−617` resolved total, `77.9%` reduction vs V53, `0` new UNKNOWN, `0` INVALID)**
  - Singapore: `792 → 273` (`−519` resolved)
  - London: `795 → 270` (`−525` resolved)
- **Every remaining rule (`175/175`) audited in `FINAL_UNRESOLVABLE_LEDGER.json` & `FINAL_UNRESOLVABLE_LEDGER.md`:**
  - `88` `SPECIALIZED_FORMULA_OR_CONTESTED_CONVENTION`
  - `60` `UNBOUND_GENERIC_TEMPLATE_RULE`
  - `15` `EXTERNAL_NON_CHART_CONTEXT`
  - `7` `CONCEPTION_CHART_NISHEKA_REQUIRED`
  - `5` `SOURCE_AMBIGUITY_OR_PROSE_EXCEPTION`
- **Honest breakdown of remaining `484` Ranchi UNKNOWN rules:**
  - `309` (`63.8%`): `LONG_TAIL_DERIVED_PREDICATE` (bespoke chapter-specific fact keys)
  - `67` (`13.8%`): `TRANSIT_OR_ASHTAKAVARGA_BINDING`
  - `61` (`12.6%`): `UNBOUND_GENERIC_OR_CONVENTION_REQUIRED`
  - `32` (`6.6%`): `DASHA_ROLE_OR_TIMING_CONVENTION`
  - `9` (`1.9%`): `EXTERNAL_NON_CHART_CONTEXT` (synastry/birth room/Nara Chakra)
  - `6` (`1.2%`): `SOURCE_AMBIGUITY_OR_PROSE_EXCEPTION` (needs scholarly review)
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
