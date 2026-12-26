"""V45 Real Chart-Fact Adapter & Research Evaluator Bridge.

Extracts canonical astronomical facts from a ParasharChakshu Kundali + active
5-level Vimshottari period (MD/AD/PD/Sukshma/Prana) and evaluates candidate
rules through universal_condition_engine.eval_condition_tree().

RESEARCH ONLY — NEVER sets scoring_eligibility=TRUE or alters production scores.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from parashar.knowledge.planetary_nature_v44 import functional_nature, natural_nature
from parashar.knowledge.universal_condition_engine import eval_condition_tree

SIGN_LIST: tuple[str, ...] = ("AR", "TA", "GE", "CN", "LE", "VI", "LI", "SC", "SG", "CP", "AQ", "PI")
EXALT_SIGNS: dict[str, int] = {"SU": 1, "MO": 2, "MA": 10, "ME": 6, "JU": 4, "VE": 12, "SA": 7, "RA": 2, "KE": 8}
DEBIL_SIGNS: dict[str, int] = {"SU": 7, "MO": 8, "MA": 4, "ME": 12, "JU": 10, "VE": 6, "SA": 1, "RA": 8, "KE": 2}
OWN_SIGNS: dict[str, tuple[int, ...]] = {
    "SU": (5,), "MO": (4,), "MA": (1, 8), "ME": (3, 6),
    "JU": (9, 12), "VE": (2, 7), "SA": (10, 11), "RA": (), "KE": (),
}


def _dignity_for_sign(planet: str, sign_1based: int) -> str:
    if EXALT_SIGNS.get(planet) == sign_1based:
        return "EXALTED"
    if DEBIL_SIGNS.get(planet) == sign_1based:
        return "DEBILITATED"
    if sign_1based in OWN_SIGNS.get(planet, ()):
        return "OWN_SIGN"
    return "NEUTRAL"


def extract_chart_facts(
    lagna_sign_1based: int,
    planet_signs: dict[str, int],
    *,
    md_lord: str | None = None,
    ad_lord: str | None = None,
    pd_lord: str | None = None,
    sukshma_lord: str | None = None,
    prana_lord: str | None = None,
    planet_d9_signs: dict[str, int] | None = None,
    moon_is_waxing: bool | None = None,
) -> dict[str, Any]:
    """Build flat canonical fact dictionary for universal_condition_engine."""
    facts: dict[str, Any] = {
        "lagna.sign": lagna_sign_1based,
        "lagna.sign_code": SIGN_LIST[lagna_sign_1based - 1],
    }
    if md_lord:
        facts["dasha.md_lord"] = md_lord
    if ad_lord:
        facts["dasha.ad_lord"] = ad_lord
        ad_nat = natural_nature(ad_lord, moon_is_waxing=moon_is_waxing)
        if ad_nat is not None:
            facts["dasha.ad_lord_natural_nature"] = ad_nat
        ad_fn = functional_nature(ad_lord, lagna_sign_1based)
        facts["dasha.ad_lord_functional_nature"] = sorted(ad_fn)
    if pd_lord:
        facts["dasha.pd_lord"] = pd_lord
    if sukshma_lord:
        facts["dasha.sukshma_lord"] = sukshma_lord
    if prana_lord:
        facts["dasha.prana_lord"] = prana_lord

    mo_sign = planet_signs.get("MO")
    for p, sign in planet_signs.items():
        house = ((sign - lagna_sign_1based) % 12) + 1
        dignity = _dignity_for_sign(p, sign)
        facts[f"{p}.sign"] = sign
        facts[f"{p}.house"] = house
        facts[f"{p}.house_from_lagna"] = house
        facts[f"{p}.dignity"] = dignity
        if mo_sign is not None:
            facts[f"{p}.house_from_moon"] = ((sign - mo_sign) % 12) + 1
        if planet_d9_signs and p in planet_d9_signs:
            facts[f"{p}.d9_sign"] = planet_d9_signs[p]
            facts[f"{p}.d9_dignity"] = _dignity_for_sign(p, planet_d9_signs[p])
        nat = natural_nature(p, moon_is_waxing=moon_is_waxing)
        if nat is not None:
            facts[f"{p}.natural_nature"] = nat
        fn = functional_nature(p, lagna_sign_1based)
        facts[f"{p}.functional_nature"] = sorted(fn)
    return facts


def evaluate_v45_rules_against_facts(
    facts: dict[str, Any],
    converted_dir: Path | None = None,
) -> dict[str, Any]:
    """Evaluate all v45 converted rules (research mode only) against calculated facts."""
    base = converted_dir or (Path(__file__).parent / "classical/v45_converted")
    matched: list[dict[str, Any]] = []
    counts: dict[str, int] = {}
    for p in sorted(base.glob("*.json")):
        data = json.loads(p.read_text(encoding="utf-8"))
        for r in data.get("rules", []):
            res = eval_condition_tree(r["condition_tree"], facts)
            counts[res.status] = counts.get(res.status, 0) + 1
            if res.status == "MATCH":
                matched.append({
                    "rule_id": r["rule_id"],
                    "verse_uid": r["verse_uid"],
                    "book": data.get("book_code"),
                    "chapter": data.get("chapter"),
                    "title_en": r.get("title_en"),
                    "title_hi": r.get("title_hi"),
                    "outcomes": r.get("outcomes", []),
                    "scoring_eligibility": False,
                })
    return {
        "mode": "RESEARCH_ONLY",
        "scoring_eligibility": False,
        "status_counts": dict(sorted(counts.items())),
        "matched_count": len(matched),
        "matched": matched,
    }
