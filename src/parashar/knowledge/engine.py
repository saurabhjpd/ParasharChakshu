"""Rule evaluation with strict grounding (FR-606..FR-609).

Every emitted statement carries its rule ID and the fact values that triggered it.
No matching rule, or a required fact that is not STABLE, yields INSUFFICIENT_DATA.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any

from parashar.contracts.zodiac import NAKSHATRAS, PLANETS, SIGNS
from parashar.knowledge.schema import (
    LANGS,
    SLOT_RE,
    FactRegistry,
    Rule,
    RuleError,
    condition_keys,
)

STABLE = "STABLE"


@dataclass(frozen=True)
class Fact:
    value: Any
    status: str = STABLE  # STABLE | VARIABLE | SUPPRESSED (FR-206)


@dataclass(frozen=True)
class Statement:
    rule_id: str
    facts: dict[str, Any]
    text: dict[str, str]
    tier: str
    language_class: str
    flags: tuple[str, ...] = ()
    evidence_families: tuple[str, ...] = ()
    conflict_resolution: str = "RESOLVE"


@dataclass(frozen=True)
class AuditEntry:
    rule_id: str
    fired: bool
    reason: str  # FIRED | CONDITION_FALSE | TIME_UNCERTAIN | MISSING_FACT | CONFLICT_LOST
    facts: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class Evaluation:
    statements: tuple[Statement, ...]
    audit: tuple[AuditEntry, ...]
    status: str  # OK | INSUFFICIENT_DATA
    reason_codes: tuple[str, ...] = ()


def _test(cond: dict[str, Any], facts: dict[str, Fact]) -> bool:
    if "all" in cond:
        return all(_test(c, facts) for c in cond["all"])
    if "any" in cond:
        return any(_test(c, facts) for c in cond["any"])
    if "not" in cond:
        return not _test(cond["not"], facts)
    actual = facts[cond["key"]].value
    expected = cond["value"]
    op = cond["op"]
    if op == "eq":
        return bool(actual == expected)
    if op == "ne":
        return bool(actual != expected)
    if op == "in":
        return actual in expected
    if op == "contains":
        return isinstance(actual, (list, tuple, set, str)) and expected in actual
    if op == "gte":
        return bool(actual >= expected)
    return bool(actual <= expected)  # lte


def _format(value: Any, ftype: str, lang: str) -> str:
    idx = 0 if lang == "en" else 1
    if ftype == "sign":
        return SIGNS[int(value) - 1][idx]
    if ftype == "planet":
        return PLANETS[str(value)][idx]
    if ftype == "nakshatra":
        return NAKSHATRAS[int(value) - 1][idx]
    return str(value)


def render(rule: Rule, facts: dict[str, Fact], registry: FactRegistry) -> dict[str, str]:
    def fill(template: str, lang: str) -> str:
        def sub(m: re.Match[str]) -> str:
            key = m.group(1)
            return _format(facts[key].value, registry.type_of(key), lang)

        return SLOT_RE.sub(sub, template)

    return {lang: fill(rule.templates[lang], lang) for lang in LANGS}


def evaluate(
    rules: list[Rule],
    facts: dict[str, Fact],
    registry: FactRegistry,
    school_precedence: tuple[str, ...] = (),
    on_unresolved: str = "show_both",
) -> Evaluation:
    """Evaluate rules in ID order (deterministic). Both languages are rendered (FR-710)."""
    audit: list[AuditEntry] = []
    fired: list[Rule] = []
    reasons: set[str] = set()
    for rule in sorted(rules, key=lambda r: r.id):
        keys = condition_keys(rule.condition, registry) | set(rule.slots)
        missing = sorted(k for k in keys if k not in facts)
        if missing:
            audit.append(AuditEntry(rule.id, False, "MISSING_FACT"))
            continue
        unstable = sorted(k for k in keys if facts[k].status != STABLE)
        if unstable:
            audit.append(AuditEntry(rule.id, False, "TIME_UNCERTAIN"))
            reasons.add("TIME_UNCERTAIN")
            continue
        used = {k: facts[k].value for k in sorted(keys)}
        if _test(rule.condition, facts):
            fired.append(rule)
        else:
            audit.append(AuditEntry(rule.id, False, "CONDITION_FALSE", used))

    # Conflict resolution (FR-606): school precedence, then tier, then rule precedence.
    def rank(r: Rule) -> tuple[int, str, int]:
        school_rank = (
            school_precedence.index(r.school)
            if r.school in school_precedence
            else len(school_precedence)
        )
        return school_rank, r.tier, r.conflict_precedence

    kept: list[Rule] = []
    flags: dict[str, tuple[str, ...]] = {}
    groups: dict[str, list[Rule]] = {}
    for r in fired:
        if r.conflict_group:
            groups.setdefault(r.conflict_group, []).append(r)
        else:
            kept.append(r)
    for group_rules in groups.values():
        if all(r.conflict_resolution == "COEXIST" for r in group_rules):
            kept.extend(group_rules)
            continue
        best = min(rank(r) for r in group_rules)
        winners = [r for r in group_rules if rank(r) == best]
        for r in group_rules:
            if r not in winners:
                audit.append(AuditEntry(r.id, False, "CONFLICT_LOST"))
        if len(winners) == 1:
            kept.append(winners[0])
        elif on_unresolved == "show_both":
            for r in winners:
                kept.append(r)
                flags[r.id] = ("CONFLICT_UNRESOLVED",)
        else:  # suppress
            for r in winners:
                audit.append(AuditEntry(r.id, False, "CONFLICT_SUPPRESSED"))

    statements = []
    for rule in sorted(kept, key=lambda r: r.id):
        keys = condition_keys(rule.condition, registry) | set(rule.slots)
        used = {k: facts[k].value for k in sorted(keys)}
        statements.append(
            Statement(
                rule.id,
                used,
                render(rule, facts, registry),
                rule.tier,
                rule.language_class,
                flags.get(rule.id, ()),
                rule.evidence_families,
                rule.conflict_resolution,
            )
        )
        audit.append(AuditEntry(rule.id, True, "FIRED", used))

    if statements:
        return Evaluation(tuple(statements), tuple(audit), "OK")
    codes = tuple(sorted(reasons)) if reasons else ("NO_RULE",)
    return Evaluation((), tuple(audit), "INSUFFICIENT_DATA", codes)


__all__ = ["Evaluation", "Fact", "RuleError", "Statement", "evaluate", "render"]
