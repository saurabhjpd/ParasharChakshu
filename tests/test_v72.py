from datetime import UTC, date, datetime

import pytest

from scripts.v72.validate import age_credit, day_coverage, source_check


def test_source_gate():
    r = {"year": 2001, "birth": 1975, "given": "2001"}
    note = {
        "date": "2001-06-15",
        "source_urls": ["https://example.org/source"],
        "note": "first",
        "status": "SOURCE_SUPPORTED_EXACT",
        "first_verified": True,
        "negative_year": 2000,
    }
    assert source_check(note, r) == "INFERRED_CONTROL"
    assert source_check(note, {**r, "given": "2001-07"}) == "DATE_CONFLICT"
    assert source_check({**note, "first_verified": False}, r) == "ORDER_UNVERIFIED"
    assert source_check({**note, "negative_year": 1999}, r) == "CONTROL_INELIGIBLE"
    assert source_check({**note, "status": "DATE_CONFLICT"}, r) == "DATE_CONFLICT"
    assert source_check({**note, "source_urls": []}, r) == "NO_CITATION"


def test_day_dst_and_missing():
    start = datetime(2024, 3, 10, 5, tzinfo=UTC).timestamp()
    stop = start + 23 * 3600
    mid = start + 11 * 3600
    spans = {
        "peak": [start, stop],
        "intervals": [
            (start, mid, "SUPPORTED", "NO_SIGNAL"),
            (mid, stop, "NO_SIGNAL", "SUPPORTED"),
        ],
    }
    assert day_coverage(date(2024, 3, 10), "America/New_York", spans) == pytest.approx(
        (11 / 23, 12 / 23, 1)
    )
    spans["intervals"].pop()
    with pytest.raises(ValueError, match="Incomplete"):
        day_coverage(date(2024, 3, 10), "America/New_York", spans)


def test_age_excludes_own_group():
    x = {"year": 2000, "birth": 1970, "group": "self"}
    y = {**x, "group": "other", "year": 1999}
    assert age_credit(x, [x, x, x, y]) == 0
