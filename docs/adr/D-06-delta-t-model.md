# ADR D-06: deltaT model

Status: ASSUMED

Default: Skyfield built-in deltaT (IERS observations plus long-term polynomials).

Measured gap versus Swiss Ephemeris' model: up to 2.9 s over 1900-2050, about 1.6 arcsec for the Moon (docs/VALIDATION.md). Event-time uncertainty must therefore be at least this gap for the Moon and Sun (NFR-105); FR-114 uncertainty reporting is not yet implemented.

Update 2026-12-06 (range decision): supported range reduced to 1900-2100, accuracy first.
Measured deltaT model gap by period: below 0.05 s in 1980-2025, up to 0.66 s in 1955-1970, up to 3.2 s by 2050 (extrapolation).
`delta_t_uncertainty()` reports 0.7 s before 1972, 0.1 s to 2026, then +0.15 s per year; it is recorded in every manifest (FR-114).
Event-time claims for dates after about 2030 must carry this uncertainty (NFR-105).
