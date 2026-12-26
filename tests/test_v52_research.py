import pytest
from fastapi.testclient import TestClient

from parashar.api.app import create_app
from parashar.knowledge.v45_chart_facts import (
    _evaluate,
    evaluate_release_from_postgres,
    extract_chart_facts,
)


@pytest.mark.parametrize(
    "planet,sign,degree,key",
    [
        ("JU", 10, 5, "is_deep_debilitated"),
        ("VE", 6, 27, "is_deep_debilitated"),
        ("SU", 1, 10, "is_deep_exalted"),
        ("MO", 2, 3, "is_deep_exalted"),
    ],
)
def test_exact_degree(planet, sign, degree, key):
    for diff in (-1, 0, 1):
        facts = extract_chart_facts(1, {planet: sign}, planet_degrees={planet: degree + diff})
        assert facts[planet + "." + key] is (diff == 0)
        assert facts[planet + ".dignity"] == key.removeprefix("is_deep_").upper()
    assert extract_chart_facts(1, {planet: sign}).get(planet + "." + key) is None


def test_exceptions():
    t = {"fact": "JU.sign", "op": "EQ", "value": "CAPRICORN"}
    e = {"fact": "JU.combust", "op": "EQ", "value": True}
    for value, expected in ((True, "NO_MATCH"), (False, "MATCH"), (None, "UNKNOWN")):
        assert _evaluate(t, [e], {"JU.sign": 10, "JU.combust": value})[0] == expected
    assert _evaluate(t, ["not encoded"], {"JU.sign": 10})[0] == "UNKNOWN"
    assert _evaluate(t, [e], {"JU.sign": 9})[0] == "NO_MATCH"


def test_release_isolation():
    for name in ("v36.0.0", "missing_release"):
        with pytest.raises(ValueError):
            evaluate_release_from_postgres(name, {})


def test_research_is_additive():
    req = {
        "local": "1985-07-04T09:10:00",
        "latitude": 23.3432,
        "longitude": 85.3094,
        "zone": "Asia/Kolkata",
        "gender": "M",
    }
    path = "/v1/kundali/predict?as_of_utc=2026-07-04T06:30:00Z"
    with TestClient(create_app()) as c:
        base = c.post(path, json=req).json()
        assert "candidate_research" not in base
    with TestClient(create_app(enable_candidate_research=True)) as c:
        actual = c.post(path, json=req).json()
        diag = actual.pop("candidate_research")
        assert actual == base
        assert diag["period"][:4] == ["JU", "ME", "MA", "VE"]
        assert not diag["affects_score"] and not diag["scoring_eligibility"]
        assert not diag["missing_outcomes"]
        legacy = diag["legacy_research"]
        assert len(legacy["states"]) == 30 and "UNKNOWN" not in legacy["states"].values()
        assert not legacy["affects_score"]
        assert len(diag["unresolved"]) == diag["status_counts"]["UNKNOWN"] < 1185
        assert sum(diag["status_counts"].values()) == 2892
        assert not diag["status_counts"].get("INVALID")
        assert all(row["outcomes"] and not row["scoring_eligibility"] for row in diag["matched"])
        assert "SC-15-JU-DEEP-DEB" not in {row["rule_id"] for row in diag["matched"]}
        later = c.post(path.replace("06:30", "06:39"), json=req).json()
        assert later["candidate_research"]["period"][:4] == ["JU", "ME", "MA", "SU"]


def test_transits_stay_with_the_same_planet():
    rule = {
        "all": [
            {"fact": "transit.planet", "op": "EQ", "value": "VENUS"},
            {"fact": "transit.house_from_moon", "op": "EQ", "value": 8},
        ]
    }
    data = {"JUPITER": {"transit.planet": "JUPITER", "transit.house_from_moon": 8}}
    assert _evaluate(rule, [], {"transit.contexts": data})[0] == "UNKNOWN"
    data["VENUS"] = {"transit.planet": "VENUS", "transit.house_from_moon": 5}
    assert _evaluate(rule, [], {"transit.contexts": data})[0] == "NO_MATCH"
    data["VENUS"]["transit.house_from_moon"] = 8
    assert _evaluate(rule, [], {"transit.contexts": data})[0] == "MATCH"
    assert _evaluate(rule, [{"note": "unresolved"}], {"transit.contexts": data})[0] == "UNKNOWN"
