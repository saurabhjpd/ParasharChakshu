# Review of V22–V28

Reviewed the integrated branch at `9424f1f`. The corrections preserve the existing period-specific guidance, Hindi sign names and lunar mansion names.

## Forecasts

Daily period labels now follow the exact requested instant. The daily text describes the active periods only. Monthly records preserve interval-level event states and timing classifications in the same order as the active periods. The annual sections use the application's 20 event keys across all months, including transitions within a month. Health has no dedicated timing model and is marked unavailable. The annual interface and PDF have English and Hindi content. The PDF uses the requested report year in the chart's timezone.

## Rule audit

The V23 export selects the 461 clause identifiers classified as evidence-only in the V21 contribution workbook. The earlier export included all 583 clauses. This classification describes the recorded fixtures. It cannot establish that a clause will have the same effect in every chart.

## Historical validation

The previous example used constructed labels attached to historical participant IDs. That example was removed from the research report. No new held-out forecast series was supplied. The historical pilot remains rejected, with 16 scored individuals and a difference of −2.56 percentage points against its age baseline.

The V28 evaluator rejects missing identifiers and overlap between development and holdout subjects. It resamples subjects for a balanced-accuracy interval, reports undefined metrics when a class is absent, and computes a Brier score only when every scored observation has a probability. The evaluator does not authorize a public accuracy claim.

## Reproduction

Use the project environment with the local ephemeris data present.

```sh
PYTHONPATH=src:. pytest -q tests
PYTHONPATH=src:. python scripts/verify_v22_v28_acceptance.py
PYTHONPATH=src:. lint-imports
```

Generated summary sheets and narrative snapshots are secondary evidence. They do not establish predictive validity or expert approval. Earlier browser screenshots describe the pre-review UI.
