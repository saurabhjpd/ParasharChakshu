"""Independent partial-data and tie cases for V60.2."""

from itertools import permutations

import pytest

from parashar.astrocore.vargas import varga_sign
from parashar.decision_intelligence.v54_v58_providers import (
    _any_strength,
    enrich_wave_e_facts,
    unique_strongest,
)
from parashar.knowledge.v45_chart_facts import _evaluate, extract_chart_facts


def chart(scores, yama=None, transit=100.0):
    signs = {"SU": 1, "MO": 2, "MA": 8, "ME": 3, "JU": 4, "VE": 7, "SA": 10, "RA": 6, "KE": 12}
    lon = {p: (s - 1) * 30 + 12 for p, s in signs.items()}
    f = extract_chart_facts(
        1,
        signs,
        md_lord="JU",
        ad_lord="VE",
        planet_d9_signs={p: varga_sign(v, 9) for p, v in lon.items()},
    )
    f["transit.contexts"] = {p: {"transit.planet": p} for p in ("JUPITER", "SATURN", "MOON", "SUN")}
    if yama is not None:
        f["upagraha.yamakantaka.longitude"] = yama
    enrich_wave_e_facts(f, signs, lon, {}, scores, {"JU": transit, "SA": 280.0}, md="JU", ad="VE")
    return f


@pytest.mark.parametrize("order", list(permutations(["MA", "ME", "JU"])))
def test_peak_requires_all_and_unique(order):
    assert unique_strongest(order, {"MA": 9, "ME": 8}) is None
    assert unique_strongest(order, {"MA": 9, "ME": 9, "JU": 8}) is None
    assert unique_strongest(order, {"MA": 9, "ME": 8, "JU": float("nan")}) is None
    assert unique_strongest(order, {"MA": 9, "ME": 0, "JU": 8}) == "MA"


def test_no_disease_or_luminary_winner_without_measurements():
    for scores in ({}, {"MA": 7}, {"MA": 7, "ME": 7, "SU": 5, "MO": 5}):
        f = chart(scores)
        assert "disease_indicator.planet" not in f
        assert "stronger_luminary.d3_lord.code" not in f
    assert chart({"MA": 6, "ME": 7})["disease_indicator.planet"] == "MERCURY"
    assert "house_8.dominant_planet" not in chart({"ME": 7})
    assert _any_strength(["ME", "MA"], {"ME": False}) is None
    assert _any_strength(["ME", "MA"], {"ME": True}) is True


def test_ph17_08_uses_pratyari_not_an_unrelated_hit():
    target = "sphuta.pratyari_lord_minus_yamakantaka"
    leaf = {"op": "EQ", "fact": "transit.sign_or_trine_of", "value": target}
    tree = {"all": [{"op": "EQ", "fact": "transit.planet", "value": "JUPITER"}, leaf]}
    status, missing = _evaluate(tree, [], chart({}))
    assert status == "UNKNOWN" and target in missing
    # Moon 42° -> fourth nakshatra. Fifth star inclusive is Saturn's.
    # Saturn 282° minus 192° = 90° (Cancer). Jupiter 100° hits, 130° misses.
    assert _evaluate(tree, [], chart({}, 192, 100))[0] == "MATCH"
    assert _evaluate(tree, [], chart({}, 192, 130))[0] == "NO_MATCH"
    leaf.update(op="IN", value=[target, "not_computed"])
    assert _evaluate(tree, [], chart({}, 192, 100))[0] == "MATCH"
    assert _evaluate(tree, [], chart({}, 192, 130))[0] == "UNKNOWN"
    leaf.update(op="NOT_IN")
    assert _evaluate(tree, [], chart({}, 192, 100))[0] == "NO_MATCH"
    assert _evaluate(tree, [], chart({}, 192, 130))[0] == "UNKNOWN"
