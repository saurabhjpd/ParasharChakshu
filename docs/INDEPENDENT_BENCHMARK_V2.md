# Independent Benchmark V2 Report

## Reproducibility & Baseline Status

- **36-subject / 156-event dataset:** `23` AA, `12` A, `1` B ([subjects.json](file:///home/ubuntu/ParasharChakshu/validation_suite/reference_birth_dataset/subjects.json), [events.json](file:///home/ubuntu/ParasharChakshu/validation_suite/documented_life_events/events.json)).
- **1,748-sample frozen marriage timing pilot (`16` scored):** Age baseline `70.31` mean percentile vs `combined` `67.76` (`-2.56` pp, `decision: REJECT`, [results.json](file:///home/ubuntu/ParasharChakshu/validation_suite/first_marriage/results.json)).
- **Key Root Causes Identified:** `0 / 8,082` SME-verified rules, `664 / 819` BPHS wave rules still `PROSE_ONLY` without `{key, op, value}` encoding, and uncalibrated timing weights. Empirical predictive lift has **not** yet been demonstrated.
