"""Aggregate import registering all 8 schema model modules on Base.metadata."""

from parashar.persistence.models import (
    astrology,
    evaluation,
    governance,
    knowledge,
    prediction,
    reference,
    sources,
    validation,
)

__all__ = [
    "astrology",
    "evaluation",
    "governance",
    "knowledge",
    "prediction",
    "reference",
    "sources",
    "validation",
]
