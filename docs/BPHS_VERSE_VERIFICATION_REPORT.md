# BPHS Verse Verification & Condition Wiring Report

**Generated from:** `bphs_gate.py`, `bphs_toc_97.json`, `rules_bphs.json`, and `bphs_waves/*.json`

---

## 1. BPHS 97-Chapter Gate Status (`bphs_gate.py`)

| Track | Count / Total | % | Status |
|---|---:|---:|---|
| Calculation BPHS (implemented or verified) | 60 / 82 | 73.2% | 19 / 82 (`23.2%`) oracle-verified |
| Interpretive BPHS (authored chapters) | 95 / 95 | 100.0% | `819` rules across `w1..w10` |
| Interpretive BPHS (SME-approved + `chapter:verse`) | 0 / 95 | 0.0% | All `819` wave rules have `verse: "TBD"` |
| Strict Tier-A Gate (`rules_*.json` Tier-A rules) | 0 / 268 | 0.0% | `268` violations (lacks SME + exact `chapter:verse`) |

## 2. Condition Wiring Audit (`bphs_waves/*.json`)

- **Total BPHS Wave rules:** `819`
- **Original `condition` format:** `819 / 819` (`100%`) are descriptive strings (`str`), not `{key, op, value}` condition trees.
- **New `bphs_condition_map.py` wiring:** Evaluates computable chart/Dasha predicates directly (`MATCH` / `NO_MATCH` / `UNKNOWN`) and explicitly classifies unencoded descriptive entries as `PROSE_ONLY` rather than conflating them with missing-fact `UNKNOWN`.

## 3. Priority Verification Queue (PM Action #1)

1. **Wave 5 (`w5_dashas_ch46_64.json`, 137 rules):** Lock exact Sanskrit/Santhanam `chapter:verse` locators for Chapters 46–64 to promote Dasha rules first.
2. **Wave 2 (`w2_bhavas_ch11_24.json`, 135 rules):** Encode house-lord conditions (`{key, op, value}`) and lock `chapter:verse` for Chapters 11–24.
3. **Wave 4 (`w4_yogas_avasthas_ch34_45.json`, 114 rules):** Lock `chapter:verse` for Chapters 34–45 and map remaining Yoga/Avastha predicates.
4. **Classical `rules_bphs.json` (21 rules):** Upgrade `reference` strings (currently chapter-only, e.g. `"Ch. 4, Rashi Gunas"`) to exact `chapter:verse` locators + SME sign-off.
