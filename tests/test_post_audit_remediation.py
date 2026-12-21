"""Targeted regression tests for post-implementation independent audit remediation."""

from __future__ import annotations

from parashar.astrocore.evidence import compute_domain_vectors, compute_tri_dasha_activation
from parashar.knowledge.bphs_gate import is_sme_reviewed
from parashar.knowledge.corpus import evaluate_scoring_eligible_rules
from parashar.knowledge.schema import (
    Rule,
    apply_tier_gate,
    is_rule_sme_approved,
    is_scoring_eligible,
)


def _rule(
    rid: str,
    *,
    tier: str = "A",
    reference: str = "Ch. 24, v. 12",
    sme_reviewed: bool = False,
    review_status: str = "",
    curator: str = "Dr. Sharma (Jyotish SME)",
    review_date: str = "2026-12-21",
) -> Rule:
    return Rule(
        id=rid,
        condition={"key": "lagna.sign", "op": "eq", "value": 1},
        slots=(),
        templates={"en": "Grounded rule.", "hi": "नियम।"},
        language_class="TENDENCY",
        provenance={
            "source_text": "BPHS",
            "reference": reference,
            "edition": "Santhanam",
            "school": "BPHS",
            "curator": curator,
            "review_date": review_date,
            "rule_version": "1",
        },
        tier=tier,
        sme_reviewed=sme_reviewed,
        review_status=review_status,
    )


def test_strict_eligibility_rejects_generic_status_and_placeholder_reviewer() -> None:
    r_generic_approved = _rule("R-TEST-0001", review_status="APPROVED")
    r_generic_reviewed = _rule("R-TEST-0002", review_status="REVIEWED")
    r_placeholder = _rule("R-TEST-0003", sme_reviewed=True, curator="test")
    r_no_date = _rule("R-TEST-0004", sme_reviewed=True, review_date="")
    r_verse_no_sme = _rule("R-TEST-0005", reference="Ch. 24, v. 12", sme_reviewed=False)
    r_valid = _rule(
        "R-TEST-0006",
        reference="Ch. 24, v. 12",
        sme_reviewed=True,
        review_status="SME_APPROVED",
        curator="Acharya V. Rao",
        review_date="2026-12-21",
    )

    for bad in (r_generic_approved, r_generic_reviewed, r_placeholder, r_no_date, r_verse_no_sme):
        assert not is_rule_sme_approved(bad)
        gated = apply_tier_gate([bad], require_sme=True)[0]
        assert not is_scoring_eligible(gated)

    assert is_rule_sme_approved(r_valid)
    assert is_scoring_eligible(apply_tier_gate([r_valid], require_sme=True)[0])

    # bphs_gate parity
    assert not is_sme_reviewed(
        {
            "review_status": "APPROVED",
            "provenance": {"curator": "Dr. Sharma", "review_date": "2026-12-21"},
        }
    )
    assert not is_sme_reviewed(
        {"sme_reviewed": True, "provenance": {"curator": "auto", "review_date": "2026-12-21"}}
    )
    assert is_sme_reviewed(
        {
            "sme_reviewed": True,
            "provenance": {"sme_reviewer": "Acharya V. Rao", "review_date": "2026-12-21"},
        }
    )


def test_production_scoring_path_fails_closed_for_non_sme_rules() -> None:
    facts = {"lagna.sign": 1}
    non_sme = _rule("R-TEST-0010", reference="Ch. 24, v. 12", sme_reviewed=False)
    assert evaluate_scoring_eligible_rules(facts, rules_override=[non_sme]) == []

    # Real curated corpus currently has 0 SME-approved Tier-A rules -> must fail closed to []
    assert evaluate_scoring_eligible_rules(facts) == []

    # Only an explicitly SME-approved rule with non-placeholder reviewer passes
    valid = _rule(
        "R-TEST-0011",
        reference="Ch. 24, v. 12",
        sme_reviewed=True,
        curator="Acharya V. Rao",
        review_date="2026-12-21",
    )
    res = evaluate_scoring_eligible_rules(facts, rules_override=[non_sme, valid])
    assert [r["rule_id"] for r in res] == ["R-TEST-0011"]


def test_polarity_yogini_weight_chara_excluded_and_scoped_neecha_bhanga() -> None:
    fn = {
        "JU": {"role": "YOGAKARAKA"},
        "VE": {"role": "BENEFIC"},
        "SA": {"role": "MALEFIC"},
        "ME": {"role": "NEUTRAL"},
    }
    # Supportive (all benefics + benefic Yogini)
    sup = compute_tri_dasha_activation(
        lord="JU",
        primary_h=9,
        asc_sign=1,
        vim_lords=["JU", "VE", "JU"],
        active_yogini_lord="VE",
        active_chara_sign=9,
        relevant_planets=["JU", "VE"],
        fn=fn,
    )
    assert sup["polarity"] == "SUPPORTIVE"
    assert sup["polarity_breakdown"]["chara_contributes_to_polarity"] is False
    assert sup["polarity_breakdown"]["vimshottari_weight"] == 0.85
    assert sup["polarity_breakdown"]["yogini_polarity"]["weight"] == 0.15
    assert sup["polarity_breakdown"]["cancellation_sources"] == []

    # Changing Yogini from benefic VE to malefic SA must lower net_polarity
    with_mal_yog = compute_tri_dasha_activation(
        lord="JU",
        primary_h=9,
        asc_sign=1,
        vim_lords=["JU", "VE", "JU"],
        active_yogini_lord="SA",
        active_chara_sign=9,
        relevant_planets=["JU", "VE"],
        fn=fn,
    )
    assert with_mal_yog["net_polarity"] < sup["net_polarity"]

    # Adverse (malefic MD/AD/PD + malefic Yogini)
    adv = compute_tri_dasha_activation(
        lord="JU",
        primary_h=9,
        asc_sign=1,
        vim_lords=["SA", "SA", "SA"],
        active_yogini_lord="SA",
        active_chara_sign=2,
        relevant_planets=["JU"],
        fn=fn,
    )
    assert adv["polarity"] == "CAUTIOUS"

    # Mixed
    mix = compute_tri_dasha_activation(
        lord="JU",
        primary_h=9,
        asc_sign=1,
        vim_lords=["ME", "ME", "SA"],
        active_yogini_lord="ME",
        active_chara_sign=9,
        relevant_planets=["JU"],
        fn=fn,
    )
    assert mix["polarity"] == "MIXED"

    # Scoped Neecha Bhanga: cancels debility on SA itself, NOT combustion or malefic role
    nb = compute_tri_dasha_activation(
        lord="JU",
        primary_h=9,
        asc_sign=1,
        vim_lords=["SA", "VE", "ME"],
        active_yogini_lord="",
        active_chara_sign=0,
        relevant_planets=["JU"],
        fn=fn,
        nb_map={"SA": {"is_debilitated": True, "has_neecha_bhanga": True}},
        combust_map={"SA": {"severity": 0.6}},
    )
    assert nb["polarity_breakdown"]["cancellation_sources"] == ["NEECHA_BHANGA_SA"]
    assert nb["polarity_breakdown"]["cancellation_scope"] == "DEBILITY_ONLY_ON_SAME_PLANET"
    assert nb["effective_caution"] < nb["caution_evidence"]


def test_domain_yoga_matching_rejects_overlap_and_unformed() -> None:
    planets = [
        {
            "id": "SU",
            "sign": 1,
            "house_whole": 1,
            "dignity": "EXALTED",
            "longitude": 10.0,
            "retrograde": False,
            "vargottama": False,
        },
        {
            "id": "MO",
            "sign": 2,
            "house_whole": 2,
            "dignity": "EXALTED",
            "longitude": 35.0,
            "retrograde": False,
            "vargottama": False,
        },
        {
            "id": "MA",
            "sign": 10,
            "house_whole": 10,
            "dignity": "EXALTED",
            "longitude": 280.0,
            "retrograde": False,
            "vargottama": False,
        },
        {
            "id": "ME",
            "sign": 6,
            "house_whole": 6,
            "dignity": "EXALTED",
            "longitude": 160.0,
            "retrograde": False,
            "vargottama": False,
        },
        {
            "id": "JU",
            "sign": 4,
            "house_whole": 4,
            "dignity": "EXALTED",
            "longitude": 95.0,
            "retrograde": False,
            "vargottama": False,
        },
        {
            "id": "VE",
            "sign": 12,
            "house_whole": 12,
            "dignity": "EXALTED",
            "longitude": 355.0,
            "retrograde": False,
            "vargottama": False,
        },
        {
            "id": "SA",
            "sign": 7,
            "house_whole": 7,
            "dignity": "EXALTED",
            "longitude": 200.0,
            "retrograde": False,
            "vargottama": False,
        },
    ]
    sb = {
        p["id"]: {
            "ratio": 1.1,
            "total_virupas": 360.0,
            "required_rupas": 5.0,
            "shadbala_rupas": 6.5,
            "sthana": 150.0,
            "dig": 30.0,
            "kala": 100.0,
            "chesta": 30.0,
            "naisargika": 30.0,
            "drik": 10.0,
        }
        for p in planets
    }
    fn = {p["id"]: {"role": "BENEFIC"} for p in planets}
    ak = {"sav": [28] * 12}
    sens = {"gandanta": [], "mrityu_bhaga": []}
    combust = {p["id"]: {"severity": 0.0} for p in planets}
    kartari = {h: {"papakartari": False, "papa_severity": 0.0} for h in range(1, 13)}
    nb = {p["id"]: {"is_debilitated": False, "has_neecha_bhanga": False} for p in planets}

    yogas = [
        {"id": "UNRELATED_TEST_YOGA", "houses": [10], "planets": ["SA", "SU"], "formed": True},
        {"id": "RAJA_YOGA_UNFORMED", "houses": [10], "planets": ["MA"], "formed": False},
        {"id": "AMALA_YOGA", "houses": [10], "planets": ["JU"], "formed": True},
        {"id": "DHANA_YOGA", "houses": [2], "planets": ["JU"], "formed": True},
        {"id": "MALAVYA_YOGA", "houses": [7], "planets": ["VE"], "formed": True},
        {"id": "SARASWATI_YOGA", "houses": [5], "planets": ["ME"], "formed": True},
        {"id": "HARSHA_YOGA", "houses": [6], "planets": ["ME"], "formed": True},
    ]

    expected = {
        "career": ((10, 9, 11), 10, ["AMALA_YOGA"]),
        "wealth": ((2, 11, 5), 2, ["DHANA_YOGA"]),
        "relationships": ((7, 5, 11), 9, ["MALAVYA_YOGA"]),
        "education": ((5, 4, 9), 24, ["SARASWATI_YOGA"]),
        "health": ((1, 6, 8), 30, ["HARSHA_YOGA"]),
    }
    for dom, (houses, div, exp_ids) in expected.items():
        vec = compute_domain_vectors(
            domain_key=dom,
            houses=houses,
            varga_div=div,
            k_planets=planets,
            asc_lon=1.0,
            asc_sign=1,
            sb=sb,
            fn=fn,
            ak=ak,
            sens=sens,
            combust_map=combust,
            kartari_map=kartari,
            nb_map=nb,
            yogas=yogas,
            gender="M",
        )
        assert vec["matched_yoga_ids"] == exp_ids, f"{dom}: {vec['matched_yoga_ids']}"
        assert vec["yoga_relevance_model"] == "EXACT_DOMAIN_TOKEN_ALLOWLIST_V1"
