"""Independent Golden Benchmark metrics (Jaccard, NDCG@10, Spearman, Confidence MAE, Top-K Retention)."""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence


def jaccard(a: set[str], b: set[str]) -> float:
    """Compute Jaccard similarity |A & B| / |A | B|."""
    if not a and not b:
        return 0.0
    union = a | b
    return len(a & b) / len(union) if union else 0.0


def pairwise_claim_overlap(chart_claims: Mapping[str, set[str]]) -> dict[str, float]:
    """Compute pairwise Jaccard overlap across all charts."""
    chart_ids = sorted(chart_claims)
    scores: dict[str, float] = {}
    for i, chart_a in enumerate(chart_ids):
        for chart_b in chart_ids[i + 1 :]:
            scores[f"{chart_a}:{chart_b}"] = round(
                jaccard(chart_claims[chart_a], chart_claims[chart_b]), 4
            )
    return scores


def dcg(relevances: Sequence[int | float], k: int = 10) -> float:
    """Compute Discounted Cumulative Gain at K using gain(rel) = 2^rel - 1."""
    return sum(
        (2.0 ** float(rel) - 1.0) / math.log2(idx + 2) for idx, rel in enumerate(relevances[:k])
    )


def ndcg_at_k(
    ranked_claims: Sequence[str],
    relevance: Mapping[str, int | float],
    k: int = 10,
) -> float:
    """Compute NDCG@K against explicit expert claim judgements."""
    missing = [c for c in ranked_claims[:k] if c not in relevance]
    if missing:
        raise ValueError(f"Missing expert judgements: {sorted(missing)}")
    actual = [relevance[c] for c in ranked_claims[:k]]
    ideal = sorted(relevance.values(), reverse=True)[:k]
    ideal_dcg = dcg(ideal, k)
    return round(dcg(actual, k) / ideal_dcg, 4) if ideal_dcg else 1.0


def _average_ranks(values: Sequence[float]) -> list[float]:
    indexed = sorted(enumerate(values), key=lambda x: x[1])
    ranks = [0.0] * len(values)
    i = 0
    while i < len(indexed):
        j = i
        while j + 1 < len(indexed) and indexed[j + 1][1] == indexed[i][1]:
            j += 1
        avg_r = (i + j) / 2.0 + 1.0
        for t in range(i, j + 1):
            ranks[indexed[t][0]] = avg_r
        i = j + 1
    return ranks


def spearman_by_vector(engine: Sequence[float], expert: Sequence[float]) -> float | None:
    """Compute Spearman rank correlation for one P/C/A/T vector without external deps."""
    if len(engine) != len(expert) or len(engine) < 5:
        return None
    if len(set(engine)) < 2 or len(set(expert)) < 2:
        return None
    rx = _average_ranks(engine)
    ry = _average_ranks(expert)
    mx = sum(rx) / len(rx)
    my = sum(ry) / len(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry, strict=True))
    den_x = math.sqrt(sum((a - mx) ** 2 for a in rx))
    den_y = math.sqrt(sum((b - my) ** 2 for b in ry))
    if den_x == 0.0 or den_y == 0.0:
        return None
    return round(num / (den_x * den_y), 4)


def confidence_mae(predicted: Sequence[float], observed: Sequence[float]) -> float:
    """Mean Absolute Error between predicted engine confidence and observed perturbation stability."""
    if len(predicted) != len(observed) or not predicted:
        raise ValueError("Invalid confidence samples")
    return round(
        sum(abs(p - o) for p, o in zip(predicted, observed, strict=True)) / len(predicted), 4
    )


def top_k_retention(nominal: set[str], perturbed: set[str]) -> float:
    """Jaccard retention between nominal and time-perturbed top-K claim sets."""
    return round(jaccard(nominal, perturbed), 4)
