# V60.2 provider integrity review

Both reviewed defects are fixed in the opt-in research path. Production scoring remains unchanged.

Transit checks now track coverage for each target. Missing targets stay unknown unless the available evidence already settles the condition. Strength comparisons require complete finite values and a unique winner. Missing values and ties cannot select an arbitrary planet.

## Verification

All 1,733 tests passed in ten batches without skips. The missing-target and missing-strength probes were identical across ten Python hash seeds. The PostgreSQL acceptance run covered Ranchi, Singapore and London. The 14-date Ranchi check had zero invalid evaluations. The browser and English and Hindi PDFs showed 332 matches for Ranchi at noon IST on 4 July 2026.

| Ranchi status | Rules |
|---|---:|
| MATCH | 332 |
| NO_MATCH | 2,329 |
| UNKNOWN | 176 |
| NOT_APPLICABLE | 55 |
| INVALID | 0 |

See [remaining gaps](REMAINING_GAPS.md) for the change from 175 unknowns. The results measure rule execution. Predictive accuracy remains unproven.

## Reproduce with the local research database configured

```sh
export PYTHONPATH=src:.
pytest -q tests/test_v602_integrity.py tests/test_v54_v60_providers.py
KNOWLEDGE_BACKEND=postgres python scripts/v54_v60/verify_master_acceptance.py --refresh
python scripts/v54_v60/generate_v54_v60_deliverables.py
```
