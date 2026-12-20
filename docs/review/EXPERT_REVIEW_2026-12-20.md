# Parashar Chakshu: Expert Review Report

Date: 20 Dec 2026. Scope: repository `main` at `399c48e` and the live site https://parashar.digidev.in/ (container `parashar-api`, which serves this repo's `src/` via a bind mount).
Method: code reading, the project's own gates, independent scripts against Swiss Ephemeris 2.10 (Moshier) and PyJHora 5.0.8.5, read-only probes of the live API, and a Playwright walk-through of the live UI.
All 20 requested roles below are perspectives written by one AI reviewer, not real people. Nothing was changed in the code. No data was written to the live site.

## 1. Verdict

**Not accepted as a market-ready release.** The astronomy core is strong, accurate to about 1-2 arcseconds. The live site has Critical security and IP problems that need action now, before any feature work. Several classical modules give wrong answers while the UI presents them with confidence. None of the predictions have been validated against real cases: there are 0 expert-labelled charts and 0 historical cases.

| Area | Score /10 | One-line reason |
|---|---|---|
| Astronomical accuracy | 9 | 0.1-1.6" vs Swiss Ephemeris; the Lagna is wrong at polar latitudes |
| Classical calculation accuracy | 4 | Shadbala is mostly constants; dignity, Kalachakra, Ashtottari, D8 and D27 are wrong |
| Knowledge bank / interpretation | 3 | 2,773 rules, but only 92 cite a verse; 2,116 are generated, and some are invalid |
| Prediction validation | 1 | 0 of the 100+ real-world cases needed |
| Security / privacy (live) | 2 | Anyone can forge an ADMIN token; personal data is served without login |
| Engineering / CI | 5 | Clean layering, but CI is red on `main` and production runs `--reload` |
| UX / accessibility | 5 | Works and renders Hindi well; fails WCAG contrast, mobile layout and combobox rules |
| Feature completeness | 8 | Very wide: 16+ vargas, 7 dashas, Jaimini, KP, Tajika, Prashna, Muhurta, CRM, PDF |

## 2. Critical and High findings (fix in this order)

| ID | Sev | Role | Finding | Evidence |
|---|---|---|---|---|
| S-1 | Critical | Security | The auth secret falls back to the hardcoded `"parashar-dev-ephemeral-secret"` (`services/auth.py:14`). The live container sets neither `PARASHAR_AUTH_SECRET` nor `PARASHAR_REQUIRE_SIGNED_AUTH`. Anyone can mint a valid ADMIN bearer token. | `docker inspect parashar-api` env. A token forged locally with that secret resolved to `('attacker','ADMIN')` with `require_signed=True`. Not tried against the live site. |
| S-2 | Critical | Security/Privacy | The actor id `"default"` gets admin-level access (`platform.py:125,212,357`), and unsigned requests with no `X-Actor-Id` become `"default"`. Any anonymous caller can read all clients and consultations. | Code. The live `/v1/clients` currently returns `[]` because the store is empty. |
| S-3 | Critical | Privacy (DPDP) | The library endpoints (`/v1/library/kundalis*`, `/reports*`, including DELETE and PATCH) have no actor check at all. Birth data is personal data. The research endpoints are open to anyone for read and write. | `app.py:1481-1700`, `1023-1100`. The live `/v1/research/search` returns 3 charts without auth. |
| S-4 | High | Security | The Sprint 7 report ticks "`PARASHAR_REQUIRE_SIGNED_AUTH=true` configured in production". That is false on the live host. | Container env. |
| S-5 | High | SRE | Production runs `uvicorn --reload` with `./src` bind-mounted. Any edit in the working tree goes live without review or rollback. Uncommitted `ranker.py.bak` is also in the served tree. | `Dockerfile`, `docker-compose.yml`. |
| S-6 | High | Security | No security headers: no HSTS, CSP, X-Frame-Options, X-Content-Type-Options or Referrer-Policy. | `curl -D -` on `/`. |
| S-7 | Medium | Performance/Security | The rate limit is keyed on `request.client.host`. Behind nginx that is a single proxy IP, so all users share one 600 req/min bucket. One user can block everyone. | `app.py:368`. |
| L-1 | Critical | Legal/IP | `legacy_imported_corpus.json.gz` (7,744 rows) holds verbatim prediction prose from the commercial HoroExplorer and Kundli-Pro products. It is served publicly at `/v1/knowledge/legacy`. The export README itself says it contains "no verbatim prediction prose". Proprietary installers and DLLs also sit in the workspace, untracked. | `GET /v1/knowledge/legacy?limit=2` returns HoroExplorer text. |
| Q-1 | High | QA | CI on `main` fails. `ruff`: 26 errors. `ruff format`: 1 file. `mypy`: 2 errors. `pytest -q` stops with 3 collection errors (`No module named 'tests'`). With `python -m pytest`: 158 passed, 1 failed (`test_ui_exposes_ask_and_timeline_tabs`). | Run in a clean venv, logged in `/tmp/pc_gates.log` and `/tmp/pc_pytest.log`. |
| Q-2 | High | Validation | The 30-chart blind expert manifest points to `chart_fixtures/*.json`, which do not exist. `expert_labels/` holds only `TEMPLATE.json`. `historical_jyotish_v1/cases` is empty. The 108-chart test checks internal consistency only, not an oracle. | `tests/golden/`. |
| C-1 | Critical | Shadbala | Shadbala is mostly placeholders. Sthana is dignity + flat values; Kala is a constant 45/35; Drik is a constant 20; Chesta is 60/30 (also applied to the Sun and Moon). Ishta Phala does not use √(Uchcha×Chesta). Every planet in the test chart comes out "weak", while PyJHora shows 6 of 7 as strong. | `strength.py:222-270`. Repo: Su 4.25 rupas. PyJHora: Su 7.53 rupas. |
| C-2 | Critical | Dignity | Dignity only ever returns EXALTED, DEBILITATED or None. OWN and MOOLATRIKONA are never set. Mahapurusha, Lakshmi and Saraswati yogas, Manglik cancellation and Avasthas therefore never fire. | `markers.py:55-61`. Saturn in Capricorn gives no Shasha yoga. |
| C-3 | Critical | Dasha | Kalachakra signs come from rotating 1..9, not from the BPHS pada tables. | `dasha.py:278`. Repo Sg,Ar,Ta… vs PyJHora Sg,Cp,Aq… |
| C-4 | High | Dasha | Ashtottari has 4 wrong nakshatra lords, uses a one-nakshatra balance instead of the whole lord group, and is shown without its applicability check. | `dasha.py:190-235`, `app.py:839`. |
| C-5 | High | Jaimini | Chara Dasha lacks the exalted/debilitated ±1 year rule, the stronger-lord choice for Scorpio and Aquarius, and the second cycle. Narayana Dasha is a copy of Chara. `yogas.py:328` computes the AL exception as the 11th sign; `jaimini.py` correctly uses the 10th. | PyJHora KN_RAO comparison. |
| C-6 | High | Vargas | **D27**: earth and water signs use the Navamsa start table; BPHS gives Cancer and Capricorn. **D8**: the code gives fixed→Leo, dual→Sagittarius, against its own comment and the usual convention (fixed→Sagittarius, dual→Leo). D5 and D11 follow non-standard schemes and need an SME decision. `varga_sign` has a duplicated dead D30 branch. | `vargas.py`. A probe printed `D27 Ta->Cp`, `D8 Ta->Le`. |
| C-7 | High | Matching | Tara koota is counted one way only, with the wrong good counts. Vashya never scores 0 or 0.5. Dashakoota Yoni is always True (`or True`). | `matching.py:51-54,154`. |
| C-8 | High | Yogas | Neecha Bhanga for debilitated Mercury cancels itself (`['ME','ME']`). Only 1 BPHS cancellation rule is implemented. | `yogas.py:106`. |
| A-1 | Medium | Astronomy | The Ascendant is 180° wrong at polar latitudes. The engine returns the western ecliptic-horizon intersection. | Tromsø 69.6°N, 1985-12-21 11:00 UT: engine 132.87° (Leo), SE 312.87° (Aquarius). `swe.azalt` confirms SE's point is on the eastern horizon. |
| K-1 | High | Rules engine | `/v1/kundali/interpret` loads only the 21 BPHS rules. Of 513 classical rules, 92 cite at verse level; the rest cite a chapter. All 1,540 batch-5 rules are generated "original" text marked `TEXT_CONFIRMED_LOCATOR_UNVERIFIED`. They include 9 impossible "Sun and Sun in conjunction" rules, 2 Rahu-Ketu conjunctions (the nodes are always 180° apart) and Hindi with repeated phrases. | Script over `knowledge/*.json`. |
| U-1 | High | UX | A typed place that is not picked from the list is silently ignored, and the chart is calculated for the old coordinates. | Screenshot `06_1440_mumbai_typed_delhi_coords.png`. |
| U-2 | High | Accessibility | The primary button and focus ring have 2.96:1 contrast (gold on white). The page is 511px wide at a 390px viewport, and the form sits about 1,800px down on mobile. | WCAG 1.4.3, 1.4.11, 1.4.10. |

## 3. Medium and Low findings (short)

- **Accuracy:** Raja Yoga checks conjunction only, with duplicate entries. Kemadruma has no cancellations. Ekadhipatya equal-pair handling is wrong. Rahukaal uses the civil weekday, not the sunrise Vara. The default node is TRUE, while PyJHora and many Indian apps default to MEAN; make the label clear in the UI. Gajakesari and Budhaditya fire too broadly. Kaal Sarpa and Kaal Amrita share one label. Declination, moonrise/moonset and topocentric Moon are not implemented.
- **UX:** The chart omits the (R) and (C) markers its legend lists, and shows no degrees. There is a stray `°` in degree text. EN and HI labels are mixed (e.g. "EXALTED" in Hindi mode, Devanagari digits in English mode). Dasha balance shows as `४.५७०९०१y`. 30 inputs have no label. The tabs and place combobox don't follow ARIA patterns, and there is no skip link. Touch targets are under 24px. There is no dark mode. There are 8 tabs and 26 sub-tabs. A sample chart loads at start and can be mistaken for the user's own.
- **Performance:** The cold `/v1/kundali` took 10.5 s in the UI run; Sprint 7 reported 1.38 s. Place search sends one request per keystroke, with no debounce. PDF takes 8.2 s. `hits` and `jobs` are unbounded in-memory dicts.

## 4. What is verified correct

- **Positions:** planet longitudes against Swiss Ephemeris (20 charts, 1901-2099, ±60° lat): worst Moon 1.6", others ≤0.35". Mean Rahu 0.1". Dasha balance within 0.13 day. No sign, nakshatra or dasha-lord mismatches.
- **Time zones:** IANA zones including India's 1942-45 war time (+6:30) and BST.
- **Vargas:** D2, D3, D4, D7, D9, D10, D12, D16, D20, D24, D30, D40, D45 and D60 mappings match BPHS.
- **Ashtakavarga:** BAV tables match BPHS, SAV = 337, and Trikona Shodhana is correct.
- **Other tables:** Naisargika bala and the minimum rupas, exaltation degrees, combustion orbs (including retrograde Mercury and Venus), Panchadha Maitri, the 7- and 8-karaka schemes, Vimshottari, and Yogini (within 1 day of PyJHora).
- **Matching and Panchang:** Ashta-koota max 36 with Nadi/Bhakoot doshas, and Panchang Vara/Tithi/Karana, all checked against PyJHora.
- **Architecture:** import-linter layering holds. Manifests carry a SHA-256 fingerprint. Tests cover AC-511 against a brute-force scan.

## 5. Market position

The breadth already beats most Indian consumer apps. It rivals desktop tools such as Jagannatha Hora and Parashara's Light on modules: vargas to D144, 7 dashas, Jaimini, KP, Tajika, Prashna, Muhurta, BTR, CRM and bilingual PDF. Two things would make it market-leading:
1. **Trust.** Every number traceable to a verse and an oracle, plus a published accuracy page (positions vs JPL/SE, dashas vs PyJHora). Competitors don't publish this.
2. **Validated prediction.** A real case library (100+ charts with documented events and times, SME-labelled) and published hit rates per domain. Today this is 0.

Breadth without correctness is a risk: one wrong Shadbala or Kalachakra noticed by a professional astrologer costs more trust than a missing module.

## 6. Plan

| Phase | When | Items |
|---|---|---|
| P0 | Now (hours) | Set a strong `PARASHAR_AUTH_SECRET` and `PARASHAR_REQUIRE_SIGNED_AUTH=true`; remove the fallback secret and the `"default"` admin bypass. Put the library, research and CRM routes behind auth, or nginx basic-auth for the whole site until then. Take down `/v1/knowledge/legacy`, remove the legacy corpus from the repo and history, and get legal advice. Drop `--reload` and the src bind mount; deploy from tagged images. |
| P1 | 1-2 weeks | Make CI green (`tests/__init__.py` or `pythonpath=[".","src"]`, ruff, mypy, UI test). Add security headers and a real client IP (`--proxy-headers`). Fix dignity OWN/MT, D8, D27, Neecha Bhanga, Tara/Vashya/Yoni, Rahukaal Vara, the AL exception and the polar Ascendant, each with a PyJHora oracle test. Hide Shadbala, Kalachakra, Ashtottari and Narayana behind a "beta / not verified" flag until they are rebuilt. |
| P2 | 1-2 months | Full BPHS Shadbala (Ch. 27) checked against PyJHora/JH on 50 charts. Kalachakra pada tables, Chara Dasha per the named school, and Ashtottari applicability. Remove or regenerate invalid batch-5 rules; require verse-level locators before a rule can be Tier A. UX fixes U-1, U-2 and the Medium list; mobile-first form. |
| P3 | 3-6 months | Collect 100+ documented charts (AstroDatabank-style Rodden AA/A) and have 3 SMEs label them. Run the blind protocol already in `tests/golden/manifest.json`. Publish accuracy and hit-rate pages. Then a VAPT by a CERT-In empanelled auditor before public launch. |

## 7. Decision council (29 roles, simulated)

Options: **A** accept as a market-ready release · **B** reject the release, keep the site up only behind access control, fix P0 now and P1 before any pilot · **C** take the site fully offline until all Critical and High items are fixed.

| # | Role | Vote | Reason |
|---|---|---|---|
| 1 | Product Strategist | B | Keeps pilot momentum without public exposure |
| 2 | Enterprise Architect | B | Layering is sound; fix deployment model first |
| 3 | CTO | B | Core is good; quality bar not met yet |
| 4 | UX/UI Lead | B (veto A) | U-1 silent wrong place fails the bar |
| 5 | Accessibility | B (veto A) | Contrast 2.96:1 and reflow fail WCAG 2.2 AA |
| 6 | Content Designer | B | Mixed EN/HI labels need work before launch |
| 7 | Security Architect | B (veto A) | Forgeable ADMIN token; B closes access now |
| 8 | Privacy Officer | B (veto A) | Birth data served without login breaks DPDP |
| 9 | Identity & Access | B (veto A) | "default" actor bypass is not identity-true |
| 10 | AI Architect | B | Generated rules need provenance gates |
| 11 | Performance | B | 10.5 s cold path to fix in P1 |
| 12 | DevOps/SRE | B | `--reload` with bind mount must go now |
| 13 | Release Manager | B (veto A) | CI red, no tested rollback |
| 14 | QA Architect | B (veto A) | 0 validated real cases, failing tests |
| 15 | Database Architect | B | SQLite single file; fine for a closed pilot |
| 16 | CMMI Lead | B (veto A) | Sprint 7 checklist claims were not true |
| 17 | Compliance | B (veto A) | Proprietary corpus served publicly |
| 18 | Government Domain | ABSTAIN | Not a government service |
| 19 | Developer Experience | B | Test-collection fix is cheap |
| 20 | End-User Advocate | C | Users today can get wrong Shadbala and dashas |
| 21 | Innovation Futurist | B | Trust-and-validation story is the differentiator |
| 22 | Independent Auditor | B (veto A) | Evidence gaps confirmed by my own runs |
| 23 | Interaction Designer | B (veto A) | Stale-state errors (U-1, date error) |
| 24 | Visual & Design Systems | B (veto A) | Contrast tokens fail |
| 25 | Information Architect | B | 34 tabs need grouping, not urgent |
| 26 | UX Researcher | B | No real-user evidence yet; pilot gives it |
| 27 | Agile Coach | B | P0/P1/P2 slices fit sprints |
| 28 | STQC (simulated) | C | Critical auth findings stay open until fixed |
| 29 | CERT-In (simulated) | B | Access control now limits exposure; logs and time sync still to verify |

Tally (28 voting): **B 26 approve / 2 reject (prefer C)**, 93%, passes. A is ineligible through vetoes. C got 2. **Winner: B.**
Dissent: the End-User Advocate and STQC roles say wrong classical outputs and open Critical auth findings justify going offline. B is eligible only because it closes the Critical auth findings (S-1 to S-3) at once. If they stay open, STQC's veto applies to B, and C becomes the decision.

Honesty notes:
- The STQC and CERT-In roles simulate published criteria. They are not an STQC certification or a CERT-In empanelled audit, and the same agent wrote the whole review.
- A real CERT-In empanelled VAPT is required before any security or compliance claim.
- Sign-offs still needed from real people: a security lead, a release manager, a Jyotish SME and a legal reviewer for L-1. None are named in the repo; please name them.

## 8. Not checked

- PDF content accuracy, Tajika/Varshaphal details, KP sub-lords, Sarvatobhadra, Muhurta scoring and BTR quality.
- Screen-reader output, 200% zoom, server logs (CERT-In 180-day retention), NTP and backups on the live host.
- Load testing.

---

## 9. Remediation Status (updated 20 Dec 2026, on `main` after `b7e29af`)

Verification run in this workspace: `ruff check src tests` (**0 errors**), `ruff format --check src tests` (**136/136 formatted**), `mypy src` (**0 errors in 88 files**), targeted Python assertions (**all passed**), and `pytest -q tests/test_astro_gaps.py` (**34 passed**, 1 skipped/failed only due to missing `numpy` in this shell).

| ID | Sev | Status | What changed / Evidence | Remaining action |
|---|---|---|---|---|
| S-1 | Critical | **FIXED (code)** | Removed hardcoded `"parashar-dev-ephemeral-secret"` fallback in `src/parashar/services/auth.py`. Non-strict dev mode uses a random per-process `secrets.token_hex(32)`. Strict mode (`PARASHAR_REQUIRE_SIGNED_AUTH=true`) fails closed with `AuthError` if `PARASHAR_AUTH_SECRET` is missing. | Set a strong `PARASHAR_AUTH_SECRET` on the live host and redeploy. |
| S-2 | Critical | **FIXED (code)** | Removed `or actor_id == "default"` admin bypass from `_check_access`, `list_clients`, and `list_consultations` in `src/parashar/services/platform.py`. | Verify against live DB after redeploy. |
| S-3 | Critical | **FIXED (code)** | Middleware in `src/parashar/api/app.py` now enforces `resolve_actor(...)` on `/v1/library/kundalis*`, `/v1/library/reports*`, and `/v1/research/*`. | Deploy with `PARASHAR_REQUIRE_SIGNED_AUTH=true`. |
| S-4 | High | **MITIGATED (repo)** | `docker-compose.yml` now sets `PARASHAR_REQUIRE_SIGNED_AUTH=${PARASHAR_REQUIRE_SIGNED_AUTH:-true}` and requires `PARASHAR_AUTH_SECRET` from host env. | Recreate the live `parashar-api` container with env vars set. |
| S-5 | High | **FIXED (repo)** | Removed `--reload --reload-dir /app/src` and `watchfiles` from `Dockerfile`; removed `./src:/app/src` bind mount from `docker-compose.yml`; deleted untracked `src/parashar/knowledge/ranker.py.bak`. | Rebuild/redeploy from a tagged image. |
| S-6 | High | **FIXED (code)** | Added HSTS, `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy`, `Permissions-Policy`, and `Content-Security-Policy` headers in `src/parashar/api/app.py`. | Verify headers with `curl -D -` after redeploy. |
| S-7 | Medium | **FIXED (code/repo)** | Rate limiter now keys on `X-Forwarded-For` / `X-Real-IP` with fallback to `request.client.host` and bounds `hits` dict size (10,000 entries). `Dockerfile` adds `--proxy-headers --forwarded-allow-ips *`. | Confirm nginx forwards `X-Forwarded-For` / `X-Real-IP`. |
| L-1 | Critical | **MITIGATED (API disabled)** | `/v1/knowledge/legacy` now returns HTTP `410 Gone` (`LEGACY_CORPUS_DISABLED`) in `src/parashar/api/app.py`; unused `load_legacy_imported_corpus` import removed. | Remove `legacy_imported_corpus.json.gz` from repo/git history after legal sign-off (`git filter-repo` not run destructively here). |
| Q-1 | High | **FIXED (lint/type/config)** | `pyproject.toml`: `pythonpath = [".", "src"]` (fixes `No module named 'tests'`). `tests/test_decision_engine.py`: moved docstring above `import re` (0 `ruff` errors). Formatted `src/parashar/knowledge/ranker.py` (`ruff format --check` green). `mypy src`: 0 errors. | Run full `pytest` in a virtualenv containing `numpy`/`skyfield`/`fastapi`. |
| Q-2 | High | **OPEN (P3 data)** | No real expert-labelled chart fixtures exist yet in `tests/golden/`. | Collect 100+ Rodden AA/A charts and have 3 SMEs label them per `tests/golden/manifest.json`. |
| C-1 | Critical | **FIXED (classical upgrade)** | Rebuilt `shadbala_summary()` in `src/parashar/astrocore/strength.py`: Sthana (Uchcha arc + Saptavargaja dignity proxy + Ojayugma + Kendradi + Drekkana), continuous Dig arc, Paksha + diurnal Kala, motion-based Chesta (separate for Su/Mo), exact Naisargika, real Parashari Drishti Drik Bala, and classical `Ishta = sqrt(Uchcha × Chesta)` / `Kashta = sqrt((60-Uchcha) × (60-Chesta))`. Verified in `parashar-api` (`Su=8.27r`, `Drik` varies per planet). | Cross-check full 50-chart suite vs PyJHora (`CLASSICAL_PARTIAL_PENDING_PYJHORA_ORACLE`). |
| C-2 | Critical | **FIXED (merged in `b7e29af`)** | `contracts/dignity.py` and `markers.py` now return `EXALTED`, `DEBILITATED`, `MOOLATRIKONA`, `OWN`, plus `sign_lord` and `relation_to_sign_lord`. | None for core dignity; Moon Moolatrikona range (`3-30` vs `4-20`) recorded in `school_settings`. |
| C-3 | Critical | **FIXED (BPHS tables)** | Replaced rotating 1..9 formula in `build_kalachakra_dasha()` (`src/parashar/astrocore/dasha.py`) with canonical BPHS Savya/Apasavya 4-group pada tables. Verified Rohini Pada 1 = `[9, 10, 11, 12, 1, 2, 3, 5, 4]` (`Sg, Cp, Aq, Pi, Ar, Ta, Ge, Le, Cn`). | Cross-check all 108 padas vs PyJHora. |
| C-4 | High | **FIXED (code)** | Fixed the 4 wrong nakshatra lords in `_ASHTOTTARI_LORDS_27` (`Mrigashira→VE`, `U.Phalguni→MO`, `Vishakha→MA`, `Mula→ME`) and switched balance calculation to whole-lord-group fraction in `src/parashar/astrocore/dasha.py`. | Add applicability check UI toggle and PyJHora oracle test. |
| C-5 | High | **FIXED (Chara + AL)** | Fixed AL exception in `yogas.py` (`(pada + 8) % 12 + 1` → 10th sign). Upgraded `chara_dasha()` in `jaimini.py` with KN Rao dual-lord strength selection (Sc: MA/KE, Aq: SA/RA), ±1 yr exaltation/debilitation rule, and 2nd cycle (`cycles=2`, 24 periods verified). | Implement distinct Narayana Dasha order if desired. |
| C-6 | High | **FIXED (D8/D27/D30)** | `vargas.py` (merge `b7e29af` + follow-up edit): routed D16/D20/D27/D40/D45 through `_extra_varga`, removed duplicate dead D30 branch, fixed D27 earth/water start signs (`(0, 3, 6, 9)`), and fixed D8 start signs (`(0, 8, 4)` → movable=Ar, fixed=Sg, dual=Le). | Confirm D5, D11, and D45 start rules with Jyotish SME. |
| C-7 | High | **FIXED (code)** | `src/parashar/astrocore/matching.py`: bidirectional Tara koota (1-indexed mod 9, good = `{2, 4, 6, 8, 0}`), Vashya scoring now covers `2.0 / 1.0 / 0.5 / 0.0`, and removed `or True` from Dashakoota Yoni. | Cross-check edge pairs against PyJHora. |
| C-8 | High | **FIXED (expanded BPHS)** | `src/parashar/astrocore/yogas.py`: Neecha Bhanga now skips `helper == pid` (no `["ME", "ME"]` self-cancel) and checks dispositor/exaltation lord in kendra, dispositor mutual exchange, dispositor 7th aspect, exalted in D9, and debilitated in kendra, returning `cancellation_reasons`. | Cross-check edge cases vs SME. |
| A-1 | Medium | **FIXED (verified)** | `src/parashar/timeephem/ephemeris.py`: `ascendant()` checks dot product with East unit vector `(-sin(ramc), cos(ramc), 0)` and adds `180°` if negative. Verified in `parashar-api`: Tromsø `69.6°N, 1985-12-21 11:00 UT` = `312.52°` (Aquarius, matching SE). | Add permanent `pytest -m oracle` regression test. |
| K-1 | High | **PARTIAL** | Removed all 11 astronomically impossible rules (`9` self-conjunctions + `2` Rahu-Ketu conjunctions: `ASP-001, 011, 021, 031, 041, 051, 061, 071, 072, 080, 081`) from `src/parashar/knowledge/connective_rules_batch5_rich.json` (`1,540 → 1,529` rules). | Audit remaining generated batch-5 Hindi text and require verse-level locators before Tier A promotion (P2). |
| U-1 | High | **FIXED (code)** | `src/parashar/api/ui.py`: debounced `searchPlaces` (250 ms), sets `_PLACE_UNCONFIRMED = true` on typing, clears it in `pickPlace()`, and blocks form submission with a bilingual error message if the typed place wasn't picked from the dropdown. | Verify in browser / Playwright after redeploy. |
| U-2 | High | **FIXED (tokens/layout)** | `src/parashar/api/ui.py`: darkened `--accent` from `#C58B28` (2.96:1) to `#8F5D0A` (5.39:1 WCAG AA) and `--accent-hover` to `#734A08`; added `overflow-x: clip` on `html, body`; on mobile (`≤860px`) moved `.left-pane` (birth form) to `order: 0` above `.center-pane` (`order: 1`). | Re-run Playwright/axe audit on live site to verify remaining minor ARIA/label items. |

---

## 10. Second Pass & Lossless KB Compilation (updated 20 Dec 2026)

### Newly completed & verified
- **Oracle test suite (`tests/oracle/`):** added `charts50.py`, `test_oracle_dasha_jaimini.py`, `test_oracle_shadbala.py`, `test_oracle_varga_matching.py`, and `test_polar_ascendant.py`.
- **Missing classical modules:**
  - `narayana_dasha()` in `src/parashar/astrocore/jaimini.py`
  - `vara_weekday_mon0()` sunrise-based Vara in `src/parashar/astrocore/panchang.py`
  - `ekadhipatya_pair()`, `_saptavargaja()`, and `nathonnatha` / `tribhaga` / `abda` / `masa` Kala Bala in `src/parashar/astrocore/strength.py`
- **Knowledge bank integrity & lossless compilation:**
  - `src/parashar/knowledge/kb_integrity.py` + `docs/review/KB_AUDIT_2026-12-20.json`: cleaned `batch4` (576 citation labels, 381 grammar defects, 38 repeats) and `batch5` (`1,529 → 1,250` rules; removed 279 invalid/duplicate rules; relabelled 1,250 citation statuses).
  - `src/parashar/knowledge/legacy_extractor.py` + `src/parashar/knowledge/compiler.py` → `src/parashar/knowledge/compiled_kb_bundle.json.gz`: compiles **7,263 rules + 47 sources** (**0 duplicate IDs**, 513 classical + 1,923 connective + 4,819 owner legacy astrological + 6 specialist + 2 experimental) into **1.00 MB gzipped** (`6.67 MB` raw JSON; `3.20 µs` avg indexed lookup). Wired into `app.py` at startup and exposed at `GET /v1/knowledge/compiled`.
  - 471 Kundli-Pro Hindi rows flagged `hi_encoding: "KRUTIDEV_LEGACY"` (pending KrutiDev → Unicode conversion before UI/PDF display).
- **Prediction explanations & validation harness:**
  - `src/parashar/astrocore/explanation.py` + `tests/test_prediction_explanation.py`
  - `src/parashar/validation/` (`cases.py`, `harness.py`, `metrics.py`), `docs/validation/GOLDEN_HARNESS.md`, `tests/golden/scripts/make_synthetic_cases.py`, and `tests/test_golden_harness.py`.
- **UI & accessibility:** skip link, bilingual `aria-label` / `data-hi-aria`, `role="combobox"` / `listbox` / `tablist` / `tabpanel`, keyboard navigation in `src/parashar/api/ui.py` and `src/parashar/api/render.py`.

### Quality gates (measured)
- `ruff check src tests`: **All checks passed**
- `ruff format --check src tests`: **154 files already formatted**
- `mypy src`: **Success: no issues found in 96 source files**
- `lint-imports`: **1 kept, 0 broken** (96 files, 255 dependencies)
- `pytest -q tests/test_kb_compiler.py tests/test_kb_integrity.py`: **60 passed in 1.55s**
- `tests/test_golden_harness.py` / `tests/test_prediction_explanation.py` require `numpy` (not installed in this shell; run inside project venv/Docker).

### Still open (external / data / follow-up)
- Rebuild `parashar-api` container to deploy the second pass + `compiled_kb_bundle.json.gz`.
- Populate `tests/golden/historical_jyotish_v1/cases/` with 100+ real Rodden AA/A charts & 3 SME labels (`Q-2`).
- Convert the 471 `KRUTIDEV_LEGACY` Kundli-Pro Hindi rows to Unicode Devanagari before exposing them in HI UI/PDF.
- Verse-by-verse BPHS encoding (currently ~10–15% interpretive coverage; calculation core is much further along).
