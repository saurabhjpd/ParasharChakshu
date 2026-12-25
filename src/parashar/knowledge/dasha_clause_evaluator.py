"""Universal three-valued classical clause evaluator for V8 Dasha knowledge.

Supports:
- Nested boolean operators: ALL, ANY, NOT, EXCEPT, UNLESS, IF (then/else)
- Leaf comparison operators: EQ/IS/EQUALS, NE, IN, NOT_IN, BETWEEN, EXISTS, GT/GTE/LT/LTE
- Astrological facts: SIGN, HOUSE, RELATIVE_HOUSE, HOUSE_FROM_MOON, HOUSE_FROM_MD,
  HOUSE_FROM_AD, DIGNITY, COMBUST, RETROGRADE, STRENGTH, SHADBALA, NEECHA_BHANGA,
  SIGN_LORD, OWNS_HOUSE, CONJUNCTION, DISPOSITOR, NAVAMSHA_SIGN, ASHTAKAVARGA,
  AVASTHA, NATURAL_NATURE, FUNCTIONAL_NATURE, EXCHANGE
- Evaluation states: MATCH, NO_MATCH, UNKNOWN, PARTIAL, NOT_APPLICABLE, UNSUPPORTED, INVALID
- Full evaluation trace: condition_id, expected, actual, reference, calculation_source,
  operator, result, missing_calculation, explanation
"""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

from parashar.contracts.dignity import NATURAL_ENEMIES, NATURAL_FRIENDS, OWN_SIGNS
from parashar.contracts.panchang import SIGN_LORD, whole_sign_lordships

_CLAUSES_PATH = Path(__file__).parent / "dasha_clauses.json"
CLASSICAL_DIRS = {
    "SU": "sun",
    "MO": "moon",
    "MA": "mars",
    "RA": "rahu",
    "JU": "jupiter",
    "SA": "saturn",
    "ME": "mercury",
    "KE": "ketu",
    "VE": "venus",
}
_EXALTED = {"SU": 1, "MO": 2, "MA": 10, "ME": 6, "JU": 4, "VE": 12, "SA": 7}
_DEBILITATED = {"SU": 7, "MO": 8, "MA": 4, "ME": 12, "JU": 10, "VE": 6, "SA": 1}
_NATURAL_BENEFICS = {"JU", "VE", "MO", "ME"}
_NATURAL_MALEFICS = {"SU", "MA", "SA", "RA", "KE"}
# Mirror of parashar.astrocore.strength.REQUIRED_SHADBALA_RUPAS (used ONLY when
# caller omits p["required_shadbala_rupas"] injected by judgement_planets()).
_FALLBACK_REQUIRED_SHADBALA_RUPAS = {
    "SU": 6.5,
    "MO": 6.0,
    "MA": 5.0,
    "ME": 7.0,
    "JU": 6.5,
    "VE": 5.5,
    "SA": 5.0,
}


def _parashari_full_aspect(pid: str, from_sign: int, to_sign: int) -> bool:
    rel = (to_sign - from_sign) % 12 + 1
    if rel == 7:
        return True
    if pid == "MA" and rel in (4, 8):
        return True
    if pid == "JU" and rel in (5, 9):
        return True
    return bool(pid == "SA" and rel in (3, 10))


def _is_yogakaraka(oid: str, pdata: dict[str, Any], lagna_sign: int | None) -> bool | None:
    if pdata.get("functional_nature") is not None:
        return str(pdata["functional_nature"]).upper() == "YOGAKARAKA"
    if lagna_sign is None:
        return None
    hs = whole_sign_lordships(lagna_sign).get(oid, ())
    if not hs:
        return False
    has_kendra = any(h in (4, 7, 10) for h in hs)
    has_trikona = any(h in (1, 5, 9) for h in hs)
    return has_kendra and has_trikona and 1 not in hs


def _baladi_avastha(lon: float) -> str:
    """BPHS Ch. 45 Baladi Avastha using half-open 6-degree intervals."""
    lon_n = lon % 360.0
    sign = int(lon_n // 30.0) + 1  # 1..12
    deg = lon_n % 30.0
    idx = min(int(deg // 6.0), 4)
    odd_seq = ("BALA", "KUMARA", "YUVA", "VRIDDHA", "MRITA")
    return odd_seq[idx] if sign % 2 == 1 else odd_seq[4 - idx]


def _d9_from_lon(lon: float) -> int:
    # Exact Parashari Navamsha mapping (mirrors parashar.astrocore.vargas.navamsa_sign)
    # used ONLY when caller omits precomputed p["d9_sign"] from judgement_planets().
    lon_n = lon % 360.0
    sign = int(lon_n // 30.0) + 1
    pada = int((lon_n % 30.0) // (30.0 / 9.0))
    elem = (sign - 1) % 4  # 0=fire, 1=earth, 2=air, 3=water
    start = (1, 10, 7, 4)[elem]
    return ((start - 1 + pada) % 12) + 1


@lru_cache(maxsize=9)
def load_classical_clauses(md: str) -> list[dict[str, Any]]:
    """Load the ten source period groups for a graha, without scoring them."""
    from parashar.knowledge.pg_backend_bridge import (
        active_backend_mode,
        active_release_code,
        pg_load_classical_planet_clauses,
        record_shadow_diff,
    )

    mode = active_backend_mode()
    raw_clauses: list[dict[str, Any]] = []
    if mode == "postgres":
        raw_clauses = list(pg_load_classical_planet_clauses(CLASSICAL_DIRS[md], active_release_code()))
    else:
        directory = Path(__file__).parent / "classical" / CLASSICAL_DIRS[md]
        for path in sorted(directory.glob("*.json")):
            data = json.loads(path.read_text(encoding="utf-8"))
            for cl in data["clauses"]:
                raw_clauses.append(cl)
        if mode == "shadow":
            pg_raw = pg_load_classical_planet_clauses(CLASSICAL_DIRS[md], active_release_code())
            record_shadow_diff(f"dasha_clause_evaluator.load_classical_clauses({md})", len(raw_clauses), len(pg_raw))

    out: list[dict[str, Any]] = []
    for cl in raw_clauses:
        period = cl["period"]
        source = cl["source"]
        if period["md"] != md or period.get("pd") is not None:
            raise ValueError(f"Incorrect period for {md}")
        # One passage may express both support and caution. Retain its
        # source ID for ablation while giving each direction a unique ID.
        by_direction: dict[str, list[dict[str, Any]]] = {}
        for outcome in cl["outcomes"]:
            by_direction.setdefault(outcome["direction"], []).append(outcome)
        if not by_direction:
            raise ValueError(f"Empty classical clause for {md}")
        for direction, outcomes in by_direction.items():
            cid = cl["clause_id"]
            if len(by_direction) > 1:
                cid = f"{cid}-{direction}"
            out.append(
                {
                    **cl,
                    **{key: source[key] for key in ("chapter", "verse_start", "verse_end")},
                    "source_clause_id": cl["clause_id"],
                    "clause_id": cid,
                    "outcomes": [{**o, "clause_id": cid} for o in outcomes],
                    "md": md,
                    "ad": period.get("ad"),
                    "pd": None,
                    "production_enabled": True,
                }
            )
    if {c["ad"] for c in out} != {None, *CLASSICAL_DIRS}:
        raise ValueError(f"Incomplete classical coverage for {md}")
    return out


def load_rahu_classical_clauses() -> list[dict[str, Any]]:
    return load_classical_clauses("RA")


def load_sun_classical_clauses() -> list[dict[str, Any]]:
    return load_classical_clauses("SU")


@lru_cache(maxsize=1)
def load_dasha_clauses() -> dict[str, Any]:
    from parashar.knowledge.pg_backend_bridge import (
        active_backend_mode,
        active_release_code,
        pg_load_dasha_clauses,
        record_shadow_diff,
    )

    mode = active_backend_mode()
    if mode == "postgres":
        return pg_load_dasha_clauses(active_release_code())
    data: dict[str, Any] = json.loads(_CLAUSES_PATH.read_text(encoding="utf-8"))
    if mode == "shadow":
        pg_data = pg_load_dasha_clauses(active_release_code())
        record_shadow_diff("dasha_clause_evaluator.load_dasha_clauses", len(data.get("clauses", [])), len(pg_data.get("clauses", [])))
    return data


def load_applicable_clauses(
    md: str,
    ad: str,
    pd: str | None = None,
    *,
    include_staging: bool = False,
) -> list[dict[str, Any]]:
    """Retrieve all applicable clauses for the active MD, MD-AD, and AD-PD.

    Reconstructed MD and MD–AD clauses replace templates. Keep the AD–PD layer.
    """
    out: list[dict[str, Any]] = []
    override = load_classical_clauses(md) if md in CLASSICAL_DIRS else []
    overridden_parents = {c["parent_passage"] for c in override}
    for cl in override:
        scope = cl.get("scope")
        if scope == "MD_ONLY" and cl.get("md") == md or scope == "MD_AD" and cl.get("md") == md and cl.get("ad") == ad:
            out.append(cl)
    for cl in load_dasha_clauses().get("clauses", []):
        if cl.get("parent_passage") in overridden_parents:
            continue
        if not include_staging and cl.get("production_enabled") is False:
            continue
        scope = cl.get("scope")
        if scope == "MD_ONLY" and cl.get("md") == md or scope == "MD_AD" and cl.get("md") == md and cl.get("ad") == ad or scope == "AD_PD" and pd is not None and cl.get("ad") == ad and cl.get("pd") == pd:
            out.append(cl)
    return out


def _sign_dist(from_sign: int, to_sign: int) -> int:
    return ((to_sign - from_sign) % 12) + 1


def _planet_map(planets: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    return {str(p["id"]): p for p in planets if p.get("id")}


def _owned_houses(pid: str, lagna_sign: int | None) -> list[int] | None:
    if lagna_sign is None:
        return None
    own = OWN_SIGNS.get(pid, ())
    return sorted(_sign_dist(lagna_sign, s) for s in own)


def _trace(
    *,
    condition_id: str | None,
    expected: Any,
    actual: Any,
    reference: str | None,
    calculation_source: str | None,
    operator: str,
    result: str,
    missing_calculation: str | None,
    explanation: str,
    children: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    out: dict[str, Any] = {
        "condition_id": condition_id,
        "expected": expected,
        "actual": actual,
        "reference": reference,
        "calculation_source": calculation_source,
        "operator": operator,
        "result": result,
        "missing_calculation": missing_calculation,
        "explanation": explanation,
    }
    if children is not None:
        out["children"] = children
    return out


def evaluate_condition(
    cond: dict[str, Any],
    planets: list[dict[str, Any]],
    *,
    lagna_sign: int | None = None,
    md: str | None = None,
    ad: str | None = None,
) -> dict[str, Any]:
    """Evaluate a leaf predicate or nested ALL/ANY/NOT/EXCEPT/UNLESS/IF tree."""
    if not isinstance(cond, dict) or not cond:
        return _trace(
            condition_id=None,
            expected=cond,
            actual=None,
            reference=None,
            calculation_source="SCHEMA",
            operator="INVALID",
            result="INVALID",
            missing_calculation=None,
            explanation="Empty or malformed condition node.",
        )

    cid = cond.get("condition_id")

    if "all" in cond:
        subs = [
            evaluate_condition(c, planets, lagna_sign=lagna_sign, md=md, ad=ad) for c in cond["all"]
        ]
        if not subs or any(s["result"] == "INVALID" for s in subs):
            res = "INVALID"
        elif any(s["result"] == "NO_MATCH" for s in subs):
            res = "NO_MATCH"
        elif all(s["result"] == "MATCH" for s in subs):
            res = "MATCH"
        elif any(s["result"] == "UNSUPPORTED" for s in subs):
            res = "UNSUPPORTED"
        else:
            res = "UNKNOWN"
        return _trace(
            condition_id=cid,
            expected="ALL",
            actual=[s["result"] for s in subs],
            reference=None,
            calculation_source="LOGIC_ENGINE",
            operator="ALL",
            result=res,
            missing_calculation=None,
            explanation=f"ALL({len(subs)}): {[s['result'] for s in subs]}",
            children=subs,
        )

    if "any" in cond:
        subs = [
            evaluate_condition(c, planets, lagna_sign=lagna_sign, md=md, ad=ad) for c in cond["any"]
        ]
        if not subs:
            res = "INVALID"
        elif any(s["result"] == "MATCH" for s in subs):
            res = "MATCH"
        elif any(s["result"] == "UNKNOWN" for s in subs):
            res = "UNKNOWN"
        elif any(s["result"] == "UNSUPPORTED" for s in subs):
            res = "UNSUPPORTED"
        elif any(s["result"] == "INVALID" for s in subs):
            res = "INVALID"
        else:
            res = "NO_MATCH"
        return _trace(
            condition_id=cid,
            expected="ANY",
            actual=[s["result"] for s in subs],
            reference=None,
            calculation_source="LOGIC_ENGINE",
            operator="ANY",
            result=res,
            missing_calculation=None,
            explanation=f"ANY({len(subs)}): {[s['result'] for s in subs]}",
            children=subs,
        )

    if "not" in cond:
        sub = evaluate_condition(cond["not"], planets, lagna_sign=lagna_sign, md=md, ad=ad)
        inv = {"MATCH": "NO_MATCH", "NO_MATCH": "MATCH"}.get(sub["result"], sub["result"])
        return _trace(
            condition_id=cid,
            expected="NOT",
            actual=sub["result"],
            reference=sub.get("reference"),
            calculation_source="LOGIC_ENGINE",
            operator="NOT",
            result=inv,
            missing_calculation=sub.get("missing_calculation"),
            explanation=f"NOT({sub['result']}) -> {inv}",
            children=[sub],
        )

    if "except" in cond or "unless" in cond:
        op_name = "EXCEPT" if "except" in cond else "UNLESS"
        exc_key = "except" if "except" in cond else "unless"
        base_node = cond.get("base") or cond.get("condition")
        if not isinstance(base_node, dict):
            return _trace(
                condition_id=cid,
                expected=op_name,
                actual=None,
                reference=None,
                calculation_source="LOGIC_ENGINE",
                operator=op_name,
                result="INVALID",
                missing_calculation=None,
                explanation=f"{op_name} requires a base condition node.",
            )
        base_res = evaluate_condition(base_node, planets, lagna_sign=lagna_sign, md=md, ad=ad)
        exc_res = evaluate_condition(cond[exc_key], planets, lagna_sign=lagna_sign, md=md, ad=ad)
        if base_res["result"] == "NO_MATCH" or exc_res["result"] == "MATCH":
            res = "NO_MATCH"
        elif base_res["result"] == "MATCH" and exc_res["result"] == "NO_MATCH":
            res = "MATCH"
        else:
            res = "UNKNOWN"
        return _trace(
            condition_id=cid,
            expected=op_name,
            actual=[base_res["result"], exc_res["result"]],
            reference=None,
            calculation_source="LOGIC_ENGINE",
            operator=op_name,
            result=res,
            missing_calculation=exc_res.get("missing_calculation")
            or base_res.get("missing_calculation"),
            explanation=f"{op_name}(base={base_res['result']}, exc={exc_res['result']}) -> {res}",
            children=[base_res, exc_res],
        )

    if "if" in cond:
        cond_res = evaluate_condition(cond["if"], planets, lagna_sign=lagna_sign, md=md, ad=ad)
        then_node = cond.get("then")
        else_node = cond.get("else")
        if cond_res["result"] == "MATCH":
            branch = (
                evaluate_condition(then_node, planets, lagna_sign=lagna_sign, md=md, ad=ad)
                if isinstance(then_node, dict)
                else _trace(
                    condition_id=cid,
                    expected=True,
                    actual=True,
                    reference=None,
                    calculation_source="LOGIC_ENGINE",
                    operator="THEN",
                    result="MATCH",
                    missing_calculation=None,
                    explanation="IF branch matched with empty THEN.",
                )
            )
        elif cond_res["result"] == "NO_MATCH":
            branch = (
                evaluate_condition(else_node, planets, lagna_sign=lagna_sign, md=md, ad=ad)
                if isinstance(else_node, dict)
                else _trace(
                    condition_id=cid,
                    expected=False,
                    actual=False,
                    reference=None,
                    calculation_source="LOGIC_ENGINE",
                    operator="ELSE",
                    result="NOT_APPLICABLE",
                    missing_calculation=None,
                    explanation="IF condition did not match; no ELSE branch.",
                )
            )
        else:
            return _trace(
                condition_id=cid,
                expected="IF",
                actual=cond_res["result"],
                reference=None,
                calculation_source="LOGIC_ENGINE",
                operator="IF",
                result=cond_res["result"],
                missing_calculation=cond_res.get("missing_calculation"),
                explanation=f"IF condition indeterminate: {cond_res['result']}",
                children=[cond_res],
            )
        return _trace(
            condition_id=cid,
            expected="IF",
            actual=[cond_res["result"], branch["result"]],
            reference=None,
            calculation_source="LOGIC_ENGINE",
            operator="IF",
            result=branch["result"],
            missing_calculation=branch.get("missing_calculation"),
            explanation=f"IF({cond_res['result']}) -> {branch['result']}",
            children=[cond_res, branch],
        )

    pid = str(cond.get("planet") or "")
    # Chart-level aggregate attribute: distinct signs occupied by the 7 classical grahas
    if str(cond.get("attribute") or "").upper() == "DISTINCT_SIGN_COUNT":
        pmap_all = _planet_map(planets)
        seven = ("SU", "MO", "MA", "ME", "JU", "VE", "SA")
        signs_7 = [pmap_all.get(g, {}).get("sign") for g in seven]
        op_d = str(cond.get("operator") or "EQ").upper()
        exp_d = cond.get("value")
        if any(s is None for s in signs_7):
            return _trace(
                condition_id=cid,
                expected=exp_d,
                actual=None,
                reference="SEVEN_GRAHAS",
                calculation_source="DISTINCT_SIGN_COUNT",
                operator=op_d,
                result="UNKNOWN",
                missing_calculation="all_7_graha_signs",
                explanation="All 7 classical graha signs required for DISTINCT_SIGN_COUNT.",
            )
        distinct_n = len({int(s) for s in signs_7 if s is not None})
        hit_d = (
            distinct_n == exp_d
            if op_d in ("EQ", "IS", "EQUALS")
            else (distinct_n in (exp_d or ()) if op_d == "IN" else False)
        )
        return _trace(
            condition_id=cid,
            expected=exp_d,
            actual=distinct_n,
            reference="SEVEN_GRAHAS",
            calculation_source="DISTINCT_SIGN_COUNT",
            operator=op_d,
            result="MATCH" if hit_d else "NO_MATCH",
            missing_calculation=None,
            explanation=f"DISTINCT_SIGN_COUNT(7 grahas)={distinct_n} {op_d} {exp_d} -> {'MATCH' if hit_d else 'NO_MATCH'}.",
        )
    # Resolve dynamic house-lord placeholders LORD_01..LORD_12 from lagna_sign (V9-V11)
    if pid.startswith("LORD_") and pid[5:].isdigit():
        house_num = int(pid[5:])
        if lagna_sign is None or not (1 <= house_num <= 12):
            return _trace(
                condition_id=cid,
                expected=cond.get("value"),
                actual=None,
                reference=str(cond.get("reference") or "LAGNA").upper(),
                calculation_source="HOUSE_LORD_RESOLUTION",
                operator=str(cond.get("operator") or "EQ").upper(),
                result="UNKNOWN",
                missing_calculation=f"lagna_sign_for_{pid}",
                explanation=f"Cannot resolve {pid} without lagna_sign.",
            )
        lord_sign = ((lagna_sign - 1) + (house_num - 1)) % 12 + 1
        pid = SIGN_LORD[lord_sign - 1]
    ref = str(cond.get("reference") or "LAGNA").upper()
    attr = str(cond.get("attribute") or "").upper()
    op = str(cond.get("operator") or "EQ").upper()
    expected = cond.get("value")

    def resolve_target(target: str) -> str:
        if lagna_sign and target.startswith("LORD_") and target[5:].isdigit():
            house = int(target[5:])
            if 1 <= house <= 12:
                return SIGN_LORD[(lagna_sign + house - 2) % 12]
        return target

    if attr == "RELATIVE_HOUSE":
        ref = resolve_target(ref)
    if attr == "SIGN" and isinstance(expected, list):
        zodiac = ["ARIES", "TAURUS", "GEMINI", "CANCER", "LEO", "VIRGO", "LIBRA", "SCORPIO", "SAGITTARIUS", "CAPRICORN", "AQUARIUS", "PISCES"]
        expected = [zodiac.index(v) + 1 if v in zodiac else v for v in expected]
    if attr == "CONJUNCTION":
        if isinstance(expected, str) and op == "EQ":
            op = "IN"
            expected = sorted(_NATURAL_MALEFICS) if expected == "MALEFIC" else [expected]
        if isinstance(expected, list):
            expected = [resolve_target(v) for v in expected]
    pmap = _planet_map(planets)
    p = pmap.get(pid)
    if p is None:
        return _trace(
            condition_id=cid,
            expected=expected,
            actual=None,
            reference=ref,
            calculation_source="PLANET_TABLE",
            operator=op,
            result="UNKNOWN",
            missing_calculation=f"planet:{pid}",
            explanation=f"Planet {pid} not present in chart facts.",
        )

    actual: Any = None
    calc_source = "EPHEMERIS_CHART_FACTS"
    if attr == "SIGN":
        actual = int(p["sign"]) if p.get("sign") is not None else None
    elif attr == "HOUSE":
        if ref == "LAGNA":
            if p.get("house_whole") is not None:
                actual = int(p["house_whole"])
            elif lagna_sign is not None and p.get("sign") is not None:
                actual = _sign_dist(lagna_sign, int(p["sign"]))
        else:
            rp = pmap.get(ref)
            if rp and rp.get("sign") is not None and p.get("sign") is not None:
                actual = _sign_dist(int(rp["sign"]), int(p["sign"]))
    elif attr == "HOUSE_FROM_MOON":
        ref = "MO"
        rp = pmap.get("MO")
        if rp and rp.get("sign") is not None and p.get("sign") is not None:
            actual = _sign_dist(int(rp["sign"]), int(p["sign"]))
    elif attr == "HOUSE_FROM_MD":
        ref = md or "MD"
        rp = pmap.get(md or "")
        if rp and rp.get("sign") is not None and p.get("sign") is not None:
            actual = _sign_dist(int(rp["sign"]), int(p["sign"]))
    elif attr == "HOUSE_FROM_AD":
        ref = ad or "AD"
        rp = pmap.get(ad or "")
        if rp and rp.get("sign") is not None and p.get("sign") is not None:
            actual = _sign_dist(int(rp["sign"]), int(p["sign"]))
    elif attr == "RELATIVE_HOUSE" and ref == "LAGNA":
        if lagna_sign and p.get("sign") is not None:
            actual = _sign_dist(lagna_sign, int(p["sign"]))
    elif attr == "RELATIVE_HOUSE":
        rp = pmap.get(ref)
        if rp and rp.get("sign") is not None and p.get("sign") is not None:
            actual = _sign_dist(int(rp["sign"]), int(p["sign"]))
    elif attr == "DIGNITY":
        calc_source = "DIGNITY_TABLE"
        if p.get("dignity") is not None:
            actual = str(p["dignity"]).upper()
        elif p.get("sign") is not None:
            s = int(p["sign"])
            lord = SIGN_LORD[s - 1]
            if _EXALTED.get(pid) == s:
                actual = "EXALTED"
            elif _DEBILITATED.get(pid) == s:
                actual = "DEBILITATED"
            elif s in OWN_SIGNS.get(pid, ()):
                actual = "OWN"
            elif lord in NATURAL_ENEMIES.get(pid, frozenset()):
                actual = "ENEMY"
            elif lord in NATURAL_FRIENDS.get(pid, frozenset()):
                actual = "FRIEND"
            else:
                actual = "NEUTRAL"
        # Production dignity values do not normally emit ENEMY/FRIEND; derive from natural
        # relationship when checking ENEMY/FRIEND against a non-special dignity label.
        if (
            actual in ("NEUTRAL", "NORMAL", "UNKNOWN")
            and p.get("sign") is not None
            and op in ("IN", "EQ", "IS", "EQUALS")
        ):
            lord = SIGN_LORD[int(p["sign"]) - 1]
            if lord in NATURAL_ENEMIES.get(pid, frozenset()):
                actual = "ENEMY"
            elif lord in NATURAL_FRIENDS.get(pid, frozenset()):
                actual = "FRIEND"
    elif attr == "WANING":
        calc_source = "NATAL_LUNAR_ELONGATION"
        sun_lon = pmap.get("SU", {}).get("longitude")
        if pid == "MO" and p.get("longitude") is not None and sun_lon is not None:
            actual = (float(p["longitude"]) - float(sun_lon)) % 360 > 180
    elif attr == "AD_PHASE":
        if expected in ("FIRST_TWO_MONTHS", "AFTER_TWO_MONTHS"):
            calc_source = "CONVENTION_TWO_TWELFTHS_OF_CONFIGURED_DASHA_YEAR"
            early = p.get("ad_first_two_months")
            if isinstance(early, bool):
                actual = "FIRST_TWO_MONTHS" if early else "AFTER_TWO_MONTHS"
        else:
            calc_source = "CONVENTION_EQUAL_AD_THIRDS"
            actual = p.get("ad_phase")
    elif attr == "COMBUST":
        calc_source = "COMBUSTION_CHECK"
        actual = bool(p["combust"]) if p.get("combust") is not None else None
    elif attr == "RETROGRADE":
        calc_source = "EPHEMERIS_SPEED"
        actual = bool(p["retrograde"]) if p.get("retrograde") is not None else None
    elif attr == "STRENGTH":
        calc_source = "CANONICAL_REQUIRED_SHADBALA_RUPAS"
        req = (
            float(p["required_shadbala_rupas"])
            if p.get("required_shadbala_rupas") is not None
            else _FALLBACK_REQUIRED_SHADBALA_RUPAS.get(pid)
        )
        if req is None:
            # Rahu/Ketu have no canonical Shadbala threshold in BPHS / this engine.
            actual = None
        elif p.get("shadbala_rupas") is not None:
            actual = "STRONG" if float(p["shadbala_rupas"]) >= req else "WEAK"
        else:
            # Do NOT silently substitute dignity for missing Shadbala.
            actual = None
    elif attr == "STRENGTH_RATIO":
        calc_source = "CANONICAL_SHADBALA_RATIO"
        req = (
            float(p["required_shadbala_rupas"])
            if p.get("required_shadbala_rupas") is not None
            else _FALLBACK_REQUIRED_SHADBALA_RUPAS.get(pid)
        )
        if req is not None and req > 0 and p.get("shadbala_rupas") is not None:
            actual = float(p["shadbala_rupas"]) / req
        else:
            actual = None
    elif attr == "BALADI_AVASTHA":
        calc_source = "BPHS_CH45_BALADI_AVASTHA"
        if p.get("longitude") is not None:
            actual = _baladi_avastha(float(p["longitude"]))
        elif p.get("baladi_avastha") is not None:
            actual = str(p["baladi_avastha"]).upper()
    elif attr == "SHADBALA":
        calc_source = "SHADBALA"
        actual = float(p["shadbala_rupas"]) if p.get("shadbala_rupas") is not None else None
    elif attr == "NEECHA_BHANGA":
        calc_source = "NEECHA_BHANGA"
        actual = bool(p["neecha_bhanga"]) if p.get("neecha_bhanga") is not None else None
    elif attr == "SIGN_LORD":
        calc_source = "SIGN_LORD_TABLE"
        actual = SIGN_LORD[int(p["sign"]) - 1] if p.get("sign") is not None else None
    elif attr == "DISPOSITOR":
        calc_source = "DISPOSITOR_LOOKUP"
        actual = SIGN_LORD[int(p["sign"]) - 1] if p.get("sign") is not None else None
    elif attr == "OWNS_HOUSE":
        calc_source = "OWNERSHIP_TABLE"
        actual = _owned_houses(pid, lagna_sign)
    elif attr in ("CONJUNCT_HOUSE_LORD", "ASPECTED_BY_HOUSE_LORD"):
        calc_source = "WHOLE_SIGN_LORDSHIP_AND_CONJUNCTION"
        if attr == "ASPECTED_BY_HOUSE_LORD":
            calc_source = "WHOLE_SIGN_LORDSHIP_AND_FULL_ASPECT"
        house = cond.get("house")
        if type(house) is not int or not 1 <= house <= 12:
            return _trace(
                condition_id=cid,
                expected=expected,
                actual=None,
                reference=ref,
                calculation_source=calc_source,
                operator=op,
                result="INVALID",
                missing_calculation=None,
                explanation="House must be an integer between 1 and 12.",
            )
        if lagna_sign is not None and p.get("sign") is not None:
            lord = SIGN_LORD[(lagna_sign + house - 2) % 12]
            ref = f"LAGNA.H{house}.{lord}"
            h_lord_sign = pmap.get(lord, {}).get("sign")
            if h_lord_sign is not None:
                actual = lord != pid and (
                    _parashari_full_aspect(lord, int(h_lord_sign), int(p["sign"]))
                    if attr == "ASPECTED_BY_HOUSE_LORD"
                    else int(h_lord_sign) == int(p["sign"])
                )
    elif attr == "CONJUNCTION":
        calc_source = "WHOLE_SIGN_CONJUNCTION"
        if p.get("sign") is not None:
            joined = sorted(
                oid for oid, body in pmap.items() if oid != pid and body.get("sign") == p["sign"]
            )
            # For IN/NOT_IN, one known conjunction settles the question.
            # A negative answer requires positions for every candidate.
            candidates = set(expected or ()) - {pid} if op in ("IN", "NOT_IN") else set()
            if candidates.intersection(joined) or all(
                pmap.get(oid, {}).get("sign") is not None for oid in candidates
            ):
                actual = joined
    elif attr in (
        "CONJUNCT_WITH_FUNCTIONAL_YOGAKARAKA",
        "ASPECTED_BY_BENEFIC",
        "ASPECTED_BY_MALEFIC",
        "BENEFIC_INFLUENCE",
    ):
        yoga = attr == "CONJUNCT_WITH_FUNCTIONAL_YOGAKARAKA"
        calc_source = {
            "CONJUNCT_WITH_FUNCTIONAL_YOGAKARAKA": "FUNCTIONAL_NATURE_CONJUNCTION",
            "BENEFIC_INFLUENCE": "CONJUNCTION_OR_PARASHARI_FULL_ASPECT",
        }.get(attr, "PARASHARI_FULL_ASPECT")
        if p.get("sign") is not None and (not yoga or lagna_sign is not None):
            ps = int(p["sign"])
            if yoga:
                eligible = {
                    oid
                    for oid in set(SIGN_LORD)
                    if _is_yogakaraka(oid, pmap.get(oid, {}), lagna_sign)
                }
            elif attr == "ASPECTED_BY_MALEFIC":
                eligible = {"SU", "MA", "SA"}
            else:
                eligible = _NATURAL_BENEFICS
            complete = True
            for oid in eligible - {pid}:
                position = pmap.get(oid, {}).get("sign")
                if position is None:
                    complete = False
                    continue
                joined_here = int(position) == ps and (yoga or attr == "BENEFIC_INFLUENCE")
                aspected = not yoga and _parashari_full_aspect(oid, int(position), ps)
                if joined_here or aspected:
                    actual = True
                    break
            else:
                actual = False if complete else None
    elif attr == "EXCHANGE":
        calc_source = "PARIVARTANA_CHECK"
        ref_pid = ref
        if ref_pid.startswith("LORD_") and ref_pid[5:].isdigit():
            h_num = int(ref_pid[5:])
            if lagna_sign is not None and 1 <= h_num <= 12:
                h_sign = ((int(lagna_sign) - 1 + h_num - 1) % 12) + 1
                ref_pid = SIGN_LORD[h_sign - 1]
            else:
                ref_pid = ""
        rp = pmap.get(ref_pid) if ref_pid else None
        if rp and p.get("sign") is not None and rp.get("sign") is not None and ref_pid != pid:
            p_lord = SIGN_LORD[int(p["sign"]) - 1]
            r_lord = SIGN_LORD[int(rp["sign"]) - 1]
            actual = p_lord == ref_pid and r_lord == pid
        elif rp and ref_pid == pid:
            actual = False
    elif attr == "NAVAMSHA_SIGN":
        calc_source = "CANONICAL_D9_NAVAMSHA"
        if p.get("d9_sign") is not None:
            actual = int(p["d9_sign"])
        elif p.get("longitude") is not None:
            actual = _d9_from_lon(float(p["longitude"]))
        if expected == "MO":
            moon = pmap.get("MO", {})
            expected = moon.get("d9_sign")
            if expected is None and moon.get("longitude") is not None:
                expected = _d9_from_lon(float(moon["longitude"]))
            if expected is None:
                actual = None
    elif attr == "ASHTAKAVARGA":
        calc_source = "ASHTAKAVARGA"
        bav_val = p.get("bav_points") if p.get("bav_points") is not None else p.get("bav")
        actual = int(bav_val) if bav_val is not None else None
    elif attr == "AVASTHA":
        calc_source = "AVASTHA"
        actual = str(p["avastha"]).upper() if p.get("avastha") is not None else None
    elif attr == "NATURAL_NATURE":
        calc_source = "CLASSICAL_NATURE"
        if pid in _NATURAL_BENEFICS:
            actual = "BENEFIC"
        elif pid in _NATURAL_MALEFICS:
            actual = "MALEFIC"
    elif attr == "FUNCTIONAL_NATURE":
        calc_source = "FUNCTIONAL_LORDSHIP"
        if p.get("functional_nature") is not None:
            actual = str(p["functional_nature"]).upper()
        elif lagna_sign is not None and pid in ("SU", "MO", "MA", "ME", "JU", "VE", "SA"):
            ruled = {
                h
                for h in range(1, 13)
                if SIGN_LORD[((int(lagna_sign) - 1 + h - 1) % 12)] == pid
            }
            is_kendra = bool(ruled & {4, 7, 10})
            is_trikona = bool(ruled & {1, 5, 9})
            is_trishadaya = bool(ruled & {3, 6, 11})
            is_dusthana = bool(ruled & {6, 8, 12})
            if is_kendra and bool(ruled & {5, 9}):
                actual = "YOGAKARAKA"
            elif is_trikona and not is_dusthana:
                actual = "BENEFIC"
            elif is_trishadaya or is_dusthana:
                actual = "MALEFIC"
            else:
                actual = "NEUTRAL"
    else:
        return _trace(
            condition_id=cid,
            expected=expected,
            actual=None,
            reference=ref,
            calculation_source=None,
            operator=op,
            result="UNSUPPORTED",
            missing_calculation=attr,
            explanation=f"Unsupported attribute {attr}.",
        )

    if op == "EXISTS":
        hit = actual is not None and actual != "UNKNOWN"
        if expected is False:
            hit = not hit
        return _trace(
            condition_id=cid,
            expected=expected,
            actual=actual,
            reference=ref,
            calculation_source=calc_source,
            operator=op,
            result="MATCH" if hit else "NO_MATCH",
            missing_calculation=None if hit else f"{pid}.{attr}",
            explanation=f"EXISTS({pid}.{attr}) -> {'MATCH' if hit else 'NO_MATCH'}.",
        )

    if actual is None or actual == "UNKNOWN":
        return _trace(
            condition_id=cid,
            expected=expected,
            actual=None,
            reference=ref,
            calculation_source=calc_source,
            operator=op,
            result="UNKNOWN",
            missing_calculation=f"{pid}.{attr}",
            explanation=f"{pid}.{attr} from {ref} is unavailable.",
        )

    try:
        if op in ("EQ", "IS", "EQUALS"):
            hit = actual == expected
        elif op in ("NE", "NOT_EQUALS"):
            hit = actual != expected
        elif op == "IN":
            if isinstance(actual, list):
                hit = any(x in (expected or ()) for x in actual)
            else:
                hit = actual in (expected or ())
        elif op == "NOT_IN":
            if isinstance(actual, list):
                hit = all(x not in (expected or ()) for x in actual)
            else:
                hit = actual not in (expected or ())
        elif op == "BETWEEN":
            if not isinstance(expected, (list, tuple)) or len(expected) != 2:
                raise ValueError("BETWEEN expects a 2-element sequence")
            lo, hi = expected
            hit = lo <= actual <= hi
        elif op == "GT":
            hit = actual > expected
        elif op == "GTE":
            hit = actual >= expected
        elif op == "LT":
            hit = actual < expected
        elif op == "LTE":
            hit = actual <= expected
        else:
            return _trace(
                condition_id=cid,
                expected=expected,
                actual=actual,
                reference=ref,
                calculation_source=calc_source,
                operator=op,
                result="INVALID",
                missing_calculation=None,
                explanation=f"Unsupported operator {op}.",
            )
    except (TypeError, ValueError):
        return _trace(
            condition_id=cid,
            expected=expected,
            actual=actual,
            reference=ref,
            calculation_source=calc_source,
            operator=op,
            result="INVALID",
            missing_calculation=None,
            explanation="Type mismatch during condition comparison.",
        )

    return _trace(
        condition_id=cid,
        expected=expected,
        actual=actual,
        reference=ref,
        calculation_source=calc_source,
        operator=op,
        result="MATCH" if hit else "NO_MATCH",
        missing_calculation=None,
        explanation=f"{pid}.{attr} from {ref}: actual={actual} {op} expected={expected} -> {'MATCH' if hit else 'NO_MATCH'}.",
    )


def compute_clause_status(
    *,
    has_source: bool,
    has_conditions_or_unconditional: bool,
    has_outcomes: bool,
    semantically_tested: bool = False,
    runtime_integrated: bool = False,
    expert_approved: bool = False,
) -> str:
    """Dynamically compute RED/ORANGE/YELLOW/BLUE/GREEN from actual evidence (never hardcoded)."""
    if not has_source:
        return "RED"
    if not (has_conditions_or_unconditional and has_outcomes):
        return "ORANGE"
    if not (semantically_tested and runtime_integrated):
        return "YELLOW"
    if not expert_approved:
        return "BLUE"
    return "GREEN"


def evaluate_clause(
    clause: dict[str, Any],
    planets: list[dict[str, Any]],
    *,
    lagna_sign: int | None = None,
) -> dict[str, Any]:
    """Evaluate a single classical clause against chart facts, honoring exceptions."""
    md = clause.get("md")
    ad = clause.get("ad")
    cond = clause.get("conditions")
    if clause.get("unconditional") is True:
        trace = _trace(
            condition_id=clause["clause_id"],
            expected="UNCONDITIONAL_PERIOD_RULE",
            actual=f"{md or ''}/{ad or ''}/{clause.get('pd') or ''}",
            reference="PERIOD",
            calculation_source="DASHA_PERIOD",
            operator="PERIOD_ACTIVE",
            result="MATCH",
            missing_calculation=None,
            explanation="Unconditional traditional period passage.",
        )
    elif not cond:
        trace = _trace(
            condition_id=clause["clause_id"],
            expected=None,
            actual=None,
            reference=None,
            calculation_source=None,
            operator="NONE",
            result="NOT_APPLICABLE",
            missing_calculation=None,
            explanation="Clause has no executable condition tree yet.",
        )
    else:
        trace = evaluate_condition(cond, planets, lagna_sign=lagna_sign, md=md, ad=ad)

    exception_traces: list[dict[str, Any]] = []
    exception_applied = False
    has_unknown_exception = False
    if trace["result"] == "MATCH" and clause.get("exceptions"):
        for exc in clause["exceptions"]:
            if isinstance(exc, dict) and exc.get("condition"):
                et = evaluate_condition(
                    exc["condition"], planets, lagna_sign=lagna_sign, md=md, ad=ad
                )
                exception_traces.append(et)
                if et["result"] == "MATCH":
                    exception_applied = True
                    trace = _trace(
                        condition_id=clause["clause_id"],
                        expected="EXCEPTION_NOT_MATCHED",
                        actual="EXCEPTION_MATCHED",
                        reference=et.get("reference"),
                        calculation_source="EXCEPTION_GATE",
                        operator="EXCEPT",
                        result="NO_MATCH",
                        missing_calculation=None,
                        explanation=f"Clause suppressed by exception: {exc.get('reason') or et['explanation']}",
                        children=[trace, et],
                    )
                    break
                if et["result"] == "UNKNOWN":
                    has_unknown_exception = True
        # Conservative 3-valued exception gate (Defect 5): never silently convert an
        # indeterminate exception into an established MATCH.
        if not exception_applied and has_unknown_exception:
            trace = _trace(
                condition_id=clause["clause_id"],
                expected="EXCEPTION_EVALUABLE",
                actual="UNKNOWN",
                reference=None,
                calculation_source="EXCEPTION_GATE",
                operator="EXCEPT",
                result="UNKNOWN",
                missing_calculation="exception_fact_missing",
                explanation="Primary condition matched, but a required exception could not be evaluated (UNKNOWN).",
                children=[trace, *exception_traces],
            )

    matched = trace["result"] == "MATCH"
    return {
        "clause_id": clause["clause_id"],
        "parent_passage": clause["parent_passage"],
        "source_clause_id": clause.get("source_clause_id", clause["clause_id"]),
        "timing_notes": clause.get("timing_notes", ""),
        "chapter": clause["chapter"],
        "verse_start": clause.get("verse_start"),
        "verse_end": clause.get("verse_end"),
        "scope": clause["scope"],
        "md": md,
        "ad": ad,
        "pd": clause.get("pd"),
        "status": trace["result"],
        "trace": trace,
        "exception_applied": exception_applied,
        "exception_traces": exception_traces,
        "activated_outcomes": list(clause.get("outcomes", [])) if matched else [],
        "withheld_outcomes": [] if matched else list(clause.get("outcomes", [])),
        "scoring_eligibility": False,
        "expert_review_status": clause.get("expert_review_status", "NOT_REVIEWED"),
    }


def evaluate_period_clauses(
    md: str,
    ad: str,
    pd: str | None,
    planets: list[dict[str, Any]],
    *,
    lagna_sign: int | None = None,
    disabled_clause_ids: set[str] | None = None,
) -> dict[str, Any]:
    """Evaluate all applicable V8 clauses for an active period (supporting ablation)."""
    disabled = disabled_clause_ids or set()
    evaluated = [
        evaluate_clause(cl, planets, lagna_sign=lagna_sign)
        for cl in load_applicable_clauses(md, ad, pd)
        if cl["clause_id"] not in disabled and cl.get("source_clause_id") not in disabled
    ]
    matched_outcomes = [o for ev in evaluated for o in ev["activated_outcomes"]]
    return {
        "active_period": {"md": md, "ad": ad, "pd": pd},
        "evaluated_count": len(evaluated),
        "matched_count": sum(1 for e in evaluated if e["status"] == "MATCH"),
        "clauses": evaluated,
        "matched_outcomes": matched_outcomes,
        "scoring_eligibility": False,
    }
