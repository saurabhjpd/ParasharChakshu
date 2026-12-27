from datetime import UTC, datetime
from types import SimpleNamespace

from parashar.astrocore.strength import GRAHAS_7
from parashar.decision_intelligence.v67_transit import transit_evidence, transit_positions


def test_vedha_and_bindus():
    chart = SimpleNamespace(lagna={"sign": 1}, planets=[{"id": p, "sign": 1} for p in GRAHAS_7])
    transits = dict.fromkeys(GRAHAS_7, 0.0)
    transits["JU"] = 120.0

    def read():
        return transit_evidence(chart, {}, "FIRST_LIVE_CHILD", transits)

    assert len(read()["support"]) == 1
    transits["SA"] = 90.0
    assert not read()["support"] and "VEDHA_SA" in read()["caution"][0]
    chart.planets.pop()
    assert read()["ashtakavarga"]["unknown"]
    del transits["SA"]
    assert read()["unknown"] and not read()["support"]


def test_vector():
    eph = SimpleNamespace(longitudes=lambda times, cfg, ids: {k: [10.0, 20.0] for k in ids})
    assert [x["JU"] for x in transit_positions(eph, None, [datetime.now(UTC)] * 2)] == [10.0, 20.0]
