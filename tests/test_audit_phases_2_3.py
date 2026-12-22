"""Regression tests for Audit Phase 2 & Phase 3 (ARCHITECTURE_AUDIT_2026-12-21)."""

from __future__ import annotations

from datetime import date

from parashar.astrocore.evidence import compute_tri_dasha_activation
from parashar.astrocore.yearly_narrative import enrich_yearly_outlook_with_narratives
from parashar.knowledge.schema import (
    TIER_DEMOTION_NO_SME,
    Rule,
    apply_tier_gate,
    is_scoring_eligible,
)


def _dummy_rule(
    rid: str,
    *,
    tier: str = "A",
    reference: str = "Ch. 24, v. 12",
    sme_reviewed: bool = False,
    review_status: str = "",
    sme_reviewer: str = "",
    sme_qualification: str = "",
    sme_review_date: str = "",
    sme_reviewed_version: str = "",
) -> Rule:
    prov: dict[str, str] = {
        "source_text": "BPHS",
        "reference": reference,
        "edition": "Santhanam",
        "school": "BPHS",
        "curator": "Curation Bot",
        "review_date": "2026-12-21",
        "rule_version": "1",
    }
    if sme_reviewer:
        prov["sme_reviewer"] = sme_reviewer
    if sme_qualification:
        prov["sme_qualification"] = sme_qualification
    if sme_review_date:
        prov["sme_review_date"] = sme_review_date
    if sme_reviewed_version:
        prov["sme_reviewed_version"] = sme_reviewed_version
    return Rule(
        id=rid,
        condition={"key": "lagna.sign", "op": "eq", "value": 1},
        slots=(),
        templates={"en": "Test rule.", "hi": "परीक्षण नियम।"},
        language_class="TENDENCY",
        provenance=prov,
        tier=tier,
        sme_reviewed=sme_reviewed,
        review_status=review_status,
    )


def test_strict_tier_a_gate_requires_verse_and_sme() -> None:
    r_no_sme = _dummy_rule("R-TEST-0001", reference="Ch. 24, v. 12", sme_reviewed=False)
    r_ok = _dummy_rule(
        "R-TEST-0002",
        reference="Ch. 24, v. 12",
        sme_reviewed=True,
        review_status="SME_APPROVED",
        sme_reviewer="Acharya V. Rao",
        sme_qualification="Jyotish Acharya",
        sme_review_date="2026-12-21",
        sme_reviewed_version="1",
    )

    # Default (require_sme=False) keeps verse-cited A for legacy loader compatibility
    default_gated = apply_tier_gate([r_no_sme, r_ok])
    assert default_gated[0].tier == "A"
    assert default_gated[1].tier == "A"

    # Strict mode (require_sme=True) matches bphs_gate policy
    strict_gated = apply_tier_gate([r_no_sme, r_ok], require_sme=True)
    assert strict_gated[0].tier == "B"
    assert TIER_DEMOTION_NO_SME in strict_gated[0].tier_demotion_reason
    assert strict_gated[1].tier == "A"
    assert not is_scoring_eligible(strict_gated[0])
    assert is_scoring_eligible(strict_gated[1])


def test_tri_dasha_handles_unavailable_cycles_and_computes_polarity() -> None:
    fn = {
        "JU": {"role": "YOGAKARAKA"},
        "SA": {"role": "MALEFIC"},
        "ME": {"role": "BENEFIC"},
    }
    sup = compute_tri_dasha_activation(
        lord="JU",
        primary_h=9,
        asc_sign=1,
        vim_lords=["JU", "ME", "JU"],
        active_yogini_lord="",  # unavailable (out of range)
        active_chara_sign=0,  # unavailable (out of range)
        relevant_planets=["JU", "ME"],
        fn=fn,
    )
    assert sup["yogini"] is None
    assert sup["chara"] is None
    assert sup["yogini_available"] is False
    assert sup["chara_available"] is False
    assert sup["weighted_activation"] == sup["vimshottari"]
    assert sup["polarity"] == "SUPPORTIVE"
    assert sup["support_evidence"] > sup["caution_evidence"]

    cau = compute_tri_dasha_activation(
        lord="JU",
        primary_h=9,
        asc_sign=1,
        vim_lords=["SA", "SA", "SA"],
        active_yogini_lord="SA",
        active_chara_sign=2,
        relevant_planets=["JU"],
        fn=fn,
        nb_map={"SA": {"is_debilitated": True, "has_neecha_bhanga": True}},
    )
    assert cau["polarity"] in ("CAUTIOUS", "MIXED")
    assert cau["cancellation_evidence"] > 0.0


def test_yearly_narrative_attaches_evidence_only_to_current_year() -> None:
    outlook = [
        {
            "year": 2025,
            "md": "JU",
            "ad": "ME",
            "pd": "JU",
            "ju_sign": 3,
            "sa_sign": 12,
            "ju_bav": 5,
            "sa_bav": 4,
            "sav_ju": 29,
            "sav_sa": 27,
        },
        {
            "year": 2026,
            "md": "JU",
            "ad": "ME",
            "pd": "KE",
            "ju_sign": 4,
            "sa_sign": 12,
            "ju_bav": 6,
            "sa_bav": 3,
            "sav_ju": 31,
            "sav_sa": 27,
        },
    ]
    ev = {
        "supporting_domains": ["career"],
        "caution_domains": ["health"],
        "ranked_rule_ids": ["R-BPHS-0001"],
    }
    enriched = enrich_yearly_outlook_with_narratives(
        outlook,
        current_year=2026,
        asc_sign=5,
        current_year_evidence=ev,
    )
    assert enriched[0]["snapshot_type"] == "MIDPOINT_JULY_1"
    assert "evidence_trace" not in enriched[0]
    assert "Evidence balance:" not in enriched[0]["narrative"]["en"]
    assert enriched[1]["evidence_trace"] == ev
    assert "Evidence balance:" in enriched[1]["narrative"]["en"]
    assert "साक्ष्य संतुलन:" in enriched[1]["narrative"]["hi"]


def test_yearly_narrative_age_aware_and_no_duplicate_remedies() -> None:
    entry = {
        "year": 2027,
        "md": "JU",
        "ad": "ME",
        "pd": "SA",
        "ju_sign": 5,
        "sa_sign": 1,
        "ju_bav": 4,
        "sa_bav": 4,
        "sav_ju": 27,
        "sav_sa": 31,
    }
    planets = [
        {"id": "JU", "house_whole": 6, "dignity": "DEBILITATED", "retrograde": True},
        {"id": "ME", "house_whole": 12, "dignity": "", "retrograde": False},
    ]

    # Youth (age 17) activating Leo Lagna + H5/H8/H9 -> must talk about OWN studies, NOT children
    youth = enrich_yearly_outlook_with_narratives(
        [entry], current_year=2027, asc_sign=5, planets=planets, birth_date=date(2010, 3, 15)
    )[0]
    assert youth["life_stage"] == "youth"
    assert youth["age_at_year"] == 17
    assert "children" not in youth["narrative"]["en"].lower()
    assert "बच्चों" not in youth["narrative"]["hi"]
    assert (
        "studies" in youth["narrative"]["en"].lower() or "study" in youth["narrative"]["en"].lower()
    )
    # Health prediction must be omitted when health_domain_evidence is not supplied
    assert "Health-domain timing" not in youth["narrative"]["en"]

    # Exact birth_date boundary on July 1: born Oct 15, 1992 -> on 2027-07-01 age is 34 (early_adult), not 35
    boundary = enrich_yearly_outlook_with_narratives(
        [entry], current_year=2027, asc_sign=5, planets=planets, birth_date=date(1992, 10, 15)
    )[0]
    assert boundary["age_at_year"] == 34
    assert boundary["life_stage"] == "early_adult"

    # Unknown age must return "unknown", not "midlife"
    unk = enrich_yearly_outlook_with_narratives([entry], current_year=2027, asc_sign=5)[0]
    assert unk["life_stage"] == "unknown"

    # Missing BAV/SAV must NOT fabricate defaults 4 / 28
    no_av = enrich_yearly_outlook_with_narratives(
        [{"year": 2027, "md": "JU", "ad": "ME", "pd": "SA", "ju_sign": 5, "sa_sign": 1}],
        current_year=2027,
        asc_sign=5,
        planets=planets,
        birth_date=date(1985, 7, 4),
    )[0]
    assert "BAV" not in no_av["narrative"]["en"]
    assert "SAV" not in no_av["narrative"]["en"]

    # Midlife (age 41 on July 1, 2027 for July 4, 1985 birth) + explicit health_domain_evidence
    midlife = enrich_yearly_outlook_with_narratives(
        [entry],
        current_year=2027,
        asc_sign=5,
        planets=planets,
        birth_date=date(1985, 7, 4),
        health_domain_evidence={
            "timing_polarity": "MIXED",
            "support_evidence": 0.42,
            "caution_evidence": 0.60,
        },
    )[0]
    assert midlife["life_stage"] == "midlife"
    assert midlife["age_at_year"] == 41
    assert "Health-domain timing" in midlife["narrative"]["en"]
    assert "((" not in midlife["narrative"]["hi"]
    assert "))" not in midlife["narrative"]["hi"]
    for sol in midlife["solutions"]["en"]:
        assert sol not in midlife["narrative"]["en"]
    for sol in midlife["solutions"]["hi"]:
        assert sol not in midlife["narrative"]["hi"]

    # Senior (age 67) -> no school/college exams
    senior = enrich_yearly_outlook_with_narratives(
        [entry], current_year=2027, asc_sign=5, planets=planets, birth_date=date(1960, 1, 1)
    )[0]
    assert senior["life_stage"] == "senior"
    assert "retirement" in senior["narrative"]["en"].lower()
    assert "))" not in senior["narrative"]["en"]
