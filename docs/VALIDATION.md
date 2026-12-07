# Validation report: calculation logic and reference data

Status: measured, dev-sandbox oracles only. Oracles are used offline and never imported by the product (ADR D-16).
Re-run: `pip install -e ".[dev,oracle]" && pytest tests/oracle`.

## 1. Calculation logic against Swiss Ephemeris 2.10.03 (Moshier mode)

| Quantity | Samples | Worst difference | Limit in tests |
|---|---|---|---|
| Sidereal longitude, Sun, Mercury to Saturn | 60 random instants, 1900-2050 | about 0.8 arcsec | 1.5 arcsec |
| Sidereal longitude, Moon | same | about 2.3 arcsec | 3.5 arcsec |
| Longitude speed, all bodies | same | below 0.002 deg/day | 0.002 |
| Lahiri ayanamsa, mean and with nutation | 40 | 0.0004 arcsec | 0.001 arcsec |
| Mean node | 40 | 0.18 arcsec | 0.3 arcsec |
| True (osculating) node | 40 | about 30 to 38 arcsec | 60 arcsec |
| Ascendant and Midheaven | 25 (random lat/lon) | 0.29 arcsec | 0.5 arcsec |
| Sripati bhava starts vs SE house system S | 20 | 0.00 arcsec | 0.5 arcsec |
| Sunrise and sunset | 3 places | 1 to 6 s | 15 s |
| Tithi start and end instants | 2 instants | about 3 s | 10 s |
| deltaT, Skyfield vs Swiss Ephemeris models | 60 | up to 2.9 s | 3.5 s (model gap, D-06) |

Notes
- Moon error is dominated by Swiss Ephemeris' own Moshier approximation (about 3 arcsec) plus the deltaT gap (0.55 arcsec per second).
- The true node is an osculating element and amplifies a 3 arcsec Moon error by about 1/sin(5 deg). Our finite-difference and analytic-velocity versions agree within 1 arcsec, so the 30 to 38 arcsec gap is the oracle's. A better oracle needs the Swiss Ephemeris data files, which are not available here.

## 2. Defects found and fixed by this exercise
1. Mean node used an ayanamsa that included nutation; the mean node is a mean-equinox quantity, so nutation must not be subtracted. Error was up to 17 arcsec. Fixed.
2. Lahiri precession used the IAU 1976 rate; changed to IAU 2006 and added a constant calibration of +0.1304 arcsec to match the Swiss Ephemeris Lahiri definition. Residual 0.0004 arcsec. Replace the constant with the official definition once the Astro SME confirms (ADR D-01).

## 3. Cross-check against a second, independent implementation (PyJHora 5.0.6)
- Ascendant: equal to 0.0001 degree.
- Nakshatra start and end instants: equal to the second.
- Planet longitudes: Moon within 0.7 arcsec; ayanamsa within 1e-7 degree. PyJHora's Sun differs from Swiss Ephemeris by about 20 arcsec; ours equals Swiss Ephemeris.
- Dasha: all 729 Pratyantar boundaries differ by one constant offset. It is fully explained by (a) PyJHora labelling in local time and (b) its Moon longitude differing by 0.00015 degree; period lengths and ordering are identical.
- Convention differences, not errors: PyJHora's default Dasha year is not 365.25 (it tracks a tropical-year convention), its sunrise is about 4 minutes later (different disc/refraction convention), and its Tithi start differs from both Swiss Ephemeris and this engine by about 14 minutes in the case checked. Our Tithi instants agree with Swiss Ephemeris.

## 4. Reference data against an independent compatibility database
The Gana, Nadi, Yoni and Varna tables were tested against all 11,664 nakshatra-pada pairs of an independent Ashtakoot score database. For each table the score is a single-valued function of our categories (0 inconsistent pairs, 3 gana, 3 nadi, 14 yoni and 4 varna classes), which would fail if any nakshatra were assigned to the wrong category. The 27 Yoni assignments are identical to the independent list.

Not independently verifiable here
- Naam-akshar syllables (regional variants exist, for example for Shravana), Vashya halves for Dhanu and Makara, Tatva and Paya/Yunja. These stay ASSUMED pending Astro SME review.

## 5. Known limits
- Supported range is 1900-2100 (decision: accuracy first). Production kernel: JPL DE440s via PARASHAR_EPHEMERIS_KERNEL; the bundled DE421 (1900-2053) is for development only.
- deltaT model gap versus Swiss Ephemeris, by period: below 0.05 s in 1980-2025, up to 0.66 s in 1955-1970, up to 3.2 s at 2050. Uncertainty is reported in every manifest.
- Jupiter and Saturn use system barycentres in DE421 (up to about 0.1 arcsec).
- No comparison with printed charts or Horizons output yet: those oracles are not reachable from the sandbox.
