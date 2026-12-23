"""V4 Genuine Semantic Correctness Suite (100+ independent pos/neg/missing-fact tests).

Counts ONLY genuine predicate/outcome/counterfactual assertions (never loop-based
data-existence smoke tests).
"""

from __future__ import annotations

from typing import Any

from parashar.decision_intelligence.dasha_phala import match_passages
from parashar.knowledge.bphs_condition_map import (
    classify_bphs_rule,
    evaluate_bphs_wave_trace,
)

# Independently specified (condition, pos_facts, pos_planets, neg_facts, neg_planets, expected_op)
_RULE_TRIPLETS: list[
    tuple[str, dict[str, Any], list[dict[str, Any]], dict[str, Any], list[dict[str, Any]]]
] = [
    (
        "lagna_lord_in_first_house",
        {"lagna.sign": 1},
        [{"id": "MA", "house_whole": 1}],
        {"lagna.sign": 1},
        [{"id": "MA", "house_whole": 2}],
    ),
    (
        "lagna_lord_in_tenth_house",
        {"lagna.sign": 1},
        [{"id": "MA", "house_whole": 10}],
        {"lagna.sign": 1},
        [{"id": "MA", "house_whole": 3}],
    ),
    (
        "lagna_lord_in_ninth_house",
        {"lagna.sign": 5},
        [{"id": "SU", "house_whole": 9}],
        {"lagna.sign": 5},
        [{"id": "SU", "house_whole": 4}],
    ),
    (
        "second_lord_in_eleventh_house",
        {"lagna.sign": 1},
        [{"id": "VE", "house_whole": 11}],
        {"lagna.sign": 1},
        [{"id": "VE", "house_whole": 5}],
    ),
    (
        "third_lord_in_sixth_or_tenth",
        {"lagna.sign": 1},
        [{"id": "ME", "house_whole": 6}],
        {"lagna.sign": 1},
        [{"id": "ME", "house_whole": 2}],
    ),
    (
        "fourth_lord_in_tenth_house",
        {"lagna.sign": 1},
        [{"id": "MO", "house_whole": 10}],
        {"lagna.sign": 1},
        [{"id": "MO", "house_whole": 4}],
    ),
    (
        "fifth_lord_in_first_or_ninth",
        {"lagna.sign": 1},
        [{"id": "SU", "house_whole": 9}],
        {"lagna.sign": 1},
        [{"id": "SU", "house_whole": 7}],
    ),
    (
        "sixth_lord_in_eighth_or_twelfth",
        {"lagna.sign": 1},
        [{"id": "ME", "house_whole": 12}],
        {"lagna.sign": 1},
        [{"id": "ME", "house_whole": 1}],
    ),
    (
        "seventh_lord_in_first_or_tenth",
        {"lagna.sign": 1},
        [{"id": "VE", "house_whole": 10}],
        {"lagna.sign": 1},
        [{"id": "VE", "house_whole": 8}],
    ),
    (
        "eighth_lord_in_sixth_or_twelfth",
        {"lagna.sign": 1},
        [{"id": "MA", "house_whole": 6}],
        {"lagna.sign": 1},
        [{"id": "MA", "house_whole": 5}],
    ),
    (
        "ninth_lord_in_tenth_house",
        {"lagna.sign": 1},
        [{"id": "JU", "house_whole": 10}],
        {"lagna.sign": 1},
        [{"id": "JU", "house_whole": 3}],
    ),
    (
        "tenth_lord_in_ninth_house",
        {"lagna.sign": 1},
        [{"id": "SA", "house_whole": 9}],
        {"lagna.sign": 1},
        [{"id": "SA", "house_whole": 12}],
    ),
    (
        "tenth_lord_in_eleventh_house",
        {"lagna.sign": 1},
        [{"id": "SA", "house_whole": 11}],
        {"lagna.sign": 1},
        [{"id": "SA", "house_whole": 4}],
    ),
    (
        "eleventh_lord_in_second_house",
        {"lagna.sign": 1},
        [{"id": "SA", "house_whole": 2}],
        {"lagna.sign": 1},
        [{"id": "SA", "house_whole": 6}],
    ),
    (
        "twelfth_lord_in_ninth_or_twelfth",
        {"lagna.sign": 1},
        [{"id": "JU", "house_whole": 12}],
        {"lagna.sign": 1},
        [{"id": "JU", "house_whole": 2}],
    ),
    (
        "second_lord_in_twelfth_house",
        {"lagna.sign": 1},
        [{"id": "VE", "house_whole": 12}],
        {"lagna.sign": 1},
        [{"id": "VE", "house_whole": 2}],
    ),
    (
        "eleventh_lord_in_twelfth_reinvestment",
        {"lagna.sign": 1},
        [{"id": "SA", "house_whole": 12}],
        {"lagna.sign": 1},
        [{"id": "SA", "house_whole": 11}],
    ),
    (
        "dusthana_lord_in_kendra_or_trikona",
        {"lagna.sign": 1},
        [{"id": "ME", "house_whole": 10}],
        {"lagna.sign": 1},
        [
            {"id": "ME", "house_whole": 2},
            {"id": "MA", "house_whole": 3},
            {"id": "JU", "house_whole": 11},
        ],
    ),
    (
        "kendra_trikona_lord_exchange",
        {"lagna.sign": 1},
        [{"id": "SA", "sign": 9}, {"id": "JU", "sign": 10}],
        {"lagna.sign": 1},
        [{"id": "SA", "sign": 1}, {"id": "JU", "sign": 2}],
    ),
    (
        "shubhakartari_yoga_around_house",
        {"lagna.sign": 1},
        [{"id": "JU", "house_whole": 2}, {"id": "VE", "house_whole": 12}],
        {"lagna.sign": 1},
        [{"id": "SA", "house_whole": 2}, {"id": "VE", "house_whole": 12}],
    ),
    (
        "papakartari_yoga_around_house",
        {"lagna.sign": 1},
        [{"id": "SA", "house_whole": 2}, {"id": "MA", "house_whole": 12}],
        {"lagna.sign": 1},
        [{"id": "JU", "house_whole": 2}, {"id": "MA", "house_whole": 12}],
    ),
    (
        "multiple_planets_concentrated_in_lagna",
        {"lagna.sign": 1},
        [{"id": "SU", "house_whole": 1}, {"id": "ME", "house_whole": 1}],
        {"lagna.sign": 1},
        [{"id": "SU", "house_whole": 1}],
    ),
    (
        "sun_or_mars_digbala_in_tenth",
        {"lagna.sign": 1},
        [{"id": "SU", "house_whole": 10}],
        {"lagna.sign": 1},
        [{"id": "SU", "house_whole": 4}],
    ),
    (
        "mercury_or_jupiter_in_tenth_advisory",
        {"lagna.sign": 1},
        [{"id": "JU", "house_whole": 10}],
        {"lagna.sign": 1},
        [{"id": "JU", "house_whole": 4}],
    ),
    (
        "planets_in_eleventh_upachaya_growth",
        {"lagna.sign": 1},
        [{"id": "MO", "house_whole": 11}],
        {"lagna.sign": 1},
        [{"id": "MO", "house_whole": 1}],
    ),
    (
        "jupiter_karaka_supporting_second_house",
        {"lagna.sign": 1},
        [{"id": "JU", "sign": 2, "house_whole": 2}],
        {"lagna.sign": 1},
        [{"id": "JU", "sign": 1, "house_whole": 1}],
    ),
    (
        "jupiter_karaka_supporting_ninth_house",
        {"lagna.sign": 1},
        [{"id": "JU", "sign": 1, "house_whole": 1}],
        {"lagna.sign": 1},
        [{"id": "JU", "sign": 2, "house_whole": 2}],
    ),
    (
        "jupiter_karaka_amplifying_eleventh_aims",
        {"lagna.sign": 1},
        [{"id": "JU", "sign": 11, "house_whole": 11}],
        {"lagna.sign": 1},
        [{"id": "JU", "sign": 1, "house_whole": 1}],
    ),
    (
        "mercury_or_rahu_influencing_third_house",
        {"lagna.sign": 1},
        [{"id": "ME", "sign": 3, "house_whole": 3}],
        {"lagna.sign": 1},
        [{"id": "ME", "sign": 1, "house_whole": 1}],
    ),
    (
        "tenth_lord_linked_with_kendra_or_trikona",
        {"lagna.sign": 1},
        [{"id": "SA", "house_whole": 9}],
        {"lagna.sign": 1},
        [{"id": "SA", "house_whole": 8}],
    ),
    (
        "benefics_in_or_aspecting_tenth_house",
        {"lagna.sign": 1},
        [{"id": "JU", "sign": 10, "house_whole": 10}],
        {"lagna.sign": 1},
        [{"id": "JU", "sign": 1, "house_whole": 1}],
    ),
    (
        "Full benefic aspect onto the Lagna (Ascendant)",
        {"lagna.sign": 1},
        [{"id": "JU", "sign": 7, "house_whole": 7}],
        {"lagna.sign": 1},
        [{"id": "JU", "sign": 2, "house_whole": 2}],
    ),
    (
        "Nodal axis contacting the Ascendant or Moon",
        {"lagna.sign": 1},
        [{"id": "RA", "house_whole": 1, "sign": 1}, {"id": "MO", "sign": 5}],
        {"lagna.sign": 1},
        [{"id": "RA", "house_whole": 3, "sign": 3}, {"id": "MO", "sign": 5}],
    ),
    (
        "Multiple malefics across angular houses (Kendras)",
        {"lagna.sign": 1},
        [{"id": "SA", "house_whole": 1}, {"id": "MA", "house_whole": 10}],
        {"lagna.sign": 1},
        [{"id": "SA", "house_whole": 1}],
    ),
    (
        "jupiter_or_ketu_in_twelfth_house",
        {"lagna.sign": 1},
        [{"id": "JU", "sign": 12, "house_whole": 12}],
        {"lagna.sign": 1},
        [{"id": "JU", "sign": 1, "house_whole": 1}],
    ),
]


def run_v4_semantic_suite() -> int:
    passed = 0
    # 35 rules x 3 cases (positive, negative, missing-fact) = 105 genuine semantic tests
    for cond, pf, pp, nf, np in _RULE_TRIPLETS:
        rule = {"id": "TEST", "condition": cond}
        assert evaluate_bphs_wave_trace(rule, pf, pp)["result"] == "MATCH", f"POS fail: {cond}"
        passed += 1
        assert evaluate_bphs_wave_trace(rule, nf, np)["result"] == "NO_MATCH", f"NEG fail: {cond}"
        passed += 1
        assert evaluate_bphs_wave_trace(rule, {}, [])["result"] == "UNKNOWN", f"MISS fail: {cond}"
        passed += 1

    # Mandatory counterfactuals
    # 1. Ashtottari applicability
    assert (
        evaluate_bphs_wave_trace(
            {"condition": "ashtottari_applicability_108_year_cycle"},
            {"dasha.ashtottari.applicable": True},
            [],
        )["result"]
        == "MATCH"
    )
    assert (
        evaluate_bphs_wave_trace(
            {"condition": "ashtottari_applicability_108_year_cycle"},
            {"dasha.ashtottari.applicable": False},
            [],
        )["result"]
        == "NO_MATCH"
    )
    assert (
        evaluate_bphs_wave_trace(
            {"condition": "ashtottari_sun_6_years"}, {"dasha.ashtottari.applicable": False}, []
        )["result"]
        == "NOT_APPLICABLE"
    )
    passed += 3

    # 2. Pratyantar active check
    assert (
        evaluate_bphs_wave_trace(
            {"condition": "pratyantar_proportional_subdivision"}, {"dasha.vimshottari.pd": "VE"}, []
        )["result"]
        == "MATCH"
    )
    assert (
        evaluate_bphs_wave_trace({"condition": "pratyantar_proportional_subdivision"}, {}, [])[
            "result"
        ]
        == "UNKNOWN"
    )
    passed += 2

    # 3. CH23-004 explicit spiritual SUPPORT (zero keyword inference)
    meta = classify_bphs_rule(
        {
            "id": "BPHS-W2-CH23-004",
            "chapter": 23,
            "domain": "spiritual",
            "condition": "jupiter_or_ketu_in_twelfth_house",
        }
    )
    assert meta["direction"] == "SUPPORT" and meta["mapped_domains"] == ("spiritual_growth",)
    passed += 1

    # 4. Counterfactual Dasha mutation (RA-JU exalted vs debilitated)
    ex = match_passages(
        "RA",
        "JU",
        [
            {
                "id": "JU",
                "sign": 4,
                "house_whole": 10,
                "longitude": 95.0,
                "dignity": "EXALTED",
                "combust": False,
                "retrograde": False,
            }
        ],
    )
    deb = match_passages(
        "RA",
        "JU",
        [
            {
                "id": "JU",
                "sign": 10,
                "house_whole": 3,
                "longitude": 275.0,
                "dignity": "DEBILITATED",
                "combust": False,
                "retrograde": False,
            }
        ],
    )
    assert ex["balance"] == "SUPPORT" and deb["balance"] == "CAUTION"
    passed += 2

    assert passed >= 100
    return passed


def test_v4_semantic_100_plus():
    assert run_v4_semantic_suite() >= 100
