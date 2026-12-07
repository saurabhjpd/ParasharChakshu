# Development backlog (derived from the spec)

Status: DONE = implemented with tests; NEXT = ready; BLOCKED = waits on a decision.

## Lane 1: Foundation (M0)
- DONE: layered skeleton, import-linter contract, CI (NFR-601, NFR-602)
- DONE: time conversion, gap/overlap handling, manual and LMT offsets, JD(UT) (FR-101..106 partial, 108..113 partial; AC-108, AC-110, AC-113)
- DONE: sign/nakshatra/pada classification with truncating display (FR-309, FR-310; AC-309)
- DONE: Navamsa, whole-sign houses, D1/Chandra/D9 structures (FR-351..353; AC-351, AC-353)
- DONE: Vimshottari to 3 levels, exact rational arithmetic (FR-401..409; AC-401, AC-403, AC-407)
- DONE: Gochara house formula, Sade Sati/Dhaiya classification (FR-502, FR-503, FR-509 partial; AC-501, AC-509)
- DONE: SVG renderer per CR-3/CR-4 (FR-701, FR-702; AC-701)

## Lane 2: Ephemeris (M1) - UNBLOCKED, free route chosen (D-16)
- DONE: EphemerisPort v0.2.0, Skyfield adapter: sidereal longitude and speed for Sun to Saturn, mean and osculating node, Ketu, Lahiri ayanamsa, deltaT, Ascendant, range guard, fail-fast on missing kernel (FR-301 partial, FR-302..304, FR-307, FR-311; sanity tests only)
- DONE: independent validation against Swiss Ephemeris and PyJHora; fixed mean-node frame error and Lahiri precession/calibration; permanent oracle tests in tests/oracle (docs/VALIDATION.md; AC-302 partial, NFR-101..103 met against Moshier-level oracle)
- NEXT: ayanamsas Raman, KP, Fagan-Bradley, True Chitrapaksha (FR-301)
- DONE: range reduced to 1900-2100 (accuracy first); deltaT uncertainty in every manifest (FR-114)
- NEXT: run the suite with DE440s (needs a download outside this sandbox); centre-of-body outer planets are optional (about 0.1 arcsec)
- NEXT: golden fixtures from Horizons / Swiss Ephemeris (AC-302, AC-304, AC-F1) - needs outputs generated outside this sandbox
- NEXT: combustion and dignity markers (FR-305, FR-306), Bhava systems (FR-308, FR-354), deltaT uncertainty (FR-114)
- DONE: birth-chart service joining adapter, markers, charts and Dasha; manifest + SHA-256 fingerprint (FR-304..306, NFR-201, NFR-204; AC-301, AC-305, AC-306)

## Lane 3: Time uncertainty (M1)
- DONE (interim): 1-minute sampled sensitivity scan for Lagna, D9 Lagna, Moon sign/nakshatra/pada, Naam-akshar and birth Dasha lord (astrocore/sensitivity.py); exact boundary instants still need root-finding (FR-205)
- NEXT: root-finding on the window, STABLE/VARIABLE/SUPPRESSED (FR-201..210); needs Lane 2

## Lane 4: Panchang and Avakhada (M1)
- DONE: Vara (sunrise-based), Tithi, Nakshatra, Yoga, Karana with start/end instants to 1 s, sunrise/sunset, polar NOT_DEFINED (FR-356..358, FR-115 partial; AC-356 consistency tests only, no Panchang oracle yet)
- DONE: Bhava Chalit (Sripati) from Ascendant and MC, Chalit chart and per-planet house shifts (FR-308 partial, FR-354)
- DONE: Avakhada (rashi, lord, varna, vashya, yoni, gana, nadi, tatva) from versioned tables, ASSUMED pending Astro SME review (FR-355 partial; Paya, Yunja, Naam-akshar present only as syllable)
- DONE: Naam-akshar table and name validation; CLI validation report `python -m parashar.api.cli`
- NEXT: Equal and Placidus Bhava options; Paya and Yunja; Panchang golden fixtures from Rashtriya Panchang (AC-356)
- NEXT: test-suite runtime (about 2 min) because every chart computes Panchang; add lazy Panchang or shared fixtures

## Lane 5: Forecast engine (M2)
- DONE: scanner for sign ingress (incl. retrograde re-entry) and stations, bisection to 0.01 s, houses from natal Lagna and Moon; verified against a 1-minute brute force on two 45-day windows (FR-504, FR-505, FR-511, FR-512 partial; AC-511 partial)
- NEXT: performance: a 1-year all-body scan takes about 13 s locally against the NFR-303 target (p95 4 s); vectorise bisection or cache the timescale
- DONE: natal conjunction and return events (all crossings, brute-force verified), Saturn Sade Sati/Dhaiya intervals, event records with local time, uncertainty bound and fingerprint, 731-day synchronous limit, POST /v1/forecast (FR-506, FR-508, FR-509, FR-513..516 partial)
- DONE: scanner speed (1-year scan about 2 s, Panchang about 0.1 s) via batched root refinement
- NEXT: aspects (FR-507), double transit once D-18 is decided (FR-510), asynchronous jobs for longer windows

## Lane 6: Knowledge Bank and Prediction (M2-M4)
- PLAN: detailed expert task list in docs/KB_AND_PREDICTION_TASKS.md (KB-xx content and tooling, FX-xx computed facts, PR-xx synthesis, timing, validation). Critical path is content and reviewer capacity.

## Lane 6 (original notes): Knowledge Bank core - content needs D-09
- DONE: schema, fact registry, declarative conditions, bilingual templates, provenance, policy lint, conflict resolution, grounding, audit trail (FR-601..609, FR-610..612 partial; AC-601, AC-604, AC-606, AC-607, AC-610; rules in tests are synthetic fixtures)
- NEXT: curated rule content (blocked on D-09), YAML loading, Knowledge Bank release hashing, denylist finalization (R-03)

## Lane 7: API, UI, PDF (M2)
- DONE: FastAPI app: POST /v1/kundali (JSON with manifest) and POST /v1/kundali/chart.svg; typed 422 errors for gap/overlap/range/ayanamsa (NFR-604 partial, FR-108, FR-109)
- NEXT: OpenAPI contract tests and schema-diff gate, rate limiting (NFR-413), request logging without PII (NFR-406)
- NEXT: geocoding and place search (D-10, FR-103), Hindi UI, language toggle without recompute (FR-710), PDF export (FR-707, FR-708)
