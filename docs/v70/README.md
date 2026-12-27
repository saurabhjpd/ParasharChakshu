# V64–V70 annual event timing

**Decision:** keep the new method experimental. [Frozen protocol](PROTOCOL.md) and [aggregate results](RESULTS.json).

## Results

The replay used 1,000 subjects, 2,486 subject-years and 137,908 clipped Sukshma windows. Each window was assessed for marriage, childbirth, employment and job changes. Actual event order is unavailable to the prediction engine. All four outputs are timing signals. Only the study endpoints specify first occurrences.

| First-marriage pilot | Weddings detected | Earlier years flagged | Correct year labels |
|---|---:|---:|---:|
| V63 V61 timing rule | 9/11 | 10/11 | 10/22 |
| V70 annual gates | 3/11 | 4/11 | 10/22 |

The 11 earlier years are inferred from first-marriage histories pending human review. The same sample informed development. Six of eight missed weddings had a year-long block from natal or divisional evidence. Full-year blockers overlap. Consider testing whether natal capacity should qualify timing instead of vetoing every period, with criteria fixed before evaluating a fresh cohort.

| Recorded year ranked above prior year, half credit for ties | V63 | V70 | V70 ties |
|---|---:|---:|---:|
| Marriage, 272 pairs | 49.82% | 48.35% | 131 |
| First live child, 496 pairs | 49.60% | 49.70% | 337 |

These are retrospective rankings. Earlier comparison years outside the pilot lack independent negative labels. Employment and job change remain unmeasured. No general accuracy or calibration claim is supported.

## Engineering

- V64 and V66 check sign dignity of focal lords and significators in D1 and D9, D7 or D10. They incorporate mapped natal evidence when available. The existing V61 profile is a subset of the candidate release. No claim of exhaustive classical rules or expert approval is made.
- V65 and V69 traverse MD, AD, PD and Sukshma periods using actual local-year boundaries clipped to birth and the chart's period tree. Events link to whole-sign occupants and lords. Time outside the supplied tree receives no extrapolation.
- V67 samples seven transiting planets at each interval midpoint, checks contacts, Moon-relative gochara and Vedha, and compares individual and total bindus. Shorter changes can be missed.
- V68 records mixed, opposing, missing and supportive evidence. A year with no evaluable windows abstains. The supported fraction is a share of evaluated time, never a probability. Static sign dignity, house targets and confirmation gates are experimental.
- V70 exposes these details on POST /v1/kundali/predict?timing_year=2026 under event_timing_v70. Supply the usual birth body with an IANA zone. The API preserves the existing score. The research-enabled configuration adds mapped PostgreSQL natal evidence. Check v61_natal_available before comparing configurations. Without a positive birth_time_interval_minutes the varga is nominal and marked unchecked. The benchmark uses nominal times.
- The Ranchi API check used 4 July 1985 at 09:10 Asia/Kolkata. All four events covered 43 windows and 365 days. Enabling timing left ordinary domain scores unchanged.

## Reproduce on the private validation host

Use the V62 role files, V63 private baseline folder, and a configured PostgreSQL application URL for the API check. The comparator verifies the source coverage and invariance of the reused natal evidence across years. No event labels enter the window evaluator. Use an empty private output path.

```bash
umask 077
export PYTHONPATH=src:. OPENBLAS_NUM_THREADS=1
export PARASHAR_EPHEMERIS_KERNEL="$HOME/.local/share/parashar-v62/de440s.bsp"
dir=$(mktemp -d)
python scripts/v70/replay.py "$dir/annual.jsonl" --workers 16
python scripts/v70/compare.py "$dir/annual.jsonl"
KNOWLEDGE_BACKEND=postgres python scripts/v70/check_api.py
pytest -q tests/test_v6[34567]* tests/test_v70.py
```
