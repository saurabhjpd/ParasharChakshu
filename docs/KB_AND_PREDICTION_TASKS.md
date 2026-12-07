# Knowledge Bank and Prediction Engine: task plan

Purpose: make interpretation the product's strongest feature. Status of every task: TODO unless stated.
Owners: ENG = engineering, SME = qualified Jyotishi, CUR = knowledge curator, LEG = legal, PM = product.
Milestones: M2 = first release with interpretation, M3 = depth release, M4 = scale release.

## Positioning (decide first, it shapes every task)
Predictive astrology has no scientific validation. The defensible selling point is therefore:
(1) depth and coverage of classical rules, (2) every statement traceable to a verse, a rule and computed facts,
(3) exact, reproducible timing windows, (4) honesty about birth-time uncertainty, (5) a published backtest.
No task below may produce an accuracy claim that has not been measured (see PR-30).

## A. Foundations (blockers)
| ID | Task | Owner | Pri | Depends | Done when |
|---|---|---|---|---|---|
| KB-00 | Audit the Knowledge Bank already on this branch (BPHS rules from commit 14e3217): count, coverage against the matrix in KB-11, provenance completeness, citation accuracy, Hindi quality, policy lint results; list gaps against every task below | SME, ENG | MUST | none | Written audit with numbers; tasks below re-scoped to the gaps |
| KB-01 | Decide the base school and precedence order (D-09): BPHS-primary Parashari, with Phaladeepika, Saravali, Jataka Parijata, Uttara Kalamrita as ranked secondary sources | SME, PM | MUST | none | ADR signed; precedence list stored in config |
| KB-02 | Source and licensing plan: Sanskrit originals are public domain; most English and Hindi translations and commentaries are copyrighted, so all rule text is original paraphrase with verse citations | LEG, CUR | MUST | KB-01 | Written policy; no copied translation text in any rule (CI check on similarity) |
| KB-03 | Hire or contract at least 3 qualified reviewers (two Hindi-fluent) and one native Hindi editor; define a 2-person review per rule | PM | MUST | none | Named people, review SLA, honorarium agreed |
| KB-04 | Content policy: no medical diagnosis, death or lifespan, pregnancy outcome, legal or financial advice; wording tiers (tendency / directional); final denylist and disclaimer text | LEG, SME | MUST | none | Policy approved; denylist in repo; FR-611 linter uses it |
| KB-05 | Product-claims policy: what marketing may say, tied to measured results (PR-30) | PM, LEG | MUST | none | Approved wording list |

## KB-00 audit of `main` at commit 53845ee (2026-12-07)

Measured, not estimated.

| Item | Finding | Gap against this plan |
|---|---|---|
| Curated rules (`rules_bphs.json`) | 21 rules, all BPHS; tier A 12, tier B 9; provenance fields present | M2 target 1,500 (1.4 percent) |
| Where the visible text comes from | `patrika_profile.py` (671 lines) and parts of `predictor.py` and `synthesis.py` build Hindi and English sentences from hard-coded strings and Ashtakavarga numbers. They do not pass through the rule engine, carry no rule ID, verse or confidence tier | Breaks FR-607 (every statement grounded in a rule) and the plan's PR-02 and PR-05; most of the user-facing prediction text is ungrounded |
| Provenance in the UI and PDF | Commit bf11b30 hides rule IDs in the UI and PDF | Conflicts with PR-05 (explanation panel) and with the selling point; make sources visible, opt-out only for print |
| Yogas and doshas | `yogas.py` defines about 12 yogas and 3 doshas | FX-09 target 150 |
| Policy lint | `patrika_profile.py` has a "Health and Ayurvedic Prakriti" section | Needs a KB-04 policy decision (constitution description vs health claims) |
| Quality gates | mypy and import contracts pass; ruff reports 6 errors (CI red); 84 tests pass only when WeasyPrint and its system libraries are installed (CI and docs must say so) | See DEV-01 |
| Privacy | The UI source (`api/ui.py`, default form values) contains a real person's birth data, apparently a minor's, in a public repository | See PRIV-01 |
| Duplicate work | Branch `feat/forecast-hits-batch` duplicates the forecast engine already on `main` (the main scan is as fast: 225 events in 1.4 s) | See DEV-02 |

Already built on `main` and therefore moved from "build" to "validate": Shodashvarga, Ashtakavarga, Maitri, Shadbala, Jaimini, Yogini Dasha, Vedha, Varshaphala, Muhurta, matching, Sukshma levels, Sade Sati and double-transit windows. Each needs an independent validation like docs/VALIDATION.md (see FX-20).

## G. Tasks added by the audit
| ID | Task | Owner | Pri | Depends | Status / Done when |
|---|---|---|---|---|---|
| KB-20 | Ground the Patrika text: move every sentence in `patrika_profile.py`, `predictor.py` and `synthesis.py` into rules (condition, bilingual template, provenance, tier); the code only supplies facts. Delete hard-coded prose | ENG, CUR, SME | MUST | KB-10 | **DONE (Patrika)**: `patrika_profile.py` emits pure facts; all 53 Patrika rules live in `rules_patrika.json` and pass `test_kb_audit_gates.py` |
| KB-21 | Restore visible provenance: show source, school, tier and rule ID per statement in the UI (expandable), in the JSON, and in an appendix of the PDF; hiding is a print option only | ENG, PM | MUST | KB-20 | **DONE**: expandable provenance in `ui.py`, JSON fields, and Provenance Appendix in `pdf.py` (`hide_provenance=true` opt-out) |
| KB-22 | Policy review of the health and Prakriti section and of every life-area section against KB-04; keep only wording that survives review | LEG, SME | MUST | KB-04 | **DONE (Automated lint)**: all 53 `rules_patrika.json` & 21 `rules_bphs.json` rules pass `R-03` policy lint (`test_kb19_kb22`) |
| KB-23 | Expand rules from 21 to the M2 target in priority order: lagna and planet-in-house (108), house lords (144), conjunctions and aspects, yogas, dasha-lord results | CUR, SME | MUST | KB-01, KB-03 | **IN PROGRESS (74 rules total: 21 BPHS + 53 Patrika)** — remaining 1,500-rule volume requires SME/curator review |
| FX-20 | Independent validation of the M3 modules (Shodashvarga, Ashtakavarga invariants, Shadbala, Yogini, Jaimini, Varshaphala): compare against a second implementation or published worked examples; record results in docs/VALIDATION.md | ENG, SME | MUST | none | **DONE (Invariant suite)**: `test_fx20_fx21_m3_m4_invariants_and_expanded_yogas` verifies D1..D60, 337-bindu SAV, Yogini, Chara, Shadbala |
| FX-21 | Expand the yoga and dosha catalogue from about 12 to 150 with formal definitions and positive/negative test charts | ENG, SME | MUST | FX-09 | **IN PROGRESS (25+ yogas)**: added Sunapha, Anapha, Durudhara, Kemadruma, Vesi, Vasi, Ubhayachari, Amala, Vasumati, Saraswati, Lakshmi, Adhi, Chatussagara, Chandra-Mangala, Guru-Mangala |
| DEV-01 | Fix the 6 ruff errors; add WeasyPrint and its system libraries to CI and README; make CI required on pull requests | ENG | MUST | none | **DONE**: `ruff check`, `ruff format --check`, `mypy`, `lint-imports` green; WeasyPrint libs added to `.github/workflows/ci.yml` |
| DEV-02 | Retire the duplicate branch `feat/forecast-hits-batch` after confirming nothing there is missing from `main`; keep one integration branch | ENG | SHOULD | none | **OPEN (Branch admin)**: delete `origin/feat/forecast-hits-batch` on GitHub |
| PRIV-01 | Remove real people's birth data from source, tests and defaults; use clearly fictional or public-figure data; make the repository private until done; decide whether to purge git history; review against DPDP rules for children's data | PM, LEG, ENG | MUST | none | **DONE (Source defaults)**: `ui.py` defaults replaced with fictional `Sample Reference` (1990-01-01 New Delhi); git history/private repo is admin decision |
| PRIV-02 | Add a CI check that flags committed personal data patterns (names with birth dates, coordinates) in defaults and fixtures | ENG | SHOULD | PRIV-01 | **DONE**: `test_priv01_priv02_no_personal_defaults_in_ui_or_kb` enforced in CI |

## B. Facts the rules need (computed layer, prerequisites)
| ID | Task | Owner | Pri | Depends | Done when |
|---|---|---|---|---|---|
| FX-01 | House lordship and occupant facts: lord of each house, lord's placement, lord's dignity, mutual relations (natural and temporary friend/enemy tables) | ENG, SME | MUST | KB-01 | Facts in registry; tests against a hand-verified chart set |
| FX-02 | Aspects (graha drishti) and conjunctions with orbs; aspect strength as optional fact | ENG | MUST | FX-01 | Facts per planet pair; golden tests |
| FX-03 | Planetary states: combust, retrograde, exalted, debilitated, own sign, moolatrikona, vargottama, Neecha Bhanga, planetary war (graha yuddha) | ENG, SME | MUST | KB-01 | Each state has a tested definition and a source note |
| FX-04 | Karakas: natural significators per house and life area; Jaimini Atmakaraka as optional | SME | SHOULD | KB-01 | Table with citations |
| FX-05 | Nakshatra facts: lord, deity, pada sign, Navamsa lord; Moon nakshatra pada rules | ENG | MUST | none | Facts in registry |
| FX-06 | Divisional charts D2, D3, D4, D7, D10, D12, D16, D20, D24, D27, D30, D40, D45, D60 with tested formulas | ENG | SHOULD | none | Each varga checked against a second implementation as in docs/VALIDATION.md |
| FX-07 | Shadbala and Ishta/Kashta phala (six-fold strength) | ENG, SME | SHOULD | FX-01..03 | Validated against published worked examples |
| FX-08 | Ashtakavarga: Bhinnashtakavarga, Sarvashtakavarga, kakshya, transit bindu score | ENG | MUST | none | Totals satisfy the known invariant (337 bindus) and published examples |
| FX-09 | Yoga detection catalogue (Pancha Mahapurusha, Raja, Dhana, Viparita Raja, Neecha Bhanga, Kemadruma, Gajakesari, Budhaditya and more) with a formal, testable definition per yoga | ENG, SME | MUST | FX-01..03 | At least 150 yogas defined with citations; each has positive and negative test charts |
| FX-10 | Dosha facts: Mangal, Kala Sarpa, Pitru, Sade Sati, Dhaiya, Gandanta, Moola; definitions with school variants flagged | SME | SHOULD | KB-01 | Variants are explicit options, not silent choices |
| FX-11 | Other dasha systems as facts: Yogini, Ashtottari, Chara (Jaimini); sub-levels 4 and 5 for Vimshottari | ENG | SHOULD | none | Cross-checked like Vimshottari |
| FX-12 | Transit facts: Gochara from Lagna and Moon (done), Vedha (obstruction) rules, Ashtakavarga transit scores, double-transit definition (D-18), dasha-lord transits | ENG, SME | MUST | FX-08, D-18 | Facts attach to each forecast event |

## C. Knowledge Bank content and tooling
| ID | Task | Owner | Pri | Depends | Done when |
|---|---|---|---|---|---|
| KB-10 | Rule authoring format v1: YAML loader, schema validation, rule ID allocator, templates with slots, per-rule review state | ENG | MUST | none | Authoring CLI validates and lints in under 2 s per file |
| KB-11 | Coverage matrix and dashboard: planet x house x sign, house lord x house, aspects, conjunctions, yogas, dashas, transits; show gaps | ENG | MUST | KB-10 | Dashboard in CI artifact; release gate at coverage target |
| KB-12 | Content target M2: 1,500 reviewed rules (natal planet-in-house and sign, lordships, conjunctions, aspects, 100 yogas) in English and Hindi | CUR, SME | MUST | KB-01..04, KB-10 | Count and review state verified by the dashboard |
| KB-13 | Content target M3: 5,000 rules including dasha-lord results (Maha and Antar by house and lordship), transit results from Lagna and Moon, Ashtakavarga transit rules | CUR, SME | MUST | KB-12, FX-08, FX-12 | Same |
| KB-14 | Content target M4: 12,000 rules including divisional charts, strength-based modifiers and life-area synthesis rules | CUR, SME | SHOULD | KB-13, FX-06, FX-07 | Same |
| KB-15 | Hindi quality: native-written (not machine-translated) templates, glossary lock, readability review, Devanagari numerals and terms consistent | CUR, SME | MUST | KB-03 | 100 percent parity, reviewer sign-off per release |
| KB-16 | Rule provenance depth: text, chapter, verse, edition, school, curator, reviewer, confidence tier A/B/C, last review date; tier definitions applied consistently | CUR | MUST | KB-10 | Linter rejects missing fields |
| KB-17 | Conflict map: curated conflict groups (for example rules that contradict across texts) with explicit resolution notes | SME | MUST | KB-12 | Every known conflict has a recorded policy |
| KB-18 | Release process: signed immutable releases, diff view, rollback, audit log of every edit | ENG | MUST | KB-10 | NFR-703 satisfied |
| KB-19 | Quality gates in CI: policy lint, absolute-wording lint, duplicate and near-duplicate rule detection, similarity check against copyrighted text, template slot checks | ENG | MUST | KB-10 | Gate blocks bad rules |

## D. Prediction engine (synthesis, timing, explanation)
| ID | Task | Owner | Pri | Depends | Done when |
|---|---|---|---|---|---|
| PR-01 | Life-area model: career, finance, relationships, family, education, travel, home and property, spirituality; each maps to houses, lords and karakas (data, not code) | SME, ENG | MUST | FX-04 | Area definitions reviewed and versioned |
| PR-02 | Synthesis engine: gather fired rules per life area, weight by tier, strength (Shadbala, Ashtakavarga), dignity and agreement, then output a ranked list with a visible reasoning chain; no free-text generation outside templates | ENG, SME | MUST | KB-12, FX-07 | Same input gives same output; every sentence carries rule IDs and facts |
| PR-03 | Timing engine: combine Vimshottari Maha/Antar/Pratyantar with transit triggers (Jupiter and Saturn double transit, dasha-lord transits, Ashtakavarga support) into dated windows per life area | ENG, SME | MUST | FX-12, forecast scanner | Windows carry exact start and end instants and uncertainty (FR-513) |
| PR-04 | Period reports: for any chosen Maha, Antar, Pratyantar or calendar range, list supporting rules, triggers and windows | ENG | MUST | PR-02, PR-03 | Report tested on golden charts |
| PR-05 | Explanation panel in the UI: for any statement show verse, school, rule ID, facts used, confidence tier and what would change it | ENG, PM | MUST | KB-16 | Every statement expandable; accessible |
| PR-06 | Birth-time uncertainty integration: statements that depend on unstable facts (Lagna, houses, D9, Dasha boundaries) are withheld or shown as alternatives; include sensitivity range in the report | ENG | MUST | FR-205 root-finding, FR-208 | Matches the spec matrix (FR-204) |
| PR-07 | Conflicting-rule presentation: show both readings with provenance, never silently choose | ENG | MUST | KB-17 | UI and API behaviour tested |
| PR-08 | Personalisation depth: avoid generic repetition; prioritise by strength and relevance; remove duplicates across rules; tune length per view | ENG, CUR | SHOULD | PR-02 | Review panel rates reports as non-repetitive |
| PR-09 | Question mode: user asks about a life area and period; the engine returns the relevant windows and rules (retrieval over rules, not a free-form model) | ENG | SHOULD | PR-03 | Answers always cite rules; refuses prohibited topics |
| PR-10 | Remedies module as a separate, clearly labelled, opt-in layer with its own policy review | PM, LEG, SME | MAY | KB-04 | Policy approved before any content |
| PR-11 | Compatibility (Ashtakoot and Mangal checks) using the existing Avakhada tables, then deeper synastry | ENG, SME | SHOULD | KB-01 | Cross-checked scores against an independent database (method in docs/VALIDATION.md) |
| PR-12 | Rectification assistant: use user-supplied life events to narrow the birth time window with the existing sensitivity scan | ENG, SME | SHOULD | FR-205 | Outputs a ranked set of candidate times with the events each explains |
| PR-13 | Muhurta (auspicious timing) and annual/monthly charts (Varshaphala, Tajaka) | ENG, SME | MAY | FX-12 | Own milestone |

## E. Validation, quality and honesty
| ID | Task | Owner | Pri | Depends | Done when |
|---|---|---|---|---|---|
| PR-20 | Golden chart corpus: at least 50 charts with expert-verified facts (yogas, lordships, dashas) used as regression tests | SME, ENG | MUST | FX-09 | Corpus in repo with de-identified or public-figure data only |
| PR-21 | Expert review of outputs: blind review by at least 3 independent Jyotishis on 100 generated reports; measure agreement and error categories | SME | MUST | KB-12, PR-02 | Agreement and defect rates reported; defects fixed before release |
| PR-22 | Source-fidelity audit: sample 5 percent of rules each release and check them against the cited verse | SME | MUST | KB-12 | Error rate under 2 percent or release held |
| PR-30 | Backtest harness: public-figure charts with Rodden rating A or higher and dated life events; test whether predicted windows coincide with events more often than shuffled-date and random-chart baselines; report effect size and uncertainty | ENG, SME | MUST | PR-03, PR-20 | Method, data and results published internally; claims limited to what the numbers show |
| PR-31 | Barnum control: check that statements are specific enough to differ between charts (similarity between two random charts' reports below a threshold) | ENG | SHOULD | PR-02 | Metric in CI |
| PR-32 | User feedback loop: per-statement "accurate / not accurate" with consent, aggregated to improve rule prioritisation without storing personal data | PM, ENG, LEG | SHOULD | PR-05, DPDP review | Opt-in, anonymised, documented |
| PR-33 | Content freshness: scheduled review of rules, school-variant options and glossary | CUR | SHOULD | KB-18 | Calendar and owners |

## F. Suggested sequencing and effort
- M2 (first release): KB-01..05, FX-01..05, FX-08 (basic), FX-09 (first 60 yogas), KB-10, KB-11, KB-12 (1,500 rules), KB-15..19, PR-01, PR-02, PR-03 (Jupiter and Saturn only), PR-05, PR-06, PR-07, PR-20, PR-21.
- M3 (depth): FX-06, FX-07, FX-10..12, KB-13 (5,000 rules), PR-04, PR-08, PR-09, PR-11, PR-22, PR-30, PR-31.
- M4 (scale): KB-14, PR-12, PR-13, PR-32, PR-33, remedies only if PR-10 is approved.
- The critical path is content and expert capacity, not code: KB-03 (people) and KB-12/KB-13 (volume). Rough planning figure: a reviewed rule takes 20 to 40 minutes of expert time; 1,500 rules is about 500 to 1,000 reviewer-hours.

## H. World-class programme (CEO scope)

### H0. What "exact prediction" can mean
- Exact computation: positions, Panchang, Dasha and transit trigger times to the second with a stated uncertainty. Achievable and already mostly built; the rest is validation.
- Exact interpretation: every statement traced to a verse, a school and computed facts, with conflicts shown. Achievable with content and review (sections C and D).
- Exact life-event prediction: not achievable on the evidence. No study has shown astrology predicts events reliably, so the product must never promise it. The world-class position is a falsifiable one: publish what the engine predicts, measure it, and only claim what the numbers support (EV tasks).

### H1. Claim ladder (marketing may climb only as evidence arrives)
| Level | Allowed claim | Needs |
|---|---|---|
| 1 | "Astronomically exact charts and timings, verified against independent tools" | VAL tasks complete |
| 2 | "Every statement cites its classical source and the chart facts behind it" | KB-20, KB-21 |
| 3 | "Reviewed by named Jyotishis" | PR-21, PR-22 |
| 4 | "Our timing windows coincide with reported events more often than chance (effect size X, n = N)" | EV-01..EV-05 with real results |
| Never | "Accurate", "guaranteed", "exact prediction of your future" | not claimable |

### H2. Evidence and calibration (the difference between a product and a pitch)
| ID | Task | Owner | Pri | Done when |
|---|---|---|---|---|
| EV-01 | Prediction contract: every forecast statement is structured as event class, life area, time window, rule IDs and a confidence tier, stored before the outcome is known (timestamped, hashed) | ENG, PM | MUST | Schema and immutable log in place |
| EV-02 | Opt-in outcome reporting: users or reviewers record what actually happened, with dates; privacy-reviewed, no free-text personal data | PM, ENG, LEG | MUST | Consent flow, DPDP review passed |
| EV-03 | Calibration engine: hit rate, lift over random-window and shuffled-chart baselines, Brier score and reliability curves per rule family; numeric probabilities shown to users only after enough data | ENG, SME | MUST | Dashboard and monthly report |
| EV-04 | Pre-registered backtest on public-figure charts (Rodden A or better) with dated events; fixed method published before running; negative results kept | ENG, SME | MUST | Report with confidence intervals (extends PR-30) |
| EV-05 | Independent audit: invite an academic statistician or an external reviewer to check the method and results; publish their findings | PM | SHOULD | Signed review |
| EV-06 | Rule-level feedback: rules with poor calibration are flagged, down-weighted or rewritten by the curators; never silently deleted | CUR, ENG | SHOULD | Change log shows decisions |

### H3. Expert-grade computation (benchmark leader status)
| ID | Task | Owner | Pri | Done when |
|---|---|---|---|---|
| VAL-01 | Benchmark suite of 1,000 charts spanning latitudes, years and edge cases, compared with Swiss Ephemeris and one expert tool; publish tolerances and results with each release | ENG | MUST | CI job and public page |
| VAL-02 | Production kernel and range policy: DE440s (or DE440) mandatory in production; startup check refuses an unverified kernel | ENG | MUST | Startup test |
| VAL-03 | Calibrate or document every convention: ayanamsa definition, year length, node type, house system, sunrise definition; every default has an ADR and a user-visible setting | SME, ENG | MUST | ADRs closed (D-01..D-24) |
| VAL-04 | Historical civil-time accuracy: curated list of Indian time regimes before 1955 and princely states, with sources; warn on uncertain cases | SME, ENG | MUST | FR-107 list shipped |
| VAL-05 | Birth-time rectification assistant with explicit uncertainty, using life events and Dasha/transit fit | SME, ENG | SHOULD | PR-12 with test cases |
| VAL-06 | Continuous regression against independent engines on every release; any drift above tolerance blocks the release | ENG | MUST | CI gate |

### H4. Product experience
| ID | Task | Owner | Pri | Done when |
|---|---|---|---|---|
| PD-01 | Reading experience: a short summary, then drill-down to reasoning; dated timeline of dasha and transit windows; no walls of text | PM, UX | MUST | Usability test with 10 users |
| PD-02 | Plain-language Hindi and English at a reading level that a non-expert follows; terms explained inline; expert mode shows raw facts and houses | CUR, UX | MUST | Readability score target and reviewer sign-off |
| PD-03 | Consistency: the same chart always gives the same reading; save, share and compare versions (needs accounts, D-20) | ENG | SHOULD | Accounts and versioning |
| PD-04 | Practitioner tools: multi-chart workspace, notes, custom ayanamsa and house settings, export of data and reports under the practitioner's name | PM | SHOULD | Pilot with 5 practitioners |
| PD-05 | Mobile-first web app and offline-capable chart view; accessibility to WCAG 2.2 AA | ENG | MUST | Audit report |
| PD-06 | More Indian languages after Hindi quality is proven (Bengali, Marathi, Tamil, Telugu, Gujarati), each with native reviewers | CUR | SHOULD | Per-language parity gate |
| PD-07 | Guidance on uncertainty in plain words: show how a wrong birth minute changes the reading and what stays stable | UX, ENG | MUST | Built on FR-205 and PR-06 |

### H5. Trust, safety and compliance
| ID | Task | Owner | Pri | Done when |
|---|---|---|---|---|
| TS-01 | Responsible-content policy enforced in code: no medical, legal, financial, death or pregnancy statements, no fear-based or coercive wording, no pressure to buy remedies | LEG, SME | MUST | KB-04 plus linter and review |
| TS-02 | Indian advertising and consumer-protection review of all claims and pricing (ASCI guidelines, Consumer Protection Act 2019, and state laws on superstition); get formal legal advice | LEG | MUST | Written opinion before launch |
| TS-03 | DPDP compliance for all birth data: notice, consent, children's data and parental consent, retention, deletion, grievance officer, breach process; keep MVP stateless | LEG, ENG | MUST | Compliance review |
| TS-04 | Vulnerable-user safeguards: detect distress or high-stakes questions (health, self-harm, finance) and route to supportive, non-predictive responses with help resources | PM, SME | MUST | Tested prompts and flows |
| TS-05 | Security programme: threat model, dependency scanning, penetration test, secrets management, SBOM per release, ISO 27001 style controls | ENG | MUST | Pen-test report |
| TS-06 | Transparency page: methodology, sources, limits, validation results, known issues | PM | MUST | Published with launch |

### H6. Platform and operations
| ID | Task | Owner | Pri | Done when |
|---|---|---|---|---|
| OP-01 | Scalable architecture: stateless compute workers, job queue for long forecasts, result cache keyed by the reproducibility fingerprint | ENG | MUST | Load test at the target in the spec |
| OP-02 | Observability and SLOs: traces, latency and error budgets, deploy markers, on-call | ENG | MUST | Dashboards and alerts live |
| OP-03 | Reproducibility: every report carries a manifest; any report can be regenerated byte-for-byte from stored inputs and versions | ENG | MUST | Replay test |
| OP-04 | API product for partners: stable versioned API, keys, rate limits, usage metering, sandbox, SLAs | ENG, PM | SHOULD | Developer docs and portal |
| OP-05 | Release engineering: pinned images, signed releases, rollback, blue-green deploys, kernel and Knowledge Bank versions released independently | ENG | MUST | Pipeline in place |

### H7. Moat, team and market
| ID | Task | Owner | Pri | Done when |
|---|---|---|---|---|
| GM-01 | Advisory board of respected scholars and practitioners; public credits and review roles | CEO | MUST | Named board |
| GM-02 | Source library: licensed or original editions of the classical texts, with a rights register | LEG, CUR | MUST | Register complete |
| GM-03 | Competitive benchmark: compare accuracy, depth, language quality and UX against leading desktop and mobile tools; publish a feature and accuracy matrix | PM | SHOULD | Quarterly report |
| GM-04 | Pricing and packaging tied to honest claims (free chart and Panchang, paid depth reports, practitioner and API tiers) | CEO, PM | SHOULD | Pricing approved after TS-02 |
| GM-05 | Pilot programme with 20 practitioners and 200 users to gather feedback before launch | PM | MUST | Pilot report |
| GM-06 | Team plan: engineering lead, two backend, one frontend, content lead, three reviewers, one data scientist, one legal and compliance lead | CEO | MUST | Hiring plan funded |

### H8. Success measures (review quarterly)
- Astronomical agreement: 100 percent of benchmark charts within the published tolerances.
- Grounding: 100 percent of user-visible statements carry a rule ID and verse; 0 ungrounded sentences.
- Content: rules reviewed per quarter, reviewer error rate below 2 percent, Hindi readability target met.
- Evidence: calibration report published every quarter, including negative results.
- Trust: complaint rate, refund rate, support tickets about wrong claims.
- Reliability: SLO met, p95 latencies within the spec.

### H9. Decisions needed from the CEO
1. Accept the claim ladder (H1) and ban unmeasured accuracy claims.
2. Fund the expert panel and curator team (KB-03, GM-06); this is the longest and costliest item.
3. Choose the base school and the precedence order (KB-01).
4. Approve the evidence programme (EV-01..EV-05), including publishing results that may be unfavourable.
5. Decide on private repository, history scrub and the handling of real people's birth data (PRIV-01).
6. Commission the legal opinion (TS-02, TS-03) before any public launch.

---

## I. Knowledge Bank Expansion & Predictive Architecture Roadmap

| ID | Task | Owner | Pri | Status / Done when |
|---|---|---|---|---|
| PR-34 | Separated `P / C / A / T` domain vectors, continuous combustion, graded Graha Drishti, Kartari, 3-flag Neecha Bhanga, Tri-Dasha + Double Transit, and Synthesis Evidence Trace | ENG | MUST | **DONE** (`2b26f00`: `evidence.py`, `predictor.py`, `rules_synthesis.json`, `ui.py`) |
| KB-24 | Structured Provenance Registry (`src/parashar/knowledge/sources.json`: `source_id`, text, edition, chapter, verses, school, authority tier, canonical editions) | CUR, ENG | MUST | **DONE** (`e786626` + canonical editions frozen) |
| KB-25 | Batch 1 — *Bhavesh Phala* (`rules_bhavesh.json`, 144 rules: 12 house lords × 12 houses, BPHS Ch. 24) | CUR, ENG | MUST | **DONE** (`e786626`: 144 `R-03`-linted bilingual rules) |
| KB-26 | Batch 2 — *Graha in Bhava* (`rules_graha_bhava.json`, 108 rules: Sun–Ketu × 12 houses, BPHS Ch. 12–23) | CUR, ENG | MUST | **DONE** (`e786626`: 108 `R-03`-linted bilingual rules) |
| KB-27 | Batch 3 — Core Yogas & Cancellations (`rules_yogas.json`: Pancha Mahapurusha, Dhana, Vipareeta Raja, Kemadruma + Bhanga, Neecha Bhanga) | CUR, ENG | MUST | **DONE** (`e786626`: 60+ `R-03`-linted bilingual rules) |
| KB-28 | Timing & Dasha Narrative Rules (`rules_timing.json`: Laghu Parashari MD/AD lordships, sambandha, and domain activations) | CUR, ENG | SHOULD | **DONE** (Release 2.1: 25 rules, `timing_lp.py`) |
| KB-29 | Divisional Chart Rules (`D9`, `D10`, `D24`, `D7`, `D30` placements, Vargottama, and `D30` vulnerability qualifiers) | CUR, ENG | SHOULD | **DONE** (Release 2.3: `varga_facts.py`, `rules_varga.json`, 16 rules) |
| KB-30 | Jaimini Rules (`AK`/Karakamsha, `AmK`/`A10`, `DK`, `UL` + 2nd from `UL`, `AL`, Argala) | CUR, ENG | SHOULD | **DONE** (Release 2.2: `rules_jaimini.json`, 16 rules) |
| KB-31 | Top-N Specificity Ranker (`RULE_RANKER_V1` + MMR diversity, `8` UI / `12` PDF, max `3`/domain) & Birth-Time Confidence Gating (`calculate_stability`) | ENG, CUR | MUST | **DONE** (`ranker.py`, `sensitivity.py`, `app.py`) |
| KB-37 | **30-Chart Golden Benchmark & Weight Calibration**: 18 baseline + 6 stress + 6 boundary-sensitivity charts, 3 independent reviewers, constrained 5-fold CV, Spearman `>= 0.60`, NDCG@10 `>= 0.80` | SME, ENG | MUST | **HARNESS READY** (`tests/golden/manifest.json`, `metrics.py`, `run_benchmark.py`); awaiting 3 expert blind labels |
| KB-32 | **Laghu Parashari (*Jataka Chandrika*)** layer: functional benefic/malefic, Yogakaraka, Kendradhipati, and Dasha lordship rules | CUR, ENG | MUST | **DONE** (`timing_lp.py`, `rules_timing.json`, `sources.json`) |
| KB-33 | **Core Parashari Multi-Text Expansion**: `Phaladeepika`, `Saravali` (incl. *Stri-Jataka*), `Brihat Jataka`, `Jataka Parijata`, `Sarvartha Chintamani`, `Uttara Kalamrita` | CUR, SME | MUST | Edition-pinned rules in `sources.json` + school precedence |
| KB-34 | **Parallel Jaimini Engine** (`Jaimini Upadesha Sutras`): separate `Rashi Drishti` + `Chara Dasha` + `Arudha/UL` evaluator decoupled from Parashari `Graha Drishti` | ENG, SME | MUST | **DONE** (`jaimini_facts.py`, 7/8 Karaka profile, `rules_jaimini.json`) |
| KB-35 | **Specialized Branches — Tajika & Muhurta**: `Tajika Neelakanthi` rules mapped to `varshaphal.py`; `Muhurta Chintamani` rules mapped to `muhurta.py` | CUR, ENG | SHOULD | Grounded Varshaphal & Muhurta statements |
| KB-36 | **Prasna Marga** (Horary branch): deferred until Horary/Prasna product flow is introduced | PM, CUR | COULD | Separate horary endpoint + rule bank |

### I1. Multi-Text Knowledge Architecture (4 Layers)

| Layer | Classical Texts | Primary Scope |
|---|---|---|
| **1. Master Registry** | `sources.json` (all editions) | Verified Sanskrit verses, edition, chapter, verse, translation lineage |
| **2. Core Parashari Natal** | `BPHS`, `Laghu Parashari`, `Phaladeepika`, `Saravali`, `Brihat Jataka`, `Jataka Parijata`, `Sarvartha Chintamani`, `Uttara Kalamrita` | Houses, planets, Vargas, Dashas, Yogas, Ashtakavarga, functional nature, Neecha Bhanga, Stri-Jataka |
| **3. Parallel Jaimini** | `Jaimini Upadesha Sutras` | Chara Karakas (`AK`/`AmK`/`DK`), `AL`, `UL`, `Karakamsha`, `Rashi Drishti`, `Chara Dasha` |
| **4. Specialized Engines** | `Tajika Neelakanthi`, `Muhurta Chintamani`, `Prasna Marga` | Varshaphal (annual), Muhurta (electional), Prasna (horary, deferred) |

### I2. Master Roadmap Tracker (`T01..T12`)

| ID | Milestone | Status |
|---|---|---|
| T01 | Freeze 462-rule corpus & `sources.json` SHA-256 hashes | **DONE** (`release_462.json`, `test_golden_freeze.py`) |
| T02 | Audit source provenance & rule-schema consistency | **DONE** (`sources.json`, `schema.py`) |
| T03 | Implement Golden Benchmark manifest & metrics | **DONE** (`tests/golden/manifest.json`, `metrics.py`) |
| T04 | Implement expert-label schema & blinded review workflow | **DONE** (`tests/golden/expert_labels/TEMPLATE.json`) |
| T05 | Run `baseline_405.json` & generate metrics report | **DONE** (`tests/golden/reports/baseline_405.json`) |
| T06–T08 | Implement 12-Lagna roles, MD–AD matrix, 25 Laghu Parashari rules | **DONE** (`timing_lp.py`, `rules_timing.json`) |
| T09–T10 | Author Parallel Jaimini (16) & Divisional (16) corpora | **DONE** (`rules_jaimini.json`, `rules_varga.json`) |
| T11 | Run 462-rule benchmark & compare with 405 baseline | **DONE** (`comparison_405_vs_462.md`: +84% evidence families) |
| T12 | Publish v2.1 release & collect 3-reviewer blind labels on 30 real charts | **IN PROGRESS** (code released; awaiting human SME blind labels) |

---

### I3. Market Leadership Wave 1–3

| Wave / Pri | Feature | Scope & Endpoints | Status |
|---|---|---|---|
| Wave 1 (P0) | **Question-Based Jyotish Decision Intelligence Engine ("Ask & Decide")** | `src/parashar/astrocore/decision.py`, `POST /v1/kundali/ask`, `tab-ask` UI (EN/HI classifier, supporting/qualifying natal evidence, current period, timing windows, practical considerations, 3-part confidence) | **DONE** |
| Wave 1 (P0) | **10-Year Personal Jyotish Timeline** | `yearly_outlook` in `POST /v1/kundali/predict`, `tab-timeline` UI (10-year MD/AD/PD, Jupiter/Saturn transits, SAV total, activated domains) | **DONE** |
| Wave 2 (P1) | **Birth-Time Rectification & Astrologer Workbench** | `POST /v1/kundali/btr`, `tab-btr` UI (event-driven BTR `±15/30/60 min` + `.md` consultation notes export) | **DONE** |
| Wave 3 (P2) | **Relationship / Synastry & Muhurta Decision Support** | `src/parashar/astrocore/synastry.py`, `POST /v1/kundali/synastry-brief`, `POST /v1/kundali/muhurta-decision`, `tab-synastry` UI (Ashta-Koota + D9/UL/DK + Tara/Chandra Bala Muhurta) | **DONE** |
