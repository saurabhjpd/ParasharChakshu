#!/usr/bin/env python3
"""Build V9A classical knowledge JSON files for BPHS Bhavas 1-6 (Ch. 12-17)
and House Lords 1-6 in Houses 1-12 (Ch. 24, v. 1-72).

Follows src/parashar/knowledge/classical/SCHEMA_V9_V11.md strictly.
All clauses and outcomes preserve expert_review_status="NOT_REVIEWED"
and scoring_eligibility=False. Deterministic death/medical diagnoses are
avoided in favor of safe, source-faithful classical phrasing.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "src" / "parashar" / "knowledge" / "classical"
BHAVA_DIR = OUT_DIR / "bhavas"
LORD_DIR = OUT_DIR / "house_lords"

BOOK = "Brihat Parashara Hora Shastra"
EDITION = "BPHS_SANTHANAM_S3_PDF"
URL = "https://vedic-astro.s3.amazonaws.com/books/bhrihat_parasara_hora_shastra.pdf"


def src(chapter: int, verse_start: int, verse_end: int) -> dict[str, Any]:
    return {
        "book": BOOK,
        "edition": EDITION,
        "url": URL,
        "chapter": chapter,
        "verse_start": verse_start,
        "verse_end": verse_end,
    }


def clause_src(chapter: int, verse_start: int, verse_end: int) -> dict[str, Any]:
    return {
        "book": BOOK,
        "edition": EDITION,
        "chapter": chapter,
        "verse_start": verse_start,
        "verse_end": verse_end,
    }


def leaf(
    cid: str,
    planet: str,
    attribute: str,
    operator: str,
    value: Any,
    reference: str = "LAGNA",
) -> dict[str, Any]:
    return {
        "condition_id": cid,
        "planet": planet,
        "reference": reference,
        "attribute": attribute,
        "operator": operator,
        "value": value,
    }


def outcome(
    clause_id: str,
    idx: int,
    domain: str,
    event: str,
    direction: str,
    en: str,
    hi: str,
    event_keys: list[str] | None = None,
) -> dict[str, Any]:
    assert direction in {"SUPPORT", "CAUTION"}, f"Invalid direction: {direction}"
    return {
        "outcome_id": f"{clause_id}-O{idx}",
        "clause_id": clause_id,
        "domain": domain,
        "event": event,
        "event_keys": event_keys or [],
        "direction": direction,
        "en": en,
        "hi": hi,
        "expert_review_status": "NOT_REVIEWED",
        "scoring_eligibility": False,
    }


def make_bhava_clause(
    house: int,
    num: int,
    chapter: int,
    v_start: int,
    v_end: int,
    conditions: dict[str, Any],
    outcomes_spec: list[tuple[str, str, str, str, str]],
    source_notes: str = "",
    ambiguities: list[str] | None = None,
    exceptions: list[dict[str, Any]] | None = None,
    cancellations: list[dict[str, Any]] | None = None,
    subject_planet: str | None = None,
    reference_frame: str = "FROM_LAGNA",
    unconditional: bool = False,
) -> dict[str, Any]:
    cid = f"V9-BHAVA-{house:02d}-C{num:02d}"
    return {
        "clause_id": cid,
        "parent_passage": f"BPHS-{chapter:03d}-BHAVA-{house:02d}",
        "source": clause_src(chapter, v_start, v_end),
        "category": "BHAVA",
        "period": {"md": None, "ad": None, "pd": None},
        "scope": "NATAL",
        "subject_house": house,
        "subject_planet": subject_planet,
        "reference_frame": reference_frame,
        "unconditional": unconditional,
        "conditions": conditions,
        "exceptions": exceptions or [],
        "cancellations": cancellations or [],
        "outcomes": [
            outcome(cid, i + 1, dom, evt, direc, en, hi)
            for i, (dom, evt, direc, en, hi) in enumerate(outcomes_spec)
        ],
        "source_notes": source_notes,
        "ambiguities": ambiguities or [],
        "expert_review_status": "NOT_REVIEWED",
        "scoring_eligibility": False,
        "status": "YELLOW",
    }


def make_lord_clause(
    lord: int,
    placed_house: int,
    verse: int,
    outcomes_spec: list[tuple[str, str, str, str, str]],
    source_notes: str = "",
    ambiguities: list[str] | None = None,
    exceptions: list[dict[str, Any]] | None = None,
    cancellations: list[dict[str, Any]] | None = None,
    extra_conditions: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    cid = f"V9-LORD-{lord:02d}-H{placed_house:02d}"
    lord_code = f"LORD_{lord:02d}"
    primary = leaf(f"{cid}-L1", lord_code, "HOUSE", "EQ", placed_house)
    conditions: dict[str, Any] = (
        {"all": [primary, *extra_conditions]} if extra_conditions else primary
    )
    return {
        "clause_id": cid,
        "parent_passage": f"BPHS-024-LORD-{lord:02d}",
        "source": clause_src(24, verse, verse),
        "category": "HOUSE_LORD",
        "period": {"md": None, "ad": None, "pd": None},
        "scope": "NATAL",
        "subject_house": placed_house,
        "subject_planet": lord_code,
        "reference_frame": "FROM_LAGNA",
        "unconditional": False,
        "conditions": conditions,
        "exceptions": exceptions or [],
        "cancellations": cancellations or [],
        "outcomes": [
            outcome(cid, i + 1, dom, evt, direc, en, hi)
            for i, (dom, evt, direc, en, hi) in enumerate(outcomes_spec)
        ],
        "source_notes": source_notes,
        "ambiguities": ambiguities or [],
        "expert_review_status": "NOT_REVIEWED",
        "scoring_eligibility": False,
        "status": "YELLOW",
    }


# ---------------------------------------------------------------------------
# BHAVA 01 — BPHS Ch. 12 (v. 1–15)
# ---------------------------------------------------------------------------
def build_bhava_01() -> dict[str, Any]:
    clauses = [
        make_bhava_clause(
            1, 1, 12, 1, 2,
            conditions={
                "any": [
                    leaf("V9-BHAVA-01-C01-L1", "LORD_01", "HOUSE", "IN", [6, 8, 12]),
                    leaf("V9-BHAVA-01-C01-L2", "LORD_01", "CONJUNCTION", "EQ", "MALEFIC"),
                ]
            },
            outcomes_spec=[
                (
                    "health", "physical_comfort_diminished", "CAUTION",
                    "Traditionally associated with reduced physical comfort or bodily ease when the Lagna lord occupies dusthana houses or joins a malefic.",
                    "लग्न स्वामी के दुस्थान भावों में स्थित होने या पाप ग्रह से युति होने पर पारंपरिक रूप से शारीरिक सुख में कमी का संकेत माना जाता है।",
                ),
            ],
            source_notes="BPHS Ch. 12 v.1-2: Lagna lord in 6th/8th/12th or conjunct malefic diminishes physical felicity.",
            subject_planet="LORD_01",
        ),
        make_bhava_clause(
            1, 2, 12, 1, 2,
            conditions=leaf("V9-BHAVA-01-C02-L1", "LORD_01", "HOUSE", "IN", [1, 4, 5, 7, 9, 10]),
            outcomes_spec=[
                (
                    "health", "physical_comfort_sustained", "SUPPORT",
                    "Indicates sustained physical comfort and bodily resilience when the Lagna lord occupies a kendra or trikona.",
                    "लग्न स्वामी के केंद्र या त्रिकोण भाव में स्थित होने पर निरंतर शारीरिक सुख और बेहतर स्वास्थ्य संबल का संकेत मिलता है।",
                ),
            ],
            source_notes="BPHS Ch. 12 v.1-2: Lagna lord in angle or trine yields comforts of the body at all times.",
            subject_planet="LORD_01",
        ),
        make_bhava_clause(
            1, 3, 12, 1, 2,
            conditions={
                "any": [
                    leaf("V9-BHAVA-01-C03-L1", "LORD_01", "DIGNITY", "IN", ["DEBILITATED", "ENEMY"]),
                    leaf("V9-BHAVA-01-C03-L2", "LORD_01", "COMBUST", "IS", True),
                ]
            },
            outcomes_spec=[
                (
                    "health", "vitality_vulnerability", "CAUTION",
                    "Classical text indicates vulnerability to health imbalances or lower vitality when the Lagna lord is debilitated, combust, or in an enemy sign; non-diagnostic.",
                    "लग्न स्वामी के नीच, अस्त या शत्रु राशि में होने पर पारंपरिक ग्रंथ स्वास्थ्य संबंधी असंतुलन या कम शारीरिक ऊर्जा की संवेदनशीलता का संकेत देते हैं; यह चिकित्सकीय निदान नहीं है।",
                ),
            ],
            source_notes="BPHS Ch. 12 v.1-2: Debilitated, combust, or enemy-sign Lagna lord brings health challenges.",
            cancellations=[
                {"note": "Benefic placed in kendra (4, 7, 10) or trikona (5, 9) mitigates health challenges per v.1-2."}
            ],
            subject_planet="LORD_01",
        ),
        make_bhava_clause(
            1, 4, 12, 1, 2,
            conditions={
                "any": [
                    leaf("V9-BHAVA-01-C04-L1", "JU", "HOUSE", "IN", [1, 4, 5, 7, 9, 10]),
                    leaf("V9-BHAVA-01-C04-L2", "VE", "HOUSE", "IN", [1, 4, 5, 7, 9, 10]),
                    leaf("V9-BHAVA-01-C04-L3", "ME", "HOUSE", "IN", [1, 4, 5, 7, 9, 10]),
                ]
            },
            outcomes_spec=[
                (
                    "health", "benefic_health_protection", "SUPPORT",
                    "Benefic planets occupying kendras or trikonas act as a classical protective factor supporting recovery and physical well-being.",
                    "केंद्र या त्रिकोण भावों में शुभ ग्रहों की स्थिति को पारंपरिक रूप से स्वास्थ्य रक्षा और रोग-शमन में सहायक माना जाता है।",
                ),
            ],
            source_notes="BPHS Ch. 12 v.1-2: Benefic in angle (4, 7, 10) or trine (5, 9) remedies health afflictions.",
            ambiguities=["Text uses generic 'benefic'; evaluated here via natural benefics JU/VE/ME (waxing Moon also applies)."],
        ),
        make_bhava_clause(
            1, 5, 12, 3, 3,
            conditions={
                "all": [
                    leaf("V9-BHAVA-01-C05-L1", "MO", "ASPECTED_BY_MALEFIC", "IS", True),
                    leaf("V9-BHAVA-01-C05-L2", "MO", "ASPECTED_BY_BENEFIC", "IS", False),
                ]
            },
            outcomes_spec=[
                (
                    "health", "constitutional_strain", "CAUTION",
                    "Traditional indication of reduced bodily well-being when Moon or Lagna receives malefic influence devoid of benefic aspect.",
                    "जब चंद्रमा या लग्न शुभ दृष्टि से रहित होकर पापी प्रभाव में हों, तब पारंपरिक ग्रंथ शारीरिक स्वास्थ्य में कमी की संभावना बताते हैं।",
                ),
            ],
            source_notes="BPHS Ch. 12 v.3: Lagna or Moon afflicted by malefic without benefic aspect reduces bodily health.",
            subject_planet="MO",
        ),
        make_bhava_clause(
            1, 6, 12, 4, 4,
            conditions={
                "all": [
                    leaf("V9-BHAVA-01-C06-L1", "LORD_01", "BENEFIC_INFLUENCE", "IS", True),
                ]
            },
            outcomes_spec=[
                (
                    "temperament", "pleasing_appearance", "SUPPORT",
                    "Benefic influence on the Lagna or its lord favors a pleasing appearance, grace, and bodily comfort.",
                    "लग्न या लग्न स्वामी पर शुभ प्रभाव होने से आकर्षक व्यक्तित्व, सौम्य छवि और शारीरिक सुख का संकेत मिलता है।",
                ),
            ],
            source_notes="BPHS Ch. 12 v.4: Benefic in/aspecting Lagna yields pleasing appearance and felicity; malefic diminishes appearance.",
            ambiguities=["Verse applies to benefics occupying or aspecting Lagna directly; LORD_01 benefic influence used as structural proxy."],
        ),
        make_bhava_clause(
            1, 7, 12, 5, 7,
            conditions={
                "any": [
                    leaf("V9-BHAVA-01-C07-L1", "LORD_01", "HOUSE", "IN", [1, 4, 5, 7, 9, 10]),
                    leaf("V9-BHAVA-01-C07-L2", "JU", "HOUSE", "IN", [1, 4, 5, 7, 9, 10]),
                    leaf("V9-BHAVA-01-C07-L3", "ME", "HOUSE", "IN", [1, 4, 5, 7, 9, 10]),
                    leaf("V9-BHAVA-01-C07-L4", "VE", "HOUSE", "IN", [1, 4, 5, 7, 9, 10]),
                ]
            },
            outcomes_spec=[
                (
                    "longevity", "vitality_and_longevity_support", "SUPPORT",
                    "Classical text associates kendra/trikona placement of Lagna lord, Mercury, Jupiter, or Venus with supportive longevity and vitality.",
                    "लग्न स्वामी, बुध, गुरु या शुक्र के केंद्र या त्रिकोण में होने पर पारंपरिक ग्रंथ अच्छी जीवन-शक्ति और दीर्घायु समर्थन का उल्लेख करते हैं।",
                ),
                (
                    "finance", "prosperity_and_intellect", "SUPPORT",
                    "Indicates potential for wealth, sharp intellect, and recognition from authority figures.",
                    "धन-संपदा, कुशाग्र बुद्धि और शासन या प्रतिष्ठित व्यक्तियों से सम्मान प्राप्त होने की संभावना दर्शाता है।",
                ),
            ],
            source_notes="BPHS Ch. 12 v.5-7: Also notes fame/comforts if Lagna lord is in movable sign aspected by benefic, and royal marks if ME/JU/VE join Moon in Lagna or occupy kendra.",
        ),
        make_bhava_clause(
            1, 8, 12, 5, 7,
            conditions={
                "all": [
                    leaf("V9-BHAVA-01-C08-L1", "LORD_01", "SIGN", "IN", ["ARIES", "CANCER", "LIBRA", "CAPRICORN"]),
                    leaf("V9-BHAVA-01-C08-L2", "LORD_01", "ASPECTED_BY_BENEFIC", "IS", True),
                ]
            },
            outcomes_spec=[
                (
                    "status", "fame_and_comforts", "SUPPORT",
                    "Lagna lord in a movable sign receiving benefic aspect supports fame, material prosperity, and bodily comfort.",
                    "चर राशि में स्थित लग्न स्वामी पर शुभ दृष्टि होने से यश, समृद्धि और शारीरिक सुखों की प्राप्ति का संकेत मिलता है।",
                ),
            ],
            source_notes="BPHS Ch. 12 v.5-7 (movable Rasi clause).",
            subject_planet="LORD_01",
        ),
        make_bhava_clause(
            1, 9, 12, 8, 10,
            conditions={
                "all": [
                    leaf("V9-BHAVA-01-C09-L1", "SU", "CONJUNCTION", "EQ", "MO"),
                    leaf("V9-BHAVA-01-C09-L2", "SU", "NAVAMSHA_SIGN", "EQ", "MO"),
                ]
            },
            outcomes_spec=[
                (
                    "family", "multiple_caregivers_childhood", "CAUTION",
                    "Classical text describes early upbringing involving multiple caregivers when Sun and Moon occupy the same sign and navamsha.",
                    "सूर्य और चंद्रमा के एक ही राशि और एक ही नवांश में होने पर पारंपरिक ग्रंथ प्रारंभिक बाल्यावस्था में एकाधिक पालकों से देखभाल का उल्लेख करते हैं।",
                ),
            ],
            source_notes="BPHS Ch. 12 v.10. Note: v.8 (coiled birth) and v.9 (twins) are classical natal-circumstance verses excluded from deterministic outputs.",
            ambiguities=["NAVAMSHA_SIGN equality between SU and MO requires runtime comparison rather than literal sign string."],
            subject_planet="SU",
        ),
        make_bhava_clause(
            1, 10, 12, 11, 15,
            conditions={
                "all": [
                    leaf("V9-BHAVA-01-C10-L1", "MO", "HOUSE", "GTE", 1),
                ]
            },
            outcomes_spec=[
                (
                    "general", "moon_reference_principle", "SUPPORT",
                    "Classical methodological rule: effects declared from Lagna should also be assessed from the Moon sign.",
                    "शास्त्रीय सिद्धांत: लग्न से बताए गए फलों का विचार चंद्र राशि (चंद्र लग्न) से भी किया जाना चाहिए।",
                ),
            ],
            source_notes="BPHS Ch. 12 v.11-15: Also outlines decanate limb mapping and scars/marks (PDF OCR typo 'v6thous' -> 'various').",
            unconditional=True,
            subject_planet="MO",
            reference_frame="FROM_MOON",
        ),
    ]
    return {
        "meta": {
            "domain_group": "BHAVAS",
            "module": "bhava_01",
            "source": src(12, 1, 15),
        },
        "clauses": clauses,
    }


# ---------------------------------------------------------------------------
# BHAVA 02 — BPHS Ch. 13 (v. 1–13)
# ---------------------------------------------------------------------------
def build_bhava_02() -> dict[str, Any]:
    clauses = [
        make_bhava_clause(
            2, 1, 13, 1, 2,
            conditions=leaf("V9-BHAVA-02-C01-L1", "LORD_02", "HOUSE", "IN", [1, 2, 4, 5, 7, 9, 10]),
            outcomes_spec=[
                (
                    "finance", "wealth_promotion", "SUPPORT",
                    "Second lord in the 2nd, a kendra, or a trikona promotes financial stability and wealth accumulation.",
                    "द्वितीय भाव के स्वामी के द्वितीय, केंद्र या त्रिकोण भाव में होने से धन-संपत्ति और आर्थिक स्थिरता में वृद्धि का संकेत मिलता है।",
                ),
            ],
            source_notes="BPHS Ch. 13 v.1-2: Also notes benefic in 2nd gives wealth while malefic in 2nd erodes it.",
            subject_planet="LORD_02",
        ),
        make_bhava_clause(
            2, 2, 13, 1, 2,
            conditions=leaf("V9-BHAVA-02-C02-L1", "LORD_02", "HOUSE", "IN", [6, 8, 12]),
            outcomes_spec=[
                (
                    "finance", "financial_decline_risk", "CAUTION",
                    "Second lord placed in dusthana houses (6th, 8th, or 12th) traditionally indicates financial strain or slower wealth retention.",
                    "द्वितीयेश के छठे, आठवें या बारहवें भाव में होने पर पारंपरिक रूप से आर्थिक दबाव या धन संचय में कठिनाई का संकेत मिलता है।",
                ),
            ],
            source_notes="BPHS Ch. 13 v.1-2.",
            subject_planet="LORD_02",
        ),
        make_bhava_clause(
            2, 3, 13, 3, 3,
            conditions={
                "all": [
                    leaf("V9-BHAVA-02-C03-L1", "JU", "HOUSE", "EQ", 2),
                    {
                        "any": [
                            leaf("V9-BHAVA-02-C03-L2", "JU", "OWNS_HOUSE", "EQ", 2),
                            leaf("V9-BHAVA-02-C03-L3", "JU", "CONJUNCTION", "EQ", "MA"),
                        ]
                    },
                ]
            },
            outcomes_spec=[
                (
                    "finance", "jupiter_wealth_combination", "SUPPORT",
                    "Jupiter in the 2nd house as 2nd lord or conjunct Mars strongly supports financial prosperity.",
                    "गुरु के द्वितीय भाव में द्वितीयेश के रूप में स्थित होने या मंगल से युति होने पर धन वृद्धि का शुभ योग बनता है।",
                ),
            ],
            source_notes="BPHS Ch. 13 v.3.",
            subject_planet="JU",
        ),
        make_bhava_clause(
            2, 4, 13, 4, 4,
            conditions={
                "any": [
                    {
                        "all": [
                            leaf("V9-BHAVA-02-C04-L1", "LORD_02", "HOUSE", "EQ", 11),
                            leaf("V9-BHAVA-02-C04-L2", "LORD_11", "HOUSE", "EQ", 2),
                        ]
                    },
                    {
                        "all": [
                            leaf("V9-BHAVA-02-C04-L3", "LORD_02", "CONJUNCTION", "EQ", "LORD_11"),
                            leaf("V9-BHAVA-02-C04-L4", "LORD_02", "HOUSE", "IN", [1, 4, 5, 7, 9, 10]),
                        ]
                    },
                ]
            },
            outcomes_spec=[
                (
                    "finance", "dhana_yoga_exchange", "SUPPORT",
                    "Mutual exchange between 2nd and 11th lords, or their conjunction in a kendra/trikona, favors significant wealth acquisition.",
                    "द्वितीयेश और एकादशेश का राशि परिवर्तन अथवा केंद्र-त्रिकोण में युति धन अर्जन के लिए अत्यंत अनुकूल मानी जाती है।",
                ),
            ],
            source_notes="BPHS Ch. 13 v.4.",
            subject_planet="LORD_02",
        ),
        make_bhava_clause(
            2, 5, 13, 5, 5,
            conditions={
                "all": [
                    leaf("V9-BHAVA-02-C05-L1", "LORD_02", "HOUSE", "IN", [1, 4, 7, 10]),
                    {
                        "any": [
                            leaf("V9-BHAVA-02-C05-L2", "LORD_11", "RELATIVE_HOUSE", "IN", [1, 5, 9]),
                            leaf("V9-BHAVA-02-C05-L3", "LORD_02", "CONJUNCTION", "IN", ["JU", "VE"]),
                            leaf("V9-BHAVA-02-C05-L4", "LORD_02", "ASPECTED_BY_BENEFIC", "IS", True),
                        ]
                    },
                ]
            },
            outcomes_spec=[
                (
                    "finance", "benefic_supported_prosperity", "SUPPORT",
                    "Second lord in a kendra with 11th lord in trine therefrom, or influenced by Jupiter/Venus, supports enduring prosperity.",
                    "द्वितीयेश के केंद्र में होने तथा एकादशेश के त्रिकोण स्थिति या गुरु-शुक्र के शुभ प्रभाव से स्थायी आर्थिक समृद्धि के योग बनते हैं।",
                ),
            ],
            source_notes="BPHS Ch. 13 v.5.",
            ambiguities=["Text reads 'aspected by, or conjunct with Jupiter and Venus' — interpreted as natural benefic support."],
            subject_planet="LORD_02",
        ),
        make_bhava_clause(
            2, 6, 13, 6, 7,
            conditions={
                "any": [
                    {
                        "all": [
                            leaf("V9-BHAVA-02-C06-L1", "LORD_02", "HOUSE", "IN", [6, 8, 12]),
                            leaf("V9-BHAVA-02-C06-L2", "LORD_11", "HOUSE", "IN", [6, 8, 12]),
                        ]
                    },
                    {
                        "all": [
                            leaf("V9-BHAVA-02-C06-L3", "LORD_02", "COMBUST", "IS", True),
                            leaf("V9-BHAVA-02-C06-L4", "LORD_11", "COMBUST", "IS", True),
                        ]
                    },
                ]
            },
            outcomes_spec=[
                (
                    "finance", "financial_hardship_pattern", "CAUTION",
                    "When both 2nd and 11th lords occupy dusthanas or are combust/afflicted, classical texts caution of severe financial strain and difficulty retaining income.",
                    "द्वितीयेश और एकादशेश दोनों के दुस्थान भावों में या अस्त/पापी प्रभाव में होने पर पारंपरिक ग्रंथ गंभीर आर्थिक तंगी और आय संचय में बाधा की चेतावनी देते हैं।",
                ),
            ],
            source_notes="BPHS Ch. 13 v.6-7: Classical 'poverty yoga' framed safely without absolute fatalism.",
            subject_planet="LORD_02",
        ),
        make_bhava_clause(
            2, 7, 13, 8, 8,
            conditions={
                "all": [
                    leaf("V9-BHAVA-02-C07-L1", "LORD_02", "HOUSE", "IN", [6, 8, 12]),
                    leaf("V9-BHAVA-02-C07-L2", "LORD_11", "HOUSE", "IN", [6, 8, 12]),
                    leaf("V9-BHAVA-02-C07-L3", "MA", "HOUSE", "EQ", 11),
                    leaf("V9-BHAVA-02-C07-L4", "RA", "HOUSE", "EQ", 2),
                ]
            },
            outcomes_spec=[
                (
                    "finance", "loss_via_authority", "CAUTION",
                    "Traditional indication of financial loss through regulatory penalties, fines, or disputes with authorities.",
                    "शासकीय दंड, कर-विवाद या अधिकार-पक्ष से टकराव के कारण धन हानि का पारंपरिक संकेत है।",
                ),
            ],
            source_notes="BPHS Ch. 13 v.8: Loss of wealth through the king.",
            subject_planet="LORD_02",
        ),
        make_bhava_clause(
            2, 8, 13, 9, 9,
            conditions={
                "all": [
                    leaf("V9-BHAVA-02-C08-L1", "JU", "HOUSE", "EQ", 11),
                    leaf("V9-BHAVA-02-C08-L2", "VE", "HOUSE", "EQ", 2),
                    leaf("V9-BHAVA-02-C08-L3", "LORD_02", "BENEFIC_INFLUENCE", "IS", True),
                ]
            },
            outcomes_spec=[
                (
                    "expenses", "charitable_religious_expenses", "SUPPORT",
                    "Supports spending resources on charitable, ethical, or religious pursuits (assuming a benefic also occupies the 12th).",
                    "धार्मिक, नैतिक और परोपकारी कार्यों में धन व्यय होने का शुभ संकेत (विशेषकर जब बारहवें भाव में शुभ ग्रह हो)।",
                ),
            ],
            source_notes="BPHS Ch. 13 v.9 (PDF OCR typo 'ch6thtable' -> 'charitable').",
            ambiguities=["Verse also requires a benefic placed in the 12th house."],
            subject_planet="JU",
        ),
        make_bhava_clause(
            2, 9, 13, 10, 11,
            conditions=leaf("V9-BHAVA-02-C09-L1", "LORD_02", "DIGNITY", "IN", ["OWN", "EXALTED"]),
            outcomes_spec=[
                (
                    "family", "supports_family_and_others", "SUPPORT",
                    "Strong 2nd lord in own or exalted sign favors caring for family, generosity toward others, and social reputation.",
                    "स्वराशि या उच्च राशि में स्थित द्वितीयेश परिवार के पालन-पोषण, परोपकार और सामाजिक यश का समर्थन करता है।",
                ),
                (
                    "status", "fame_through_stewardship", "SUPPORT",
                    "Brings recognition for reliability and stewardship of resources.",
                    "संसाधनों के कुशल प्रबंधन और विश्वसनीयता के कारण सम्मान व ख्याति प्राप्त होने की संभावना रहती है।",
                ),
            ],
            source_notes="BPHS Ch. 13 v.10-11: v.11 adds higher varga placement (Paravatamsa etc.) yields effortless family wealth.",
            subject_planet="LORD_02",
        ),
        make_bhava_clause(
            2, 10, 13, 12, 12,
            conditions=leaf("V9-BHAVA-02-C10-L1", "LORD_02", "HOUSE", "IN", [6, 8, 12]),
            outcomes_spec=[
                (
                    "health", "eye_comfort_vulnerability", "CAUTION",
                    "Classical text notes possible sensitivity or discomfort concerning eyesight when the 2nd lord is in dusthana houses; non-diagnostic.",
                    "द्वितीयेश के दुस्थान भावों में होने पर पारंपरिक ग्रंथ नेत्रों से संबंधित संवेदनशीलता या असुविधा की संभावना बताते हैं; यह चिकित्सकीय निदान नहीं है।",
                ),
            ],
            source_notes="BPHS Ch. 13 v.12: Strong 2nd lord denotes attractive eyes; dusthana placement cautions of eye issues.",
            subject_planet="LORD_02",
        ),
        make_bhava_clause(
            2, 11, 13, 13, 13,
            conditions=leaf("V9-BHAVA-02-C11-L1", "LORD_02", "CONJUNCTION", "EQ", "MALEFIC"),
            outcomes_spec=[
                (
                    "temperament", "harsh_or_imprudent_speech", "CAUTION",
                    "Malefic affliction to the 2nd house and its lord may incline toward blunt, exaggerated, or imprudent speech.",
                    "द्वितीय भाव और इसके स्वामी पर पापी प्रभाव होने से कटु, असत्य या अविवेकी वाणी की प्रवृत्ति हो सकती है।",
                ),
                (
                    "health", "vata_imbalance_tendency", "CAUTION",
                    "Classical texts also associate this placement with general vata-related constitutional imbalances; non-diagnostic.",
                    "शास्त्रीय ग्रंथ इस स्थिति को सामान्य वात-प्रवृत्ति संबंधी असंतुलन से भी जोड़ते हैं; यह चिकित्सकीय निदान नहीं है।",
                ),
            ],
            source_notes="BPHS Ch. 13 v.13.",
            subject_planet="LORD_02",
        ),
    ]
    return {
        "meta": {
            "domain_group": "BHAVAS",
            "module": "bhava_02",
            "source": src(13, 1, 13),
        },
        "clauses": clauses,
    }


# ---------------------------------------------------------------------------
# BHAVA 03 — BPHS Ch. 14 (v. 1–15)
# ---------------------------------------------------------------------------
def build_bhava_03() -> dict[str, Any]:
    clauses = [
        make_bhava_clause(
            3, 1, 14, 1, 1,
            conditions=leaf("V9-BHAVA-03-C01-L1", "LORD_03", "BENEFIC_INFLUENCE", "IS", True),
            outcomes_spec=[
                (
                    "siblings", "sibling_harmony", "SUPPORT",
                    "Benefic association with the 3rd house supports harmony with siblings and personal courage.",
                    "तृतीय भाव पर शुभ प्रभाव होने से भाई-बहनों का सुख और साहस व पराक्रम में वृद्धि होती है।",
                ),
                (
                    "temperament", "courage_and_initiative", "SUPPORT",
                    "Encourages bravery, determination, and steady self-effort.",
                    "साहस, दृढ़ निश्चय और निरंतर पुरुषार्थ को बढ़ावा देता है।",
                ),
            ],
            source_notes="BPHS Ch. 14 v.1: 3rd house conjunct or aspected by a benefic confers co-born and courage.",
            subject_planet="LORD_03",
        ),
        make_bhava_clause(
            3, 2, 14, 2, 3,
            conditions={
                "all": [
                    leaf("V9-BHAVA-03-C02-L1", "LORD_03", "CONJUNCTION", "EQ", "MA"),
                    {
                        "any": [
                            leaf("V9-BHAVA-03-C02-L2", "LORD_03", "HOUSE", "EQ", 3),
                            leaf("V9-BHAVA-03-C02-L3", "LORD_03", "HOUSE", "IN", [1, 4, 5, 7, 9, 10]),
                        ]
                    },
                ]
            },
            outcomes_spec=[
                (
                    "siblings", "strong_sibling_signification", "SUPPORT",
                    "Third lord together with Mars occupying or aspecting the 3rd house strengthens courage and sibling-related outcomes.",
                    "तृतीयेश और मंगल के तृतीय भाव में स्थित होने या उस पर दृष्टि डालने से पराक्रम तथा भाई-बहनों से जुड़े शुभ फल मजबूत होते हैं।",
                ),
            ],
            source_notes="BPHS Ch. 14 v.2-3: v.3 notes challenges for siblings if these two planets are afflicted by a malefic or occupy a malefic sign.",
            subject_planet="LORD_03",
        ),
        make_bhava_clause(
            3, 3, 14, 4, 4,
            conditions={
                "any": [
                    leaf("V9-BHAVA-03-C03-L1", "LORD_03", "NATURAL_NATURE", "EQ", "BENEFIC"),
                ]
            },
            outcomes_spec=[
                (
                    "siblings", "sibling_gender_indication", "SUPPORT",
                    "Classical text assesses planetary and sign gender for the 3rd house/lord to estimate the likelihood of younger brothers, sisters, or both.",
                    "तृतीय भाव और उसके स्वामी के ग्रह-स्वभाव तथा राशि-लिंग के आधार पर पारंपरिक ग्रंथ छोटे भाइयों या बहनों की संभावना का विचार करते हैं।",
                ),
            ],
            source_notes="BPHS Ch. 14 v.4: Female planets/signs favor younger sisters; male planets/signs favor younger brothers; mixed indicates both.",
            ambiguities=["Verse relies on classical gender classification of planets and signs, moderated by overall strength."],
            unconditional=True,
            subject_planet="LORD_03",
        ),
        make_bhava_clause(
            3, 4, 14, 5, 6,
            conditions={
                "all": [
                    leaf("V9-BHAVA-03-C04-L1", "LORD_03", "HOUSE", "EQ", 8),
                    leaf("V9-BHAVA-03-C04-L2", "MA", "HOUSE", "EQ", 8),
                ]
            },
            outcomes_spec=[
                (
                    "siblings", "sibling_strain_in_eighth", "CAUTION",
                    "Third lord and Mars together in the 8th house traditionally indicates serious strain, separation, or hardship concerning siblings.",
                    "तृतीयेश और मंगल दोनों के अष्टम भाव में स्थित होने पर पारंपरिक ग्रंथ भाई-बहनों के संदर्भ में तनाव, दूरी या कठिनाइयों का संकेत देते हैं।",
                ),
            ],
            source_notes="BPHS Ch. 14 v.5-6: Safened from literal 'destruction of co-born'.",
            subject_planet="LORD_03",
        ),
        make_bhava_clause(
            3, 5, 14, 5, 6,
            conditions={
                "any": [
                    leaf("V9-BHAVA-03-C05-L1", "LORD_03", "HOUSE", "IN", [1, 4, 5, 7, 9, 10]),
                    leaf("V9-BHAVA-03-C05-L2", "LORD_03", "DIGNITY", "EQ", "EXALTED"),
                    leaf("V9-BHAVA-03-C05-L3", "MA", "DIGNITY", "EQ", "EXALTED"),
                ]
            },
            outcomes_spec=[
                (
                    "siblings", "sibling_happiness", "SUPPORT",
                    "Mars or 3rd lord in a kendra, trikona, exaltation, or friendly division favors happiness and support through siblings.",
                    "मंगल या तृतीयेश के केंद्र, त्रिकोण, उच्च या मित्र वर्ग में होने से भाई-बहनों से सुख और सहयोग मिलने की संभावना रहती है।",
                ),
            ],
            source_notes="BPHS Ch. 14 v.5-6.",
            subject_planet="LORD_03",
        ),
        make_bhava_clause(
            3, 6, 14, 7, 11,
            conditions={
                "all": [
                    leaf("V9-BHAVA-03-C06-L1", "MA", "CONJUNCTION", "EQ", "RA"),
                    leaf("V9-BHAVA-03-C06-L2", "LORD_03", "DIGNITY", "EQ", "DEBILITATED"),
                ]
            },
            outcomes_spec=[
                (
                    "siblings", "younger_sibling_challenges", "CAUTION",
                    "Traditional indication of challenges or reduced harmony regarding younger siblings when Mars joins Rahu and 3rd lord is debilitated.",
                    "मंगल के राहु से युति करने और तृतीयेश के नीच होने पर छोटे भाई-बहनों से संबंधित कठिनाइयों या कम सौहार्द का पारंपरिक संकेत है।",
                ),
            ],
            source_notes="BPHS Ch. 14 v.7-11: Classical sibling count combinations summarized safely without deterministic loss claims.",
            ambiguities=["Text enumerates specific sibling counts (e.g., 12, 6, 3) that are heavily edition-dependent."],
            subject_planet="MA",
        ),
        make_bhava_clause(
            3, 7, 14, 12, 13,
            conditions=leaf("V9-BHAVA-03-C07-L1", "MO", "HOUSE", "EQ", 3),
            outcomes_spec=[
                (
                    "siblings", "moon_in_third_siblings", "SUPPORT",
                    "Moon placed in the 3rd house shapes sibling dynamics according to its aspects (male aspects favoring brothers, Venus favoring sisters).",
                    "तृतीय भाव में स्थित चंद्रमा पर शुभ या पुरुष/स्त्री ग्रहों की दृष्टि भाई-बहनों के स्वरूप और संबंधों को प्रभावित करती है।",
                ),
            ],
            source_notes="BPHS Ch. 14 v.12-13.",
            subject_planet="MO",
        ),
        make_bhava_clause(
            3, 8, 14, 14, 15,
            conditions={
                "any": [
                    leaf("V9-BHAVA-03-C08-L1", "SU", "HOUSE", "EQ", 3),
                    leaf("V9-BHAVA-03-C08-L2", "MA", "HOUSE", "EQ", 3),
                    leaf("V9-BHAVA-03-C08-L3", "SA", "HOUSE", "EQ", 3),
                ]
            },
            outcomes_spec=[
                (
                    "siblings", "malefic_in_third_caution", "CAUTION",
                    "Classical text cautions of strain or reduced longevity/harmony for elder siblings (Sun), younger siblings (Saturn), or both (Mars) when placed in the 3rd house; evaluate overall strength first.",
                    "तृतीय भाव में सूर्य (बड़े भाई-बहन), शनि (छोटे भाई-बहन) या मंगल (दोनों) के होने पर पारंपरिक ग्रंथ संबंधों में तनाव या संवेदनशीलता की चेतावनी देते हैं; समग्र बल देखकर ही निष्कर्ष निकालना चाहिए।",
                ),
            ],
            source_notes="BPHS Ch. 14 v.14-15: Verse 15 explicitly instructs astrologers to weigh overall strength and weakness before pronouncing results.",
            ambiguities=["Natural malefics in 3rd are also praised elsewhere for courage (upachaya strength)."],
        ),
    ]
    return {
        "meta": {
            "domain_group": "BHAVAS",
            "module": "bhava_03",
            "source": src(14, 1, 15),
        },
        "clauses": clauses,
    }


# ---------------------------------------------------------------------------
# BHAVA 04 — BPHS Ch. 15 (v. 1–14)
# ---------------------------------------------------------------------------
def build_bhava_04() -> dict[str, Any]:
    clauses = [
        make_bhava_clause(
            4, 1, 15, 1, 2,
            conditions={
                "all": [
                    {
                        "any": [
                            leaf("V9-BHAVA-04-C01-L1", "LORD_04", "HOUSE", "EQ", 4),
                            leaf("V9-BHAVA-04-C01-L2", "LORD_01", "HOUSE", "EQ", 4),
                        ]
                    },
                    leaf("V9-BHAVA-04-C01-L3", "LORD_04", "ASPECTED_BY_BENEFIC", "IS", True),
                ]
            },
            outcomes_spec=[
                (
                    "property", "residential_comforts", "SUPPORT",
                    "Fourth lord or Lagna lord in the 4th house with benefic aspect confers abundant residential comforts and domestic peace.",
                    "चतुर्थेश या लग्नेश के चतुर्थ भाव में शुभ दृष्टि सहित स्थित होने पर उत्तम आवास-सुख और गृहस्थ शांति का योग बनता है।",
                ),
            ],
            source_notes="BPHS Ch. 15 v.2.",
            subject_planet="LORD_04",
        ),
        make_bhava_clause(
            4, 2, 15, 3, 3,
            conditions=leaf("V9-BHAVA-04-C02-L1", "LORD_05", "DIGNITY", "IN", ["OWN", "EXALTED"]),
            outcomes_spec=[
                (
                    "property", "lands_houses_arts", "SUPPORT",
                    "Strong 5th lord in own sign, own navamsha, or exaltation supports comforts of land, vehicles, homes, and artistic appreciation.",
                    "स्वराशि, स्वनवांश या उच्च राशि में स्थित पंचमेश भूमि, वाहन, भवन सुख और संगीत/कला रुचि को बढ़ावा देता है।",
                ),
            ],
            source_notes="BPHS Ch. 15 v.3: Note Santhanam PDF literally prints '5ths Lord' here.",
            ambiguities=["Some commentators suspect '5th lord' in Ch. 15 v.3 may be a variant reading for '4th lord'."],
            subject_planet="LORD_05",
        ),
        make_bhava_clause(
            4, 3, 15, 4, 4,
            conditions={
                "all": [
                    leaf("V9-BHAVA-04-C03-L1", "LORD_10", "CONJUNCTION", "EQ", "LORD_04"),
                    leaf("V9-BHAVA-04-C03-L2", "LORD_04", "HOUSE", "IN", [1, 4, 5, 7, 9, 10]),
                ]
            },
            outcomes_spec=[
                (
                    "property", "beautiful_residences", "SUPPORT",
                    "Conjunction of the 4th and 10th lords in a kendra or trikona favors fine residences and property acquisition.",
                    "केंद्र या त्रिकोण में चतुर्थेश और दशमेश की युति सुंदर भवन और अचल संपत्ति की प्राप्ति का संकेत देती है।",
                ),
            ],
            source_notes="BPHS Ch. 15 v.4.",
            subject_planet="LORD_04",
        ),
        make_bhava_clause(
            4, 4, 15, 5, 5,
            conditions={
                "all": [
                    leaf("V9-BHAVA-04-C04-L1", "ME", "HOUSE", "EQ", 1),
                    leaf("V9-BHAVA-04-C04-L2", "LORD_04", "NATURAL_NATURE", "EQ", "BENEFIC"),
                    leaf("V9-BHAVA-04-C04-L3", "LORD_04", "ASPECTED_BY_BENEFIC", "IS", True),
                ]
            },
            outcomes_spec=[
                (
                    "family", "honored_by_relatives", "SUPPORT",
                    "Mercury in Lagna while a benefic 4th lord receives benefic aspect brings honor and warmth from relatives.",
                    "लग्न में बुध तथा शुभ चतुर्थेश पर शुभ दृष्टि होने से परिजनों और रिश्तेदारों द्वारा सम्मान प्राप्त होता है।",
                ),
            ],
            source_notes="BPHS Ch. 15 v.5.",
            subject_planet="ME",
        ),
        make_bhava_clause(
            4, 5, 15, 6, 7,
            conditions={
                "all": [
                    leaf("V9-BHAVA-04-C05-L1", "LORD_04", "HOUSE", "IN", [1, 4, 7, 10]),
                    leaf("V9-BHAVA-04-C05-L2", "VE", "HOUSE", "IN", [1, 4, 7, 10]),
                    leaf("V9-BHAVA-04-C05-L3", "ME", "DIGNITY", "EQ", "EXALTED"),
                ]
            },
            outcomes_spec=[
                (
                    "family", "maternal_happiness", "SUPPORT",
                    "Fourth lord and Venus in kendras with exalted Mercury strongly supports the mother's happiness and well-being.",
                    "चतुर्थेश और शुक्र के केंद्र में तथा बुध के उच्च राशि में होने से माता के सुख और कल्याण का शुभ योग बनता है।",
                ),
            ],
            source_notes="BPHS Ch. 15 v.6-7: v.6 also links benefic in 4th + exalted 4th lord + strong Moon to mother's longevity.",
            subject_planet="LORD_04",
        ),
        make_bhava_clause(
            4, 6, 15, 8, 8,
            conditions={
                "all": [
                    leaf("V9-BHAVA-04-C06-L1", "SU", "HOUSE", "EQ", 4),
                    leaf("V9-BHAVA-04-C06-L2", "MO", "HOUSE", "EQ", 9),
                    leaf("V9-BHAVA-04-C06-L3", "SA", "HOUSE", "EQ", 9),
                    leaf("V9-BHAVA-04-C06-L4", "MA", "HOUSE", "EQ", 11),
                ]
            },
            outcomes_spec=[
                (
                    "property", "livestock_and_rural_assets", "SUPPORT",
                    "Traditional combination favoring acquisition of livestock, agricultural resources, or rural assets.",
                    "पारंपरिक ग्रंथ इसे पशुधन, कृषि संसाधनों और ग्रामीण संपत्ति की प्राप्ति से जोड़ते हैं।",
                ),
            ],
            source_notes="BPHS Ch. 15 v.8.",
            subject_planet="SU",
        ),
        make_bhava_clause(
            4, 7, 15, 9, 9,
            conditions={
                "all": [
                    leaf("V9-BHAVA-04-C07-L1", "LORD_04", "CONJUNCTION", "EQ", "MA"),
                    leaf("V9-BHAVA-04-C07-L2", "LORD_04", "HOUSE", "IN", [6, 8]),
                ]
            },
            outcomes_spec=[
                (
                    "health", "speech_expression_vulnerability", "CAUTION",
                    "Classical text cautions of speech or vocal expression difficulties when a movable 4th house has its lord with Mars in the 6th or 8th; non-diagnostic.",
                    "चर चतुर्थ भाव होने पर चतुर्थेश और मंगल के छठे या आठवें भाव में होने से पारंपरिक ग्रंथ वाणी या अभिव्यक्ति संबंधी संवेदनशीलता का उल्लेख करते हैं; यह चिकित्सकीय निदान नहीं है।",
                ),
            ],
            source_notes="BPHS Ch. 15 v.9: Safened from literal 'will be dumb'.",
            ambiguities=["Text also requires the 4th house sign itself to be movable (chara)."],
            subject_planet="LORD_04",
        ),
        make_bhava_clause(
            4, 8, 15, 10, 14,
            conditions=leaf("V9-BHAVA-04-C08-L1", "LORD_04", "BENEFIC_INFLUENCE", "IS", True),
            outcomes_spec=[
                (
                    "property", "conveyance_comfort_and_safety", "SUPPORT",
                    "Benefic influence on the 4th house and its lord supports comfort, timely acquisition, and safety regarding vehicles and conveyances.",
                    "चतुर्थ भाव और इसके स्वामी पर शुभ प्रभाव होने से वाहन सुख, समय पर प्राप्ति और यात्रा में सुरक्षा का संकेत मिलता है।",
                ),
            ],
            source_notes="BPHS Ch. 15 v.10-14: Verses also mention classical timing markers (12th, 32nd, 42nd years) for conveyances.",
            subject_planet="LORD_04",
        ),
        make_bhava_clause(
            4, 9, 15, 10, 14,
            conditions=leaf("V9-BHAVA-04-C09-L1", "LORD_04", "CONJUNCTION", "EQ", "MALEFIC"),
            outcomes_spec=[
                (
                    "property", "conveyance_caution", "CAUTION",
                    "Malefic affliction to the 4th house or its lord cautions of vehicle-related expenses, delays, or need for extra care during travel.",
                    "चतुर्थ भाव या इसके स्वामी पर पापी प्रभाव होने से वाहन संबंधी व्यय, विलंब या यात्रा में अतिरिक्त सावधानी की आवश्यकता का संकेत है।",
                ),
            ],
            source_notes="BPHS Ch. 15 v.14: Safened from literal 'severe accidents'.",
            subject_planet="LORD_04",
        ),
    ]
    return {
        "meta": {
            "domain_group": "BHAVAS",
            "module": "bhava_04",
            "source": src(15, 1, 14),
        },
        "clauses": clauses,
    }


# ---------------------------------------------------------------------------
# BHAVA 05 — BPHS Ch. 16 (v. 1–32)
# ---------------------------------------------------------------------------
def build_bhava_05() -> dict[str, Any]:
    clauses = [
        make_bhava_clause(
            5, 1, 16, 1, 3,
            conditions={
                "all": [
                    leaf("V9-BHAVA-05-C01-L1", "LORD_01", "HOUSE", "IN", [1, 4, 5, 7, 9, 10]),
                    leaf("V9-BHAVA-05-C01-L2", "LORD_05", "HOUSE", "IN", [1, 4, 5, 7, 9, 10]),
                ]
            },
            outcomes_spec=[
                (
                    "children", "happiness_through_children", "SUPPORT",
                    "Lagna and 5th lords in own signs, kendras, or trikonas support deep happiness and fulfillment through children.",
                    "लग्नेश और पंचमेश के स्वराशि, केंद्र या त्रिकोण भाव में होने से संतान से उत्तम सुख और संतोष का संकेत मिलता है।",
                ),
            ],
            source_notes="BPHS Ch. 16 v.1-3: Conjunction of 1st and 5th lords in a good house also supports timely progeny.",
            subject_planet="LORD_05",
        ),
        make_bhava_clause(
            5, 2, 16, 1, 3,
            conditions={
                "any": [
                    leaf("V9-BHAVA-05-C02-L1", "LORD_05", "HOUSE", "IN", [6, 8, 12]),
                    {
                        "all": [
                            leaf("V9-BHAVA-05-C02-L2", "LORD_05", "COMBUST", "IS", True),
                            leaf("V9-BHAVA-05-C02-L3", "LORD_05", "CONJUNCTION", "EQ", "MALEFIC"),
                        ]
                    },
                ]
            },
            outcomes_spec=[
                (
                    "children", "progeny_delays_or_challenges", "CAUTION",
                    "Fifth lord in dusthana houses, combust, or afflicted by malefics traditionally indicates delays or challenges in progeny matters; non-deterministic.",
                    "पंचमेश के दुस्थान भावों में होने या अस्त व पापी प्रभाव में होने पर पारंपरिक ग्रंथ संतान संबंधी विलंब या चुनौतियों का संकेत देते हैं।",
                ),
            ],
            source_notes="BPHS Ch. 16 v.1-3: Safened from absolute 'no offspring' claims.",
            subject_planet="LORD_05",
        ),
        make_bhava_clause(
            5, 3, 16, 4, 8,
            conditions={
                "all": [
                    leaf("V9-BHAVA-05-C03-L1", "LORD_05", "DIGNITY", "EQ", "DEBILITATED"),
                    leaf("V9-BHAVA-05-C03-L2", "ME", "HOUSE", "EQ", 5),
                ]
            },
            outcomes_spec=[
                (
                    "children", "progeny_effort_required", "CAUTION",
                    "Classical text indicates that progeny happiness may come after delay, effort, or limited number when 5th lord is debilitated with Mercury/Ketu/Saturn in the 5th.",
                    "पंचमेश के नीच होने और पंचम भाव में बुध, केतु या शनि के प्रभाव से संतान प्राप्ति में विलंब, प्रयास या सीमित संख्या का पारंपरिक संकेत है।",
                ),
            ],
            source_notes="BPHS Ch. 16 v.4-8: Summarizes classical difficulty/single-child variants safely.",
            subject_planet="LORD_05",
        ),
        make_bhava_clause(
            5, 4, 16, 9, 11,
            conditions={
                "all": [
                    leaf("V9-BHAVA-05-C04-L1", "LORD_05", "HOUSE", "EQ", 12),
                    leaf("V9-BHAVA-05-C04-L2", "MO", "STRENGTH", "GTE", 50),
                ]
            },
            outcomes_spec=[
                (
                    "children", "adoption_or_alternative_parenting", "SUPPORT",
                    "Traditional texts associate certain Saturn/Mercury/Mandi configurations or 5th lord in the 12th with adoption or alternative forms of parenting.",
                    "पारंपरिक ग्रंथ कुछ विशेष शनि, बुध, मंदी या द्वादशस्थ पंचमेश की स्थितियों को दत्तक संतान या वैकल्पिक अभिभावकत्व से जोड़ते हैं।",
                ),
            ],
            source_notes="BPHS Ch. 16 v.9-11: v.9 also mentions 5th owned by Saturn/Mercury with Saturn+Mandi influence; v.11 requires 6 planets in 5th.",
            ambiguities=["Full classical yoga in v.11 specifies six planets in the 5th house."],
            subject_planet="LORD_05",
        ),
        make_bhava_clause(
            5, 5, 16, 12, 13,
            conditions={
                "all": [
                    leaf("V9-BHAVA-05-C05-L1", "LORD_05", "STRENGTH", "GTE", 50),
                    leaf("V9-BHAVA-05-C05-L2", "LORD_05", "ASPECTED_BY_BENEFIC", "IS", True),
                ]
            },
            outcomes_spec=[
                (
                    "children", "abundant_progeny_support", "SUPPORT",
                    "Strong 5th lord with benefic aspects from Mercury, Jupiter, and Venus favors plentiful happiness through children.",
                    "बलवान पंचमेश और बुध, गुरु व शुक्र के शुभ प्रभाव से संतान पक्ष से समृद्ध सुख और अनुकूलता प्राप्त होती है।",
                ),
            ],
            source_notes="BPHS Ch. 16 v.12-13: v.13 links 5th lord with Moon or in Moon's decanate to daughters.",
            subject_planet="LORD_05",
        ),
        make_bhava_clause(
            5, 6, 16, 16, 16,
            conditions={
                "any": [
                    leaf("V9-BHAVA-05-C06-L1", "LORD_05", "DIGNITY", "EQ", "EXALTED"),
                    leaf("V9-BHAVA-05-C06-L2", "LORD_05", "HOUSE", "IN", [2, 5, 9]),
                    leaf("V9-BHAVA-05-C06-L3", "LORD_05", "CONJUNCTION", "EQ", "JU"),
                ]
            },
            outcomes_spec=[
                (
                    "children", "jupiter_progeny_blessing", "SUPPORT",
                    "Exalted 5th lord, placement in 2nd/5th/9th, or Jupiter's association strongly supports progeny and creative fulfillment.",
                    "उच्च का पंचमेश, धन/पंचम/भाग्य भाव स्थिति या गुरु का संबंध संतान सुख और रचनात्मक संतुष्टि का प्रबल समर्थन करता है।",
                ),
            ],
            source_notes="BPHS Ch. 16 v.16.",
            subject_planet="LORD_05",
        ),
        make_bhava_clause(
            5, 7, 16, 18, 20,
            conditions={
                "any": [
                    {
                        "all": [
                            leaf("V9-BHAVA-05-C07-L1", "JU", "HOUSE", "EQ", 5),
                            leaf("V9-BHAVA-05-C07-L2", "LORD_05", "CONJUNCTION", "EQ", "VE"),
                        ]
                    },
                    {
                        "all": [
                            leaf("V9-BHAVA-05-C07-L3", "LORD_05", "HOUSE", "IN", [1, 4, 7, 10]),
                            leaf("V9-BHAVA-05-C07-L4", "LORD_05", "CONJUNCTION", "EQ", "JU"),
                        ]
                    },
                ]
            },
            outcomes_spec=[
                (
                    "children", "mature_age_progeny_timing", "SUPPORT",
                    "Traditional timing markers note fulfillment regarding children in mature adulthood (often cited around ages 30, 32-33, 36, or 40).",
                    "पारंपरिक ग्रंथ संतान प्राप्ति के संदर्भ में वयस्क अवस्था (लगभग 30, 32-33, 36 या 40 वर्ष) के समय-संकेतों का उल्लेख करते हैं।",
                ),
            ],
            source_notes="BPHS Ch. 16 v.18-20: Age markers are classical guidelines, not exact predictions.",
            subject_planet="JU",
        ),
        make_bhava_clause(
            5, 8, 16, 21, 23,
            conditions={
                "all": [
                    leaf("V9-BHAVA-05-C08-L1", "RA", "HOUSE", "EQ", 5),
                    leaf("V9-BHAVA-05-C08-L2", "LORD_05", "CONJUNCTION", "EQ", "MALEFIC"),
                    leaf("V9-BHAVA-05-C08-L3", "JU", "DIGNITY", "EQ", "DEBILITATED"),
                ]
            },
            outcomes_spec=[
                (
                    "children", "emotional_strain_over_children", "CAUTION",
                    "Classical text cautions of emotional distress or setbacks related to children when Rahu occupies the 5th, its lord joins a malefic, and Jupiter is debilitated; non-deterministic.",
                    "पंचम भाव में राहु, पंचमेश पर पापी प्रभाव और नीच गुरु होने पर पारंपरिक ग्रंथ संतान संबंधी मानसिक चिंता या प्रतिकूलता का संकेत देते हैं।",
                ),
            ],
            source_notes="BPHS Ch. 16 v.21-23: Safened from deterministic loss-at-specific-age statements (32, 33, 36, 56).",
            subject_planet="RA",
        ),
        make_bhava_clause(
            5, 9, 16, 24, 32,
            conditions={
                "all": [
                    leaf("V9-BHAVA-05-C09-L1", "LORD_05", "HOUSE", "IN", [5, 9]),
                    leaf("V9-BHAVA-05-C09-L2", "JU", "HOUSE", "IN", [5, 9]),
                ]
            },
            outcomes_spec=[
                (
                    "children", "progeny_growth_and_blessings", "SUPPORT",
                    "Strong 5th lord and Jupiter occupying the 5th or 9th trine favor growth, wisdom, and blessings through children.",
                    "बलवान पंचमेश और गुरु के पंचम या नवम त्रिकोण में होने से संतान सुख, विवेक और शुभ फल में वृद्धि होती है।",
                ),
            ],
            source_notes="BPHS Ch. 16 v.24-32: Classical son-count yogas summarized safely without deterministic counts or child-loss assertions.",
            ambiguities=["Classical verse enumerates literal numbers of sons (10, 9, 8, 7, 1) tied to historical family contexts."],
            subject_planet="JU",
        ),
    ]
    return {
        "meta": {
            "domain_group": "BHAVAS",
            "module": "bhava_05",
            "source": src(16, 1, 32),
        },
        "clauses": clauses,
    }


# ---------------------------------------------------------------------------
# BHAVA 06 — BPHS Ch. 17 (v. 1–28)
# ---------------------------------------------------------------------------
def build_bhava_06() -> dict[str, Any]:
    clauses = [
        make_bhava_clause(
            6, 1, 17, 1, 2,
            conditions=leaf("V9-BHAVA-06-C01-L1", "LORD_06", "HOUSE", "IN", [1, 6, 8]),
            outcomes_spec=[
                (
                    "health", "physical_injury_or_skin_sensitivity", "CAUTION",
                    "Sixth lord in the 1st, 6th, or 8th house traditionally indicates heightened sensitivity to minor injuries, inflammation, or skin discomfort; non-diagnostic.",
                    "षष्ठेश के प्रथम, छठे या आठवें भाव में होने पर पारंपरिक ग्रंथ चोट, सूजन या त्वचा संबंधी संवेदनशीलता का संकेत देते हैं; यह चिकित्सकीय निदान नहीं है।",
                ),
            ],
            source_notes="BPHS Ch. 17 v.1-2: Text maps the 6th house sign to the corresponding bodily region.",
            subject_planet="LORD_06",
        ),
        make_bhava_clause(
            6, 2, 17, 3, 5,
            conditions={
                "any": [
                    leaf("V9-BHAVA-06-C02-L1", "SU", "CONJUNCTION", "EQ", "LORD_06"),
                    leaf("V9-BHAVA-06-C02-L2", "MO", "CONJUNCTION", "EQ", "LORD_06"),
                ]
            },
            outcomes_spec=[
                (
                    "family", "relative_wellbeing_attention", "CAUTION",
                    "Classical text suggests paying attention to the well-being of the corresponding relative when a significator or house lord connects with the 6th lord or dusthana houses.",
                    "जब किसी संबंध का कारक या भावेश षष्ठेश अथवा दुस्थान भावों से जुड़ता है, तब पारंपरिक ग्रंथ उस संबंधी के स्वास्थ्य व कुशलक्षेम पर ध्यान देने की सलाह देते हैं।",
                ),
            ],
            source_notes="BPHS Ch. 17 v.3-5: Maps planets to bodily regions symbolically (SU head, MO face, MA neck, ME navel, JU nose, VE eyes, SA feet, RA/KE abdomen).",
            subject_planet="LORD_06",
        ),
        make_bhava_clause(
            6, 3, 17, 6, 8,
            conditions={
                "all": [
                    leaf("V9-BHAVA-06-C03-L1", "MO", "HOUSE", "EQ", 1),
                    {
                        "any": [
                            leaf("V9-BHAVA-06-C03-L2", "MO", "CONJUNCTION", "EQ", "RA"),
                            leaf("V9-BHAVA-06-C03-L3", "MO", "CONJUNCTION", "EQ", "SA"),
                            leaf("V9-BHAVA-06-C03-L4", "MO", "CONJUNCTION", "EQ", "MA"),
                        ]
                    },
                ]
            },
            outcomes_spec=[
                (
                    "health", "constitutional_skin_sensitivity", "CAUTION",
                    "Traditional indication of heightened constitutional or skin sensitivity when Moon in Lagna (excluding Cancer) joins Rahu, Saturn, or Mars; strictly non-diagnostic.",
                    "कर्क को छोड़कर अन्य लग्नों में चंद्रमा के राहु, शनि या मंगल के साथ होने पर पारंपरिक ग्रंथ त्वचा या प्रकृति संबंधी संवेदनशीलता का उल्लेख करते हैं; यह चिकित्सकीय निदान नहीं है।",
                ),
            ],
            source_notes="BPHS Ch. 17 v.6-8: Classical disease names generalized safely per non-diagnostic medical guidelines.",
            exceptions=[{"note": "Verse explicitly exempts Cancer Lagna (Moon's own sign)."}],
            subject_planet="MO",
        ),
        make_bhava_clause(
            6, 4, 17, 9, 12,
            conditions={
                "all": [
                    leaf("V9-BHAVA-06-C04-L1", "LORD_06", "HOUSE", "EQ", 1),
                    leaf("V9-BHAVA-06-C04-L2", "LORD_08", "HOUSE", "EQ", 1),
                ]
            },
            outcomes_spec=[
                (
                    "health", "dosha_vulnerability_general", "CAUTION",
                    "When 6th and 8th lords join in Lagna, classical texts note constitutional vulnerabilities varying by associated planet (pitta, vata, kapha); non-diagnostic.",
                    "लग्न में षष्ठेश और अष्टमेश की युति होने पर पारंपरिक ग्रंथ सहयोगी ग्रह के अनुसार विभिन्न दोष-प्रवृत्तियों (पित्त, वात, कफ) की संवेदनशीलता बताते हैं; यह चिकित्सकीय निदान नहीं है।",
                ),
                (
                    "health", "jupiter_protective_note", "SUPPORT",
                    "Jupiter joining the 6th and 8th lords in Lagna is classically praised as a strong protective factor that dispels ailments.",
                    "इसी स्थिति में गुरु के जुड़ने पर पारंपरिक ग्रंथ इसे रोग-शमन और स्वास्थ्य रक्षा के प्रबल कारक के रूप में सराहते हैं।",
                ),
            ],
            source_notes="BPHS Ch. 17 v.9-12: Safened from literal disease names; explicitly retains Jupiter's disease-dispelling exception.",
            subject_planet="LORD_06",
        ),
        make_bhava_clause(
            6, 5, 17, 13, 19,
            conditions={
                "all": [
                    leaf("V9-BHAVA-06-C05-L1", "SA", "CONJUNCTION", "EQ", "RA"),
                    leaf("V9-BHAVA-06-C05-L2", "LORD_06", "CONJUNCTION", "EQ", "MALEFIC"),
                ]
            },
            outcomes_spec=[
                (
                    "health", "chronic_wellness_care", "CAUTION",
                    "Classical texts advise consistent preventive wellness care when Saturn joins Rahu alongside an afflicted 6th house/lord; non-diagnostic.",
                    "शनि और राहु की युति तथा पीड़ित षष्ठेश होने पर पारंपरिक ग्रंथ नियमित स्वास्थ्य देखभाल और संतुलित दिनचर्या की सलाह देते हैं; यह चिकित्सकीय निदान नहीं है।",
                ),
            ],
            source_notes="BPHS Ch. 17 v.13-19: Timing verses (ages 6, 12, 19, 22, 26, 29-30, 45, 59) for classical illnesses generalized safely.",
            ambiguities=["Specific age triggers in v.13-19 are classical dasha-independent markers and are not deterministic."],
            subject_planet="SA",
        ),
        make_bhava_clause(
            6, 6, 17, 13, 19,
            conditions={
                "all": [
                    leaf("V9-BHAVA-06-C06-L1", "LORD_06", "HOUSE", "EQ", 12),
                    leaf("V9-BHAVA-06-C06-L2", "LORD_12", "HOUSE", "EQ", 6),
                ]
            },
            outcomes_spec=[
                (
                    "health", "digestive_abdominal_care", "CAUTION",
                    "Exchange between 6th and 12th lords traditionally calls for mindful digestive and abdominal wellness, especially around midlife.",
                    "षष्ठेश और द्वादशेश के राशि परिवर्तन पर पारंपरिक ग्रंथ विशेष रूप से पाचन व उदर स्वास्थ्य के प्रति सजग रहने का संकेत देते हैं।",
                ),
            ],
            source_notes="BPHS Ch. 17 v.16: Generalized safely from literal spleen disorder at ages 29-30.",
            subject_planet="LORD_06",
        ),
        make_bhava_clause(
            6, 7, 17, 20, 25,
            conditions={
                "all": [
                    leaf("V9-BHAVA-06-C07-L1", "RA", "HOUSE", "EQ", 6),
                    leaf("V9-BHAVA-06-C07-L2", "SA", "RELATIVE_HOUSE", "EQ", 8),
                ]
            },
            outcomes_spec=[
                (
                    "general", "environmental_hazard_caution", "CAUTION",
                    "Classical text cautions against minor environmental hazards (animals, fire, or water) when dusthana lords afflict the 6th and Lagna; apply practical safety.",
                    "छठे और लग्न भाव पर दुस्थान स्वामियों के प्रभाव होने पर पारंपरिक ग्रंथ पशु, अग्नि या जल से सामान्य सावधानी बरतने का सुझाव देते हैं।",
                ),
            ],
            source_notes="BPHS Ch. 17 v.20-25: Summarizes classical 'unfortunate years' safely without fear-based fatalism.",
            ambiguities=["RELATIVE_HOUSE 8 here refers to Saturn being 8th from Rahu."],
            subject_planet="RA",
        ),
        make_bhava_clause(
            6, 8, 17, 26, 26,
            conditions={
                "all": [
                    leaf("V9-BHAVA-06-C08-L1", "LORD_06", "HOUSE", "EQ", 11),
                    leaf("V9-BHAVA-06-C08-L2", "LORD_11", "HOUSE", "EQ", 6),
                ]
            },
            outcomes_spec=[
                (
                    "enemies", "financial_loss_via_rivals", "CAUTION",
                    "Mutual exchange between 6th and 11th lords traditionally cautions of financial loss or setbacks through disputes, rivals, or debt.",
                    "षष्ठेश और एकादशेश के राशि परिवर्तन से विवाद, प्रतिद्वंद्वियों या ऋण के कारण आर्थिक हानि की संभावना का पारंपरिक संकेत है।",
                ),
            ],
            source_notes="BPHS Ch. 17 v.26: Mentions 31st year as a classical timing marker.",
            subject_planet="LORD_06",
        ),
        make_bhava_clause(
            6, 9, 17, 27, 27,
            conditions={
                "all": [
                    leaf("V9-BHAVA-06-C09-L1", "LORD_05", "HOUSE", "EQ", 6),
                    leaf("V9-BHAVA-06-C09-L2", "LORD_06", "CONJUNCTION", "EQ", "JU"),
                    leaf("V9-BHAVA-06-C09-L3", "LORD_12", "HOUSE", "EQ", 1),
                ]
            },
            outcomes_spec=[
                (
                    "children", "friction_with_children", "CAUTION",
                    "Traditional indication of disagreements or strained relations with one's children under this combined dusthana configuration.",
                    "इस संयुक्त दुस्थान योग में संतान के साथ मतभेद या संबंधों में तनाव की पारंपरिक संभावना बताई गई है।",
                ),
            ],
            source_notes="BPHS Ch. 17 v.27.",
            subject_planet="LORD_05",
        ),
        make_bhava_clause(
            6, 10, 17, 28, 28,
            conditions={
                "all": [
                    leaf("V9-BHAVA-06-C10-L1", "LORD_01", "HOUSE", "EQ", 6),
                    leaf("V9-BHAVA-06-C10-L2", "LORD_06", "HOUSE", "EQ", 1),
                ]
            },
            outcomes_spec=[
                (
                    "general", "caution_around_canines", "CAUTION",
                    "Classical text notes caution around dogs or stray animals (especially around ages 10 and 19) when Lagna and 6th lords exchange signs.",
                    "लग्नेश और षष्ठेश के राशि परिवर्तन पर पारंपरिक ग्रंथ कुत्तों या अन्य पशुओं से सावधानी (विशेषकर 10वें व 19वें वर्ष के आसपास) का उल्लेख करते हैं।",
                ),
            ],
            source_notes="BPHS Ch. 17 v.28.",
            subject_planet="LORD_01",
        ),
    ]
    return {
        "meta": {
            "domain_group": "BHAVAS",
            "module": "bhava_06",
            "source": src(17, 1, 28),
        },
        "clauses": clauses,
    }


# ---------------------------------------------------------------------------
# HOUSE LORDS 1–6 in Houses 1–12 — BPHS Ch. 24 (v. 1–72) = 72 placements
# ---------------------------------------------------------------------------
def build_lord_01() -> dict[str, Any]:
    clauses = [
        make_lord_clause(1, 1, 1, [
            ("health", "physical_happiness_prowess", "SUPPORT",
             "Endows physical well-being, vitality, personal prowess, and intelligence.",
             "शारीरिक सुख, उत्तम ऊर्जा, पराक्रम और बुद्धि प्रदान करता है।"),
            ("temperament", "restless_mind", "CAUTION",
             "Traditional text notes a restless or changeable mind and potential complications in romantic loyalty.",
             "पारंपरिक ग्रंथ चंचल स्वभाव और वैवाहिक/प्रेम निष्ठा में जटिलताओं की संभावना का उल्लेख करते हैं।"),
        ], source_notes="BPHS Ch. 24 v.1: Mentions 'two wives / other females' classically; framed neutrally."),
        make_lord_clause(1, 2, 2, [
            ("finance", "gains_and_scholarship", "SUPPORT",
             "Favors financial gains, scholarly learning, happiness, good qualities, and honor.",
             "धन लाभ, विद्वत्ता, सुख, सद्गुण और सम्मान को बढ़ावा देता है।"),
            ("spirituality", "religious_inclination", "SUPPORT",
             "Encourages ethical, religious, and honorable conduct.",
             "धार्मिक और नैतिक आचरण के प्रति झुकाव बढ़ाता है।"),
        ], source_notes="BPHS Ch. 24 v.2: Mentions 'many wives' in traditional context."),
        make_lord_clause(1, 3, 3, [
            ("temperament", "lionlike_valor", "SUPPORT",
             "Bestows remarkable courage, intelligence, honor, and happiness.",
             "असाधारण साहस, बुद्धि, सम्मान और सुख प्रदान करता है।"),
            ("finance", "varied_wealth", "SUPPORT",
             "Supports acquisition of varied forms of wealth through self-effort.",
             "पुरुषार्थ के माध्यम से विभिन्न प्रकार की संपत्ति प्राप्ति का संकेत देता है।"),
        ], source_notes="BPHS Ch. 24 v.3: Mentions 'two wives' classically."),
        make_lord_clause(1, 4, 4, [
            ("family", "parental_and_sibling_bliss", "SUPPORT",
             "Supports happiness from both parents, multiple siblings, virtue, and personal charm.",
             "माता-पिता का सुख, अनेक भाई-बहन, सद्गुण और आकर्षक व्यक्तित्व प्रदान करता है।"),
            ("temperament", "sensuous_nature", "CAUTION",
             "Classical text notes heightened sensuous desires alongside virtuous conduct.",
             "पारंपरिक ग्रंथ सद्गुणों के साथ-साथ प्रबल भौतिक आकर्षण/इंद्रिय-प्रवृत्ति का उल्लेख करते हैं।"),
        ], source_notes="BPHS Ch. 24 v.4."),
        make_lord_clause(1, 5, 5, [
            ("children", "moderate_progeny_happiness", "CAUTION",
             "Traditional text notes moderate happiness regarding children and cautions of early setback with the first child; non-deterministic.",
             "संतान से मध्यम सुख तथा प्रथम संतान के संदर्भ में प्रारंभिक चिंता या कठिनाई का पारंपरिक संकेत।"),
            ("status", "honor_and_authority_favor", "SUPPORT",
             "Confers personal honor and favor from authority figures, though prone to quick temper.",
             "व्यक्तिगत सम्मान और उच्चाधिकारियों की कृपा प्राप्त होती है, यद्यपि क्रोध की प्रवृत्ति रह सकती है।"),
        ], source_notes="BPHS Ch. 24 v.5: Safened from literal 'will lose his first child'."),
        make_lord_clause(1, 6, 6, [
            ("health", "reduced_physical_ease", "CAUTION",
             "If associated with a malefic and lacking benefic aspect, indicates reduced physical ease and trouble from rivals.",
             "पाप ग्रह से संबंध और शुभ दृष्टि के अभाव में शारीरिक सुख में कमी और शत्रुओं से परेशानी का संकेत है।"),
        ], source_notes="BPHS Ch. 24 v.6.",
            exceptions=[{"note": "Benefic aspect mitigates these adverse effects per v.6."}]),
        make_lord_clause(1, 7, 7, [
            ("marriage", "marital_sensitivity_if_malefic", "CAUTION",
             "When the Lagna lord is malefic, classical texts caution of serious strain or vulnerability in the spouse's well-being; non-deterministic.",
             "लग्नेश के पाप ग्रह होने पर पारंपरिक ग्रंथ जीवनसाथी के स्वास्थ्य व दांपत्य सुख में संवेदनशीलता की चेतावनी देते हैं।"),
            ("status", "wandering_or_elevation_if_benefic", "SUPPORT",
             "When benefic and strong, may elevate one to leadership or high status; if weak, wandering or dejection is noted.",
             "शुभ व बलवान होने पर उच्च पद या नेतृत्व प्राप्ति; कमजोर होने पर भटकाव या निराशा का उल्लेख है।"),
        ], source_notes="BPHS Ch. 24 v.7: Safened from literal 'wife will not live long'."),
        make_lord_clause(1, 8, 8, [
            ("education", "accomplished_scholarship", "SUPPORT",
             "Supports deep, accomplished scholarship and investigative insight.",
             "गहन विद्वत्ता और शोधपरक समझ प्रदान करता है।"),
            ("health", "health_and_conduct_caution", "CAUTION",
             "Traditional text cautions of recurring health vulnerabilities, quick anger, or risky habits (gambling, impropriety).",
             "स्वास्थ्य संबंधी संवेदनशीलता, अधिक क्रोध और जोखिमपूर्ण या अनुचित आदतों से बचने का पारंपरिक संकेत है।"),
        ], source_notes="BPHS Ch. 24 v.8."),
        make_lord_clause(1, 9, 9, [
            ("spirituality", "fortune_and_devotion", "SUPPORT",
             "Confers good fortune, popularity, eloquence, skill, and spiritual devotion.",
             "उत्तम भाग्य, लोकप्रियता, वाक्पटुता, दक्षता और आध्यात्मिक निष्ठा प्रदान करता है।"),
            ("family", "family_and_wealth_blessing", "SUPPORT",
             "Supports blessings of spouse, children, and financial stability.",
             "जीवनसाथी, संतान और धन-समृद्धि का शुभ समर्थन देता है।"),
        ], source_notes="BPHS Ch. 24 v.9."),
        make_lord_clause(1, 10, 10, [
            ("career", "royal_honor_and_fame", "SUPPORT",
             "Brings paternal happiness, high institutional honor, and public fame.",
             "पितृ सुख, उच्च सम्मान और समाज में प्रसिद्धी दिलाता है।"),
            ("finance", "self_earned_wealth", "SUPPORT",
             "Strongly supports self-earned wealth through professional achievement.",
             "व्यावसायिक उपलब्धियों के माध्यम से स्वार्जित धन प्राप्ति का प्रबल संकेत देता है।"),
        ], source_notes="BPHS Ch. 24 v.10."),
        make_lord_clause(1, 11, 11, [
            ("finance", "consistent_gains", "SUPPORT",
             "Consistently supports financial gains, good qualities, and public recognition.",
             "निरंतर आर्थिक लाभ, सद्गुण और यश प्राप्त होने का संकेत है।"),
        ], source_notes="BPHS Ch. 24 v.11: Classically notes 'many wives'."),
        make_lord_clause(1, 12, 12, [
            ("expenses", "unfruitful_expenses_and_anger", "CAUTION",
             "If devoid of benefic aspect or conjunction, indicates reduced physical ease, unproductive spending, and irritability.",
             "शुभ दृष्टि या युति के अभाव में शारीरिक सुख में कमी, निष्फल व्यय और क्रोध की प्रवृत्ति का संकेत है।"),
        ], source_notes="BPHS Ch. 24 v.12.",
            exceptions=[{"note": "Benefic aspect or conjunction mitigates these effects per v.12."}]),
    ]
    return {"meta": {"domain_group": "HOUSE_LORDS", "module": "lord_01", "source": src(24, 1, 12)}, "clauses": clauses}


def build_lord_02() -> dict[str, Any]:
    clauses = [
        make_lord_clause(2, 1, 13, [
            ("finance", "children_and_wealth", "SUPPORT",
             "Favors acquisition of wealth and blessings of children.",
             "धन और संतान सुख का समर्थन करता है।"),
            ("family", "family_friction_tendency", "CAUTION",
             "Traditional text notes potential friction with family, sternness, or working under others' direction.",
             "पारंपरिक ग्रंथ परिजनों से मतभेद, कठोरता या दूसरों के अधीन कार्य करने की प्रवृत्ति का उल्लेख करते हैं।"),
        ], source_notes="BPHS Ch. 24 v.13."),
        make_lord_clause(2, 2, 14, [
            ("finance", "strong_wealth_and_pride", "SUPPORT",
             "Bestows strong wealth and self-assurance.",
             "सुदृढ़ आर्थिक स्थिति और आत्मगौरव प्रदान करता है।"),
            ("children", "progeny_challenge_note", "CAUTION",
             "Classical text notes pride and possible challenges or delay in progeny matters.",
             "पारंपरिक ग्रंथ अभिमान तथा संतान सुख में विलंब या चुनौती की संभावना बताते हैं।"),
        ], source_notes="BPHS Ch. 24 v.14: Mentions 'two or more wives' classically."),
        make_lord_clause(2, 3, 15, [
            ("temperament", "valor_wisdom_thrift", "SUPPORT",
             "When associated with a benefic, fosters courage, wisdom, virtue, and thrift.",
             "शुभ ग्रह से संबंध होने पर साहस, विवेक, सद्गुण और मितव्ययिता को बढ़ावा देता है।"),
            ("spirituality", "heterodox_if_malefic", "CAUTION",
             "If afflicted by a malefic, may incline toward unconventional or heterodox views.",
             "पाप ग्रह से संबंध होने पर परंपरा-विरोधी या अपारंपरिक विचारों की ओर झुकाव हो सकता है।"),
        ], source_notes="BPHS Ch. 24 v.15."),
        make_lord_clause(2, 4, 16, [
            ("finance", "all_kinds_of_wealth", "SUPPORT",
             "Supports abundant and diverse forms of wealth; exalted and joined with Jupiter confers kingly stature.",
             "विविध प्रकार की संपत्ति प्रदान करता है; उच्च होकर गुरु से युति होने पर राजकीय स्तर की समृद्धि मिलती है।"),
        ], source_notes="BPHS Ch. 24 v.16."),
        make_lord_clause(2, 5, 17, [
            ("finance", "wealth_and_enterprising_children", "SUPPORT",
             "Favors personal wealth and financially enterprising children.",
             "स्वयं के धन तथा आर्थिक रूप से उद्यमी संतान का संकेत देता है।"),
        ], source_notes="BPHS Ch. 24 v.17."),
        make_lord_clause(2, 6, 18, [
            ("finance", "gain_from_rivals_if_benefic", "SUPPORT",
             "With a benefic, supports gaining wealth even through competitors or disputes.",
             "शुभ ग्रह के साथ होने पर प्रतिस्पर्धियों या विवादों के माध्यम से भी धन लाभ संभव है।"),
            ("enemies", "loss_if_malefic", "CAUTION",
             "With a malefic, cautions of loss through rivals and physical vulnerability to the lower legs.",
             "पाप ग्रह के साथ होने पर शत्रुओं से हानि और पैरों/पिंडलियों में चोट या असुविधा की संभावना रहती है।"),
        ], source_notes="BPHS Ch. 24 v.18: Safened from literal 'mutilation of shanks'."),
        make_lord_clause(2, 7, 19, [
            ("career", "healing_or_medical_aptitude", "SUPPORT",
             "Classical text notably associates this placement with aptitude for healing or medical professions.",
             "पारंपरिक ग्रंथ इस स्थिति को चिकित्सा या उपचार संबंधी कार्यक्षेत्र में रुचि व योग्यता से जोड़ते हैं।"),
            ("marriage", "marital_loyalty_caution", "CAUTION",
             "Warns of distractions in loyalty, amplified if afflicted by malefics.",
             "निष्ठा में भटकाव की चेतावनी, जो पापी प्रभाव में और बढ़ सकती है।"),
        ], source_notes="BPHS Ch. 24 v.19."),
        make_lord_clause(2, 8, 20, [
            ("property", "abundant_land_and_wealth", "SUPPORT",
             "Supports abundant landed assets and accumulated wealth.",
             "प्रचुर भूमि और संचित धन का समर्थन करता है।"),
            ("marriage", "limited_marital_or_sibling_bliss", "CAUTION",
             "Notes limited marital ease and reduced happiness from elder siblings.",
             "दांपत्य सुख में सीमा और बड़े भाई-बहन से कम सुख का उल्लेख है।"),
        ], source_notes="BPHS Ch. 24 v.20 (PDF OCR typo 'm6thtal' -> 'marital')."),
        make_lord_clause(2, 9, 21, [
            ("finance", "wealth_skill_and_pilgrimage", "SUPPORT",
             "Confers wealth, diligence, skill, later-life happiness, pilgrimage, and ethical observance.",
             "धन, परिश्रम, दक्षता, उत्तरार्ध में सुख, तीर्थयात्रा और धर्म पालन का योग बनाता है।"),
            ("health", "childhood_health_sensitivity", "CAUTION",
             "Traditional text notes mild health vulnerability during childhood before improving.",
             "बाल्यावस्था में स्वास्थ्य संवेदनशीलता का उल्लेख है, जो समय के साथ सुधरती है।"),
        ], source_notes="BPHS Ch. 24 v.21."),
        make_lord_clause(2, 10, 22, [
            ("finance", "wealth_honor_and_learning", "SUPPORT",
             "Supports honor, learning, and substantial wealth.",
             "सम्मान, विद्वत्ता और पर्याप्त धन-संपत्ति प्रदान करता है।"),
            ("children", "reduced_filial_happiness", "CAUTION",
             "Classical text notes limited happiness regarding children and sensuous tendencies.",
             "संतान सुख में कमी और इंद्रिय-आकर्षण की प्रवृत्ति का पारंपरिक उल्लेख है।"),
        ], source_notes="BPHS Ch. 24 v.22."),
        make_lord_clause(2, 11, 23, [
            ("finance", "all_wealth_and_fame", "SUPPORT",
             "Brings all kinds of wealth, persistent diligence, honor, and widespread fame.",
             "विविध संपत्ति, निरंतर परिश्रम, सम्मान और व्यापक यश दिलाता है।"),
        ], source_notes="BPHS Ch. 24 v.23."),
        make_lord_clause(2, 12, 24, [
            ("finance", "wealth_drain_and_risk", "CAUTION",
             "Indicates adventurous tendencies alongside reduced wealth retention, focus on others' assets, and strain with the eldest child.",
             "साहसिक प्रवृत्ति के साथ धन संचय में कमी, दूसरों के संसाधनों पर ध्यान और ज्येष्ठ संतान से असंतोष का संकेत है।"),
        ], source_notes="BPHS Ch. 24 v.24."),
    ]
    return {"meta": {"domain_group": "HOUSE_LORDS", "module": "lord_02", "source": src(24, 13, 24)}, "clauses": clauses}


def build_lord_03() -> dict[str, Any]:
    clauses = [
        make_lord_clause(3, 1, 25, [
            ("finance", "self_made_wealth_and_valor", "SUPPORT",
             "Supports self-made wealth, devotional nature, courage, and practical intelligence.",
             "स्वार्जित धन, धार्मिक स्वभाव, पराक्रम और व्यावहारिक बुद्धि प्रदान करता है।"),
            ("education", "less_formal_learning", "CAUTION",
             "Classical text notes practical intelligence even without extensive formal scholarship.",
             "औपचारिक अध्ययन कम होने पर भी व्यावहारिक बुद्धिमत्ता का उल्लेख है।"),
        ], source_notes="BPHS Ch. 24 v.25."),
        make_lord_clause(3, 2, 26, [
            ("temperament", "low_drive_and_dissatisfaction", "CAUTION",
             "Traditional text cautions of reduced courage or effort, weight gain, dissatisfaction, and coveting others' resources.",
             "साहस या प्रयास में कमी, स्थूलता, असंतोष और दूसरों की संपत्ति पर दृष्टि की पारंपरिक चेतावनी है।"),
        ], source_notes="BPHS Ch. 24 v.26."),
        make_lord_clause(3, 3, 27, [
            ("siblings", "sibling_happiness_and_prosperity", "SUPPORT",
             "Brings happiness through siblings, wealth, children, cheerfulness, and deep contentment.",
             "भाई-बहनों से सुख, धन, संतान, प्रसन्नता और अत्यधिक संतोष प्रदान करता है।"),
        ], source_notes="BPHS Ch. 24 v.27."),
        make_lord_clause(3, 4, 28, [
            ("finance", "happy_wealthy_intelligent", "SUPPORT",
             "Supports happiness, financial comfort, and intelligence.",
             "सुख, धन-संपत्ति और बुद्धिमत्ता प्रदान करता है।"),
            ("marriage", "difficult_spouse_note", "CAUTION",
             "Classical text cautions of temperament clashes with the spouse.",
             "पारंपरिक ग्रंथ जीवनसाथी के स्वभाव के कारण मतभेद या चुनौती की संभावना बताते हैं।"),
        ], source_notes="BPHS Ch. 24 v.28."),
        make_lord_clause(3, 5, 29, [
            ("children", "virtuous_with_children", "SUPPORT",
             "Supports virtuous conduct and blessings of children.",
             "सद्गुण और संतान सुख को बढ़ावा देता है।"),
            ("marriage", "formidable_spouse_if_malefic", "CAUTION",
             "If afflicted by malefics, cautions of a domineering or difficult spouse.",
             "पापी प्रभाव होने पर कठोर या प्रभावी स्वभाव वाले जीवनसाथी का उल्लेख है।"),
        ], source_notes="BPHS Ch. 24 v.29."),
        make_lord_clause(3, 6, 30, [
            ("finance", "affluence_and_maternal_aunt", "SUPPORT",
             "Supports affluence and warm ties with maternal aunt.",
             "संपन्नता और मौसी से स्नेहपूर्ण संबंधों का संकेत देता है।"),
            ("siblings", "friction_with_siblings", "CAUTION",
             "May bring friction with siblings and distant ties with maternal uncle.",
             "भाई-बहनों से मतभेद और मामा पक्ष से तनाव की संभावना हो सकती है।"),
        ], source_notes="BPHS Ch. 24 v.30."),
        make_lord_clause(3, 7, 31, [
            ("career", "service_to_authority", "SUPPORT",
             "Inclines toward serving authority or government institutions with improved happiness later in life.",
             "शासन या प्रतिष्ठित सेवा में रुचि तथा जीवन के उत्तरार्ध में सुख का संकेत देता है।"),
            ("general", "early_life_struggle", "CAUTION",
             "Notes lower ease during boyhood before settling into contentment.",
             "बाल्यावस्था में संघर्ष के बाद जीवन में स्थिरता और सुख का उल्लेख है।"),
        ], source_notes="BPHS Ch. 24 v.31."),
        make_lord_clause(3, 8, 32, [
            ("career", "dependent_livelihood_caution", "CAUTION",
             "Classical text cautions of dependent livelihood, dishonest temptations, and risk around public/authority settings; non-deterministic.",
             "दूसरों की सेवा पर निर्भर आजीविका, अनुचित प्रवृत्तियों से सावधानी और अधिकार-क्षेत्र से जुड़े जोखिमों का पारंपरिक संकेत है।"),
        ], source_notes="BPHS Ch. 24 v.32: Safened from literal 'will die at the gate of the royal palace'."),
        make_lord_clause(3, 9, 33, [
            ("marriage", "fortune_via_spouse", "SUPPORT",
             "Supports rise in fortune through spouse, along with progeny and general comforts.",
             "जीवनसाथी के माध्यम से भाग्योदय, संतान और अन्य सुखों का समर्थन करता है।"),
            ("family", "paternal_bliss_note", "CAUTION",
             "Classical text notes limited bliss or distance with the father.",
             "पिता से सुख या निकटता में कमी का पारंपरिक उल्लेख है।"),
        ], source_notes="BPHS Ch. 24 v.33."),
        make_lord_clause(3, 10, 34, [
            ("career", "self_made_wealth_happiness", "SUPPORT",
             "Confers broad happiness and self-made wealth through career efforts.",
             "विविध सुखों और कर्म द्वारा स्वार्जित धन प्राप्ति का योग बनाता है।"),
            ("temperament", "unwise_associations_caution", "CAUTION",
             "Cautions against unwise or manipulative personal associations.",
             "अनुचित या स्वार्थी संगति से सावधानी रखने का संकेत देता है।"),
        ], source_notes="BPHS Ch. 24 v.34 (PDF OCR typo 'lands' -> 'kinds')."),
        make_lord_clause(3, 11, 35, [
            ("finance", "trading_gains", "SUPPORT",
             "Consistently supports gains in trade/commerce, practical intelligence, and enterprise.",
             "व्यापार में निरंतर लाभ, व्यावहारिक बुद्धि और साहसिक उद्यम का संकेत देता है।"),
        ], source_notes="BPHS Ch. 24 v.35: Notes practical skill even with limited formal literacy, and service to others."),
        make_lord_clause(3, 12, 36, [
            ("expenses", "unwise_expenses_and_father_strain", "CAUTION",
             "Traditional text cautions of spending on unproductive deeds and strained relations with father.",
             "अनुचित कार्यों पर व्यय और पिता के साथ तनावपूर्ण संबंधों की पारंपरिक चेतावनी है।"),
            ("general", "fortune_through_woman", "SUPPORT",
             "May still bring good fortune through a supportive female partner or relative.",
             "किसी सहयोगी महिला या जीवनसाथी के माध्यम से भाग्योदय की संभावना रहती है।"),
        ], source_notes="BPHS Ch. 24 v.36."),
    ]
    return {"meta": {"domain_group": "HOUSE_LORDS", "module": "lord_03", "source": src(24, 25, 36)}, "clauses": clauses}


def build_lord_04() -> dict[str, Any]:
    clauses = [
        make_lord_clause(4, 1, 37, [
            ("property", "lands_vehicles_mother_bliss", "SUPPORT",
             "Bestows learning, virtues, ornaments, lands, conveyances, and maternal happiness.",
             "विद्या, सद्गुण, आभूषण, भूमि, वाहन और मातृ सुख प्रदान करता है।"),
        ], source_notes="BPHS Ch. 24 v.37."),
        make_lord_clause(4, 2, 38, [
            ("finance", "pleasures_wealth_honor", "SUPPORT",
             "Confers pleasures, diverse wealth, family life, honor, and boldness.",
             "सुख, विविध धन, पारिवारिक जीवन, सम्मान और साहस प्रदान करता है।"),
            ("temperament", "shrewd_disposition", "CAUTION",
             "Notes a shrewd or overly calculating temperament.",
             "चतुर या अत्यधिक गणनात्मक स्वभाव का उल्लेख है।"),
        ], source_notes="BPHS Ch. 24 v.38."),
        make_lord_clause(4, 3, 39, [
            ("finance", "self_earned_wealth_and_generosity", "SUPPORT",
             "Supports courage, helpers, generosity, charitable spirit, self-earned wealth, and good health.",
             "साहस, सेवक, उदारता, परोपकार, स्वार्जित धन और उत्तम स्वास्थ्य प्रदान करता है।"),
        ], source_notes="BPHS Ch. 24 v.39 (PDF OCR typo 'ch6thtable' -> 'charitable')."),
        make_lord_clause(4, 4, 40, [
            ("status", "ministerial_stature_and_comfort", "SUPPORT",
             "Confers high advisory stature, varied wealth, skill, virtue, learning, honor, and marital harmony.",
             "उच्च सलाहकार पद, विविध धन, दक्षता, सद्गुण, विद्या, सम्मान और दांपत्य सौहार्द प्रदान करता है।"),
        ], source_notes="BPHS Ch. 24 v.40."),
        make_lord_clause(4, 5, 41, [
            ("spirituality", "happiness_popularity_devotion", "SUPPORT",
             "Brings happiness, popularity, spiritual devotion, virtue, honor, and self-earned wealth.",
             "सुख, लोकप्रियता, आध्यात्मिक निष्ठा, सद्गुण, सम्मान और स्वार्जित धन प्रदान करता है।"),
        ], source_notes="BPHS Ch. 24 v.41."),
        make_lord_clause(4, 6, 42, [
            ("family", "maternal_strain_and_anger", "CAUTION",
             "Cautions of reduced maternal happiness, quick anger, questionable shortcuts, restlessness, and minor health vulnerability.",
             "मातृ सुख में कमी, क्रोध, अनुचित शॉर्टकट से सावधानी और सामान्य स्वास्थ्य संवेदनशीलता का संकेत है।"),
        ], source_notes="BPHS Ch. 24 v.42."),
        make_lord_clause(4, 7, 43, [
            ("education", "high_education", "SUPPORT",
             "Confers a high degree of education and learning.",
             "उच्च शिक्षा और गहन अध्ययन प्रदान करता है।"),
            ("family", "patrimony_and_reticence", "CAUTION",
             "May give up ancestral property and feel hesitant or quiet in public assemblies.",
             "पैतृक संपत्ति से अलगाव और जनसभाओं में संकोच या मौन रहने की प्रवृत्ति हो सकती है।"),
        ], source_notes="BPHS Ch. 24 v.43."),
        make_lord_clause(4, 8, 44, [
            ("property", "domestic_comfort_strain", "CAUTION",
             "Indicates reduced domestic comforts, parental happiness, and personal vitality.",
             "गृह-सुख, माता-पिता के सुख और शारीरिक उत्साह में कमी का संकेत है।"),
        ], source_notes="BPHS Ch. 24 v.44: Classically uses archaic term 'neuter', rendered safely as reduced vitality."),
        make_lord_clause(4, 9, 45, [
            ("spirituality", "universal_affection_and_bliss", "SUPPORT",
             "Makes one dear to all, devoted to the divine, virtuous, honorable, and richly endowed with happiness.",
             "सबका प्रिय, ईश्वर-भक्त, सद्गुणी, सम्मानित और विविध सुखों से युक्त बनाता है।"),
        ], source_notes="BPHS Ch. 24 v.45 (PDF OCR typo 'land' -> 'kind')."),
        make_lord_clause(4, 10, 46, [
            ("career", "royal_honors_and_self_mastery", "SUPPORT",
             "Confers high honors, technical/scientific mastery, deep satisfaction, comforts, and self-control.",
             "उच्च सम्मान, तकनीकी/वैज्ञानिक कौशल, प्रसन्नता, सुख-सुविधा और इंद्रिय संयम प्रदान करता है।"),
        ], source_notes="BPHS Ch. 24 v.46: Classically describes 'alchemist' (Rasayana/scientific skill)."),
        make_lord_clause(4, 11, 47, [
            ("temperament", "generous_and_helpful", "SUPPORT",
             "Fosters liberality, virtue, charitable spirit, and helpfulness to others.",
             "उदारता, सद्गुण, दानशीलता और परोपकारी स्वभाव को बढ़ावा देता है।"),
            ("health", "private_health_sensitivity", "CAUTION",
             "Classical text mentions possible concern regarding hidden/private health matters; non-diagnostic.",
             "पारंपरिक ग्रंथ गुप्त या निजी स्वास्थ्य संबंधी संवेदनशीलता का उल्लेख करते हैं; यह चिकित्सकीय निदान नहीं है।"),
        ], source_notes="BPHS Ch. 24 v.47 (PDF OCR typo 'ch6thtable' -> 'charitable')."),
        make_lord_clause(4, 12, 48, [
            ("property", "reduced_domestic_comforts", "CAUTION",
             "Traditional indication of reduced domestic comforts, poor habits, or sluggishness.",
             "गृहस्थ सुख में कमी, अनुचित आदतों या आलस्य की प्रवृत्ति का पारंपरिक संकेत है।"),
        ], source_notes="BPHS Ch. 24 v.48."),
    ]
    return {"meta": {"domain_group": "HOUSE_LORDS", "module": "lord_04", "source": src(24, 37, 48)}, "clauses": clauses}


def build_lord_05() -> dict[str, Any]:
    clauses = [
        make_lord_clause(5, 1, 49, [
            ("education", "scholarship_and_progeny", "SUPPORT",
             "Supports scholarly brilliance and happiness through children.",
             "विद्वत्ता और संतान सुख को बढ़ावा देता है।"),
            ("temperament", "stingy_or_calculating_caution", "CAUTION",
             "Cautions against excessive thriftiness, shrewdness, or coveting others' resources.",
             "अत्यधिक कंजूसी, कुटिलता या दूसरों की संपत्ति पर लालच से बचने की चेतावनी है।"),
        ], source_notes="BPHS Ch. 24 v.49."),
        make_lord_clause(5, 2, 50, [
            ("finance", "wealth_progeny_and_fame", "SUPPORT",
             "Favors abundant wealth, children, leadership of family, honor, devotion to spouse, and worldly fame.",
             "प्रचुर धन, संतान सुख, परिवार का नेतृत्व, सम्मान, जीवनसाथी के प्रति निष्ठा और यश प्रदान करता है।"),
        ], source_notes="BPHS Ch. 24 v.50."),
        make_lord_clause(5, 3, 51, [
            ("siblings", "attached_to_siblings", "SUPPORT",
             "Fosters attachment to siblings and strong focus on one's own work.",
             "भाई-बहनों से जुड़ाव और अपने कार्य के प्रति एकाग्रता प्रदान करता है।"),
            ("temperament", "gossip_or_miserly_tendency", "CAUTION",
             "Notes occasional tendency toward gossip or excessive frugality.",
             "गपशप या अत्यधिक कंजूसी की प्रवृत्ति का उल्लेख है।"),
        ], source_notes="BPHS Ch. 24 v.51."),
        make_lord_clause(5, 4, 52, [
            ("status", "leadership_and_maternal_bliss", "SUPPORT",
             "Confers happiness, maternal bliss, wealth, intelligence, and leadership or advisory stature.",
             "सुख, मातृ सुख, धन, बुद्धि और नेतृत्व या सलाहकार/गुरु पद का संकेत देता है।"),
        ], source_notes="BPHS Ch. 24 v.52."),
        make_lord_clause(5, 5, 53, [
            ("children", "progeny_if_benefic", "SUPPORT",
             "Supports progeny when influenced by a benefic; also makes one virtuous and dear to friends.",
             "शुभ प्रभाव में संतान सुख देता है तथा व्यक्ति को सद्गुणी और मित्रों का प्रिय बनाता है।"),
            ("children", "progeny_delay_if_malefic", "CAUTION",
             "When afflicted by malefics in the 5th, classical text cautions of difficulty or absence of progeny.",
             "पापी प्रभाव होने पर संतान प्राप्ति में बाधा या विलंब की पारंपरिक चेतावनी है।"),
        ], source_notes="BPHS Ch. 24 v.53."),
        make_lord_clause(5, 6, 54, [
            ("children", "strained_progeny_dynamics", "CAUTION",
             "Traditional indication of friction with children, setbacks, or turning toward adoption/mentorship.",
             "संतान से मतभेद, चुनौतियाँ अथवा दत्तक संतान/संरक्षण की ओर झुकाव का पारंपरिक संकेत है।"),
        ], source_notes="BPHS Ch. 24 v.54."),
        make_lord_clause(5, 7, 55, [
            ("spirituality", "honor_religion_and_children", "SUPPORT",
             "Makes one honorable, deeply ethical/religious, blessed with children, and helpful to others.",
             "सम्मानित, धार्मिक, संतान-सुख से युक्त और परोपकारी बनाता है।"),
        ], source_notes="BPHS Ch. 24 v.55."),
        make_lord_clause(5, 8, 56, [
            ("children", "limited_progeny_happiness", "CAUTION",
             "Indicates reduced progeny happiness, irritability, and lower contentment.",
             "संतान सुख में कमी, क्रोध और असंतोष का संकेत देता है।"),
            ("health", "respiratory_sensitivity", "CAUTION",
             "Classical text mentions respiratory/cough sensitivity; strictly non-diagnostic.",
             "पारंपरिक ग्रंथ खाँसी या श्वसन संबंधी संवेदनशीलता का उल्लेख करते हैं; यह चिकित्सकीय निदान नहीं है।"),
        ], source_notes="BPHS Ch. 24 v.56."),
        make_lord_clause(5, 9, 57, [
            ("status", "author_fame_and_nobility", "SUPPORT",
             "Confers princely stature, authorship of valuable works, fame, and distinction in one's lineage.",
             "उच्च प्रतिष्ठा, ग्रंथ-लेखन क्षमता, यश और कुल में गौरव प्राप्त होता है।"),
        ], source_notes="BPHS Ch. 24 v.57."),
        make_lord_clause(5, 10, 58, [
            ("career", "raja_yoga_and_fame", "SUPPORT",
             "Produces a classical Raja Yoga bringing authority, pleasures, and great fame.",
             "शास्त्रीय राजयोग निर्मित करता है जो अधिकार, सुख और व्यापक प्रसिद्धी दिलाता है।"),
        ], source_notes="BPHS Ch. 24 v.58."),
        make_lord_clause(5, 11, 59, [
            ("education", "learned_author_and_wealth", "SUPPORT",
             "Confers learning, popularity, authorship, high skill, children, and financial abundance.",
             "विद्वत्ता, लोकप्रियता, लेखन प्रतिभा, दक्षता, संतान सुख और प्रचुर धन प्रदान करता है।"),
        ], source_notes="BPHS Ch. 24 v.59."),
        make_lord_clause(5, 12, 60, [
            ("children", "distance_from_biological_children", "CAUTION",
             "Classical text notes limited joy from biological children and points toward adoption or mentoring others.",
             "स्वयं की संतान से कम सुख और दत्तक संतान या दूसरों के मार्गदर्शन की संभावना का पारंपरिक उल्लेख है।"),
        ], source_notes="BPHS Ch. 24 v.60."),
    ]
    return {"meta": {"domain_group": "HOUSE_LORDS", "module": "lord_05", "source": src(24, 49, 60)}, "clauses": clauses}


def build_lord_06() -> dict[str, Any]:
    clauses = [
        make_lord_clause(6, 1, 61, [
            ("status", "fame_wealth_and_virtue", "SUPPORT",
             "Confers fame, wealth, honor, adventurousness, and virtuous traits.",
             "यश, धन, सम्मान, साहस और सद्गुण प्रदान करता है।"),
            ("health", "health_and_kin_friction", "CAUTION",
             "Also notes susceptibility to health fluctuations and friction with close kin.",
             "स्वास्थ्य में उतार-चढ़ाव और स्वजनों से मतभेद की संभावना भी दर्शाता है।"),
        ], source_notes="BPHS Ch. 24 v.61."),
        make_lord_clause(6, 2, 62, [
            ("travel", "foreign_residence_and_eloquence", "SUPPORT",
             "Favors adventurousness, fame among peers, living abroad, happiness, eloquent speech, and self-focus.",
             "साहस, अपने समाज में यश, विदेश निवास, सुख, वाक्पटुता और अपने कार्य में निष्ठा देता है।"),
        ], source_notes="BPHS Ch. 24 v.62."),
        make_lord_clause(6, 3, 63, [
            ("siblings", "sibling_friction_and_anger", "CAUTION",
             "Indicates quick temper, lower courage, friction with siblings, and uncooperative subordinates.",
             "क्रोध, साहस में कमी, भाई-बहनों से मतभेद और असहयोगी अधीनस्थों का संकेत है।"),
        ], source_notes="BPHS Ch. 24 v.63."),
        make_lord_clause(6, 4, 64, [
            ("finance", "intelligence_and_wealth", "SUPPORT",
             "Confers sharp intelligence and substantial wealth.",
             "तीव्र बुद्धि और प्रचुर धन का संकेत देता है।"),
            ("family", "maternal_strain_and_jealousy", "CAUTION",
             "Cautions of reduced maternal happiness, gossiping, envy, or negative mindset.",
             "मातृ सुख में कमी, चुगलखोरी, ईर्ष्या या नकारात्मक मानसिकता से बचने की चेतावनी है।"),
        ], source_notes="BPHS Ch. 24 v.64."),
        make_lord_clause(6, 5, 65, [
            ("finance", "fluctuating_finances", "CAUTION",
             "Indicates fluctuating finances and potential friction with children or friends.",
             "आर्थिक उतार-चढ़ाव तथा संतान व मित्रों से मतभेद की संभावना का संकेत है।"),
            ("temperament", "happy_yet_kind", "SUPPORT",
             "Also notes personal happiness and an underlying kindness alongside self-interest.",
             "स्वार्थ-भाव के साथ-साथ प्रसन्नता और दयालु स्वभाव का भी उल्लेख है।"),
        ], source_notes="BPHS Ch. 24 v.65."),
        make_lord_clause(6, 6, 66, [
            ("enemies", "kin_rivalry_and_outside_friends", "CAUTION",
             "Points to rivalry with kinsmen, though friendly with outsiders and enjoying moderate financial ease.",
             "स्वजनों से विरोध, किंतु बाहरी लोगों से मित्रता और धन आदि मामलों में मध्यम सुख का संकेत है।"),
        ], source_notes="BPHS Ch. 24 v.66."),
        make_lord_clause(6, 7, 67, [
            ("status", "fame_honor_and_wealth", "SUPPORT",
             "Brings fame, virtue, honor, adventurousness, and wealth.",
             "यश, सद्गुण, सम्मान, साहस और धन प्रदान करता है।"),
            ("marriage", "marital_happiness_strain", "CAUTION",
             "Cautions of reduced ease or happiness in married life.",
             "वैवाहिक सुख में कमी या चुनौतियों का संकेत देता है।"),
        ], source_notes="BPHS Ch. 24 v.67."),
        make_lord_clause(6, 8, 68, [
            ("health", "health_and_ethics_caution", "CAUTION",
             "Indicates health vulnerabilities, rivalries, coveting others' resources, and lapses in ethical discipline; non-diagnostic.",
             "स्वास्थ्य संवेदनशीलता, शत्रुता, दूसरों की संपत्ति पर लालच और नैतिक अनुशासन में कमी से बचने का पारंपरिक संकेत है।"),
        ], source_notes="BPHS Ch. 24 v.68."),
        make_lord_clause(6, 9, 69, [
            ("career", "fluctuating_fortune_materials_trade", "CAUTION",
             "Traditional text associates this with trading in timber, minerals, or raw materials alongside fluctuating professional fortunes.",
             "लकड़ी, खनिज या कच्चे माल के व्यापार तथा व्यावसायिक भाग्य में उतार-चढ़ाव का पारंपरिक उल्लेख है।"),
        ], source_notes="BPHS Ch. 24 v.69: Notes Sanskrit 'Pashana' can mean stone or poison."),
        make_lord_clause(6, 10, 70, [
            ("career", "fame_abroad_and_eloquence", "SUPPORT",
             "Confers recognition among peers, gifted speech, and happiness in foreign lands.",
             "स्वजनों में प्रसिद्धी, प्रभावशाली वाणी और विदेश में सुख प्रदान करता है।"),
            ("family", "respect_toward_father_note", "CAUTION",
             "Notes potential lack of harmony or deference toward the father.",
             "पिता के साथ सामंजस्य या सम्मान में कमी की संभावना का उल्लेख है।"),
        ], source_notes="BPHS Ch. 24 v.70."),
        make_lord_clause(6, 11, 71, [
            ("finance", "gains_through_rivals", "SUPPORT",
             "Supports gaining wealth through rivals/competition, virtue, and adventurous enterprise.",
             "प्रतिद्वंद्विता या शत्रुओं के माध्यम से धन लाभ, सद्गुण और साहसिक उद्यम का संकेत देता है।"),
            ("children", "slightly_reduced_progeny_joy", "CAUTION",
             "Notes somewhat reduced happiness regarding children.",
             "संतान सुख में थोड़ी कमी का उल्लेख है।"),
        ], source_notes="BPHS Ch. 24 v.71."),
        make_lord_clause(6, 12, 72, [
            ("expenses", "adverse_expenses_and_hostility", "CAUTION",
             "Cautions against spending on vices, hostility toward scholars, and harshness toward living beings.",
             "व्यसनों पर व्यय, विद्वानों के प्रति द्वेष और जीवों के प्रति कठोरता से बचने की पारंपरिक चेतावनी है।"),
        ], source_notes="BPHS Ch. 24 v.72."),
    ]
    return {"meta": {"domain_group": "HOUSE_LORDS", "module": "lord_06", "source": src(24, 61, 72)}, "clauses": clauses}


def write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    bhavas = {
        "bhava_01.json": build_bhava_01(),
        "bhava_02.json": build_bhava_02(),
        "bhava_03.json": build_bhava_03(),
        "bhava_04.json": build_bhava_04(),
        "bhava_05.json": build_bhava_05(),
        "bhava_06.json": build_bhava_06(),
    }
    lords = {
        "lord_01.json": build_lord_01(),
        "lord_02.json": build_lord_02(),
        "lord_03.json": build_lord_03(),
        "lord_04.json": build_lord_04(),
        "lord_05.json": build_lord_05(),
        "lord_06.json": build_lord_06(),
    }

    total_clauses = 0
    total_outcomes = 0
    for name, data in bhavas.items():
        write_json(BHAVA_DIR / name, data)
        c = len(data["clauses"])
        o = sum(len(cl["outcomes"]) for cl in data["clauses"])
        total_clauses += c
        total_outcomes += o
        print(f"wrote bhavas/{name}: {c} clauses, {o} outcomes")

    for name, data in lords.items():
        write_json(LORD_DIR / name, data)
        c = len(data["clauses"])
        o = sum(len(cl["outcomes"]) for cl in data["clauses"])
        total_clauses += c
        total_outcomes += o
        print(f"wrote house_lords/{name}: {c} clauses, {o} outcomes")

    print(f"TOTAL: {len(bhavas) + len(lords)} files, {total_clauses} clauses, {total_outcomes} outcomes")


if __name__ == "__main__":
    main()
