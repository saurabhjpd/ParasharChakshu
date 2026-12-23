"""Editorial routing only. A placement describes a topic, never a vote for an outcome."""

from typing import Any

from parashar.knowledge.schema import Rule

# The subject of a lordship rule is the house owned, not its destination.
_HOUSE_TOPICS = {
    1: "self",
    2: "wealth",
    3: "siblings",
    4: "property",
    5: "education",
    6: "service",
    7: "relationships",
    8: "transformation",
    9: "higher_learning",
    10: "career",
    11: "gains",
    12: "expenditure",
}


def rule_context(rule: Rule) -> dict[str, Any]:
    declared = rule.provenance.get("domain")
    if declared:
        return {"domain": declared}
    if rule.id.startswith(("R-BHAV-", "R-GRBH-")):
        key = str(rule.condition.get("key", ""))
        parts = key.split(".")
        if len(parts) == 3 and parts[1].isdigit():
            house = int(parts[1])
            if house in _HOUSE_TOPICS:
                return {
                    "domain": _HOUSE_TOPICS[house],
                    "context_house": house,
                    "context_kind": "lordship" if parts[0] == "lord_in_house" else "occupancy",
                }
    if rule.id.startswith("R-YOGA-"):
        group = rule.conflict_group or ""
        domain = {"yoga.kartari.h7": "relationships", "yoga.kartari.h10": "career"}.get(
            group, "wealth" if group.startswith("yoga.dhana.") else "yoga"
        )
        return {"domain": domain, "context_kind": "yoga"}
    return {"domain": "general"}
