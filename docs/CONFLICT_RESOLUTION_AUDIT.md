# Conflict Resolution Audit (V2)

## Taxonomy (`domain_judgement.py`)

Every domain classifies conflict state explicitly rather than cancelling via arithmetic:
- `DIFFERENT_DOMAIN_COEXISTENCE`: Supportive and cautionary signals affect different domains (e.g., `RA` in H6 supports `career` while cautioning `family`).
- `SAME_DOMAIN_CONFLICT`: Both `SUPPORT` and `CAUTION` clauses fire within the same domain (`MIXED_EVIDENCE`).
- `CONDITIONAL_MITIGATION`: Cautionary clauses coexist with `neecha_bhanga` or `parivartana` cancellation.
- `CLEAR_SUPPORT` / `CLEAR_CAUTION` / `INSUFFICIENT_EVIDENCE`.

Verified on live chart (`1990-05-15T10:30:00`, Delhi, `2015-11-03`): `conflicting_domains = ['education', 'finance', 'marriage', 'property', 'relationships']`.
