# Period evidence and historical coverage

The 20-event matrix requires a matched MD–AD passage that names the event.
Natal outcomes remain visible under `natal_context`. They carry no event date.
The `varga` label names a relevant chart and does not assert confirmation.
Only Rahu–Rahu and Rahu–Jupiter have event mappings from the supplied
unverified transcription. The other 79 pairs retain general domain readings
and return insufficient evidence for specific timed events. A PD theme alone
cannot activate an event. Numerical scoring has not changed.

## Replay

With the repository dependencies and ephemeris configured, run
`PYTHONPATH=src python3 -m validation_suite.replay_event_evidence`.
For the baseline, put the src directory from commit 521c99b first on
PYTHONPATH and run the same script by path.

| Check | V5 baseline | Revised |
| --- | --- | --- |
| Singapore, events with directional or mixed evidence | 18/20 | 3/20 |
| London, events with directional or mixed evidence | 19/20 | 3/20 |
| Recognition on 18 known dates across 13 people | 6 supported, 12 mixed | 18 insufficient |

Both synthetic examples share a birth instant of 1990-05-15 05:00 UTC
and an evaluation instant of 2015-11-03 00:00 UTC. JDF-RA-JU-02 supplies
cautionary evidence for career setbacks, financial pressure and professional
recognition. Its text does not establish employment, marriage or debt repayment.

The historical replay uses day-precise individual awards, honours and
nominations from the existing achievement records, evaluated at noon UTC.
It includes previously labelled calibration and holdout records. Treat these
observations as exploratory and exclude them from future claims of blind
validation. Known event dates, repeated people and absence of verified
negative observations prevent estimates of predictive lift or precision.
The revised engine abstained on every historical example. Coverage needs
additional reviewed event-specific passages and independent validation.
