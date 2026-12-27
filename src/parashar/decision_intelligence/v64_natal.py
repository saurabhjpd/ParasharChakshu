"""Exploratory D1 and varga capacity evidence, independent of event dates.

These sign-level lord and karaka choices are research heuristics, not verified
event rules. Capacity cannot establish timing, event order or a job transition.
"""

from math import isfinite
from typing import Any

from parashar.astrocore.kundali import Kundali
from parashar.astrocore.markers import DEBILITATED, EXALTED
from parashar.astrocore.vargas import varga_sign
from parashar.contracts.dignity import OWN_SIGNS
from parashar.decision_intelligence.v63_features import RULE_GROUPS
from parashar.knowledge.planetary_nature_v44 import SIGN_LORDS

# Event-specific focal houses, significator and divisional chart.
FOCUS = {
    "FIRST_MARRIAGE": ((7,), "VE", 9),
    "FIRST_LIVE_CHILD": ((5,), "JU", 7),
    "EMPLOYMENT": ((6, 10), "SA", 10),
    "JOB_CHANGE": ((3, 10, 12), "SA", 10),
}


def _sign(row: dict[str, Any], division: int) -> int | None:
    sign = row.get("sign")
    if division == 1 and type(sign) is int and 1 <= sign <= 12:
        return sign
    value = row.get("longitude")
    if isinstance(value, bool) or not isinstance(value, (int, float, str)):
        return None
    try:
        longitude = float(value)
    except ValueError:
        return None
    if not isfinite(longitude) or not 0 <= longitude < 360:
        return None
    return int(longitude // 30) + 1 if division == 1 else varga_sign(longitude, division)


def natal_evidence(
    chart: Kundali, pred: dict[str, Any], event: str, matched: set[str]
) -> dict[str, Any]:
    """Preserve positive and contrary evidence separately; no probability weights."""
    houses, karaka, division = FOCUS[event]
    planets = {p["id"]: p for p in chart.planets}

    def capacity(d: int) -> dict[str, list[str]]:
        result: dict[str, list[str]] = {"support": [], "caution": [], "unknown": []}
        if d != 1:
            stability = (pred.get("varga_stability") or {}).get(f"d{d}")
            if (
                not isinstance(stability, (float, int))
                or isinstance(stability, bool)
                or not 0 <= stability <= 1
            ):
                result["unknown"].append(f"D{d}:STABILITY_UNCHECKED")
            elif stability < 1:
                result["unknown"].append(f"D{d}:UNSTABLE_ASCENDANT")
                return result
        asc = _sign(chart.lagna, d)
        roles: dict[str, list[str]] = {karaka: ["KARAKA"]}
        if asc is None:
            result["unknown"].append(f"D{d}:ASCENDANT")
        else:
            for house in houses:
                lord = SIGN_LORDS[(asc + house - 2) % 12 + 1]
                roles.setdefault(lord, []).append(f"L{house}")
        for pid, labels in roles.items():
            # Count a planet holding multiple roles only once per division.
            tag = f"D{d}:{pid}:{'+'.join(labels)}"
            sign = _sign(planets.get(pid, {}), d)
            if sign is None:
                result["unknown"].append(tag + ":SIGN")
            elif sign == DEBILITATED[pid]:
                result["caution"].append(tag + ":DEBILITATED")
            elif sign == EXALTED[pid]:
                result["support"].append(tag + ":EXALTED")
            elif sign in OWN_SIGNS[pid]:
                result["support"].append(tag + ":OWN")
        return result

    natal = capacity(1)
    for group, ids in RULE_GROUPS.get(event, {}).items():
        if group.startswith("natal_"):
            direction = group.rsplit("_", 1)[1]
            natal[direction].extend(sorted(matched.intersection(ids)))
    return {**natal, "varga": capacity(division), "method": "EXPERIMENTAL_SIGN_CAPACITY"}
