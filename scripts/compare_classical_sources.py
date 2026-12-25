"""Offline source comparison. No production scores or customer text are modified."""

from pathlib import Path
import json
import sys

SIGNS = range(1, 13)


def facts(chart):
    from parashar.knowledge.dasha_clause_evaluator import (
        _parashari_full_aspect,
        _NATURAL_BENEFICS,
        _NATURAL_MALEFICS,
        SIGN_LORD,
    )
    from parashar.contracts.dignity import NATURAL_ENEMIES

    lagna = chart.get("lagna")
    if type(lagna) is not int or lagna not in SIGNS:
        lagna = None
    planets = {p["id"]: p for p in chart["planets"]}

    def sign(pid):
        value = planets.get(pid, {}).get("sign")
        return value if type(value) is int and value in SIGNS else None

    def distance(pid, anchor):
        return (sign(pid) - anchor) % 12 + 1 if sign(pid) and anchor in SIGNS else None

    values = {"lagna": lagna if lagna in SIGNS else None, **chart.get("period", {})}

    def influence(pid, sources, aspect=False):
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
    for group in ("SU ME", "SU ME MA", "SU ME JU"):
        signs = [sign(pid) for pid in group.split()]
        values[group] = False if len(set(signs) - {None}) > 1 else None if None in signs else True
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


def check(tree, values):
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


def trace(tree, values):
    key, target = next(iter(tree.items()))
    if key in ("all", "any"):
        return {key: [trace(t, values) for t in target], "result": check(tree, values)}
    return dict(fact=key, actual=values.get(key), allowed=target, result=check(tree, values))


def compare(chart, rules):
    values = facts(chart)
    rows = []
    for rule in rules:
        if rule["production_enabled"] is not False or rule["scoring_eligibility"] is not False:
            raise ValueError("Review-only sources required")
        outcome = check(rule["when"], values) if rule.get("when") else None
        status = (
            "REFERENCE"
            if not rule.get("when")
            else {True: "MATCH", False: "NO_MATCH", None: "UNKNOWN"}[outcome]
        )
        peers = []
        if outcome and rule.get("event"):
            for row in chart["bphs"]:
                if rule["event"] in (row.get("event_keys") or []) and row.get("direction") in (
                    "SUPPORT",
                    "CAUTION",
                ):
                    peers.append(
                        dict(
                            id=row["rule_id"],
                            relation="SAME_DIRECTION"
                            if row["direction"] == rule["direction"]
                            else "OPPOSED",
                        )
                    )
        rows.append(
            dict(
                id=rule["id"],
                status=status,
                bphs=peers,
                source=rule["source"],
                direction=rule["direction"],
                event=rule.get("event"),
                trace=trace(rule["when"], values) if rule.get("when") else None,
            )
        )
    matches = {row["id"] for row in rows if row["status"] == "MATCH"}
    return dict(
        affects_score=False,
        rows=rows,
        mixed_events=sorted(
            {
                r["event"]
                for r in rows
                if r["event"] and r["id"] in matches and r["direction"] == "SUPPORT"
            }
            & {
                r["event"]
                for r in rows
                if r["event"] and r["id"] in matches and r["direction"] == "CAUTION"
            }
        ),
        interpretation_tension=sorted(
            [rule["id"], peer]
            for rule in rules
            if rule["id"] in matches
            for peer in rule.get("qualifies", [])
            if peer in matches
        ),
    )


if __name__ == "__main__":
    root = Path(sys.argv[1])
    rules = json.loads((root / "rules.json").read_text())
    for name in sys.argv[2:]:
        result = compare(json.loads((root / f"{name}.json").read_text()), rules)
        (root / f"{name}-comparison.json").write_text(json.dumps(result, indent=2))
        print(
            name,
            [r["id"] for r in result["rows"] if r["status"] == "MATCH"],
            result["interpretation_tension"],
        )
