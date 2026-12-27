# V72 event wiring audit

The V63 mapping contains 31 distinct rule IDs. All 31 had the expected outcome ID and polarity and linked to distinct, nonempty Sanskrit records through the PostgreSQL release v52_research_01. Of these, 23 have HIGH transcription confidence and eight MEDIUM. All 31 source reviews and rule reviews remain PENDING. These checks establish traceability only. The focused readings below are engineering observations pending scholarly adjudication.

| Endpoint | V63 timing/period IDs | V70/V71 carried natal IDs | Limits |
|---|---:|---:|---|
| First marriage | 9 | 3 | Early marriage or partnership language cannot establish first legal marriage. |
| First live child | 4 | 15 | Progeny language cannot establish live birth or birth order. |
| Employment | 0 | 0 | Computed house, lord, varga and transit proxies only in this path. |
| Job change | 0 | 0 | No observed job transition required by these proxies. |

## Priority findings

1. **Unresolved evidence is dropped.** SC-05-011-H5L-NAVAMSHA-LORD-BENEFIC (Sarvartha Chintamani 5.11) tests benefic conjunction or aspect to the navamsha dispositor of the fifth lord. In the 2,486 V63 January snapshots it matched 648 times and was unresolved 1,838 times. V70 replay passes matched IDs alone to v64_natal.py. V71 cannot distinguish missing classical evidence from a known non-match there. Preserve unresolved IDs and verify both fact paths before treating a missing condition as informative.
2. **Period logic needs independent reconstruction.** PH-12-27-R01 (Phaladeepika 12.27) uses an ANY tree. The phrase योगात्समानीय दशां महाख्याम् suggests a derived period. The provider v54_v58_providers.py tests only membership of the current MD lord in the first, fifth or seventh lords. That branch alone can trigger a match. Document the actual derivation or mark it unresolved. The complete rule matched 1,410 snapshots.
3. **Independent alternatives may overfire.** PH-10-14-R01 (10.14) accepts either the strongest significator's MD or Jupiter trine transit, 839 matches and seven unresolved. The verse juxtaposes दशागमे and त्रिकोणगे. Have a reviewer check simultaneity before replacing ANY with ALL. PH-10-12-R02 and PH-10-13-R01 also use ANY, with 1,056 and 962 matches. All eight Phaladeepika outcome event-tag arrays are empty. The V63 explicit map supplies the link.
4. **Broad activations explain limited specificity.** SC-06-059-EARLY-MARRIAGE-H7L-NEAR-LAGNA (6.59) matched 1,767 snapshots. SC-05-004-H5-JU-BENEFIC-PROGENY (5.4) matched 2,006 via six alternatives. PH-12-25-R01 (12.25) matched 2,052 via broad MD/AD membership or Jupiter transit. These totals include repeated subjects, lack ground truth for many windows and are not false-positive rates.
5. **The annual model replaces the timing logic.** V63 counts 13 active timing/period IDs. V70 and V71 use four-level period links, transit contacts, Vedha and bindu checks instead. Replaying the legacy timing IDs at each boundary would require new fact evaluation. Reusing January flags for the full year would be incorrect. V71 caps correlated natal evidence and warnings, but one favourable timing span can still occur in multiple adjacent years.
6. **No exact occupational claim.** Distinguish first employment, job continuity and employer changes before mapping career evidence. Promotion or public office cannot supply a verified job-change date. No claim is made about unexamined rules elsewhere in the corpus.

## Reproduction

Run the command below on the validation host with PostgreSQL app access and the private V63 replay available. Output contains rule metadata, Sanskrit text hashes and aggregate counts. Use verse_uid as the locator. For example SC-16A-018-RA-H11 links to the record marked chapter 16 verse 19. A generated rule number does not establish a verse number.

```bash
PYTHONPATH=src KNOWLEDGE_BACKEND=postgres python scripts/v72/audit_rules.py
```

This audit made no changes to previous models, rule eligibility or database contents.
