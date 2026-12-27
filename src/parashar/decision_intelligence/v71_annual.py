"""Exact duration integration over the V70 piecewise-constant evidence trace."""

from bisect import bisect_right
from datetime import timedelta
from typing import Any

from parashar.decision_intelligence.v71_weights import weighted_score

DAY = 86_400_000_000
SPAN = 30 * DAY


def rolling(rows: list[dict[str, Any]]) -> dict[str, Any]:
    """Extrema occur when either end meets a boundary. Gaps cannot supply evidence."""
    best = None
    supported = None
    origin = None
    offsets = [0]
    integrals = [(0.0, 0)]
    prev = None

    def at(t: int) -> tuple[float, int]:
        i = bisect_right(offsets, t) - 1
        area, duration = integrals[i]
        if offsets[i] == t:
            return area, duration
        delta = t - offsets[i]
        scale = delta / (offsets[i + 1] - offsets[i])
        return area + (integrals[i + 1][0] - area) * scale, duration + (
            delta if integrals[i + 1][1] > duration else 0
        )

    # Evaluate each contiguous run without interpolating through UNKNOWN.
    for row in [*rows, None]:
        if row is None or row["state"] == "UNKNOWN" or prev != row["start"]:
            if origin is not None and offsets[-1] >= SPAN:
                starts = set(offsets).union(t - SPAN for t in offsets)
                for t in sorted(starts):
                    if t < 0 or t + SPAN > offsets[-1]:
                        continue
                    a, d = at(t)
                    b, e = at(t + SPAN)
                    score = round((b - a) / SPAN, 10)
                    start = origin + timedelta(microseconds=t)
                    item = {
                        "start": start,
                        "end": start + timedelta(days=30),
                        "mean": score,
                        "supported_days": (e - d) / DAY,
                    }
                    if best is None or score > best["mean"]:
                        best = item
                    if supported is None or item["supported_days"] > supported["supported_days"]:
                        supported = item
            offsets = [0]
            integrals = [(0.0, 0)]
            origin = None
            if row is None or row["state"] == "UNKNOWN":
                continue
        if row["end"] <= row["start"] or (prev and row["start"] < prev):
            raise ValueError("Invalid or overlapping periods")
        origin = origin or row["start"]
        prev = row["end"]
        dt = (prev - row["start"]) // timedelta(microseconds=1)
        offsets.append(offsets[-1] + dt)
        area, duration = integrals[-1]
        integrals.append(
            (area + dt * row["score"], duration + (dt if row["state"] == "SUPPORTED" else 0))
        )
    return {
        "state": "ABSTAIN"
        if supported is None
        else "SUPPORTED"
        if supported["supported_days"] >= 15
        else "NO_SIGNAL",
        "rank_score": None if best is None else best["mean"],
        "peak_evidence": best,
        "peak_support": supported,
    }


def weighted_events(annual: dict[str, Any], *, details: bool = True) -> dict[str, Any]:
    events = {}
    for code, event in annual["events"].items():
        windows = [
            {
                "start": w["start"],
                "end": w["end"],
                **weighted_score(event["natal"], w["period"], w["transit"]),
            }
            for w in event["windows"]
        ]
        result = rolling(windows)
        if details:
            result["windows"] = windows
        else:
            result.pop("peak_support")
            result.pop("peak_evidence")
        events[code] = result
    return events


def weighted_report(annual: dict[str, Any]) -> dict[str, Any]:
    """Present both the sustained decision and independent evidence peak."""
    return {
        "year": annual["year"],
        "zone": annual["zone"],
        "windows": annual["windows"],
        "method": "V71_EXPERIMENTAL_WEIGHTED",
        "affects_score": False,
        "probability": None,
        "v61_natal_available": annual["v61_natal_available"],
        "events": weighted_events(annual),
    }
