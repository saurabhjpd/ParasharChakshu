# V37 Universal Three-Valued Condition Language Specification

Implementation: `src/parashar/knowledge/universal_condition_engine.py`

## Evaluation Statuses
`MATCH` · `NO_MATCH` · `PARTIAL` · `UNKNOWN` · `NOT_APPLICABLE` · `UNSUPPORTED` · `INVALID` · `DISABLED`

## Three-Valued Combinators
- **`ALL`:** Empty → `INVALID`; any `INVALID` → `INVALID`; any `NO_MATCH` → `NO_MATCH`; all `MATCH` → `MATCH`; any `UNSUPPORTED` → `UNSUPPORTED`; else `UNKNOWN`.
- **`ANY`:** Empty → `INVALID`; any `MATCH` → `MATCH`; any `INVALID` → `INVALID`; all `NO_MATCH` → `NO_MATCH`; any `UNSUPPORTED` → `UNSUPPORTED`; else `UNKNOWN`.
- **`NOT`:** `MATCH` ↔ `NO_MATCH`; all other statuses pass through unchanged (`UNKNOWN` stays `UNKNOWN`).

## Operators
- **Logical:** `ALL`, `ANY`, `NOT`
- **Comparison:** `EQ`, `NEQ`, `IN`, `NOT_IN`, `GT`, `GTE`, `LT`, `LTE`, `BETWEEN`, `EXISTS`
- **Jyotish Domain (36):** `HOUSE_FROM`, `SIGN`, `SIGN_CATEGORY`, `HOUSE_CATEGORY`, `OWNS_HOUSE`, `LORD_OF`, `OCCUPIES`, `CONJUNCT`, `ASPECTS`, `ASPECTED_BY`, `BENEFIC_INFLUENCE`, `MALEFIC_INFLUENCE`, `EXCHANGE`, `NATURAL_RELATIONSHIP`, `TEMPORARY_RELATIONSHIP`, `COMPOUND_RELATIONSHIP`, `FUNCTIONAL_NATURE`, `YOGAKARAKA`, `MARAKA`, `DIGNITY`, `COMBUST`, `RETROGRADE`, `PLANETARY_WAR`, `VARGA_SIGN`, `VARGA_HOUSE`, `VARGOTTAMA`, `SHADBALA`, `BHAVABALA`, `VIMSHOPAKA_BALA`, `AVASTHA`, `HAS_YOGA`, `HAS_CANCELLATION`, `ASHTAKAVARGA`, `DASHA_ACTIVE`, `DASHA_RELATIONSHIP`, `PERIOD_SUBDIVISION`, `TRANSIT_POSITION`, `TRANSIT_ASPECT`
- **Dynamic References:** `LAGNA`, `MOON`, `SUN`, `MD_LORD`, `AD_LORD`, `PD_LORD`, `SUKSHMA_LORD`, `PRANA_LORD`, `LORD_01`..`LORD_12`, `KARAKA`, `REFERENCE_PLANET`, `DISPOSITOR`

## Dependency Ordering
Kahn topological sort (`topological_order`) guarantees deterministic evaluation order and detects cyclic rule dependencies. Zero `eval()` or arbitrary code execution is permitted.
