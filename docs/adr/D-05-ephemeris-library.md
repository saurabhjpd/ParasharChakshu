# ADR D-05: ephemeris library

Status: DECIDED, date 2026-12-06 (follows D-16)

Decision: Skyfield + JPL kernel behind `EphemerisPort` (`src/parashar/timeephem/ephemeris.py`).

Known limits, tracked in BACKLOG.md:
- Dev/CI kernel is DE421 (about 1899-07 to 2053-10). The spec range 1800-2100 needs DE440/DE441;
  the adapter takes any kernel path and raises `EphemerisRangeError` outside coverage.
- Outer planets use system barycenters in DE421; the offset from the planet centre can reach
  about 0.1 arcsec for Jupiter. NFR-101 may need a centre-of-body kernel or a documented tolerance.
- Only the Lahiri ayanamsa is implemented; other ayanamsas raise `UnsupportedAyanamsa`.
- DeltaT uncertainty (FR-114) is not yet reported.

Update 2026-12-06: production kernel recommendation is JPL DE440s (about 1849-2150, public domain) via PARASHAR_EPHEMERIS_KERNEL; full DE440 if the spec range 1800-2100 is kept (decision needed on FR-101 lower bound). Runtime closure is license-gated by tests/test_licenses.py (no AGPL/GPL; LGPL/MPL by review).
