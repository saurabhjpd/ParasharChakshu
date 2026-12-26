"""V37 Universal three-valued condition engine and dependency graph.

Pure deterministic Python — zero eval(), zero arbitrary code execution.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from typing import Any, Literal

EvalStatus = Literal[
    "MATCH",
    "NO_MATCH",
    "PARTIAL",
    "UNKNOWN",
    "NOT_APPLICABLE",
    "UNSUPPORTED",
    "INVALID",
    "DISABLED",
]

LOGIC_OPERATORS: frozenset[str] = frozenset({"ALL", "ANY", "NOT"})
COMPARISON_OPERATORS: frozenset[str] = frozenset(
    {
        "EQ",
        "NEQ",
        "IN",
        "NOT_IN",
        "GT",
        "GTE",
        "GE",
        "LT",
        "LTE",
        "GT_FACT",
        "LT_FACT",
        "BETWEEN",
        "EXISTS",
    }
)
JYOTISH_OPERATORS: frozenset[str] = frozenset(
    {
        "HOUSE",
        "HOUSE_FROM",
        "SIGN",
        "SIGN_CATEGORY",
        "HOUSE_CATEGORY",
        "OWNS_HOUSE",
        "LORD_OF",
        "OCCUPIES",
        "CONJUNCT",
        "ASPECTS",
        "ASPECTED_BY",
        "BENEFIC_INFLUENCE",
        "MALEFIC_INFLUENCE",
        "EXCHANGE",
        "DISPOSITOR",
        "NATURAL_RELATIONSHIP",
        "TEMPORARY_RELATIONSHIP",
        "COMPOUND_RELATIONSHIP",
        "FUNCTIONAL_NATURE",
        "YOGAKARAKA",
        "MARAKA",
        "DIGNITY",
        "COMBUST",
        "RETROGRADE",
        "PLANETARY_WAR",
        "VARGA_SIGN",
        "VARGA_HOUSE",
        "VARGOTTAMA",
        "SHADBALA",
        "BHAVABALA",
        "VIMSHOPAKA_BALA",
        "AVASTHA",
        "HAS_YOGA",
        "HAS_CANCELLATION",
        "ASHTAKAVARGA",
        "DASHA_ACTIVE",
        "DASHA_RELATIONSHIP",
        "PERIOD_SUBDIVISION",
        "TRANSIT_POSITION",
        "TRANSIT_ASPECT",
    }
)
DYNAMIC_REFS: frozenset[str] = frozenset(
    {
        "LAGNA",
        "MOON",
        "SUN",
        "MD_LORD",
        "AD_LORD",
        "PD_LORD",
        "SUKSHMA_LORD",
        "PRANA_LORD",
        *[f"LORD_{i:02d}" for i in range(1, 13)],
        "KARAKA",
        "REFERENCE_PLANET",
        "DISPOSITOR",
    }
)
HOUSE_CATEGORIES: dict[str, frozenset[int]] = {
    "KENDRA": frozenset({1, 4, 7, 10}),
    "NON_KENDRA": frozenset({2, 3, 5, 6, 8, 9, 11, 12}),
    "TRIKONA": frozenset({1, 5, 9}),
    "KENDRA_OR_TRIKONA": frozenset({1, 4, 5, 7, 9, 10}),
    "DUSTHANA": frozenset({6, 8, 12}),
    "UPACHAYA": frozenset({3, 6, 10, 11}),
    "MARAKA": frozenset({2, 7}),
    "PANAPHARA": frozenset({2, 5, 8, 11}),
    "APOKLIMA": frozenset({3, 6, 9, 12}),
    "TRISHADAYA": frozenset({3, 6, 11}),
}
SIGN_CATEGORIES: dict[str, frozenset[int]] = {
    "MOVABLE": frozenset({1, 4, 7, 10}),
    "FIXED": frozenset({2, 5, 8, 11}),
    "DUAL": frozenset({3, 6, 9, 12}),
    "FIRE": frozenset({1, 5, 9}),
    "EARTH": frozenset({2, 6, 10}),
    "AIR": frozenset({3, 7, 11}),
    "WATER": frozenset({4, 8, 12}),
}


def combine_all(statuses: list[EvalStatus]) -> EvalStatus:
    if not statuses:
        return "INVALID"
    if any(s == "INVALID" for s in statuses):
        return "INVALID"
    if any(s == "NO_MATCH" for s in statuses):
        return "NO_MATCH"
    if all(s == "MATCH" for s in statuses):
        return "MATCH"
    if any(s == "UNSUPPORTED" for s in statuses):
        return "UNSUPPORTED"
    return "UNKNOWN"


def combine_any(statuses: list[EvalStatus]) -> EvalStatus:
    if not statuses:
        return "INVALID"
    if any(s == "MATCH" for s in statuses):
        return "MATCH"
    if any(s == "INVALID" for s in statuses):
        return "INVALID"
    if all(s == "NO_MATCH" for s in statuses):
        return "NO_MATCH"
    if any(s == "UNSUPPORTED" for s in statuses):
        return "UNSUPPORTED"
    return "UNKNOWN"


def combine_not(status: EvalStatus) -> EvalStatus:
    if status == "MATCH":
        return "NO_MATCH"
    if status == "NO_MATCH":
        return "MATCH"
    return status


def _eval_comparison(op: str, actual: Any, expected: Any) -> EvalStatus:
    if op == "EXISTS":
        return "MATCH" if (actual is not None) == bool(expected) else "NO_MATCH"
    if actual is None:
        return "UNKNOWN"
    try:
        if op == "EQ":
            if isinstance(actual, (list, tuple, set, frozenset)) and not isinstance(
                expected, (list, tuple, set, frozenset)
            ):
                return "MATCH" if expected in actual else "NO_MATCH"
            return "MATCH" if actual == expected else "NO_MATCH"
        if op == "NEQ":
            if isinstance(actual, (list, tuple, set, frozenset)) and not isinstance(
                expected, (list, tuple, set, frozenset)
            ):
                return "MATCH" if expected not in actual else "NO_MATCH"
            return "MATCH" if actual != expected else "NO_MATCH"
        if op == "IN":
            if isinstance(actual, (list, tuple, set, frozenset)) and isinstance(
                expected, (list, tuple, set, frozenset)
            ):
                return "MATCH" if any(item in expected for item in actual) else "NO_MATCH"
            return "MATCH" if actual in expected else "NO_MATCH"
        if op == "NOT_IN":
            if isinstance(actual, (list, tuple, set, frozenset)) and isinstance(
                expected, (list, tuple, set, frozenset)
            ):
                return "MATCH" if not any(item in expected for item in actual) else "NO_MATCH"
            return "MATCH" if actual not in expected else "NO_MATCH"
        if op == "GT":
            return "MATCH" if actual > expected else "NO_MATCH"
        if op in ("GTE", "GE"):
            return "MATCH" if actual >= expected else "NO_MATCH"
        if op == "LT":
            return "MATCH" if actual < expected else "NO_MATCH"
        if op == "LTE":
            return "MATCH" if actual <= expected else "NO_MATCH"
        if op == "GT_FACT":
            return "MATCH" if actual > expected else "NO_MATCH"
        if op == "LT_FACT":
            return "MATCH" if actual < expected else "NO_MATCH"
        if op == "BETWEEN":
            lo, hi = expected
            return "MATCH" if lo <= actual <= hi else "NO_MATCH"
    except TypeError:
        return "INVALID"
    return "UNSUPPORTED"


@dataclass(frozen=True)
class EvalResult:
    status: EvalStatus
    operator: str
    fact: str | None = None
    actual: Any = None
    expected: Any = None
    explanation: str = ""


def missing_targets(node: dict[str, Any], facts: dict[str, Any]) -> set[str]:
    """A transit hit list alone cannot disprove an uncomputed target."""
    key = node.get("fact") or node.get("key")
    coverage = facts.get("_target_coverage", {})
    if key not in coverage:
        return set()
    expected = node.get("value")
    labels = expected if isinstance(expected, list) else [expected]
    return {label for label in labels if isinstance(label, str) and label not in coverage[key]}


def eval_condition_tree(node: dict[str, Any], facts: dict[str, Any]) -> EvalResult:
    """Evaluate a canonical nested condition tree using exact three-valued logic."""
    if not isinstance(node, dict) or not node:
        return EvalResult(status="INVALID", operator="EMPTY", explanation="Empty condition node")
    if "all" in node:
        items = node["all"]
        if not isinstance(items, list):
            return EvalResult(status="INVALID", operator="ALL")
        subs = [eval_condition_tree(c, facts) for c in items]
        return EvalResult(status=combine_all([s.status for s in subs]), operator="ALL")
    if "any" in node:
        items = node["any"]
        if not isinstance(items, list):
            return EvalResult(status="INVALID", operator="ANY")
        subs = [eval_condition_tree(c, facts) for c in items]
        return EvalResult(status=combine_any([s.status for s in subs]), operator="ANY")
    if "not" in node:
        sub = eval_condition_tree(node["not"], facts)
        return EvalResult(status=combine_not(sub.status), operator="NOT")

    op = str(node.get("operator") or node.get("op") or "EQ").upper()
    fact_key = node.get("fact") or node.get("key")
    expected = node.get("value")
    value_fact = node.get("value_fact")
    if expected is None and isinstance(value_fact, str):
        other = facts.get(value_fact)
        actual = facts.get(str(fact_key)) if fact_key else None
        if actual is None or other is None:
            return EvalResult(
                status="UNKNOWN", operator=op, fact=str(fact_key or ""), expected=value_fact
            )
        expected = other
    if op == "UNSUPPORTED_LEGACY" or op not in (COMPARISON_OPERATORS | JYOTISH_OPERATORS):
        return EvalResult(
            status="UNSUPPORTED", operator=op, fact=str(fact_key or ""), expected=expected
        )
    if not fact_key:
        return EvalResult(status="INVALID", operator=op, explanation="Missing fact key")
    actual = facts.get(str(fact_key))
    if op in ("EQ", "NEQ", "IN", "NOT_IN") and missing_targets(node, facts):
        labels = expected if isinstance(expected, list) else [expected]
        hits = actual if isinstance(actual, list) else [actual]
        # An observed hit settles existential membership even with partial coverage.
        if not any(label in hits for label in labels):
            return EvalResult(
                status="UNKNOWN", operator=op, fact=str(fact_key), actual=actual, expected=expected
            )
    if op == "HOUSE_CATEGORY":
        cat = HOUSE_CATEGORIES.get(str(expected).upper())
        if actual is None:
            return EvalResult(status="UNKNOWN", operator=op, fact=str(fact_key), expected=expected)
        if cat is None:
            return EvalResult(status="INVALID", operator=op, fact=str(fact_key), expected=expected)
        matched = (
            any(x in cat for x in actual)
            if isinstance(actual, (list, tuple, set, frozenset))
            else actual in cat
        )
        return EvalResult(
            status="MATCH" if matched else "NO_MATCH",
            operator=op,
            fact=str(fact_key),
            actual=actual,
            expected=expected,
        )
    if op == "SIGN_CATEGORY":
        cat = SIGN_CATEGORIES.get(str(expected).upper())
        if actual is None:
            return EvalResult(status="UNKNOWN", operator=op, fact=str(fact_key), expected=expected)
        if cat is None:
            return EvalResult(status="INVALID", operator=op, fact=str(fact_key), expected=expected)
        matched = (
            any(x in cat for x in actual)
            if isinstance(actual, (list, tuple, set, frozenset))
            else actual in cat
        )
        return EvalResult(
            status="MATCH" if matched else "NO_MATCH",
            operator=op,
            fact=str(fact_key),
            actual=actual,
            expected=expected,
        )
    if op in ("GT_FACT", "LT_FACT") and isinstance(expected, str):
        other = facts.get(expected)
        if actual is None or other is None:
            return EvalResult(status="UNKNOWN", operator=op, fact=str(fact_key), expected=expected)
        return EvalResult(
            status=_eval_comparison(op, actual, other),
            operator=op,
            fact=str(fact_key),
            actual=actual,
            expected=other,
        )
    if op in COMPARISON_OPERATORS:
        return EvalResult(
            status=_eval_comparison(op, actual, expected),
            operator=op,
            fact=str(fact_key),
            actual=actual,
            expected=expected,
        )
    if actual is None:
        return EvalResult(status="UNKNOWN", operator=op, fact=str(fact_key), expected=expected)
    if op in ("HOUSE", "HOUSE_FROM", "SIGN", "VARGA_SIGN", "VARGA_HOUSE") and isinstance(
        expected, (list, tuple, set, frozenset)
    ):
        return EvalResult(
            status="MATCH" if actual in expected else "NO_MATCH",
            operator=op,
            fact=str(fact_key),
            actual=actual,
            expected=expected,
        )
    return EvalResult(
        status="MATCH" if actual == expected else "NO_MATCH",
        operator=op,
        fact=str(fact_key),
        actual=actual,
        expected=expected,
    )


def topological_order(
    nodes: list[str], edges: list[tuple[str, str]]
) -> tuple[list[str], list[str]]:
    """Return (ordered_nodes, cycle_nodes) using Kahn's algorithm."""
    adj: dict[str, list[str]] = {n: [] for n in nodes}
    indeg: dict[str, int] = {n: 0 for n in nodes}
    for u, v in edges:
        if u in adj and v in indeg:
            adj[u].append(v)
            indeg[v] += 1
    q = deque(sorted(n for n, d in indeg.items() if d == 0))
    order: list[str] = []
    while q:
        cur = q.popleft()
        order.append(cur)
        for nxt in sorted(adj[cur]):
            indeg[nxt] -= 1
            if indeg[nxt] == 0:
                q.append(nxt)
    cycles = sorted(n for n in nodes if n not in order)
    return order, cycles
