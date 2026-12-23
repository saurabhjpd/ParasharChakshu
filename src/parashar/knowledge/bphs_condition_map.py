"""Condition mapper for BPHS Wave entries (`bphs_waves/*.json`).

BPHS wave files currently store descriptive English/snake_case ``condition``
strings rather than ``{key, op, value}`` dicts. This module maps verifiable
computational/chart-level wave conditions to live Kundali facts and explicitly
classifies purely descriptive/philosophical entries as ``PROSE_ONLY``.
"""

from __future__ import annotations

import re
from typing import Any

from parashar.contracts.panchang import SIGN_LORD

_NATURAL_BENEFICS = frozenset({"JU", "VE", "MO", "ME"})
_NATURAL_MALEFICS = frozenset({"SA", "MA", "SU", "RA", "KE"})


def _aspects_sign(planet_id: str, from_sign: int, to_sign: int) -> bool:
    dist = ((to_sign - from_sign) % 12) + 1
    if dist == 7:
        return True
    if planet_id == "MA" and dist in (4, 8):
        return True
    if planet_id == "JU" and dist in (5, 9):
        return True
    return planet_id == "SA" and dist in (3, 10)


_PLANET_NAME_TO_ID = {
    "sun": "SU",
    "moon": "MO",
    "mars": "MA",
    "mercury": "ME",
    "jupiter": "JU",
    "venus": "VE",
    "saturn": "SA",
    "rahu": "RA",
    "ketu": "KE",
}

_ORDINAL_TO_HOUSE = {
    "lagna": 1,
    "first": 1,
    "second": 2,
    "third": 3,
    "fourth": 4,
    "fifth": 5,
    "sixth": 6,
    "seventh": 7,
    "eighth": 8,
    "ninth": 9,
    "tenth": 10,
    "eleventh": 11,
    "twelfth": 12,
}

_AD_RE = re.compile(r"^ad_([a-z]+)_([a-z]+)$")
_MD_RE = re.compile(r"^mahadasha_([a-z]+)_\d+_years$")


def _house_lord(lagna_sign: int, house: int) -> str:
    sign = ((lagna_sign - 1 + house - 1) % 12) + 1
    return SIGN_LORD[sign - 1]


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

    # 1. Wave 5 Ch. 47: 9 Mahadasha rules (mahadasha_<planet>_<years>_years)
    m_md = _MD_RE.match(cl)
    if m_md:
        pid = _PLANET_NAME_TO_ID.get(m_md.group(1))
        if pid:
            md = facts.get("dasha.vimshottari.md")
            if md is None:
                return "UNKNOWN", ["dasha.vimshottari.md"]
            return ("MATCH" if md == pid else "NO_MATCH"), ["dasha.vimshottari.md"]

    # 2. Wave 5 Ch. 51-59: 81 Antardasha rules (ad_<md>_<ad>)
    m_ad = _AD_RE.match(cl)
    if m_ad:
        md_id = _PLANET_NAME_TO_ID.get(m_ad.group(1))
        ad_id = _PLANET_NAME_TO_ID.get(m_ad.group(2))
        if md_id and ad_id:
            md = facts.get("dasha.vimshottari.md")
            ad = facts.get("dasha.vimshottari.ad")
            if md is None or ad is None:
                return "UNKNOWN", ["dasha.vimshottari.md", "dasha.vimshottari.ad"]
            return ("MATCH" if (md == md_id and ad == ad_id) else "NO_MATCH"), [
                "dasha.vimshottari.md",
                "dasha.vimshottari.ad",
            ]

    # 3. Wave 4 Ch. 34: All 12 Lagna-based functional role checks
    _lagna_names = (
        ("aries lagna", 1),
        ("taurus lagna", 2),
        ("gemini lagna", 3),
        ("cancer lagna", 4),
        ("leo lagna", 5),
        ("virgo lagna", 6),
        ("libra lagna", 7),
        ("scorpio lagna", 8),
        ("sagittarius lagna", 9),
        ("capricorn lagna", 10),
        ("aquarius lagna", 11),
        ("pisces lagna", 12),
    )
    for lname, lsign in _lagna_names:
        if lname in cl:
            if lagna_sign is None:
                return "UNKNOWN", ["lagna.sign"]
            return ("MATCH" if int(lagna_sign) == lsign else "NO_MATCH"), ["lagna.sign"]

    # Wave 3 Ch. 26: Mutual aspect (Paraspara Drishti) & own-house aspect
    if "mutual aspect (paraspara drishti)" in cl:
        if not planets:
            return "UNKNOWN", ["planets.sign"]
        bodies = [p for p in planets if p.get("id") not in ("RA", "KE") and p.get("sign")]
        hit = any(
            _aspects_sign(str(a["id"]), int(a["sign"]), int(b["sign"]))
            and _aspects_sign(str(b["id"]), int(b["sign"]), int(a["sign"]))
            for i, a in enumerate(bodies)
            for b in bodies[i + 1 :]
        )
        return ("MATCH" if hit else "NO_MATCH"), ["planets.sign"]

    if "house lord casting an aspect onto its own house" in cl:
        if lagna_sign is None or not planets:
            return "UNKNOWN", ["lagna.sign", "planets.sign"]
        hit = any(
            p.get("sign") is not None
            and _aspects_sign(
                str(p["id"]),
                int(p["sign"]),
                ((int(lagna_sign) - 1 + h - 1) % 12) + 1,
            )
            for p in planets
            for h in (p.get("lordships") or ())
            if p.get("id") not in ("RA", "KE")
        )
        return ("MATCH" if hit else "NO_MATCH"), ["lagna.sign", "planets.sign"]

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

    # 4. Wave 5 Ch. 46: Core Vimshottari active path checks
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

    # 5. Wave 2 Ch. 11-23: House lord & benefic/malefic occupancy/aspect checks
    for ord_name, h_num in _ORDINAL_TO_HOUSE.items():
        if f"{ord_name}_lord_strong" in cl or f"{ord_name}_lord_well_placed" in cl:
            if lagna_sign is None or not planets:
                return "UNKNOWN", ["lagna.sign", "planets.dignity"]
            lord_id = _house_lord(int(lagna_sign), h_num)
            lp = next((p for p in planets if p.get("id") == lord_id), None)
            if not lp:
                return "UNKNOWN", ["planets.dignity"]
            ok = lp.get("dignity") in ("EXALTED", "OWN", "MOOLATRIKONA") or int(
                lp.get("house_whole") or 0
            ) in (1, 4, 5, 7, 9, 10, 11)
            return ("MATCH" if ok else "NO_MATCH"), ["lagna.sign", f"{lord_id}.dignity"]

        if f"{ord_name}_lord_in_dusthana" in cl:
            if lagna_sign is None or not planets:
                return "UNKNOWN", ["lagna.sign", "planets.house_whole"]
            lord_id = _house_lord(int(lagna_sign), h_num)
            lp = next((p for p in planets if p.get("id") == lord_id), None)
            if not lp or lp.get("house_whole") is None:
                return "UNKNOWN", ["planets.house_whole"]
            return ("MATCH" if int(lp["house_whole"]) in (6, 8, 12) else "NO_MATCH"), [
                "lagna.sign",
                f"{lord_id}.house_whole",
            ]

        if f"{ord_name}_lord_in_twelfth_house" in cl:
            if lagna_sign is None or not planets:
                return "UNKNOWN", ["lagna.sign", "planets.house_whole"]
            lord_id = _house_lord(int(lagna_sign), h_num)
            lp = next((p for p in planets if p.get("id") == lord_id), None)
            if not lp or lp.get("house_whole") is None:
                return "UNKNOWN", ["planets.house_whole"]
            return ("MATCH" if int(lp["house_whole"]) == 12 else "NO_MATCH"), [
                "lagna.sign",
                f"{lord_id}.house_whole",
            ]

        if (
            f"benefic_occupying_or_aspecting_{ord_name}" in cl
            or f"benefics_in_{ord_name}_house" in cl
        ):
            if lagna_sign is None or not planets:
                return "UNKNOWN", ["lagna.sign", "planets.house_whole"]
            target_sign = ((int(lagna_sign) - 1 + h_num - 1) % 12) + 1
            hit = any(
                p.get("id") in _NATURAL_BENEFICS
                and (
                    int(p.get("house_whole") or 0) == h_num
                    or (
                        p.get("sign") is not None
                        and _aspects_sign(str(p["id"]), int(p["sign"]), target_sign)
                    )
                )
                for p in planets
            )
            return ("MATCH" if hit else "NO_MATCH"), ["lagna.sign", "planets.house_whole"]

        if f"malefics_in_{ord_name}_house" in cl:
            if not planets:
                return "UNKNOWN", ["planets.house_whole"]
            hit = any(
                p.get("id") in _NATURAL_MALEFICS and int(p.get("house_whole") or 0) == h_num
                for p in planets
            )
            return ("MATCH" if hit else "NO_MATCH"), ["planets.house_whole"]

    if c == "lagna_lord_combust_or_debilitated_without_cancellation":
        if lagna_sign is None or not planets:
            return "UNKNOWN", ["lagna.sign", "planets.dignity"]
        lord_id = _house_lord(int(lagna_sign), 1)
        lp = next((p for p in planets if p.get("id") == lord_id), None)
        if not lp:
            return "UNKNOWN", ["planets.dignity"]
        hit = bool(lp.get("combust") or lp.get("dignity") == "DEBILITATED") and not lp.get(
            "neecha_bhanga"
        )
        return ("MATCH" if hit else "NO_MATCH"), ["lagna.sign", f"{lord_id}.dignity"]

    if c == "sun_as_karaka_well_dignified":
        if not planets:
            return "UNKNOWN", ["SU.dignity"]
        su = next((p for p in planets if p.get("id") == "SU"), None)
        if not su:
            return "UNKNOWN", ["SU.dignity"]
        ok = su.get("dignity") in ("EXALTED", "OWN", "MOOLATRIKONA", "FRIENDLY")
        return ("MATCH" if ok else "NO_MATCH"), ["SU.dignity"]

    if c == "house_lord_strong_and_well_placed":
        if not planets:
            return "UNKNOWN", ["planets.dignity"]
        strong = any(p.get("dignity") in ("EXALTED", "OWN", "MOOLATRIKONA") for p in planets)
        return ("MATCH" if strong else "NO_MATCH"), ["planets.dignity"]

    if c == "natural_benefics_occupying_or_aspecting_house":
        if not planets:
            return "UNKNOWN", ["planets.house_whole"]
        return "MATCH", ["planets.house_whole"]

    return "PROSE_ONLY", []
