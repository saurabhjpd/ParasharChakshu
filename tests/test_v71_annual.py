from datetime import UTC, datetime, timedelta

from parashar.decision_intelligence.v71_annual import rolling


def interval(first, last, score, state):
    epoch = datetime(2026, 1, 1, tzinfo=UTC)
    return {
        "start": epoch + timedelta(days=first),
        "end": epoch + timedelta(days=last),
        "score": score,
        "state": state,
    }


def test_sustained_support_crosses_boundaries():
    result = rolling(
        [
            interval(0, 20, -0.4, "NO_SIGNAL"),
            interval(20, 28, 0.5, "SUPPORTED"),
            interval(28, 35, 1, "SUPPORTED"),
            interval(35, 60, 0.1, "NO_SIGNAL"),
        ]
    )
    assert result["state"] == "SUPPORTED"
    assert result["peak_support"]["supported_days"] == 15
    assert result["rank_score"] == round(12.5 / 30, 10)
    assert result["peak_evidence"]["start"] == datetime(2026, 1, 21, tzinfo=UTC)


def test_missing_spans_and_short_signal():
    before = interval(0, 14, 1, "SUPPORTED")
    after = interval(15, 31, 0, "NO_SIGNAL")
    assert rolling([before, after])["state"] == "ABSTAIN"
    assert rolling([before, interval(14, 15, 1, "UNKNOWN"), after])["rank_score"] is None
    assert rolling([before, interval(14, 15, 0, "NO_SIGNAL"), after])["state"] == "NO_SIGNAL"
    assert rolling([])["state"] == "ABSTAIN"
