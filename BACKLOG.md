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

## Lane 2: Ephemeris (M1) - BLOCKED on D-05 / D-16
- NEXT after decision: EphemerisPort adapter, ayanamsa and node config, deltaT, speed/retrograde, combustion (FR-301..312)
- NEXT: golden fixtures from Horizons / Swiss Ephemeris (AC-302, AC-304, AC-F1)
- NEXT: Bhava systems, Ascendant, D1 from real positions (FR-308, FR-354)

## Lane 3: Time uncertainty (M1)
- NEXT: root-finding on the window, STABLE/VARIABLE/SUPPRESSED (FR-201..210); needs Lane 2

## Lane 4: Panchang and Avakhada (M1)
- NEXT: lookup tables (FR-355), Tithi/Yoga/Karana/Vara and end instants (FR-356..358); needs Lane 2

## Lane 5: Forecast engine (M2)
- NEXT: scanner with Moon-speed-safe bracketing, ingress/station/degree/return events, fingerprint (FR-501..517); needs Lane 2

## Lane 6: Knowledge Bank (M2) - needs D-09
- NEXT: schema + registry + CI linter, grounding and audit trail (FR-601..612)

## Lane 7: API, UI, PDF (M2)
- NEXT: FastAPI endpoints and OpenAPI contract (NFR-604), JSON export manifest (NFR-204), language toggle, PDF (FR-707, FR-708)
