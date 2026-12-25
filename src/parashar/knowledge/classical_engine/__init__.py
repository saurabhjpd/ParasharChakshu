"""Canonical classical Jyotish knowledge engine (V29-V35)."""

from parashar.knowledge.classical_engine.schema import (
    CONFLICT_TYPES,
    EVALUATION_STATES,
    SCHEMA_VERSION,
    SOURCE_DISPOSITIONS,
    AtomicOutcome,
    ClassicalRule,
    PeriodSpec,
    SourceRef,
    validate_rule_dict,
)

__all__ = [
    "CONFLICT_TYPES",
    "EVALUATION_STATES",
    "SCHEMA_VERSION",
    "SOURCE_DISPOSITIONS",
    "AtomicOutcome",
    "ClassicalRule",
    "PeriodSpec",
    "SourceRef",
    "validate_rule_dict",
]
