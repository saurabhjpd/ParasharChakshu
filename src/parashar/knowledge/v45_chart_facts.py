"""V50-V52 Real Chart-Fact Adapter & PostgreSQL-Backed Candidate Evaluator.

Extracts canonical astronomical facts from a ParasharChakshu Kundali + active
5-level Vimshottari period (MD/AD/PD/Sukshma/Prana) and evaluates candidate
rules through universal_condition_engine.eval_condition_tree().

V50: Adds real degree_in_sign, canonical paramoccha/paramaneecha deep dignity
     (exact degree), house-lord placements (all 12 houses), dasha_lord.*,
     dasha.ad_lord_house_from_md, chart.lagna_sign, moon.sign, MO.is_waning.
V52: Loads candidate rules EXCLUSIVELY from PostgreSQL (zero disk JSON reads).

RESEARCH ONLY — NEVER sets scoring_eligibility=TRUE or alters production scores.
"""

from __future__ import annotations

import json
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Any

from sqlalchemy import text

from parashar.knowledge.planetary_nature_v44 import (
    SIGN_LORDS,
    functional_nature,
    natural_nature,
    owned_houses,
)
from parashar.knowledge.universal_condition_engine import eval_condition_tree

SIGN_LIST: tuple[str, ...] = (
    "AR",
    "TA",
    "GE",
    "CN",
    "LE",
    "VI",
    "LI",
    "SC",
    "SG",
    "CP",
    "AQ",
    "PI",
)
EXALT_SIGNS: dict[str, int] = {
    "SU": 1,
    "MO": 2,
    "MA": 10,
    "ME": 6,
    "JU": 4,
    "VE": 12,
    "SA": 7,
    "RA": 2,
    "KE": 8,
}
DEBIL_SIGNS: dict[str, int] = {
    "SU": 7,
    "MO": 8,
    "MA": 4,
    "ME": 12,
    "JU": 10,
    "VE": 6,
    "SA": 1,
    "RA": 8,
    "KE": 2,
}
OWN_SIGNS: dict[str, tuple[int, ...]] = {
    "SU": (5,),
    "MO": (4,),
    "MA": (1, 8),
    "ME": (3, 6),
    "JU": (9, 12),
    "VE": (2, 7),
    "SA": (10, 11),
    "RA": (),
    "KE": (),
}

# Canonical Parashari deep exaltation / deep debilitation: (sign_1based, exact_degree)
DEEP_EXALT_DEG: dict[str, tuple[int, float]] = {
    "SU": (1, 10.0),
    "MO": (2, 3.0),
    "MA": (10, 28.0),
    "ME": (6, 15.0),
    "JU": (4, 5.0),
    "VE": (12, 27.0),
    "SA": (7, 20.0),
}
DEEP_DEBIL_DEG: dict[str, tuple[int, float]] = {
    "SU": (7, 10.0),
    "MO": (8, 3.0),
    "MA": (4, 28.0),
    "ME": (12, 15.0),
    "JU": (10, 5.0),
    "VE": (6, 27.0),
    "SA": (1, 20.0),
}
DEEP_DIGNITY_ORB_DEG = 1e-9  # numerical tolerance only

FULL_PLANET_NAME: dict[str, str] = {
    "SU": "SUN",
    "MO": "MOON",
    "MA": "MARS",
    "ME": "MERCURY",
    "JU": "JUPITER",
    "VE": "VENUS",
    "SA": "SATURN",
    "RA": "RAHU",
    "KE": "KETU",
}


def _dignity_for_sign(planet: str, sign_1based: int) -> str:
    if EXALT_SIGNS.get(planet) == sign_1based:
        return "EXALTED"
    if DEBIL_SIGNS.get(planet) == sign_1based:
        return "DEBILITATED"
    if sign_1based in OWN_SIGNS.get(planet, ()):
        return "OWN_SIGN"
    return "NEUTRAL"


def _is_deep(
    planet: str, sign_1based: int, deg_in_sign: float | None, table: dict[str, tuple[int, float]]
) -> bool | None:
    if deg_in_sign is None or planet not in table:
        return None
    target_sign, target_deg = table[planet]
    return sign_1based == target_sign and abs(deg_in_sign - target_deg) <= DEEP_DIGNITY_ORB_DEG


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
    planet_degrees: dict[str, float] | None = None,
    planet_retrograde: dict[str, bool] | None = None,
    planet_combust: dict[str, bool] | None = None,
    moon_is_waxing: bool | None = None,
) -> dict[str, Any]:
    """Build exact canonical fact dictionary for universal_condition_engine."""
    if not all(
        1 <= sign <= 12
        for sign in [lagna_sign_1based, *planet_signs.values(), *(planet_d9_signs or {}).values()]
    ):
        raise ValueError("Expected 1-based signs")
    if not all(0 <= degree < 30 for degree in (planet_degrees or {}).values()):
        raise ValueError("Expected degrees within sign")
    facts: dict[str, Any] = {
        "lagna.sign": lagna_sign_1based,
        "lagna.sign_code": SIGN_LIST[lagna_sign_1based - 1],
        "chart.lagna_sign": lagna_sign_1based,
    }
    mo_sign = planet_signs.get("MO")
    su_sign = planet_signs.get("SU")
    if mo_sign is not None:
        facts["moon.sign"] = mo_sign
        if (
            moon_is_waxing is None
            and su_sign is not None
            and planet_degrees
            and "MO" in planet_degrees
            and "SU" in planet_degrees
        ):
            mo_lon = (mo_sign - 1) * 30.0 + planet_degrees["MO"]
            su_lon = (su_sign - 1) * 30.0 + planet_degrees["SU"]
            moon_is_waxing = ((mo_lon - su_lon) % 360.0) < 180.0
        if moon_is_waxing is not None:
            facts["MO.is_waxing"] = moon_is_waxing
            facts["MO.is_waning"] = not moon_is_waxing

    p_houses: dict[str, int] = {}
    for p, sign in planet_signs.items():
        house = ((sign - lagna_sign_1based) % 12) + 1
        p_houses[p] = house
        deg = planet_degrees.get(p) if planet_degrees else None
        is_deep_ex = _is_deep(p, sign, deg, DEEP_EXALT_DEG)
        is_deep_db = _is_deep(p, sign, deg, DEEP_DEBIL_DEG)
        dignity = _dignity_for_sign(p, sign)
        facts[f"{p}.sign"] = sign
        facts[f"{p}.house"] = house
        facts[f"{p}.house_from_lagna"] = house
        facts[f"{p}.dignity"] = dignity
        if deg is not None:
            facts[f"{p}.degree_in_sign"] = round(deg, 4)
            facts[f"{p}.degree_rounded"] = round(deg)
        if is_deep_ex is not None:
            facts[f"{p}.is_deep_exalted"] = is_deep_ex
        if is_deep_db is not None:
            facts[f"{p}.is_deep_debilitated"] = is_deep_db
        if mo_sign is not None:
            facts[f"{p}.house_from_moon"] = ((sign - mo_sign) % 12) + 1
        if planet_d9_signs and p in planet_d9_signs:
            d9s = planet_d9_signs[p]
            facts[f"{p}.d9_sign"] = d9s
            facts[f"{p}.d9_dignity"] = _dignity_for_sign(p, d9s)
        if planet_retrograde and p in planet_retrograde:
            facts[f"{p}.retrograde"] = planet_retrograde[p]
        if planet_combust and p in planet_combust:
            facts[f"{p}.combust"] = planet_combust[p]
        nat = natural_nature(p, moon_is_waxing=moon_is_waxing)
        if nat is not None:
            facts[f"{p}.natural_nature"] = nat
        fn = functional_nature(p, lagna_sign_1based)
        facts[f"{p}.functional_nature"] = sorted(fn)

        # Full-name aliases used by some PH/SC converted batches
        full = FULL_PLANET_NAME.get(p)
        if full:
            facts[f"planet.{full}.house_from_lagna"] = house
            facts[f"planet.{full}.sign"] = sign
            facts[f"planet.{full}.dignity"] = dignity

    # House lords (1..12) across canonical key variants
    for h in range(1, 13):
        h_sign = ((lagna_sign_1based - 1 + h - 1) % 12) + 1
        lord = SIGN_LORDS[h_sign]
        lh = p_houses.get(lord)
        ldig = facts.get(f"{lord}.dignity")
        lsign = planet_signs.get(lord)
        for prefix in (f"house_lord.{h}", f"house_lord_{h}", f"H{h}.lord", f"L{h}"):
            facts[f"{prefix}.planet"] = lord
            if lh is not None:
                facts[f"{prefix}.house"] = lh
            if lsign is not None:
                facts[f"{prefix}.sign"] = lsign
            if ldig is not None:
                facts[f"{prefix}.dignity"] = ldig
        if lh is not None:
            facts[f"house_{h}_lord.house"] = lh
        if ldig is not None:
            facts[f"house_{h}_lord.dignity"] = ldig
        facts[f"house_{h}_lord.planet"] = lord

    # Dasha facts & relative placements
    if md_lord:
        facts["dasha.md_lord"] = md_lord
        facts["dasha.mahadasha_lord"] = md_lord
        if md_lord in p_houses:
            facts["dasha_lord.house_from_lagna"] = p_houses[md_lord]
        if f"{md_lord}.dignity" in facts:
            facts["dasha_lord.dignity"] = facts[f"{md_lord}.dignity"]
        owned = owned_houses(md_lord, lagna_sign_1based)
        if owned:
            facts["dasha_lord.house_lord_of"] = list(owned)
    if ad_lord:
        facts["dasha.ad_lord"] = ad_lord
        ad_nat = natural_nature(ad_lord, moon_is_waxing=moon_is_waxing)
        if ad_nat is not None:
            facts["dasha.ad_lord_natural_nature"] = ad_nat
        ad_fn = functional_nature(ad_lord, lagna_sign_1based)
        facts["dasha.ad_lord_functional_nature"] = sorted(ad_fn)
        if md_lord and md_lord in planet_signs and ad_lord in planet_signs:
            facts["dasha.ad_lord_house_from_md"] = (
                (planet_signs[ad_lord] - planet_signs[md_lord]) % 12
            ) + 1
    if pd_lord:
        facts["dasha.pd_lord"] = pd_lord
    if sukshma_lord:
        facts["dasha.sukshma_lord"] = sukshma_lord
    if prana_lord:
        facts["dasha.prana_lord"] = prana_lord
    return facts


def evaluate_v45_rules_against_facts(
    facts: dict[str, Any],
    converted_dir: Path | None = None,
) -> dict[str, Any]:
    """Evaluate v45 converted rules from disk (unit test helper)."""
    base = converted_dir or (Path(__file__).parent / "classical/v45_converted")
    matched: list[dict[str, Any]] = []
    counts: dict[str, int] = {}
    for p in sorted(base.glob("*.json")):
        data = json.loads(p.read_text(encoding="utf-8"))
        for r in data.get("rules", []):
            res = eval_condition_tree(r["condition_tree"], facts)
            counts[res.status] = counts.get(res.status, 0) + 1
            if res.status == "MATCH":
                matched.append(
                    {
                        "rule_id": r["rule_id"],
                        "verse_uid": r["verse_uid"],
                        "book": data.get("book_code"),
                        "chapter": data.get("chapter"),
                        "title_en": r.get("title_en"),
                        "title_hi": r.get("title_hi"),
                        "outcomes": r.get("outcomes", []),
                        "scoring_eligibility": False,
                    }
                )
    return {
        "mode": "RESEARCH_ONLY_FILE",
        "scoring_eligibility": False,
        "status_counts": dict(sorted(counts.items())),
        "matched_count": len(matched),
        "matched": matched,
    }


def _leaves(node: dict[str, Any]) -> list[dict[str, Any]]:
    for op in ("all", "any"):
        if op in node:
            return [leaf for child in node[op] for leaf in _leaves(child)]
    if "not" in node:
        return _leaves(node["not"])
    return [node]


def _normalise(node: dict[str, Any]) -> dict[str, Any]:
    """Resolve unambiguous sign aliases and deep dignity without losing general dignity."""
    for op in ("all", "any"):
        if op in node:
            return {op: [_normalise(c) for c in node[op]]}
    if "not" in node:
        return {"not": _normalise(node["not"])}
    key = str(node.get("fact", ""))
    value = node.get("value")
    if key == "transit.sign_third" and value == "ENTIRE_SIGN" and node.get("op") == "EQ":
        return {"fact": key, "op": "IN", "value": ["FIRST_THIRD", "MIDDLE_THIRD", "LAST_THIRD"]}
    if (
        key == "chart.pair"
        and node.get("op") == "CONJUNCT"
        and isinstance(value, list)
        and len(value) == 2
    ):
        names_by_code = {n: p for p, n in FULL_PLANET_NAME.items()}
        if all(n in names_by_code for n in value):
            return {
                "fact": names_by_code[value[0]] + ".conjunct_" + names_by_code[value[1]],
                "op": "EQ",
                "value": True,
            }
    if (
        key.endswith(".dignity")
        and node.get("op") == "EQ"
        and value in ("DEEP_EXALTED", "DEEP_DEBILITATED")
    ):
        return {
            "fact": key.removesuffix(".dignity") + ".is_" + value.lower(),
            "op": "EQ",
            "value": True,
        }
    if key.endswith((".sign", "_sign")) and node.get("op") != "SIGN_CATEGORY":
        names = (
            "ARIES",
            "TAURUS",
            "GEMINI",
            "CANCER",
            "LEO",
            "VIRGO",
            "LIBRA",
            "SCORPIO",
            "SAGITTARIUS",
            "CAPRICORN",
            "AQUARIUS",
            "PISCES",
        )

        def sign(x: Any) -> Any:
            if x in names:
                return names.index(x) + 1
            if x in SIGN_LIST:
                return SIGN_LIST.index(x) + 1
            return x

        return {
            **node,
            "value": [sign(x) for x in value] if isinstance(value, list) else sign(value),
        }
    return node


def _evaluate(
    tree: dict[str, Any], exceptions: list[dict[str, Any]], facts: dict[str, Any]
) -> tuple[str, set[str]]:
    from parashar.knowledge.universal_condition_engine import combine_any, missing_targets

    tree = _normalise(tree)
    exceptions = [
        _normalise(e)
        if isinstance(e, dict) and ({"fact", "all", "any", "not"} & e.keys())
        else {"fact": "unresolved.prose_exception", "op": "EQ", "value": True}
        for e in exceptions
    ]
    leaves = [leaf for t in [tree, *exceptions] for leaf in _leaves(t)]
    keys = {str(leaf.get("fact") or leaf.get("key")) for leaf in leaves}
    keys.update(str(leaf["value"]) for leaf in leaves if leaf.get("op") in ("LT_FACT", "GT_FACT"))
    if any(key.startswith("prasna.") for key in keys) and "prasna.query_type" not in facts:
        return "NOT_APPLICABLE", keys
    contexts = [facts]
    if "transit.planet" in keys and facts.get("transit.contexts"):
        available = facts["transit.contexts"]
        selected = set()
        for leaf in _leaves(tree):
            if leaf.get("fact") == "transit.planet":
                if leaf.get("op") == "EQ":
                    selected.add(leaf["value"])
                elif leaf.get("op") == "IN":
                    selected.update(leaf["value"])
        contexts = [
            {**facts, **available.get(name, {"transit.planet": name})}
            for name in sorted(selected or available.keys())
        ]
    if (
        "transit.bhinnashtakavarga_bindus" in keys
        and "transit.planet" not in keys
        and facts.get("transit.contexts")
    ):
        contexts = [
            {**facts, **c}
            for c in facts["transit.contexts"].values()
            if "transit.bhinnashtakavarga_bindus" in c
        ] or [facts]
    planets = facts.get("planet.contexts")
    if planets and keys.intersection(planets[0]):
        contexts = [{**ctx, **planet} for ctx in contexts for planet in planets]
    missing: set[str] = set()
    results = []
    for ctx in contexts:
        missing.update(key for key in keys if ctx.get(key) is None)
        for leaf in leaves:
            missing.update(missing_targets(leaf, ctx))
        status = eval_condition_tree(tree, ctx).status
        if status == "MATCH" and exceptions:
            exc = combine_any([eval_condition_tree(e, ctx).status for e in exceptions])
            if exc == "MATCH":
                status = "NO_MATCH"
            elif exc != "NO_MATCH":
                status = exc
        results.append(status)
    return combine_any(results), missing


ContextProvider = Callable[[str, dict[str, Any]], list[dict[str, Any]] | None]


def evaluate_targets(
    tree: dict[str, Any],
    exceptions: list[dict[str, Any]],
    facts: dict[str, Any],
    overlays: list[dict[str, Any]],
) -> tuple[str, set[str], list[dict[str, Any]]]:
    """Evaluate the complete tree per binding. Never join leaves across subjects."""
    from parashar.knowledge.universal_condition_engine import combine_any

    if not overlays:
        raise ValueError("Target provider returned an empty population")
    trace: list[dict[str, Any]] = []
    missing: set[str] = set()
    for overlay in overlays:
        status, absent = _evaluate(tree, exceptions, facts | overlay)
        missing.update(absent)
        target = {
            k: overlay[k]
            for k in ("_target", "bhava.number", "planet.code", "reference.frame")
            if k in overlay
        }
        trace.append(
            {
                "target": target,
                "status": status,
                "missing": sorted(absent) if status == "UNKNOWN" else [],
            }
        )
    states = [t["status"] for t in trace]
    if "INVALID" in states:
        return "INVALID", missing, trace
    applicable = [s for s in states if s != "NOT_APPLICABLE"]
    return (combine_any(applicable) if applicable else "NOT_APPLICABLE"), missing, trace


def _release_rows(release_code: str) -> Sequence[Any]:
    from parashar.knowledge.pg_backend_bridge import get_engine

    with get_engine().connect() as conn:
        rows = conn.execute(
            text("""
        SELECT r.rule_id,r.source_id,r.book_code,v.condition_tree,v.summary_en,v.summary_hi,
               r.expert_review_status,k.rule_count,
               (SELECT jsonb_agg(jsonb_build_object('outcome_id',o.outcome_key,'en',o.text_en,'hi',o.text_hi,'polarity',o.polarity,'domains',o.domain_codes,'events',o.event_codes) ORDER BY o.outcome_key)
                FROM knowledge.rule_outcomes o WHERE o.rule_version_id=v.id),
               (SELECT jsonb_agg(e.condition_json) FROM knowledge.rule_exceptions e WHERE e.rule_version_id=v.id)
        FROM knowledge.knowledge_releases k
        JOIN knowledge.release_members m ON m.release_id=k.id
        JOIN knowledge.rule_versions v ON v.id=m.rule_version_id
        JOIN knowledge.rules r ON v.rule_id=r.id
        WHERE k.release_code=:rc AND NOT k.is_active AND NOT r.scoring_eligibility
        AND r.origin_group='v45_sanskrit_converted'
        ORDER BY r.rule_id
        """),
            {"rc": release_code},
        ).all()
    if not rows or len(rows) != rows[0][7] or len({r[0] for r in rows}) != len(rows):
        raise ValueError("Missing, active or incomplete candidate release")
    return rows


class ResearchBatch:
    """Hold a single database release in memory for one offline research job."""

    def __init__(self, release_code: str):
        self.release_code = release_code
        self.rows = _release_rows(release_code)


def evaluate_release_from_postgres(
    release_code: str,
    facts: dict[str, Any],
    *,
    provider: ContextProvider | None = None,
    batch: ResearchBatch | None = None,
) -> dict[str, Any]:
    """Return isolated research evidence only, never a production judgement."""
    from collections import Counter

    if batch is not None and batch.release_code != release_code:
        raise ValueError("Mismatched research release")
    rows = batch.rows if batch is not None else _release_rows(release_code)
    matched = []
    counts: Counter[str] = Counter()
    missing_keys: Counter[str] = Counter()
    unresolved = {}
    without_outcomes = []
    complete = 0
    bindings: dict[str, Any] = {}
    for rid, uid, book, tree, en, hi, review, _, outcomes, exceptions in rows:
        overlays = provider(rid, facts) if provider else None
        if overlays is None:
            status, missing = _evaluate(tree, exceptions or [], facts)
        else:
            status, missing, trace = evaluate_targets(tree, exceptions or [], facts, overlays)
            bindings[rid] = {"status": status, "targets": trace}
        complete += int(not missing)
        if status == "UNKNOWN":
            unresolved[rid] = sorted(missing)
            missing_keys.update(sorted(missing))
        if not outcomes:
            without_outcomes.append(rid)
            if status == "MATCH":
                status = "WITHHELD"
        counts[status] += 1
        if status == "MATCH":
            matched.append(
                {
                    "rule_id": rid,
                    "verse_uid": uid,
                    "book": book,
                    "title_en": en,
                    "title_hi": hi,
                    "scoring_eligibility": False,
                    "expert_review_status": review,
                    "outcomes": outcomes,
                }
            )
    return {
        **({"target_evaluations": bindings} if provider else {}),
        "mode": "RESEARCH_ONLY_POSTGRES",
        "release_code": release_code,
        "total_rules_loaded": len(rows),
        "scoring_eligibility": False,
        "status_counts": dict(sorted(counts.items())),
        "matched_count": len(matched),
        "matched": matched,
        "complete_inputs": complete,
        "missing_outcomes": without_outcomes,
        "unresolved": unresolved,
        "unknown_keys": dict(missing_keys.most_common()),
    }
