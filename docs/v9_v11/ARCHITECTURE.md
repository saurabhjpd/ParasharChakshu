# V9–V11 Architecture

- Canonical JSON store: `src/parashar/knowledge/classical/{bhavas,house_lords,yogas,cancellations,aspects,strength,relationships}/` (40 files).
- Preserved Dasha store: `src/parashar/knowledge/classical/{sun..venus}/` (90 files, 420 clauses, 1,475 outcomes).
- Layer isolation: `parashar.knowledge` never imports `parashar.astrocore` (`lint-imports: 1 kept, 0 broken`).
- Dynamic runtime predicates: `LORD_01`–`LORD_12` resolved from `lagna_sign`, `DISTINCT_SIGN_COUNT` across 7 classical grahas, canonical `REQUIRED_SHADBALA_RUPAS`, `d9_sign` from `navamsa_sign(lon)`, `CONJUNCT_WITH_FUNCTIONAL_YOGAKARAKA`, `BENEFIC_INFLUENCE`.
- Matrix integration: `matrix.py` appends `bphs_classical_v9_v11` rows with `affects_score: False`.
