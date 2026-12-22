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

Remaining work includes sampling transit changes within periods, defining event eligibility and contradictory evidence, and evaluating any alternative scoring on independent event data. Keep the existing holdout separate from model selection. The repository's frozen fixtures carry an older engine identifier and cannot stand in for a fresh baseline run.
