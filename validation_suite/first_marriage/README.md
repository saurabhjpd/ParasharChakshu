# First marriage year pilot

**The candidate failed the pilot.** Combining the chart with age moved the actual marriage year down by 2.56 percentile points on average compared with age alone. The 95% paired bootstrap interval was −9.38 to +4.55 points. The combined method helped seven people and hurt nine.

## What the numbers mean

The engine ranked 23 calendar years per person. A top-three hit means the first marriage occurred in one of the three highest-ranked years. A mean percentile of 50 is the expectation for a random ranking. A percentile describes how often the actual year outranked the other 22 years. It is not an estimate of anyone's chance of marrying.

| Method | Mean percentile | Top three | Top-three rate |
| --- | ---: | ---: | ---: |
| Random ranking, expected | 50.00 | 2.09 | 13.0% |
| Age only, centered on birth year plus 28 | 70.31 | 6 of 16 | 37.5% |
| Current relationship timing, sampled quarterly | 43.18 | 2 of 16 | 12.5% |
| New chart method with separate period and transit links | 45.45 | 1 of 16 | 6.25% |
| Age plus new chart method | 67.76 | 4 of 16 | 25.0% |

The existing timing measure samples a general relationship index. This is a test of its usefulness for marriage timing. The app previously surfaced general annual activations through its question endpoints. The table does not estimate the accuracy of those responses, other event types, or the product as a whole.

## Evidence and exclusions

We committed the [protocol](PROTOCOL.md) in `45cfe8e` and the [birth-only forecasts](frozen.json) and evaluator in `f7d97f5` before entering [outcomes](outcomes.csv). The birth-only engine ran twice with different worker counts and produced byte-identical files. Each row in the forecast file covers birth year plus 18 through 40 in order. Its three columns are the quarterly sums of timing score in tenths, period links and transit contacts. The methods use within-person ranks, which are unchanged by dividing all sums by four.

- The [birth register](births.csv) links to the source for each of 24 public figures. [Astro-Databank](https://www.astro.com/astro-databank/Roberts%2C_Julia) provided the timed records. Five people lacked A or AA evidence, including one with [conflicting birth information](https://www.astrotheme.com/astrology/Reese_Witherspoon). There were no replacements.
- The 19 eligible birth records yielded 437 annual rows and 1,748 chart snapshots. Birth dates, city coordinates and documented civil offsets were the only personal inputs to the engine.
- Biographical sources were separate from the birth register. The first marriages of [Matthew McConaughey](https://www.biography.com/actors/a45876300/matthew-mcconaughey) and [Cameron Diaz](https://www.biography.com/actors/cameron-diaz) occurred after the forecast horizon. [Biography](https://www.biography.com/actors/demi-moore) and [Parade](https://parade.com/celebrities/demi-moore-husbands-relationships) gave conflicting years for Demi Moore, so that outcome was excluded. All 16 remaining subjects contributed equally.
- These are retrospective public biographies. Some birth sites also contain life events. Developers may know the subjects' histories, and the sample is small and selected. The review has no independent adjudicator. The study cannot test whether someone will marry, estimate false positives in people who never marry, or establish that the age baseline applies to app users.

## Product decision

The candidate and age baseline are excluded from production. For recognized marriage-timing questions, the decision endpoints return an empty `timing_windows` list and `event_judgement.timing_assessment.status` of `WITHHELD`. English and Hindi summaries state the limit. The chart factors and broad relationship indices remain available for interpretation.

Future evaluations should use an independent custodian for the labels, a new cohort representative of the user population and a fixed observation period. Include people with a verified event-free period and handle incomplete follow-up separately. Lock the model, the ordinary baseline and the rules for withholding a forecast before revealing any outcomes. Report coverage alongside performance so that silence cannot count as a correct prediction.

## Reproduce

Run from the repository root with the project's ephemeris dependencies installed and the DE440s kernel in `data/de440s.bsp`. To reproduce the original engine exactly, use the source from `8aaaceb` with these validation files. The scoring command uses frozen forecasts and writes JSON to standard output. The freeze command refuses to overwrite a file.

```sh
PYTHONPATH=src python -m validation_suite.first_marriage.evaluate
PYTHONPATH=src python -m validation_suite.first_marriage.freeze --output /tmp/pc-marriage-replay.json
cmp /tmp/pc-marriage-replay.json validation_suite/first_marriage/frozen.json
pytest -q tests/test_first_marriage_validation.py
```

See [aggregate results](results.json), [forecast code](freeze.py) and [evaluation code](evaluate.py).
