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
