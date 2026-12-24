# V21 independent review

**PARTIALLY_COMPLETE** · Reviewed feature commit `5c564e8`. No production rollout or merge.

## What changed

| Measure | Handoff | Independent check |
|---|---|---|
| Dasha paths in workbook 07 | 81 sampled | 729 distinct paths |
| Lagna combinations in workbook 08 | Formula | 8,748 rows with lordships and three passage IDs |
| Knowledge register | 819 wave records | 10,751 rows across five cohorts, 9,419 distinct ID strings |
| Material changes on synthetic fixtures | 386 compared with empty evidence | 26 compared with every other rule retained |
| Final event state changes | 34 | 4 |
| Approved rules | 0 | 0 |
| Independent marriage pilot | Rejected | Reproduced exactly, 16 scored out of 19 eligible |
| Application tests | Baseline failure followed by partial retest | 1,420 distinct tests passed across shards including one corrected rerun |

The inventory includes 8,082 compiled records, 819 wave records, 513 static rows, 262 legacy Dasha clauses and 1,075 classical records. IDs can overlap across versions. The count does not establish unique interpretations or runtime eligibility. All 97 chapter rows include registry status and record counts. Verse coverage and source equivalence still require review.

## How the contribution audit works

Each of 487 executable V9–V11 natal clauses has a synthetic positive fixture. The previous generator compared that clause alone with an empty set. The revised generator disables the clause before natal evaluation and rebuilds the matrix, domains, events and cards with the same remaining evidence and Sun–Mars–Sun period.

The mutually exclusive classification prioritizes final event state (4), then domain or event capacity tier (8), then effective domain confidence (14). The other 461 lost evidence without a change to these fields or the bilingual cards. They can still contribute on other charts. Synthetic inputs test logic and can include physically impossible placements. Numerical and timing changes were not measured by this experiment. The legacy V13 guard still uses a broader definition of change.

## Verification

The six V9–V21 checks passed. The isolated staging image served a Singapore matrix with RA/JU/VE and 20 event cards. The four-chart API regression now uses 7 April 1985 for Ranchi. The PDF accepts the same prediction time and birth-time interval as the matrix. At the Singapore regression instant with a two-minute interval, all 20 English and 20 Hindi summaries matched the HTML sent to the PDF renderer. English passed text extraction. Hindi extraction lost glyphs even after Unicode normalization. Page 14 was visually checked. See evidence/pdf_parity.json for both layers.

SME eligibility now requires an explicit role, rule identity, version, source, outcomes and a matching fingerprint including period scope and exceptions. This checks record consistency only. It cannot authenticate a reviewer. Calibration rejects overlapping subject IDs and invalid probabilities. Without a supplied baseline it reports no lift.

## Predictive evidence and open work

Replaying validation_suite/first_marriage/evaluate.py on the frozen inputs gave a difference of −2.56 percentage points in mean percentile against age, with a 95% bootstrap interval from −9.38 to +4.55. This is a historical pilot and does not measure the revised engine. No 80% accuracy claim is supported.

The 36-subject reference set and the pilot must not be added together without identity reconciliation. Independent, documented outcomes, negative controls and a frozen person-level holdout are still needed. No human approvals have been created. The remaining BPHS prose and secondary books have not been fully encoded. The Chapter 72 verses 3–6 SAV bands now use the source boundaries per house. The multi-house mean remains an engineering summary. Expert sign-off and verification of the full source corpus remain open.

## Reproduction

Run the following with the project development dependencies, ephemeris kernel and PDF fonts available.

```sh
export PYTHONPATH=.:src
pytest -q tests
python3 scripts/generate_v21_deliverables.py
python3 scripts/verify_v21_acceptance.py
python3 scripts/check_v21_pdf_parity.py
python3 validation_suite/first_marriage/evaluate.py
ruff check .
mypy src
lint-imports
```

## Browser follow-up

The prior browser check missed a blank prediction panel. Some declarative rules put a translation object into the English field, causing string truncation to throw. The matrix now returns English and Hindi strings separately. Chrome generated a chart and matched the displayed summaries to the actual HTTP response for all 20 cards in each language. The latest browser run used an isolated application server after the staging image smoke test. No production container was changed.

The 1,420-test run was sharded. One shard was rerun after updating its expected Hindi planet labels. The final UI and PDF changes were followed by a 113-test focused run, recorded separately. The original mutation suite includes repeated variants and does not establish 100 independent semantic defects. Green guards check a limited contract.

Run `node scripts/check_v21_ui.cjs PORT` against a disposable local server with Playwright installed. Use `CHROME` to set the browser executable. The script captures both panels and checks displayed summaries against the network response.
