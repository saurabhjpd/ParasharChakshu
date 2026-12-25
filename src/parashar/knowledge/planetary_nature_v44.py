"""V44.1 Explicit Typed Planetary Nature Classification.

Distinguishes natural nature, functional lordship nature, Yogakaraka, Maraka,
and conditional nature (Moon phase, Mercury association, Rahu/Ketu nodes).
Never conflates natural benefic/malefic with functional benefic/malefic.
"""

from __future__ import annotations

from typing import Literal

PlanetaryNatureTag = Literal[
    "NATURAL_BENEFIC",
    "NATURAL_MALEFIC",
    "FUNCTIONAL_BENEFIC",
    "FUNCTIONAL_MALEFIC",
    "FUNCTIONAL_NEUTRAL",
    "YOGAKARAKA",
    "MARAKA",
    "CONDITIONAL_BENEFIC",
    "CONDITIONAL_MALEFIC",
]

# Classic Parashari natural classification for fixed planets
_ALWAYS_NATURAL_BENEFIC: frozenset[str] = frozenset({"JU", "VE"})
_ALWAYS_NATURAL_MALEFIC: frozenset[str] = frozenset({"SU", "MA", "SA", "RA", "KE"})

# Sign -> lord (1=Aries..12=Pisces)
SIGN_LORDS: dict[int, str] = {
    1: "MA", 2: "VE", 3: "ME", 4: "MO", 5: "SU", 6: "ME",
    7: "VE", 8: "MA", 9: "JU", 10: "SA", 11: "SA", 12: "JU",
}

KENDRA_HOUSES: frozenset[int] = frozenset({1, 4, 7, 10})
TRIKONA_HOUSES: frozenset[int] = frozenset({1, 5, 9})
DUSTHANA_HOUSES: frozenset[int] = frozenset({6, 8, 12})
TRISHADAYA_HOUSES: frozenset[int] = frozenset({3, 6, 11})
MARAKA_HOUSES: frozenset[int] = frozenset({2, 7})


def owned_houses(planet: str, lagna_sign: int) -> tuple[int, ...]:
    """Return 1-based house numbers (1..12) ruled by planet for the given Lagna sign (1..12)."""
    if planet in ("RA", "KE"):
        return ()
    return tuple(
        h for h in range(1, 13) if SIGN_LORDS[((lagna_sign - 1 + h - 1) % 12) + 1] == planet
    )


def natural_nature(
    planet: str,
    *,
    moon_is_waxing: bool | None = None,
    mercury_conjunct_malefic: bool | None = None,
) -> PlanetaryNatureTag | None:
    """Return natural nature; returns None (UNKNOWN) if conditional fact is missing."""
    p = planet.upper()
    if p in _ALWAYS_NATURAL_BENEFIC:
        return "NATURAL_BENEFIC"
    if p in _ALWAYS_NATURAL_MALEFIC:
        return "NATURAL_MALEFIC"
    if p == "MO":
        if moon_is_waxing is None:
            return None
        return "CONDITIONAL_BENEFIC" if moon_is_waxing else "CONDITIONAL_MALEFIC"
    if p == "ME":
        if mercury_conjunct_malefic is None:
            return None
        return "CONDITIONAL_MALEFIC" if mercury_conjunct_malefic else "CONDITIONAL_BENEFIC"
    return None


def functional_nature(planet: str, lagna_sign: int) -> frozenset[PlanetaryNatureTag]:
    """Return Parashari functional lordship tags for a planet given Lagna sign (1..12)."""
    p = planet.upper()
    if p in ("RA", "KE"):
        return frozenset({"FUNCTIONAL_NEUTRAL"})
    houses = set(owned_houses(p, lagna_sign))
    if not houses:
        return frozenset({"FUNCTIONAL_NEUTRAL"})

    tags: set[PlanetaryNatureTag] = set()
    rules_kendra = bool(houses & (KENDRA_HOUSES - {1}))
    rules_trikona = bool(houses & TRIKONA_HOUSES)
    rules_trishadaya = bool(houses & TRISHADAYA_HOUSES)
    rules_dusthana = bool(houses & DUSTHANA_HOUSES)

    if rules_kendra and bool(houses & {5, 9}):
        tags.add("YOGAKARAKA")
        tags.add("FUNCTIONAL_BENEFIC")
    elif rules_trikona and not rules_trishadaya and 8 not in houses:
        tags.add("FUNCTIONAL_BENEFIC")
    elif rules_trishadaya or rules_dusthana:
        if 1 in houses:
            tags.add("FUNCTIONAL_BENEFIC")
        else:
            tags.add("FUNCTIONAL_MALEFIC")
    else:
        tags.add("FUNCTIONAL_NEUTRAL")

    if houses & MARAKA_HOUSES:
        tags.add("MARAKA")
    return frozenset(tags)
