"""Targeted regression tests for post-implementation independent audit remediation."""

from __future__ import annotations

from datetime import UTC, datetime
import json
from pathlib import Path

from parashar.astrocore.evidence import compute_domain_vectors, compute_tri_dasha_activation
from parashar.knowledge.bphs_gate import is_sme_reviewed
from parashar.knowledge.corpus import DEFAULT_REGISTRY, evaluate_scoring_eligible_rules
from parashar.knowledge.schema import (
    Rule,
    apply_tier_gate,
    is_rule_sme_approved,
    is_scoring_eligible,
    parse_rule,
)


def _rule(
    rid: str,
    *,
    tier: str = "A",
    reference: str = "Ch. 24, v. 12",
    sme_reviewed: bool = False,
    review_status: str = "",
    curator: str = "Curation Staff",
    review_date: str = "2026-12-21",
    sme_reviewer: str = "",
    sme_qualification: str = "",
    sme_review_date: str = "",
    sme_reviewed_version: str = "",
    rule_version: str = "1",
) -> Rule:
    prov: dict[str, str] = {
        "source_text": "BPHS",
        "reference": reference,
        "edition": "Santhanam",
        "school": "BPHS",
        "curator": curator,
        "review_date": review_date,
        "rule_version": rule_version,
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
        templates={"en": "Grounded rule.", "hi": "नियम।"},
        language_class="TENDENCY",
        provenance=prov,
        tier=tier,
        sme_reviewed=sme_reviewed,
        review_status=review_status,
    )


def _valid_sme_kwargs() -> dict[str, object]:
    return {
        "sme_reviewed": True,
        "review_status": "SME_APPROVED",
        "sme_reviewer": "Acharya V. Rao",
        "sme_qualification": "Jyotish Acharya, PhD",
        "sme_review_date": "2026-12-21",
        "sme_reviewed_version": "1",
        "rule_version": "1",
    }


def test_strict_eligibility_rejects_curator_generic_status_and_incomplete_provenance() -> None:
    # 1. Curator alone must NEVER substitute for sme_reviewer
    r_curator_only = _rule(
        "R-TEST-0001",
        sme_reviewed=True,
        review_status="SME_APPROVED",
        curator="Acharya V. Rao",
        sme_qualification="Jyotish Acharya",
        sme_review_date="2026-12-21",
        sme_reviewed_version="1",
    )
    # 2. Generic status APPROVED / REVIEWED without SME_APPROVED must fail
    r_generic_approved = _rule(
        "R-TEST-0002", **{**_valid_sme_kwargs(), "review_status": "APPROVED"}
    )  # type: ignore[arg-type]
    r_generic_reviewed = _rule(
        "R-TEST-0003", **{**_valid_sme_kwargs(), "review_status": "REVIEWED"}
    )  # type: ignore[arg-type]
    # 3. Missing sme_reviewed=True even with SME_APPROVED status must fail
    r_no_flag = _rule("R-TEST-0004", **{**_valid_sme_kwargs(), "sme_reviewed": False})  # type: ignore[arg-type]
    # 4. Placeholder reviewer or missing qualification must fail
    r_placeholder = _rule("R-TEST-0005", **{**_valid_sme_kwargs(), "sme_reviewer": "test"})  # type: ignore[arg-type]
    r_no_qual = _rule("R-TEST-0006", **{**_valid_sme_kwargs(), "sme_qualification": ""})  # type: ignore[arg-type]
    # 5. Missing or invalid ISO sme_review_date must fail (even if curator review_date is valid)
    r_no_date = _rule("R-TEST-0007", **{**_valid_sme_kwargs(), "sme_review_date": ""})  # type: ignore[arg-type]
    r_bad_date = _rule("R-TEST-0008", **{**_valid_sme_kwargs(), "sme_review_date": "21-12-2026"})  # type: ignore[arg-type]
    # 6. Missing or mismatched sme_reviewed_version must fail
    r_no_ver = _rule("R-TEST-0009", **{**_valid_sme_kwargs(), "sme_reviewed_version": ""})  # type: ignore[arg-type]
    r_mismatch_ver = _rule(
        "R-TEST-0010", **{**_valid_sme_kwargs(), "sme_reviewed_version": "2", "rule_version": "1"}
    )  # type: ignore[arg-type]
    # 7. Verse-cited without SME approval must fail
    r_verse_no_sme = _rule("R-TEST-0011", reference="Ch. 24, v. 12", sme_reviewed=False)

    for bad in (
        r_curator_only,
        r_generic_approved,
        r_generic_reviewed,
        r_no_flag,
        r_placeholder,
        r_no_qual,
        r_no_date,
        r_bad_date,
        r_no_ver,
        r_mismatch_ver,
        r_verse_no_sme,
    ):
        assert not is_rule_sme_approved(bad), f"Expected reject for {bad.id}"
        gated = apply_tier_gate([bad], require_sme=True)[0]
        assert not is_scoring_eligible(gated), f"Expected ineligible for {bad.id}"

    # Positive: complete SME provenance + verse locator passes
    r_valid = _rule("R-TEST-0012", reference="Ch. 24, v. 12", **_valid_sme_kwargs())  # type: ignore[arg-type]
    assert is_rule_sme_approved(r_valid)
    assert is_scoring_eligible(apply_tier_gate([r_valid], require_sme=True)[0])

    # bphs_gate parity (positive & negative)
    assert not is_sme_reviewed(
        {
            "sme_reviewed": True,
            "review_status": "SME_APPROVED",
            "provenance": {
                "curator": "Acharya V. Rao",
                "sme_qualification": "Jyotish Acharya",
                "sme_review_date": "2026-12-21",
                "sme_reviewed_version": "1",
            },
        }
    )
    assert is_sme_reviewed(
        {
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


def test_production_scoring_path_fails_closed_for_non_sme_rules() -> None:
    facts = {"lagna.sign": 1}
    non_sme = _rule("R-TEST-0020", reference="Ch. 24, v. 12", sme_reviewed=False)
    curator_only = _rule(
        "R-TEST-0021",
        sme_reviewed=True,
        review_status="SME_APPROVED",
        curator="Acharya V. Rao",
        sme_qualification="Jyotish Acharya",
        sme_review_date="2026-12-21",
        sme_reviewed_version="1",
    )
    assert evaluate_scoring_eligible_rules(facts, rules_override=[non_sme, curator_only]) == []

    # Real curated corpus currently has 0 SME-approved Tier-A rules -> must fail closed to []
    assert evaluate_scoring_eligible_rules(facts) == []

    # Only an explicitly SME-approved rule with complete provenance passes
    valid = _rule("R-TEST-0022", reference="Ch. 24, v. 12", **_valid_sme_kwargs())  # type: ignore[arg-type]
    res = evaluate_scoring_eligible_rules(facts, rules_override=[non_sme, curator_only, valid])
    assert [r["rule_id"] for r in res] == ["R-TEST-0022"]


def test_parse_rule_rejects_malformed_boolean_sme_reviewed() -> None:
    facts = {"lagna.sign": 1}
    base_prov = {
        "source_text": "BPHS",
        "reference": "Ch. 24, v. 12",
        "edition": "Santhanam",
        "school": "BPHS",
        "curator": "Curation Staff",
        "review_date": "2026-12-21",
        "rule_version": "1",
        "sme_reviewer": "Acharya V. Rao",
        "sme_qualification": "Jyotish Acharya",
        "sme_review_date": "2026-12-21",
        "sme_reviewed_version": "1",
    }
    for bad_bool in ("false", "true", 1, 0, None):
        raw = {
            "id": "R-TEST-0099",
            "condition": {"key": "lagna.sign", "op": "eq", "value": 1},
            "slots": [],
            "templates": {"en": "Test rule.", "hi": "नियम।"},
            "language_class": "TENDENCY",
            "provenance": dict(base_prov),
            "tier": "A",
            "sme_reviewed": bad_bool,
            "review_status": "SME_APPROVED",
        }
        parsed = parse_rule(raw, DEFAULT_REGISTRY)
        assert parsed.sme_reviewed is False
        assert evaluate_scoring_eligible_rules(facts, rules_override=[parsed]) == []

    good_raw = {
        "id": "R-TEST-0100",
        "condition": {"key": "lagna.sign", "op": "eq", "value": 1},
        "slots": [],
        "templates": {"en": "Test rule.", "hi": "नियम।"},
        "language_class": "TENDENCY",
        "provenance": dict(base_prov),
        "tier": "A",
        "sme_reviewed": True,
        "review_status": "SME_APPROVED",
    }
    good_parsed = parse_rule(good_raw, DEFAULT_REGISTRY)
    assert good_parsed.sme_reviewed is True
    assert [r["rule_id"] for r in evaluate_scoring_eligible_rules(facts, rules_override=[good_parsed])] == [
        "R-TEST-0100"
    ]


def test_dasha_parser_reads_frozen_flattened_periods() -> None:
    from validation_suite.run_validation import _find_active_md_ad

    frozen_path = (
        Path(__file__).resolve().parents[1]
        / "validation_suite"
        / "prediction_outputs_frozen"
        / "ADB-OBAMA-1961.json"
    )
    snap = json.loads(frozen_path.read_text(encoding="utf-8"))
    d_ang = snap["data"]["kundali_angular"]["dasha"]
    d_bhb = snap["data"]["kundali_bhayat_bhabhog"]["dasha"]
    target = datetime(2009, 1, 20, 12, 0, tzinfo=UTC)
    md1, ad1 = _find_active_md_ad(d_ang, target)
    md2, ad2 = _find_active_md_ad(d_bhb, target)
    assert md1 is not None and ad1 is not None
    assert md2 is not None and ad2 is not None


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
        {"id": "BADHI", "houses": [2], "planets": ["JU"], "formed": True},
        {"id": "AMALA_YOGA", "houses": [10], "planets": ["JU"], "formed": True},
        {"id": "RAJA_FAKE", "houses": [10], "planets": ["MA"], "formed": True},
        {"id": "RAJA_SU_MA_UNFORMED", "houses": [10], "planets": ["MA"], "formed": False},
        {"id": "RAJA_SU_MA_MISSING", "houses": [10], "planets": ["MA"]},
        {"id": "RAJA_SU_MA_NONE", "houses": [10], "planets": ["MA"], "formed": None},
        {"id": "AMALA", "houses": [10], "planets": ["JU"], "formed": True},
        {"id": "DHANA_SU_JU", "houses": [2], "planets": ["JU"], "formed": True},
        {"id": "MAHAPURUSHA_VE", "houses": [7], "planets": ["VE"], "formed": True},
        {"id": "BUDHADITYA", "houses": [5], "planets": ["ME"], "formed": True},
        {"id": "VIPARITA_SA", "houses": [6], "planets": ["SA"], "formed": True},
    ]

    expected = {
        "career": ((10, 9, 11), 10, ["AMALA"]),
        "wealth": ((2, 11, 5), 2, ["DHANA_SU_JU"]),
        "relationships": ((7, 5, 11), 9, ["MAHAPURUSHA_VE"]),
        "education": ((5, 4, 9), 24, ["BUDHADITYA"]),
        "health": ((1, 6, 8), 30, ["VIPARITA_SA"]),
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

    # Unverified yogas (False, missing, None) must NOT increase any domain's numerical score
    base_career = compute_domain_vectors(
        domain_key="career",
        houses=(10, 9, 11),
        varga_div=10,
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
        yogas=[],
        gender="M",
    )
    unverified_career = compute_domain_vectors(
        domain_key="career",
        houses=(10, 9, 11),
        varga_div=10,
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
        yogas=[
            {"id": "AMALA", "formed": False},
            {"id": "AMALA"},
            {"id": "AMALA", "formed": None},
            {"id": "AMALA_YOGA", "formed": True},
            {"id": "RAJA_FAKE", "formed": True},
            {"id": "BADHI", "formed": True},
        ],
        gender="M",
    )
    assert unverified_career["matched_yoga_ids"] == []
    assert unverified_career["natal_index"] == base_career["natal_index"]
