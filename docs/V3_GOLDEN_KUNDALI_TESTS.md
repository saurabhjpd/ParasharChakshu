# V3 Golden Kundali Tests

- **Suite:** [test_v3_golden_100.py](file:///home/ubuntu/ParasharChakshu/tests/test_v3_golden_100.py)
- **Scenarios Executed:** `104` independently specified synthetic correctness scenarios (`V3_GOLDEN_SCENARIOS_PASSED: 104` inside `parasharchakshu-parashar-api`)
- **Mandatory Cases Verified:**
  1. `RA-RA` in H6 preserves both `SUPPORT` (`JDF-RA-RA-02`) and `CAUTION` (`JDF-RA-RA-04`)
  2. `RA-JU` exalted → `SUPPORT`
  3. `RA-JU` debilitated → `CAUTION`
  4. Targeted `neecha_bhanga` applies only to domain-relevant planets (`house_lords | karakas | {md, ad, pd}`)
  5. Unrelated `neecha_bhanga` produces zero mitigation
  6. `BPHS-W2-CH23-004` (Jupiter/Ketu in H12) → `SUPPORT` (`spiritual_growth`, `BPHS-W2-CH23-004-OUT-01`), never `CAUTION`
  7. 12 Ascendants (`Aries`..`Pisces`) evaluated distinctly
  8. Active AD boundary switching
  9. Birth-time instability (`UNSTABLE` withholding)
  10. Divisional `D9` dignity (`exalted_d9`) mutation
  11. All `81` MD × AD + `PD` paths
