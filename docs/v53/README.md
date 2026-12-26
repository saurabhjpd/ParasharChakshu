# V53 research verification

**Partially complete.** The 1,185-rule regression cohort is the set of unknown IDs on 7969a85 against v52_research_01 for the fixed Ranchi test chart. RANCHI_RULE_AUDIT.json lists the status of every ID and the missing keys for each remaining unknown. 72 now match, 321 now fail a required condition, and 792 remain unknown. No new unknown IDs appeared. A decisive result can be obtained before all inputs are present.

| PostgreSQL research chart | Match | No match | Unknown | Inapplicable | Invalid | All inputs present |
|---|---:|---:|---:|---:|---:|---:|
| Ranchi | 152 | 1,893 | 792 | 55 | 0 | 1,409 |
| Singapore | 149 | 1,896 | 792 | 55 | 0 | 1,397 |
| London | 131 | 1,911 | 795 | 55 | 0 | 1,395 |

The three V52 regression instants are unchanged. Each row represents 2,892 Sanskrit-derived rules. All 30 private legacy rules also returned a definite evaluation on each chart. Those 30 are separate from the table. A nonmatching period can rule out a condition without checking the whole tree. Tests exercise positive, negative and missing inputs for every restored legacy tree.

## Setup and checks

Use a private local instance with v36.0.0 and v52_research_01 already installed. The legacy builder requires the original private .local-books/rules.json, local migrator credentials and a backed-up database. The first invocation rolls back. The second writes only a separate inactive release. Repeating it verifies the same 30 trees against their original source.

```sh
export PYTHONPATH=src:.
python scripts/v43_1_v49/build_v53_legacy.py
python scripts/v43_1_v49/build_v53_legacy.py --apply
export KNOWLEDGE_BACKEND=postgres
python scripts/v43_1_v49/verify_v53_runtime.py
pytest -q tests/test_classical_source_comparison.py tests/test_v52_research.py tests/test_v53_research.py
```

Use create_app(enable_candidate_research=True) only on a private instance. The API returns the legacy results under candidate_research.legacy_research and unresolved keys under candidate_research.unresolved. Default mode excludes both. The active v36.0.0 release and its unsupported flags are unchanged. Git does not distribute private source files or install database releases.

## Interpretation limits

The recovered legacy conditions use the existing source comparison convention with fixed natural groups and project Shadbala minimums. The Sanskrit adapter uses conditional Moon and Mercury nature. Generic planet conditions are evaluated within one classical graha and one of its lordships at a time. The transit adapter uses inclusive Latta counting and natal BAV at the transiting planet's sign. Period phase uses equal thirds. These are research assumptions pending expert review.

The 792 unresolved rules reference 1,121 distinct missing keys. Some need further calculation or source work, including Mandi, specialized divisions, longevity and Deeptadi states. Others require an explicit analysis target, family chart, event or other context. Unstructured exceptions remain unresolved. Do not fill these with false, infer health events or promote candidate evidence into numerical scoring. These checks measure implementation coverage only.
