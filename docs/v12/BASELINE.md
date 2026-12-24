# V12 Baseline

- **Base branch:** `origin/develop`
- **Base commit SHA:** `c2a1fa73269fe0884303c832ad3551c383d9e168`
- **Feature branch:** `feature/v12-varga-predictive-integration`
- **Baseline counts:**
  - V9–V11 classical JSON files: `40` (`583` clauses, `487` executable, `657` bilingual outcomes)
  - Positive-fixture ablation (before V12): `402 / 487` (`85` missing)
  - W1 Varga wave records (`w1_vargas_ch06_08.json`): `56`
  - Existing Dasha JSON files: `90` (untouched)
  - Known silent defaults found in `varga_concordance.py`: absent D9/D10 stability defaulted to `1.0`, absent D7/D24/D30 defaulted to `0.0`, absent D1 `bhava.*.bala_tier` defaulted to `"MODERATE"`, both-negative returned `"QUALIFIES"`.
