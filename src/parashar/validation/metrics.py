"""Scoring statistics: Wilson interval, Brier score, reliability table, ECE."""

from __future__ import annotations

import math
from collections.abc import Sequence
from typing import Any

Z_95 = 1.959963984540054


def wilson_ci(successes: float, n: int, z: float = Z_95) -> tuple[float, float]:
    """Wilson score interval for a proportion. ``successes`` may be fractional."""
    if n <= 0:
        return (0.0, 0.0)
    if not 0 <= successes <= n:
        raise ValueError("successes must be within [0, n]")
    p = successes / n
    z2 = z * z
    denom = 1.0 + z2 / n
    centre = (p + z2 / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z2 / (4 * n * n)) / denom
    return (max(0.0, centre - half), min(1.0, centre + half))


def brier_score(probs: Sequence[float], outcomes: Sequence[float]) -> float | None:
    """Mean squared error between stated probability and outcome (0..1)."""
    if len(probs) != len(outcomes):
        raise ValueError("length mismatch")
    if not probs:
        return None
    return sum((p - y) ** 2 for p, y in zip(probs, outcomes, strict=True)) / len(probs)


def reliability_table(
    probs: Sequence[float], outcomes: Sequence[float], bins: int = 10
) -> list[dict[str, Any]]:
    """Equal-width confidence bins with count, mean confidence and observed rate."""
    if len(probs) != len(outcomes):
        raise ValueError("length mismatch")
    rows: list[dict[str, Any]] = []
    for b in range(bins):
        lo, hi = b / bins, (b + 1) / bins
        idx = [i for i, p in enumerate(probs) if (lo <= p < hi) or (b == bins - 1 and p == 1.0)]
        n = len(idx)
        rows.append(
            {
                "bin": f"[{lo:.1f},{hi:.1f}{']' if b == bins - 1 else ')'}",
                "n": n,
                "mean_confidence": (sum(probs[i] for i in idx) / n) if n else None,
                "observed_rate": (sum(outcomes[i] for i in idx) / n) if n else None,
            }
        )
    return rows


def expected_calibration_error(
    probs: Sequence[float], outcomes: Sequence[float], bins: int = 10
) -> float | None:
    """ECE = sum_b (n_b / N) * |mean_conf_b - observed_b|."""
    if not probs:
        return None
    total = len(probs)
    ece = 0.0
    for row in reliability_table(probs, outcomes, bins):
        if row["n"]:
            ece += row["n"] / total * abs(row["mean_confidence"] - row["observed_rate"])
    return ece
