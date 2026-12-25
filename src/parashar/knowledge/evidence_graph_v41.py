"""V41 Multi-book evidence graph and conflict classification."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

ConflictType = Literal[
    "SAME_EVENT_CONFLICT",
    "SAME_DOMAIN_CONFLICT",
    "DIFFERENT_DOMAIN_COEXISTENCE",
    "SOURCE_DISAGREEMENT",
    "CONDITIONAL_MITIGATION",
    "TARGETED_CANCELLATION",
    "TIMING_DISAGREEMENT",
    "DUPLICATE_EVIDENCE",
    "INSUFFICIENT_EVIDENCE",
]


@dataclass(frozen=True)
class EvidenceItem:
    rule_id: str
    book_code: str
    polarity: str  # SUPPORT / CAUTION / NEUTRAL / MIXED
    domain: str
    event: str | None
    payload_sha256: str = ""
    is_cancelled: bool = False


@dataclass(frozen=True)
class ClassifiedConflict:
    conflict_type: ConflictType
    rule_a: str
    rule_b: str
    domain: str
    event: str | None
    note: str


def classify_evidence_conflicts(items: list[EvidenceItem]) -> list[ClassifiedConflict]:
    """Preserve all supporting & opposing evidence; classify conflicts deterministically."""
    conflicts: list[ClassifiedConflict] = []
    seen_sha: dict[str, str] = {}
    for it in items:
        if it.payload_sha256:
            if it.payload_sha256 in seen_sha:
                conflicts.append(
                    ClassifiedConflict(
                        conflict_type="DUPLICATE_EVIDENCE",
                        rule_a=seen_sha[it.payload_sha256],
                        rule_b=it.rule_id,
                        domain=it.domain,
                        event=it.event,
                        note="Identical payload SHA-256; do not double-count.",
                    )
                )
            else:
                seen_sha[it.payload_sha256] = it.rule_id

    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            a, b = items[i], items[j]
            if a.polarity == "NEUTRAL" or b.polarity == "NEUTRAL":
                continue
            opposite = {a.polarity, b.polarity} == {"SUPPORT", "CAUTION"}
            if not opposite:
                continue
            if a.is_cancelled or b.is_cancelled:
                conflicts.append(ClassifiedConflict("TARGETED_CANCELLATION", a.rule_id, b.rule_id, a.domain, a.event, "Targeted cancellation applies."))
            elif a.event and a.event == b.event:
                ctype: ConflictType = "SOURCE_DISAGREEMENT" if a.book_code != b.book_code else "SAME_EVENT_CONFLICT"
                conflicts.append(ClassifiedConflict(ctype, a.rule_id, b.rule_id, a.domain, a.event, "Preserved both support and caution."))
            elif a.domain == b.domain:
                conflicts.append(ClassifiedConflict("SAME_DOMAIN_CONFLICT", a.rule_id, b.rule_id, a.domain, a.event, "Coexisting opposite signals within domain."))
            else:
                conflicts.append(ClassifiedConflict("DIFFERENT_DOMAIN_COEXISTENCE", a.rule_id, b.rule_id, f"{a.domain}/{b.domain}", None, "Different domains coexist without cancelling each other."))
    return conflicts
