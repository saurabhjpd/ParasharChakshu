"""Verify V35: cross-book engine adapter, conflict resolver, and vocabulary bank."""

from __future__ import annotations

from parashar.knowledge.classical_engine.adapter import evaluate_classical_overlay
from parashar.knowledge.classical_engine.vocabulary import CLASSICAL_VOCAB_BANK


def main() -> int:
    assert len(CLASSICAL_VOCAB_BANK) >= 18
    out = evaluate_classical_overlay(lagna_sign=5, planets=[], feature_enabled=False)
    for k in (
        "classical_source_availability",
        "classical_passages",
        "classical_rule_evaluation",
        "classical_activated_outcomes",
        "classical_withheld_outcomes",
        "cross_book_evidence",
        "cross_book_conflicts",
        "classical_event_judgements",
        "classical_source_trace",
        "classical_review_status",
    ):
        assert k in out, f"missing key {k}"
    assert out["classical_review_status"]["affects_score"] is False
    print("V35 INTEGRATION PASS: all 10 adapter keys & 18 vocab entries verified")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
