# Nine Mahadashas in the predictive matrix

The matrix loads 90 source files. For each chart, it selects the applicable Mahadasha, Mahadasha–Antardasha pair and Chapter 61 Antardasha–Pratyantardasha pair. No direct three-lord passage is assumed. The two user-transcribed JDF pairs remain separate evidence. The matrix excludes generated DRV estimates to prevent double counting. The separate legacy period-reading interface still supports derived summaries.

| Mahadasha | Source commit | JSON clauses | Runtime clauses | Bilingual outcomes | Clauses with review notes |
|---|---|---:|---:|---:|---:|
| Sun | 9ed7121 | 63 | 63 | 250 | 30 |
| Moon | d41569e | 46 | 54 | 168 | 10 |
| Mars | 36d9d87 | 42 | 43 | 194 | 13 |
| Rahu | c555bb5 | 47 | 47 | 56 | 12 |
| Jupiter | b3bc7b1 | 41 | 43 | 136 | 11 |
| Saturn | 97a8ba9 | 42 | 42 | 128 | 13 |
| Mercury | 5ff2728 | 44 | 46 | 201 | 14 |
| Ketu | 67630b8 | 47 | 54 | 161 | 15 |
| Venus | f22f128 | 48 | 48 | 181 | 31 |
| **Integrated** | | **420** | **440** | **1,475** | **149** |

Counts include corrections made during integration. The loader splits 20 mixed clauses by direction and retains the original source ID for audit and ablation. Outcome IDs remain unique. A general observation may appear only in the matrix. Event evidence requires an explicit event key. All source clauses and outcomes have scoring disabled and await expert review.

## What was checked

- All 90 JSON files reproduce from the nine generators. Each clause's chapter and verse range fits the corresponding registered period.
- All 729 period paths select exactly three expected source groups. Evaluating the 12 Ascendants across those paths exercises every runtime clause. Missing facts can return UNKNOWN without emitting evidence.
- Each of the 81 pairs passes through the matrix, domain and event functions with synthetic chart data. Real API regression cases cover Sun–Mars, Sun–Rahu and Rahu–Jupiter.
- The Sun audit compares all 28 grouped ranges against the [reviewed BPHS edition](https://vedic-astro.s3.amazonaws.com/books/bhrihat_parasara_hora_shastra.pdf). See [Sun review](V8_2_CEO_REPORT.md) for implementation limits. Chapter 55 verses 62–63 now cover conjunctions and full aspects by the first, second or tenth lord in Rahu–Sun.

## Limits

This is an engineering verification. The 149 records with interpretation notes do not exhaust the expert review backlog. No predictive lift has been established. Some passages specify timing in prose only. The Sun implementation uses explicit conventions for AD thirds and months. Other timing notes should be read at period level unless a timing predicate is present. Nodes have no canonical Shadbala threshold in this implementation.

Chapter 47 verses 44, 52 and 61 introduce periods. The reviewed PDF jumps from 49 to 51 in Chapter 58 and from 65 to 67 in Chapter 59. No reading has been invented for these numbering gaps. Check another edition before attributing material to either missing number.

## Reproduction

With the project development and oracle dependencies available and the ephemeris kernel configured, run the following from the repository root.

```sh
pytest -q tests/test_classical_integration.py
pytest -q -ra
ruff check .
mypy
PYTHONPATH=src lint-imports
```
