# V71 weighted event timing

**Decision:** keep the weighted model experimental. The [frozen protocol](PROTOCOL.md) predates the V71 replay. The [aggregate results](RESULTS.json) reproduce both earlier rankings and the full V70 comparison. This is the same retrospective cohort used in development.

| Measure | V63 timing proxy | V70 | V71 |
|---|---:|---:|---:|
| Wedding years flagged out of 11 | 9 | 3 | 9 |
| Preceding years flagged out of 11 | 10 | 4 | 10 |
| Correct labels out of 22 | 10 | 10 | 10 |
| Marriage year ranking, 272 pairs | 49.82% | 48.35% | 47.43% |
| Childbirth year ranking, 496 pairs | 49.60% | 49.70% | 50.60% |

V71 flagged both years for nine people, neither for one, and only the earlier year for one. Loosening the permanent veto recovered six missed weddings and introduced six false alarms. A qualifying span occurred in 2,284 of 2,486 subject-years for marriage. This counts activations across the entire replay, including years selected for other events. It cannot estimate a population false-positive rate.

Rankings credit a tie as half. V71 reduced marriage ties from 131 to 16 and childbirth ties from 337 to 54 versus V70. Ranking changes were −0.92 percentage points for marriage (paired 95% interval −6.25 to +4.23) and +0.91 for childbirth (−2.62 to +4.44). These intervals use 5,000 paired subject resamples and exclude neither zero nor possible deterioration. The eleven controls are biography-based inferences. The larger comparison uses earlier reference years without verified negatives. Employment and job changes have no outcome labels.

## Use

Send a birth request with an IANA zone to POST /v1/kundali/predict?timing_year=2026. The response includes event_timing_v70 and event_timing_v71. Window dates align one-to-one. V70 provides underlying observations and V71 provides signed contributions, mitigation records and missing inputs. The highest 30-day mean and greatest duration of support can occur at different times. Neither is a probability. No production score changes. Mapped natal rules require candidate research to be enabled. The replay reuses V63 natal matches, and samples transits at V70 period midpoints.

Reproduction requires the private validation host, V63 inputs, and a configured PostgreSQL knowledge URL for the API check.

```bash
umask 077
export PYTHONPATH=src:. OPENBLAS_NUM_THREADS=1
export PARASHAR_EPHEMERIS_KERNEL="$HOME/.local/share/parashar-v62/de440s.bsp"
dir=$(mktemp -d)
python scripts/v70/replay.py --v71 "$dir/annual.jsonl" --workers 16
python scripts/v71/compare.py "$dir/annual.jsonl"
KNOWLEDGE_BACKEND=postgres python scripts/v71/check_api.py
pytest -q tests/test_v6[34567]* tests/test_v7[01]*
```

The Ranchi API check covered all 43 periods for 2026 with candidate research both off and on. Before adjusting weights further, collect independent event dates and verified at-risk periods from an untouched cohort. Compare against a simple age-based baseline using the same prediction horizon.
