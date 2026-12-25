# ParasharChakshu PostgreSQL Knowledge Bank — ERD

Database: `parashar_knowledge` (`PostgreSQL 16.16`, Alembic `0001_v36_initial`, `8` schemas, `133` tables, `187` indexes).

```mermaid
erDiagram
    BOOKS ||--o{ SOURCE_DOCUMENTS : contains
    BOOKS ||--o{ VERSES : provides
    VERSES ||--o{ AMBIGUITIES : flags
    ORIGINAL_RECORDS ||--o{ RULES : grounds
    RULES ||--o{ RULE_VERSIONS : versions
    RULE_VERSIONS ||--o{ RULE_OUTCOMES : produces
    RULE_VERSIONS ||--o{ RULE_EXCEPTIONS : excepts
    RULE_VERSIONS ||--o{ RULE_CANCELLATIONS : cancels
    KNOWLEDGE_RELEASES ||--o{ RELEASE_MEMBERS : includes
    RULE_VERSIONS ||--o{ RELEASE_MEMBERS : belongs_to
    RULES ||--o{ RULE_EQUIVALENCES : duplicates
    RULES ||--o{ RULE_RELATIONSHIPS : relates
```

## Core Populated Counts (Release `v36.0.0`)
| Table | Rows | Notes |
|---|---:|---|
| `knowledge.rules` | 10,632 | 9,813 unique original payload SHA-256 |
| `knowledge.rule_outcomes` | 3,360 | Across 1,731 rules with linked outcomes |
| `knowledge.rule_equivalences` | 819 | `EXACT_DUPLICATE` (`bphs_wave` vs `compiled_kb_8082`) |
| `knowledge.rule_relationships` | 819 | `EXACT_PAYLOAD_DUPLICATE` |
| `sources.verses` | 3,076 | SC 1,942 · PH 851 · UK 283 |
| `sources.ambiguities` | 374 | Across 348 Sanskrit verses |
| `sources.passages` | 171 | BPHS Vimshottari Dasha passages |
| `reference.karakas` | 1,659 | Uttara Kalamrita (1,138 EN, 521 HI) |
