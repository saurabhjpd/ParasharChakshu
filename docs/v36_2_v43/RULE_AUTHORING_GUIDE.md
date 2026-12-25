# Rule Authoring Guide

Every new classical rule MUST include:
- Unique permanent `rule_id` and exact `book_code`, chapter, and verse range (`verse_start`, `verse_end`).
- Explicit nested condition tree using canonical `ALL` / `ANY` / `NOT` combinators and registered operators from `universal_condition_engine.py`.
- Separate positive (`SUPPORT`) and adverse (`CAUTION`) atomic outcomes with both English and Hindi text, explicit `domains`, and explicit `events`.
- Explicit `exceptions`, `cancellations`, and `ambiguities` where present in the source text.
- `expert_review_status = 'PENDING'` and `scoring_eligibility = FALSE` until signed off by a qualified Jyotish reviewer.
- Independently authored positive, negative, and missing-data (`UNKNOWN`) tests.
