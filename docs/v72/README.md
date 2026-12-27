# V72 retrospective validation

**Decision. Keep V71 experimental.** This version evaluates the three frozen models. It does not fit another predictor or change live scores. The [protocol](PROTOCOL.md) was committed before collecting the new performance results.

## What was measured

The replay covered 1,000 subjects, 2,486 subject-years and 137,908 Sukshma intervals. It reproduced the earlier V71 aggregate and the V63 and V70 comparison checks. The same cohort was used in development, so no independent population accuracy can be claimed.

| Measurement | V63 | V70 | V71 | Reference |
|---|---:|---:|---:|---:|
| Original marriage pilot, correct year labels | 10/22 | 10/22 | 10/22 | 11/22 always negative |
| Corroborated marriage subset | 6/14 | 6/14 | 6/14 | 7/14 always negative |
| Corroborated first-child subset | 4/8 | 4/8 | 5/8 | 4/8 always negative |
| Marriage ranking, 272 pairs | 49.82% | 48.35% | 47.43% | 38.24% age density |
| First-child ranking, 496 pairs | 49.60% | 49.70% | 50.60% | 36.09% age density |

Ranking gives half credit for ties. Constant ranking yields 50%. The age-density comparator is a weak reference fitted to the other subjects' reported event ages with no population denominator. All reference years come immediately before the event year. The paired age comparator is allowed both candidate years and is unsuitable as a standalone probability. The V63 first-child binary result applies its timing signal threshold of one in this analysis. V63 did not have a day forecast. The small corroborated groups overlap with the larger cohorts and each other.

## Exact dates and control periods

The [source cache check](CLAIM_COUNTS.json) re-read all 1,269 observations, finding 819 day-level matches including 277 office appointments. For marriage, two prior ordinal exclusions and one new day conflict reduce 109 matched days to 107 in the timing diagnostic. One excluded ordinal record lacked day precision. For childbirth, 433 have matching days. Matching a listed date does not verify first occurrence. Among 496 matching child records, 27 had an undated child claim, 55 had multiple dates within a claim and nine had years in disagreement. These counts overlap.

The separate targeted source review covers 13 marriage histories and four first-child histories. Seven weddings and four first-child events have compatible exact dates and first-event evidence. Three further marriages retain only coarser evidence and one day conflicts with intake. Two earlier exclusions stand. Sources include biographies, obituaries, archival captions, secondary records and index excerpts. Evidence quality varies. No human approval or registry completeness is implied. Each inferred control is the calendar year before a first occurrence. It rules out an earlier first event if the documented order is correct. It cannot establish uninterrupted observation or eligibility. Do not count these as newly recruited controls.

| Event-day coverage | V70 active | V71 active | V71 peak 30 days | Uniform peak baseline | Seasonal peak baseline |
|---|---:|---:|---:|---:|---:|
| Marriage, 107 database dates | 2.80% | 21.47% | 6.54% | 8.21% | 8.11% |
| First child, 433 database dates | 5.06% | 19.98% | 9.70% | 8.21% | 8.17% |

Coverage measures the mean fraction of the event day overlapping the signal in the birth time zone. Transit positions remain midpoint samples. The peak is V71's largest mean evidence span, with earliest start breaking ties. Neither peak difference from the seasonal baseline was conclusive. The paired 95% intervals in percentage points were −5.89 to +3.31 for marriage and −1.09 to +4.35 for childbirth. All seven corroborated weddings and four corroborated first-child dates fell outside the peak. This targeted subset is too small for reliable inference. Bootstrap intervals are descriptive, conditional on the fitted reference, and particularly unstable for small samples.

## Priority work

The [rule audit](RULE_AUDIT.md) traced [31 source links](RULE_TRACE.json). The annual models receive only 18 natal IDs, lose unresolved natal evidence and replace 13 timing IDs with engineered timing criteria. Carry explicit unknowns through the API and replay, then test period-specific timing rules at their actual boundaries on a new cohort. There are no employment or job-change labels. Office appointments remain excluded.

## Reproduction

Use the private validation host and the V63 baseline. The private directory contains dates.json and children.json with case ID, day, first-event disposition, inferred control year, source URLs and rationale. Keep these files and raw windows outside Git. Copy only the evidence files to a new private run directory. PostgreSQL app access is needed for the rule and API checks.

```bash
umask 077
export PYTHONPATH=src:. OPENBLAS_NUM_THREADS=1
export PARASHAR_EPHEMERIS_KERNEL="$HOME/.local/share/parashar-v62/de440s.bsp"
dir=$(mktemp -d)
cp "$HOME"/.local/share/parashar-v62/v72/{dates,children}.json "$dir/"
python scripts/v70/replay.py --spans "$dir/windows.jsonl" --workers 16
python scripts/v72/claims.py
python scripts/v72/validate.py "$dir"
KNOWLEDGE_BACKEND=postgres python scripts/v72/audit_rules.py
KNOWLEDGE_BACKEND=postgres python scripts/v71/check_api.py
pytest -q tests/test_v6[34567]* tests/test_v7[012]*
```

[Aggregate results and intervals](RESULTS.json)
