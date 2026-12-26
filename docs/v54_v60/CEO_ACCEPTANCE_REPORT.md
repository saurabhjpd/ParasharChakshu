# V54–V60 independent review

**Partially complete.** The review covered the two commits through d5ba56d. The previous agent's count of 632 remaining unknowns is superseded. Its classification and report are archived separately.

| Chart | Match | No match | Inapplicable | Unknown | Invalid | V53 unknown |
|---|---:|---:|---:|---:|---:|---:|
| Ranchi 12:00 IST | 176 | 1979 | 55 | 682 | 0 | 792 |
| Ranchi 12:09 IST | 176 | 1979 | 55 | 682 | 0 | — |
| Singapore | 169 | 1956 | 55 | 712 | 0 | 792 |
| London | 147 | 1971 | 55 | 719 | 0 | 795 |

The Ranchi comparison covers the original 792 IDs. 110 became decidable and no new unknown IDs appeared. The separate 30 legacy research rules returned a definite status on all four requests. See REMAINING_UNKNOWN.json for the missing keys by rule and UNKNOWN_TRANSITION_MATRIX.json for the resolved IDs.

## Corrections

The time-based Upagrahas now use the ephemeris ascendant at the calculated instant and birth coordinates. Night calculations require the following sunrise. The research convention places Gulika at the beginning of Saturn's slot and Mandi at its midpoint. Transit dignity now uses the transiting position. Generic graha conditions stay within the bound planet. Removed unsupported assumptions about strength from occupancy counts, the first planet in alphabetical order, wide full Moon windows and generic Varga strength.

## Reproduction

Use the private V53 database and environment described in docs/v53. Run from the repository root.

```sh
export PYTHONPATH=src:. KNOWLEDGE_BACKEND=postgres
python scripts/v54_v60/verify_master_acceptance.py
pytest -q tests/test_v52_research.py tests/test_v53_research.py tests/test_v54_v60_providers.py
```

The guard makes four live API requests and compares the results with committed evidence. Use --refresh only to regenerate the evidence after reviewing changes. The earlier V53 snapshot guard targets the historical V53 commit.

Research remains opt-in and excluded from scoring. The guard checks these engineering regressions only. The D60 classifications, divisional dignity counting, Avastha precedence and other interpretations still require independent source review. The full V54–V60 plan, specialist approval and predictive validation remain open.
