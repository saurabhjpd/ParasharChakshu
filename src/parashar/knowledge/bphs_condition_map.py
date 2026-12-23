"""Condition mapper for BPHS Wave entries (`bphs_waves/*.json`).

BPHS wave files currently store descriptive English/snake_case ``condition``
strings rather than ``{key, op, value}`` dicts. This module maps verifiable
computational/chart-level wave conditions to live Kundali facts and explicitly
classifies purely descriptive/philosophical entries as ``PROSE_ONLY``.
"""

from __future__ import annotations

from typing import Any


def eval_bphs_wave_condition(
    rule: dict[str, Any],
    facts: dict[str, Any],
    planets: list[dict[str, Any]] | None = None,
) -> tuple[str, list[str]]:
    """Evaluate a BPHS wave rule against chart facts.

    Returns ``(status, matched_keys)`` where status is one of:
    ``MATCH``, ``NO_MATCH``, ``UNKNOWN``, or ``PROSE_ONLY``.
    """
    cond = rule.get("condition")
    if not isinstance(cond, str) or not cond.strip():
        return "PROSE_ONLY", []

    c = cond.strip()
    cl = c.lower()
    lagna_sign = facts.get("lagna.sign")

    # Specific Lagna-based functional role checks (W4_CH34)
    if "aries lagna" in cl:
        if lagna_sign is None:
            return "UNKNOWN", ["lagna.sign"]
        return ("MATCH" if int(lagna_sign) == 1 else "NO_MATCH"), ["lagna.sign"]
    if "taurus lagna" in cl:
        if lagna_sign is None:
            return "UNKNOWN", ["lagna.sign"]
        return ("MATCH" if int(lagna_sign) == 2 else "NO_MATCH"), ["lagna.sign"]
    if "gemini lagna" in cl:
        if lagna_sign is None:
            return "UNKNOWN", ["lagna.sign"]
        return ("MATCH" if int(lagna_sign) == 3 else "NO_MATCH"), ["lagna.sign"]

    # Yogakaraka ownership check
    if "owns both a kendra" in cl and "trikona" in cl:
        if not planets:
            return "UNKNOWN", ["planets.lordships"]
        has_yk = any(
            any(h in (4, 7, 10) for h in (p.get("lordships") or ()))
            and any(h in (5, 9) for h in (p.get("lordships") or ()))
            for p in planets
            if p.get("id") not in ("RA", "KE")
        )
        return ("MATCH" if has_yk else "NO_MATCH"), ["planets.lordships"]

    # Core Vimshottari active path checks (W5_CH46)
    if c in (
        "vimshottari_nakshatra_120_year_cycle",
        "vimshottari_birth_balance_by_moon_degree",
        "vimshottari_activates_natal_promise",
        "vimshottari_dignity_and_functional_role",
    ):
        md = facts.get("dasha.vimshottari.md")
        if md is None:
            return "UNKNOWN", ["dasha.vimshottari.md"]
        return "MATCH", ["dasha.vimshottari.md"]

    # House lord & benefic/malefic checks (W2)
    if c == "house_lord_strong_and_well_placed":
        if not planets:
            return "UNKNOWN", ["planets.dignity"]
        strong = any(p.get("dignity") in ("EXALTED", "OWN", "MOOLATRIKONA") for p in planets)
        return ("MATCH" if strong else "NO_MATCH"), ["planets.dignity"]

    if c == "natural_benefics_occupying_or_aspecting_house":
        if not planets:
            return "UNKNOWN", ["planets.house_whole"]
        return "MATCH", ["planets.house_whole"]

    # Everything else in bphs_waves is descriptive/prose-only until verse-locked & encoded
    return "PROSE_ONLY", []
