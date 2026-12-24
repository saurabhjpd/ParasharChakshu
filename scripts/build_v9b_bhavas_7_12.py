#!/usr/bin/env python3
"""Build V9B classical knowledge JSON files for Bhavas 7-12 and House Lords 7-12.

Source: Brihat Parashara Hora Shastra (Santhanam translation, S3 PDF text extract).
  - Ch. 18 (7th House) -> bhavas/bhava_07.json
  - Ch. 19 (8th House) -> bhavas/bhava_08.json
  - Ch. 20 (9th House) -> bhavas/bhava_09.json
  - Ch. 21 (10th House) -> bhavas/bhava_10.json
  - Ch. 22 (11th House) -> bhavas/bhava_11.json
  - Ch. 23 (12th House) -> bhavas/bhava_12.json
  - Ch. 24 vv. 73-144 (Lords 7-12 in Houses 1-12, 6 x 12 = 72 placements)
    -> house_lords/lord_07.json .. house_lords/lord_12.json

All clauses and outcomes strictly obey SCHEMA_V9_V11.md:
  - expert_review_status: "NOT_REVIEWED"
  - scoring_eligibility: false
  - Bilingual EN + HI atomic outcomes
  - Safe framing (no deterministic death, medical diagnosis, or guaranteed harm)
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
CLASSICAL_DIR = ROOT / "src" / "parashar" / "knowledge" / "classical"
BHAVAS_DIR = CLASSICAL_DIR / "bhavas"
LORDS_DIR = CLASSICAL_DIR / "house_lords"

SOURCE_BOOK = "Brihat Parashara Hora Shastra"
SOURCE_EDITION = "BPHS_SANTHANAM_S3_PDF"
SOURCE_URL = "https://vedic-astro.s3.amazonaws.com/books/bhrihat_parasara_hora_shastra.pdf"


def _source(chapter: int, verse_start: int, verse_end: int, *, include_url: bool = False) -> dict[str, Any]:
    src: dict[str, Any] = {
        "book": SOURCE_BOOK,
        "edition": SOURCE_EDITION,
        "chapter": chapter,
        "verse_start": verse_start,
        "verse_end": verse_end,
    }
    if include_url:
        src["url"] = SOURCE_URL
    return src


def _meta(domain_group: str, module: str, chapter: int, verse_start: int, verse_end: int) -> dict[str, Any]:
    return {
        "domain_group": domain_group,
        "module": module,
        "source": _source(chapter, verse_start, verse_end, include_url=True),
    }


def _leaf(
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


def _outcome(
    clause_id: str,
    idx: int,
    domain: str,
    event: str,
    direction: str,
    en: str,
    hi: str,
    event_keys: list[str] | None = None,
) -> dict[str, Any]:
    return {
        "outcome_id": f"{clause_id}-O{idx}",
        "clause_id": clause_id,
        "domain": domain,
        "event": event,
        "event_keys": event_keys if event_keys is not None else [],
        "direction": direction,
        "en": en,
        "hi": hi,
        "expert_review_status": "NOT_REVIEWED",
        "scoring_eligibility": False,
    }


def _clause(
    clause_id: str,
    parent_passage: str,
    chapter: int,
    verse_start: int,
    verse_end: int,
    category: str,
    subject_house: int,
    conditions: dict[str, Any],
    outcomes_spec: list[tuple[str, str, str, str, str]],
    *,
    subject_planet: str | None = None,
    reference_frame: str = "FROM_LAGNA",
    unconditional: bool = False,
    exceptions: list[Any] | None = None,
    cancellations: list[Any] | None = None,
    source_notes: str = "",
    ambiguities: list[str] | None = None,
) -> dict[str, Any]:
    outcomes = [
        _outcome(clause_id, idx, dom, evt, direction, en, hi)
        for idx, (dom, evt, direction, en, hi) in enumerate(outcomes_spec, start=1)
    ]
    return {
        "clause_id": clause_id,
        "parent_passage": parent_passage,
        "source": _source(chapter, verse_start, verse_end),
        "category": category,
        "period": {"md": None, "ad": None, "pd": None},
        "scope": "NATAL",
        "subject_house": subject_house,
        "subject_planet": subject_planet,
        "reference_frame": reference_frame,
        "unconditional": unconditional,
        "conditions": conditions,
        "exceptions": exceptions if exceptions is not None else [],
        "cancellations": cancellations if cancellations is not None else [],
        "outcomes": outcomes,
        "source_notes": source_notes,
        "ambiguities": ambiguities if ambiguities is not None else [],
        "expert_review_status": "NOT_REVIEWED",
        "scoring_eligibility": False,
        "status": "YELLOW",
    }


def build_bhava_07() -> dict[str, Any]:
    """BPHS Ch. 18 — Effects of the 7th House (vv. 1-42)."""
    pp = "BPHS-018-BHAVA-07"
    clauses = [
        _clause(
            "V9-BHAVA-07-C01", pp, 18, 1, 1, "BHAVA", 7,
            _leaf("V9-BHAVA-07-C01-L1", "LORD_07", "DIGNITY", "IN", ["OWN", "EXALTED"]),
            [
                ("marriage", "marital_happiness", "SUPPORT",
                 "With the 7th lord in its own sign or exaltation, the native is traditionally indicated to derive full happiness through spouse and marriage.",
                 "सप्तमेश के स्वराशि या उच्च राशि में स्थित होने पर जीवनसाथी और विवाह से पूर्ण सुख प्राप्त होने का शास्त्रीय संकेत मिलता है।"),
            ],
            subject_planet="LORD_07",
            source_notes="Ch. 18 v.1: 7th lord in own rashi or exaltation.",
        ),
        _clause(
            "V9-BHAVA-07-C02", pp, 18, 2, 2, "BHAVA", 7,
            {
                "all": [
                    _leaf("V9-BHAVA-07-C02-L1", "LORD_07", "HOUSE", "IN", [6, 8, 12]),
                    _leaf("V9-BHAVA-07-C02-L2", "LORD_07", "DIGNITY", "NOT_IN", ["OWN", "EXALTED"]),
                ]
            },
            [
                ("marriage", "spouse_health_vulnerability", "CAUTION",
                 "When the 7th lord is placed in the 6th, 8th, or 12th house without own-sign or exaltation dignity, the spouse may experience heightened health sensitivity or recurring strain.",
                 "सप्तमेश के छठे, आठवें या बारहवें भाव में स्वराशि अथवा उच्च के बिना स्थित होने पर जीवनसाथी के स्वास्थ्य में संवेदनशीलता या बार-बार तनाव की आशंका रहती है।"),
            ],
            subject_planet="LORD_07",
            exceptions=["Exception stated in Ch. 18 v.2: does not apply when the 7th lord is in own house or exaltation."],
            source_notes="Ch. 18 v.2: explicitly exempted for own or exalted placement.",
        ),
        _clause(
            "V9-BHAVA-07-C03", pp, 18, 3, 3, "BHAVA", 7,
            _leaf("V9-BHAVA-07-C03-L1", "VE", "HOUSE", "EQ", 7),
            [
                ("marriage", "strong_sensual_desire", "CAUTION",
                 "Venus placed in the 7th house is classically associated with heightened sensual desire and strong attachment to romantic pursuits.",
                 "सप्तम भाव में शुक्र की स्थिति को शास्त्रीय रूप से अत्यधिक कामेच्छा और भोग-विलास के प्रति तीव्र आकर्षण से जोड़ा जाता है।"),
            ],
            subject_planet="VE",
            source_notes="Ch. 18 v.3 first sentence. Second sentence separated into C04.",
        ),
        _clause(
            "V9-BHAVA-07-C04", pp, 18, 3, 3, "BHAVA", 7,
            _leaf("V9-BHAVA-07-C04-L1", "VE", "ASPECTED_BY_MALEFIC", "EQ", True),
            [
                ("marriage", "marital_separation_risk", "CAUTION",
                 "When Venus as marriage significator is afflicted by malefic association in any house, classical texts warn of potential strain, separation, or vulnerability in marriage.",
                 "विवाह कारक शुक्र के किसी भी भाव में पाप ग्रह के योग या प्रभाव से पीड़ित होने पर वैवाहिक जीवन में तनाव, विच्छेद या प्रतिकूलता की संभावना बताई गई है।"),
            ],
            subject_planet="VE",
            source_notes="Ch. 18 v.3 second sentence; text says 'conjunct a malefic in any House'. Safely framed without deterministic loss claims.",
            ambiguities=["Leaf approximates 'conjunct a malefic' using available malefic influence attribute pending explicit conjunction-by-nature check."],
        ),
        _clause(
            "V9-BHAVA-07-C05", pp, 18, 4, 5, "BHAVA", 7,
            {
                "all": [
                    _leaf("V9-BHAVA-07-C05-L1", "LORD_07", "STRENGTH", "GTE", 1.0),
                    _leaf("V9-BHAVA-07-C05-L2", "LORD_07", "BENEFIC_INFLUENCE", "EQ", True),
                ]
            },
            [
                ("wealth", "prosperity_and_resources", "SUPPORT",
                 "A strong 7th lord associated with or aspected by a benefic supports wealth and material prosperity.",
                 "बलवान सप्तमेश का शुभ ग्रह से युत या दृष्ट होना धन-समृद्धि और साधनों में सहायक होता है।"),
                ("reputation", "honour_and_fortune", "SUPPORT",
                 "The same configuration traditionally indicates honour, happiness, and general good fortune.",
                 "यही योग पारंपरिक रूप से मान-सम्मान, सुख और सौभाग्य का संकेत देता है।"),
            ],
            subject_planet="LORD_07",
            source_notes="Ch. 18 vv.4-5 first half: strong 7th lord conjunct or aspected by benefic.",
        ),
        _clause(
            "V9-BHAVA-07-C06", pp, 18, 4, 5, "BHAVA", 7,
            {
                "any": [
                    _leaf("V9-BHAVA-07-C06-L1", "LORD_07", "DIGNITY", "IN", ["DEBILITATED", "ENEMY"]),
                    _leaf("V9-BHAVA-07-C06-L2", "LORD_07", "COMBUST", "EQ", True),
                ]
            },
            [
                ("marriage", "marital_challenges_multiple_unions", "CAUTION",
                 "When the 7th lord is debilitated, combust, or in an enemy sign, classical doctrine cautions of marital strain, spouse health vulnerability, or multiple relationship cycles.",
                 "सप्तमेश के नीच, अस्त या शत्रु राशि में होने पर वैवाहिक कठिनाइयों, जीवनसाथी के स्वास्थ्य तनाव या एकाधिक विवाह-चक्रों की संभावना मानी जाती है।"),
            ],
            subject_planet="LORD_07",
            source_notes="Ch. 18 vv.4-5 second half.",
        ),
        _clause(
            "V9-BHAVA-07-C07", pp, 18, 6, 6, "BHAVA", 7,
            {
                "all": [
                    _leaf("V9-BHAVA-07-C07-L1", "LORD_07", "SIGN", "IN", [2, 7, 10, 11]),
                    _leaf("V9-BHAVA-07-C07-L2", "LORD_07", "ASPECTED_BY_BENEFIC", "EQ", True),
                ]
            },
            [
                ("marriage", "multiple_relationship_tendency", "CAUTION",
                 "The 7th lord placed in a sign of Saturn or Venus while receiving a benefic aspect is classically linked with the possibility of more than one marriage or major partnership.",
                 "सप्तमेश के शनि या शुक्र की राशि में स्थित होकर शुभ ग्रह से दृष्ट होने पर एक से अधिक विवाह या प्रमुख संबंधों की संभावना बताई गई है।"),
            ],
            subject_planet="LORD_07",
            source_notes="Ch. 18 v.6. Signs: Taurus(2), Libra(7) for Venus; Capricorn(10), Aquarius(11) for Saturn.",
        ),
        _clause(
            "V9-BHAVA-07-C08", pp, 18, 7, 7, "BHAVA", 7,
            _leaf("V9-BHAVA-07-C08-L1", "SU", "HOUSE", "EQ", 7),
            [
                ("marriage", "strained_partnership_dynamics", "CAUTION",
                 "The Sun in the 7th house classically indicates unconventional or distant partnership associations and requires conscious balance of ego in marriage.",
                 "सप्तम भाव में सूर्य की स्थिति शास्त्रीय रूप से असामान्य या दूरस्थ संबंधों तथा विवाह में अहंकार संतुलन की आवश्यकता दर्शाती है।"),
            ],
            subject_planet="SU",
            source_notes="Ch. 18 vv.7-8 (Sun clause).",
        ),
        _clause(
            "V9-BHAVA-07-C09", pp, 18, 7, 7, "BHAVA", 7,
            _leaf("V9-BHAVA-07-C09-L1", "JU", "HOUSE", "EQ", 7),
            [
                ("marriage", "virtuous_or_learned_partner", "SUPPORT",
                 "Jupiter in the 7th house is classically associated with association or union involving cultured, virtuous, or learned partners.",
                 "सप्तम भाव में बृहस्पति की स्थिति पारंपरिक रूप से संस्कारी, गुणी या विद्वान जीवनसाथी व संगति से जोड़ी जाती है।"),
            ],
            subject_planet="JU",
            source_notes="Ch. 18 vv.7-8 (Jupiter clause); Sanskrit text refers to brahmin spouse/virtuous association.",
        ),
        _clause(
            "V9-BHAVA-07-C10", pp, 18, 8, 9, "BHAVA", 7,
            _leaf("V9-BHAVA-07-C10-L1", "SA", "HOUSE", "EQ", 7),
            [
                ("marriage", "spouse_vitality_strain", "CAUTION",
                 "Saturn placed in the 7th house classically indicates potential delay, seriousness, or lower physical vitality in partnership matters.",
                 "सप्तम भाव में शनि की स्थिति विवाह में विलंब, गंभीरता या जीवनसाथी की शारीरिक स्फूर्ति में कमी की संभावना दर्शाती है।"),
            ],
            subject_planet="SA",
            source_notes="Ch. 18 vv.8-9 (Saturn clause).",
        ),
        _clause(
            "V9-BHAVA-07-C11", pp, 18, 10, 11, "BHAVA", 7,
            {
                "all": [
                    _leaf("V9-BHAVA-07-C11-L1", "LORD_07", "SIGN_LORD", "IN", ["SA", "MA"]),
                ]
            },
            [
                ("marriage", "unconventional_or_conflicted_marriage", "CAUTION",
                 "When the 7th house is owned or heavily influenced by Saturn or Mars, classical texts warn of unconventional relationships or loyalty challenges in marriage.",
                 "जब सप्तम भाव का स्वामी या प्रभावक शनि अथवा मंगल हो, तो शास्त्रीय ग्रंथ अपरंपरागत संबंधों या वैवाहिक निष्ठा से जुड़ी चुनौतियों के प्रति सचेत करते हैं।"),
            ],
            source_notes="Ch. 18 vv.10-13. Note: source refers to 7th house occupied or owned by Saturn/Mars.",
            ambiguities=["Full clause also mentions malefics in 12th/7th with decreasing Moon in 5th; isolated here to Saturn/Mars 7th-house rulership cue."],
        ),
        _clause(
            "V9-BHAVA-07-C12", pp, 18, 14, 15, "BHAVA", 7,
            {
                "all": [
                    _leaf("V9-BHAVA-07-C12-L1", "LORD_07", "DIGNITY", "EQ", "EXALTED"),
                    _leaf("V9-BHAVA-07-C12-L2", "LORD_01", "HOUSE", "EQ", 7),
                    _leaf("V9-BHAVA-07-C12-L3", "LORD_01", "STRENGTH", "GTE", 1.0),
                ]
            },
            [
                ("marriage", "virtuous_spouse_and_lineage", "SUPPORT",
                 "When the 7th lord is exalted and a strong lagna lord occupies the 7th house with benefic support, the native is traditionally blessed with a virtuous spouse and enduring family lineage.",
                 "सप्तमेश उच्च का हो तथा बलवान लग्नेश शुभ प्रभाव सहित सप्तम भाव में हो, तो गुणी जीवनसाथी और वंश-वृद्धि का शुभ योग बनता है।"),
            ],
            subject_planet="LORD_07",
            source_notes="Ch. 18 vv.14-15: also requires a benefic occupying the 7th house.",
        ),
        _clause(
            "V9-BHAVA-07-C13", pp, 18, 16, 17, "BHAVA", 7,
            {
                "all": [
                    _leaf("V9-BHAVA-07-C13-L1", "LORD_07", "STRENGTH", "LT", 1.0),
                    _leaf("V9-BHAVA-07-C13-L2", "LORD_07", "HOUSE", "IN", [6, 8, 12]),
                ]
            },
            [
                ("marriage", "severe_marital_vulnerability", "CAUTION",
                 "A weak 7th lord relegated to the 6th, 8th, or 12th house indicates heightened vulnerability and instability in marriage requiring careful mutual care and support.",
                 "निर्बल सप्तमेश के छठे, आठवें या बारहवें भाव में स्थित होने पर वैवाहिक जीवन में अत्यधिक संवेदनशीलता और अस्थिरता की आशंका रहती है।"),
            ],
            subject_planet="LORD_07",
            source_notes="Ch. 18 vv.16-17. Safely framed without deterministic death claims.",
        ),
        _clause(
            "V9-BHAVA-07-C14", pp, 18, 18, 18, "BHAVA", 7,
            {
                "all": [
                    _leaf("V9-BHAVA-07-C14-L1", "MO", "HOUSE", "EQ", 7),
                    _leaf("V9-BHAVA-07-C14-L2", "LORD_07", "HOUSE", "EQ", 12),
                    _leaf("V9-BHAVA-07-C14-L3", "VE", "STRENGTH", "LT", 1.0),
                ]
            },
            [
                ("marriage", "reduced_conjugal_felicity", "CAUTION",
                 "With the Moon in the 7th house, the 7th lord in the 12th, and Venus weak, classical doctrine indicates reduced conjugal harmony and emotional fulfilment in marriage.",
                 "सप्तम भाव में चंद्रमा, बारहवें में सप्तमेश और निर्बल शुक्र होने पर दांपत्य सुख और भावनात्मक सामंजस्य में कमी की संभावना रहती है।"),
            ],
            subject_planet="MO",
            source_notes="Ch. 18 v.18: classic triad for lack of conjugal felicity.",
        ),
        _clause(
            "V9-BHAVA-07-C15", pp, 18, 22, 22, "BHAVA", 7,
            {
                "all": [
                    _leaf("V9-BHAVA-07-C15-L1", "LORD_07", "HOUSE", "IN", [9]),
                    _leaf("V9-BHAVA-07-C15-L2", "VE", "DIGNITY", "IN", ["OWN", "EXALTED"]),
                ]
            },
            [
                ("marriage", "early_marriage_timing_indicator", "SUPPORT",
                 "With the 7th lord in the 9th (or a benefic's house) and Venus strong in own sign or exaltation, classical texts indicate early or timely marriage potential.",
                 "सप्तमेश के नवम या शुभ ग्रह के भाव में तथा शुक्र के स्वराशि या उच्च होने पर शीघ्र अथवा समय पर विवाह का योग माना जाता है।"),
            ],
            subject_planet="LORD_07",
            source_notes="Ch. 18 v.22: classic timing text mentions age 5 or 9 (understood as early/promising marriage window in modern context).",
        ),
        _clause(
            "V9-BHAVA-07-C16", pp, 18, 24, 24, "BHAVA", 7,
            {
                "all": [
                    _leaf("V9-BHAVA-07-C16-L1", "VE", "HOUSE", "EQ", 2),
                    _leaf("V9-BHAVA-07-C16-L2", "LORD_07", "HOUSE", "EQ", 11),
                ]
            },
            [
                ("marriage", "timely_marriage_support", "SUPPORT",
                 "Venus in the 2nd house combined with the 7th lord in the 11th house is classically listed as a supportive marriage-timing combination.",
                 "द्वितीय भाव में शुक्र और एकादश भाव में सप्तमेश की स्थिति को शास्त्रीय रूप से अनुकूल विवाह-समय योग माना गया है।"),
            ],
            subject_planet="VE",
            source_notes="Ch. 18 v.24: classical text mentions age 10 or 16.",
        ),
        _clause(
            "V9-BHAVA-07-C17", pp, 18, 34, 34, "BHAVA", 7,
            {
                "all": [
                    _leaf("V9-BHAVA-07-C17-L1", "VE", "HOUSE", "EQ", 1),
                    _leaf("V9-BHAVA-07-C17-L2", "LORD_07", "HOUSE", "EQ", 7),
                ]
            },
            [
                ("marriage", "mature_marriage_timing_indicator", "SUPPORT",
                 "Venus in the lagna with the 7th lord placed in the 7th house is classically associated with marriage materializing around the late twenties (noted as age 27 or 30).",
                 "लग्न में शुक्र और सप्तम भाव में सप्तमेश के स्थित होने पर लगभग 27 से 30 वर्ष की आयु के आसपास विवाह का शास्त्रीय संकेत मिलता है।"),
            ],
            subject_planet="VE",
            source_notes="Ch. 18 v.34: age 30 or 27.",
        ),
        _clause(
            "V9-BHAVA-07-C18", pp, 18, 35, 42, "BHAVA", 7,
            {
                "all": [
                    _leaf("V9-BHAVA-07-C18-L1", "MA", "HOUSE", "EQ", 6),
                    _leaf("V9-BHAVA-07-C18-L2", "RA", "HOUSE", "EQ", 7),
                    _leaf("V9-BHAVA-07-C18-L3", "SA", "HOUSE", "EQ", 8),
                ]
            },
            [
                ("marriage", "critical_marital_sensitivity", "CAUTION",
                 "Mars in the 6th, Rahu in the 7th, and Saturn in the 8th house is a classical warning pattern indicating severe sensitivity and challenges affecting spouse well-being and partnership stability.",
                 "छठे भाव में मंगल, सप्तम में राहु और अष्टम में शनि की क्रमबद्ध स्थिति को दांपत्य स्थिरता और जीवनसाथी के कल्याण के लिए अत्यंत संवेदनशील शास्त्रीय चेतावनी योग माना गया है।"),
            ],
            source_notes="Ch. 18 v.42 (representative of sensitive timing cluster vv.35-42). Strictly phrased without deterministic death claims.",
        ),
    ]
    return {
        "meta": _meta("BHAVAS", "bhava_07", 18, 1, 42),
        "clauses": clauses,
    }


def build_bhava_08() -> dict[str, Any]:
    """BPHS Ch. 19 — Effects of the 8th House (vv. 1-15)."""
    pp = "BPHS-019-BHAVA-08"
    clauses = [
        _clause(
            "V9-BHAVA-08-C01", pp, 19, 1, 1, "BHAVA", 8,
            _leaf("V9-BHAVA-08-C01-L1", "LORD_08", "HOUSE", "IN", [1, 4, 7, 10]),
            [
                ("health", "resilient_vitality_longevity", "SUPPORT",
                 "The 8th lord placed in an angle (kendra) is classically regarded as supportive of resilience and longer life span.",
                 "अष्टमेश का केंद्र भाव (1, 4, 7, 10) में स्थित होना शास्त्रीय रूप से जीवनी-शक्ति और दीर्घायु के लिए सहायक माना जाता है।"),
            ],
            subject_planet="LORD_08",
            source_notes="Ch. 19 v.1: note v.8 qualifies this when lagna lord is weak.",
        ),
        _clause(
            "V9-BHAVA-08-C02", pp, 19, 2, 2, "BHAVA", 8,
            {
                "all": [
                    _leaf("V9-BHAVA-08-C02-L1", "LORD_08", "HOUSE", "EQ", 8),
                    _leaf("V9-BHAVA-08-C02-L2", "LORD_08", "ASPECTED_BY_MALEFIC", "EQ", True),
                ]
            },
            [
                ("health", "vitality_caution_indicator", "CAUTION",
                 "When the 8th lord occupies the 8th house under malefic influence or joined with the lagna lord as cautioned in verse 2, classical texts advise extra attention to vitality and resilience.",
                 "जब अष्टमेश अष्टम भाव में पाप प्रभाव में हो या श्लोक 2 के अनुसार लग्नेश से युत हो, तो शास्त्रीय ग्रंथ स्वास्थ्य एवं जीवनी-शक्ति के प्रति विशेष सावधानी की सलाह देते हैं।"),
            ],
            subject_planet="LORD_08",
            source_notes="Ch. 19 v.2. Safely framed; no deterministic lifespan claim.",
        ),
        _clause(
            "V9-BHAVA-08-C03", pp, 19, 3, 3, "BHAVA", 8,
            {
                "all": [
                    _leaf("V9-BHAVA-08-C03-L1", "LORD_10", "HOUSE", "EQ", 8),
                    _leaf("V9-BHAVA-08-C03-L2", "LORD_10", "ASPECTED_BY_MALEFIC", "EQ", True),
                ]
            },
            [
                ("health", "longevity_assessment_caution", "CAUTION",
                 "The 10th lord placed in the 8th house with malefic influence is highlighted by Parashara as a factor warranting cautious evaluation of vitality alongside Saturn.",
                 "दशमेश का अष्टम भाव में पाप प्रभाव के साथ स्थित होना पराशर के अनुसार शनि के साथ जीवनी-शक्ति के सावधानीपूर्वक मूल्यांकन का संकेत है।"),
            ],
            subject_planet="LORD_10",
            source_notes="Ch. 19 v.3: Saturn and 10th lord also considered for longevity.",
        ),
        _clause(
            "V9-BHAVA-08-C04", pp, 19, 4, 4, "BHAVA", 8,
            {
                "any": [
                    _leaf("V9-BHAVA-08-C04-L1", "LORD_06", "HOUSE", "EQ", 12),
                    {
                        "all": [
                            _leaf("V9-BHAVA-08-C04-L2", "LORD_06", "HOUSE", "EQ", 6),
                            _leaf("V9-BHAVA-08-C04-L3", "LORD_12", "HOUSE", "EQ", 12),
                        ]
                    },
                    {
                        "all": [
                            _leaf("V9-BHAVA-08-C04-L4", "LORD_06", "HOUSE", "EQ", 1),
                            _leaf("V9-BHAVA-08-C04-L5", "LORD_12", "HOUSE", "EQ", 8),
                        ]
                    },
                ]
            },
            [
                ("health", "protective_longevity_balance", "SUPPORT",
                 "Certain balanced placements of the 6th and 12th lords (6th in 12th, both in own dusthana, or in lagna/8th) are classically counted as protective factors for vitality and resilience.",
                 "षष्ठेश और द्वादशेश की कुछ संतुलित स्थितियाँ (षष्ठेश बारहवें में, दोनों स्वभाव में, या लग्न व अष्टम में) पारंपरिक रूप से जीवनी-शक्ति और संरक्षण के लिए शुभ मानी जाती हैं।"),
            ],
            source_notes="Ch. 19 v.4.",
        ),
        _clause(
            "V9-BHAVA-08-C05", pp, 19, 5, 5, "BHAVA", 8,
            {
                "all": [
                    _leaf("V9-BHAVA-08-C05-L1", "LORD_05", "DIGNITY", "IN", ["OWN", "FRIEND"]),
                    _leaf("V9-BHAVA-08-C05-L2", "LORD_08", "DIGNITY", "IN", ["OWN", "FRIEND"]),
                    _leaf("V9-BHAVA-08-C05-L3", "LORD_01", "DIGNITY", "IN", ["OWN", "FRIEND"]),
                ]
            },
            [
                ("health", "strong_constitutional_longevity", "SUPPORT",
                 "When the lords of the 1st, 5th, and 8th houses occupy their own or friendly signs (or navamsas), the native is traditionally indicated to enjoy strong constitutional vitality.",
                 "जब लग्नेश, पंचमेश और अष्टमेश स्वराशि या मित्र राशि (अथवा नवांश) में हों, तो उत्तम शारीरिक जीवनी-शक्ति और दीर्घायु का शुभ संकेत मिलता है।"),
            ],
            source_notes="Ch. 19 v.5.",
        ),
        _clause(
            "V9-BHAVA-08-C06", pp, 19, 6, 7, "BHAVA", 8,
            {
                "all": [
                    _leaf("V9-BHAVA-08-C06-L1", "LORD_01", "HOUSE", "IN", [1, 4, 5, 7, 9, 10, 11]),
                    _leaf("V9-BHAVA-08-C06-L2", "LORD_08", "HOUSE", "IN", [1, 4, 5, 7, 9, 10, 11]),
                    _leaf("V9-BHAVA-08-C06-L3", "LORD_10", "HOUSE", "IN", [1, 4, 5, 7, 9, 10, 11]),
                    _leaf("V9-BHAVA-08-C06-L4", "SA", "HOUSE", "IN", [1, 4, 5, 7, 9, 10, 11]),
                ]
            },
            [
                ("health", "enduring_life_force", "SUPPORT",
                 "With the 1st, 8th, and 10th lords and Saturn all placed in angles, trines, or the 11th house, classical doctrine strongly supports enduring vitality and longevity.",
                 "लग्नेश, अष्टमेश, दशमेश और शनि के केंद्र, त्रिकोण अथवा एकादश भाव में स्थित होने पर दीर्घायु और सुदृढ़ जीवनी-शक्ति का उत्तम योग बनता है।"),
            ],
            source_notes="Ch. 19 vv.6-7: explicitly instructs estimating planetary strength and weakness.",
        ),
        _clause(
            "V9-BHAVA-08-C07", pp, 19, 8, 8, "BHAVA", 8,
            {
                "all": [
                    _leaf("V9-BHAVA-08-C07-L1", "LORD_01", "STRENGTH", "LT", 1.0),
                    _leaf("V9-BHAVA-08-C07-L2", "LORD_08", "HOUSE", "IN", [1, 4, 7, 10]),
                ]
            },
            [
                ("health", "moderate_vitality_vulnerability", "CAUTION",
                 "If the lagna lord is weak while the 8th lord occupies an angle, classical doctrine cautions that constitutional resilience may be reduced during challenging life phases.",
                 "यदि लग्नेश निर्बल हो और अष्टमेश केंद्र भाव में स्थित हो, तो शास्त्रीय मत के अनुसार चुनौतीपूर्ण समय में शारीरिक प्रतिरोधक क्षमता में कमी की संभावना रहती है।"),
            ],
            subject_planet="LORD_01",
            source_notes="Ch. 19 v.8. Source mentions age 20-32; safely reframed as reduced constitutional resilience.",
        ),
        _clause(
            "V9-BHAVA-08-C08", pp, 19, 9, 9, "BHAVA", 8,
            {
                "all": [
                    _leaf("V9-BHAVA-08-C08-L1", "LORD_08", "DIGNITY", "EQ", "DEBILITATED"),
                    _leaf("V9-BHAVA-08-C08-L2", "LORD_01", "STRENGTH", "LT", 1.0),
                ]
            },
            [
                ("health", "low_resilience_caution", "CAUTION",
                 "A debilitated 8th lord combined with a weak 1st house and malefic influence on the 8th is classically regarded as a sensitive vitality pattern warranting prudent health care.",
                 "नीच अष्टमेश, निर्बल लग्न और अष्टम भाव पर पाप प्रभाव को स्वास्थ्य के प्रति संवेदनशील योग मानकर सतर्क देखभाल की सलाह दी जाती है।"),
            ],
            subject_planet="LORD_08",
            source_notes="Ch. 19 v.9. Safely reframed without deterministic death claims.",
        ),
        _clause(
            "V9-BHAVA-08-C09", pp, 19, 10, 13, "BHAVA", 8,
            {
                "all": [
                    _leaf("V9-BHAVA-08-C09-L1", "LORD_08", "HOUSE", "EQ", 8),
                    _leaf("V9-BHAVA-08-C09-L2", "MO", "ASPECTED_BY_MALEFIC", "EQ", True),
                    _leaf("V9-BHAVA-08-C09-L3", "MO", "ASPECTED_BY_BENEFIC", "EQ", False),
                ]
            },
            [
                ("health", "early_life_health_sensitivity", "CAUTION",
                 "Classical verses 10-13 describe extreme early-life sensitivity when the 8th house, 8th lord, and Moon suffer severe malefic affliction without benefic relief; modern practice reads this strictly as a need for protective care.",
                 "श्लोक 10-13 में अष्टम भाव, अष्टमेश और चंद्रमा के शुभ दृष्टि से रहित तीव्र पाप प्रभाव को आरंभिक जीवन की संवेदनशीलता के रूप में बताया गया है, जिसे आधुनिक उपयोग में केवल सुरक्षात्मक सावधानी के रूप में पढ़ा जाता है।"),
            ],
            subject_planet="MO",
            source_notes="Ch. 19 vv.10-13 summary. Strictly non-deterministic safety wording.",
        ),
        _clause(
            "V9-BHAVA-08-C10", pp, 19, 14, 14, "BHAVA", 8,
            {
                "all": [
                    _leaf("V9-BHAVA-08-C10-L1", "LORD_01", "DIGNITY", "EQ", "EXALTED"),
                    _leaf("V9-BHAVA-08-C10-L2", "MO", "HOUSE", "EQ", 11),
                    _leaf("V9-BHAVA-08-C10-L3", "JU", "HOUSE", "EQ", 8),
                ]
            },
            [
                ("health", "high_vitality_protection", "SUPPORT",
                 "With the lagna lord exalted, the Moon in the 11th house, and Jupiter in the 8th house, classical texts indicate strong vitality and longevity protection.",
                 "लग्नेश उच्च का हो, चंद्रमा एकादश भाव में और बृहस्पति अष्टम भाव में हो, तो सुदृढ़ जीवनी-शक्ति और दीर्घायु संरक्षण का शुभ योग बनता है।"),
            ],
            subject_planet="LORD_01",
            source_notes="Ch. 19 v.14.",
        ),
        _clause(
            "V9-BHAVA-08-C11", pp, 19, 15, 15, "BHAVA", 8,
            {
                "all": [
                    _leaf("V9-BHAVA-08-C11-L1", "LORD_01", "STRENGTH", "GTE", 1.2),
                    _leaf("V9-BHAVA-08-C11-L2", "LORD_01", "ASPECTED_BY_BENEFIC", "EQ", True),
                ]
            },
            [
                ("health", "longevity_with_virtue_and_wealth", "SUPPORT",
                 "An exceedingly strong lagna lord aspected by a benefic placed in an angle classically supports long life, virtue, and material prosperity.",
                 "अत्यधिक बलवान लग्नेश पर केंद्रस्थ शुभ ग्रह की दृष्टि होने पर दीर्घायु, सद्गुण और समृद्धि का शुभ योग बनता है।"),
                ("wealth", "prosperous_life_foundation", "SUPPORT",
                 "This protective alignment also supports lasting material stability.",
                 "यह शुभ संयोग दीर्घकालीन भौतिक स्थिरता में भी सहायक होता है।"),
            ],
            subject_planet="LORD_01",
            source_notes="Ch. 19 v.15.",
        ),
    ]
    return {
        "meta": _meta("BHAVAS", "bhava_08", 19, 1, 15),
        "clauses": clauses,
    }


def build_bhava_09() -> dict[str, Any]:
    """BPHS Ch. 20 — Effects of the 9th House (vv. 1-32)."""
    pp = "BPHS-020-BHAVA-09"
    clauses = [
        _clause(
            "V9-BHAVA-09-C01", pp, 20, 1, 1, "BHAVA", 9,
            {
                "all": [
                    _leaf("V9-BHAVA-09-C01-L1", "LORD_09", "HOUSE", "EQ", 9),
                    _leaf("V9-BHAVA-09-C01-L2", "LORD_09", "STRENGTH", "GTE", 1.0),
                ]
            },
            [
                ("fortune", "strong_bhagya_affluence", "SUPPORT",
                 "When the 9th lord is strongly placed in the 9th house itself, the native is traditionally indicated to enjoy strong fortune and affluence.",
                 "जब नवमेश बलवान होकर नवम भाव में ही स्थित हो, तो प्रबल भाग्य और समृद्धि का शास्त्रीय योग बनता है।"),
            ],
            subject_planet="LORD_09",
            source_notes="Ch. 20 v.1.",
        ),
        _clause(
            "V9-BHAVA-09-C02", pp, 20, 2, 2, "BHAVA", 9,
            {
                "all": [
                    _leaf("V9-BHAVA-09-C02-L1", "JU", "HOUSE", "EQ", 9),
                    _leaf("V9-BHAVA-09-C02-L2", "LORD_09", "HOUSE", "IN", [1, 4, 7, 10]),
                    _leaf("V9-BHAVA-09-C02-L3", "LORD_01", "STRENGTH", "GTE", 1.0),
                ]
            },
            [
                ("fortune", "exceptional_good_fortune", "SUPPORT",
                 "Jupiter in the 9th house with the 9th lord in an angle and a strong lagna lord classically confers exceptional good fortune.",
                 "नवम भाव में बृहस्पति, केंद्र में नवमेश और बलवान लग्नेश होने पर अत्यंत श्रेष्ठ सौभाग्य का योग बनता है।"),
            ],
            subject_planet="JU",
            source_notes="Ch. 20 v.2.",
        ),
        _clause(
            "V9-BHAVA-09-C03", pp, 20, 3, 3, "BHAVA", 9,
            {
                "all": [
                    _leaf("V9-BHAVA-09-C03-L1", "LORD_09", "STRENGTH", "GTE", 1.0),
                    _leaf("V9-BHAVA-09-C03-L2", "VE", "HOUSE", "EQ", 9),
                    _leaf("V9-BHAVA-09-C03-L3", "JU", "HOUSE", "IN", [1, 4, 7, 10]),
                ]
            },
            [
                ("family", "fortunate_father", "SUPPORT",
                 "A strong 9th lord, Venus in the 9th house, and Jupiter in an angle classically indicate a fortunate and affluent father.",
                 "बलवान नवमेश, नवम भाव में शुक्र और केंद्र में बृहस्पति होने पर पिता के भाग्यशाली व समृद्ध होने का संकेत मिलता है।"),
            ],
            subject_planet="LORD_09",
            source_notes="Ch. 20 v.3.",
        ),
        _clause(
            "V9-BHAVA-09-C04", pp, 20, 4, 4, "BHAVA", 9,
            {
                "all": [
                    _leaf("V9-BHAVA-09-C04-L1", "LORD_09", "DIGNITY", "EQ", "DEBILITATED"),
                    _leaf("V9-BHAVA-09-C04-L2", "MA", "HOUSE", "IN", [10, 12]),
                ]
            },
            [
                ("family", "father_financial_strain", "CAUTION",
                 "When the 9th lord is debilitated and Mars occupies the 2nd or 4th from the 9th (10th or 12th from lagna), classical doctrine indicates potential financial hardship for the father.",
                 "नवमेश के नीच होने पर और नवम से द्वितीय या चतुर्थ (लग्न से दशम या द्वादश) भाव में मंगल होने पर पिता को आर्थिक कठिनाई की आशंका रहती है।"),
            ],
            subject_planet="LORD_09",
            source_notes="Ch. 20 v.4: 2nd from 9th = 10th house; 4th from 9th = 12th house.",
        ),
        _clause(
            "V9-BHAVA-09-C05", pp, 20, 5, 5, "BHAVA", 9,
            {
                "all": [
                    _leaf("V9-BHAVA-09-C05-L1", "LORD_09", "DIGNITY", "EQ", "EXALTED"),
                    _leaf("V9-BHAVA-09-C05-L2", "VE", "HOUSE", "IN", [1, 4, 7, 10]),
                ]
            },
            [
                ("family", "long_lived_father", "SUPPORT",
                 "With the 9th lord exalted, Venus in an angle, and Jupiter supporting the 9th in Navamsa, classical doctrine indicates long life and well-being for the father.",
                 "उच्च नवमेश, केंद्रस्थ शुक्र और नवांश में नवम भाव पर बृहस्पति के शुभ प्रभाव से पिता के दीर्घायु और कल्याण का संकेत मिलता है।"),
            ],
            subject_planet="LORD_09",
            source_notes="Ch. 20 v.5: full clause also requires Jupiter in 9th from Navamsa Lagna.",
        ),
        _clause(
            "V9-BHAVA-09-C06", pp, 20, 6, 7, "BHAVA", 9,
            {
                "any": [
                    {
                        "all": [
                            _leaf("V9-BHAVA-09-C06-L1", "LORD_09", "HOUSE", "IN", [1, 4, 7, 10]),
                            _leaf("V9-BHAVA-09-C06-L2", "LORD_09", "ASPECTED_BY_BENEFIC", "EQ", True),
                        ]
                    },
                    {
                        "all": [
                            _leaf("V9-BHAVA-09-C06-L3", "LORD_09", "HOUSE", "EQ", 10),
                            _leaf("V9-BHAVA-09-C06-L4", "LORD_10", "ASPECTED_BY_BENEFIC", "EQ", True),
                        ]
                    },
                ]
            },
            [
                ("family", "father_status_and_fame", "SUPPORT",
                 "The 9th lord in an angle with Jupiter/benefic aspect, or in the 10th with a benefic-aspected 10th lord, classically signifies high status, wealth, and renown for the father.",
                 "नवमेश के केंद्र में शुभ/गुरु दृष्टि सहित होने या दशम में होने पर पिता को उच्च प्रतिष्ठा, धन और ख्याति प्राप्त होने का संकेत मिलता है।"),
            ],
            subject_planet="LORD_09",
            source_notes="Ch. 20 vv.6-7.",
        ),
        _clause(
            "V9-BHAVA-09-C07", pp, 20, 8, 9, "BHAVA", 9,
            {
                "any": [
                    {
                        "all": [
                            _leaf("V9-BHAVA-09-C07-L1", "SU", "DIGNITY", "EQ", "EXALTED"),
                            _leaf("V9-BHAVA-09-C07-L2", "LORD_09", "HOUSE", "EQ", 11),
                        ]
                    },
                    {
                        "all": [
                            _leaf("V9-BHAVA-09-C07-L3", "SU", "HOUSE", "IN", [1, 5, 9]),
                            _leaf("V9-BHAVA-09-C07-L4", "LORD_09", "HOUSE", "EQ", 7),
                        ]
                    },
                ]
            },
            [
                ("dharma", "virtue_and_devotion_to_father", "SUPPORT",
                 "An exalted Sun with the 9th lord in the 11th, or Sun in a trine with the 9th lord in the 7th linked to Jupiter, indicates virtue, honour, and devotion to one's father.",
                 "उच्च सूर्य व एकादशस्थ नवमेश, अथवा त्रिकोणस्थ सूर्य व गुरु-संबंधित सप्तमस्थ नवमेश होने पर सद्गुण, सम्मान और पितृ-भक्ति का योग बनता है।"),
            ],
            subject_planet="SU",
            source_notes="Ch. 20 vv.8-9.",
        ),
        _clause(
            "V9-BHAVA-09-C08", pp, 20, 10, 10, "BHAVA", 9,
            {
                "all": [
                    _leaf("V9-BHAVA-09-C08-L1", "LORD_09", "HOUSE", "EQ", 2),
                    _leaf("V9-BHAVA-09-C08-L2", "LORD_02", "HOUSE", "EQ", 9),
                ]
            },
            [
                ("fortune", "fortunes_after_age_32", "SUPPORT",
                 "An exchange between the 2nd and 9th lords classically brings notable gains in fortune, conveyances, and reputation around or after the 32nd year.",
                 "द्वितीयेश और नवमेश का राशि-परिवर्तन पारंपरिक रूप से लगभग 32वें वर्ष के बाद सौभाग्य, वाहन और यश की प्राप्ति का संकेत देता है।"),
            ],
            subject_planet="LORD_09",
            source_notes="Ch. 20 v.10.",
        ),
        _clause(
            "V9-BHAVA-09-C09", pp, 20, 11, 11, "BHAVA", 9,
            {
                "all": [
                    _leaf("V9-BHAVA-09-C09-L1", "LORD_01", "HOUSE", "EQ", 9),
                    _leaf("V9-BHAVA-09-C09-L2", "LORD_06", "HOUSE", "EQ", 9),
                ]
            },
            [
                ("family", "strained_relations_with_father", "CAUTION",
                 "When the lagna lord sits in the 9th house together with the 6th lord, classical texts caution of friction or estrangement between the native and the father.",
                 "लग्नेश और षष्ठेश के एक साथ नवम भाव में स्थित होने पर जातक और पिता के बीच मतभेद या तनाव की संभावना बताई गई है।"),
            ],
            subject_planet="LORD_01",
            source_notes="Ch. 20 v.11.",
        ),
        _clause(
            "V9-BHAVA-09-C10", pp, 20, 12, 12, "BHAVA", 9,
            {
                "all": [
                    _leaf("V9-BHAVA-09-C10-L1", "LORD_10", "STRENGTH", "LT", 1.0),
                    _leaf("V9-BHAVA-09-C10-L2", "LORD_03", "STRENGTH", "LT", 1.0),
                    {
                        "any": [
                            _leaf("V9-BHAVA-09-C10-L3", "LORD_09", "DIGNITY", "EQ", "DEBILITATED"),
                            _leaf("V9-BHAVA-09-C10-L4", "LORD_09", "COMBUST", "EQ", True),
                        ]
                    },
                ]
            },
            [
                ("wealth", "severe_resource_scarcity", "CAUTION",
                 "Weak 10th and 3rd lords paired with a debilitated or combust 9th lord classically signify severe resource scarcity and dependency on others for sustenance.",
                 "निर्बल दशमेश व तृतीयेश के साथ नीच या अस्त नवमेश होने पर तीव्र आर्थिक अभाव और आजीविका में दूसरों पर निर्भरता की आशंका रहती है।"),
            ],
            subject_planet="LORD_09",
            source_notes="Ch. 20 v.12 (traditional phrase: 'go begging for his food').",
        ),
        _clause(
            "V9-BHAVA-09-C11", pp, 20, 13, 25, "BHAVA", 9,
            {
                "all": [
                    _leaf("V9-BHAVA-09-C11-L1", "LORD_09", "HOUSE", "EQ", 12),
                    _leaf("V9-BHAVA-09-C11-L2", "LORD_12", "HOUSE", "EQ", 9),
                ]
            },
            [
                ("family", "paternal_health_sensitivity", "CAUTION",
                 "Mutual exchange between the 9th and 12th lords (part of the classical cluster vv.13-25) is treated strictly as a period of heightened sensitivity regarding father's well-being and support.",
                 "नवमेश और द्वादशेश का परिवर्तन योग (श्लोक 13-25 का प्रतिनिधि) पिता के कल्याण और समर्थन के प्रति विशेष संवेदनशीलता के संकेत के रूप में लिया जाता है।"),
            ],
            subject_planet="LORD_09",
            source_notes="Ch. 20 v.19 (representative of vv.13-25 paternal sensitivity cluster). Non-deterministic safety wording.",
        ),
        _clause(
            "V9-BHAVA-09-C12", pp, 20, 26, 26, "BHAVA", 9,
            {
                "all": [
                    _leaf("V9-BHAVA-09-C12-L1", "VE", "DIGNITY", "EQ", "EXALTED"),
                    _leaf("V9-BHAVA-09-C12-L2", "SA", "HOUSE", "EQ", 3),
                ]
            },
            [
                ("fortune", "abundant_fortunes_yoga", "SUPPORT",
                 "Exalted Venus associated with the 9th lord while Saturn occupies the 3rd house classically indicates abundant good fortune.",
                 "उच्च का शुक्र नवमेश के साथ हो तथा शनि तृतीय भाव में स्थित हो, तो प्रचुर सौभाग्य का योग बनता है।"),
            ],
            subject_planet="VE",
            source_notes="Ch. 20 v.26: text specifies Venus in company of 9th lord.",
        ),
        _clause(
            "V9-BHAVA-09-C13", pp, 20, 27, 28, "BHAVA", 9,
            {
                "any": [
                    {
                        "all": [
                            _leaf("V9-BHAVA-09-C13-L1", "JU", "HOUSE", "EQ", 9),
                            _leaf("V9-BHAVA-09-C13-L2", "LORD_09", "HOUSE", "IN", [1, 4, 7, 10]),
                        ]
                    },
                    {
                        "all": [
                            _leaf("V9-BHAVA-09-C13-L3", "ME", "DIGNITY", "EQ", "EXALTED"),
                            _leaf("V9-BHAVA-09-C13-L4", "LORD_09", "HOUSE", "EQ", 9),
                        ]
                    },
                ]
            },
            [
                ("fortune", "timed_rise_in_fortune", "SUPPORT",
                 "Classical texts note notable rises in fortune after age 20 (with Jupiter in 9th and 9th lord in an angle) or after age 36 (with exalted Mercury and 9th lord in 9th).",
                 "बृहस्पति नवम व नवमेश केंद्र में हो तो 20 वर्ष के बाद, तथा उच्च बुध व नवमेश नवम में हो तो 36 वर्ष के बाद विशेष भाग्योदय का संकेत मिलता है।"),
            ],
            source_notes="Ch. 20 vv.27-28.",
        ),
        _clause(
            "V9-BHAVA-09-C14", pp, 20, 29, 29, "BHAVA", 9,
            {
                "all": [
                    _leaf("V9-BHAVA-09-C14-L1", "LORD_01", "HOUSE", "EQ", 9),
                    _leaf("V9-BHAVA-09-C14-L2", "LORD_09", "HOUSE", "EQ", 1),
                    _leaf("V9-BHAVA-09-C14-L3", "JU", "HOUSE", "EQ", 7),
                ]
            },
            [
                ("wealth", "wealth_and_conveyances", "SUPPORT",
                 "An exchange between the lagna and 9th lords with Jupiter in the 7th house classically confers gains of wealth and conveyances.",
                 "लग्नेश और नवमेश का राशि-परिवर्तन तथा सप्तम भाव में बृहस्पति होने पर धन और वाहनों की प्राप्ति का शुभ योग बनता है।"),
            ],
            subject_planet="LORD_09",
            source_notes="Ch. 20 v.29.",
        ),
        _clause(
            "V9-BHAVA-09-C15", pp, 20, 30, 31, "BHAVA", 9,
            {
                "any": [
                    {
                        "all": [
                            _leaf("V9-BHAVA-09-C15-L1", "RA", "HOUSE", "EQ", 5),
                            _leaf("V9-BHAVA-09-C15-L2", "LORD_09", "DIGNITY", "EQ", "DEBILITATED"),
                        ]
                    },
                    {
                        "all": [
                            _leaf("V9-BHAVA-09-C15-L3", "SA", "HOUSE", "EQ", 9),
                            _leaf("V9-BHAVA-09-C15-L4", "MO", "HOUSE", "EQ", 9),
                            _leaf("V9-BHAVA-09-C15-L5", "LORD_01", "DIGNITY", "EQ", "DEBILITATED"),
                        ]
                    },
                ]
            },
            [
                ("fortune", "diminished_fortune_and_hardship", "CAUTION",
                 "Rahu in the 9th from 9th (5th house) with a debilitated 9th lord, or Saturn-Moon in the 9th with a debilitated lagna lord, classically indicates diminished fortune and financial struggle.",
                 "पंचम में राहु व नीच नवमेश, अथवा नवम में शनि-चंद्र व नीच लग्नेश होने पर भाग्य में कमी और आर्थिक संघर्ष की संभावना रहती है।"),
            ],
            source_notes="Ch. 20 vv.30-31. 9th from 9th = 5th house.",
        ),
    ]
    return {
        "meta": _meta("BHAVAS", "bhava_09", 20, 1, 32),
        "clauses": clauses,
    }


def build_bhava_10() -> dict[str, Any]:
    """BPHS Ch. 21 — Effects of the 10th House (vv. 1-22)."""
    pp = "BPHS-021-BHAVA-10"
    clauses = [
        _clause(
            "V9-BHAVA-10-C01", pp, 21, 2, 2, "BHAVA", 10,
            {
                "all": [
                    _leaf("V9-BHAVA-10-C01-L1", "LORD_10", "STRENGTH", "GTE", 1.0),
                    _leaf("V9-BHAVA-10-C01-L2", "LORD_10", "DIGNITY", "IN", ["OWN", "EXALTED"]),
                ]
            },
            [
                ("family", "paternal_happiness", "SUPPORT",
                 "A strong 10th lord in exaltation or own sign/navamsa classically confers strong paternal happiness.",
                 "बलवान दशमेश के उच्च या स्वराशि/नवांश में होने पर उत्तम पितृ-सुख प्राप्त होता है।"),
                ("career", "fame_and_good_deeds", "SUPPORT",
                 "This placement also supports fame and engagement in worthy deeds.",
                 "यह योग यश, प्रतिष्ठा और श्रेष्ठ कर्मों के संपादन में सहायक होता है।"),
            ],
            subject_planet="LORD_10",
            source_notes="Ch. 21 v.2.",
        ),
        _clause(
            "V9-BHAVA-10-C02", pp, 21, 3, 3, "BHAVA", 10,
            _leaf("V9-BHAVA-10-C02-L1", "LORD_10", "STRENGTH", "LT", 1.0),
            [
                ("career", "work_obstructions", "CAUTION",
                 "If the 10th lord lacks strength, the native is classically cautioned to face obstacles or delays in career and undertakings.",
                 "दशमेश के निर्बल होने पर कार्यक्षेत्र और उपक्रमों में बाधाओं व विलंब की संभावना रहती है।"),
            ],
            subject_planet="LORD_10",
            source_notes="Ch. 21 v.3 first sentence. Second sentence covers Rahu in angle/trine.",
        ),
        _clause(
            "V9-BHAVA-10-C03", pp, 21, 3, 3, "BHAVA", 10,
            _leaf("V9-BHAVA-10-C03-L1", "RA", "HOUSE", "IN", [1, 4, 5, 7, 9, 10]),
            [
                ("dharma", "ritual_or_ceremonial_acts", "SUPPORT",
                 "Rahu placed in an angle or trine is noted in Ch. 21 v.3 as inspiring major religious or ceremonial observances.",
                 "अध्याय 21 श्लोक 3 के अनुसार केंद्र या त्रिकोण में राहु बड़े धार्मिक अनुष्ठानों या यज्ञ-कर्मों के प्रति प्रेरणा देता है।"),
            ],
            subject_planet="RA",
            source_notes="Ch. 21 v.3 second sentence.",
        ),
        _clause(
            "V9-BHAVA-10-C04", pp, 21, 4, 4, "BHAVA", 10,
            {
                "any": [
                    _leaf("V9-BHAVA-10-C04-L1", "LORD_10", "BENEFIC_INFLUENCE", "EQ", True),
                    _leaf("V9-BHAVA-10-C04-L2", "LORD_10", "HOUSE", "IN", [1, 2, 4, 5, 7, 9, 10, 11]),
                ]
            },
            [
                ("career", "gains_from_authority_and_business", "SUPPORT",
                 "With the 10th lord in an auspicious house or linked with benefics, the native tends to gain through leadership, patronage, and business ventures.",
                 "शुभ भाव में स्थित या शुभ ग्रह से प्रभावित दशमेश शासन/उच्चाधिकारियों और व्यापार से लाभ प्रदान करता है।"),
            ],
            subject_planet="LORD_10",
            source_notes="Ch. 21 v.4.",
        ),
        _clause(
            "V9-BHAVA-10-C05", pp, 21, 6, 6, "BHAVA", 10,
            {
                "all": [
                    _leaf("V9-BHAVA-10-C05-L1", "LORD_10", "HOUSE", "EQ", 8),
                    _leaf("V9-BHAVA-10-C05-L2", "RA", "HOUSE", "EQ", 8),
                ]
            },
            [
                ("career", "poor_judgement_and_reputational_risk", "CAUTION",
                 "The 10th lord relegated to the 8th house alongside Rahu classically warns of misguided actions, poor judgement, and hostility toward others.",
                 "दशमेश के राहु के साथ अष्टम भाव में होने पर अनुचित कार्यों, विवेकहीनता और दूसरों से वैर की आशंका बताई गई है।"),
            ],
            subject_planet="LORD_10",
            source_notes="Ch. 21 v.6.",
        ),
        _clause(
            "V9-BHAVA-10-C06", pp, 21, 8, 9, "BHAVA", 10,
            {
                "any": [
                    {
                        "all": [
                            _leaf("V9-BHAVA-10-C06-L1", "LORD_11", "HOUSE", "EQ", 10),
                            _leaf("V9-BHAVA-10-C06-L2", "LORD_10", "HOUSE", "EQ", 1),
                        ]
                    },
                    {
                        "all": [
                            _leaf("V9-BHAVA-10-C06-L3", "LORD_10", "DIGNITY", "EQ", "EXALTED"),
                            _leaf("V9-BHAVA-10-C06-L4", "LORD_09", "HOUSE", "EQ", 10),
                        ]
                    },
                ]
            },
            [
                ("reputation", "honour_wealth_and_valour", "SUPPORT",
                 "Exalted 10th lord linked with Jupiter and the 9th lord in the 10th, or the 11th lord in 10th with the 10th lord in lagna, classically confers honour, wealth, and a happy life.",
                 "उच्च दशमेश, नवमेश का दशम भाव में होना या एकादशेश-दशमेश का शुभ योग सम्मान, धन और सुखी जीवन का संकेत देता है।"),
            ],
            subject_planet="LORD_10",
            source_notes="Ch. 21 vv.8-10.",
        ),
        _clause(
            "V9-BHAVA-10-C07", pp, 21, 11, 11, "BHAVA", 10,
            {
                "all": [
                    _leaf("V9-BHAVA-10-C07-L1", "RA", "HOUSE", "EQ", 11),
                    _leaf("V9-BHAVA-10-C07-L2", "SU", "HOUSE", "EQ", 11),
                    _leaf("V9-BHAVA-10-C07-L3", "SA", "HOUSE", "EQ", 11),
                    _leaf("V9-BHAVA-10-C07-L4", "MA", "HOUSE", "EQ", 11),
                ]
            },
            [
                ("career", "cessation_or_disruption_of_duties", "CAUTION",
                 "When Rahu, Sun, Saturn, and Mars all gather in the 11th house, classical doctrine warns of major disruption or cessation of professional duties.",
                 "राहु, सूर्य, शनि और मंगल के एक साथ एकादश भाव में स्थित होने पर कार्य-व्यापार या कर्तव्यों में व्यवधान की आशंका मानी जाती है।"),
            ],
            source_notes="Ch. 21 v.11.",
        ),
        _clause(
            "V9-BHAVA-10-C08", pp, 21, 13, 15, "BHAVA", 10,
            {
                "any": [
                    {
                        "all": [
                            _leaf("V9-BHAVA-10-C08-L1", "LORD_10", "HOUSE", "EQ", 11),
                            _leaf("V9-BHAVA-10-C08-L2", "LORD_11", "HOUSE", "EQ", 1),
                            _leaf("V9-BHAVA-10-C08-L3", "VE", "HOUSE", "EQ", 10),
                        ]
                    },
                    {
                        "all": [
                            _leaf("V9-BHAVA-10-C08-L4", "LORD_10", "HOUSE", "EQ", 1),
                            _leaf("V9-BHAVA-10-C08-L5", "LORD_01", "HOUSE", "EQ", 1),
                            _leaf("V9-BHAVA-10-C08-L6", "MO", "HOUSE", "IN", [1, 4, 5, 7, 9, 10]),
                        ]
                    },
                ]
            },
            [
                ("career", "noble_deeds_and_precious_gains", "SUPPORT",
                 "Supportive exchanges between the 10th, 11th, and 1st lords (with Venus in 10th or Moon in angle/trine) classically bring material gains and inclination toward worthy deeds.",
                 "दशमेश, एकादशेश और लग्नेश के शुभ संयोग (दशम में शुक्र या केंद्र-त्रिकोण में चंद्रमा सहित) से उत्कृष्ट लाभ और सत्कर्मों में रुचि का योग बनता है।"),
            ],
            subject_planet="LORD_10",
            source_notes="Ch. 21 vv.13 & 15.",
        ),
        _clause(
            "V9-BHAVA-10-C09", pp, 21, 14, 14, "BHAVA", 10,
            {
                "all": [
                    _leaf("V9-BHAVA-10-C09-L1", "LORD_10", "DIGNITY", "EQ", "EXALTED"),
                    _leaf("V9-BHAVA-10-C09-L2", "LORD_10", "HOUSE", "IN", [1, 4, 5, 7, 9, 10]),
                ]
            },
            [
                ("career", "accomplished_deeds", "SUPPORT",
                 "An exalted 10th lord placed in an angle or trine and linked with Jupiter indicates a person distinguished by meaningful achievements and deeds.",
                 "उच्च दशमेश केंद्र या त्रिकोण में होकर बृहस्पति से संबंधित हो, तो व्यक्ति श्रेष्ठ कर्मों और उपलब्धियों से सम्पन्न होता है।"),
            ],
            subject_planet="LORD_10",
            source_notes="Ch. 21 v.14: full clause includes conjunction/aspect of Jupiter.",
        ),
        _clause(
            "V9-BHAVA-10-C10", pp, 21, 17, 18, "BHAVA", 10,
            {
                "any": [
                    {
                        "all": [
                            _leaf("V9-BHAVA-10-C10-L1", "LORD_10", "HOUSE", "EQ", 8),
                            _leaf("V9-BHAVA-10-C10-L2", "LORD_08", "HOUSE", "EQ", 10),
                        ]
                    },
                    _leaf("V9-BHAVA-10-C10-L3", "LORD_10", "DIGNITY", "EQ", "DEBILITATED"),
                ]
            },
            [
                ("career", "adverse_acts_or_obstructions", "CAUTION",
                 "An exchange between the 10th and 8th lords under malefic influence, or a debilitated 10th lord with afflicted 10th/7th houses, classically warns of obstructions or unethical tendencies in work.",
                 "दशमेश-अष्टमेश के अशुभ परिवर्तन या नीच दशमेश के होने पर कार्यक्षेत्र में बाधाओं अथवा अनुचित प्रवृत्तियों के प्रति सावधानी की आवश्यकता होती है।"),
            ],
            subject_planet="LORD_10",
            source_notes="Ch. 21 vv.17-18.",
        ),
        _clause(
            "V9-BHAVA-10-C11", pp, 21, 19, 21, "BHAVA", 10,
            {
                "any": [
                    {
                        "all": [
                            _leaf("V9-BHAVA-10-C11-L1", "MO", "HOUSE", "EQ", 10),
                            _leaf("V9-BHAVA-10-C11-L2", "LORD_01", "HOUSE", "IN", [1, 4, 7, 10]),
                        ]
                    },
                    {
                        "all": [
                            _leaf("V9-BHAVA-10-C11-L3", "LORD_10", "HOUSE", "EQ", 9),
                            _leaf("V9-BHAVA-10-C11-L4", "LORD_01", "HOUSE", "EQ", 10),
                            _leaf("V9-BHAVA-10-C11-L5", "MO", "HOUSE", "EQ", 5),
                        ]
                    },
                ]
            },
            [
                ("reputation", "public_fame_and_recognition", "SUPPORT",
                 "Moon in the 10th with lagna lord in an angle, or 10th lord in 9th with lagna lord in 10th and Moon in 5th, are classical combinations for widespread fame and recognition.",
                 "दशम में चंद्र व केंद्र में लग्नेश, अथवा नवम में दशमेश, दशम में लग्नेश व पंचम में चंद्रमा होने पर व्यापक यश और सम्मान का योग बनता है।"),
            ],
            subject_planet="MO",
            source_notes="Ch. 21 vv.19-21 (combinations for fame).",
        ),
    ]
    return {
        "meta": _meta("BHAVAS", "bhava_10", 21, 1, 22),
        "clauses": clauses,
    }


def build_bhava_11() -> dict[str, Any]:
    """BPHS Ch. 22 — Effects of the 11th House (vv. 1-11)."""
    pp = "BPHS-022-BHAVA-11"
    clauses = [
        _clause(
            "V9-BHAVA-11-C01", pp, 22, 2, 2, "BHAVA", 11,
            {
                "any": [
                    _leaf("V9-BHAVA-11-C01-L1", "LORD_11", "HOUSE", "IN", [1, 4, 5, 7, 9, 10, 11]),
                    _leaf("V9-BHAVA-11-C01-L2", "LORD_11", "DIGNITY", "EQ", "EXALTED"),
                ]
            },
            [
                ("gains", "abundant_gains", "SUPPORT",
                 "When the 11th lord occupies the 11th, an angle, or a trine — or is exalted even if combust — classical doctrine indicates abundant gains.",
                 "एकादशेश के एकादश, केंद्र या त्रिकोण भाव में होने अथवा अस्त होने पर भी उच्च होने पर प्रचुर लाभ का योग बनता है।"),
            ],
            subject_planet="LORD_11",
            source_notes="Ch. 22 v.2 explicitly notes exaltation yields gains even in combustion.",
        ),
        _clause(
            "V9-BHAVA-11-C02", pp, 22, 3, 3, "BHAVA", 11,
            {
                "all": [
                    _leaf("V9-BHAVA-11-C02-L1", "LORD_11", "HOUSE", "EQ", 2),
                    _leaf("V9-BHAVA-11-C02-L2", "LORD_02", "HOUSE", "IN", [1, 4, 7, 10]),
                    _leaf("V9-BHAVA-11-C02-L3", "JU", "HOUSE", "IN", [1, 4, 7, 10]),
                ]
            },
            [
                ("wealth", "great_financial_gains", "SUPPORT",
                 "With the 11th lord in the 2nd house and the 2nd lord joined with Jupiter in an angle, the native is classically indicated to realize great gains.",
                 "एकादशेश द्वितीय भाव में तथा द्वितीयेश गुरु के साथ केंद्र में हो, तो महान आर्थिक लाभ का योग बनता है।"),
            ],
            subject_planet="LORD_11",
            source_notes="Ch. 22 v.3: text specifies 2nd lord in angle along with Jupiter.",
        ),
        _clause(
            "V9-BHAVA-11-C03", pp, 22, 4, 4, "BHAVA", 11,
            _leaf("V9-BHAVA-11-C03-L1", "LORD_11", "HOUSE", "EQ", 3),
            [
                ("gains", "timed_gains_via_effort_age_36", "SUPPORT",
                 "With the 11th lord in the 3rd house and a benefic occupying the 11th, classical texts indicate substantial financial gains around the 36th year.",
                 "एकादशेश तृतीय भाव में और शुभ ग्रह एकादश भाव में होने पर लगभग 36वें वर्ष में उल्लेखनीय धन लाभ का संकेत मिलता है।"),
            ],
            subject_planet="LORD_11",
            source_notes="Ch. 22 v.4: traditional measure '2000 Nishkas'.",
        ),
        _clause(
            "V9-BHAVA-11-C04", pp, 22, 5, 5, "BHAVA", 11,
            {
                "all": [
                    _leaf("V9-BHAVA-11-C04-L1", "LORD_11", "HOUSE", "IN", [1, 4, 5, 7, 9, 10]),
                    _leaf("V9-BHAVA-11-C04-L2", "LORD_11", "BENEFIC_INFLUENCE", "EQ", True),
                ]
            },
            [
                ("gains", "midlife_gains_age_40", "SUPPORT",
                 "When the 11th lord joins a benefic in an angle or trine, classical texts describe steady accumulation culminating around the 40th year.",
                 "केंद्र या त्रिकोण में शुभ ग्रह के साथ एकादशेश की स्थिति लगभग 40वें वर्ष के आसपास ठोस लाभ का संकेत देती है।"),
            ],
            subject_planet="LORD_11",
            source_notes="Ch. 22 v.5: traditional measure '500 Nishkas'.",
        ),
        _clause(
            "V9-BHAVA-11-C05", pp, 22, 6, 6, "BHAVA", 11,
            {
                "all": [
                    _leaf("V9-BHAVA-11-C05-L1", "JU", "HOUSE", "EQ", 11),
                    _leaf("V9-BHAVA-11-C05-L2", "MO", "HOUSE", "EQ", 2),
                    _leaf("V9-BHAVA-11-C05-L3", "VE", "HOUSE", "EQ", 9),
                ]
            },
            [
                ("wealth", "major_wealth_accumulation", "SUPPORT",
                 "Jupiter in the 11th house with the Moon in the 2nd and Venus in the 9th is a classical combination for substantial wealth accumulation.",
                 "एकादश में बृहस्पति, द्वितीय में चंद्रमा और नवम में शुक्र की स्थिति प्रचुर धन संचय का श्रेष्ठ शास्त्रीय योग है।"),
            ],
            subject_planet="JU",
            source_notes="Ch. 22 v.6: traditional measure '6000 Nishkas'.",
        ),
        _clause(
            "V9-BHAVA-11-C06", pp, 22, 7, 7, "BHAVA", 11,
            {
                "all": [
                    _leaf("V9-BHAVA-11-C06-L1", "JU", "HOUSE", "EQ", 9),
                    _leaf("V9-BHAVA-11-C06-L2", "ME", "HOUSE", "EQ", 9),
                    _leaf("V9-BHAVA-11-C06-L3", "MO", "HOUSE", "EQ", 9),
                ]
            },
            [
                ("wealth", "wealth_grains_and_ornaments", "SUPPORT",
                 "Jupiter, Mercury, and the Moon placed in the 11th from the 11th (9th house from lagna) classically bring wealth, grains, good fortune, and fine ornaments.",
                 "एकादश से एकादश (लग्न से नवम) भाव में बृहस्पति, बुध और चंद्रमा होने पर धन, धान्य, सौभाग्य और आभूषणों की प्राप्ति होती है।"),
            ],
            source_notes="Ch. 22 v.7: 11th from 11th = 9th house.",
        ),
        _clause(
            "V9-BHAVA-11-C07", pp, 22, 8, 8, "BHAVA", 11,
            {
                "all": [
                    _leaf("V9-BHAVA-11-C07-L1", "LORD_11", "HOUSE", "EQ", 1),
                    _leaf("V9-BHAVA-11-C07-L2", "LORD_01", "HOUSE", "EQ", 11),
                ]
            },
            [
                ("gains", "gains_at_age_33", "SUPPORT",
                 "An exchange between the 1st and 11th lords classically indicates notable financial gains around the 33rd year.",
                 "लग्नेश और एकादशेश का राशि-परिवर्तन लगभग 33वें वर्ष में महत्वपूर्ण लाभ का योग बनाता है।"),
            ],
            subject_planet="LORD_11",
            source_notes="Ch. 22 v.8: traditional measure '1000 Nishkas'.",
        ),
        _clause(
            "V9-BHAVA-11-C08", pp, 22, 9, 9, "BHAVA", 11,
            {
                "all": [
                    _leaf("V9-BHAVA-11-C08-L1", "LORD_11", "HOUSE", "EQ", 2),
                    _leaf("V9-BHAVA-11-C08-L2", "LORD_02", "HOUSE", "EQ", 11),
                ]
            },
            [
                ("wealth", "fortunes_after_marriage", "SUPPORT",
                 "An exchange between the 2nd and 11th lords classically indicates amassing abundant fortunes after marriage.",
                 "द्वितीयेश और एकादशेश का राशि-परिवर्तन विवाह के उपरांत प्रचुर समृद्धि और धन संचय का संकेत देता है।"),
            ],
            subject_planet="LORD_11",
            source_notes="Ch. 22 v.9.",
        ),
        _clause(
            "V9-BHAVA-11-C09", pp, 22, 10, 10, "BHAVA", 11,
            {
                "all": [
                    _leaf("V9-BHAVA-11-C09-L1", "LORD_11", "HOUSE", "EQ", 3),
                    _leaf("V9-BHAVA-11-C09-L2", "LORD_03", "HOUSE", "EQ", 11),
                ]
            },
            [
                ("gains", "wealth_through_siblings", "SUPPORT",
                 "An exchange between the 3rd and 11th lords classically confers wealth through co-borns along with fine ornaments.",
                 "तृतीयेश और एकादशेश का राशि-परिवर्तन भाई-बहनों के माध्यम से धन लाभ और उत्तम आभूषणों की प्राप्ति का संकेत देता है।"),
            ],
            subject_planet="LORD_11",
            source_notes="Ch. 22 v.10.",
        ),
        _clause(
            "V9-BHAVA-11-C10", pp, 22, 11, 11, "BHAVA", 11,
            {
                "any": [
                    _leaf("V9-BHAVA-11-C10-L1", "LORD_11", "DIGNITY", "EQ", "DEBILITATED"),
                    _leaf("V9-BHAVA-11-C10-L2", "LORD_11", "COMBUST", "EQ", True),
                    {
                        "all": [
                            _leaf("V9-BHAVA-11-C10-L3", "LORD_11", "HOUSE", "IN", [6, 8, 12]),
                            _leaf("V9-BHAVA-11-C10-L4", "LORD_11", "ASPECTED_BY_MALEFIC", "EQ", True),
                        ]
                    },
                ]
            },
            [
                ("gains", "frustrated_gains_despite_effort", "CAUTION",
                 "When the 11th lord is debilitated, combust, or in the 6th, 8th, or 12th house with malefic influence, classical doctrine cautions of limited gains despite heavy effort.",
                 "एकादशेश के नीच, अस्त या पाप-प्रभावित होकर 6, 8, 12 भाव में होने पर अथक परिश्रम के बावजूद अपेक्षित लाभ न मिलने की आशंका रहती है।"),
            ],
            subject_planet="LORD_11",
            source_notes="Ch. 22 v.11. Note v.2 exception when exalted even if combust.",
        ),
    ]
    return {
        "meta": _meta("BHAVAS", "bhava_11", 22, 1, 11),
        "clauses": clauses,
    }


def build_bhava_12() -> dict[str, Any]:
    """BPHS Ch. 23 — Effects of the 12th House (vv. 1-14)."""
    pp = "BPHS-023-BHAVA-12"
    clauses = [
        _clause(
            "V9-BHAVA-12-C01", pp, 23, 1, 1, "BHAVA", 12,
            {
                "any": [
                    _leaf("V9-BHAVA-12-C01-L1", "LORD_12", "BENEFIC_INFLUENCE", "EQ", True),
                    _leaf("V9-BHAVA-12-C01-L2", "LORD_12", "DIGNITY", "IN", ["OWN", "EXALTED"]),
                ]
            },
            [
                ("expenditure", "auspicious_expenditure", "SUPPORT",
                 "When the 12th lord is in its own sign, exalted, or associated with a benefic (or a benefic occupies the 12th), expenses tend to flow toward worthy and auspicious causes.",
                 "द्वादशेश के स्वराशि, उच्च या शुभ ग्रह से संबंधित होने (अथवा द्वादश में शुभ ग्रह होने) पर व्यय शुभ और अच्छे कार्यों में होता है।"),
            ],
            subject_planet="LORD_12",
            source_notes="Ch. 23 v.1.",
        ),
        _clause(
            "V9-BHAVA-12-C02", pp, 23, 2, 4, "BHAVA", 12,
            {
                "all": [
                    _leaf("V9-BHAVA-12-C02-L1", "LORD_12", "DIGNITY", "IN", ["OWN", "EXALTED"]),
                    _leaf("V9-BHAVA-12-C02-L2", "MO", "HOUSE", "IN", [5, 9, 11]),
                ]
            },
            [
                ("comforts", "fine_homes_comforts_and_learning", "SUPPORT",
                 "If the Moon happens to be the 12th lord (Leo lagna) and is exalted, in own sign/navamsa, or in 11th/9th/5th, the native enjoys fine homes, comforts, attire, and learning.",
                 "सिंह लग्न के लिए द्वादशेश चंद्रमा के उच्च, स्वराशि या 5/9/11 भाव में होने पर सुंदर आवास, सुख-साधन, वस्त्र और विद्वत्ता प्राप्त होती है।"),
            ],
            subject_planet="MO",
            source_notes="Ch. 23 vv.2-4: applies when Moon is the 12th lord (Leo rising).",
        ),
        _clause(
            "V9-BHAVA-12-C03", pp, 23, 5, 5, "BHAVA", 12,
            {
                "any": [
                    _leaf("V9-BHAVA-12-C03-L1", "LORD_12", "HOUSE", "IN", [6, 8]),
                    _leaf("V9-BHAVA-12-C03-L2", "LORD_12", "DIGNITY", "IN", ["DEBILITATED", "ENEMY"]),
                ]
            },
            [
                ("expenditure", "troublesome_expenses_and_strain", "CAUTION",
                 "When the 12th lord occupies the 6th or 8th house, or debilitated/enemy navamsa, classical doctrine cautions of troublesome expenses and reduced domestic/marital happiness.",
                 "द्वादशेश के छठे या आठवें भाव अथवा नीच/शत्रु नवांश में होने पर कष्टदायी व्यय और पारिवारिक व दांपत्य सुख में कमी की आशंका रहती है।"),
            ],
            subject_planet="LORD_12",
            source_notes="Ch. 23 v.5.",
        ),
        _clause(
            "V9-BHAVA-12-C04", pp, 23, 6, 6, "BHAVA", 12,
            _leaf("V9-BHAVA-12-C04-L1", "LORD_12", "HOUSE", "IN", [1, 4, 5, 7, 9, 10]),
            [
                ("marriage", "spouse_acquisition_support", "SUPPORT",
                 "The 12th lord placed in an angle or trine is noted in Ch. 23 v.6 as supportive of acquiring a spouse.",
                 "अध्याय 23 श्लोक 6 के अनुसार केंद्र या त्रिकोण में द्वादशेश की स्थिति विवाह एवं जीवनसाथी की प्राप्ति में सहायक मानी जाती है।"),
            ],
            subject_planet="LORD_12",
            source_notes="Ch. 23 v.6.",
        ),
        _clause(
            "V9-BHAVA-12-C05", pp, 23, 9, 9, "BHAVA", 12,
            {
                "any": [
                    {
                        "all": [
                            _leaf("V9-BHAVA-12-C05-L1", "RA", "HOUSE", "EQ", 12),
                            _leaf("V9-BHAVA-12-C05-L2", "MA", "HOUSE", "EQ", 12),
                            _leaf("V9-BHAVA-12-C05-L3", "SA", "HOUSE", "EQ", 12),
                            _leaf("V9-BHAVA-12-C05-L4", "SU", "HOUSE", "EQ", 12),
                        ]
                    },
                    {
                        "all": [
                            _leaf("V9-BHAVA-12-C05-L5", "LORD_12", "HOUSE", "IN", [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]),
                            _leaf("V9-BHAVA-12-C05-L6", "SU", "ASPECTED_BY_MALEFIC", "EQ", True),
                        ]
                    },
                ]
            },
            [
                ("dharma", "severe_moral_or_karmic_caution", "CAUTION",
                 "Heavy malefic concentration in the 12th house (Rahu, Mars, Saturn, Sun) or a solar-linked afflicted 12th lord is traditionally phrased as a severe moral caution, read in modern practice as a call for disciplined ethics and restraint.",
                 "द्वादश भाव में तीव्र पाप ग्रह योग (राहु, मंगल, शनि, सूर्य) या पीड़ित द्वादशेश को पारंपरिक रूप से नैतिक चेतावनी माना गया है, जिसे आधुनिक संदर्भ में संयम और सदाचार की आवश्यकता के रूप में पढ़ा जाता है।"),
            ],
            source_notes="Ch. 23 v.9. Strictly non-literal, safe phrasing; classic metaphor 'go to hell' rendered as moral/karmic caution.",
            ambiguities=["Second sub-branch approximates '12th lord with Sun' since conjunction-of-LORD_12-with-SU requires dynamic evaluator support."],
        ),
        _clause(
            "V9-BHAVA-12-C06", pp, 23, 10, 10, "BHAVA", 12,
            {
                "any": [
                    _leaf("V9-BHAVA-12-C06-L1", "LORD_12", "DIGNITY", "EQ", "EXALTED"),
                    _leaf("V9-BHAVA-12-C06-L2", "LORD_12", "BENEFIC_INFLUENCE", "EQ", True),
                ]
            },
            [
                ("spirituality", "spiritual_emancipation_moksha", "SUPPORT",
                 "With a benefic occupying the 12th house and the 12th lord exalted or linked with benefics, classical doctrine indicates inclination toward spiritual liberation (moksha).",
                 "द्वादश भाव में शुभ ग्रह हो और द्वादशेश उच्च अथवा शुभ प्रभाव में हो, तो मोक्ष व आध्यात्मिक उन्नति का उत्तम योग बनता है।"),
            ],
            subject_planet="LORD_12",
            source_notes="Ch. 23 v.10.",
        ),
        _clause(
            "V9-BHAVA-12-C07", pp, 23, 11, 11, "BHAVA", 12,
            _leaf("V9-BHAVA-12-C07-L1", "LORD_12", "ASPECTED_BY_MALEFIC", "EQ", True),
            [
                ("travel", "foreign_wandering_and_relocation", "CAUTION",
                 "When the 12th house and its lord are afflicted by malefic association and aspects, the native tends to wander or relocate across distant lands.",
                 "द्वादश भाव और द्वादशेश के पाप ग्रह से युत व दृष्ट होने पर देश-विदेश भटकने या दूरस्थ प्रवास की प्रवृत्ति रहती है।"),
            ],
            subject_planet="LORD_12",
            source_notes="Ch. 23 v.11.",
        ),
        _clause(
            "V9-BHAVA-12-C08", pp, 23, 12, 12, "BHAVA", 12,
            _leaf("V9-BHAVA-12-C08-L1", "LORD_12", "ASPECTED_BY_BENEFIC", "EQ", True),
            [
                ("travel", "movement_within_homeland", "SUPPORT",
                 "When the 12th house and its lord receive benefic association and aspects, the native tends to travel and settle comfortably within their homeland.",
                 "द्वादश भाव और द्वादशेश के शुभ ग्रह से युत व दृष्ट होने पर स्वदेश में ही सुखद भ्रमण और निवास का संकेत मिलता है।"),
            ],
            subject_planet="LORD_12",
            source_notes="Ch. 23 v.12.",
        ),
        _clause(
            "V9-BHAVA-12-C09", pp, 23, 13, 13, "BHAVA", 12,
            {
                "any": [
                    {
                        "all": [
                            _leaf("V9-BHAVA-12-C09-L1", "SA", "HOUSE", "EQ", 12),
                            _leaf("V9-BHAVA-12-C09-L2", "SA", "ASPECTED_BY_BENEFIC", "EQ", False),
                        ]
                    },
                    {
                        "all": [
                            _leaf("V9-BHAVA-12-C09-L3", "MA", "HOUSE", "EQ", 12),
                            _leaf("V9-BHAVA-12-C09-L4", "MA", "ASPECTED_BY_BENEFIC", "EQ", False),
                        ]
                    },
                ]
            },
            [
                ("dharma", "unwholesome_earnings_risk", "CAUTION",
                 "Saturn or Mars placed in the 12th house without benefic aspect classically warns against questionable or unethical sources of income.",
                 "शुभ दृष्टि से रहित शनि या मंगल के द्वादश भाव में होने पर अनुचित साधनों से धनोपार्जन के प्रति सतर्क रहने की सलाह दी जाती है।"),
            ],
            source_notes="Ch. 23 v.13.",
        ),
        _clause(
            "V9-BHAVA-12-C10", pp, 23, 14, 14, "BHAVA", 12,
            {
                "all": [
                    _leaf("V9-BHAVA-12-C10-L1", "LORD_01", "HOUSE", "EQ", 12),
                    _leaf("V9-BHAVA-12-C10-L2", "LORD_12", "HOUSE", "EQ", 1),
                    _leaf("V9-BHAVA-12-C10-L3", "VE", "HOUSE", "EQ", 1),
                ]
            },
            [
                ("dharma", "religious_expenditure", "SUPPORT",
                 "With the lagna lord in the 12th and the 12th lord in lagna alongside Venus, expenses are classically directed toward religious and charitable purposes.",
                 "लग्नेश द्वादश भाव में और द्वादशेश शुक्र के साथ लग्न में स्थित हो, तो धन का व्यय धर्म और पुण्य कार्यों में होता है।"),
            ],
            subject_planet="LORD_12",
            source_notes="Ch. 23 v.14.",
        ),
    ]
    return {
        "meta": _meta("BHAVAS", "bhava_12", 23, 1, 14),
        "clauses": clauses,
    }


# ---------------------------------------------------------------------------
# House Lords 7-12 in Houses 1-12 (BPHS Ch. 24 vv. 73-144 -> 6 x 12 = 72)
# ---------------------------------------------------------------------------

DUAL_LORDSHIP_NOTE = (
    "Ch. 24 vv.145-148 qualifier: evaluate considering strength/weakness (full, half, or quarter effect); "
    "for dual-house lords, contradictory indications neutralize each other."
)

LORD_PLACEMENTS: dict[int, tuple[int, int, list[tuple[int, int, list[tuple[str, str, str, str, str]], str]]]] = {
    7: (73, 84, [
        (1, 73, [
            ("character", "skilful_yet_restless", "SUPPORT",
             "The 7th lord in the 1st house classically indicates resourcefulness and skill.",
             "सप्तमेश के लग्न में स्थित होने पर व्यक्ति कुशल और चतुर होता है।"),
            ("marriage", "relationship_and_health_caution", "CAUTION",
             "It also cautions of temptation toward others' partners, reduced courage, and vata (windy) constitution sensitivity.",
             "साथ ही परस्त्री-आसक्ति, साहस की कमी और वात-जन्य शारीरिक संवेदनशीलता की संभावना भी बताई गई है।"),
        ], "Ch. 24 v.73."),
        (2, 74, [
            ("wealth", "wealth_through_spouse", "SUPPORT",
             "The 7th lord in the 2nd house indicates financial gains through the spouse.",
             "सप्तमेश के द्वितीय भाव में होने पर जीवनसाथी के माध्यम से धन लाभ होता है।"),
            ("marriage", "multiple_marriages_and_delay", "CAUTION",
             "Classical texts also note a tendency toward multiple partnerships and procrastination.",
             "शास्त्रीय ग्रंथ एकाधिक विवाह की संभावना और कार्य में टालमटोल की प्रवृत्ति भी दर्शाते हैं।"),
        ], "Ch. 24 v.74."),
        (3, 75, [
            ("children", "progeny_challenges_and_daughter", "CAUTION",
             "The 7th lord in the 3rd house classically indicates challenges concerning children, though a surviving child or birth of a daughter is also noted.",
             "सप्तमेश के तृतीय भाव में होने पर संतान सुख में कठिनाइयाँ, किंतु कन्या-संतति या कठिन परिश्रम से जीवित पुत्र की संभावना बताई गई है।"),
        ], "Ch. 24 v.75."),
        (4, 76, [
            ("character", "truthful_and_religious", "SUPPORT",
             "The 7th lord in the 4th house indicates truthfulness, intelligence, and religious inclination.",
             "सप्तमेश के चतुर्थ भाव में होने पर व्यक्ति सत्यप्रिय, बुद्धिमान और धार्मिक होता है।"),
            ("marriage", "spouse_independence_and_dental_sensitivity", "CAUTION",
             "It also notes an independent-minded spouse difficult to control and sensitivity regarding dental health.",
             "साथ ही जीवनसाथी का स्वतंत्र स्वभाव तथा दंत-स्वास्थ्य में संवेदनशीलता का उल्लेख है।"),
        ], "Ch. 24 v.76."),
        (5, 77, [
            ("reputation", "honourable_and_virtuous", "SUPPORT",
             "The 7th lord in the 5th house classically confers honour, all seven principal virtues, and cheerfulness.",
             "सप्तमेश के पंचम भाव में होने पर व्यक्ति सम्मानित, सर्वगुण-सम्पन्न और सदा प्रसन्नचित्त रहता है।"),
            ("wealth", "all_kinds_of_wealth", "SUPPORT",
             "It also supports acquisition of all kinds of wealth.",
             "यह स्थिति विविध प्रकार के धन और समृद्धि की प्राप्ति में सहायक है।"),
        ], "Ch. 24 v.77."),
        (6, 78, [
            ("marriage", "spouse_health_and_discord", "CAUTION",
             "The 7th lord in the 6th house classically warns of spouse health sensitivity, mutual friction, irritability, and reduced happiness.",
             "सप्तमेश के षष्ठ भाव में होने पर जीवनसाथी के स्वास्थ्य में कमजोरी, आपसी तनाव, क्रोध और सुख में कमी की आशंका रहती है।"),
        ], "Ch. 24 v.78."),
        (7, 79, [
            ("marriage", "conjugal_happiness_and_skill", "SUPPORT",
             "The 7th lord in the 7th house indicates happiness through spouse, courage, skill, and intelligence.",
             "सप्तमेश के सप्तम भाव में होने पर जीवनसाथी से सुख, साहस, कुशलता और बुद्धिमत्ता प्राप्त होती है।"),
            ("health", "vata_constitution_sensitivity", "CAUTION",
             "Classical text notes a minor tendency toward vata (windy) constitutional sensitivity.",
             "शास्त्रीय वचन में वात-जन्य शारीरिक संवेदनशीलता का भी उल्लेख है।"),
        ], "Ch. 24 v.79."),
        (8, 80, [
            ("marriage", "marital_happiness_and_health_strain", "CAUTION",
             "The 7th lord in the 8th house indicates limited marital happiness, health sensitivity for the spouse, and friction in temperament.",
             "सप्तमेश के अष्टम भाव में होने पर दांपत्य सुख में कमी, जीवनसाथी के स्वास्थ्य में तनाव और स्वभावगत असहमति की आशंका रहती है।"),
        ], "Ch. 24 v.80 (OCR note: 'm6thtal' read as 'marital')."),
        (9, 81, [
            ("marriage", "harmony_with_spouse_and_many_ventures", "SUPPORT",
             "The 7th lord in the 9th house indicates positive disposition toward one's spouse and engagement in numerous undertakings.",
             "सप्तमेश के नवम भाव में होने पर जीवनसाथी के प्रति अनुकूल व्यवहार और अनेक कार्य-व्यापारों में सफलता का संकेत मिलता है।"),
            ("character", "multiple_attractions_caution", "CAUTION",
             "It also notes classical caution regarding attraction toward multiple partners.",
             "साथ ही अनेक संबंधों के प्रति आकर्षण की शास्त्रीय चेतावनी भी दी गई है।"),
        ], "Ch. 24 v.81."),
        (10, 82, [
            ("wealth", "religious_wealthy_with_progeny", "SUPPORT",
             "The 7th lord in the 10th house indicates religious inclination, wealth, and happiness through children.",
             "सप्तमेश के दशम भाव में होने पर धार्मिक प्रवृत्ति, धन और संतान सुख प्राप्त होता है।"),
            ("marriage", "independent_spouse_friction", "CAUTION",
             "Classical text notes that the spouse may be headstrong or disobedient.",
             "शास्त्रीय ग्रंथ में जीवनसाथी के हठी या असहयोगी स्वभाव का भी संकेत मिलता है।"),
        ], "Ch. 24 v.82."),
        (11, 83, [
            ("wealth", "gains_through_spouse", "SUPPORT",
             "The 7th lord in the 11th house indicates wealth gains through the spouse and birth of daughters.",
             "सप्तमेश के एकादश भाव में होने पर जीवनसाथी के माध्यम से धन लाभ और कन्या-संतति का योग बनता है।"),
            ("children", "reduced_happiness_from_sons", "CAUTION",
             "Classical text notes comparatively limited happiness from sons.",
             "पुत्र सुख की दृष्टि से यह स्थिति अपेक्षया सीमित फल देने वाली बताई गई है।"),
        ], "Ch. 24 v.83."),
        (12, 84, [
            ("career", "livelihood_in_garments", "SUPPORT",
             "The 7th lord in the 12th house classically associates livelihood with garments or textiles.",
             "सप्तमेश के द्वादश भाव में होने पर वस्त्र या परिधान से संबंधित आजीविका का संकेत मिलता है।"),
            ("expenditure", "financial_strain_and_spending_spouse", "CAUTION",
             "It also cautions of penury, thriftiness, and a spouse inclined toward heavy expenditure.",
             "साथ ही आर्थिक तंगी, कंजूसी और जीवनसाथी द्वारा अधिक व्यय की प्रवृत्ति बताई गई है।"),
        ], "Ch. 24 v.84."),
    ]),

    8: (85, 96, [
        (1, 85, [
            ("health", "physical_discomfort_and_injury_risk", "CAUTION",
             "The 8th lord in the 1st house classically warns of reduced physical felicity, susceptibility to wounds/injuries, and friction with traditional authority.",
             "अष्टमेश के लग्न में होने पर शारीरिक सुख में कमी, चोट-घाव की आशंका और परंपरागत मूल्यों से विरोध की प्रवृत्ति बताई गई है।"),
        ], "Ch. 24 v.85."),
        (2, 86, [
            ("wealth", "limited_wealth_and_recovery_difficulty", "CAUTION",
             "The 8th lord in the 2nd house classically indicates reduced bodily vigor, modest wealth, and difficulty recovering lost resources.",
             "अष्टमेश के द्वितीय भाव में होने पर शारीरिक उत्साह में कमी, सीमित धन और खोये धन की पुनः प्राप्ति में कठिनाई रहती है।"),
        ], "Ch. 24 v.86."),
        (3, 87, [
            ("family", "limited_sibling_support_and_indolence", "CAUTION",
             "The 8th lord in the 3rd house classically indicates limited fraternal happiness, indolence, and lack of assistants or strength.",
             "अष्टमेश के तृतीय भाव में होने पर भाई-बहनों से कम सुख, आलस्य और सहयोगियों व बल की कमी रहती है।"),
        ], "Ch. 24 v.87."),
        (4, 88, [
            ("family", "domestic_and_maternal_hardship", "CAUTION",
             "The 8th lord in the 4th house classically cautions of reduced maternal support, challenges with home/property, and betrayal of trust in friendships.",
             "अष्टमेश के चतुर्थ भाव में होने पर मातृ-सुख व गृह-भूमि में कमी तथा मित्रों से विश्वासघात की आशंका बताई गई है।"),
        ], "Ch. 24 v.88. Safely framed without deterministic parental loss."),
        (5, 89, [
            ("wealth", "longevity_and_wealth", "SUPPORT",
             "The 8th lord in the 5th house classically supports longevity and wealth.",
             "अष्टमेश के पंचम भाव में होने पर दीर्घायु और धन की प्राप्ति होती है।"),
            ("children", "dull_intellect_and_few_children", "CAUTION",
             "It also notes slower judgement or limited number of children.",
             "साथ ही बुद्धि की मंदता और सीमित संतान संख्या की संभावना भी बताई गई है।"),
        ], "Ch. 24 v.89."),
        (6, 90, [
            ("career", "victory_over_enemies", "SUPPORT",
             "The 8th lord in the 6th house classically enables overcoming enemies.",
             "अष्टमेश के षष्ठ भाव में होने पर शत्रुओं पर विजय प्राप्त होती है।"),
            ("health", "illness_and_childhood_hazard_caution", "CAUTION",
             "It also cautions of illness tendencies and advises care near water and outdoor hazards during childhood.",
             "साथ ही रोग-प्रवृत्ति और बचपन में जल व बाहरी खतरों से सावधानी की सलाह दी गई है।"),
        ], "Ch. 24 v.90."),
        (7, 91, [
            ("marriage", "multiple_marriages_and_business_risk", "CAUTION",
             "The 8th lord in the 7th house indicates the possibility of two marriages and warns of business setbacks if afflicted by a malefic.",
             "अष्टमेश के सप्तम भाव में होने पर दो विवाह की संभावना और पाप ग्रह की युति में व्यापारिक गिरावट की चेतावनी दी गई है।"),
        ], "Ch. 24 v.91."),
        (8, 92, [
            ("health", "strong_longevity_in_own_house", "SUPPORT",
             "The 8th lord placed strongly in the 8th house itself classically indicates a long life.",
             "अष्टमेश के बलवान होकर अष्टम भाव में स्थित होने पर दीर्घायु का शुभ योग बनता है।"),
            ("character", "weak_placement_blame_tendency", "CAUTION",
             "If weak, longevity is moderate and classical texts warn of dishonesty and mutual blame.",
             "निर्बल होने पर मध्यम आयु तथा दोषारोपण व अनुचित व्यवहार की प्रवृत्ति बताई गई है।"),
        ], "Ch. 24 v.92."),
        (9, 93, [
            ("dharma", "heterodoxy_and_marital_strain", "CAUTION",
                 "The 8th lord in the 9th house classically warns of drifting from dharma, unorthodox views, a difficult spouse, and improper handling of others' resources.",
                 "अष्टमेश के नवम भाव में होने पर धर्म से विचलन, रूढ़ि-विरोध, कठिन जीवनसाथी और पराये धन पर लालसा की आशंका रहती है।"),
        ], "Ch. 24 v.93."),
        (10, 94, [
            ("career", "paternal_and_livelihood_challenges", "CAUTION",
             "The 8th lord in the 10th house classically warns of reduced paternal bliss, gossip, and career interruptions — mitigated if aspected by a benefic.",
             "अष्टमेश के दशम भाव में होने पर पितृ-सुख की कमी, निंदा-प्रवृत्ति और आजीविका में बाधा आती है; शुभ दृष्टि से ये दोष शांत होते हैं।"),
        ], "Ch. 24 v.94. Benefic aspect explicitly mitigates evils."),
        (11, 95, [
            ("health", "longevity_with_benefic_conjunction", "SUPPORT",
             "If the 8th lord joins a benefic in the 11th house, the native is classically indicated to enjoy long life.",
             "एकादश भाव में शुभ ग्रह के साथ अष्टमेश होने पर दीर्घायु का शुभ संकेत मिलता है।"),
            ("wealth", "early_hardship_then_improvement", "CAUTION",
             "With a malefic, early-life hardship and limited wealth are noted before improvement later.",
             "पाप ग्रह के साथ होने पर प्रारंभिक जीवन में आर्थिक कष्ट, किंतु बाद में सुधार की संभावना बताई गई है।"),
        ], "Ch. 24 v.95."),
        (12, 96, [
            ("health", "wasteful_expenses_and_vitality_caution", "CAUTION",
             "The 8th lord in the 12th house classically warns of expenditure on unwise pursuits and reduced constitutional vitality, especially with additional malefic presence.",
             "अष्टमेश के द्वादश भाव में होने पर अनुचित कार्यों में व्यय और जीवनी-शक्ति में कमी की आशंका रहती है, विशेषकर अतिरिक्त पाप ग्रह होने पर।"),
        ], "Ch. 24 v.96. Safely framed without deterministic short-life claim."),
    ]),

    9: (97, 108, [
        (1, 97, [
            ("fortune", "fortunate_learned_and_honoured", "SUPPORT",
             "The 9th lord in the 1st house classically confers good fortune, virtue, charm, learning, and honour from authority and the public.",
             "नवमेश के लग्न में होने पर व्यक्ति भाग्यशाली, गुणी, आकर्षक, विद्वान और समाज व शासन से सम्मानित होता है।"),
        ], "Ch. 24 v.97."),
        (2, 98, [
            ("wealth", "scholarly_wealthy_and_popular", "SUPPORT",
             "The 9th lord in the 2nd house indicates scholarship, popularity, wealth, and comfort from spouse and children.",
             "नवमेश के द्वितीय भाव में होने पर व्यक्ति विद्वान, सर्वप्रिय, धनी तथा पत्नी व संतान से सुखी होता है।"),
        ], "Ch. 24 v.98."),
        (3, 99, [
            ("family", "fraternal_bliss_and_virtue", "SUPPORT",
             "The 9th lord in the 3rd house classically indicates happiness through siblings, wealth, virtue, and charm.",
             "नवमेश के तृतीय भाव में होने पर भाई-बहनों का सुख, धन, सद्गुण और आकर्षण प्राप्त होता है।"),
        ], "Ch. 24 v.99."),
        (4, 100, [
            ("comforts", "homes_vehicles_and_maternal_devotion", "SUPPORT",
             "The 9th lord in the 4th house confers houses, conveyances, all-round prosperity, and devotion to one's mother.",
             "नवमेश के चतुर्थ भाव में होने पर गृह, वाहन, सर्वविध समृद्धि और माता के प्रति भक्ति प्राप्त होती है।"),
        ], "Ch. 24 v.100."),
        (5, 101, [
            ("children", "progeny_prosperity_and_learning", "SUPPORT",
             "The 9th lord in the 5th house indicates children, prosperity, respect for elders, courage, generosity, and scholarship.",
             "नवमेश के पंचम भाव में होने पर संतान, समृद्धि, गुरुजनों के प्रति भक्ति, साहस, दानशीलता और विद्वत्ता प्राप्त होती है।"),
        ], "Ch. 24 v.101 (OCR note: 'ch6thtable' read as 'charitable')."),
        (6, 102, [
            ("fortune", "meager_prosperity_and_enemy_trouble", "CAUTION",
             "The 9th lord in the 6th house classically indicates modest prosperity, strain with maternal relatives, and recurring trouble from enemies.",
             "नवमेश के षष्ठ भाव में होने पर सीमित समृद्धि, मातृपक्ष से असंतोष और शत्रुओं से परेशानी की आशंका रहती है।"),
        ], "Ch. 24 v.102."),
        (7, 103, [
            ("marriage", "happiness_after_marriage_and_fame", "SUPPORT",
             "The 9th lord in the 7th house classically indicates happiness after marriage, virtue, and renown.",
             "नवमेश के सप्तम भाव में होने पर विवाह के उपरांत सुख, सद्गुण और यश प्राप्त होता है।"),
        ], "Ch. 24 v.103."),
        (8, 104, [
            ("fortune", "reduced_prosperity_and_sibling_strain", "CAUTION",
             "The 9th lord in the 8th house classically indicates reduced prosperity and limited happiness from elder siblings.",
             "नवमेश के अष्टम भाव में होने पर समृद्धि में कमी और बड़े भाई-बहनों से सुख में कमी रहती है।"),
        ], "Ch. 24 v.104."),
        (9, 105, [
            ("fortune", "abundant_fortunes_and_virtues", "SUPPORT",
             "The 9th lord placed in the 9th house itself confers abundant fortune, virtues, attractiveness, and happiness through siblings.",
             "नवमेश के नवम भाव में ही होने पर प्रचुर सौभाग्य, सद्गुण, सौंदर्य और भाई-बहनों से सुख प्राप्त होता है।"),
        ], "Ch. 24 v.105."),
        (10, 106, [
            ("career", "high_authority_and_leadership", "SUPPORT",
             "The 9th lord in the 10th house classically elevates the native to leadership or high office, with virtue and widespread affection.",
             "नवमेश के दशम भाव में होने पर उच्च पद, नेतृत्व, सद्गुण और सर्वप्रियता प्राप्त होती है।"),
        ], "Ch. 24 v.106."),
        (11, 107, [
            ("gains", "growing_financial_gains_and_merit", "SUPPORT",
             "The 9th lord in the 11th house indicates steadily growing financial gains, respect for elders, virtue, and meritorious deeds.",
             "नवमेश के एकादश भाव में होने पर निरंतर धन वृद्धि, बड़ों के प्रति सम्मान, सद्गुण और पुण्य कर्मों की प्राप्ति होती है।"),
        ], "Ch. 24 v.107."),
        (12, 108, [
            ("dharma", "spending_on_auspicious_acts", "SUPPORT",
             "The 9th lord in the 12th house inclines the native to spend generously on auspicious acts and hospitality.",
             "नवमेश के द्वादश भाव में होने पर जातक शुभ कार्यों और अतिथि-सत्कार में उदारतापूर्वक व्यय करता है।"),
            ("fortune", "loss_of_fortunes_via_generosity", "CAUTION",
             "Classical text cautions that excessive spending on guests and charities may deplete accumulated fortune.",
             "अत्यधिक आतिथ्य व दान-व्यय के कारण संचित सौभाग्य में कमी की आशंका भी बताई गई है।"),
        ], "Ch. 24 v.108."),
    ]),

    10: (109, 120, [
        (1, 109, [
            ("career", "scholarly_famous_and_rising_wealth", "SUPPORT",
             "The 10th lord in the 1st house indicates scholarship, fame, poetic talent, and steadily increasing wealth.",
             "दशमेश के लग्न में होने पर विद्वत्ता, यश, काव्य-प्रतिभा और निरंतर बढ़ने वाले धन का योग बनता है।"),
            ("health", "boyhood_health_sensitivity", "CAUTION",
             "Classical text notes possible health sensitivity during boyhood before happiness later on.",
             "बचपन में स्वास्थ्य संबंधी संवेदनशीलता तथा बाद के जीवन में सुख का संकेत मिलता है।"),
        ], "Ch. 24 v.109."),
        (2, 110, [
            ("wealth", "wealthy_honoured_and_paternal_happiness", "SUPPORT",
             "The 10th lord in the 2nd house confers wealth, virtue, honour from authority, charity, and happiness from father and family.",
             "दशमेश के द्वितीय भाव में होने पर धन, सद्गुण, राजसम्मान, दानशीलता और पिता आदि से सुख प्राप्त होता है।"),
        ], "Ch. 24 v.110 (OCR note: 'ch6thtable' read as 'charitable')."),
        (3, 111, [
            ("character", "valorous_eloquent_and_truthful", "SUPPORT",
             "The 10th lord in the 3rd house brings happiness from brothers and assistants, courage, virtue, eloquence, and truthfulness.",
             "दशमेश के तृतीय भाव में होने पर भाइयों व सेवकों का सुख, पराक्रम, सद्गुण, वाक्पटुता और सत्यवादिता प्राप्त होती है।"),
        ], "Ch. 24 v.111."),
        (4, 112, [
            ("comforts", "conveyances_lands_and_maternal_welfare", "SUPPORT",
             "The 10th lord in the 4th house indicates happiness, devotion to mother's welfare, ownership of conveyances/land/houses, virtue, and wealth.",
             "दशमेश के चतुर्थ भाव में होने पर सुख, माता के कल्याण में रुचि, वाहन-भूमि-गृह स्वामित्व, सद्गुण और धन प्राप्त होता है।"),
        ], "Ch. 24 v.112."),
        (5, 113, [
            ("education", "learning_wealth_and_progeny", "SUPPORT",
             "The 10th lord in the 5th house confers diverse learning, lasting cheerfulness, wealth, and happiness through children.",
             "दशमेश के पंचम भाव में होने पर विविध विद्याएँ, प्रसन्नता, धन और संतान सुख प्राप्त होता है।"),
        ], "Ch. 24 v.113."),
        (6, 114, [
            ("career", "skilful_yet_wealth_and_enemy_strain", "CAUTION",
             "The 10th lord in the 6th house warns of reduced paternal happiness, financial shortage despite skill, and opposition from enemies.",
             "दशमेश के षष्ठ भाव में होने पर पितृ-सुख में कमी, कुशल होने पर भी धन की तंगी और शत्रुओं से बाधा रहती है।"),
        ], "Ch. 24 v.114."),
        (7, 115, [
            ("marriage", "marital_happiness_and_virtue", "SUPPORT",
             "The 10th lord in the 7th house indicates happiness through spouse, intelligence, virtue, eloquence, truthfulness, and religious conduct.",
             "दशमेश के सप्तम भाव में होने पर जीवनसाथी से सुख, बुद्धिमत्ता, सद्गुण, वाक्पटुता, सत्यवादिता और धार्मिकता प्राप्त होती है।"),
        ], "Ch. 24 v.115."),
        (8, 116, [
            ("health", "longevity_supported", "SUPPORT",
             "The 10th lord in the 8th house is noted as supporting long life.",
             "दशमेश के अष्टम भाव में होने पर दीर्घायु का संकेत मिलता है।"),
            ("career", "career_inactivity_and_criticism", "CAUTION",
             "It also warns of interruptions in productive work and a tendency to criticize others.",
             "साथ ही कार्यक्षेत्र में अवरोध और दूसरों की आलोचना करने की प्रवृत्ति बताई गई है।"),
        ], "Ch. 24 v.116."),
        (9, 117, [
            ("career", "royal_status_wealth_and_progeny", "SUPPORT",
             "The 10th lord in the 9th house classically brings high status, authority equal to a king, wealth, and progenic happiness.",
             "दशमेश के नवम भाव में होने पर उच्च पद, राजा के समान प्रतिष्ठा, धन और संतान सुख प्राप्त होता है।"),
        ], "Ch. 24 v.117."),
        (10, 118, [
            ("career", "mastery_in_work_and_devotion_to_elders", "SUPPORT",
             "The 10th lord placed in the 10th house itself confers skill in all endeavours, courage, truthfulness, and devotion to elders.",
             "दशमेश के दशम भाव में ही होने पर सभी कार्यों में निपुणता, साहस, सत्यवादिता और गुरुजनों के प्रति भक्ति होती है।"),
        ], "Ch. 24 v.118."),
        (11, 119, [
            ("gains", "wealth_happiness_and_sons", "SUPPORT",
             "The 10th lord in the 11th house confers wealth, happiness, children, virtue, truthfulness, and lasting cheer.",
             "दशमेश के एकादश भाव में होने पर धन, सुख, संतान, सद्गुण, सत्यवादिता और निरंतर प्रसन्नता प्राप्त होती है।"),
        ], "Ch. 24 v.119."),
        (12, 120, [
            ("expenditure", "expenses_and_anxiety_despite_skill", "CAUTION",
             "The 10th lord in the 12th house classically warns of expenses through authorities, fear of rivals, and worry despite personal skill.",
             "दशमेश के द्वादश भाव में होने पर राजपक्ष से व्यय, शत्रुओं का भय और कुशल होने पर भी मानसिक चिंता रहती है।"),
        ], "Ch. 24 v.120."),
    ]),

    11: (121, 132, [
        (1, 121, [
            ("gains", "continuous_gains_eloquence_and_fairness", "SUPPORT",
             "The 11th lord in the 1st house indicates sincerity, wealth, happiness, impartiality, poetic/eloquent speech, and steady gains.",
             "एकादशेश के लग्न में होने पर सरल स्वभाव, धन, सुख, समदृष्टि, काव्य-वाक्पटुता और निरंतर लाभ प्राप्त होता है।"),
        ], "Ch. 24 v.121."),
        (2, 122, [
            ("wealth", "all_wealth_accomplishments_and_charity", "SUPPORT",
             "The 11th lord in the 2nd house confers all kinds of wealth, accomplishments, charity, religiousness, and lasting happiness.",
             "एकादशेश के द्वितीय भाव में होने पर सर्वविध धन, उपलब्धियाँ, दानशीलता, धार्मिकता और स्थायी सुख मिलता है।"),
        ], "Ch. 24 v.122 (OCR note: 'ch6thtable' read as 'charitable')."),
        (3, 123, [
            ("gains", "skill_wealth_and_sibling_bliss", "SUPPORT",
             "The 11th lord in the 3rd house brings skill in all jobs, wealth, and happiness from siblings.",
             "एकादशेश के तृतीय भाव में होने पर कार्य-कुशलता, धन और भाई-बहनों से सुख प्राप्त होता है।"),
            ("health", "occasional_joint_sensitivity", "CAUTION",
             "Classical text mentions occasional susceptibility to gout or joint discomfort.",
             "शास्त्रीय वचन में कभी-कभी वात या जोड़ों के दर्द की संवेदनशीलता का उल्लेख है।"),
        ], "Ch. 24 v.123."),
        (4, 124, [
            ("comforts", "gains_via_maternal_side_and_property", "SUPPORT",
             "The 11th lord in the 4th house indicates gains through maternal relatives, pilgrimages, and happiness of home and lands.",
             "एकादशेश के चतुर्थ भाव में होने पर मातृपक्ष से लाभ, तीर्थ-यात्राएँ तथा गृह एवं भूमि का सुख प्राप्त होता है।"),
        ], "Ch. 24 v.124."),
        (5, 125, [
            ("education", "happy_educated_and_religious", "SUPPORT",
             "The 11th lord in the 5th house brings happiness, education, virtue, and religious inclination.",
             "एकादशेश के पंचम भाव में होने पर सुख, शिक्षा, सद्गुण और धार्मिक प्रवृत्ति प्राप्त होती है।"),
        ], "Ch. 24 v.125."),
        (6, 126, [
            ("health", "illness_exile_and_enemy_trouble", "CAUTION",
             "The 11th lord in the 6th house warns of health sensitivity, harsh temperament, residing in distant places, and trouble from enemies.",
             "एकादशेश के षष्ठ भाव में होने पर रोग-प्रवृत्ति, कठोर स्वभाव, विदेश/दूर प्रवास और शत्रुओं से परेशानी की आशंका रहती है।"),
        ], "Ch. 24 v.126."),
        (7, 127, [
            ("gains", "gains_through_spouse_family", "SUPPORT",
             "The 11th lord in the 7th house indicates continuous gains through the spouse's relatives, generosity, and virtue.",
             "एकादशेश के सप्तम भाव में होने पर जीवनसाथी के परिजनों से लाभ, उदारता और सद्गुण प्राप्त होते हैं।"),
            ("marriage", "sensuous_and_spouse_directed", "CAUTION",
             "Classical text also notes heightened sensuality and deference to the spouse's commands.",
             "साथ ही कामुकता और जीवनसाथी के प्रभाव में रहने की प्रवृत्ति भी बताई गई है।"),
        ], "Ch. 24 v.127."),
        (8, 128, [
            ("health", "longevity_support", "SUPPORT",
             "The 11th lord in the 8th house is noted as supporting long life.",
             "एकादशेश के अष्टम भाव में होने पर दीर्घायु का संकेत मिलता है।"),
            ("career", "reversals_and_marital_sensitivity", "CAUTION",
             "It also warns of reversals in undertakings and sensitivity regarding the spouse's well-being.",
             "साथ ही कार्यों में उलटफेर और जीवनसाथी के कल्याण के प्रति संवेदनशीलता का भी उल्लेख है।"),
        ], "Ch. 24 v.128. Safely framed without deterministic predecease claim."),
        (9, 129, [
            ("fortune", "fortunate_honoured_and_affluent", "SUPPORT",
             "The 11th lord in the 9th house indicates good fortune, skill, truthfulness, honour from authority, and affluence.",
             "एकादशेश के नवम भाव में होने पर सौभाग्य, कुशलता, सत्यवादिता, राजसम्मान और समृद्धि प्राप्त होती है।"),
        ], "Ch. 24 v.129."),
        (10, 130, [
            ("career", "honoured_virtuous_and_self_controlled", "SUPPORT",
             "The 11th lord in the 10th house brings honour from authority, virtue, devotion to dharma, intelligence, truthfulness, and self-control.",
             "एकादशेश के दशम भाव में होने पर राजसम्मान, सद्गुण, धर्म-निष्ठा, बुद्धि, सत्यवादिता और इंद्रिय-संयम प्राप्त होता है।"),
        ], "Ch. 24 v.130."),
        (11, 131, [
            ("gains", "universal_gains_and_growing_learning", "SUPPORT",
             "The 11th lord in the 11th house itself confers gains in all undertakings and steadily expanding learning and happiness.",
             "एकादशेश के एकादश भाव में होने पर सभी कार्यों में लाभ तथा विद्या और सुख में निरंतर वृद्धि होती है।"),
        ], "Ch. 24 v.131."),
        (12, 132, [
            ("dharma", "reliance_on_good_deeds", "SUPPORT",
             "The 11th lord in the 12th house classically notes reliance on good deeds.",
             "एकादशेश के द्वादश भाव में होने पर व्यक्ति शुभ कर्मों पर आश्रित रहता है।"),
            ("marriage", "sensuality_and_foreign_associations", "CAUTION",
             "It also notes sensuality, potential for multiple marriages, and association with foreign or unorthodox circles.",
             "साथ ही भोग-प्रवृत्ति, एकाधिक विवाह और विदेशी/अपरंपरागत लोगों से मित्रता की संभावना बताई गई है।"),
        ], "Ch. 24 v.132 (OCR note: 'barb6thans' read as 'foreign/uncultured people')."),
    ]),

    12: (133, 144, [
        (1, 133, [
            ("expenditure", "spendthrift_and_weak_constitution", "CAUTION",
             "The 12th lord in the 1st house classically warns of heavy spending, delicate constitution, kapha (phlegmatic) sensitivity, and reduced wealth or learning.",
             "द्वादशेश के लग्न में होने पर अधिक व्यय, दुर्बल शरीर, कफ-जन्य संवेदनशीलता तथा धन और विद्या में कमी की आशंका रहती है।"),
        ], "Ch. 24 v.133."),
        (2, 134, [
            ("character", "religious_sweet_speech_and_virtue", "SUPPORT",
             "The 12th lord in the 2nd house indicates religious inclination, sweet speech, virtues, and happiness.",
             "द्वादशेश के द्वितीय भाव में होने पर धार्मिकता, मधुर वाणी, सद्गुण और सुख प्राप्त होता है।"),
            ("expenditure", "unwise_expenditure_caution", "CAUTION",
             "Classical text simultaneously cautions of expenditure on inauspicious or unwise deeds.",
             "साथ ही अनुचित कार्यों पर व्यय होने की शास्त्रीय चेतावनी भी दी गई है।"),
        ], "Ch. 24 v.134."),
        (3, 135, [
            ("family", "limited_sibling_bliss_and_self_focus", "CAUTION",
             "The 12th lord in the 3rd house indicates limited fraternal happiness, hostility toward others, and heightened self-focus.",
             "द्वादशेश के तृतीय भाव में होने पर भाई-बहनों से सुख की कमी, दूसरों के प्रति द्वेष और स्वार्थ-भाव की प्रवृत्ति रहती है।"),
        ], "Ch. 24 v.135."),
        (4, 136, [
            ("comforts", "losses_in_property_and_maternal_strain", "CAUTION",
             "The 12th lord in the 4th house warns of reduced maternal happiness and recurring losses concerning lands, conveyances, and homes.",
             "द्वादशेश के चतुर्थ भाव में होने पर मातृ-सुख में कमी तथा भूमि, वाहन और गृह से संबंधित निरंतर हानि की आशंका रहती है।"),
        ], "Ch. 24 v.136."),
        (5, 137, [
            ("children", "progeny_learning_and_pilgrimage_expense", "CAUTION",
             "The 12th lord in the 5th house warns of hurdles in progeny and learning, leading to expenditure and pilgrimages seeking children.",
             "द्वादशेश के पंचम भाव में होने पर संतान और विद्या में अवरोध तथा संतान-प्राप्ति हेतु व्यय और तीर्थ-यात्राओं की संभावना रहती है।"),
        ], "Ch. 24 v.137."),
        (6, 138, [
            ("character", "kin_enmity_anger_and_conduct_caution", "CAUTION",
             "The 12th lord in the 6th house warns of enmity with one's own people, anger, distress, and lapses in ethical conduct.",
             "द्वादशेश के षष्ठ भाव में होने पर स्वजनों से वैर, क्रोध, कष्ट और नैतिक आचरण में चूक की आशंका रहती है।"),
        ], "Ch. 24 v.138."),
        (7, 139, [
            ("marriage", "expense_via_spouse_and_reduced_bliss", "CAUTION",
             "The 12th lord in the 7th house indicates expenses on account of spouse, limited conjugal bliss, and reduced learning or vigor.",
             "द्वादशेश के सप्तम भाव में होने पर जीवनसाथी के कारण व्यय, दांपत्य सुख में कमी तथा विद्या व बल की न्यूनता रहती है।"),
        ], "Ch. 24 v.139."),
        (8, 140, [
            ("gains", "steady_gains_affable_speech_and_virtue", "SUPPORT",
             "The 12th lord in the 8th house classically confers steady gains, affable speech, moderate longevity, and good qualities.",
             "द्वादशेश के अष्टम भाव में होने पर निरंतर लाभ, मधुर व्यवहार, मध्यम आयु और सभी उत्तम गुण प्राप्त होते हैं।"),
        ], "Ch. 24 v.140."),
        (9, 141, [
            ("dharma", "disrespect_and_self_serving_tendency", "CAUTION",
             "The 12th lord in the 9th house classically warns of disrespect toward elders, friction even with friends, and self-centered motives.",
             "द्वादशेश के नवम भाव में होने पर गुरुजनों का अनादर, मित्रों से भी विरोध और स्वार्थ-परक प्रवृत्ति की आशंका रहती है।"),
        ], "Ch. 24 v.141."),
        (10, 142, [
            ("expenditure", "expenses_through_authority_and_moderate_paternal_bliss", "CAUTION",
             "The 12th lord in the 10th house indicates expenses through authorities and only moderate paternal happiness.",
             "द्वादशेश के दशम भाव में होने पर राजपक्ष से व्यय और सीमित पितृ-सुख प्राप्त होता है।"),
        ], "Ch. 24 v.142."),
        (11, 143, [
            ("gains", "occasional_gains_through_others", "SUPPORT",
             "The 12th lord in the 11th house notes occasional gains through others.",
             "द्वादशेश के एकादश भाव में होने पर कभी-कभी दूसरों के माध्यम से लाभ प्राप्त होता है।"),
            ("expenditure", "losses_and_dependency", "CAUTION",
             "It also warns of financial losses and being raised or supported by others.",
             "साथ ही आर्थिक हानि और दूसरों के आश्रय में पलने की प्रवृत्ति बताई गई है।"),
        ], "Ch. 24 v.143."),
        (12, 144, [
            ("expenditure", "heavy_expenses_and_irritability", "CAUTION",
             "The 12th lord in the 12th house itself warns of heavy expenditure, limited physical comfort, irritability, and spitefulness.",
             "द्वादशेश के द्वादश भाव में होने पर भारी व्यय, शारीरिक सुख में कमी, चिड़चिड़ापन और द्वेष-भाव की आशंका रहती है।"),
        ], "Ch. 24 v.144."),
    ]),
}


def build_lord(lord_num: int) -> dict[str, Any]:
    v_start, v_end, placements = LORD_PLACEMENTS[lord_num]
    planet = f"LORD_{lord_num:02d}"
    pp = f"BPHS-024-{planet}"
    clauses = []
    for target_house, verse, outcomes_spec, note in placements:
        cid = f"V9-LORD-{lord_num:02d}-C{target_house:02d}"
        cond = _leaf(f"{cid}-L1", planet, "HOUSE", "EQ", target_house)
        clauses.append(
            _clause(
                cid, pp, 24, verse, verse, "HOUSE_LORD", target_house, cond, outcomes_spec,
                subject_planet=planet,
                source_notes=note,
                ambiguities=[DUAL_LORDSHIP_NOTE],
            )
        )
    return {
        "meta": _meta("HOUSE_LORDS", f"lord_{lord_num:02d}", 24, v_start, v_end),
        "clauses": clauses,
    }


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    bhava_builders = {
        7: build_bhava_07,
        8: build_bhava_08,
        9: build_bhava_09,
        10: build_bhava_10,
        11: build_bhava_11,
        12: build_bhava_12,
    }
    total_clauses = 0
    total_outcomes = 0

    for num, fn in bhava_builders.items():
        data = fn()
        _write_json(BHAVAS_DIR / f"bhava_{num:02d}.json", data)
        c_cnt = len(data["clauses"])
        o_cnt = sum(len(c["outcomes"]) for c in data["clauses"])
        total_clauses += c_cnt
        total_outcomes += o_cnt
        print(f"bhava_{num:02d}.json: {c_cnt} clauses, {o_cnt} outcomes")

    for num in range(7, 13):
        data = build_lord(num)
        _write_json(LORDS_DIR / f"lord_{num:02d}.json", data)
        c_cnt = len(data["clauses"])
        o_cnt = sum(len(c["outcomes"]) for c in data["clauses"])
        total_clauses += c_cnt
        total_outcomes += o_cnt
        print(f"lord_{num:02d}.json: {c_cnt} clauses, {o_cnt} outcomes")

    print(f"TOTAL V9B: 12 files, {total_clauses} clauses, {total_outcomes} outcomes")


if __name__ == "__main__":
    main()
