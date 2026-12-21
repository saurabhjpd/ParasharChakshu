"""Regression tests for Phase 1 temporal correctness (ARCHITECTURE_AUDIT_2026-12-21)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta, timezone

from parashar.astrocore.dasha import build_yogini_dasha
from parashar.astrocore.jaimini import chara_dasha


def test_yogini_dasha_multi_cycle_contiguous_and_rolls_past_36_years() -> None:
    birth = datetime(1961, 8, 4, 5, 24, tzinfo=UTC)
    moon_lon = 50.0  # Rohini
    periods = build_yogini_dasha(moon_lon, birth, cycles=4)
    assert len(periods) == 32
    assert periods[0]["cycle"] == 1
    assert periods[8]["cycle"] == 2
    assert periods[24]["cycle"] == 4

    # Contiguous start/end across cycle boundaries
    for i in range(len(periods) - 1):
        assert periods[i]["end"] == periods[i + 1]["start"]

    # First cycle is 36 years minus elapsed balance; 4 cycles span > 108 years
    span_years = (datetime.fromisoformat(str(periods[-1]["end"])) - birth).total_seconds() / (
        365.25 * 86400
    )
    assert span_years > 108.0

    # Target at age 47 (Obama inauguration 2009-01-20) must land in cycle 2, not cycle 1 period 0
    target = datetime(2009, 1, 20, 17, 0, tzinfo=UTC)
    active = next(
        (
            p
            for p in periods
            if datetime.fromisoformat(str(p["start"]))
            <= target
            < datetime.fromisoformat(str(p["end"]))
        ),
        None,
    )
    assert active is not None
    assert active["cycle"] == 2


def test_yogini_dasha_default_single_cycle_backward_compatible() -> None:
    birth = datetime(1985, 7, 4, 3, 40, tzinfo=UTC)
    periods = build_yogini_dasha(279.811, birth)
    assert len(periods) == 8
    assert all(p["cycle"] == 1 for p in periods)


def test_chara_dasha_two_cycles_no_silent_fallback() -> None:
    birth = datetime(1961, 8, 4, 5, 24, tzinfo=UTC)
    psigns = {
        "SU": 4,
        "MO": 2,
        "MA": 5,
        "ME": 4,
        "JU": 10,
        "VE": 3,
        "SA": 10,
        "RA": 5,
        "KE": 11,
    }
    periods = chara_dasha(psigns, 10, birth, cycles=2)
    assert len(periods) == 24
    # A far-future date beyond both cycles must NOT match any period
    far_future = birth + timedelta(days=int(365.25 * 250))
    active = next(
        (
            c
            for c in periods
            if datetime.fromisoformat(str(c["start"]))
            <= far_future
            < datetime.fromisoformat(str(c["end"]))
        ),
        None,
    )
    assert active is None


def test_aware_non_utc_offset_normalizes_year_boundary() -> None:
    # 2026-12-31 23:30 UTC == 2027-01-01 05:00 IST
    ist = timezone(timedelta(hours=5, minutes=30))
    dt_ist = datetime(2027, 1, 1, 5, 0, tzinfo=ist)
    dt_utc = dt_ist.astimezone(UTC)
    assert dt_utc.year == 2026
    assert dt_utc.month == 12
    assert dt_utc.day == 31
