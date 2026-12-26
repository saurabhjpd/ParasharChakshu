# V62 historical cohort replay

**Empirical status — NOT_MEASURED.** All 1,269 rows are pending positive observations. No complete event-free period was documented. A coverage flag, an earlier year or a missing Wikidata claim cannot establish absence. There are zero eligible negatives, zero independently reviewed labels and zero Rodden AA/A subjects. Do not use this cohort as a sealed holdout after this analysis.

## What ran

The same V61 application code (base 614ddff plus the research date extension) ran with JSON and PostgreSQL in separate processes. This isolates storage differences and does not compare different historical algorithms. For each distinct supplied person-year, the runner takes a January 1 local midnight snapshot using the birth zone and the supplied nominal birth time. It passes no event labels to the model. Window selection uses reported event years and is retrospective. The five activation scores are domain signals, not calibrated annual probabilities.

| Paired checks | Windows | Domain score differences | Matrix digest differences | Event-state differences |
|---|---:|---:|---:|---:|
| Supplied person-years | 1,263 | 0 | 0 | 0 |
| Previous year for marriage | 275 | 0 | 0 | 0 |
| Alternate source UT | 36 | 0 | 0 | 0 |

Each PostgreSQL replay also ran V61 on 2,892 candidate rules. The opt-in layer provides evidence only. The checks rejected any promotion or change in scores. It does not provide a third independent scored model. Public office and first live birth lack exact forecast endpoints. Marriage opportunity is a proxy. Of 275 marriage-year snapshots, 29 showed active support, 10 low-capacity active support and 236 insufficient evidence. Abstention does not establish a negative.

Relationship activation was higher in the reported marriage year than one year earlier 131 times, lower 137 times and unchanged seven times. For the 274 date-corresponding claims, the counts were 130, 137 and seven. These diagnostics do not demonstrate a timing advantage. No accuracy, specificity, precision, calibration or incremental V61 lift is established.

## Provenance and time sensitivity

The private input digest (SHA-256) is d915e83334897f8e296d631dc7c9441c53eed8126a1d520ff4fc0bf4d673f532. [OGDB timed registry](https://opengauquelin.org/downloads) archive ogdb-time.csv.zip digest c7cb47823a942a057f953416d2faa24afe6703762d6179221c4a3f2fd78402c3. All 1,000 IDs exist. Ten nominal local timestamps dropped seconds. All source UT fields correspond, including 155 blanks. Local timezone conversion was within the declared uncertainty in 824 cases and exceeded it in 21. We reran 30 distinct flagged subjects using available source UT. One met both flags. At least one score changed in 26 of 36 paired windows and an event state changed in 14. Neither time interpretation was selected based on outcomes.

[Wikidata](https://www.wikidata.org/) birth claims matched all 1,000 dates. Nondeprecated Gregorian claims at sufficient precision corroborated 274/275 spouse start dates (P26/P580), 496/498 linked child birth dates (P40/P569) and 495/496 position start dates (P39/P580). Two child dates differed, one spouse claim was deprecated and one office date had explicit uncertainty. A date match does not certify the first occurrence, legal status, live birth, biological parentage, office type or complete follow-up. The same sources informed the input. Independent review is still required. 918 subjects are from France and 925 are male. Generalization is limited.

## Reproduction

Use a private directory with mode 0700. Set CASES to the authorized input file, PRIVATE to that directory, CACHE to a private folder containing the OGDB archive as og.zip, and PARASHAR_EPHEMERIS_KERNEL to the [JPL DE440s kernel](https://naif.jpl.nasa.gov/pub/naif/generic_kernels/spk/planets/de440s.bsp). The production date limit and default kernel remain unchanged. Historical processing is opt-in and limited to 1850 or later. The local kernel and private archive are under ~/.local/share/parashar-v62. Raw source caches can change with time. Use the frozen entity cache for reproduction.

Use a dedicated database parashar_validation_v62 owned by pc_v62_owner (NOLOGIN) and login roles pc_v62_loader, pc_v62_predictor and pc_v62_evaluator with connection access only before migration. Apply scripts/v62/validation.sql as administrator. Store local libpq DSNs in ~/.config/parashar-v62/{loader,predictor,evaluator}.dsn with mode 0600. The runner uses private case files to select years, then passes only chart inputs and the timestamp to prediction functions. It does not constitute a blind trial. The restricted forecast_inputs view excludes outcome labels. The existing knowledge repository must be configured separately.

~~~sh
umask 077
export PYTHONPATH=src:. OPENBLAS_NUM_THREADS=1
python scripts/v62/kernel_check.py "$CASES"
python scripts/v62/collect_evidence.py "$CASES" "$CACHE"
python scripts/v62/audit_sources.py "$CASES" "$CACHE" "$PRIVATE/checked.json"
python scripts/v62/import_cases.py "$CASES" "$PRIVATE/checked.json"
python scripts/v62/time_sensitivity.py "$CASES" "$PRIVATE/checked.json" "$PRIVATE/alt_cases.json"
for mode in json postgres; do
  export KNOWLEDGE_BACKEND=$mode
  python scripts/v62/replay.py "$CASES" "$PRIVATE/$mode.jsonl"
  python scripts/v62/replay.py "$CASES" "$PRIVATE/prior_$mode.jsonl" --previous-marriage-year
  python scripts/v62/replay.py "$PRIVATE/alt_cases.json" "$PRIVATE/alt_$mode.jsonl"
  python scripts/v62/api_check.py "$CASES" "$PRIVATE/$mode.jsonl"
done
python scripts/v62/compare.py "$PRIVATE" --store
~~~

The second import added zero cases and zero observations. The second replay store inserted zero rows. All 3,148 replay rows were read back and compared. FastAPI TestClient checked one in-range subject on both backends against five domain scores, 20 event states and the enabled research counts. The full regression suite ran with the default kernel in ten pytest processes, 1,806 passed, zero failures, errors or skips. Ruff checked changed Python files. Source mypy and import contracts passed.

See [source audit](SOURCES.json), [astronomy check](KERNEL.json) and [paired results](REPLAY.json). Obtain independently checked, complete histories for a separately sampled cohort including verified negatives before running a prospective or sealed accuracy evaluation.
