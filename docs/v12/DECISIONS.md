# V12 Architecture Decisions

1. **Zero silent defaults in `varga_concordance.py`:** Missing stability returns `STABILITY_UNAVAILABLE` (not `1.0` for D9/D10 or `0.0` for D7/D24/D30); missing D1 promise tier returns `D1_UNAVAILABLE` (not `"MODERATE"`); both-negative returns `CONFIRMS_CAUTION` (not `"QUALIFIES"`).
2. **All 16 Shodashvarga divisions supported:** `VARGA_CONCORDANCE_MAP` covers D1, D2, D3, D4, D7, D9, D10, D12, D16, D20, D24, D27, D30, D40, D45, D60 while keeping the default `include_all_16=False` compatible with callers expecting the primary 5 (`D9, D10, D24, D7, D30`).
3. **Separate V12 corpus directory:** New V12 JSON files live in `src/parashar/knowledge/classical/vargas/` so V9–V11 counts (`40` files, `583` clauses, `487` executable) and V8 Dasha counts (`90` files) remain intact and independently verifiable.
4. **Honest governance:** All V12 clauses remain `NOT_REVIEWED`, `scoring_eligibility=false`, `status="YELLOW"`, and `affects_score=False`.
