"""Private V29 research policy shared with the source comparison tool."""

from typing import Any

SIGNS = range(1, 13)


def facts(chart: dict[str, Any]) -> dict[str, Any]:
    from parashar.contracts.dignity import NATURAL_ENEMIES
    from parashar.contracts.panchang import SIGN_LORD
    from parashar.knowledge.dasha_clause_evaluator import (
        _NATURAL_BENEFICS,
        _NATURAL_MALEFICS,
        _parashari_full_aspect,
    )

    lagna = chart.get("lagna")
    if type(lagna) is not int or lagna not in SIGNS:
        lagna = None
    planets = {p["id"]: p for p in chart["planets"]}

    def sign(pid: str) -> Any:
        value = planets.get(pid, {}).get("sign")
        return value if type(value) is int and value in SIGNS else None

    def distance(pid: str, anchor: int | None) -> int | None:
        return (sign(pid) - anchor) % 12 + 1 if sign(pid) and anchor in SIGNS else None

    values = {"lagna": lagna if lagna in SIGNS else None, **chart.get("period", {})}

    def influence(pid: str, sources: set[str] | list[str], aspect: bool = False) -> bool | None:
        if sign(pid) is None:
            return None
        unknown = False
        for other in set(sources) - {pid}:
            if not sign(other):
                unknown = True
            elif (
                _parashari_full_aspect(other, sign(other), sign(pid))
                if aspect
                else sign(other) == sign(pid)
            ):
                return True
        return None if unknown else False

    values["ad.nature"] = (
        "benefic"
        if values.get("ad") in _NATURAL_BENEFICS
        else "malefic"
        if values.get("ad") in _NATURAL_MALEFICS
        else None
    )
    for pid, p in planets.items():
        if sign(pid) is None:
            continue
        if pid in NATURAL_ENEMIES:
            values[pid + ".enemy"] = SIGN_LORD[sign(pid) - 1] in NATURAL_ENEMIES[pid]
        if p.get("shadbala_rupas") is not None and p.get("required_shadbala_rupas") is not None:
            values[pid + ".strong"] = float(p["shadbala_rupas"]) >= float(
                p["required_shadbala_rupas"]
            )
        for label, group in (("benefic", _NATURAL_BENEFICS), ("malefic", _NATURAL_MALEFICS)):
            values[pid + "." + label] = influence(pid, group)
            values[pid + "." + label + "_aspect"] = influence(pid, group - {"RA", "KE"}, True)
        values[pid + ".SA_aspect"] = influence(pid, ["SA"], True)
        values[pid + ".SA"] = influence(pid, ["SA"])
        for partner in ("RA", "MA"):
            values[pid + "." + partner] = influence(pid, [partner])
        if lagna:
            for h in (1, 8, 9, 10):
                lord = SIGN_LORD[(lagna + h - 2) % 12]
                values[f"{pid}.lord{h}"] = influence(pid, [lord])
                values[f"{pid}.lord{h}_aspect"] = influence(pid, [lord], True)

        values[pid + ".house"] = distance(pid, lagna)
        values[pid + ".from_RA"] = distance(pid, sign("RA"))
        values[pid + ".sign"] = sign(pid)
        values[pid + ".d9"] = (
            p.get("d9_sign")
            if type(p.get("d9_sign")) is int and p.get("d9_sign") in SIGNS
            else None
        )
        values[pid + ".combust"] = p.get("combust")
        values[pid + ".sign_lord"] = SIGN_LORD[sign(pid) - 1]
    for combo in ("SU ME", "SU ME MA", "SU ME JU"):
        signs = [sign(pid) for pid in combo.split()]
        values[combo] = False if len(set(signs) - {None}) > 1 else None if None in signs else True
    lords = [k for k, p in planets.items() if 10 in (p.get("lordships") or [])]
    if len(lords) == 1:
        lord = lords[0]
        p = planets[lord]
        strength = p.get("shadbala_rupas")
        threshold = p.get("required_shadbala_rupas")
        if strength is not None and threshold is not None:
            values["lord10.weak"] = float(strength) < float(threshold)
        nearby = [sign(x) for x in ("SU", "MA", "SA", "RA", "KE") if x != lord]
        if sign(lord):
            values["lord10.malefic"] = (
                True if sign(lord) in nearby else None if None in nearby else False
            )
    return values


def check(tree: dict[str, Any], values: dict[str, Any]) -> bool | None:
    if len(tree) != 1:
        raise ValueError(tree)
    key, target = next(iter(tree.items()))
    if key in ("all", "any"):
        if not target:
            raise ValueError(tree)
        results = [check(t, values) for t in target]
        decisive = key == "any"
        if decisive in results:
            return decisive
        return None if None in results else not decisive
    if not isinstance(target, list) or not target:
        raise ValueError(tree)
    actual = values.get(key)
    if actual is None:
        return None
    return any(type(actual) is type(expected) and actual == expected for expected in target)


def evaluate_legacy(chart: dict[str, Any]) -> dict[str, Any]:
    from sqlalchemy import text

    from parashar.knowledge.pg_backend_bridge import get_engine

    with get_engine().connect() as conn:
        rows = conn.execute(
            text("""select r.rule_id,v.condition_tree,o.outcome_key from knowledge.rules r
        join knowledge.rule_versions v on v.rule_id=r.id join knowledge.release_members m on m.rule_version_id=v.id
        join knowledge.knowledge_releases k on k.id=m.release_id join knowledge.rule_outcomes o on o.rule_version_id=v.id
        where k.release_code='v53_legacy_research_01' and k.rule_count=30 and not k.is_active
        and not r.scoring_eligibility and v.condition_schema_version=53 order by r.rule_id""")
        ).all()
    if len(rows) != 30 or len({r[0] for r in rows}) != 30:
        raise ValueError("Incomplete or active legacy research release")
    values = facts(chart)
    states = {}
    evidence = {}
    for rid, tree, outcome in rows:
        value = check(tree, values)
        states[rid] = "UNKNOWN" if value is None else "MATCH" if value else "NO_MATCH"
        if value:
            evidence[rid] = outcome
    return {
        "states": states,
        "outcomes": evidence,
        "affects_score": False,
        "policy": "V29 source comparison, fixed natural graha groups, whole signs, project Shadbala thresholds",
    }
