"""Dedicated narrative quality, vocabulary, and evidence-grounding test suite."""

from __future__ import annotations

from datetime import date

from parashar.astrocore.jyotish_vocab import (
    ALL_VOCAB,
    DOMAIN_VOCAB,
    PLANETARY_VOCAB,
    TIMING_VOCAB,
    VOCAB_VERSION,
)
from parashar.astrocore.yearly_narrative import (
    build_yearly_narrative,
    enrich_yearly_outlook_with_narratives,
)

_FORBIDDEN_COLLOQUIALISMS = (
    "burn stress",
    "steady habits turn opportunities into results",
    "personal contacts bring gains",
    "keep finances clear",
    "plans move forward best when kept simple",
    "**",
    "、",
)


def test_jyotish_vocab_library_complete_and_bilingual() -> None:
    assert VOCAB_VERSION == "1.0.0"
    assert len(PLANETARY_VOCAB) >= 12
    assert len(TIMING_VOCAB) >= 6
    assert len(DOMAIN_VOCAB) >= 10
    for key, entry in ALL_VOCAB.items():
        assert entry.id == key
        assert entry.en.strip()
        assert entry.hi.strip()
        assert entry.meaning.strip()
        assert entry.usage_condition.strip()


def test_narrative_professional_tone_no_colloquialisms_and_separated_guidance() -> None:
    planets = [
        {"id": "JU", "house_whole": 6, "dignity": "DEBILITATED", "retrograde": True},
        {"id": "ME", "house_whole": 12, "dignity": "", "retrograde": False},
        {"id": "VE", "house_whole": 10, "dignity": "OWN", "retrograde": False},
    ]
    outlook = [
        {
            "year": 2026,
            "md": "JU",
            "ad": "ME",
            "pd": "JU",
            "ju_sign": 3,
            "sa_sign": 12,
            "ju_bav": 5,
            "sa_bav": 4,
            "ju_sav": 29,
            "sa_sav": 33,
        },
        {
            "year": 2027,
            "md": "JU",
            "ad": "VE",
            "pd": "SA",
            "ju_sign": 5,
            "sa_sign": 1,
            "ju_bav": 4,
            "sa_bav": 4,
            "ju_sav": 27,
            "sa_sav": 31,
        },
    ]
    res = enrich_yearly_outlook_with_narratives(
        outlook,
        current_year=2026,
        asc_sign=5,
        planets=planets,
        birth_date=date(1985, 7, 4),
        health_domain_evidence={
            "timing_polarity": "CAUTIOUS",
            "support_evidence": 0.35,
            "caution_evidence": 0.65,
        },
    )
    for yr_item in res:
        en_low = yr_item["narrative"]["en"].lower()
        hi_txt = yr_item["narrative"]["hi"]
        for bad in _FORBIDDEN_COLLOQUIALISMS:
            assert bad not in en_low, f"Found forbidden phrase {bad!r} in EN"
            assert bad not in hi_txt, f"Found forbidden phrase {bad!r} in HI"
        assert yr_item["practical_guidance"]["en"]
        assert yr_item["practical_guidance"]["hi"]
        assert yr_item["traditional_upaya"]["optional"] is True
        assert yr_item["interpretation_disclaimer"]["en"]
        assert yr_item["interpretation_disclaimer"]["hi"]
        assert yr_item["vocab_version"] == VOCAB_VERSION

    # Dasha & transit transition recorded in 2027 vs 2026
    assert "Antardasha transitions to Venus" in res[1]["narrative"]["en"]
    assert "Jupiter transits into Leo" in res[1]["narrative"]["en"]


def test_narrative_reproducible_and_handles_missing_evidence() -> None:
    entry = {"year": 2028, "md": "SA", "ad": "SU", "pd": "MO", "ju_sign": 6, "sa_sign": 1}
    a = build_yearly_narrative(entry, current_year=2028, asc_sign=5)
    b = build_yearly_narrative(entry, current_year=2028, asc_sign=5)
    assert a == b
    assert a["life_stage"] == "unknown"
    assert "BAV" not in a["narrative"]["en"]
    assert "Health-domain timing" not in a["narrative"]["en"]
    assert "incomplete" in a["narrative"]["en"].lower()
