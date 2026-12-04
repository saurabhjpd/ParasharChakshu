"""AC-401, AC-403, AC-407."""

import random
from datetime import UTC, datetime
from fractions import Fraction

from parashar.astrocore.dasha import (
    YEAR_DAYS_360,
    YEAR_DAYS_365_25,
    YEAR_DAYS_365_2425,
    build_dasha,
    running_at,
    to_datetime,
)


def test_ac401_balance():
    r = build_dasha(0.0)
    assert r.birth_lord == "KE" and r.balance_years == 7
    assert build_dasha(6 + 40 / 60 + 0.0).balance_years - Fraction(7, 2) < Fraction(1, 10**9)
    v = build_dasha(40 / 3)
    assert v.birth_lord == "VE" and v.balance_years > 19.999999999
    assert build_dasha(359 + 59 / 60 + 59 / 3600).birth_lord == "ME"


def test_ac403_sums_and_lengths():
    for yd in (YEAR_DAYS_365_25, YEAR_DAYS_365_2425, YEAR_DAYS_360):
        r = build_dasha(40 / 3, yd)  # Venus first, elapsed fraction 0
        maha = r.maha[0]
        assert maha.lords == ("VE",) and maha.length == 20 * yd * 86400
        assert sum((a.length for a in maha.children), Fraction(0)) == maha.length
        for a in maha.children:
            assert sum((p.length for p in a.children), Fraction(0)) == a.length
        assert sum((m.length for m in r.maha), Fraction(0)) == 120 * yd * 86400
    r = build_dasha(40 / 3)
    va = r.maha[0].children[0]
    assert va.lords == ("VE", "VE") and va.length == Fraction(10, 3) * Fraction(36525, 100) * 86400
    assert r.maha[0].children[1].length == 1 * Fraction(36525, 100) * 86400  # Venus-Sun is 1.0 yr


def test_ac407_continuity_and_boundary():
    rnd = random.Random(7)
    for _ in range(200):
        r = build_dasha(rnd.uniform(0, 360))
        for m in r.maha:
            ends = [a.end for a in m.children]
            starts = [a.start for a in m.children[1:]]
            assert ends[:-1] == starts
        boundary = r.maha[1].start
        assert running_at(r, boundary)[0] is r.maha[1]  # half-open: later period
    birth = datetime(2000, 1, 1, tzinfo=UTC)
    assert to_datetime(birth, Fraction(3, 2)) == birth.replace(second=1)
