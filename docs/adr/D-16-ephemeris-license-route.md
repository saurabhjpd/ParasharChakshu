# ADR D-16: ephemeris license route

Status: DECIDED (owner instruction: "Go with free"), date 2026-12-06

Decision: free route. The product depends only on permissively licensed code: Skyfield (MIT),
jplephem (MIT) and JPL planetary kernels. No AGPL or commercial ephemeris is a dependency,
so hosting the service creates no source-offer obligation.

Consequences:
- Swiss Ephemeris (AGPL) is not linked, vendored or called by the product. It may be used only
  as an offline comparison oracle for golden fixtures (AC-302), outside the build.
- Ayanamsa values and Vedic derivations are implemented in-house (see D-05 and the adapter).
- JPL kernel data terms to be verified by Legal before distribution (spec section 3.5).
