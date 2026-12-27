"""Experimental within-layer evidence caps. Input traces remain intact."""

from typing import Any

from parashar.decision_intelligence.v63_features import RULE_GROUPS

_NATAL_GROUPS = {
    group: frozenset(ids)
    for groups in RULE_GROUPS.values()
    for group, ids in groups.items()
    if group.startswith("natal_")
}


def mitigate(layer_name: str, layer: dict[str, Any]) -> dict[str, Any]:
    """Count distinct reasons without transferring mitigation across lords or layers."""
    support = set(layer["support"])
    caution = set(layer["caution"])
    positive = float(len(support))
    negative = len(caution)
    adjustments: list[str] = []
    if layer_name in {"parent", "fine"}:
        # V65 emits LEVEL:LORD:LINKS and LEVEL:LORD:CONDITION.
        active = {reason.rsplit(":", 1)[0] for reason in support}
        for prefix in sorted(active):
            warnings = caution.intersection({prefix + ":COMBUST", prefix + ":DEBILITATED"})
            if warnings:
                links = sum(reason.rsplit(":", 1)[0] == prefix for reason in support)
                positive -= links - 0.5
                negative -= len(warnings) - 1
                adjustments.append(f"{prefix}:HALF_SUPPORT:CAUTION_CAP_1")
    elif layer_name == "natal":
        for group, ids in _NATAL_GROUPS.items():
            is_support = group.endswith("_support")
            overlap = ids.intersection(support if is_support else caution)
            if len(overlap) > 1:
                if is_support:
                    positive -= len(overlap) - 1
                else:
                    negative -= len(overlap) - 1
                adjustments.append(f"{group}:CAP_1:{len(overlap)}")
    return {"support": positive, "caution": negative, "adjustments": adjustments}
