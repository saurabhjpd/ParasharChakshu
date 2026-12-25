"""V29-V35 canonical versioned JSON rule schema and strict validator (no eval)."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

SCHEMA_VERSION = "1.0"

SOURCE_DISPOSITIONS: tuple[str, ...] = (
    "PREDICTIVE_RULE",
    "CALCULATION_RULE",
    "CONDITION_DEFINITION",
    "PLANETARY_SIGNIFICATION",
    "HOUSE_SIGNIFICATION",
    "YOGA_DEFINITION",
    "DASHA_TIMING_RULE",
    "CANCELLATION_RULE",
    "EXCEPTION_RULE",
    "REFERENCE_ONLY",
    "COMMENTARY",
    "REMEDY",
    "SENSITIVE_CONTENT",
    "NON_PREDICTIVE",
    "DUPLICATE",
    "OCR_UNRESOLVED",
    "SOURCE_AMBIGUOUS",
    "CALCULATION_UNAVAILABLE",
)

EVALUATION_STATES: tuple[str, ...] = (
    "MATCH",
    "NO_MATCH",
    "UNKNOWN",
    "PARTIAL",
    "NOT_APPLICABLE",
    "UNSUPPORTED",
    "INVALID",
    "REFERENCE_ONLY",
)

CONFLICT_TYPES: tuple[str, ...] = (
    "SAME_DIRECTION_CONFIRMATION",
    "DIRECT_CONTRADICTION",
    "ASCENDANT_SPECIFIC_QUALIFICATION",
    "CONDITIONAL_MITIGATION",
    "EXPLICIT_CANCELLATION",
    "DIFFERENT_DOMAIN_COEXISTENCE",
    "DIFFERENT_TIMING_COEXISTENCE",
    "DIFFERENT_REFERENCE_FRAME",
    "DUPLICATE_INTERPRETATION",
    "DEPENDENT_SOURCE_REPETITION",
    "UNRESOLVED_CONFLICT",
)

PERIOD_SOURCE_TYPES: tuple[str, ...] = (
    "DIRECT_MD",
    "DIRECT_MD_AD",
    "DIRECT_AD_PD",
    "DIRECT_MD_AD_PD",
    "GENERAL_DASHA_PRINCIPLE",
    "COMPOSED_PATHWAY",
    "NATAL_RULE",
    "YOGA_DEFINITION",
    "SIGNIFICATION",
    "ASCENDANT_RULE",
    "BHAVA_RULE",
)

ALLOWED_DIRECTIONS: tuple[str, ...] = ("SUPPORT", "CAUTION", "MIXED", "NEUTRAL")
ALLOWED_LOGICAL_OPS: tuple[str, ...] = ("ALL", "ANY", "NOT", "AT_LEAST", "AT_MOST", "COUNT")
ALLOWED_LEAF_OPS: tuple[str, ...] = (
    "EQ",
    "NEQ",
    "IN",
    "NOT_IN",
    "GT",
    "GTE",
    "LT",
    "LTE",
    "BETWEEN",
    "EXISTS",
)


@dataclass(frozen=True)
class SourceRef:
    book_id: str
    edition_id: str
    chapter: int | str | None
    verse_start: int | str | None
    verse_end: int | str | None
    pdf_pages: tuple[int, ...]
    printed_pages: tuple[int, ...] = ()
    source_sha256: str = ""
    source_type: str = "NATAL_RULE"
    passage_id: str = ""


@dataclass(frozen=True)
class PeriodSpec:
    md: str | None = None
    ad: str | None = None
    pd: str | None = None
    phase: str | None = None


@dataclass(frozen=True)
class AtomicOutcome:
    outcome_id: str
    domain: str
    event_keys: tuple[str, ...]
    direction: str
    hi: str
    en: str
    is_signification_only: bool = False
    sensitive: bool = False


@dataclass(frozen=True)
class ClassicalRule:
    rule_id: str
    source: SourceRef
    period: PeriodSpec
    conditions: dict[str, Any] | None
    outcomes: tuple[AtomicOutcome, ...]
    exceptions: tuple[dict[str, Any], ...] = ()
    cancellations: tuple[dict[str, Any], ...] = ()
    qualifies: tuple[str, ...] = ()
    ambiguities: tuple[str, ...] = ()
    timing: dict[str, Any] | None = None
    schema_version: str = SCHEMA_VERSION
    expert_review_status: str = "NOT_REVIEWED"
    source_review_status: str = "PENDING"
    engineering_status: str = "STAGING"
    production_enabled: bool = False
    scoring_eligibility: bool = False
    affects_score: bool = False
    version: str = "1.0"
    raw_meta: dict[str, Any] = field(default_factory=dict)


def validate_condition_node(node: Any, path: str = "conditions") -> list[str]:
    """Validate a condition tree recursively without executing or eval()-ing code."""
    errors: list[str] = []
    if node is None:
        return errors
    if not isinstance(node, dict):
        return [f"{path}: condition node must be a dict"]
    if "operator" not in node:
        return [f"{path}: missing 'operator'"]
    op = str(node["operator"]).upper()
    if op in ALLOWED_LOGICAL_OPS:
        children = node.get("children")
        if op == "NOT":
            child = node.get("child")
            if child is not None:
                errors.extend(validate_condition_node(child, f"{path}.NOT"))
            elif isinstance(children, list) and len(children) == 1:
                errors.extend(validate_condition_node(children[0], f"{path}.NOT"))
            else:
                errors.append(f"{path}: NOT requires 'child' or single-element 'children'")
        else:
            if not isinstance(children, list) or not children:
                errors.append(f"{path}: {op} requires non-empty list 'children'")
            else:
                for i, ch in enumerate(children):
                    errors.extend(validate_condition_node(ch, f"{path}.children[{i}]"))
        if op in ("AT_LEAST", "AT_MOST", "COUNT") and not isinstance(node.get("threshold"), int):
            errors.append(f"{path}: {op} requires integer 'threshold'")
        return errors
    if op in ALLOWED_LEAF_OPS:
        if not node.get("attribute") and not node.get("predicate"):
            errors.append(f"{path}: leaf condition requires 'attribute' or 'predicate'")
        if op == "BETWEEN":
            val = node.get("value")
            if not isinstance(val, (list, tuple)) or len(val) != 2:
                errors.append(f"{path}: BETWEEN requires a 2-element list 'value'")
        return errors
    errors.append(f"{path}: unknown operator '{op}'")
    return errors


def validate_rule_dict(raw: dict[str, Any]) -> list[str]:
    """Fail-closed validation of a canonical V29-V35 JSON rule dictionary."""
    errors: list[str] = []
    if not isinstance(raw, dict):
        return ["rule must be a dict"]
    for req in ("schema_version", "rule_id", "source", "outcomes"):
        if req not in raw:
            errors.append(f"missing required field '{req}'")
    rid = str(raw.get("rule_id") or "").strip()
    if not rid:
        errors.append("rule_id must be non-empty")
    src = raw.get("source")
    if not isinstance(src, dict):
        errors.append("source must be a dict")
    else:
        for sreq in ("book_id", "edition_id", "pdf_pages"):
            if sreq not in src:
                errors.append(f"source missing required field '{sreq}'")
        if src.get("source_type") and src["source_type"] not in PERIOD_SOURCE_TYPES:
            errors.append(f"invalid source_type '{src['source_type']}'")
    errors.extend(validate_condition_node(raw.get("conditions")))
    for i, exc in enumerate(raw.get("exceptions") or ()):
        errors.extend(validate_condition_node(exc, f"exceptions[{i}]"))
    for i, can in enumerate(raw.get("cancellations") or ()):
        errors.extend(validate_condition_node(can, f"cancellations[{i}]"))
    outcomes = raw.get("outcomes")
    if not isinstance(outcomes, list) or not outcomes:
        errors.append("outcomes must be a non-empty list")
    else:
        seen_oid: set[str] = set()
        for i, out in enumerate(outcomes):
            if not isinstance(out, dict):
                errors.append(f"outcomes[{i}] must be a dict")
                continue
            oid = str(out.get("outcome_id") or "")
            if not oid:
                errors.append(f"outcomes[{i}] missing outcome_id")
            elif oid in seen_oid:
                errors.append(f"duplicate outcome_id '{oid}'")
            seen_oid.add(oid)
            if out.get("direction") not in ALLOWED_DIRECTIONS:
                errors.append(f"outcomes[{i}] invalid direction '{out.get('direction')}'")
            if not str(out.get("hi") or "").strip() or not str(out.get("en") or "").strip():
                errors.append(f"outcomes[{i}] must have non-empty 'hi' and 'en'")
            if out.get("is_signification_only") and out.get("event_keys"):
                errors.append(f"outcomes[{i}] signification-only cannot bind event_keys")
    if raw.get("expert_review_status") in ("APPROVED", "SME_APPROVED") and not raw.get("reviewer_provenance"):
        errors.append("cannot claim expert approval without reviewer_provenance")
    if raw.get("scoring_eligibility") is True and raw.get("expert_review_status") not in ("APPROVED", "SME_APPROVED"):
        errors.append("scoring_eligibility cannot be True without verified expert approval")
    return errors
