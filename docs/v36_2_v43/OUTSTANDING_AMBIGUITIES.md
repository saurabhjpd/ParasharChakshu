# Outstanding Ambiguities & Unresolved Source Items

1. **Sanskrit OCR/Scan Ambiguity Spans:** `374` flagged spans across `348` Sanskrit verses in `sources.ambiguities` (details in `11_OCR_AMBIGUITY_RESOLUTION.xlsx`).
2. **Phaladeepika Ch. 8 vv. 1–3:** Printed pages 82–83 missing from both available 473-page scans (including IGNCA 6945); recovered from Wikisource `oldid=72621` at `MEDIUM` confidence.
3. **30 `UNSUPPORTED_LEGACY` Rules (in `v29_v35_canonical`):** Preserved verbatim in PostgreSQL (`has_unsupported_predicate=TRUE`). Includes `BR1–BR3`, `DD1/DD2/DD3/DD7/DD9/DD11/DD13/DD16/DD20/DD22/DD35/DD42/DD71/DD73/DD76/DD79/DD84/DD92/DD96`, and `SC2` (full list in `07_UNSUPPORTED_RULE_RESOLUTION.xlsx`). Primary blockers: `ad.nature` benefic/malefic classification policy (8 rules), functional benefic/malefic policy (12 rules), and multi-factor legacy prose predicates.
4. **Book Code Metadata on `v29_v35_canonical`:** `knowledge.rules.book_code` is `'UNKNOWN'` on the 30 unsupported legacy rows due to `source.book` key mismatch during the initial V36 import; preserve `v36.0.0` immutable and fix in successor release `v37.0.0`.
