# Rule Authoring Guide

Each rule requires `schema_version`, `rule_id`, `source` (`book_id`, `edition_id`, `pdf_pages`, `source_type`), `period`, `conditions` (tree using `ALL`/`ANY`/`NOT`/`AT_LEAST`/`AT_MOST`/`COUNT` and leaf operators), and bilingual `outcomes` (`hi`, `en`, `domain`, `direction`, `event_keys`).
Signification-only entries must set `is_signification_only: true` and `event_keys: []`.
