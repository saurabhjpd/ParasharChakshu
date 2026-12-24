# V8.1.1 — Independent Acceptance Defect Corrections

- **Branch:** `feature/v8-1-rahu-semantic-reconstruction`
- **Baseline:** `6661198271c6d389eb56d6f16109c764f4407960`
- **Final status:** `READY_FOR_INDEPENDENT_REVIEW`

## Summary of 5 Defects Fixed

1. **Defect 1 — Disconnected Navamsha (`d9_sign`)**: `judgement_planets()` in `decision_intelligence/dasha_phala.py` now populates `p["d9_sign"] = navamsa_sign(float(p["longitude"]))` using canonical `parashar.astrocore.vargas.navamsa_sign`. Verified: Jupiter at 12.0° Aries -> D9 Cancer (4) -> `RA-JU-C01` `MATCH` without manually injected `d9_sign`.
2. **Defect 2 — Planet-specific Shadbala threshold**: Removed universal `5.0` Rupa threshold. `judgement_planets()` injects canonical `REQUIRED_SHADBALA_RUPAS` (`SU: 6.5, MO: 6.0, MA: 5.0, ME: 7.0, JU: 6.5, VE: 5.5, SA: 5.0`). Missing Shadbala and nodal (`RA`/`KE`) strength strictly return `UNKNOWN` (no dignity fallback). Updated `RA-JU-C04` fixtures from `6.1`/`6.2` to `6.6` Rupas (above Jupiter's canonical `6.5`).
3. **Defect 3 — Dynamic Yogakaraka (`RA-RA-C02`)**: Replaced hardcoded planet list with `CONJUNCT_WITH_FUNCTIONAL_YOGAKARAKA`. Verified Aries Lagna + Rahu in Taurus + Jupiter conjunct Rahu returns `NO_MATCH`, and tested all 12 Lagnas dynamically.
4. **Defect 4 — Rahu–Ketu benefic aspect OR conjunction (`RA-KE-C02`)**: Replaced conjunction-only check with `BENEFIC_INFLUENCE` (conjunction OR full Parashari Graha Drishti: 7th all, 5/9 JU). Verified Jupiter in Aries aspecting Ketu in Libra (7th aspect) returns `MATCH`.
5. **Defect 5 — Conservative 3-valued cancellation & `RA-JU-C02`**: Removed invented `RA-JU-C02-EXC-01` auto-suppression so favourable (`RA-JU-C02`) and adverse (`RA-JU-C03`) evidence stay separately visible as mixed when both match. Upgraded exception gate so an `UNKNOWN` exception stays `UNKNOWN` rather than silently returning `MATCH`.

## Additional Wiring Fixes
- `ASHTAKAVARGA` now accepts both `bav` (production field) and `bav_points`.
- `DIGNITY` derives `ENEMY`/`FRIEND` from `NATURAL_ENEMIES`/`NATURAL_FRIENDS` when production dignity does not emit `ENEMY`.
- Zero layer violations: `parashar.knowledge` does **not** import `parashar.astrocore` (`lint-imports: 1 kept, 0 broken`).

## Deliverables
- `docs/v8/RAHU_VERSE_MAPPING.xlsx` (44 rows)
- `docs/v8/RAHU_PREDICATE_WIRING.xlsx` (18 rows)
- `docs/v8/RAHU_VERSE_DISPOSITION.xlsx` (93 rows)
- `tests/test_v811_defect_corrections.py`
