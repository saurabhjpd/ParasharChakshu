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
- DONE: ayanamsas Raman, KP/Krishnamurti, Fagan-Bradley, True Chitrapaksha + ayanamsa_id in manifest (FR-301)
- DONE: range reduced to 1900-2100 (accuracy first); deltaT uncertainty in every manifest (FR-114)
- DONE: run the suite with DE440s (`PARASHAR_EPHEMERIS_KERNEL=data/de440s.bsp`, all ephemeris, forecast, and oracle tests pass)
- DONE: golden fixtures from Swiss Ephemeris (`tests/oracle/golden_fixtures.json`, `tests/test_golden_fixtures.py`; AC-302, AC-304, AC-F1)
- DONE: birth-chart service joining adapter, markers, charts and Dasha; manifest + SHA-256 fingerprint (FR-304..306, NFR-201, NFR-204; AC-301, AC-305, AC-306)

## Lane 3: Time uncertainty (M1)
- DONE (interim): 1-minute sampled sensitivity scan for Lagna, D9 Lagna, Moon sign/nakshatra/pada, Naam-akshar and birth Dasha lord (astrocore/sensitivity.py)
- DONE: root-finding on the window, STABLE/VARIABLE/SUPPRESSED, Dasha intervals, POST /v1/kundali/uncertainty (FR-201..210)

## Lane 4: Panchang and Avakhada (M1)
- DONE: Vara (sunrise-based), Tithi, Nakshatra, Yoga, Karana with start/end instants to 1 s, sunrise/sunset, polar NOT_DEFINED (FR-356..358, FR-115 partial; AC-356 consistency tests only, no Panchang oracle yet)
- DONE: Bhava Chalit (Sripati, Equal, Placidus with polar fallback) from Ascendant and MC, Chalit chart and per-planet house shifts (FR-308, FR-354, FR-115)
- DONE: Avakhada (rashi, lord, varna, vashya, yoni, gana, nadi, tatva, paya, yunja) from versioned tables, ASSUMED pending Astro SME review (FR-355)
- DONE: Naam-akshar table and name validation; CLI validation report `python -m parashar.api.cli`
- DONE: Panchang golden fixtures from Swiss Ephemeris (`tests/oracle/golden_fixtures.json`, `tests/test_golden_fixtures.py`; AC-356)
- DONE (partial): `include_panchang=False` in sensitivity scan; further shared Panchang fixtures optional

## Lane 5: Forecast engine (M2)
- DONE: scanner for sign ingress (incl. retrograde re-entry) and stations, bisection to 0.01 s, houses from natal Lagna and Moon; verified against a 1-minute brute force on two 45-day windows (FR-504, FR-505, FR-511, FR-512 partial; AC-511 partial)
- DONE: performance: vectorised bisection + step grouping; 1-year all-body scan < 4 s (NFR-303)
- DONE: degree-hit / natal conjunctions, returns, Parashari Graha Drishti aspects, Sade Sati/Dhaiya intervals, double transit (FR-506..510), event fields/uncertainty/fingerprint (FR-513..515), async job endpoints `/v1/forecast` & `/v1/forecast/jobs` (FR-516)

## Lane 6: Knowledge Bank (M2) - BPHS-primary chosen (D-09)
- DONE: schema, fact registry, declarative conditions, bilingual templates, provenance, policy lint, conflict resolution, grounding, audit trail (FR-601..612)
- DONE: curated BPHS-primary rule corpus (`rules_bphs.json`), release SHA-256 hashing (`NFR-203`), denylist finalization (R-03), `POST /v1/kundali/interpret`

## Lane 7: API, UI, PDF (M2)
- DONE: FastAPI app: `POST /v1/kundali`, `POST /v1/kundali/chart.svg`, `POST /v1/kundali/uncertainty`, `POST /v1/kundali/interpret`, `POST /v1/kundali/report.pdf`, `POST /v1/forecast`, `POST /v1/forecast/jobs`; typed 422 errors (NFR-604, FR-108, FR-109)
- DONE: OpenAPI contract tests (`test_api_m2.py`), sliding-window rate limiting (NFR-413), PII-free request logging (NFR-406)
- DONE: offline deterministic city/place gazetteer `GET /v1/places` (D-10, FR-103), bilingual EN/HI UI (`GET /`) with instant language toggle without recompute (FR-710), PDF export (FR-707, FR-708)

## Lane 8: Predictive Jyotish (M3)
- DONE: Shodashvarga divisional charts D2, D3, D4, D7, D10, D12, D24, D60 (FR-901)
- DONE: Panchadha Maitri, Lagna functional nature, Baladi/Jagradadi Avasthas, Ashtakavarga (BAV/SAV 337 bindus), Shadbala (FR-902..906)
- DONE: Classical Yogas, Manglik/Kaal Sarpa/Graha Yuddha Doshas, Jaimini Chara Karakas/AL/UL (FR-907, FR-908, FR-911)
- DONE: Sookshma & Yogini Dasha, Gochara Vedha/Tara/Chandrabala, Vikram/Shaka Samvat, Masa, Rahukaal/Abhijit Muhurta (FR-909, FR-910, FR-912)
- DONE: Expanded BPHS Knowledge Bank (Yogas, SAV) + API `POST /v1/kundali/analysis` (FR-913)

## Lane 9: Master Jyotish-Darshana (M4)
- NEXT: Jaimini Chara Dasha, Ashtottari & Kalachakra Dasha (FR-1001, FR-1002)
- NEXT: Jaimini Rashi Drishti, Argala/Virodhargala, Special Lagnas HL/GL/VL (FR-1003, FR-1004)
- NEXT: Ashtakavarga Trikona/Ekadhipatya Shodhana, Sodhya Pinda, Kakshya transit timing (FR-1005, FR-1006)
- NEXT: Tajika Varshaphal (Varsha Pravesh, Muntha, Varshesh, Mudda Dasha, Tajika Yogas) (FR-1007)
- NEXT: Upagrahas (Gulika/Mandi/etc.), Gandanta, Pushkara, Mrityu Bhaga, Bhrigu Bindu, Yogi/Avayogi (FR-1008..1010)
- NEXT: Full Muhurta (Choghadiya, Hora, Panchaka, Bhadra Nivas, Disha Shoola) & Ashta-Koota Matchmaking (FR-1011, FR-1012)
- NEXT: Prashna (Trisphuta/Chatusphuta/Panchasphuta), Ishta/Palana Devata, Karma-Weighting Synthesis (FR-1013..1015)
- NEXT: Sarvatobhadra Chakra (SBC), 27-Nakshatra Navatara metadata, Dashakoota 10-Porutham (FR-1016..1018)
- NEXT: Birth-Time Rectification (BTR), Balarishta/Arishta-Bhanga (R-03 safe), Chhayagraha dispositor model (FR-1019..1021)
- NEXT: Vrat/Festival Panchang, Samskara Muhurta scanner (incl. Guru/Shukra Moudhya), Spiritual Upaya, Synastry overlay, Extended Patrika PDF (FR-1022..1026)
