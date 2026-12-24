"""Strict V6 regression tests for the BPHS Dasha passage register & 19-sheet Excel tracker."""

from __future__ import annotations

import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

from parashar.contracts.zodiac import DASHA_ORDER
from parashar.knowledge.bphs_dasha_loader import (
    get_ad_pd_passage,
    get_mahadasha_passage,
    get_md_ad_passage,
    load_dasha_register,
    register_summary,
    resolve_dasha_lagna_scenario,
)


def test_zero_empty_missing_verse_or_duplicate_mahadashas() -> None:
    reg = load_dasha_register()
    meta = reg["meta"]
    assert meta["total_passages"] == 171
    assert meta["non_empty_excerpts"] == 171
    assert meta["empty_excerpts"] == 0
    assert meta["with_verse_start"] == 171
    assert meta["missing_verse_start"] == 0
    assert meta["expert_approved"] == 0
    assert meta["scoring_eligible"] == 0

    md_excerpts = set()
    for p in reg["passages"]:
        assert p["excerpt"].strip(), f"Empty excerpt: {p['passage_id']}"
        assert p["verse_start"] is not None, f"Missing verse_start: {p['passage_id']}"
        assert p["scoring_eligibility"] is False
        assert p["expert_review_status"] == "NOT_REVIEWED"
        assert p["overall_status"] == "BLUE"
        if p["scope"] == "MD_ONLY":
            assert p["excerpt"] not in md_excerpts, f"Duplicate MD fallback: {p['passage_id']}"
            md_excerpts.add(p["excerpt"])
    assert len(md_excerpts) == 9


def test_mandatory_regression_cases() -> None:
    ra_ra = get_md_ad_passage("RA", "RA")
    assert ra_ra is not None
    assert (ra_ra["chapter"], ra_ra["verse_start"], ra_ra["verse_end"]) == (55, 1, 7)

    ra_ju = get_md_ad_passage("RA", "JU")
    assert ra_ju is not None
    assert (ra_ju["chapter"], ra_ju["verse_start"], ra_ju["verse_end"]) == (55, 8, 20)

    ju_ve = get_ad_pd_passage("JU", "VE")
    assert ju_ve is not None
    assert (ju_ve["chapter"], ju_ve["verse_start"]) == (61, 42)
    assert "learning" in ju_ve["excerpt"].lower()

    for md in DASHA_ORDER:
        p = get_mahadasha_passage(md)
        assert p is not None and p["chapter"] == 47
        assert "karaka dasha" not in p["excerpt"].lower()


def test_all_8748_scenarios_and_excel_rows() -> None:
    seen = 0
    for md in DASHA_ORDER:
        for ad in DASHA_ORDER:
            for pd in DASHA_ORDER:
                for lagna in range(1, 13):
                    s = resolve_dasha_lagna_scenario(md, ad, pd, lagna)
                    assert len(s["passage_ids"]) == 3
                    seen += 1
    assert seen == 8748
    assert register_summary()["lagna_scenarios"] == 8748

    xlsx = Path("docs/DASHA_KNOWLEDGE_MASTER_TRACKER.xlsx")
    with zipfile.ZipFile(xlsx) as zf:
        # Sheet 7 is 07_Lagna_8748 -> 1 header + 8,748 data rows = 8,749
        root = ET.fromstring(zf.read("xl/worksheets/sheet7.xml"))
        ns = {"s": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
        rows = root.findall(".//s:sheetData/s:row", ns)
        assert len(rows) == 8749, f"Expected 8749 rows in 07_Lagna_8748, got {len(rows)}"
