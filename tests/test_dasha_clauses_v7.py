"""V7 Semantic Regression, Three-Valued Logic, and Clause Ablation Tests."""

from __future__ import annotations

from parashar.knowledge.dasha_clause_evaluator import (
    compute_clause_status,
    evaluate_clause,
    evaluate_condition,
    evaluate_period_clauses,
    load_applicable_clauses,
    load_dasha_clauses,
)


def _by_id(cid: str) -> dict:
    return next(c for c in load_dasha_clauses()["clauses"] if c["clause_id"] == cid)


def test_rahu_rahu_sixth_house_mixed() -> None:
    planets = [{"id": "RA", "sign": 6, "house_whole": 6}]
    c1 = evaluate_clause(_by_id("BPHS-055-001-004-C01"), planets, lagna_sign=1)
    c2 = evaluate_clause(_by_id("BPHS-055-005-006-C01"), planets, lagna_sign=1)
    assert c1["status"] == "MATCH" and len(c1["activated_outcomes"]) == 2
    assert c2["status"] == "MATCH" and c2["activated_outcomes"][0]["direction"] == "CAUTION"


def test_rahu_jupiter_exalted_debilitated_combust() -> None:
    ex = evaluate_clause(
        _by_id("BPHS-055-008-012-C01"),
        [{"id": "JU", "sign": 4, "house_whole": 10, "dignity": "EXALTED", "combust": False}],
        lagna_sign=7,
    )
    assert ex["status"] == "MATCH"
    deb = evaluate_clause(
        _by_id("BPHS-055-013-014-C01"),
        [{"id": "JU", "sign": 10, "house_whole": 4, "dignity": "DEBILITATED", "combust": False}],
        lagna_sign=7,
    )
    assert deb["status"] == "MATCH"
    comb = evaluate_clause(
        _by_id("BPHS-055-013-014-C01"),
        [{"id": "JU", "sign": 1, "house_whole": 2, "dignity": "FRIENDLY", "combust": True}],
        lagna_sign=12,
    )
    assert comb["status"] == "MATCH"


def test_lagna_vs_rahu_relative_placement_and_three_valued_logic() -> None:
    # Jupiter favourable from Lagna (H10, exalted) but H6 from Rahu!
    planets_bad_rel = [
        {"id": "RA", "sign": 11, "house_whole": 5},
        {"id": "JU", "sign": 4, "house_whole": 10, "dignity": "EXALTED", "combust": False, "shadbala_rupas": 6.6},
    ]
    assert (
        evaluate_clause(_by_id("BPHS-055-008-012-C01"), planets_bad_rel, lagna_sign=7)["status"]
        == "MATCH"
    )
    assert (
        evaluate_clause(_by_id("BPHS-055-015-017-C01"), planets_bad_rel, lagna_sign=7)["status"]
        == "NO_MATCH"
    )
    assert (
        evaluate_clause(_by_id("BPHS-055-018-020-C01"), planets_bad_rel, lagna_sign=7)["status"]
        == "MATCH"
    )

    # Jupiter H6 from Lagna (adverse) but H9 from Rahu & strong!
    planets_good_rel = [
        {"id": "RA", "sign": 8, "house_whole": 10},
        {"id": "JU", "sign": 4, "house_whole": 6, "dignity": "EXALTED", "shadbala_rupas": 6.5},
    ]
    assert (
        evaluate_clause(_by_id("BPHS-055-013-014-C01"), planets_good_rel, lagna_sign=11)["status"]
        == "MATCH"
    )
    assert (
        evaluate_clause(_by_id("BPHS-055-015-017-C01"), planets_good_rel, lagna_sign=11)["status"]
        == "MATCH"
    )
    assert (
        evaluate_clause(_by_id("BPHS-055-018-020-C01"), planets_good_rel, lagna_sign=11)["status"]
        == "NO_MATCH"
    )

    # Three-valued logic: UNKNOWN inside ALL must return UNKNOWN (never MATCH!)
    res = evaluate_condition(
        {
            "all": [
                {
                    "planet": "JU",
                    "reference": "RA",
                    "attribute": "RELATIVE_HOUSE",
                    "operator": "IN",
                    "value": [9],
                },
                {
                    "planet": "JU",
                    "reference": "LAGNA",
                    "attribute": "STRENGTH",
                    "operator": "IS",
                    "value": "STRONG",
                },
            ]
        },
        [{"id": "RA", "sign": 8}, {"id": "JU", "sign": 4}],
    )
    assert res["result"] == "UNKNOWN"


def test_ju_ve_ad_pd_v42_and_clause_ablation_and_dynamic_status() -> None:
    ju_ve = evaluate_clause(_by_id("BPHS-061-042-C01"), [], lagna_sign=1)
    assert ju_ve["status"] == "MATCH" and ju_ve["verse_start"] == 42

    planets = [
        {"id": "RA", "sign": 8},
        {
            "id": "JU",
            "sign": 4,
            "house_whole": 10,
            "dignity": "EXALTED",
            "combust": False,
            "shadbala_rupas": 6.0,
        },
    ]
    normal = evaluate_period_clauses("RA", "JU", "VE", planets, lagna_sign=7)
    ablated = evaluate_period_clauses(
        "RA", "JU", "VE", planets, lagna_sign=7, disabled_clause_ids={"RA-JU-C01"}
    )
    assert len(normal["matched_outcomes"]) > len(ablated["matched_outcomes"])
    assert not any(o["clause_id"] == "BPHS-055-008-012-C01" for o in ablated["matched_outcomes"])

    # Dynamic status computation never hardcodes BLUE/GREEN
    assert (
        compute_clause_status(
            has_source=False, has_conditions_or_unconditional=True, has_outcomes=True
        )
        == "RED"
    )
    assert (
        compute_clause_status(
            has_source=True, has_conditions_or_unconditional=False, has_outcomes=True
        )
        == "ORANGE"
    )
    assert (
        compute_clause_status(
            has_source=True, has_conditions_or_unconditional=True, has_outcomes=True
        )
        == "YELLOW"
    )
    assert (
        compute_clause_status(
            has_source=True,
            has_conditions_or_unconditional=True,
            has_outcomes=True,
            semantically_tested=True,
            runtime_integrated=True,
        )
        == "BLUE"
    )
    assert (
        compute_clause_status(
            has_source=True,
            has_conditions_or_unconditional=True,
            has_outcomes=True,
            semantically_tested=True,
            runtime_integrated=True,
            expert_approved=True,
        )
        == "GREEN"
    )
    assert len(load_applicable_clauses("RA", "JU", "VE")) >= 6
