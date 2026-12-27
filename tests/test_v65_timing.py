import itertools
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace

from parashar.astrocore.annual_timing import offset
from parashar.astrocore.dasha import build_dasha, running_at, sookshma_periods
from parashar.decision_intelligence.v65_timing import period_evidence, period_windows


def test_local_year():
    c = SimpleNamespace(birth_utc=datetime(1985, 7, 4, 3, 40, tzinfo=UTC), dasha=build_dasha(4.001))
    rows = period_windows(c, 2026, "Asia/Kolkata")
    assert rows[0]["start"] == datetime(2025, 12, 31, 18, 30, tzinfo=UTC)
    assert rows[-1]["end"] == datetime(2026, 12, 31, 18, 30, tzinfo=UTC)
    assert all(a["end"] == b["start"] for a, b in itertools.pairwise(rows))
    for w in rows:
        for t in (w["start"], w["end"] - timedelta(microseconds=1)):
            x = offset(t, c.birth_utc)
            pd = running_at(c.dasha, x)[-1]
            sd = next(s for s in sookshma_periods(pd) if s.start <= x < s.end)
            assert sd.lords == tuple(w[k] for k in ("md", "ad", "pd", "sd"))
    assert period_windows(c, 1985, "Asia/Kolkata")[0]["start"] == c.birth_utc
    assert not period_windows(c, 1984, "Asia/Kolkata")


def test_event_links():
    c = SimpleNamespace(
        lagna={"sign": 1},
        planets=[{"id": "VE", "sign": 7, "combust": True}, {"id": "RA", "sign": 3}],
    )
    w = {"md": "VE", "ad": "RA", "pd": "JU", "sd": "SU"}
    result = period_evidence(c, w, "FIRST_MARRIAGE")
    assert result == {
        "support": ["MD:VE:L2+L7+H7"],
        "caution": ["MD:VE:COMBUST"],
        "unknown": ["PD:JU:D1", "SD:SU:D1"],
    }
    assert period_evidence(c, w, "JOB_CHANGE")["support"] == ["AD:RA:H3"]
