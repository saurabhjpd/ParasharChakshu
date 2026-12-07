# ADR D-06: deltaT model

Status: ASSUMED

Default: Skyfield built-in deltaT (IERS observations plus long-term polynomials).

Measured gap versus Swiss Ephemeris' model: up to 2.9 s over 1900-2050, about 1.6 arcsec for the Moon (docs/VALIDATION.md). Event-time uncertainty must therefore be at least this gap for the Moon and Sun (NFR-105); FR-114 uncertainty reporting is not yet implemented.
