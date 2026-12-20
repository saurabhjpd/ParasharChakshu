# Historical validation harness (Rodden AA/A)

The harness checks whether the engine's timing windows contain real, dated life events
more often than chance. Code: `src/parashar/validation/`. Cases:
`tests/golden/historical_jyotish_v1/`.

**Current status:** the real case set is empty. No published hit rate exists. The only
data shipped is a synthetic smoke-test set (`synthetic/SYN-*.json`) that is never
published.

## Folder layout

| Path | Contents |
|---|---|
| `tests/golden/historical_jyotish_v1/schema/case.schema.json` | Case schema (JSON Schema 2020-12) |
| `tests/golden/historical_jyotish_v1/cases/` | Real cases, one JSON per person (empty) |
| `tests/golden/historical_jyotish_v1/synthetic/` | Synthetic smoke cases (generated) |
| `tests/golden/historical_jyotish_v1/reports/` | Harness outputs |
| `tests/golden/scripts/make_synthetic_cases.py` | Regenerates the synthetic set; states the rule |

## How to add a real case

1. **Birth time quality.** Use only records rated **AA** (from a birth certificate or
   birth record) or **A** (from memory or a quote by the person or family) on the
   Rodden scale. B, C, DD, X and XX cases are accepted by the schema but rejected by the
   harness with reason `RODDEN_RATING_<r>_NOT_SCORED`.
2. **Source.** Fill `source.citation`, `source.url` (for example the Astro-Databank page,
   https only), `source.data_collector` (the person or group named as the data's
   collector) and `source.accessed_on`. Copy the data exactly. Do not "fix" times.
3. **Consent / public basis.** Set `consent.basis`:
   - `PUBLIC_FIGURE_PUBLISHED_DATA`: the person is a public figure and the birth data is
     already published by the cited source.
   - `DECEASED_PUBLIC_RECORD`: the person has died and the data is in a public record.
   - `WRITTEN_CONSENT`: a private person gave written consent. Keep the consent document
     outside the repository and reference it in `consent.note`.
   Write the reasoning in `consent.note`. If unsure, do not add the case.
4. **Birth.** `local_time` is the recorded local civil time without an offset
   (`YYYY-MM-DDTHH:MM`). Give `place`, `latitude`, `longitude` (east positive), IANA
   `zone` and `time_uncertainty_minutes` (0 to 240; use the source's stated precision).
5. **Events.** Each event needs `event_id`, `domain` (career, marriage, children, health,
   education, finance, relocation, longevity, legal; longevity includes death), `date`
   in the format of `date_precision` (`YYYY-MM-DD` = day, `YYYY-MM` = month,
   `YYYY` = year), a short `description` and its own `source.citation` (and `url`).
   Only use events from a citable biography or record. Never infer an event from the chart.
6. **Record completeness.** Set `events_complete_through` to the last date for which you
   believe the event list is complete (for example the date of death or the source's
   publication date). Windows after this date are not scored.
7. Set `synthetic: false`, save as `cases/<CASE_ID>.json`, then run the tests
   (`tests/test_golden_harness.py`) and the harness. Fix every schema error it lists.
8. Ask a second person to check the source and the transcription before merging.

## How to run

```bash
cd /home/ubuntu/ParasharChakshu
export PYTHONPATH=.:src PARASHAR_EPHEMERIS_KERNEL=data/de440s.bsp
/tmp/pcvenv/bin/python -m parashar.validation.harness \
  --cases tests/golden/historical_jyotish_v1/cases \
  --cases tests/golden/historical_jyotish_v1/synthetic \
  --manifest tests/golden/manifest.json \
  --out tests/golden/historical_jyotish_v1/reports/synthetic_smoke.json
```

Options: `--md PATH` (default: `--out` with `.md`), `--threshold 0.5`,
`--seed 20261207`, `--no-sensitivity`. The six synthetic cases take about 70 s with the
sensitivity rerun.

## Method

- **Windows.** The life span from birth to `events_complete_through` is split into
  Vimshottari antardasha (MD/AD) periods.
- **Engine confidence.** For each window the harness calls
  `parashar.astrocore.predictor.predict_comprehensive` (the function behind
  `/v1/kundali/predict`) at the window midpoint and reads each domain's
  `activation_score` (0 to 1). That score is treated as the engine's stated confidence.
  It was not designed as a calibrated probability, which is exactly what the
  calibration table tests.
- **Flagged.** A window is flagged for a domain when its score is >= the threshold.
- **Domain map.** career -> career, finance -> wealth, marriage -> relationships,
  education -> education, health -> health. children, relocation, longevity and legal
  have no engine domain and show `NO_ENGINE_DOMAIN` (counted, not scored).
- **Hit.** A day-precision event scores 1 if it is inside a flagged window of its
  domain, else 0. Month and year events score the fraction of their interval inside
  flagged windows.
- **Baselines.** `baseline_age_shuffle`: other cases' same-domain events are placed on
  this chart at the same age (keeps the age pattern of life events). `baseline_random_uniform`:
  the event is placed uniformly at random in the observed span, 200 seeded draws. The
  shuffle baseline is used for lift when any other case has a same-domain event.
- **Birth-time sensitivity.** The chart is recomputed at -u and +u minutes
  (`time_uncertainty_minutes`). A flip is an event whose hit status (score >= 0.5)
  changes at either shift.

## How to read the report

- `published_hit_rate` / the bold line in the Markdown: a number only when the
  published track has >= 30 scored AA/A cases for that domain (overall: >= 30 cases).
  Otherwise it says `INSUFFICIENT_DATA`. Synthetic rows always say
  `NOT_PUBLISHED_SYNTHETIC`.
- `hit_rate` with `hit_rate_wilson95`: share of events inside flagged windows and its
  95% Wilson interval. A wide interval means too few events.
- `baseline_*` and `lift` = hit rate / baseline. Lift near 1.0 means no better than
  chance for the same window sizes. Also check `flagged_time_fraction`: if most of the
  life is flagged, a high hit rate means little.
- `brier`: mean of (confidence - outcome)^2 over windows; lower is better.
  `reliability`: 10 confidence bins with mean confidence and observed event rate.
  `ece`: weighted gap between the two; 0 is perfect calibration.
- `birth_time_sensitivity`: hit rate at -u / nominal / +u and the flip rate. A high
  flip rate means the result depends on birth minutes the record cannot support.
- `rejected`: every file not scored and why (schema errors, JSON errors, low Rodden
  rating, duplicate id).
- `manifest_audit`: status of `tests/golden/manifest.json`. Chart fixtures and expert
  labels that do not exist are reported `MISSING` and are never counted as passes.

## Synthetic smoke set

`make_synthetic_cases.py` generates births and events from a seeded random rule that
does not look at the engine, so the expected lift is about 1.0. The smoke run confirms
the pipeline works; its numbers say nothing about predictive accuracy.
