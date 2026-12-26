# V63 event timing pilot

[Protocol](PROTOCOL.md) · [Evidence criteria](EVIDENCE.md) · [Rule map](FEATURES.md) · [Aggregate results](RESULTS.json)

This is a retrospective test of January 1 timing signals. The 1,000 V62 subjects have 1,269 reported events. Some share a year. The replay evaluates 2,486 distinct subject-years against 2,892 candidate rules each. It checks recorded-year domain scores against V62 JSON and PostgreSQL and repeats that check for preceding marriage years. The research API exposes evidence counts under `candidate_research.event_scores_v63` only when explicitly enabled. Production scores and eligibility remain unchanged.

An explicit first-marriage history implies no first marriage in the preceding calendar year. Eleven histories support this inference pending human adjudication. Two reported marriages have evidence of prior marriages and were excluded. Other years lack verified labels. The broader comparison uses relative rankings only. Public office lacks an exact model. Childbirth lacks verified controls. No estimate here represents population accuracy.

The paired models are diagnostics. All positive years are later by construction. Age can exploit this design and is unsuitable as evidence of predictive skill. A fresh holdout with independently adjudicated outcomes, comparable periods at risk, prospective sampling and prespecified criteria is needed.

## Reproduction on the validation host

Use the private V62 validation database and replay tables, restricted credentials, inactive research release and private evidence arrays. See `scripts/v63/benchmark.py` for required evidence fields. Keep case records, source URLs, scores and backups outside Git. Use a new private output folder containing copies of negatives.json and conflicts.json.

```bash
umask 077
export KNOWLEDGE_BACKEND=postgres OPENBLAS_NUM_THREADS=1 PYTHONPATH=src:.
export PARASHAR_EPHEMERIS_KERNEL="$HOME/.local/share/parashar-v62/de440s.bsp"
folder=$(mktemp -d)
cp "$HOME"/.local/share/parashar-v62/v63/{negatives,conflicts}.json "$folder/"
sudo -u postgres psql -X -v ON_ERROR_STOP=1 -d parashar_validation_v62 <scripts/v63/validation.sql
python scripts/v63/replay.py "$folder/windows.jsonl" --workers 8
python scripts/v63/verify_api.py "$folder/windows.jsonl"
python scripts/v63/benchmark.py "$folder" --store >"$folder/summary.json"
python scripts/verify_v61.py
pytest -q tests/test_v63*.py
```

The store step reads back both tables and repeats insertion to check idempotence. Full regression used the default kernel across ten test-file partitions with 1,821 passed, zero failures, errors or skips. The paired API check uses one historical subject with research enabled and disabled.

## Observed results

JSON and PostgreSQL each correctly classified 5 of 11 wedding years and 5 of 11 earlier years. V61 identified 9 wedding years but also flagged 10 earlier years. All three therefore agreed on 10 of 22 labels (45.5%). Requiring both signals gave 9 of 22. Restricting to eight subjects within the birth-time tolerance gave 8 of 16 for each standalone method. No method abstained.

Across the wider date-matched records, V61 ranked the reported year above the earlier year in 87 of 272 marriage comparisons and 166 of 496 childbirth comparisons. Counting ties as half gives 49.8% and 49.6% concordance respectively. This offers no evidence for promoting V61 to production scoring.
