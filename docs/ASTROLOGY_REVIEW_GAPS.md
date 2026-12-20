# Astrological review: gap register

Reviewer role: master-astrologer review of `main` at commit 93c67d9 (2026-12-07). Each gap was found by reading the code and, where stated, by running it. Severity: CRITICAL = produces wrong results that feed predictions; HIGH = materially incomplete or misleading; MEDIUM = quality or parity. Status of every gap: OPEN.

## Verified correct (keep and protect with tests)
- Panchadha natural friend and enemy table (BPHS Ch. 3) for all seven planets.
- Ashtakavarga: per-planet totals 48, 49, 39, 54, 56, 52, 39 and total 337; the Sun's contributor counts.
- Divisional formulas for D2, D3, D4, D7, D10, D12, D24, D30 (unequal limits) and D60.
- Vedha pairs for all seven planets, with the Sun-Saturn and Moon-Mercury immunity; Tara names and flags; Chandra bala houses.
- Graded Parashari aspect strengths (full, 3/4, 1/2, 1/4) and the special aspects of Mars, Jupiter and Saturn.
- Rahu Kaal slot table, Abhijit window, day Choghadiya sequence, Disha Shoola.

## Gaps
| ID | Sev | Gap | Evidence | Fix task | Done when |
|---|---|---|---|---|---|
| AG-01 | CRITICAL | Own-sign, Moolatrikona and friend/neutral/enemy dignity are never produced. `markers.dignity()` returns only EXALTED, DEBILITATED or none, yet yogas, strength, evidence and Sukshma test for OWN, MOOLATRIKONA and FRIEND | Test chart: Lagna Karka, Saturn in Makara (own sign) in the 7th house: Shasha Yoga not detected. Four of five Mahapurusha yogas can fire only on exaltation. Saraswati can never fire | Implement full dignity: own sign, Moolatrikona with degree limits (Sun Simha 0-20, Moon Vrishabha 3-30, Mars Mesha 0-12, Mercury Kanya 15-20, Jupiter Dhanu 0-10, Venus Tula 0-15, Saturn Kumbha 0-20), exaltation degrees, five-fold relationship (adhi mitra to adhi shatru) with temporary friendship | Table-driven unit tests for all 7 planets by sign and degree; Shasha, Hamsa, Malavya, Bhadra, Ruchaka positive tests; regression chart suite |
| AG-02 | CRITICAL | "Shadbala" is a placeholder. Sthana is dignity plus a flat 30, Kala is a constant, Drik is a flat 20, Cheshta is 60 if retrograde else 30 | `strength.shadbala_summary` | Implement the real six-fold strength: Uchcha, Saptavargaja, Ojhayugma, Kendradi, Drekkana; Dig; Kala (Nathonnatha, Paksha, Tribhaga, Abda, Masa, Vara, Hora, Ayana, Yuddha); Cheshta from true motion; Naisargika; aspect-based Drik. Until done, hide the numbers and the "strong/weak" verdicts | Worked examples from a standard text reproduced within tolerance; every component exposed; independent implementation cross-check |
| AG-03 | HIGH | Predictor scores are invented weights (for example x55, +18 Yogakaraka, +8 Pushkara, -10 Gandanta, Avastha multipliers) with no source or calibration, and they sit on AG-01 and AG-02 | `predictor._planet_effective_score` | Replace with cited classical rules or label each weight as a model parameter with a name, a rationale and a calibration plan (EV-03) | Every weight listed in a parameter register; ungrounded numbers removed from user output |
| AG-04 | HIGH | False precision: user text shows "natal promise 62 percent", "delivery capacity 48 percent", "affliction load 30 percent" from uncalibrated scores | `decision.build_decision_brief` | Show qualitative bands (for example supportive, mixed, challenging) with the stated basis; percentages only after calibration | No percentage appears in user output without a calibration reference |
| AG-05 | HIGH | Yoga rules ignore classical strength and cancellation conditions: Budhaditya fires on any Sun-Mercury conjunction (about 40 percent of charts); Gajakesari checks only the kendra; Raja yoga uses conjunction only and skips yogakaraka, aspect and exchange; Neecha Bhanga misses several conditions; Kemadruma has no cancellation; Vasumati counts from the Lagna only; Lakshmi ignores the Lagna lord | `yogas.detect_yogas` | Rebuild the yoga catalogue with formal definitions, formation, cancellation and strength fields, each with positive and negative test charts (FX-21) | At least 150 yogas, each tested |
| AG-06 | HIGH | Manglik: incomplete cancellations (sign and house table, Jupiter and Venus aspect, Mars in own sign never cancels because of AG-01), no Venus-based variant, 2nd house included without a school flag. Kaal Sarpa is shown as a classical fact although it is not in the core classical texts. Graha Yuddha finds pairs but never decides the winner | `yogas.detect_doshas` | Make every dosha definition an explicit, sourced, school-flagged rule; label modern doshas as tier C; compute war winners by the stated rule | Each dosha has variants as options and a citation |
| AG-07 | HIGH | Divisional set is incomplete: D16, D20, D27, D40 and D45 are missing although Shodashavarga is claimed; D30 code is duplicated | `vargas.varga_sign` | Implement the five missing vargas, remove the duplicate, add tests against a second implementation | All 16 vargas pass the cross-check |
| AG-08 | HIGH | Decision engine routes user questions by keyword with no negation handling, no scope limit on high-stakes topics (resigning, investing) and no distress handling | `decision.classify_question` | Constrain scope, add intent handling and the TS-04 safeguards; keep the neutral "evaluate both" framing | Reviewed prompt suite passes |
| AG-09 | MEDIUM | Muhurta rules wrong: Panchaka type uses weekday mod 5 instead of the (tithi + weekday + nakshatra + Lagna) mod 9 remainder rule; Bhadra Nivas mapping is wrong (classical: Earth for Moon in Karka, Simha, Kumbha, Meena; Heaven for Mesha, Vrishabha, Mithuna, Vrischika; Underworld for Kanya, Tula, Dhanu, Makara) | `muhurta.full_muhurta` | Fix both rules and add worked-example tests | Tests pass against published examples |
| AG-10 | MEDIUM | Daily Panchang is day-only and incomplete: no night Choghadiya or Hora, no Gulika, Yamaganda, Dur Muhurtam, Varjyam, Amrit Kalam; no Abhijit Wednesday exclusion | `panchang.daily_muhurta`, `muhurta` | Add the missing items and compare to a published Panchang for 20 dates and 5 places | Differences within a minute |
| AG-11 | MEDIUM | Citations are chapter-level only, cite a copyrighted translation as the edition, and list one system curator and one review date for every rule; tier A cannot be justified | `rules_bphs.json` | Verse-level references to the Sanskrit text, original paraphrase, named human reviewers and dates, tier definitions applied by review (KB-16) | Linter requires verse numbers and a named reviewer |
| AG-12 | MEDIUM | Rahu and Ketu aspects, Chandra bala variation by paksha, and other school choices are silently fixed | `evidence`, `gochara` | Make each school choice an explicit setting recorded in the manifest (D-09) | Manifest lists all school settings |

## Next reviews (not yet done)
Jaimini (Chara dasha, karakas, padas), Yogini dasha, Varshaphala (Muntha, Sahams, Mudda dasha), matching scores, Sukshma points, Gochara reading tables, Hindi text correctness, Bhava Chalit reading rules, nodes as lords and dispositors, and the Patrika wording.

## Status after the fix pass (branch fix/astro-review-gaps)

| ID | Status | What changed | What is still missing |
|---|---|---|---|
| AG-01 | DONE (tested) | `contracts/dignity.py`: own signs, Moolatrikona degree ranges, Panchadha Maitri. `markers.dignity` returns EXALTED, DEBILITATED, MOOLATRIKONA, OWN. Each graha carries `sign_lord` and `relation_to_sign_lord`. Precedence: exaltation > Moolatrikona > own sign | The yoga "Saraswati" still tests a FRIEND dignity string that is never produced; it should read `relation_to_sign_lord`. Moon's Moolatrikona range (3-30 vs 4-20) is a school setting |
| AG-02 | OPEN | Not changed | Needs the classical six-fold formulas and worked examples from a reference text. Shadbala numbers are still shown |
| AG-03 | OPEN | Not changed | Predictor weights need a parameter register and calibration (EV-03) |
| AG-04 | DONE (tested) | Decision summaries now show bands (strong, moderate, limited; high, moderate, low) and state they are not calibrated probabilities. The Hindi text is changed too | The numbers still exist internally; no user-facing percentage remains in the summary |
| AG-05 | PARTIAL (tested) | Budhaditya carries `qualified` (false when Mercury is combust). Kemadruma is cancelled by a planet in a kendra from Lagna or Moon, and no longer requires a conjunction | Gajakesari, Raja, Neecha Bhanga, Vasumati and Lakshmi still need full definitions and cancellation rules |
| AG-06 | OPEN | Not changed | Manglik cancellations, Venus variant, Kaal Sarpa tiering, Graha Yuddha winner rule |
| AG-07 | DONE, pending validation | D16, D20, D27, D40 and D45 added; duplicate D30 branch removed. Tests check start signs and range coverage | D45 start rule is ASSUMED and has not been checked against a reference. All five need a second-implementation cross-check |
| AG-08 | OPEN | Not changed | Intent handling and distress safeguards (TS-04) |
| AG-09 | DONE, pending source check | Bhadra Nivas table replaced with the register mapping | Verse reference still needs confirming (AG-11) |
| AG-10 | OPEN | Not changed | Night Choghadiya, Gulika, Yamaganda and the rest need a published Panchang to compare against |
| AG-11 | OPEN | Not changed | Needs named human reviewers and verse-level citations; cannot be done in code alone |
| AG-12 | PARTIAL (tested) | Manifest config now records `school_settings` (Moolatrikona range, Budhaditya and Kemadruma rules, Bhadra table, D45 status, Rahu/Ketu dignity) | Rahu/Ketu aspect and Chandra bala paksha choices are not yet recorded |

Test status: `tests/test_astro_gaps.py` (28 tests) passes. The full suite passes except `test_ui_exposes_ask_and_timeline_tabs`, which also fails on `main` before these changes.

## Status after the second fix pass (branch fix/astro-review-gaps)

| ID | Status | Done in this pass | Still blocked or open, and what unblocks it |
|---|---|---|---|
| AG-01 | DONE | Saraswati now uses Jupiter's maitri (relation field) instead of a dignity string that was never produced | Moon Moolatrikona range (3-30 vs 4-20) stays a recorded school setting; needs reviewer decision |
| AG-02 | PARTIAL | Shadbala rupas and ratio are no longer exposed in graha output; status is NOT_VALIDATED | Full six-fold formulas, worked examples and a second implementation (needs reference text). Internal strength still feeds predictor scores until then |
| AG-03 | PARTIAL | `docs/PREDICTOR_PARAMETERS.md` registers all 14 numeric weight lines as ASSUMED; rule: no weight may be shown as a percentage | Calibration against outcomes (EV-03). Needs data that does not exist yet |
| AG-04 | DONE | Qualitative bands in English and Hindi | None |
| AG-05 | DONE for the listed rules | Budhaditya, Kemadruma, Gajakesari, Raja (exchange, yogakaraka), Neecha Bhanga (planet itself in kendra), Lakshmi (Lagna lord), Saraswati. Vasumati reviewed and left unchanged (upachaya from Lagna) | Full rule catalogue of about 150 yogas (FX-21) is a content task |
| AG-06 | PARTIAL | Manglik cancellation now sees Mars's own and exalted signs correctly (AG-01 fix) | Jupiter-aspect and Venus variants; Kaal Sarpa tier C label; Graha Yuddha winner rule (needs planetary latitude, not yet computed) |
| AG-07 | DONE, pending validation | D16, D20, D27, D40, D45 added; D30 duplicate removed; range and start-sign tests pass | D45 start rule is ASSUMED. Needs a second implementation or published worked example to confirm |
| AG-08 | PARTIAL | Distress safeguard on both question endpoints: returns a supportive, non-predictive message with helplines | Helpline numbers must be verified by the legal and clinical reviewers before release. General intent classification is unchanged |
| AG-09 | DONE, pending source | Bhadra Nivas table replaced with the register mapping | Verse reference (AG-11) |
| AG-10 | OPEN, blocked | Not changed | Needs a published Panchang (Rashtriya Panchang or equivalent) for 20 dates and 5 places to compare against. Not available from this environment |
| AG-11 | OPEN, blocked | Not changed | Needs named human reviewers and verse-level citations. Code alone cannot satisfy this |
| AG-12 | PARTIAL | Manifest records Moolatrikona range, Budhaditya, Kemadruma, Bhadra table, D45 status, Rahu/Ketu dignity and special aspects (marked NOT_VERIFIED), and paksha use | Confirm whether Rahu and Ketu special aspects are applied anywhere; record Chandra bala choice once verified |

Other pending items from the earlier list:
- UI test `test_ui_exposes_ask_and_timeline_tabs`: fixed. The test checked element IDs and JavaScript strings the page does not use. It now checks that the subtabs exist and that every endpoint the page calls is a real route. The UI itself was not broken.
- Lint and type checks: `ruff check` and `mypy` pass on `src` and `tests`. The WeasyPrint typing issue is resolved by a configured override, not an inline ignore.
- Full suite: 182 passed.

Work that cannot be completed from code alone: AG-10, AG-11, the D45 cross-check, the Bhadra verse check, the helpline verification, and the calibration in AG-03. Each needs a named person or an external source.
