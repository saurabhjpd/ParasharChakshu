"""V30.5: Dasha timing expression evaluator with explicit convention flagging."""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any

TIMING_CONVENTIONS: dict[str, str] = {
    "PHASE_THIRDS": "ENGINEERING_CONVENTION: beginning=[0,1/3), middle=[1/3,2/3), end=[2/3,1] of period span",
}


def resolve_period_phase(
    start_utc: datetime | None,
    end_utc: datetime | None,
    as_of_utc: datetime | None,
) -> dict[str, Any]:
    """Compute elapsed/remaining fractions and phase (START/MIDDLE/END) from real timestamps."""
    if start_utc is None or end_utc is None or as_of_utc is None or end_utc <= start_utc:
        return {"phase": None, "elapsed_ratio": None, "remaining_ratio": None, "convention": None}
    total_s = (end_utc - start_utc).total_seconds()
    elapsed_s = max(0.0, min(total_s, (as_of_utc - start_utc).total_seconds()))
    ratio = elapsed_s / total_s
    if ratio < (1.0 / 3.0):
        phase = "START"
    elif ratio < (2.0 / 3.0):
        phase = "MIDDLE"
    else:
        phase = "END"
    return {
        "phase": phase,
        "elapsed_ratio": round(ratio, 6),
        "remaining_ratio": round(1.0 - ratio, 6),
        "elapsed_days": round(elapsed_s / 86400.0, 2),
        "remaining_days": round((total_s - elapsed_s) / 86400.0, 2),
        "convention": TIMING_CONVENTIONS["PHASE_THIRDS"],
    }


def evaluate_timing_expression(
    expr: str,
    *,
    md_start: datetime | None,
    md_end: datetime | None,
    ad_start: datetime | None,
    ad_end: datetime | None,
    as_of_utc: datetime | None,
    n_value: int | None = None,
) -> dict[str, Any]:
    """Evaluate V30.5 timing expressions without fabricating dates."""
    if as_of_utc is None:
        return {"expression": expr, "state": "UNKNOWN", "reason": "as_of_utc missing"}
    if expr in ("DASHA_START", "DASHA_MIDDLE", "DASHA_END"):
        info = resolve_period_phase(md_start, md_end, as_of_utc)
        if info["phase"] is None:
            return {"expression": expr, "state": "UNKNOWN", "reason": "MD bounds missing"}
        target = expr.removeprefix("DASHA_")
        return {"expression": expr, "state": "MATCH" if info["phase"] == target else "NO_MATCH", **info}
    if expr in ("ANTARDASHA_START", "ANTARDASHA_MIDDLE", "ANTARDASHA_END"):
        info = resolve_period_phase(ad_start, ad_end, as_of_utc)
        if info["phase"] is None:
            return {"expression": expr, "state": "UNKNOWN", "reason": "AD bounds missing"}
        target = expr.removeprefix("ANTARDASHA_")
        return {"expression": expr, "state": "MATCH" if info["phase"] == target else "NO_MATCH", **info}
    if ad_start is None or ad_end is None:
        return {"expression": expr, "state": "UNKNOWN", "reason": "AD bounds missing"}
    if expr in ("FIRST_N_DAYS", "LAST_N_DAYS", "FIRST_N_MONTHS", "LAST_N_MONTHS"):
        if n_value is None or n_value <= 0:
            return {"expression": expr, "state": "INVALID", "reason": "positive n_value required"}
        delta = timedelta(days=n_value if "DAYS" in expr else n_value * 30)
        if expr.startswith("FIRST_"):
            hit = ad_start <= as_of_utc < (ad_start + delta)
        else:
            hit = (ad_end - delta) <= as_of_utc < ad_end
        return {
            "expression": expr,
            "state": "MATCH" if hit else "NO_MATCH",
            "convention": "ENGINEERING_CONVENTION: 1 month = 30 days" if "MONTHS" in expr else "EXACT_DAYS",
        }
    return {"expression": expr, "state": "UNSUPPORTED", "reason": f"unknown timing expr '{expr}'"}
