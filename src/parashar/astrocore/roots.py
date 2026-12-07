"""Batched root refinement for monotone-crossing functions (shared by forecast and Panchang).

Each round evaluates a grid of K points inside every bracket in ONE call to the ephemeris, so a
bracket narrows by a factor K-1 per call instead of 2. Brackets must contain exactly one sign change.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence

GRID = 33

# f(bracket_index, jd) values for many (bracket, jd) pairs, returned in the same order.
BatchFn = Callable[[Sequence[int], Sequence[float]], list[float]]


def refine_many(
    f: BatchFn,
    brackets: Sequence[tuple[float, float]],
    tol_days: float,
    max_rounds: int = 8,
) -> list[float]:
    """Return one root per bracket, accurate to tol_days."""
    lo = [b[0] for b in brackets]
    hi = [b[1] for b in brackets]
    if not brackets:
        return []
    for _ in range(max_rounds):
        if max(h - low for low, h in zip(lo, hi, strict=True)) <= tol_days:
            break
        idx: list[int] = []
        jds: list[float] = []
        for i, (a, b) in enumerate(zip(lo, hi, strict=True)):
            for k in range(GRID):
                idx.append(i)
                jds.append(a + (b - a) * k / (GRID - 1))
        vals = f(idx, jds)
        for i in range(len(brackets)):
            row = vals[i * GRID : (i + 1) * GRID]
            first_neg = row[0] < 0
            for k in range(1, GRID):
                if (row[k] < 0) != first_neg:
                    a = lo[i] + (hi[i] - lo[i]) * (k - 1) / (GRID - 1)
                    b = lo[i] + (hi[i] - lo[i]) * k / (GRID - 1)
                    lo[i], hi[i] = a, b
                    break
    return [(a + b) / 2 for a, b in zip(lo, hi, strict=True)]
