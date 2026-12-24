# Sun Mahadasha engineering review

**PARTIALLY_COMPLETE** · [Santhanam BPHS edition](https://vedic-astro.s3.amazonaws.com/books/bhrihat_parasara_hora_shastra.pdf) · Chapter 47 verses 7–15 and Chapter 52 verses 1–73

The 28 numbered passages cover 82 verse numbers. Page 97 splits 4–6 across two lines. The printed groups determine the most precise available boundaries. Each verse number inherits its group's implementation status.

| Measurement | Count |
|---|---:|
| Verse numbers in implemented groups | 27 |
| Verse numbers in partially implemented groups | 55 |
| Verse numbers without any implementation | 0 |
| Executable clauses | 63 |
| Conditional clauses with positive, negative and missing fixtures | 62 |
| Clauses individually disabled in tests | 63 |
| Bilingual outcome records | 250 |
| Unique outcomes contributing domain or event evidence | 233 |
| Of these, outcomes contributing event evidence | 60 |
| Distinct clause review notes | 19 |
| Expert approved | 0 |
| Scoring eligible | 0 |

The ablation workbook compares active outcome counts in synthetic charts before and after removing one clause. Evidence changes do not establish predictive accuracy. General observations remain in the matrix. See [review notes](SUN_REMAINING_AMBIGUITIES.md) for unresolved scope, timing and strength issues.

Rebuild from the repository root with the project development dependencies, openpyxl, Poppler and the reviewed PDF (SHA-256 `24f5bac882aaa6549a86723c05081703a8d7ec766b97e8fb46a99822efdff758`).

```sh
PYTHONPATH=.:src python3 scripts/build_sun_classical_v82.py
PYTHONPATH=.:src python3 -m scripts.build_sun_review_v82 /path/to/bphs.pdf
pytest -q tests/test_sun*.py tests/test_classical_integration.py
```
