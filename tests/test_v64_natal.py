from types import SimpleNamespace

from parashar.decision_intelligence.v64_natal import natal_evidence


def test_d1_d9_separate_and_deduplicate_lord():
    # Aries rising at zero. Venus owns H7 and is the karaka.
    chart = SimpleNamespace(lagna={"longitude": 0}, planets=[{"id": "VE", "longitude": 34}])
    result = natal_evidence(chart, {}, "FIRST_MARRIAGE", {"PH-12-07-R01"})
    assert result["support"] == ["D1:VE:KARAKA+L7:OWN"]
    assert result["caution"] == []
    assert result["varga"]["unknown"] == ["D9:STABILITY_UNCHECKED"]
    assert result["varga"]["support"] == []


def test_child_caution_and_missing_stability():
    chart = SimpleNamespace(lagna={"sign": 1}, planets=[{"id": "JU", "sign": 10}])
    result = natal_evidence(
        chart, {"varga_stability": {"d7": 0.5}}, "FIRST_LIVE_CHILD", {"PH-12-07-R01"}
    )
    assert result["caution"] == ["D1:JU:KARAKA:DEBILITATED", "PH-12-07-R01"]
    assert result["varga"]["unknown"] == ["D7:UNSTABLE_ASCENDANT"]
    assert "D1:SU:L5:SIGN" in result["unknown"]


def test_career_roles_distinct_and_d10():
    chart = SimpleNamespace(lagna={"longitude": 0}, planets=[{"id": "SA", "longitude": 18}])
    job = natal_evidence(chart, {}, "JOB_CHANGE", set())
    work = natal_evidence(chart, {}, "EMPLOYMENT", set())
    assert "D1:JU:L12:SIGN" in job["unknown"]
    assert "D1:ME:L6:SIGN" in work["unknown"]
    assert work["varga"]["support"] == ["D10:SA:KARAKA+L10:EXALTED"]
