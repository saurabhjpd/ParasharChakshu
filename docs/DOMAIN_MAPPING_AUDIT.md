# Domain Mapping Audit (V2)

## Canonical Mapping Policy (`bphs_condition_map.py`)

- `CALCULATION`, `DEFINITION`, `REMEDIAL`, `EXCEPTION`, and `REFERENCE_ONLY` rules map to `()` (empty) so informational/formula rules never pollute life-domain judgement.
- Bhava/Bhavesh rules (Ch. 12–23) map canonically to the 15 predictive life domains (`Ch. 12 → health, public_status`, `Ch. 13 → finance, family`, `Ch. 15 → property, family, education`, `Ch. 16 → children, education`, `Ch. 17 → health, legal_disputes`, `Ch. 18 → marriage, business, relationships`, `Ch. 19 → longevity_risk`, `Ch. 20 → foreign_travel, spiritual_growth`, `Ch. 21 → career, public_status`, `Ch. 22 → finance`, `Ch. 23 → foreign_travel, spiritual_growth`).
- Descriptive eligibility (`descriptive_eligible=True`) requires **both** a mapped life domain and an explicit `SUPPORT`/`CAUTION` direction (`38` BPHS wave rules).
- Numerical scoring eligibility (`scoring_eligible`) remains **`0 / 8,082`** until external SME + `chapter:verse` review.
