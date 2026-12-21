"""Tests for the canonical 97-chapter BPHS checklist & strict Tier-A promotion CI gate."""

from __future__ import annotations

from parashar.knowledge.bphs_gate import (
    audit_tier_a_rules,
    compute_bphs_coverage,
    load_bphs_toc,
    validate_tier_a_promotion,
)


def test_bphs_toc_has_97_contiguous_chapters_and_priority_waves() -> None:
    toc = load_bphs_toc()
    chapters = toc["chapters"]
    assert len(chapters) == 97
    assert [c["ch"] for c in chapters] == list(range(1, 98))

    waves = toc["meta"]["priority_waves"]
    assert waves["W1_VARGAS"] == [6, 7, 8]
    assert waves["W2_BHAVAS_LORDS"] == list(range(11, 25))
    assert waves["W3_DRISHTI_SHADBALA"] == [26, 27, 28]
    assert waves["W4_YOGAS_AVASTHAS"] == list(range(34, 46))
    assert waves["W5_DASHAS"] == list(range(46, 65))


def test_coverage_tracks_calc_and_interpretive_separately() -> None:
    cov = compute_bphs_coverage()
    assert cov["total_chapters"] == 97
    assert cov["calculation_bphs"]["implemented_pct"] > cov["interpretive_bphs"]["complete_pct"]
    assert set(cov["priority_waves"].keys()) == {
        "W1_VARGAS",
        "W2_BHAVAS_LORDS",
        "W3_DRISHTI_SHADBALA",
        "W4_YOGAS_AVASTHAS",
        "W5_DASHAS",
    }


def test_strict_tier_a_gate_enforces_verse_locator_and_sme_flag() -> None:
    # Missing both
    v1 = validate_tier_a_promotion({"id": "R1", "tier": "A"})
    assert "MISSING_CHAPTER_VERSE_LOCATOR" in v1
    assert "MISSING_SME_REVIEW_FLAG" in v1

    # Has chapter:verse locator, missing SME review flag
    v2 = validate_tier_a_promotion({"id": "R2", "tier": "A", "locator": "BPHS 24:12"})
    assert v2 == ["MISSING_SME_REVIEW_FLAG"]

    # Has SME flag + full reviewer provenance, missing chapter:verse locator
    v3 = validate_tier_a_promotion(
        {
            "id": "R3",
            "tier": "A",
            "sme_reviewed": True,
            "review_status": "SME_APPROVED",
            "provenance": {
                "sme_reviewer": "Acharya V. Rao",
                "sme_qualification": "Jyotish Acharya",
                "sme_review_date": "2026-12-21",
                "sme_reviewed_version": "1",
                "rule_version": "1",
            },
        }
    )
    assert v3 == ["MISSING_CHAPTER_VERSE_LOCATOR"]

    # Passes when both locator and full SME reviewer provenance are present
    v4 = validate_tier_a_promotion(
        {
            "id": "R4",
            "tier": "A",
            "sme_reviewed": True,
            "review_status": "SME_APPROVED",
            "provenance": {
                "chapter": 24,
                "verse": "12",
                "sme_reviewer": "Acharya V. Rao",
                "sme_qualification": "Jyotish Acharya",
                "sme_review_date": "2026-12-21",
                "sme_reviewed_version": "1",
                "rule_version": "1",
            },
        }
    )
    assert v4 == []

    # Tier B is unaffected by Tier-A promotion gate
    assert validate_tier_a_promotion({"id": "R5", "tier": "B"}) == []


def test_tier_a_audit_runs_cleanly_over_repo_corpus() -> None:
    res = audit_tier_a_rules()
    assert res["tier_a_total"] == res["tier_a_compliant"] + res["tier_a_violations"]
    assert res["tier_a_total"] > 0
