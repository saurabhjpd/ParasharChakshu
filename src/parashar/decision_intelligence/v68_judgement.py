"""Research-only, explainable conjunction of independent evidence layers."""

from collections import Counter
from itertools import pairwise
from typing import Any

from parashar.astrocore.kundali import Kundali
from parashar.contracts.ports import EphemerisConfig, EphemerisPort
from parashar.decision_intelligence.v64_natal import FOCUS, natal_evidence
from parashar.decision_intelligence.v65_timing import period_evidence, period_windows
from parashar.decision_intelligence.v67_transit import transit_evidence, transit_positions


def decide(
    natal: dict[str, Any], period: dict[str, Any], transit: dict[str, Any]
) -> dict[str, Any]:
    levels = {x.split(":")[0] for x in period["support"]}
    missing = []
    blocks = []
    conflicts = []
    layers = {
        "natal": natal,
        "varga": natal["varga"],
        "period": period,
        "transit": transit,
        "bindus": transit["ashtakavarga"],
    }
    for key, layer in layers.items():
        pos, neg = len(set(layer["support"])), len(set(layer["caution"]))
        if pos and neg:
            conflicts.append(key)
        if neg and neg >= pos:
            blocks.append(key + ":OPPOSED" if neg > pos else key + ":MIXED")
        if key in ("transit", "bindus") and not pos:
            blocks.append(key + ":NO_SUPPORT")
        if any(not x.endswith(":STABILITY_UNCHECKED") for x in layer["unknown"]):
            missing.append(key)
    if not natal["support"] and not natal["varga"]["support"]:
        blocks.append("NO_NATAL_SUPPORT")
    if not levels.intersection(("MD", "AD")):
        blocks.append("NO_PARENT_PERIOD")
    if not levels.intersection(("PD", "SD")):
        blocks.append("NO_FINE_PERIOD")
    return {
        "state": "UNKNOWN" if missing else "NO_SIGNAL" if blocks else "SUPPORTED",
        "blocks": blocks,
        "conflicts": conflicts,
        "missing": missing,
    }


def annual_timing(
    chart: Kundali,
    eph: EphemerisPort,
    cfg: EphemerisConfig,
    year: int,
    zone: str,
    matched: set[str] | None = None,
    *,
    details: bool = True,
    stability: dict[str, Any] | None = None,
) -> dict[str, Any]:
    periods = period_windows(chart, year, zone)
    if any(a["end"] != b["start"] for a, b in pairwise(periods)):
        raise ValueError("Discontinuous Dasha windows")
    midpoints = [p["start"] + (p["end"] - p["start"]) / 2 for p in periods]
    positions = transit_positions(eph, cfg, midpoints)
    events: dict[str, dict[str, Any]] = {}
    for event in FOCUS:
        natal = natal_evidence(chart, {"varga_stability": stability}, event, matched or set())
        states: Counter[str] = Counter()
        reasons: Counter[str] = Counter()
        active = known = 0.0
        trace = []
        for p, sky, t in zip(periods, positions, midpoints, strict=True):
            period = period_evidence(chart, p, event)
            transit = transit_evidence(chart, {}, event, sky)
            decision = decide(natal, period, transit)
            state = decision["state"]
            states[state] += 1
            reasons.update(decision["blocks"])
            seconds = (p["end"] - p["start"]).total_seconds()
            if state != "UNKNOWN":
                known += seconds
            if state == "SUPPORTED":
                active += seconds
            if details:
                trace.append(
                    {**p, "sample_utc": t, "period": period, "transit": transit, **decision}
                )
        events[event] = {
            "state": "ABSTAIN" if not known else "SUPPORTED" if active else "NO_SIGNAL",
            "supported_fraction": active / known if known else None,
            "evaluated_days": known / 86400,
            "supported_days": active / 86400,
            "counts": dict(states),
            "block_counts": dict(reasons),
        }
        if details:
            events[event].update(natal=natal, windows=trace)
    return {
        "year": year,
        "zone": zone,
        "windows": len(periods),
        "events": events,
        "v61_natal_available": matched is not None,
        "method": "V70_EXPERIMENTAL_MIDPOINT",
        "affects_score": False,
        "probability": None,
    }
