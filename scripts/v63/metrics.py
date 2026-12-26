"""Matched-year research diagnostics. No population probabilities or accuracy claims."""

import hashlib
import re
from collections import defaultdict

import numpy as np


def _fit(train, labels, test):
    """Ridge logistic, intercept unpenalized, lambda 1 for summed loss."""
    scale = train.std(axis=0)
    keep = scale > 1e-10
    if not keep.any():
        return np.full(len(test), 0.5)
    center = train.mean(axis=0)

    def design(x):
        return np.column_stack([np.ones(len(x)), (x[:, keep] - center[keep]) / scale[keep]])

    x = design(train)
    beta = np.zeros(x.shape[1])
    penalty = np.eye(len(beta))
    penalty[0, 0] = 0

    def sigmoid(z):
        return 1 / (1 + np.exp(-np.clip(z, -40, 40)))

    for _ in range(80):
        p = sigmoid(x @ beta)
        grad = x.T @ (p - labels) + penalty @ beta
        hess = x.T @ ((p * (1 - p))[:, None] * x) + penalty
        delta = np.linalg.solve(hess, grad)
        beta -= delta
        if np.max(np.abs(delta)) < 1e-8:
            return sigmoid(design(test) @ beta)
    raise ArithmeticError("Logistic fit failed to converge")


def _summary(scores, groups):
    diff = scores[::2] - scores[1::2]
    wins = diff > 1e-12
    ties = np.abs(diff) <= 1e-12
    credits = wins + 0.5 * ties
    unique, indices = np.unique(groups, return_inverse=True)
    bounds = None
    if len(unique) >= 10:
        rng = np.random.default_rng(6301)
        total = np.bincount(indices, weights=credits)
        sizes = np.bincount(indices)
        draw = rng.integers(len(unique), size=(2000, len(unique)))
        samples = total[draw].sum(axis=1) / sizes[draw].sum(axis=1)
        bounds = np.quantile(samples, [0.025, 0.975]).tolist()
    return {
        "higher": int(wins.sum()),
        "ties": int(ties.sum()),
        "lower": int((diff < -1e-12).sum()),
        "paired_concordance": float(credits.mean()),
        "group_bootstrap_95": bounds,
    }


def _event(pairs):
    rows = []
    for cid in sorted(pairs):
        pair = pairs[cid]
        if (
            len(pair) != 2
            or {r["positive"] for r in pair} != {0, 1}
            or pair[0]["year"] == pair[1]["year"]
        ):
            raise ValueError("Expected two different years and one occurrence per pair")
        rows.extend(sorted(pair, key=lambda r: -r["positive"]))
    names = sorted(rows[0]["v61_features"])
    if not names or any(sorted(r["v61_features"]) != names for r in rows):
        raise ValueError("Inconsistent or empty feature schema")
    if any(
        not isinstance(n, str)
        or not n.strip()
        or re.search(
            r"(^|[^a-z])(case_id|group_id|subject|year|date|positive|actual|outcome|label|target_year|event_year|age|id)([^a-z]|$)",
            n,
            re.IGNORECASE,
        )
        for n in names
    ):
        raise ValueError("Feature contains a forbidden identifier or label")
    x = np.array(
        [
            [r["age"], r["json_score"], r["postgres_score"], *(r["v61_features"][n] for n in names)]
            for r in rows
        ]
    )
    if x.dtype.kind not in "iuf" or not np.isfinite(x).all():
        raise ValueError("Nonfinite or nonnumeric score")
    labels = np.array([r["positive"] for r in rows])
    groups = [r["group_id"] for r in rows[::2]]
    unique = sorted(set(groups), key=lambda g: hashlib.sha256(g.encode()).digest())
    earlier = sum(a["year"] > b["year"] for a, b in zip(rows[::2], rows[1::2], strict=True))
    models = {
        key: _summary(x[:, j], groups) for j, key in enumerate(["raw_age", "json", "postgres"])
    }
    k = min(5, len(unique)) if len(unique) >= 10 else 0
    if k:
        fold = {g: i % k for i, g in enumerate(unique)}
        folds = np.repeat([fold[g] for g in groups], 2)
        for name, cols in {
            "v61_only": list(range(3, x.shape[1])),
            "postgres_v61": list(range(2, x.shape[1])),
            "age_only": [0],
            "age_postgres": [0, 2],
            "age_postgres_v61": [0, *range(2, x.shape[1])],
        }.items():
            pred = np.empty(len(x))
            for i in range(k):
                held = folds == i
                pred[held] = _fit(x[~held][:, cols], labels[~held], x[held][:, cols])
            models[name] = _summary(pred, groups)
    return {
        "status": "EXPLORATORY_ONLY",
        "accuracy": None,
        "pairs": len(groups),
        "groups": len(unique),
        "comparison_year_earlier": earlier,
        "one_sided_time_design": earlier in (0, len(groups)),
        "folds": k,
        "feature_count": len(names),
        "models": models,
    }


def evaluate(rows):
    """Cross-fit separately per endpoint. Bootstrap fixed predictions by family."""
    events = defaultdict(lambda: defaultdict(list))
    identities = {}
    for row in rows:
        cid, g, event = (row[k] for k in ("case_id", "group_id", "event_code"))
        if (
            not all(isinstance(v, str) and v.strip() for v in (cid, g, event))
            or identities.setdefault(cid, g) != g
        ):
            raise ValueError("Invalid group binding")
        if not isinstance(row["year"], int) or not isinstance(row["v61_features"], dict):
            raise TypeError("Invalid year or features")
        events[event][cid].append(row)
    return {event: _event(pairs) for event, pairs in events.items()}
