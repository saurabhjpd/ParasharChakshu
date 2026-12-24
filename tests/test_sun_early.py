"""Branch-level counterexamples for BPHS 47 and 52."""

from parashar.knowledge.dasha_clause_evaluator import evaluate_period_clauses


def _matches(ad, planets, lagna=1):
    result = evaluate_period_clauses(
        "SU", ad, None, [{"id": pid, **facts} for pid, facts in planets.items()], lagna_sign=lagna
    )
    return {row["clause_id"] for row in result["clauses"] if row["status"] == "MATCH"}


def test_sun_weak_difficult_house_boundary_and_lord():
    sun = {"sign": 6, "shadbala_rupas": 6.49}
    assert "SU-MD-C02" in _matches("MO", {"SU": sun})
    sun["shadbala_rupas"] = 6.50
    assert "SU-MD-C02" not in _matches("MO", {"SU": sun})
    assert "SU-MD-C02" in _matches("MO", {"SU": sun, "ME": {"sign": 6}})


def test_moon_dignity_is_separate_from_marriage_and_property_group():
    active = _matches("MO", {"MO": {"sign": 2}})
    assert "SU-MO-C05" in active
    assert "SU-MO-C01" not in active


def test_rahu_timing_and_d9_reject_aspect_alone():
    chart = {"RA": {"sign": 1, "ad_first_two_months": True, "d9_sign": 2}, "JU": {"sign": 7}}
    assert "SU-RA-C05" in _matches("RA", chart)
    assert "SU-RA-C01" not in _matches("RA", chart)
    chart["RA"]["ad_first_two_months"] = False
    assert "SU-RA-C05" not in _matches("RA", chart)
    assert "SU-RA-C01" in _matches("RA", chart)
    chart["RA"]["d9_sign"] = 1
    chart.update({pid: {"sign": 7} for pid in ("MO", "ME", "VE")})
    assert "SU-RA-C01" not in _matches("RA", chart)


def test_rahu_preserves_simultaneous_family_strain_and_recognition():
    assert {"SU-RA-C02", "SU-RA-C06"} <= _matches("RA", {"RA": {"sign": 11}})


def test_rahu_lord_conjunction_outside_maraka_houses():
    assert "SU-RA-C04" in _matches("RA", {"RA": {"sign": 5}, "VE": {"sign": 5}})
