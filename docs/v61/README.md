# V61 Sanskrit rule review

All 35 pending batches were reviewed against the stored Sanskrit transcriptions. Batch 036 was checked again with the related left-hand rule. The 176 rule IDs link to 168 distinct verse records. The guard checks the source ID and exact Sanskrit excerpt for each rule. This checks the transcription link. It does not certify the scan, translation or scholarly interpretation.

## Results on 4 July 2026 at noon IST in Ranchi

| State | V60.2 at 2f02c8f | V61 |
|---|---:|---:|
| Match | 332 | 373 |
| No match | 2,329 | 2,351 |
| Not applicable | 55 | 55 |
| Unknown | 176 | 113 |
| Invalid | 0 | 0 |

The [measured review](ranchi_review.json) records each state. Of 72 rules with new code, 41 matched and 22 failed their conditions. Nine still lack a needed fact. The other 104 are blocked. See the [open issues](../v54_v60/FINAL_UNRESOLVABLE_LEDGER.md).

## Review records

- [Phaladeepika 001–007](ph_generic.json) covers 40 rules.
- [Phaladeepika 008–019](ph_special.json) covers 59 rules.
- [Sarvartha Chintamani 020–030](sc.json) covers 55 rules.
- [Uttara Kalamrita 031–036](uk.json) covers 22 rules.

IMPLEMENTED means a research binding exists, including partial logic. Every target is evaluated separately with its exceptions. A match means at least one target satisfied the tree. Consult candidate_research.target_evaluations for the specific house, planet or reference and unresolved alternatives. Opposing Ashtakavarga findings can concern different references. The annual decanate identifies a subdivision only. The eclipse filter excludes impossible geometries and does not assert visibility.

These paths remain opt-in and unscored. No database rule was promoted. The enabled API reads v52_research_01 and the review checks equality with the v60_integrated_research_01 rule versions. All 2,892 identities and version links matched. Independent expert approval and predictive accuracy remain open.

## Verification

Use the project environment with local PostgreSQL research releases and JPL kernel configured.

```sh
export PYTHONPATH=src:.
KNOWLEDGE_BACKEND=postgres python scripts/verify_v61.py
KNOWLEDGE_BACKEND=postgres python scripts/v54_v60/verify_master_acceptance.py
pytest -q tests/test_v61*.py
pytest -q
mypy src/parashar
lint-imports
```

The [full regression](TEST_RESULTS.json) ran across ten pytest processes. The browser and [PDF checks](PDF_VERIFICATION.json) showed 373 of 2,892 in both languages. The [14 dates](RANCHI_2026_14_DATES.json) had 113–115 unknowns and zero invalid evaluations. Singapore and London had 218 and 216 unknowns respectively. These are chart-specific counts.
