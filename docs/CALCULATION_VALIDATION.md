# Calculation Validation Report — ParasharChakshu

## 1. Astronomical & Panchanga Core

- **Ephemeris:** JPL `DE440s` (`data/de440s.bsp`) via `SkyfieldEphemeris`
- **Ayanamsa:** Lahiri (`23.6546°` at `1985-07-04 09:10 IST` — verified to arc-seconds against Swiss Ephemeris; user-selectable `LAHIRI`, `RAMAN`, `KP`, `TRUE_CITRA`)
- **Node:** User-selectable `MEAN` / `TRUE`
- **Polar Ascendant:** Fixed and verified (`312.52°` Aquarius at Tromsø 69.6°N)
- **Ashtakavarga:** SAV total `337`, canonical BAV totals (`48/49/39/54/56/52/39`)
- **Vimshottari Dasha:** Exact 365.25-day tropical/savana year convention pinned and displayed; half-open `[start_utc, end_utc_exclusive)` intervals verified across MD/AD/PD boundaries.

## 2. Conditional Dasha & Matrix Verification (Container Runtime)

Verified inside `parasharchakshu-parashar-api` on `1990-05-15T10:30:00` (`Asia/Kolkata`, Delhi `28.6139°N, 77.2090°E`) at `2015-11-03T10:55:11Z`:
- Active path: `RA / JU / VE` (`dasha_reading()` verified)
- `dasha_coverage()`: `81 / 81` MD–AD pairs conditional (`2` `BOOK_PASSAGE_UNVERIFIED` + `79` `DERIVED_CLASSICAL`), `729` MD–AD–PD timing combinations
- `build_predictive_matrix()`: `875` total evaluated rows (`55` matched, `820` unknown/missing-fact, `4` conflicting domains preserved: `finance`, `marriage`, `property`, `relationships`)
- `evaluate_15_domains()`: `15 / 15` domains generated with `supporting_evidence`, `opposing_evidence`, `cancellations`, `unknown_factors`, and separated `remedy_advisory`.
