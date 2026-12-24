"""Verification tests for the permanent BPHS Dasha passage register and all 8,748 scenarios."""

from __future__ import annotations

from parashar.contracts.zodiac import DASHA_ORDER
from parashar.knowledge.bphs_dasha_loader import (
    get_ad_pd_passage,
    get_mahadasha_passage,
    get_md_ad_passage,
    load_dasha_register,
    register_summary,
    resolve_dasha_lagna_scenario,
)


def test_register_integrity_and_safety_gates() -> None:
    reg = load_dasha_register()
    meta = reg["meta"]
    assert meta["total_passages"] == 171
    assert meta["md_count"] == 9
    assert meta["md_ad_count"] == 81
    assert meta["ad_pd_count"] == 81
    assert meta["expert_approved"] == 0
    assert meta["scoring_eligible"] == 0

    for p in reg["passages"]:
        assert p["scoring_eligibility"] is False
        assert p["expert_review_status"] == "NOT_REVIEWED"
        assert p["overall_status"] != "GREEN"

    for md in DASHA_ORDER:
        assert get_mahadasha_passage(md) is not None
        for ad in DASHA_ORDER:
            assert get_md_ad_passage(md, ad) is not None
            assert get_ad_pd_passage(md, ad) is not None


def test_all_8748_dasha_lagna_scenarios_resolve() -> None:
    seen = 0
    for md in DASHA_ORDER:
        for ad in DASHA_ORDER:
            for pd in DASHA_ORDER:
                for lagna in range(1, 13):
                    s = resolve_dasha_lagna_scenario(md, ad, pd, lagna)
                    assert len(s["passage_ids"]) == 3
                    assert s["scoring_eligibility"] is False
                    seen += 1
    assert seen == 8748
    assert register_summary()["lagna_scenarios"] == 8748
