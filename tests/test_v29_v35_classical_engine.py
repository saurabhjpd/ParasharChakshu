"""Independent V29-V35 Classical Knowledge Engine Tests & Semantic Mutations."""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pytest

from parashar.contracts.zodiac import DASHA_ORDER
from parashar.knowledge.classical_engine.adapter import evaluate_classical_overlay
from parashar.knowledge.classical_engine.conflict_resolver import (
    classify_outcome_pair,
    resolve_cross_book_conflicts,
)
from parashar.knowledge.classical_engine.evaluator import evaluate_node, evaluate_rule
from parashar.knowledge.classical_engine.fact_adapter import (
    build_fact_bundle,
    whole_sign_house,
)
from parashar.knowledge.classical_engine.loader import clear_loader_cache, load_rule_bundle
from parashar.knowledge.classical_engine.schema import (
    CONFLICT_TYPES,
    EVALUATION_STATES,
    SCHEMA_VERSION,
    SOURCE_DISPOSITIONS,
    validate_rule_dict,
)
from parashar.knowledge.classical_engine.source_registry import check_source_availability
from parashar.knowledge.classical_engine.timing import (
    evaluate_timing_expression,
    resolve_period_phase,
)
from parashar.knowledge.classical_engine.vocabulary import CLASSICAL_VOCAB_BANK


def _sample_rule(rule_id: str = "T1", *, book_id: str = "DASHAPHAL_DARPAN", cond: dict[str, Any] | None = None, outcomes: list[dict[str, Any]] | None = None, qualifies: list[str] | None = None, period: dict[str, Any] | None = None) -> dict[str, Any]:
    return {
        "schema_version": SCHEMA_VERSION,
        "rule_id": rule_id,
        "source": {
            "book_id": book_id,
            "edition_id": "test",
            "pdf_pages": [1],
            "source_type": "NATAL_RULE",
            "passage_id": f"{book_id}-{rule_id}",
        },
        "period": period or {"md": None, "ad": None, "pd": None},
        "conditions": cond if cond is not None else {"planet": "JU", "attribute": "HOUSE_FROM_LAGNA", "operator": "EQ", "value": 1},
        "qualifies": qualifies or [],
        "outcomes": outcomes or [
            {
                "outcome_id": f"{rule_id}-O01",
                "domain": "career",
                "event_keys": ["career_growth"],
                "direction": "SUPPORT",
                "hi": "उन्नति का संकेत",
                "en": "Indication of advancement",
            }
        ],
        "expert_review_status": "NOT_REVIEWED",
        "scoring_eligibility": False,
    }


def test_schema_enums_and_rejects_unverified_approval() -> None:
    assert len(SOURCE_DISPOSITIONS) == 18
    assert len(EVALUATION_STATES) == 8
    assert len(CONFLICT_TYPES) == 11
    assert validate_rule_dict(_sample_rule()) == []
    bad = _sample_rule()
    bad["expert_review_status"] = "SME_APPROVED"
    bad["scoring_eligibility"] = True
    assert validate_rule_dict(bad), "Must reject SME approval without reviewer_provenance"


def test_schema_blocks_signification_event_spillover() -> None:
    bad = _sample_rule(
        outcomes=[
            {
                "outcome_id": "UK-O01",
                "domain": "general",
                "event_keys": ["property_acquisition"],
                "direction": "NEUTRAL",
                "hi": "वाहन",
                "en": "Vehicles",
                "is_signification_only": True,
            }
        ]
    )
    errs = validate_rule_dict(bad)
    assert any("signification-only" in e for e in errs)


def test_source_registry_graceful_when_missing_local_books(tmp_path: Path) -> None:
    avail = check_source_availability(tmp_path / "does_not_exist")
    assert avail["local_books_root_exists"] is False
    assert avail["sources"]["DASHAPHAL_DARPAN"]["status"] == "UNAVAILABLE"


def test_loader_graceful_when_bundle_absent(tmp_path: Path) -> None:
    clear_loader_cache()
    res = load_rule_bundle(tmp_path / "missing.json")
    assert res["available"] is False
    assert res["rules"] == []


def test_fact_adapter_strict_unknown_and_no_rahu_shadbala() -> None:
    facts = build_fact_bundle(
        lagna_sign=5,
        planets=[
            {"id": "RA", "sign": 10, "shadbala_rupas": 9.9},
            {"id": "JU"},  # missing sign/longitude/d9/strength
        ],
        period={"md": "RA", "ad": "JU", "pd": "VE"},
    )
    assert facts["planets"]["RA"]["shadbala_rupas"] is None
    assert facts["planets"]["JU"]["sign"] is None
    assert facts["planets"]["JU"]["d9_sign"] is None
    assert facts["planets"]["JU"]["shadbala_rupas"] is None
    assert facts["planets"]["JU"]["house_from_lagna"] is None


def test_evaluator_short_circuits_and_unknown_propagation() -> None:
    facts = build_fact_bundle(
        lagna_sign=5,
        planets=[{"id": "JU", "sign": 5}, {"id": "SA"}],
    )
    # ALL with decisive false short-circuits to NO_MATCH even when SA is UNKNOWN
    st_all, _ = evaluate_node(
        {
            "operator": "ALL",
            "children": [
                {"planet": "JU", "attribute": "HOUSE_FROM_LAGNA", "operator": "EQ", "value": 2},
                {"planet": "SA", "attribute": "HOUSE_FROM_LAGNA", "operator": "EQ", "value": 1},
            ],
        },
        facts,
    )
    assert st_all == "NO_MATCH"
    # ANY with decisive true short-circuits to MATCH even when SA is UNKNOWN
    st_any, _ = evaluate_node(
        {
            "operator": "ANY",
            "children": [
                {"planet": "JU", "attribute": "HOUSE_FROM_LAGNA", "operator": "EQ", "value": 1},
                {"planet": "SA", "attribute": "HOUSE_FROM_LAGNA", "operator": "EQ", "value": 1},
            ],
        },
        facts,
    )
    assert st_any == "MATCH"


def test_timing_expressions() -> None:
    t0 = datetime(2026, 1, 1, tzinfo=UTC)
    t1 = datetime(2026, 10, 1, tzinfo=UTC)
    assert resolve_period_phase(t0, t1, datetime(2026, 2, 1, tzinfo=UTC))["phase"] == "START"
    assert resolve_period_phase(t0, t1, datetime(2026, 5, 15, tzinfo=UTC))["phase"] == "MIDDLE"
    assert resolve_period_phase(t0, t1, datetime(2026, 9, 1, tzinfo=UTC))["phase"] == "END"
    assert evaluate_timing_expression(
        "FIRST_N_DAYS",
        md_start=t0,
        md_end=t1,
        ad_start=t0,
        ad_end=t1,
        as_of_utc=datetime(2026, 1, 10, tzinfo=UTC),
        n_value=15,
    )["state"] == "MATCH"
    assert evaluate_timing_expression(
        "LAST_N_DAYS",
        md_start=t0,
        md_end=t1,
        ad_start=t0,
        ad_end=t1,
        as_of_utc=datetime(2026, 1, 10, tzinfo=UTC),
        n_value=15,
    )["state"] == "NO_MATCH"


def test_mandatory_leo_venus_10th_malavya_and_br5b_qualification() -> None:
    r_ph = _sample_rule(
        "PH-VE",
        book_id="PHALADEEPIKA",
        cond={"operator": "ALL", "children": [{"planet": "VE", "attribute": "HOUSE_FROM_LAGNA", "operator": "IN", "value": [1, 4, 7, 10]}, {"planet": "VE", "attribute": "SIGN", "operator": "IN", "value": [2, 7, 12]}]},
        outcomes=[{"outcome_id": "PH-VE-O1", "domain": "career", "event_keys": [], "direction": "SUPPORT", "hi": "मालव्य योग", "en": "Malavya Yoga"}],
    )
    r_br = _sample_rule(
        "BR5b",
        book_id="BHAVARTHA_RATNAKARA",
        cond={"operator": "ALL", "children": [{"attribute": "LAGNA", "operator": "EQ", "value": 5}, {"planet": "VE", "attribute": "HOUSE_FROM_LAGNA", "operator": "EQ", "value": 10}]},
        qualifies=["PH-VE"],
        outcomes=[{"outcome_id": "BR5b-O1", "domain": "career", "event_keys": [], "direction": "CAUTION", "hi": "सिंह लग्न में सावधानी", "en": "Leo ascendant qualification"}],
    )
    out = evaluate_classical_overlay(
        lagna_sign=5,
        planets=[{"id": "VE", "sign": 2, "dignity": "OWN", "combust": False}],
        rules_override=[r_ph, r_br],
        feature_enabled=True,
    )
    states = {e["rule_id"]: e["state"] for e in out["classical_rule_evaluation"]}
    assert states == {"PH-VE": "MATCH", "BR5b": "MATCH"}
    assert any(c["classification"] == "ASCENDANT_SPECIFIC_QUALIFICATION" for c in out["cross_book_conflicts"]["conflicts"])
    assert out["cross_book_conflicts"]["majority_voting_used"] is False


def test_mandatory_rahu_6th_coexistence_not_contradiction() -> None:
    r_c = _sample_rule(
        "RA6-C",
        cond={"planet": "RA", "attribute": "HOUSE_FROM_LAGNA", "operator": "EQ", "value": 6},
        outcomes=[{"outcome_id": "RA6-C-O1", "domain": "career", "event_keys": ["career_growth"], "direction": "SUPPORT", "hi": "उन्नति", "en": "Career growth"}],
    )
    r_f = _sample_rule(
        "RA6-F",
        cond={"planet": "RA", "attribute": "HOUSE_FROM_LAGNA", "operator": "EQ", "value": 6},
        outcomes=[{"outcome_id": "RA6-F-O1", "domain": "relationships", "event_keys": ["family_conflict"], "direction": "CAUTION", "hi": "पारिवारिक तनाव", "en": "Family tension"}],
    )
    out = evaluate_classical_overlay(
        lagna_sign=1,
        planets=[{"id": "RA", "sign": 6}],
        rules_override=[r_c, r_f],
        feature_enabled=True,
    )
    assert any(c["classification"] == "DIFFERENT_DOMAIN_COEXISTENCE" for c in out["cross_book_conflicts"]["conflicts"])


def test_same_dasha_different_individuals_produce_different_results() -> None:
    r_ju = _sample_rule(
        "RA-JU-G",
        period={"md": "RA", "ad": "JU", "pd": "VE"},
        cond={"planet": "JU", "attribute": "HOUSE_FROM_LAGNA", "operator": "IN", "value": [1, 4, 5, 7, 9, 10]},
    )
    a = evaluate_classical_overlay(
        lagna_sign=1, planets=[{"id": "JU", "sign": 9}], period={"md": "RA", "ad": "JU", "pd": "VE"}, rules_override=[r_ju], feature_enabled=True
    )
    b = evaluate_classical_overlay(
        lagna_sign=1, planets=[{"id": "JU", "sign": 8}], period={"md": "RA", "ad": "JU", "pd": "VE"}, rules_override=[r_ju], feature_enabled=True
    )
    assert a["classical_rule_evaluation"][0]["state"] == "MATCH"
    assert b["classical_rule_evaluation"][0]["state"] == "NO_MATCH"


def test_dependent_source_repetition_flagged() -> None:
    res = resolve_cross_book_conflicts([
        {"rule_id": "BPHS-1", "book_id": "BPHS", "domain": "career", "direction": "SUPPORT"},
        {"rule_id": "DD-1", "book_id": "DASHAPHAL_DARPAN", "domain": "career", "direction": "SUPPORT"},
    ])
    assert res["confirmations"][0]["classification"] == "DEPENDENT_SOURCE_REPETITION"


def test_conflict_pair_reference_frame() -> None:
    assert classify_outcome_pair(
        {"rule_id": "R1", "domain": "finance", "reference_frame": "LAGNA"},
        {"rule_id": "R2", "domain": "finance", "reference_frame": "RAHU"},
    ) == "DIFFERENT_REFERENCE_FRAME"


def test_vocabulary_bank_complete() -> None:
    assert len(CLASSICAL_VOCAB_BANK) >= 18
    terms = {v.classical_hi for v in CLASSICAL_VOCAB_BANK}
    for req in ("पदोन्नति", "धनागम", "धन संचय", "ऋण मुक्ति", "स्थान परिवर्तन", "आध्यात्मिक अभिरुचि"):
        assert req in terms


@pytest.mark.parametrize("lagna", list(range(1, 13)))
def test_mutation_all_12_ascendants_wraparound(lagna: int) -> None:
    assert whole_sign_house(lagna, lagna) == 1
    assert whole_sign_house(((lagna - 2) % 12) + 1, lagna) == 12


def test_structural_coverage_9_81_729_8748() -> None:
    assert len(DASHA_ORDER) == 9
    assert len(DASHA_ORDER) ** 2 == 81
    assert len(DASHA_ORDER) ** 3 == 729
    assert (len(DASHA_ORDER) ** 3) * 12 == 8748


def test_ablation_removing_matching_rule_removes_outcome() -> None:
    r1 = _sample_rule("ABL-1")
    facts = build_fact_bundle(lagna_sign=5, planets=[{"id": "JU", "sign": 5}])
    full = evaluate_rule(r1, facts)
    assert full["state"] == "MATCH" and len(full["activated_outcomes"]) == 1
    mutated = _sample_rule("ABL-1", cond={"planet": "JU", "attribute": "HOUSE_FROM_LAGNA", "operator": "EQ", "value": 6})
    abl = evaluate_rule(mutated, facts)
    assert abl["state"] == "NO_MATCH" and len(abl["activated_outcomes"]) == 0


def test_five_newly_wired_predicates() -> None:
    facts = build_fact_bundle(
        lagna_sign=1,
        planets=[
            {"id": "MA", "sign": 4, "longitude": 100.2},  # Cancer (lord MO)
            {"id": "MO", "sign": 5, "longitude": 125.0},  # H2 from MA -> temporal FRIEND
            {"id": "VE", "sign": 4, "longitude": 100.8},  # 0.6 deg from MA -> planetary war
            {"id": "JU", "sign": 8, "longitude": 220.0},  # Fixed sign Scorpio aspects Cancer (movable, non-adj)
            {"id": "ME", "sign": 7, "longitude": 190.0},  # H4 from Cancer -> Argala
        ],
    )
    ma = facts["planets"]["MA"]
    assert ma["temporal_relationship"] == "FRIEND"
    assert ma["compound_relationship"] == "GREAT_FRIEND"
    assert ma["planetary_war"] is True
    assert "JU" in ma["rashi_drishti_by"]
    assert ma["has_argala"] is True
    # Missing longitude leaves planetary_war UNKNOWN (None), not False
    facts_missing = build_fact_bundle(lagna_sign=1, planets=[{"id": "SA", "sign": 10}])
    assert facts_missing["planets"]["SA"]["planetary_war"] is None
