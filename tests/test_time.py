"""AC-108, AC-110, AC-113, AC-105 (offset parts)."""

from datetime import datetime

import pytest

from parashar.timeephem.timeconv import (
    AmbiguousLocalTime,
    NonexistentLocalTime,
    OutOfRange,
    format_jd,
    julian_day_ut,
    resolve_lmt,
    resolve_manual,
    resolve_tzdb,
)


def test_ac108_nonexistent():
    with pytest.raises(NonexistentLocalTime) as e:
        resolve_tzdb(datetime(2021, 3, 14, 2, 30), "America/New_York")
    assert e.value.code == "TIME_NONEXISTENT"


def test_ac108_ambiguous_requires_choice():
    local = datetime(2021, 11, 7, 1, 30)
    with pytest.raises(AmbiguousLocalTime) as e:
        resolve_tzdb(local, "America/New_York")
    assert e.value.first.hour == 5 and e.value.second.hour == 6
    assert resolve_tzdb(local, "America/New_York", "first").utc.hour == 5
    assert resolve_tzdb(local, "America/New_York", "second").utc.hour == 6


def test_ac105_kolkata_offsets():
    assert resolve_tzdb(datetime(1960, 6, 1, 12), "Asia/Kolkata").offset_seconds == 19800
    # War time per pinned tzdb (verify against zdump in CI image).
    assert resolve_tzdb(datetime(1943, 6, 1, 12), "Asia/Kolkata").offset_seconds == 23400


def test_range_guard():
    with pytest.raises(OutOfRange):
        resolve_tzdb(datetime(1799, 12, 31), "Asia/Kolkata")


def test_ac110_manual_and_lmt():
    r = resolve_manual(datetime(1943, 6, 1, 12), 19800)
    assert r.utc.hour == 6 and r.utc.minute == 30 and r.source == "manual"
    lmt = resolve_lmt(datetime(1950, 1, 1, 12), 86.1844)
    assert abs(float(lmt.offset_seconds) - 86.1844 / 15 * 3600) < 1e-6


def test_ac113_jd():
    from datetime import UTC

    jd = julian_day_ut(datetime(2000, 1, 1, 12, tzinfo=UTC))
    assert format_jd(jd) == "2451545.0000000000"
