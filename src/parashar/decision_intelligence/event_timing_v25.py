"""V25: Event-Specific Timing Windows & BPHS Ch. 72 Ashtakavarga Thresholds.

Implements:
- Explicit BPHS Ch. 72 Ashtakavarga Rekha bands: >30 (strong), 25..30 inclusive (moderate), <25 (weak).
- Explicit timing state classification across [start, end) intervals.
- Birth-time sensitivity dampening (downgrades timing precision when unstable).
"""

from __future__ import annotations

from typing import Any


def classify_ashtakavarga_ch72(rekhas: int | None) -> dict[str, Any]:
    """BPHS Ch. 72 exact Rekha boundaries: >30 strong, 25..30 inclusive moderate, <25 weak."""
    if rekhas is None:
        return {"rekhas": None, "band": "UNAVAILABLE", "source": "BPHS_CH72"}
    r = int(rekhas)
    if r > 30:
        band = "STRONG_ABOVE_30"
    elif 25 <= r <= 30:
        band = "MODERATE_25_TO_30"
    else:
        band = "WEAK_BELOW_25"
    return {"rekhas": r, "band": band, "source": "BPHS_CH72"}


def classify_timing_state(
    *,
    has_natal: bool,
    has_active_dasha: bool,
    has_transit: bool,
    conflicting: bool,
    birth_time_unstable: bool,
    missing_required: bool,
) -> str:
    """Return canonical V25.3 timing state without inventing exact event dates."""
    if missing_required:
        return "INSUFFICIENT_DATA"
    if birth_time_unstable:
        return "UNSTABLE_TIMING"
    if conflicting:
        return "CONFLICTING_TIMING"
    if has_active_dasha and has_transit:
        return "MULTIPLE_TIMING_FACTORS"
    if has_active_dasha:
        return "ACTIVE_DASHA"
    if has_transit:
        return "TRANSIT_SUPPORT"
    if has_natal:
        return "TIMING_UNCONFIRMED"
    return "NO_EVENT_EVIDENCE"
