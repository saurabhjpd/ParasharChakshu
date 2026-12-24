# Prediction integrity and timing

The baseline is commit `a9b910c`. This first implementation keeps the domain score calculation intact while making its inputs inspectable.

## API and display

Use `POST /v1/kundali/predict?include_evidence_audit=true` with a regular birth request. The optional `evidence_audit` contains the legacy score contributions, maximum affliction severity per family, polarity, clamping adjustments and the separate connected judgement graph. Stability is evaluated with the requested birth time interval. A zero interval does not establish that a recorded time is accurate.

The judgement graph covers career, wealth, relationships, education and family. The numeric model covers health in place of family. The two sets of judgements must not be added together as independent evidence. They reuse the same chart facts.

Each of the 11 calendar rows spans one year, from three years before the reference year to seven years after. Each row contains the following fields.

- `snapshot_utc` identifies the July 1 noon UTC transit and Ashtakavarga sample.
- `snapshot_status` is `AVAILABLE`, `PREBIRTH` or `INCOMPLETE_DASHA`. An uncovered Chara period has a null sign. Decision windows exclude prebirth, incomplete and explicitly unstable house readings.
- `vimshottari_periods` contains MD, AD and PD intervals clipped to the year and to life after birth. The start is inclusive and the end is exclusive. A birth after the July snapshot can have later periods in the same year.
- `period_starts` provides localized dates for the UI and PDF. January 1 can mark a continuation. Periods describe the Dasha calendar and do not establish that an event occurs.

Direct predictions outside complete Vimshottari coverage return HTTP 422 with `PREDICTION_DATE_OUT_OF_RANGE`. The source tree starts at the beginning of the birth Mahadasha, so coverage can end before the 120th birthday.

## Scoring audit

The natal index combines promise, capacity and residual freedom from affliction with weights 45, 35 and 20. The activation score combines weighted Dasha activation and Vedha-adjusted transit support with weights 60% and 40%. The annual occupancy labels do not enter that equation.

The transit score uses house contacts and aspects, BAV, SAV, Jupiter Kakshya, Chandrabala and a Jupiter Vedha adjustment. The separate top-level transit favorable flag is not read by this calculation. Varshaphal is supplied separately. The legacy score uses a multiplier from 0.75 to 1 and integer limits 10 and 98. Net polarity enters the separate timing score. The node strength fallback and the limits remain unchanged.

## Regression check

At 2020-01-01 00:00 UTC, replaying only the birth inputs from the 36 frozen fixtures against the baseline and this branch yielded 34 comparable charts. Domain, score, effective index, timing score and polarity matched across all 170 comparable rows. The two 1901 charts for Disney and Heisenberg exceeded the supplied Vimshottari tables. This checks compatibility only. No event labels were used.

## Question-specific judgement

The prediction API returns `event_judgements` for career change, employment, business, promotion, marriage timing, relationships, wealth, property, education, family and travel. Each assessment names its focal house, separates supporting and opposing indications, and lists related houses and planetary roles. The same planet can have several roles. It appears once in the assessment. The English and Hindi summaries describe the focal house and flag conflicts with the current period or divisional chart.

A business question starts with house 7, employment with house 6 and promotion with house 10. Each may still display the broader career index. The index has no calibrated event probability. For a family question there is no numerical family model, so the decision API returns `UNAVAILABLE`. A changing ascendant suppresses house-based judgement. The stability calculation now tests D7, D24 and D30 directly. D2, D4 and D12 confirmations remain unavailable in this evidence graph.

For the annual matrix, the engine selects the latest solar return at or before the requested instant. It measures Muntha from the annual ascendant and looks up the active Mudda period with an inclusive start and exclusive end. Where the scaled period table leaves a gap, the annual rule is omitted.

## Knowledge coverage

On the historical replay, 402 distinct interpretation IDs matched across 578 subject-date combinations. The top eight per request included 119 distinct IDs. Of 303 matched house-lord, planet-in-house and yoga rules, 49 reached those lists. With `include_evidence_audit=true`, use `ranking_decisions` to distinguish selection, relevance cutoffs, stability checks and output limits. The audit also exposes the contextual rule IDs, facts and references used in the assessments.

Published reference lookups are counted separately. The selector coverage test varies house signs, transit houses, lunar positions and period lords independently. It measures which IDs the lookup can return. The replay measures which IDs appeared for the actual inputs.

| Published references | Possible IDs | Observed IDs |
| --- | ---: | ---: |
| General chart output | 507 | 391 |
| Additional house-in-sign rows | 96 | 80 |
| Additional Moon-relative transit rows | 48 | 48 |
| Additional lunar attributes | 54 | 44 |
| Combined distinct IDs | 705 | 563 |

Each assessment links to `event_references` by ID. Conditions, exceptions and citation status accompany the references. Generated or uncited rows remain exploratory. The general list includes background methods. None of these counts measures independent evidence, expert approval or successful forecasts.

## Independent calculation checks and historical replay

[Recorded aggregate results](../validation_suite/independent_audit_report/judgement_replay.json) accompany the [replay runner](../validation_suite/replay_judgement.py). To reproduce them from the repository root, use the dev and oracle extras, the default DE421 kernel and a fresh output directory.

```sh
PYTHONPATH=src python -m validation_suite.replay_judgement --workers 6 --output /tmp/pc-review
cmp /tmp/pc-review/summary.json validation_suite/independent_audit_report/judgement_replay.json
```

The runner sends only birth inputs and dates to the prediction API. It checks the same 36 subjects used in previous evaluations. Across 594 API calls, the original timezone inputs reproduced all 141 stored pairs of domain and timing scores. The historical record for one subject gives a UTC offset one hour different from the timezone database. The runner retains the original comparison and separately repeats all 16 dates for that subject using the documented offset. Four stored event pairs change under the different input. The remaining figures use the documented times. Production timezone conversion is unchanged.

Swiss Ephemeris with Moshier and Lahiri agreed on 3,468 transit signs and 3,468 houses measured from the natal Moon. The six planets checked were the Sun, Mars, Mercury, Jupiter, Venus and Saturn. Across 578 date checks, the largest absolute difference between the Sun's sidereal longitude at the computed return and its natal longitude was 0.0000324° with the documented offset and 0.0401175° with timezone data alone. Several dates can share a return. Swiss Ephemeris runs only in the validation process.

### Timing experiment

The candidate requires simultaneous full Jupiter and Saturn contact with the focal house and a link to its lord or occupants through the active Vimshottari MD, AD or PD. To inspect it, enable the evidence audit and read `research_contacts`. An optional `research_window_days` from 1 to 730 splits period intervals at direct and retrograde ingresses. The replay tests contact on individual dates. It does not evaluate future window accuracy.

| Previously seen split | People | Pairs | Event contacts | Comparison contacts | Mean paired difference per person | 95% bootstrap interval |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Calibration | 27 | 104 | 2 | 8 | −5.80 pp | −11.23 to −0.62 pp |
| Holdout | 9 | 31 | 2 | 1 | +6.11 pp | −4.44 to +19.44 pp |

The runner maps career, public life and achievement to the career house, marriage to the marriage house and family to the family house. It omits 21 events without an applicable mapping. It samples at noon UTC, using July 1 for year-only records and the 15th for month-only records. Each event is paired with the nearest eligible comparison year for the same person on a four-year age grid starting at 18 and capped at 2025. Comparison dates fall on June 15 and exclude documented event years and their adjacent years. They can repeat and may include undocumented events. The bootstrap resamples whole people 5,000 times.

The signal appeared on 4 of 135 event dates and 9 paired comparison dates. It stays out of scores and recommendations. The small, previously examined holdout cannot establish predictive accuracy. A fresh test would need independently collected cases, predefined outcomes and dates, verified comparison periods, and frozen predictions before outcome disclosure.

## First marriage year

The [locked first marriage pilot](../validation_suite/first_marriage/README.md) evaluated a separate roster of public figures. Neither the relationship timing measure nor the experimental chart method beat the age baseline. The decision endpoints now withhold wedding years for recognized marriage-timing questions and keep the underlying relationship evidence available. This experiment does not establish accuracy for other events.

## Conditional Dasha readings

Use the Vimshottari timeline to select a Mahadasha and Antardasha, then choose
**Read** beside a Pratyantardasha. The app samples the midpoint of that
subperiod after clipping to birth. For an exact instant, POST a birth request
to `/v1/kundali/dasha-reading?as_of_utc=2015-11-03T00:00:00Z`. Periods include
their start and exclude their end. GET `/v1/knowledge/dasha-coverage` distinguishes
general coverage from conditional passages across 81 pairs.

Eight groups cover Rahu–Rahu and Rahu–Jupiter using a partial user transcription
of ज्योतिष दशा-फल. Author, edition and page numbers remain unverified. The passages
apply to MD and AD only. PD supplies timing context. One matched alternative is
enough within a group, and additional matches do not multiply its effect.
Rahu in house six retains both readings. Unknown conditions remain visible.
The implementation uses whole-sign houses, natural planetary relationships,
full aspects and D9 for amsha. Rahu dignity and yogakaraka conventions are
unresolved. These readings supply traditional context. They have no measured
predictive accuracy and do not change numerical scores.

## Dasha and Lagna matrix

The structural index covers 9 × 9 × 9 periods and 12 whole-sign ascendants.
Use `GET /v1/knowledge/dasha-lagna-matrix?md=RA&ad=JU&pd=VE&lagna=4`
for one scenario. Omit filters to enumerate the full matrix or add
`format=csv` for a spreadsheet. For actual chart evidence use
`POST /v1/kundali/dasha-reading` with an evaluation instant. A change
in ascendant or active period across the sampled birth-time range withholds
the corresponding three-level scenario. House ownership is unassigned
for Rahu and Ketu under the current convention.

The earlier partial transcription supplies only Rahu–Rahu and Rahu–Jupiter.
All other MD–AD interpretations and all PD interpretations use derived
rules. The [BPHS reference edition](https://vedic-astro.s3.amazonaws.com/books/bhrihat_parasara_hora_shastra.pdf#page=97)
has MD–AD sections in chapters 52–60. The [AD–PD section](https://vedic-astro.s3.amazonaws.com/books/bhrihat_parasara_hora_shastra.pdf#page=123)
uses chapter 61 verses 2–82. Verse numbers are review pointers specific
to this edition. They do not verify a derived rule, constitute a direct
three-level passage, or establish predictive accuracy.

Rebuild the workbook with `PYTHONPATH=src python3 scripts/export_dasha_lagna.py`
using openpyxl. The scenario tests exercise synthetic placements to verify
rule selection and ownership, separate from empirical validation.
