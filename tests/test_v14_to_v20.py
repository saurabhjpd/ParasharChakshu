"""Tests for V14–V20: unified synthesis, Gochara/Ashtakavarga timing, V17 multi-book
conflict reconciliation, V18 calibration (no leakage), V19 strict SME gate, V20 bilingual."""

from __future__ import annotations

from parashar.decision_intelligence.bilingual_synthesis import compose_bilingual_prediction
from parashar.decision_intelligence.conflict_reconciler import (
    load_classical_source_registry,
    reconcile_classical_claims,
)
from parashar.decision_intelligence.unified_synthesis import (
    evaluate_gochara_ashtakavarga_timing,
    synthesize_event_prediction,
)
from parashar.decision_intelligence.validation_calibration import (
    evaluate_prediction_calibration,
    is_sme_scoring_eligible,
)


def test_v14_v16_full_confluence_and_missing_transit() -> None:
    # Jupiter in H1 aspects H1,H5,H7,H9; Saturn in H1 aspects H1,H3,H7,H10 -> double transit on H7
    dt = evaluate_gochara_ashtakavarga_timing(
        domain_houses=[7, 11],
        jupiter_house=1,
        saturn_house=1,
        sav_by_house={7: 32, 11: 30},
        bav_jupiter={1: 5},
        bav_saturn={1: 4},
    )
    assert dt["status"] == "DOUBLE_TRANSIT_ACTIVE"
    assert dt["double_transit_houses"] == [7]
    assert dt["sav_band"] == "STRONG"
    assert dt["affects_score"] is False

    # Missing transits -> UNAVAILABLE (no fake trigger)
    assert evaluate_gochara_ashtakavarga_timing(domain_houses=[7])["status"] == "UNAVAILABLE"

    ev = {
        "event": "marriage_opportunity",
        "label": {"en": "Marriage Opportunity", "hi": "विवाह का अवसर"},
        "source_domains": ["marriage"],
        "active_period": {"md": "VE", "ad": "JU", "pd": "MO"},
        "natal_state": "SUPPORTED",
        "activation_state": "ACTIVE_PERIOD_EVIDENCE",
        "conflict_state": "NONE",
        "varga_confirmation": {"status": "CONFIRMS"},
        "effective_capacity_tier": "FULL",
    }
    doms = {"domains": {"marriage": {"houses": [2, 7, 11]}}}
    syn = synthesize_event_prediction(
        ev,
        doms,
        transit={"jupiter_house": 1, "saturn_house": 1, "sav_by_house": {7: 32}},
    )
    assert syn["synthesis_tier"] == "FULL_CONFLUENCE_CONFIRMED"
    assert syn["affects_score"] is False
    assert syn["expert_review_status"] == "NOT_REVIEWED"


def test_v17_multi_book_registry_and_conflict_preservation() -> None:
    reg = load_classical_source_registry()
    assert "BPHS" in reg and "PHALADEEPIKA" in reg and "SARAVALI" in reg
    rec = reconcile_classical_claims([
        {"source_id": "BPHS", "direction": "SUPPORT"},
        {"source_id": "PHALADEEPIKA", "direction": "CAUTION"},
    ])
    assert rec["reconciliation_status"] == "CONFLICT_PRESERVED"
    assert len(rec["supporting_claims"]) == 1 and len(rec["cautionary_claims"]) == 1
    assert rec["highest_authority_rank"] == 3
    assert rec["affects_score"] is False


def test_v18_calibration_ignores_train_and_reports_not_measured_when_empty() -> None:
    assert evaluate_prediction_calibration([])["status"] == "NOT_MEASURED"
    # Train-only records must NEVER be scored as holdout accuracy
    assert evaluate_prediction_calibration([{"split": "TRAIN", "predicted_prob": 0.9, "actual_outcome": 1}])["status"] == "NOT_MEASURED"
    res = evaluate_prediction_calibration([
        {"split": "HOLDOUT", "predicted_prob": 0.8, "actual_outcome": 1},
        {"split": "HOLDOUT", "predicted_prob": 0.2, "actual_outcome": 0},
        {"split": "HOLDOUT", "predicted_prob": 0.7, "actual_outcome": 0},
        {"split": "HOLDOUT", "predicted_prob": 0.6, "actual_outcome": 1},
    ], baseline_rate=0.5)
    assert res["status"] == "MEASURED"
    assert res["holdout_sample_size"] == 4
    assert res["accuracy"] == 0.75
    assert res["lift_vs_baseline"] == 0.25


def test_v19_strict_sme_provenance_gate() -> None:
    # Reject generic REVIEWED
    assert is_sme_scoring_eligible({"expert_review_status": "REVIEWED"})[0] is False
    # Reject curator role
    assert is_sme_scoring_eligible({
        "expert_review_status": "APPROVED",
        "rule_version": "1.0",
        "sme_reviewer": {"role": "CURATOR", "reviewer_id": "c1", "qualification": "Editor", "reviewed_rule_version": "1.0", "review_date": "2026-12-24"},
    })[0] is False
    # Reject mismatched rule version
    assert is_sme_scoring_eligible({
        "expert_review_status": "APPROVED",
        "rule_version": "2.0",
        "sme_reviewer": {"role": "SME", "reviewer_id": "s1", "qualification": "Jyotish Acharya", "reviewed_rule_version": "1.0", "review_date": "2026-12-24"},
    })[0] is False
    # Missing rule identity and content fingerprint must fail closed.
    ok, reason = is_sme_scoring_eligible({
        "expert_review_status": "APPROVED",
        "rule_version": "1.0",
        "sme_reviewer": {"role": "SME", "reviewer_id": "s1", "qualification": "Jyotish Acharya", "reviewed_rule_version": "1.0", "review_date": "2026-12-24"},
    })
    assert ok is False and "fingerprint" in reason


def test_v20_bilingual_synthesis_has_no_raw_hindi_enums() -> None:
    syn = {
        "event": "promotion",
        "label": {"en": "Promotion", "hi": "पदोन्नति"},
        "active_period": {"md": "SU", "ad": "JU", "pd": "SA"},
        "synthesis_tier": "DASHA_PLUS_VARGA_CONFIRMED",
        "capacity_tier": "FULL",
        "varga_status": "CONFIRMS",
        "transit_timing": {"reason": "Jupiter aspects house 10."},
    }
    card = compose_bilingual_prediction(syn)
    assert "Promotion (SU/JU/SA)" in card["summary"]["en"]
    assert "पदोन्नति (सूर्य/गुरु/शनि)" in card["summary"]["hi"]
    assert "पूर्ण क्षमता" in card["summary"]["hi"]
    assert "पुष्टि करता है" in card["summary"]["hi"]
    for raw in ("FULL", "CONFIRMS", "DASHA_PLUS_VARGA_CONFIRMED", "UNAVAILABLE"):
        assert raw not in card["summary"]["hi"]
    assert card["affects_score"] is False
