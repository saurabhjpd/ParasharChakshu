"""V8.4 — Build all 10 source-faithful Mars Mahadasha classical JSON files.

Directly derived from verbatim BPHS PDF text (Santhanam edition):
- Ch. 47 v. 27-33 (Mars Mahadasha general principles)
- Ch. 54 v. 1-76 (all nine Mars Antardashas)

Zero generic templates. Every condition tree preserves the exact planets,
reference points (LAGNA / MA), signs, houses, dignities, strength, Navamsha,
conjunction, aspect, and lordship qualifications stated in each verse.
All clauses keep expert_review_status="NOT_REVIEWED" and scoring_eligibility=False.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "src" / "parashar" / "knowledge" / "classical" / "mars"

SOURCE_BASE = {
    "book": "Brihat Parashara Hora Shastra",
    "edition": "BPHS_SANTHANAM_S3_PDF",
    "url": "https://vedic-astro.s3.amazonaws.com/books/bhrihat_parasara_hora_shastra.pdf",
}

BENEFICS = ["JU", "VE", "MO", "ME"]
BENEFIC_NAVAMSHAS = [2, 3, 4, 6, 7, 9, 12]


def _malefics_except(pid: str) -> list[str]:
    return [p for p in ("SU", "MA", "SA", "RA", "KE") if p != pid]


def _leaf(
    cid: str,
    planet: str,
    attr: str,
    op: str,
    value: Any,
    ref: str = "LAGNA",
    **extra: Any,
) -> dict[str, Any]:
    node: dict[str, Any] = {
        "condition_id": cid,
        "planet": planet,
        "reference": ref,
        "attribute": attr,
        "operator": op,
        "value": value,
    }
    node.update(extra)
    return node


def _out(
    oid: str,
    cid: str,
    domain: str,
    event: str,
    direction: str,
    en: str,
    hi: str,
    event_keys: list[str] | None = None,
) -> dict[str, Any]:
    return {
        "outcome_id": oid,
        "clause_id": cid,
        "domain": domain,
        "event": event,
        "event_keys": list(event_keys or []),
        "direction": direction,
        "en": en,
        "hi": hi,
        "expert_review_status": "NOT_REVIEWED",
        "scoring_eligibility": False,
    }


def _clause(
    *,
    clause_id: str,
    parent_passage: str,
    chapter: int,
    verse_start: int,
    verse_end: int,
    md: str,
    ad: str | None,
    conditions: dict[str, Any] | None,
    outcomes: list[dict[str, Any]],
    unconditional: bool = False,
    timing_notes: str = "",
    source_notes: str = "",
    ambiguities: list[str] | None = None,
    remedy: dict[str, str] | None = None,
) -> dict[str, Any]:
    return {
        "clause_id": clause_id,
        "parent_passage": parent_passage,
        "source": {
            **SOURCE_BASE,
            "chapter": chapter,
            "verse_start": verse_start,
            "verse_end": verse_end,
        },
        "period": {"md": md, "ad": ad, "pd": None},
        "scope": "MD_ONLY" if ad is None else "MD_AD",
        "unconditional": unconditional,
        "conditions": conditions,
        "exceptions": [],
        "outcomes": outcomes,
        "timing_notes": timing_notes,
        "source_notes": source_notes,
        "ambiguities": list(ambiguities or []),
        "remedy": remedy,
        "expert_review_status": "NOT_REVIEWED",
        "scoring_eligibility": False,
        "status": "IMPLEMENTED_PENDING_SME",
    }


def _file(
    period_group: str,
    passage_id: str,
    chapter: int,
    verse_start: int,
    verse_end: int,
    clauses: list[dict[str, Any]],
) -> dict[str, Any]:
    return {
        "meta": {
            "period_group": period_group,
            "passage_id": passage_id,
            "source": {
                **SOURCE_BASE,
                "chapter": chapter,
                "verse_start": verse_start,
                "verse_end": verse_end,
            },
        },
        "clauses": clauses,
    }


def _o(
    cid: str,
    items: list[tuple[str, str, str, str, str, list[str]]],
) -> list[dict[str, Any]]:
    return [
        _out(f"{cid}-O{i}", cid, dom, ev, dir_, en, hi, keys)
        for i, (dom, ev, dir_, en, hi, keys) in enumerate(items, start=1)
    ]


def build_all() -> dict[str, dict[str, Any]]:
    files: dict[str, dict[str, Any]] = {}

    # ------------------------------------------------------------------
    # 1. Mars Mahadasha — BPHS Ch. 47 v. 27-33
    # ------------------------------------------------------------------
    md_p = "BPHS-047-MA"
    files["mars_md.json"] = _file(
        "MA_MD",
        md_p,
        47,
        27,
        33,
        [
            _clause(
                clause_id="MA-MD-C01",
                parent_passage=md_p,
                chapter=47,
                verse_start=27,
                verse_end=30,
                md="MA",
                ad=None,
                conditions={
                    "all": [
                        {
                            "any": [
                                _leaf("MA-MD-C01-L1", "MA", "DIGNITY", "IN", ["EXALTED", "MOOLATRIKONA", "OWN"]),
                                _leaf("MA-MD-C01-L2", "MA", "HOUSE", "IN", [1, 4, 7, 10, 11, 2]),
                            ]
                        },
                        _leaf("MA-MD-C01-L3", "MA", "STRENGTH", "IS", "STRONG"),
                        _leaf("MA-MD-C01-L4", "MA", "NAVAMSHA_SIGN", "IN", BENEFIC_NAVAMSHAS),
                        _leaf("MA-MD-C01-L5", "MA", "CONJUNCTION", "IN", BENEFICS),
                    ]
                },
                outcomes=_o(
                    "MA-MD-C01",
                    [
                        ("career", "kingdom_authority", "SUPPORT", "Acquisition of kingdom or high administrative/political office", "राज्य प्राप्ति या उच्च प्रशासनिक/राजनीतिक पद", ["career_growth", "professional_recognition"]),
                        ("finance", "wealth_gain", "SUPPORT", "Gain of wealth", "धन लाभ", ["financial_gain"]),
                        ("property", "land_gain", "SUPPORT", "Gain of land", "भूमि लाभ", ["property_acquisition"]),
                        ("public_status", "govt_recognition", "SUPPORT", "Recognition by Government", "राजकीय सम्मान", ["professional_recognition"]),
                        ("finance", "foreign_wealth", "SUPPORT", "Gain of wealth from foreign countries", "विदेश से धन लाभ", ["financial_gain"]),
                        ("property", "vehicles", "SUPPORT", "Acquisition of conveyances", "वाहन प्राप्ति", ["vehicle_acquisition"]),
                        ("property", "ornaments", "SUPPORT", "Acquisition of ornaments", "आभूषण प्राप्ति", []),
                        ("family", "sibling_happiness", "SUPPORT", "Happiness and good relations with co-borns", "भाइयों से सुख एवं सौहार्द", []),
                    ],
                ),
                source_notes="Exaltation, Moolatrikona, own Rashi, Kendra, 11th or 2nd with strength, in a benefic Navamsha and associated with a benefic.",
                ambiguities=[
                    "Mars Moolatrikona is the first 12 degrees of Aries (Ch. 3 v. 51-54); whole-sign checks do not isolate exact degree boundaries.",
                    "Ambiguous whether 'with strength, in a benefic Navamsha and associated with a benefic' modifies only the house placements or also exaltation/Moolatrikona/own sign.",
                    "Natural benefic Navamsha set includes Moon and Mercury signs without conditional waxing/association filtering.",
                ],
            ),
            _clause(
                clause_id="MA-MD-C02",
                parent_passage=md_p,
                chapter=47,
                verse_start=31,
                verse_end=32,
                md="MA",
                ad=None,
                conditions={
                    "all": [
                        _leaf("MA-MD-C02-L1", "MA", "STRENGTH", "IS", "STRONG"),
                        _leaf("MA-MD-C02-L2", "MA", "HOUSE", "IN", [1, 4, 7, 10, 3]),
                    ]
                },
                outcomes=_o(
                    "MA-MD-C02",
                    [
                        ("finance", "wealth_through_valor", "SUPPORT", "Gain of wealth through valor", "पराक्रम से धन लाभ", ["financial_gain"]),
                        ("general", "victory_over_enemies", "SUPPORT", "Victory over enemies", "शत्रु विजय", []),
                        ("marriage", "spouse_happiness", "SUPPORT", "Happiness from wife", "पत्नी सुख", []),
                        ("children", "children_happiness", "SUPPORT", "Happiness from children", "सन्तान सुख", []),
                        ("general", "end_of_dasha_caution", "CAUTION", "Possibility of some unfavorable effects at the end of the Dasha", "दशा के अन्त में कुछ अशुभ फल की आशंका", []),
                    ],
                ),
                timing_notes="Unfavorable effects are noted as possible toward the end of Mars Mahadasha.",
                source_notes="Strong Mars placed in a Kendra or in 3rd house.",
            ),
            _clause(
                clause_id="MA-MD-C03",
                parent_passage=md_p,
                chapter=47,
                verse_start=33,
                verse_end=33,
                md="MA",
                ad=None,
                conditions={
                    "any": [
                        _leaf("MA-MD-C03-L1", "MA", "DIGNITY", "IS", "DEBILITATED"),
                        _leaf("MA-MD-C03-L2", "MA", "STRENGTH", "IS", "WEAK"),
                        _leaf("MA-MD-C03-L3", "MA", "HOUSE", "IN", [6, 8, 12]),
                        _leaf("MA-MD-C03-L4", "MA", "CONJUNCTION", "IN", _malefics_except("MA")),
                        _leaf("MA-MD-C03-L5", "MA", "ASPECTED_BY_MALEFIC", "IS", True),
                    ]
                },
                outcomes=_o(
                    "MA-MD-C03",
                    [
                        ("finance", "wealth_loss", "CAUTION", "Loss of wealth", "धन हानि", ["financial_pressure"]),
                        ("health", "distress", "CAUTION", "Distress and hardships", "कष्ट एवं परेशानी", []),
                        ("general", "unfavorable_effects", "CAUTION", "Unfavorable effects", "अशुभ फल", []),
                    ],
                ),
                source_notes="Debilitated, weak, in an inauspicious house (6th, 8th, 12th), or associated with or aspected by malefics.",
                ambiguities=[
                    "'Inauspicious House' is operationalized as dusthanas 6, 8, 12; some commentators also consider maraka or 3rd.",
                    "ASPECTED_BY_MALEFIC in the evaluator checks SU/MA/SA full Parashari aspects only (not RA/KE).",
                ],
            ),
        ],
    )

    # ------------------------------------------------------------------
    # 2. Mars - Mars AD — BPHS Ch. 54 v. 1-8
    # ------------------------------------------------------------------
    p = "BPHS-054-MA-MA"
    files["mars_mars.json"] = _file(
        "MA_MA",
        p,
        54,
        1,
        8,
        [
            _clause(
                clause_id="MA-MA-C01",
                parent_passage=p,
                chapter=54,
                verse_start=1,
                verse_end=2,
                md="MA",
                ad="MA",
                conditions={
                    "any": [
                        _leaf("MA-MA-C01-L1", "MA", "HOUSE", "IN", [1, 4, 7, 10, 5, 9, 11, 3, 2]),
                        _leaf("MA-MA-C01-L2", "MA", "CONJUNCT_HOUSE_LORD", "IS", True, house=1),
                    ]
                },
                outcomes=_o(
                    "MA-MA-C01",
                    [
                        ("finance", "wealth_royal_favour", "SUPPORT", "Gains of wealth by the beneficence of the king", "राजकृपा से धन लाभ", ["financial_gain"]),
                        ("finance", "lakshmi_grace", "SUPPORT", "Beneficence of Goddess Lakshmi", "लक्ष्मी कृपा", ["financial_gain"]),
                        ("career", "kingdom_recovery", "SUPPORT", "Recovery of a lost kingdom and wealth", "खोये राज्य एवं धन की पुनः प्राप्ति", ["career_growth", "financial_gain"]),
                        ("children", "birth_of_son", "SUPPORT", "Birth of a son", "पुत्र प्राप्ति", []),
                    ],
                ),
                source_notes="Mars in Kendra, 5th, 9th, 11th, 3rd or 2nd, or associated with the Lord of Lagna.",
            ),
            _clause(
                clause_id="MA-MA-C02",
                parent_passage=p,
                chapter=54,
                verse_start=3,
                verse_end=4,
                md="MA",
                ad="MA",
                conditions={
                    "all": [
                        {
                            "any": [
                                _leaf("MA-MA-C02-L1", "MA", "DIGNITY", "IN", ["EXALTED", "OWN"]),
                                _leaf("MA-MA-C02-L2", "MA", "NAVAMSHA_SIGN", "IN", [1, 8]),
                            ]
                        },
                        _leaf("MA-MA-C02-L3", "MA", "STRENGTH", "IS", "STRONG"),
                    ]
                },
                outcomes=_o(
                    "MA-MA-C02",
                    [
                        ("public_status", "ambition_fulfilled", "SUPPORT", "Fulfillment of ambitions by the beneficence of the king", "राजकृपा से मनोरथ सिद्धि", ["professional_recognition"]),
                        ("property", "house_gain", "SUPPORT", "Acquisition of a house", "गृह प्राप्ति", ["property_acquisition"]),
                        ("property", "land_gain", "SUPPORT", "Acquisition of land", "भूमि लाभ", ["property_acquisition"]),
                        ("property", "cattle_gain", "SUPPORT", "Acquisition of cow, buffalo and livestock", "गाय-भैंस आदि पशुधन लाभ", []),
                    ],
                ),
                source_notes="Mars in exaltation, own Rashi, or own Navamsha (Aries/Scorpio) and endowed with strength.",
            ),
            _clause(
                clause_id="MA-MA-C03",
                parent_passage=p,
                chapter=54,
                verse_start=5,
                verse_end=5,
                md="MA",
                ad="MA",
                conditions={
                    "any": [
                        _leaf("MA-MA-C03-L1", "MA", "HOUSE", "IN", [8, 12]),
                        _leaf("MA-MA-C03-L2", "MA", "CONJUNCTION", "IN", _malefics_except("MA")),
                        _leaf("MA-MA-C03-L3", "MA", "ASPECTED_BY_MALEFIC", "IS", True),
                    ]
                },
                outcomes=_o(
                    "MA-MA-C03",
                    [
                        ("health", "urinary_troubles", "CAUTION", "Urinary troubles", "मूत्र सम्बन्धी कष्ट", []),
                        ("health", "wounds", "CAUTION", "Wounds", "घाव या चोट", []),
                        ("health", "snake_danger", "CAUTION", "Danger from snakes", "सर्प भय", []),
                        ("legal_disputes", "royal_danger", "CAUTION", "Danger from the king/authorities", "राज भय", []),
                    ],
                ),
                source_notes="Mars in 8th or 12th, or associated with or aspected by malefics.",
                ambiguities=["ASPECTED_BY_MALEFIC evaluates SU/MA/SA aspects only."],
            ),
            _clause(
                clause_id="MA-MA-C04",
                parent_passage=p,
                chapter=54,
                verse_start=6,
                verse_end=8,
                md="MA",
                ad="MA",
                conditions=_leaf("MA-MA-C04-L1", "MA", "OWNS_HOUSE", "IN", [2, 7]),
                outcomes=_o(
                    "MA-MA-C04",
                    [
                        ("health", "mental_agony", "CAUTION", "Mental agony", "मानसिक पीड़ा", []),
                        ("health", "body_pains", "CAUTION", "Body pains", "शारीरिक पीड़ा", []),
                    ],
                ),
                source_notes="Mars as Lord of 2nd or 7th house.",
                remedy={
                    "en": "Perform Rudra Japa and donate a red-coloured bull for relief, restored health, wealth, and happiness.",
                    "hi": "स्वास्थ्य, धन और सुख की प्राप्ति हेतु रुद्र जप तथा लाल बैल का दान।",
                },
            ),
        ],
    )

    # ------------------------------------------------------------------
    # 3. Mars - Rahu AD — BPHS Ch. 54 v. 9-14
    # ------------------------------------------------------------------
    p = "BPHS-054-MA-RA"
    files["mars_rahu.json"] = _file(
        "MA_RA",
        p,
        54,
        9,
        14,
        [
            _clause(
                clause_id="MA-RA-C01",
                parent_passage=p,
                chapter=54,
                verse_start=9,
                verse_end=10,
                md="MA",
                ad="RA",
                conditions={
                    "all": [
                        {
                            "any": [
                                _leaf("MA-RA-C01-L1", "RA", "SIGN", "IN", [2, 3]),
                                _leaf("MA-RA-C01-L2", "RA", "DIGNITY", "IN", ["EXALTED", "MOOLATRIKONA"]),
                                _leaf("MA-RA-C01-L3", "RA", "HOUSE", "IN", [1, 4, 7, 10, 11, 5, 9]),
                            ]
                        },
                        _leaf("MA-RA-C01-L4", "RA", "CONJUNCTION", "IN", BENEFICS),
                    ]
                },
                outcomes=_o(
                    "MA-RA-C01",
                    [
                        ("public_status", "govt_recognition", "SUPPORT", "Recognition from government", "राजकीय सम्मान", ["professional_recognition"]),
                        ("property", "house_land_gain", "SUPPORT", "Gain of house, land etc.", "गृह, भूमि आदि का लाभ", ["property_acquisition"]),
                        ("children", "son_happiness", "SUPPORT", "Happiness from son", "पुत्र सुख", []),
                        ("business", "extraordinary_profits", "SUPPORT", "Extraordinary profits in business", "व्यापार में असाधारण लाभ", ["financial_gain", "career_growth"]),
                        ("spiritual_growth", "holy_river_bath", "SUPPORT", "Bathing in holy rivers like Ganges", "गंगा आदि पवित्र नदियों में स्नान", []),
                        ("general", "foreign_journeys", "SUPPORT", "Foreign journeys", "विदेश यात्रा", []),
                    ],
                ),
                source_notes="Rahu in Moolatrikona (Gemini), exaltation (Taurus), Kendra, 11th, 5th or 9th and associated with benefics.",
                ambiguities=[
                    "Per BPHS Ch. 47 v. 34-39, Rahu is exalted in Taurus (2) and Moolatrikona in Gemini (3); some lineages reverse/alter Rahu's exaltation.",
                    "Ambiguous whether 'associated with benefics' applies to all listed placements or only house placements.",
                ],
            ),
            _clause(
                clause_id="MA-RA-C02",
                parent_passage=p,
                chapter=54,
                verse_start=11,
                verse_end=12,
                md="MA",
                ad="RA",
                conditions={
                    "any": [
                        _leaf("MA-RA-C02-L1", "RA", "HOUSE", "IN", [8, 12]),
                        _leaf("MA-RA-C02-L2", "RA", "CONJUNCTION", "IN", _malefics_except("RA")),
                        _leaf("MA-RA-C02-L3", "RA", "ASPECTED_BY_MALEFIC", "IS", True),
                    ]
                },
                outcomes=_o(
                    "MA-RA-C02",
                    [
                        ("health", "snake_danger", "CAUTION", "Danger from snakes", "सर्प भय", []),
                        ("health", "wounds", "CAUTION", "Wounds", "घाव या चोट", []),
                        ("property", "cattle_loss", "CAUTION", "Destruction of cattle", "पशुधन हानि", []),
                        ("health", "animal_danger", "CAUTION", "Danger from animals", "पशुओं से भय", []),
                        ("health", "bile_wind_disease", "CAUTION", "Diseases due to imbalance of bile and wind (pitta-vata)", "पित्त एवं वायु असन्तुलन से रोग", []),
                        ("legal_disputes", "imprisonment", "CAUTION", "Imprisonment / confinement risk", "बन्धन या कारावास की आशंका", []),
                    ],
                ),
                source_notes="Rahu in 8th or 12th, or aspected by or associated with malefics.",
                ambiguities=["ASPECTED_BY_MALEFIC checks SU/MA/SA aspects only."],
            ),
            _clause(
                clause_id="MA-RA-C03",
                parent_passage=p,
                chapter=54,
                verse_start=12,
                verse_end=13,
                md="MA",
                ad="RA",
                conditions=_leaf("MA-RA-C03-L1", "RA", "HOUSE", "IS", 2),
                outcomes=_o(
                    "MA-RA-C03",
                    [("finance", "wealth_loss", "CAUTION", "Loss of wealth", "धन हानि", ["financial_pressure"])],
                ),
                source_notes="Rahu placed in 2nd house from Lagna.",
            ),
            _clause(
                clause_id="MA-RA-C04",
                parent_passage=p,
                chapter=54,
                verse_start=13,
                verse_end=14,
                md="MA",
                ad="RA",
                conditions=_leaf("MA-RA-C04-L1", "RA", "HOUSE", "IS", 7),
                outcomes=_o(
                    "MA-RA-C04",
                    [("health", "premature_death_danger", "CAUTION", "Great danger of premature death", "अकाल मृत्यु का महान भय", [])],
                ),
                source_notes="Rahu placed in 7th house from Lagna.",
                remedy={
                    "en": "Naga Puja, offering food to Brahmins, and Mrityunjaya Japa for prolongation of longevity.",
                    "hi": "दीर्घायु हेतु नाग पूजा, ब्राह्मण भोजन एवं मृत्युंजय जप।",
                },
            ),
        ],
    )

    # ------------------------------------------------------------------
    # 4. Mars - Jupiter AD — BPHS Ch. 54 v. 15-22
    # ------------------------------------------------------------------
    p = "BPHS-054-MA-JU"
    files["mars_jupiter.json"] = _file(
        "MA_JU",
        p,
        54,
        15,
        22,
        [
            _clause(
                clause_id="MA-JU-C01",
                parent_passage=p,
                chapter=54,
                verse_start=15,
                verse_end=16,
                md="MA",
                ad="JU",
                conditions={
                    "any": [
                        _leaf("MA-JU-C01-L1", "JU", "HOUSE", "IN", [9, 5, 1, 4, 7, 10, 11, 2]),
                        _leaf("MA-JU-C01-L2", "JU", "NAVAMSHA_SIGN", "IN", [4, 9, 12]),
                    ]
                },
                outcomes=_o(
                    "MA-JU-C01",
                    [
                        ("public_status", "reputation_renown", "SUPPORT", "Good reputation and renown", "सुयश एवं प्रसिद्धि", ["professional_recognition"]),
                        ("public_status", "govt_honours", "SUPPORT", "Honors by government", "राजकीय सम्मान", ["professional_recognition"]),
                        ("finance", "wealth_grains", "SUPPORT", "Increase in wealth and grains", "धन-धान्य वृद्धि", ["financial_gain"]),
                        ("family", "domestic_happiness", "SUPPORT", "Happiness at home", "गृह सुख", []),
                        ("property", "property_gain", "SUPPORT", "Gain of property", "सम्पत्ति लाभ", ["property_acquisition"]),
                        ("marriage", "spouse_children_happiness", "SUPPORT", "Happiness from wife and children", "पत्नी और सन्तान सुख", []),
                    ],
                ),
                source_notes="Jupiter in 9th, 5th, Kendra, 11th or 2nd from Lagna, or in exalted/own Navamsha (Cancer/Sagittarius/Pisces).",
            ),
            _clause(
                clause_id="MA-JU-C02",
                parent_passage=p,
                chapter=54,
                verse_start=17,
                verse_end=19,
                md="MA",
                ad="JU",
                conditions={
                    "any": [
                        _leaf("MA-JU-C02-L1", "JU", "HOUSE", "IN", [1, 4, 7, 10, 5, 9, 11], ref="MA"),
                        _leaf("MA-JU-C02-L2", "JU", "CONJUNCT_HOUSE_LORD", "IS", True, house=9),
                        _leaf("MA-JU-C02-L3", "JU", "CONJUNCT_HOUSE_LORD", "IS", True, house=10),
                        _leaf("MA-JU-C02-L4", "JU", "CONJUNCT_HOUSE_LORD", "IS", True, house=4),
                        _leaf("MA-JU-C02-L5", "JU", "CONJUNCT_HOUSE_LORD", "IS", True, house=1),
                        _leaf("MA-JU-C02-L6", "JU", "NAVAMSHA_SIGN", "IN", BENEFIC_NAVAMSHAS),
                    ]
                },
                outcomes=_o(
                    "MA-JU-C02",
                    [
                        ("property", "house_land_gain", "SUPPORT", "Acquisition of a house and land", "गृह एवं भूमि लाभ", ["property_acquisition"]),
                        ("health", "wellbeing", "SUPPORT", "Well-being and sound health", "कल्याण एवं उत्तम स्वास्थ्य", []),
                        ("property", "property_gain", "SUPPORT", "Gain of property", "सम्पत्ति लाभ", ["property_acquisition"]),
                        ("public_status", "reputation", "SUPPORT", "Good reputation and reverence from government", "सुयश एवं राजकीय आदर", ["professional_recognition"]),
                        ("property", "cattle_gain", "SUPPORT", "Gains of cattle", "पशुधन लाभ", []),
                        ("business", "business_success", "SUPPORT", "Success in business", "व्यापार में सफलता", ["career_growth"]),
                        ("marriage", "spouse_children_happiness", "SUPPORT", "Happiness to wife and children", "पत्नी और सन्तान को सुख", []),
                        ("finance", "wealth_gain", "SUPPORT", "Gain of wealth", "धन लाभ", ["financial_gain"]),
                    ],
                ),
                source_notes="Jupiter in Kendra, Trikona or 11th from Mars, or associated with 9th/10th/4th/Lagna lord, or in a benefic Navamsha.",
                ambiguities=["Text ends with 'benefic Navamsha etc.'; exact additional varga criteria are unspecified."],
            ),
            _clause(
                clause_id="MA-JU-C03",
                parent_passage=p,
                chapter=54,
                verse_start=20,
                verse_end=21,
                md="MA",
                ad="JU",
                conditions={
                    "any": [
                        _leaf("MA-JU-C03-L1", "JU", "HOUSE", "IN", [6, 8, 12]),
                        _leaf("MA-JU-C03-L2", "JU", "DIGNITY", "IS", "DEBILITATED"),
                        _leaf("MA-JU-C03-L3", "JU", "CONJUNCTION", "IN", _malefics_except("JU")),
                        _leaf("MA-JU-C03-L4", "JU", "ASPECTED_BY_MALEFIC", "IS", True),
                        _leaf("MA-JU-C03-L5", "JU", "STRENGTH", "IS", "WEAK"),
                    ]
                },
                outcomes=_o(
                    "MA-JU-C03",
                    [
                        ("property", "theft_danger", "CAUTION", "Danger from thieves", "चोर भय", []),
                        ("health", "snake_danger", "CAUTION", "Danger from snakes", "सर्प भय", []),
                        ("legal_disputes", "royal_wrath", "CAUTION", "Wrath of the king/authorities", "राज कोप", []),
                        ("health", "bilious_disease", "CAUTION", "Bilious diseases", "पित्त रोग", []),
                        ("general", "goblin_oppression", "CAUTION", "Oppression by goblins (preta)", "प्रेत बाधा", []),
                        ("career", "loss_of_servants", "CAUTION", "Loss of servants", "सेवक हानि", []),
                        ("family", "loss_of_coborns", "CAUTION", "Loss of co-borns", "सहोदर हानि", []),
                    ],
                ),
                source_notes="Jupiter in 6th, 8th or 12th, debilitated, associated with or aspected by malefics, or weak.",
                ambiguities=["ASPECTED_BY_MALEFIC checks SU/MA/SA aspects only."],
            ),
            _clause(
                clause_id="MA-JU-C04",
                parent_passage=p,
                chapter=54,
                verse_start=21,
                verse_end=22,
                md="MA",
                ad="JU",
                conditions=_leaf("MA-JU-C04-L1", "JU", "OWNS_HOUSE", "IN", [2]),
                outcomes=_o(
                    "MA-JU-C04",
                    [
                        ("health", "fever", "CAUTION", "Suffering from fever", "ज्वर कष्ट", []),
                        ("health", "premature_death_danger", "CAUTION", "Danger of premature death", "अकाल मृत्यु का भय", []),
                    ],
                ),
                source_notes="Jupiter as Lord of 2nd house.",
                remedy={
                    "en": "Recitation of Shiva Sahasranama to combat the evil effects.",
                    "hi": "अशुभ फलों के शमन हेतु शिव सहस्रनाम का पाठ।",
                },
            ),
        ],
    )

    # ------------------------------------------------------------------
    # 5. Mars - Saturn AD — BPHS Ch. 54 v. 23-35
    # ------------------------------------------------------------------
    p = "BPHS-054-MA-SA"
    files["mars_saturn.json"] = _file(
        "MA_SA",
        p,
        54,
        23,
        35,
        [
            _clause(
                clause_id="MA-SA-C01",
                parent_passage=p,
                chapter=54,
                verse_start=23,
                verse_end=25,
                md="MA",
                ad="SA",
                conditions={
                    "any": [
                        _leaf("MA-SA-C01-L1", "SA", "HOUSE", "IN", [1, 4, 7, 10, 5, 9]),
                        _leaf("MA-SA-C01-L2", "SA", "DIGNITY", "IS", "MOOLATRIKONA"),
                        _leaf("MA-SA-C01-L3", "SA", "NAVAMSHA_SIGN", "IN", [7, 10, 11]),
                        _leaf("MA-SA-C01-L4", "SA", "CONJUNCT_HOUSE_LORD", "IS", True, house=1),
                        _leaf("MA-SA-C01-L5", "SA", "CONJUNCTION", "IN", BENEFICS),
                    ]
                },
                outcomes=_o(
                    "MA-SA-C01",
                    [
                        ("public_status", "royal_recognition", "SUPPORT", "Recognition from the king", "राजकीय सम्मान", ["professional_recognition"]),
                        ("public_status", "reputation", "SUPPORT", "Increase in reputation", "यश वृद्धि", ["professional_recognition"]),
                        ("finance", "wealth_grains", "SUPPORT", "Gain of wealth and grains", "धन-धान्य लाभ", ["financial_gain"]),
                        ("children", "children_grandchildren", "SUPPORT", "Happiness from children and grandchildren", "पुत्र-पौत्र सुख", []),
                        ("property", "cows_increase", "SUPPORT", "Increase in the number of cows etc.", "गो-धन वृद्धि", []),
                    ],
                ),
                timing_notes="Results will generally fructify on Saturdays in the month of Saturn.",
                source_notes="Saturn in Kendra, Trikona, Moolatrikona, exalted or own Navamsha (Libra/Capricorn/Aquarius), or associated with Lagna lord or benefics.",
            ),
            _clause(
                clause_id="MA-SA-C02",
                parent_passage=p,
                chapter=54,
                verse_start=26,
                verse_end=26,
                md="MA",
                ad="SA",
                conditions={
                    "any": [
                        _leaf("MA-SA-C02-L1", "SA", "DIGNITY", "IN", ["DEBILITATED", "ENEMY"]),
                        _leaf("MA-SA-C02-L2", "SA", "HOUSE", "IN", [8, 12]),
                    ]
                },
                outcomes=_o(
                    "MA-SA-C02",
                    [
                        ("legal_disputes", "foreign_dignitary_danger", "CAUTION", "Danger from Yavana kings (foreign dignitaries)", "यवन राज या विदेशी अधिकारियों से भय", []),
                        ("finance", "wealth_loss", "CAUTION", "Loss of wealth", "धन हानि", ["financial_pressure"]),
                        ("legal_disputes", "imprisonment", "CAUTION", "Imprisonment", "कारावास / बन्धन", []),
                        ("health", "disease_affliction", "CAUTION", "Possibility of affliction with diseases", "रोग पीड़ा की आशंका", []),
                        ("business", "agricultural_loss", "CAUTION", "Loss in agricultural production", "कृषि उत्पादन में हानि", []),
                    ],
                ),
                source_notes="Saturn in debilitation or enemy Rashi, or in 8th or 12th house.",
            ),
            _clause(
                clause_id="MA-SA-C03",
                parent_passage=p,
                chapter=54,
                verse_start=27,
                verse_end=29,
                md="MA",
                ad="SA",
                conditions={
                    "all": [
                        _leaf("MA-SA-C03-L1", "SA", "OWNS_HOUSE", "IN", [2, 7]),
                        _leaf("MA-SA-C03-L2", "SA", "CONJUNCTION", "IN", _malefics_except("SA")),
                    ]
                },
                outcomes=_o(
                    "MA-SA-C03",
                    [
                        ("health", "great_danger", "CAUTION", "Great danger and fear of death / loss of life", "महान भय एवं प्राण संकट", []),
                        ("legal_disputes", "royal_wrath_penalty", "CAUTION", "Wrath and punishment by the king", "राज कोप एवं राज दण्ड", []),
                        ("health", "mental_agony", "CAUTION", "Mental agony", "मानसिक पीड़ा", []),
                        ("property", "thieves_fire_danger", "CAUTION", "Danger from thieves and fire", "चोर और अग्नि से भय", []),
                        ("family", "loss_of_coborns", "CAUTION", "Loss of co-borns", "सहोदर हानि", []),
                        ("family", "family_dissensions", "CAUTION", "Dissensions amongst members of the family", "पारिवारिक कलह", []),
                        ("property", "cattle_loss", "CAUTION", "Loss of cattle", "पशुधन हानि", []),
                        ("marriage", "spouse_children_distress", "CAUTION", "Distress to wife and children", "पत्नी और सन्तान को कष्ट", []),
                        ("legal_disputes", "imprisonment", "CAUTION", "Imprisonment", "बन्धन / कारावास", []),
                    ],
                ),
                source_notes="Saturn as 2nd or 7th lord and associated with malefics.",
            ),
            _clause(
                clause_id="MA-SA-C04",
                parent_passage=p,
                chapter=54,
                verse_start=30,
                verse_end=32,
                md="MA",
                ad="SA",
                conditions=_leaf("MA-SA-C04-L1", "SA", "HOUSE", "IN", [1, 4, 7, 10, 11, 5], ref="MA"),
                outcomes=_o(
                    "MA-SA-C04",
                    [
                        ("general", "foreign_journeys", "CAUTION", "Journeys to foreign lands", "विदेश यात्रा", []),
                        ("public_status", "reputation_loss", "CAUTION", "Loss of reputation", "अपयश / प्रतिष्ठा हानि", []),
                        ("relationships", "violent_actions", "CAUTION", "Violent actions", "हिंसक कर्म", []),
                        ("property", "land_sale_loss", "CAUTION", "Loss from sale of agricultural lands", "कृषि भूमि बिक्री से हानि", []),
                        ("career", "loss_of_position", "CAUTION", "Loss of position", "पद हानि", ["career_setbacks"]),
                        ("health", "agony", "CAUTION", "Agony", "पीड़ा", []),
                        ("general", "defeat_in_battle", "CAUTION", "Defeat in battle", "युद्ध में पराजय", []),
                        ("health", "urinary_troubles", "CAUTION", "Urinary troubles", "मूत्र विकार", []),
                    ],
                ),
                source_notes="Saturn in a Kendra, 11th, or 5th from Mars (Dasha Lord).",
                ambiguities=[
                    "Santhanam text assigns unfavourable outcomes to Kendra/11th/5th from Mars; preserved verbatim pending SME cross-check with other editions.",
                ],
            ),
            _clause(
                clause_id="MA-SA-C05",
                parent_passage=p,
                chapter=54,
                verse_start=33,
                verse_end=35,
                md="MA",
                ad="SA",
                conditions={
                    "all": [
                        _leaf("MA-SA-C05-L1", "SA", "HOUSE", "IN", [8, 12], ref="MA"),
                        _leaf("MA-SA-C05-L2", "SA", "CONJUNCTION", "IN", _malefics_except("SA")),
                    ]
                },
                outcomes=_o(
                    "MA-SA-C05",
                    [
                        ("health", "death_risk", "CAUTION", "Risk of death", "मृत्यु भय", []),
                        ("legal_disputes", "king_thieves_danger", "CAUTION", "Danger from the king and thieves", "राज और चोर भय", []),
                        ("health", "rheumatism_pains", "CAUTION", "Rheumatism and bodily pains", "वात रोग एवं शारीरिक पीड़ा", []),
                        ("relationships", "enemy_family_danger", "CAUTION", "Danger from enemies and members of the family", "शत्रु और परिजनों से भय", []),
                    ],
                ),
                source_notes="Saturn in 8th or 12th from Mars and associated with malefics.",
                remedy={
                    "en": "Perform Mrityunjaya Japa in the prescribed manner for relief by the beneficence of Lord Shiva.",
                    "hi": "भगवान शिव की कृपा से शान्ति हेतु विधिपूर्वक मृत्युंजय जप।",
                },
            ),
        ],
    )

    # ------------------------------------------------------------------
    # 6. Mars - Mercury AD — BPHS Ch. 54 v. 36-47
    # ------------------------------------------------------------------
    p = "BPHS-054-MA-ME"
    files["mars_mercury.json"] = _file(
        "MA_ME",
        p,
        54,
        36,
        47,
        [
            _clause(
                clause_id="MA-ME-C01",
                parent_passage=p,
                chapter=54,
                verse_start=36,
                verse_end=37,
                md="MA",
                ad="ME",
                conditions=_leaf("MA-ME-C01-L1", "ME", "HOUSE", "IN", [1, 4, 7, 10, 5, 9]),
                outcomes=_o(
                    "MA-ME-C01",
                    [
                        ("spiritual_growth", "pious_association", "SUPPORT", "Association with pious and holy persons", "सत्संग एवं पुण्यात्माओं से मेल", []),
                        ("spiritual_growth", "japa_charities_rites", "SUPPORT", "Performance of Ajapa Japa, charities and religious rites", "जप, दान एवं धार्मिक अनुष्ठान", []),
                        ("public_status", "reputation", "SUPPORT", "Gain of reputation", "यश प्राप्ति", ["professional_recognition"]),
                        ("general", "diplomacy_and_sweets", "SUPPORT", "Inclination towards diplomacy and availability of sweetish preparations", "कूटनीति में रुचि एवं मिष्ठान्न लाभ", []),
                        ("property", "conveyances_clothes_cattle", "SUPPORT", "Acquisition of conveyances, clothes and cattle", "वाहन, वस्त्र एवं पशुधन लाभ", ["vehicle_acquisition"]),
                        ("career", "royal_authority", "SUPPORT", "Conferment of authority in the king's retinue", "राज सेवा में अधिकार प्राप्ति", ["career_growth"]),
                        ("business", "agricultural_success", "SUPPORT", "Success in agricultural projects", "कृषि कार्यों में सफलता", []),
                    ],
                ),
                source_notes="Mercury in a Kendra or Trikona from Lagna.",
            ),
            _clause(
                clause_id="MA-ME-C02",
                parent_passage=p,
                chapter=54,
                verse_start=38,
                verse_end=39,
                md="MA",
                ad="ME",
                conditions={
                    "any": [
                        _leaf("MA-ME-C02-L1", "ME", "DIGNITY", "IS", "DEBILITATED"),
                        _leaf("MA-ME-C02-L2", "ME", "COMBUST", "IS", True),
                        _leaf("MA-ME-C02-L3", "ME", "HOUSE", "IN", [6, 8, 12]),
                    ]
                },
                outcomes=_o(
                    "MA-ME-C02",
                    [
                        ("health", "heart_disease", "CAUTION", "Diseases of heart", "हृदय रोग", []),
                        ("legal_disputes", "imprisonment", "CAUTION", "Imprisonment", "कारावास / बन्धन", []),
                        ("family", "loss_of_kinsmen", "CAUTION", "Loss of kinsmen", "बन्धु हानि", []),
                        ("marriage", "spouse_children_distress", "CAUTION", "Distress to wife and children", "पत्नी और सन्तान को कष्ट", []),
                        ("finance", "wealth_cattle_loss", "CAUTION", "Destruction of wealth and cattle", "धन और पशुधन की हानि", ["financial_pressure"]),
                    ],
                ),
                source_notes="Mercury debilitated, combust, or in 6th, 8th or 12th from Lagna.",
            ),
            _clause(
                clause_id="MA-ME-C03",
                parent_passage=p,
                chapter=54,
                verse_start=40,
                verse_end=40,
                md="MA",
                ad="ME",
                conditions=_leaf("MA-ME-C03-L1", "ME", "CONJUNCTION", "IN", ["MA"]),
                outcomes=_o(
                    "MA-ME-C03",
                    [
                        ("general", "foreign_journeys", "CAUTION", "Journeys to foreign lands", "विदेश यात्रा", []),
                        ("relationships", "enemy_increase", "CAUTION", "Increase in the number of enemies", "शत्रु वृद्धि", []),
                        ("health", "ailments", "CAUTION", "Affliction with many kinds of ailments", "अनेक रोगों से पीड़ा", []),
                        ("legal_disputes", "royal_antagonism", "CAUTION", "Antagonism with the king", "राज विरोध", []),
                        ("family", "kin_quarrels", "CAUTION", "Quarrels with kinsmen", "बन्धुओं से कलह", []),
                    ],
                ),
                source_notes="Mercury associated with Mars (Dasha Lord).",
            ),
            _clause(
                clause_id="MA-ME-C04",
                parent_passage=p,
                chapter=54,
                verse_start=41,
                verse_end=43,
                md="MA",
                ad="ME",
                conditions={
                    "any": [
                        _leaf("MA-ME-C04-L1", "ME", "HOUSE", "IN", [1, 4, 7, 10, 5, 9], ref="MA"),
                        _leaf("MA-ME-C04-L2", "ME", "DIGNITY", "IS", "EXALTED"),
                    ]
                },
                outcomes=_o(
                    "MA-ME-C04",
                    [
                        ("general", "ambitions_fulfilled", "SUPPORT", "Fulfillment of all ambitions", "सभी इच्छाओं की पूर्ति", []),
                        ("finance", "wealth_grains", "SUPPORT", "Gain of wealth and grains", "धन-धान्य लाभ", ["financial_gain"]),
                        ("public_status", "royal_recognition", "SUPPORT", "Recognition by the king", "राजकीय सम्मान", ["professional_recognition"]),
                        ("career", "kingdom_army_chief", "SUPPORT", "Acquisition of a kingdom and position of Commander of an Army", "राज्य एवं सेनापति पद प्राप्ति", ["career_growth", "professional_recognition"]),
                        ("property", "clothes_ornaments", "SUPPORT", "Gain of clothes and ornaments", "वस्त्र एवं आभूषण लाभ", []),
                        ("general", "music_shastras", "SUPPORT", "Attachment to musical instruments and discussions on Shastras and Puranas", "संगीत वाद्य एवं शास्त्र-पुराण चर्चा", []),
                        ("family", "spouse_children_riches", "SUPPORT", "Gain of riches to wife and children", "पत्नी और सन्तान को धन लाभ", []),
                        ("finance", "lakshmi_grace", "SUPPORT", "Beneficence of Goddess Lakshmi", "लक्ष्मी कृपा", ["financial_gain"]),
                    ],
                ),
                source_notes="Mercury in Kendra or Trikona from Mars, or in exaltation Rashi (Virgo).",
            ),
            _clause(
                clause_id="MA-ME-C05",
                parent_passage=p,
                chapter=54,
                verse_start=44,
                verse_end=45,
                md="MA",
                ad="ME",
                conditions={
                    "any": [
                        _leaf("MA-ME-C05-L1", "ME", "HOUSE", "IN", [6, 8, 12], ref="MA"),
                        _leaf("MA-ME-C05-L2", "ME", "CONJUNCTION", "IN", _malefics_except("ME")),
                    ]
                },
                outcomes=_o(
                    "MA-ME-C05",
                    [
                        ("public_status", "defamation", "CAUTION", "Defamation", "अपयश", []),
                        ("spiritual_growth", "sinful_thinking_harsh_speech", "CAUTION", "Sinful thinking and harsh speech", "पाप बुद्धि एवं कठोर वाणी", []),
                        ("legal_disputes", "thieves_fire_king", "CAUTION", "Danger from thieves, fire and the king", "चोर, अग्नि और राज भय", []),
                        ("relationships", "pointless_quarrels", "CAUTION", "Quarrels without reason", "अकारण कलह", ["relationship_difficulties"]),
                        ("general", "travel_robber_fear", "CAUTION", "Fear of attacks by thieves and dacoits during travels", "यात्रा में चोर-डाकुओं का भय", []),
                    ],
                ),
                source_notes="Mercury in 6th, 8th or 12th from Mars, or associated with malefics.",
            ),
            _clause(
                clause_id="MA-ME-C06",
                parent_passage=p,
                chapter=54,
                verse_start=46,
                verse_end=47,
                md="MA",
                ad="ME",
                conditions=_leaf("MA-ME-C06-L1", "ME", "OWNS_HOUSE", "IN", [2, 7]),
                outcomes=_o(
                    "MA-ME-C06",
                    [("health", "critical_illness", "CAUTION", "Possibility of critical illness", "गम्भीर रोग की आशंका", [])],
                ),
                source_notes="Mercury as 2nd or 7th lord.",
                remedy={
                    "en": "Recitation of Vishnu Sahasranama and giving a horse in charity.",
                    "hi": "विष्णु सहस्रनाम का पाठ एवं अश्व दान।",
                },
            ),
        ],
    )

    # ------------------------------------------------------------------
    # 7. Mars - Ketu AD — BPHS Ch. 54 v. 48-54
    # ------------------------------------------------------------------
    p = "BPHS-054-MA-KE"
    files["mars_ketu.json"] = _file(
        "MA_KE",
        p,
        54,
        48,
        54,
        [
            _clause(
                clause_id="MA-KE-C01",
                parent_passage=p,
                chapter=54,
                verse_start=48,
                verse_end=49,
                md="MA",
                ad="KE",
                conditions={
                    "any": [
                        _leaf("MA-KE-C01-L1", "KE", "HOUSE", "IN", [1, 4, 7, 10, 5, 9, 3, 11]),
                        _leaf("MA-KE-C01-L2", "KE", "BENEFIC_INFLUENCE", "IS", True),
                    ]
                },
                outcomes=_o(
                    "MA-KE-C01",
                    [
                        ("public_status", "royal_beneficence", "SUPPORT", "Beneficence of the king", "राज कृपा", ["professional_recognition"]),
                        ("finance", "wealth_gain", "SUPPORT", "Gain of wealth", "धन लाभ", ["financial_gain"]),
                        ("property", "land_gain", "SUPPORT", "Little gains of land at commencement and substantial later", "आरम्भ में थोड़ा और बाद में अधिक भूमि लाभ", ["property_acquisition"]),
                        ("children", "birth_of_son", "SUPPORT", "Birth of a son", "पुत्र प्राप्ति", []),
                        ("career", "govt_authority", "SUPPORT", "Conferment of authority by government", "राजकीय अधिकार प्राप्ति", ["career_growth"]),
                        ("property", "cattle_gain", "SUPPORT", "Gain of cattle", "पशुधन लाभ", []),
                    ],
                ),
                timing_notes="Little gains of land at the commencement of the Antardasha and substantial later.",
                source_notes="Ketu in Kendra, Trikona, 3rd or 11th, or associated with or aspected by benefics.",
            ),
            _clause(
                clause_id="MA-KE-C02",
                parent_passage=p,
                chapter=54,
                verse_start=50,
                verse_end=51,
                md="MA",
                ad="KE",
                conditions=_leaf("MA-KE-C02-L1", "KE", "CONJUNCT_WITH_FUNCTIONAL_YOGAKARAKA", "IS", True),
                outcomes=_o(
                    "MA-KE-C02",
                    [
                        ("children", "birth_of_son", "SUPPORT", "Birth of a son", "पुत्र प्राप्ति", []),
                        ("public_status", "reputation", "SUPPORT", "Increase in reputation", "यश वृद्धि", ["professional_recognition"]),
                        ("finance", "lakshmi_and_staff_wealth", "SUPPORT", "Beneficence of Goddess Lakshmi and wealth from employees", "लक्ष्मी कृपा एवं सेवकों से धन लाभ", ["financial_gain"]),
                        ("career", "army_commander", "SUPPORT", "Position of Commander of an Army and friendship with the king", "सेनापति पद एवं राज मित्रता", ["career_growth", "professional_recognition"]),
                        ("spiritual_growth", "oblations", "SUPPORT", "Performance of oblations", "हवन / यज्ञ अनुष्ठान", []),
                        ("property", "clothes_ornaments", "SUPPORT", "Gains of clothes and ornaments", "वस्त्र एवं आभूषण लाभ", []),
                    ],
                ),
                source_notes="Ketu assumes the role of a Yoga Karak if conjunct with a Yoga Karak planet (lord of a Kendra and a Trikona) and endowed with strength.",
                ambiguities=[
                    "Ketu has no canonical Shadbala threshold in BPHS / this engine, so 'endowed with strength' is not quantitatively executable for Ketu; only Yogakaraka conjunction is checked.",
                ],
            ),
            _clause(
                clause_id="MA-KE-C03",
                parent_passage=p,
                chapter=54,
                verse_start=52,
                verse_end=53,
                md="MA",
                ad="KE",
                conditions=_leaf("MA-KE-C03-L1", "KE", "HOUSE", "IN", [6, 8, 12], ref="MA"),
                outcomes=_o(
                    "MA-KE-C03",
                    [
                        ("relationships", "quarrels", "CAUTION", "Quarrels", "कलह", ["relationship_difficulties"]),
                        ("health", "tooth_trouble", "CAUTION", "Tooth trouble", "दन्त पीड़ा", []),
                        ("legal_disputes", "thieves_tigers", "CAUTION", "Distress from thieves and tigers", "चोर और व्याघ्र से कष्ट", []),
                        ("health", "fever_dysentery_leprosy", "CAUTION", "Fever, dysentery and leprosy/skin disease", "ज्वर, अतिसार एवं कुष्ठ रोग", []),
                        ("marriage", "spouse_children_distress", "CAUTION", "Distress to wife and children", "पत्नी और सन्तान को कष्ट", []),
                    ],
                ),
                source_notes="Ketu in 6th, 8th or 12th from Mars (Dasha Lord).",
            ),
            _clause(
                clause_id="MA-KE-C04",
                parent_passage=p,
                chapter=54,
                verse_start=53,
                verse_end=54,
                md="MA",
                ad="KE",
                conditions=_leaf("MA-KE-C04-L1", "KE", "HOUSE", "IN", [2, 7]),
                outcomes=_o(
                    "MA-KE-C04",
                    [
                        ("health", "diseases", "CAUTION", "Diseases", "रोग पीड़ा", []),
                        ("public_status", "disgrace", "CAUTION", "Disgrace", "अपमान / अपयश", []),
                        ("health", "agony", "CAUTION", "Agony", "पीड़ा", []),
                        ("finance", "wealth_loss", "CAUTION", "Loss of wealth", "धन हानि", ["financial_pressure"]),
                    ],
                ),
                source_notes="Ketu in 2nd or 7th house from Lagna.",
            ),
        ],
    )

    # ------------------------------------------------------------------
    # 8. Mars - Venus AD — BPHS Ch. 54 v. 55-63
    # ------------------------------------------------------------------
    p = "BPHS-054-MA-VE"
    files["mars_venus.json"] = _file(
        "MA_VE",
        p,
        54,
        55,
        63,
        [
            _clause(
                clause_id="MA-VE-C01",
                parent_passage=p,
                chapter=54,
                verse_start=55,
                verse_end=55,
                md="MA",
                ad="VE",
                conditions={
                    "any": [
                        _leaf("MA-VE-C01-L1", "VE", "HOUSE", "IN", [1, 4, 7, 10]),
                        _leaf("MA-VE-C01-L2", "VE", "DIGNITY", "IN", ["EXALTED", "OWN"]),
                        _leaf("MA-VE-C01-L3", "VE", "OWNS_HOUSE", "IN", [1, 5, 9]),
                    ]
                },
                outcomes=_o(
                    "MA-VE-C01",
                    [
                        ("career", "kingdom_gain", "SUPPORT", "Acquisition of a kingdom", "राज्य प्राप्ति", ["career_growth"]),
                        ("general", "luxury_comforts", "SUPPORT", "Great enjoyment and comfort of luxuries", "महान भोग एवं विलास सुख", []),
                        ("property", "elephants_horses_clothes", "SUPPORT", "Gain of elephants, horses, clothes etc.", "हाथी, घोड़े एवं वस्त्र लाभ", ["vehicle_acquisition"]),
                    ],
                ),
                source_notes="Venus in Kendra to Lagna, exalted or own Rashi, or lord of 1st, 5th or 9th.",
            ),
            _clause(
                clause_id="MA-VE-C02",
                parent_passage=p,
                chapter=54,
                verse_start=56,
                verse_end=56,
                md="MA",
                ad="VE",
                conditions=_leaf("MA-VE-C02-L1", "VE", "CONJUNCT_HOUSE_LORD", "IS", True, house=1),
                outcomes=_o(
                    "MA-VE-C02",
                    [
                        ("marriage", "spouse_children_happiness", "SUPPORT", "Happiness to wife and children", "पत्नी और सन्तान को सुख", []),
                        ("public_status", "opulence_glory", "SUPPORT", "Opulence and glory", "ऐश्वर्य एवं गौरव", []),
                        ("general", "increased_fortune", "SUPPORT", "Increased good fortune", "भाग्योदय", []),
                    ],
                ),
                source_notes="Venus related to Lagna's Lord.",
                ambiguities=["'Related to' is operationalized as conjunction; broader Parashari sambandha also includes mutual aspect and sign exchange."],
            ),
            _clause(
                clause_id="MA-VE-C03",
                parent_passage=p,
                chapter=54,
                verse_start=57,
                verse_end=59,
                md="MA",
                ad="VE",
                conditions=_leaf("MA-VE-C03-L1", "VE", "HOUSE", "IN", [5, 9, 11, 2], ref="MA"),
                outcomes=_o(
                    "MA-VE-C03",
                    [
                        ("property", "property_house_land_villages", "SUPPORT", "Gain of property, house, land and villages by sovereign's beneficence", "राजकृपा से सम्पत्ति, गृह, भूमि एवं ग्राम लाभ", ["property_acquisition"]),
                        ("children", "son_birth_celebrations", "SUPPORT", "Celebrations on the birth of a son", "पुत्र जन्म उत्सव", []),
                        ("finance", "employer_wealth", "SUPPORT", "Gain of wealth from employer", "नियोक्ता / स्वामी से धन लाभ", ["financial_gain"]),
                        ("general", "arts_holy_bath", "SUPPORT", "Functions of songs and dances and bathing in holy water (last part of Dasha)", "अन्तिम भाग में नृत्य-गीत उत्सव एवं पवित्र स्नान", []),
                    ],
                ),
                timing_notes="In the last part of the Antardasha there will be functions of songs and dances and bathing in holy water.",
                source_notes="Venus in 5th, 9th, 11th or 2nd from Mars (Dasha Lord).",
            ),
            _clause(
                clause_id="MA-VE-C04",
                parent_passage=p,
                chapter=54,
                verse_start=60,
                verse_end=60,
                md="MA",
                ad="VE",
                conditions=_leaf("MA-VE-C04-L1", "VE", "CONJUNCT_HOUSE_LORD", "IS", True, house=10),
                outcomes=_o(
                    "MA-VE-C04",
                    [
                        ("spiritual_growth", "charitable_works", "SUPPORT", "Construction of wells/reservoirs and performance of religious, charitable and pious deeds", "कुआँ-जलाशय निर्माण एवं धर्म-दान कार्य", []),
                    ],
                ),
                source_notes="Venus connected with or related to the Lord of 10th house.",
                ambiguities=["'Connected with or related to' is operationalized as conjunction with the 10th lord."],
            ),
            _clause(
                clause_id="MA-VE-C05",
                parent_passage=p,
                chapter=54,
                verse_start=61,
                verse_end=62,
                md="MA",
                ad="VE",
                conditions={
                    "any": [
                        _leaf("MA-VE-C05-L1", "VE", "HOUSE", "IN", [6, 8, 12], ref="MA"),
                        _leaf("MA-VE-C05-L2", "VE", "CONJUNCTION", "IN", _malefics_except("VE")),
                    ]
                },
                outcomes=_o(
                    "MA-VE-C05",
                    [
                        ("health", "sorrows_physical_distress", "CAUTION", "Sorrows and physical distress", "दुख एवं शारीरिक कष्ट", []),
                        ("finance", "wealth_loss", "CAUTION", "Loss of wealth", "धन हानि", ["financial_pressure"]),
                        ("legal_disputes", "thieves_king_danger", "CAUTION", "Danger from thieves and the king", "चोर और राज भय", []),
                        ("family", "family_dissensions", "CAUTION", "Dissensions in the family", "पारिवारिक कलह", []),
                        ("marriage", "spouse_children_distress", "CAUTION", "Distress to wife and children", "पत्नी और सन्तान को कष्ट", []),
                        ("property", "cattle_loss", "CAUTION", "Destruction of cattle", "पशुधन हानि", []),
                    ],
                ),
                source_notes="Venus in 6th, 8th or 12th from Mars, or associated with malefics.",
            ),
            _clause(
                clause_id="MA-VE-C06",
                parent_passage=p,
                chapter=54,
                verse_start=63,
                verse_end=63,
                md="MA",
                ad="VE",
                conditions=_leaf("MA-VE-C06-L1", "VE", "OWNS_HOUSE", "IN", [2, 7]),
                outcomes=_o(
                    "MA-VE-C06",
                    [("health", "body_pains", "CAUTION", "Pains in the body", "शारीरिक पीड़ा", [])],
                ),
                source_notes="Venus as Lord of 2nd or 7th house.",
                remedy={
                    "en": "Give a cow or female buffalo in charity for regaining good health.",
                    "hi": "उत्तम स्वास्थ्य प्राप्ति हेतु गाय अथवा भैंस का दान।",
                },
            ),
        ],
    )

    # ------------------------------------------------------------------
    # 9. Mars - Sun AD — BPHS Ch. 54 v. 64-69
    # ------------------------------------------------------------------
    p = "BPHS-054-MA-SU"
    files["mars_sun.json"] = _file(
        "MA_SU",
        p,
        54,
        64,
        69,
        [
            _clause(
                clause_id="MA-SU-C01",
                parent_passage=p,
                chapter=54,
                verse_start=64,
                verse_end=66,
                md="MA",
                ad="SU",
                conditions={
                    "any": [
                        _leaf("MA-SU-C01-L1", "SU", "DIGNITY", "IN", ["EXALTED", "OWN"]),
                        {
                            "all": [
                                _leaf("MA-SU-C01-L2", "SU", "HOUSE", "IN", [1, 4, 7, 10, 5, 9, 11]),
                                _leaf("MA-SU-C01-L3", "SU", "CONJUNCT_HOUSE_LORD", "IS", True, house=10),
                                _leaf("MA-SU-C01-L4", "SU", "CONJUNCT_HOUSE_LORD", "IS", True, house=11),
                            ]
                        },
                    ]
                },
                outcomes=_o(
                    "MA-SU-C01",
                    [
                        ("property", "conveyances", "SUPPORT", "Acquisition of conveyances", "वाहन प्राप्ति", ["vehicle_acquisition"]),
                        ("public_status", "reputation_royal_recognition", "SUPPORT", "Gain of reputation, recognition by and audience with the king", "यश प्राप्ति, राजकीय सम्मान एवं राजदर्शन", ["professional_recognition"]),
                        ("children", "birth_of_son", "SUPPORT", "Birth of a son", "पुत्र प्राप्ति", []),
                        ("finance", "wealth_growth", "SUPPORT", "Growth of wealth", "धन वृद्धि", ["financial_gain"]),
                        ("family", "amicable_family", "SUPPORT", "Amicable atmosphere in the family", "पारिवारिक सौहार्द", []),
                        ("health", "sound_health_potency", "SUPPORT", "Sound health and potency", "उत्तम स्वास्थ्य एवं बल", []),
                        ("business", "extraordinary_profits", "SUPPORT", "Extraordinary profits in business", "व्यापार में असाधारण लाभ", ["financial_gain", "career_growth"]),
                    ],
                ),
                source_notes="Sun exalted or own Rashi, or in Kendra, Trikona or 11th along with 10th lord and 11th lord.",
                ambiguities=[
                    "Ambiguous whether 'along with 10th's Lord and with 11th's Lord' qualifies only the 11th house or also Kendra/Trikona, and whether 'and' requires both lords jointly or either.",
                ],
            ),
            _clause(
                clause_id="MA-SU-C02",
                parent_passage=p,
                chapter=54,
                verse_start=67,
                verse_end=67,
                md="MA",
                ad="SU",
                conditions={
                    "any": [
                        _leaf("MA-SU-C02-L1", "SU", "HOUSE", "IN", [6, 8, 12], ref="MA"),
                        _leaf("MA-SU-C02-L2", "SU", "CONJUNCTION", "IN", _malefics_except("SU")),
                    ]
                },
                outcomes=_o(
                    "MA-SU-C02",
                    [
                        ("health", "body_distress_agony", "CAUTION", "Distress to the body and agony", "शारीरिक कष्ट एवं पीड़ा", []),
                        ("business", "venture_failure", "CAUTION", "Failure in ventures", "उद्यम में विफलता", ["career_setbacks"]),
                        ("health", "forehead_fever_dysentery", "CAUTION", "Troubles in the forehead, fever and dysentery", "ललाट विकार, ज्वर एवं अतिसार", []),
                    ],
                ),
                source_notes="Sun in 6th, 8th or 12th from Mars, or associated with malefics.",
            ),
            _clause(
                clause_id="MA-SU-C03",
                parent_passage=p,
                chapter=54,
                verse_start=68,
                verse_end=69,
                md="MA",
                ad="SU",
                conditions=_leaf("MA-SU-C03-L1", "SU", "OWNS_HOUSE", "IN", [2, 7]),
                outcomes=_o(
                    "MA-SU-C03",
                    [
                        ("health", "fever", "CAUTION", "Attacks of fever", "ज्वर का प्रकोप", []),
                        ("health", "snakes_poison", "CAUTION", "Danger from snakes and poison", "सर्प एवं विष से भय", []),
                        ("children", "son_distress", "CAUTION", "Distress to son", "पुत्र को कष्ट", []),
                    ],
                ),
                source_notes="Sun as Lord of 2nd or 7th house.",
                remedy={
                    "en": "Perform worship of the Sun in the prescribed manner to gain good health and wealth.",
                    "hi": "उत्तम स्वास्थ्य एवं धन हेतु विधिपूर्वक सूर्य उपासना।",
                },
            ),
        ],
    )

    # ------------------------------------------------------------------
    # 10. Mars - Moon AD — BPHS Ch. 54 v. 70-76
    # ------------------------------------------------------------------
    p = "BPHS-054-MA-MO"
    files["mars_moon.json"] = _file(
        "MA_MO",
        p,
        54,
        70,
        76,
        [
            _clause(
                clause_id="MA-MO-C01",
                parent_passage=p,
                chapter=54,
                verse_start=70,
                verse_end=73,
                md="MA",
                ad="MO",
                conditions={
                    "any": [
                        _leaf("MA-MO-C01-L1", "MO", "DIGNITY", "IN", ["EXALTED", "OWN"]),
                        {
                            "all": [
                                _leaf("MA-MO-C01-L2", "MO", "HOUSE", "IS", 1),
                                _leaf("MA-MO-C01-L3", "MO", "CONJUNCT_HOUSE_LORD", "IS", True, house=1),
                            ]
                        },
                        {
                            "all": [
                                _leaf("MA-MO-C01-L4", "MO", "HOUSE", "IS", 4),
                                _leaf("MA-MO-C01-L5", "MO", "CONJUNCT_HOUSE_LORD", "IS", True, house=4),
                            ]
                        },
                        {
                            "all": [
                                _leaf("MA-MO-C01-L6", "MO", "HOUSE", "IS", 7),
                                _leaf("MA-MO-C01-L7", "MO", "CONJUNCT_HOUSE_LORD", "IS", True, house=7),
                            ]
                        },
                        {
                            "all": [
                                _leaf("MA-MO-C01-L8", "MO", "HOUSE", "IS", 9),
                                _leaf("MA-MO-C01-L9", "MO", "CONJUNCT_HOUSE_LORD", "IS", True, house=9),
                            ]
                        },
                        {
                            "all": [
                                _leaf("MA-MO-C01-L10", "MO", "HOUSE", "IS", 10),
                                _leaf("MA-MO-C01-L11", "MO", "CONJUNCT_HOUSE_LORD", "IS", True, house=10),
                            ]
                        },
                    ]
                },
                outcomes=_o(
                    "MA-MO-C01",
                    [
                        ("career", "kingdom_expansion", "SUPPORT", "Acquisition of more kingdom", "राज्य विस्तार / प्राप्ति", ["career_growth"]),
                        ("property", "perfumes_clothes", "SUPPORT", "Gain of perfumes and clothes", "सुगन्ध एवं वस्त्र लाभ", []),
                        ("spiritual_growth", "reservoirs_cow_shelters", "SUPPORT", "Construction of reservoirs and shelters for cows", "जलाशय एवं गोशाला निर्माण", []),
                        ("marriage", "auspicious_marriage_functions", "SUPPORT", "Celebrations of auspicious functions like marriage", "विवाह आदि मांगलिक उत्सव", ["marriage_opportunity"]),
                        ("family", "spouse_children_parents", "SUPPORT", "Happiness to wife and children, good relations with parents", "पत्नी-सन्तान सुख एवं माता-पिता से सौहार्द", []),
                        ("property", "sovereign_property_gain", "SUPPORT", "Acquisition of property by the beneficence of the sovereign", "राजकृपा से सम्पत्ति लाभ", ["property_acquisition"]),
                        ("general", "project_success", "SUPPORT", "Success in desired projects", "मनोवांछित कार्यों में सफलता", []),
                    ],
                ),
                timing_notes="Good effects are realized in full if Moon is waxing; waning Moon reduces the impact to some extent.",
                source_notes="Moon in exaltation or own Rashi, or in Kendra/9th/4th/10th/Lagna along with the lords of those houses.",
                ambiguities=[
                    "Text specifies Moon 'in a Kendra, or in 9th, or in 4th, or in 10th, or in Lagna along with the Lords of those Houses'; modeled literally as conjunction with the respective house lord.",
                    "Waxing/waning Moon acts as an intensity modifier per v. 73 rather than a hard binary gate.",
                ],
            ),
            _clause(
                clause_id="MA-MO-C02",
                parent_passage=p,
                chapter=54,
                verse_start=74,
                verse_end=75,
                md="MA",
                ad="MO",
                conditions={
                    "any": [
                        _leaf("MA-MO-C02-L1", "MO", "DIGNITY", "IN", ["DEBILITATED", "ENEMY"]),
                        _leaf("MA-MO-C02-L2", "MO", "HOUSE", "IN", [6, 8, 12]),
                        _leaf("MA-MO-C02-L3", "MO", "HOUSE", "IN", [6, 8, 12], ref="MA"),
                    ]
                },
                outcomes=_o(
                    "MA-MO-C02",
                    [
                        ("health", "death_risk", "CAUTION", "Risk of death", "मृत्यु भय", []),
                        ("marriage", "spouse_children_distress", "CAUTION", "Distress to wife and children", "पत्नी और सन्तान को कष्ट", []),
                        ("property", "land_wealth_cattle_loss", "CAUTION", "Loss of lands, wealth and cattle", "भूमि, धन और पशुधन की हानि", ["financial_pressure"]),
                        ("general", "war_danger", "CAUTION", "Danger of a war", "युद्ध भय", []),
                    ],
                ),
                source_notes="Moon in debilitation or enemy Rashi, or in 6th, 8th or 12th from Lagna or from Mars.",
            ),
            _clause(
                clause_id="MA-MO-C03",
                parent_passage=p,
                chapter=54,
                verse_start=75,
                verse_end=76,
                md="MA",
                ad="MO",
                conditions=_leaf("MA-MO-C03-L1", "MO", "OWNS_HOUSE", "IN", [2, 7]),
                outcomes=_o(
                    "MA-MO-C03",
                    [
                        ("health", "premature_death_danger", "CAUTION", "Possibility of premature death", "अकाल मृत्यु की आशंका", []),
                        ("health", "body_distress_mental_agony", "CAUTION", "Distress to the body and mental agony", "शारीरिक कष्ट एवं मानसिक पीड़ा", []),
                    ],
                ),
                source_notes="Moon as 2nd or 7th lord.",
                remedy={
                    "en": "Recitation of Mantras of Goddess Durga and Goddess Lakshmi.",
                    "hi": "माँ दुर्गा और माँ लक्ष्मी के मन्त्रों का जप।",
                },
            ),
        ],
    )

    return files


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    files = build_all()
    total_clauses = 0
    total_outcomes = 0
    for name, data in files.items():
        (OUT_DIR / name).write_text(
            json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )
        total_clauses += len(data["clauses"])
        total_outcomes += sum(len(c["outcomes"]) for c in data["clauses"])
    print(
        json.dumps(
            {
                "files_written": len(files),
                "total_clauses": total_clauses,
                "total_outcomes": total_outcomes,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
