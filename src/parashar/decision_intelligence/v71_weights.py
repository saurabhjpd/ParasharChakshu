"""Fixed exploratory timing weights. Scores express signed evidence, not probability."""

from math import fsum
from typing import Any

from .v71_mitigation import mitigate

WEIGHTS = {
    "natal": 0.10,
    "varga": 0.10,
    "parent": 0.20,
    "fine": 0.20,
    "transit": 0.25,
    "bindus": 0.15,
}
THRESHOLD = 0.40


def weighted_score(
    natal: dict[str, Any], period: dict[str, Any], transit: dict[str, Any]
) -> dict[str, Any]:
    """Keep missing-data semantics of V68, including unscoped period gaps."""

    def split(prefixes: tuple[str, ...]) -> dict[str, list[str]]:
        return {
            k: [x for x in period[k] if x.startswith(prefixes)]
            for k in ("support", "caution", "unknown")
        }

    layers = {
        "natal": natal,
        "varga": natal["varga"],
        "parent": split(("MD:", "AD:")),
        "fine": split(("PD:", "SD:")),
        "transit": transit,
        "bindus": transit["ashtakavarga"],
    }
    missing = [
        k
        for k, layer in {
            "natal": natal,
            "varga": layers["varga"],
            "period": period,
            "transit": transit,
            "bindus": layers["bindus"],
        }.items()
        if any(not x.endswith(":STABILITY_UNCHECKED") for x in layer["unknown"])
    ]
    contributions = {}
    adjustments: list[str] = []
    for name, layer in layers.items():
        adjusted = mitigate(name, layer)
        pos, neg = adjusted["support"], adjusted["caution"]
        contributions[name] = WEIGHTS[name] * (pos - neg) / max(1, pos + neg)
        adjustments.extend(adjusted["adjustments"])
    # Avoid binary rounding flipping evidence exactly at the threshold.
    score = round(fsum(contributions.values()), 12)
    active = layers["parent"]["support"] or layers["fine"]["support"]
    state = "NO_SIGNAL"
    if missing:
        state = "UNKNOWN"
    elif score >= THRESHOLD and active and transit["support"]:
        state = "SUPPORTED"
    return {
        "state": state,
        "score": score,
        "contributions": contributions,
        "adjustments": adjustments,
        "missing": missing,
    }
