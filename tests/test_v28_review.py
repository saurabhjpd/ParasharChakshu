from datetime import UTC, datetime, timedelta
from fractions import Fraction
from types import SimpleNamespace

import pytest

from parashar.astrocore.dasha import Period
from parashar.decision_intelligence.event_models import TWENTY_EVENTS
from parashar.decision_intelligence.historical_validation_v28 import compute_v28_research_metrics
from parashar.decision_intelligence.unified_experience_v27 import (
    _SECTION_EVENTS,
    _event_summary,
    build_daily_reading_v27,
)


def record(sid, actual=1, predicted=1, split="HOLDOUT"):
    return {"subject_id": sid, "split": split, "actual_label": actual, "predicted_label": predicted}


def test_no_subject_leakage_or_unknown_id():
    for rows in ([record("  A "), record("a", split="dev")], [record(" ")], [record(None)]):
        with pytest.raises(ValueError):
            compute_v28_research_metrics(rows)


def test_imbalanced_bootstrap_measures_balanced_accuracy():
    rows = [record(i) for i in range(8)] + [record(8, 0), record(9, 0)]
    report = compute_v28_research_metrics(rows)
    assert report["balanced_accuracy"] == 0.5
    assert report["person_level_bootstrap_ci"] == [0.5, 0.5]
    assert report["brier_score"] is None
    assert compute_v28_research_metrics([record(1)])["balanced_accuracy"] is None
    assert compute_v28_research_metrics([record(1, predicted=None)])["status"] == "NOT_MEASURED"


def test_research_only_and_calibration():
    rows = [dict(record(i, i % 2, i % 2), predicted_probability=0.5) for i in range(100)]
    report = compute_v28_research_metrics(rows)
    assert report["brier_score"] == 0.25
    assert report["accuracy_80pct_claim_supported"] is False


def test_annual_keys_and_intra_month_activation():
    assert {k for keys in _SECTION_EVENTS.values() for k in keys} == {e[0] for e in TWENTY_EVENTS}
    months = [
        {"month": "2026-01", "event_predictions": {}},
        {
            "month": "2026-11",
            "interval_events": [
                {"promotion": {"state": "SUPPORTED_ACTIVE_PERIOD"}},
                {"promotion": {"state": "CAUTIONARY_ACTIVE_PERIOD"}},
            ],
        },
    ]
    hi, en = _event_summary(months, _SECTION_EVENTS["09"])
    assert "2026-01" not in hi and hi.count("2026-11") == 2
    assert "Support" in en and "Caution" in en


def test_daily_uses_exact_instant_not_end_of_month():
    birth = datetime(2026, 1, 1, tzinfo=UTC)
    end = Fraction(40 * 86400)
    boundary = Fraction(86400)
    periods = (
        Period(3, ("RA", "JU", "ME"), Fraction(0), boundary),
        Period(3, ("RA", "JU", "SA"), boundary, end),
    )
    ad = Period(2, ("RA", "JU"), Fraction(0), end, periods)
    md = Period(1, ("RA",), Fraction(0), end, (ad,))
    k = SimpleNamespace(birth_utc=birth, dasha=SimpleNamespace(maha=(md,)))
    for delta, expected in [(timedelta(days=1, microseconds=-1), "ME"), (timedelta(days=1), "SA")]:
        daily = build_daily_reading_v27(
            k, None, None, day_utc=birth + delta, latitude=0, longitude=0, zone="Asia/Kolkata"
        )
        assert daily["pd"] == expected
        assert daily["date_local"] == "2026-01-02"


def test_timing_respects_unavailable_and_conflict():
    from parashar.decision_intelligence.event_timing_v25 import classify_timing_state

    inputs = {
        "has_natal": True,
        "has_active_dasha": True,
        "has_transit": True,
        "conflicting": True,
        "birth_time_unstable": False,
        "missing_required": True,
    }
    assert classify_timing_state(**inputs) == "INSUFFICIENT_DATA"
    inputs["missing_required"] = False
    assert classify_timing_state(**inputs) == "CONFLICTING_TIMING"
