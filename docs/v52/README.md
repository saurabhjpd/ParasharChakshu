# V52 candidate verification

The active release remains v36.0.0. The research release v52_research_01 is inactive. The original 542 available and 2,350 pending labels are shared rule metadata. They do not measure chart-specific coverage.

## Reproduce locally

Use an existing V51 database with local application and migrator credentials. Back it up and verify a restore before applying the repair. The first command rolls back. The second creates a new release and leaves the source versions in place.

```sh
export PYTHONPATH=src:.
python scripts/v43_1_v49/build_v52_candidate.py parashar_knowledge
python scripts/v43_1_v49/build_v52_candidate.py parashar_knowledge --apply
KNOWLEDGE_BACKEND=postgres pytest -q tests/test_v52_research.py tests/test_v43_1_v49.py
```

Only use create_app(enable_candidate_research=True) on a private research instance. The prediction endpoint returns candidate evidence including unreviewed text in a separate field. The interface and extended PDF show counts only. No research evidence enters scores. Disable the flag to revert to standard behavior.

Four V51 deep dignity versions lacked outcomes. Their successors retain the revised conditions and inherit linked outcomes from version 1. Research treats the specified degree as exact within floating point tolerance. This replaces the one-degree window as an explicit engineering assumption pending review. Sign dignity remains separate. Unstructured exceptions withhold otherwise matching evidence. Prasna rules require a separate query context. Annual timing uses the available Mudda lord. Mandi is excluded from solar-derived points.

## PostgreSQL chart checks

| Chart | UTC instant | Matched | No match | Unknown | Inapplicable | All required facts present |
|---|---|---:|---:|---:|---:|---:|
| Ranchi | 2026-07-04 06:30 | 80 | 1572 | 1185 | 55 | 881 |
| Singapore | 2015-11-03 00:00 | 80 | 1565 | 1192 | 55 | 870 |
| London | 2015-11-03 00:00 | 70 | 1568 | 1199 | 55 | 870 |

A false necessary condition can rule out a match even with missing inputs. The API reports missing keys for unknown rules. All three charts loaded 2,892 rules with zero invalid evaluations. The Ranchi test compares the entire base response with the research field removed and checks the Venus to Sun Sukshma transition. The browser check used a sample response. Both extended PDFs were generated through the API.

Outstanding work includes incomplete input families, source and exception review, OCR reconciliation, legacy policy decisions, human approval and independent outcome validation. Match counts do not measure predictive accuracy.
