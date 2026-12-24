"""V8.1 — Build all 10 source-faithful Rahu Mahadasha classical JSON files.

Directly derived from verbatim BPHS PDF text (Santhanam edition):
- Ch. 47 v. 34-43 (Rahu Mahadasha general principles)
- Ch. 55 v. 1-83 (all nine Rahu Antardashas)

Zero generic templates. Every condition tree preserves the exact planets,
reference points (LAGNA / RA), signs, houses, dignities, Navamsha, strength,
conjunction, aspect, and lordship qualifications stated in each verse.
All clauses keep expert_review_status="NOT_REVIEWED" and scoring_eligibility=False.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "src" / "parashar" / "knowledge" / "classical" / "rahu"

SOURCE_BASE = {
    "book": "Brihat Parashara Hora Shastra",
    "edition": "BPHS_SANTHANAM_S3_PDF",
    "url": "https://vedic-astro.s3.amazonaws.com/books/bhrihat_parasara_hora_shastra.pdf",
}


def _leaf(
    cid: str,
    planet: str,
    attr: str,
    op: str,
    value: Any,
    ref: str = "LAGNA",
) -> dict[str, Any]:
    return {
        "condition_id": cid,
        "planet": planet,
        "reference": ref,
        "attribute": attr,
        "operator": op,
        "value": value,
    }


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
    exceptions: list[dict[str, Any]] | None = None,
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
        "exceptions": list(exceptions or []),
        "outcomes": outcomes,
        "source_notes": source_notes,
        "ambiguities": list(ambiguities or []),
        "remedy": remedy,
        "expert_review_status": "NOT_REVIEWED",
        "scoring_eligibility": False,
        "status": "IMPLEMENTED_PENDING_SME",
    }


def build_all() -> dict[str, dict[str, Any]]:
    files: dict[str, dict[str, Any]] = {}

    # ------------------------------------------------------------------
    # 01. Rahu Mahadasha — BPHS Ch. 47 v. 34-43
    # ------------------------------------------------------------------
    files["rahu_md.json"] = {
        "meta": {
            "period_group": "RA_MD",
            "passage_id": "BPHS-047-RA",
            "source": {**SOURCE_BASE, "chapter": 47, "verse_start": 34, "verse_end": 43},
            "dignity_conventions": {
                "exaltation": 2,
                "moolatrikona": 3,
                "own_primary": 11,
                "own_alternate_sages": 6,
                "debilitation": 8,
            },
            "timing_qualification": (
                "Ch. 47 v. 43: Loss of wealth at commencement, some relief and gain in own "
                "country in middle, distress/anxieties in last portion (when afflicted)."
            ),
            "source_distinctions": [
                "Ch. 47 v. 35 notes alternate sages regard Virgo (6) as Rahu's own sign alongside Aquarius (11)."
            ],
        },
        "clauses": [
            _clause(
                clause_id="RA-MD-C01",
                parent_passage="BPHS-047-RA",
                chapter=47,
                verse_start=34,
                verse_end=37,
                md="RA",
                ad=None,
                conditions={
                    "any": [
                        _leaf("RA-MD-C01-L1", "RA", "SIGN", "EQ", 2),
                        _leaf("RA-MD-C01-L2", "RA", "SIGN", "EQ", 3),
                        _leaf("RA-MD-C01-L3", "RA", "SIGN", "IN", [11, 6]),
                    ]
                },
                outcomes=[
                    _out(
                        "RA-MD-C01-O1",
                        "RA-MD-C01",
                        "finance",
                        "wealth_and_agriculture",
                        "SUPPORT",
                        "Rahu in Taurus (exaltation), Gemini (Moolatrikona), Aquarius, or Virgo (alternate own) supports wealth, agricultural yield, conveyances, house construction, children, and foreign recognition.",
                        "उच्च (वृषभ), मूलत्रिकोण (मिथुन) या स्वराशि (कुंभ/कन्या मतभेद) में राहु धन, कृषि, वाहन, गृह निर्माण, संतान व विदेश से सम्मान देता है।",
                        ["financial_gain", "property_acquisition", "vehicle_acquisition", "professional_recognition"],
                    )
                ],
                source_notes="Ch. 47 v. 34-37 explicitly lists Taurus, Gemini, Aquarius, and alternate Virgo.",
                ambiguities=["Own sign Virgo (6) vs Aquarius (11) differs across sages (explicitly noted in v. 35)."],
            ),
            _clause(
                clause_id="RA-MD-C02",
                parent_passage="BPHS-047-RA",
                chapter=47,
                verse_start=38,
                verse_end=39,
                md="RA",
                ad=None,
                conditions={
                    "all": [
                        {
                            "any": [
                                _leaf("RA-MD-C02-L1", "RA", "CONJUNCTION", "IN", ["JU", "VE", "MO", "ME"]),
                                _leaf("RA-MD-C02-L2", "RA", "SIGN", "IN", [2, 3, 4, 6, 7, 9, 12]),
                            ]
                        },
                        _leaf("RA-MD-C02-L3", "RA", "HOUSE", "IN", [1, 3, 4, 7, 10, 11]),
                    ]
                },
                outcomes=[
                    _out(
                        "RA-MD-C02-O1",
                        "RA-MD-C02",
                        "career",
                        "government_and_foreign_wealth",
                        "SUPPORT",
                        "Benefic-influenced Rahu in a benefic sign and houses 1/3/4/7/10/11 gives comforts through government, wealth from foreign authorities, and domestic felicity.",
                        "शुभ प्रभाव व शुभ राशि में १/३/४/७/१०/११ भाव स्थित राहु शासन-कृपा, विदेशी पक्ष से धन और गृह-सुख देता है।",
                        ["financial_gain", "professional_recognition", "foreign_travel"],
                    )
                ],
                source_notes="Ch. 47 v. 38-39: exact house set is [1, 3, 4, 7, 10, 11] (note 5 and 9 are NOT listed here).",
                ambiguities=["Aspect-by-benefics predicate requires full planetary aspect table; conjunction/benefic sign evaluated here."],
            ),
            _clause(
                clause_id="RA-MD-C03",
                parent_passage="BPHS-047-RA",
                chapter=47,
                verse_start=40,
                verse_end=40,
                md="RA",
                ad=None,
                conditions=_leaf("RA-MD-C03-L1", "RA", "HOUSE", "IN", [8, 12]),
                outcomes=[
                    _out(
                        "RA-MD-C03-O1",
                        "RA-MD-C03",
                        "health",
                        "troubles_and_distress",
                        "CAUTION",
                        "Rahu in the 8th or 12th house during its Mahadasha produces troubles and distress.",
                        "अष्टम या द्वादश भाव स्थित राहु महादशा में अनेक प्रकार के कष्ट व बाधाएँ देता है।",
                        [],
                    )
                ],
                source_notes="Ch. 47 v. 40 specifies ONLY 8th and 12th houses (NOT 6th).",
            ),
            _clause(
                clause_id="RA-MD-C04",
                parent_passage="BPHS-047-RA",
                chapter=47,
                verse_start=41,
                verse_end=43,
                md="RA",
                ad=None,
                conditions={
                    "any": [
                        _leaf("RA-MD-C04-L1", "RA", "CONJUNCTION", "IN", ["SU", "MA", "SA", "KE"]),
                        _leaf("RA-MD-C04-L2", "RA", "SIGN", "EQ", 8),
                    ]
                },
                outcomes=[
                    _out(
                        "RA-MD-C04-O1",
                        "RA-MD-C04",
                        "career",
                        "loss_of_position_and_distress",
                        "CAUTION",
                        "Rahu associated with a malefic or in debilitation (Scorpio) warns of loss of position, residential disruption, mental agony, and family distress; wealth loss at start, partial relief in middle, anxiety near end.",
                        "पाप ग्रह युत या नीच (वृश्चिक) राहु पद-हानि, गृह-बाधा, मानसिक तनाव व पारिवारिक कष्ट का संकेत देता है।",
                        ["career_setbacks", "financial_pressure"],
                    )
                ],
                source_notes="Ch. 47 v. 41-43; maraka conjunction requires chart-specific maraka lord computation.",
                ambiguities=["Scorpio (8) is Rahu's debilitation in Ch. 47 v. 34, whereas Ch. 55 v. 1 lists Scorpio as favourable for RA-RA."],
            ),
        ],
    }

    # ------------------------------------------------------------------
    # 02. Rahu–Rahu — BPHS Ch. 55 v. 1-7 + JDF comparison
    # ------------------------------------------------------------------
    files["rahu_rahu.json"] = {
        "meta": {
            "period_group": "RA_RA",
            "passage_id": "BPHS-055-RA-RA",
            "source": {**SOURCE_BASE, "chapter": 55, "verse_start": 1, "verse_end": 7},
            "source_distinctions": [
                "SIXTH HOUSE: BPHS Ch. 55 v. 1-4 treats the 6th house (alongside 3, 10, 11) as FAVOURABLE when in Cancer/Scorpio/Virgo/Sagittarius. By contrast, user-supplied Hindi JDF treats 6/8/12 as `difficult_house` (JDF-RA-RA-04 CAUTION) while also allowing `growth_house` (3/6/10/11) under JDF-RA-RA-02 SUPPORT.",
                "SCORPIO SIGN: Ch. 55 v. 1 lists Scorpio as favourable in RA-RA, contrasting with Ch. 47 v. 34 which lists Scorpio as Rahu's debilitation.",
            ],
        },
        "clauses": [
            _clause(
                clause_id="RA-RA-C01",
                parent_passage="BPHS-055-RA-RA",
                chapter=55,
                verse_start=1,
                verse_end=4,
                md="RA",
                ad="RA",
                conditions={
                    "all": [
                        _leaf("RA-RA-C01-L1", "RA", "SIGN", "IN", [4, 6, 8, 9]),
                        _leaf("RA-RA-C01-L2", "RA", "HOUSE", "IN", [3, 6, 10, 11]),
                    ]
                },
                outcomes=[
                    _out(
                        "RA-RA-C01-O1",
                        "RA-RA-C01",
                        "career",
                        "kingdom_enthusiasm_property",
                        "SUPPORT",
                        "BPHS Ch. 55 v. 1-4: Rahu in Cancer, Virgo, Scorpio, or Sagittarius AND in the 3rd, 6th, 10th, or 11th house gives authority, enthusiasm, royal favour, family happiness, and property increase.",
                        "राहु कर्क, कन्या, वृश्चिक या धनु राशि में तथा ३/६/१०/११ भाव में होने पर अधिकार, उत्साह, राज-कृपा, पारिवारिक सुख व संपत्ति वृद्धि होती है।",
                        ["professional_recognition", "property_acquisition"],
                    )
                ],
                source_notes="Cumulative AND between sign set [4,6,8,9] and house set [3,6,10,11].",
                ambiguities=["6th house conflicts with JDF-RA-RA-04 (cautionary) — kept distinct and documented."],
            ),
            _clause(
                clause_id="RA-RA-C02",
                parent_passage="BPHS-055-RA-RA",
                chapter=55,
                verse_start=1,
                verse_end=4,
                md="RA",
                ad="RA",
                conditions={
                    "all": [
                        _leaf("RA-RA-C02-L1", "RA", "SIGN", "EQ", 2),
                        _leaf("RA-RA-C02-L2", "RA", "CONJUNCT_WITH_FUNCTIONAL_YOGAKARAKA", "IS", True),
                    ]
                },
                outcomes=[
                    _out(
                        "RA-RA-C02-O1",
                        "RA-RA-C02",
                        "career",
                        "yogakaraka_exalted_authority",
                        "SUPPORT",
                        "BPHS Ch. 55 v. 1-4: Rahu in his exaltation (Taurus) conjunct a Lagna-specific Yogakaraka planet bestows authority, enthusiasm, and property gains.",
                        "उच्च राशि (वृषभ) में लग्न के योगकारक ग्रह से युत राहु अधिकार, उत्साह और संपत्ति लाभ देता है।",
                        ["professional_recognition", "property_acquisition"],
                    )
                ],
                source_notes="Dynamic Lagna-specific Yogakaraka via functional_nature(lagna_sign); never matches a fixed planet list.",
                ambiguities=["Text reads 'conjunct with a Yoga Karak Planet in his exaltation Rasi' — ambiguous whether exaltation applies to Rahu (Taurus) or the Yogakaraka; convention here requires Rahu in Taurus."],
            ),
            _clause(
                clause_id="RA-RA-C03",
                parent_passage="BPHS-055-RA-RA",
                chapter=55,
                verse_start=5,
                verse_end=6,
                md="RA",
                ad="RA",
                conditions={
                    "any": [
                        _leaf("RA-RA-C03-L1", "RA", "HOUSE", "IN", [8, 12]),
                        _leaf("RA-RA-C03-L2", "RA", "CONJUNCTION", "IN", ["SU", "MA", "SA", "KE"]),
                    ]
                },
                outcomes=[
                    _out(
                        "RA-RA-C03-O1",
                        "RA-RA-C03",
                        "family",
                        "thieves_officials_family_distress",
                        "CAUTION",
                        "BPHS Ch. 55 v. 5-6: Rahu in 8th or 12th house, or associated with malefics, warns of danger from thieves, wounds, antagonism with officials, and distress to kinsmen, spouse, and children.",
                        "अष्टम/द्वादश भाव या पाप ग्रह युत राहु चोर-भय, चोट, अधिकारियों से विरोध तथा परिजनों व संतान को कष्ट दर्शाता है।",
                        ["career_setbacks"],
                    )
                ],
                source_notes="Explicitly excludes 6th house (6th is listed in v. 1-4).",
            ),
            _clause(
                clause_id="RA-RA-C04",
                parent_passage="BPHS-055-RA-RA",
                chapter=55,
                verse_start=7,
                verse_end=7,
                md="RA",
                ad="RA",
                conditions={
                    "any": [
                        _leaf("RA-RA-C04-L1", "RA", "HOUSE", "IN", [2, 7]),
                        _leaf("RA-RA-C04-L2", "RA", "OWNS_HOUSE", "IN", [2, 7]),
                    ]
                },
                outcomes=[
                    _out(
                        "RA-RA-C04-O1",
                        "RA-RA-C04",
                        "health",
                        "maraka_distress_and_disease",
                        "CAUTION",
                        "BPHS Ch. 55 v. 7: Rahu in 2nd or 7th house (or owning 2nd/7th) brings distress and diseases; remedy is Rahu mantra recitation and charity.",
                        "द्वितीय या सप्तम भाव में राहु (अथवा स्वामी) होने पर कष्ट और रोग की आशंका; उपाय: राहु मंत्र जप व दान।",
                        [],
                    )
                ],
                remedy={"en": "Recitation of Rahu mantras and charity of items ruled by Rahu.", "hi": "राहु मंत्र जप एवं राहु से संबंधित वस्तुओं का दान।"},
                ambiguities=["Nodes do not have classical ownership in all schools; HOUSE IN [2, 7] is unambiguous, OWNS_HOUSE [2, 7] returns [] when no ownership applies."],
            ),
        ],
    }

    # ------------------------------------------------------------------
    # 03. Rahu–Jupiter — BPHS Ch. 55 v. 8-20 (MANDATORY REFERENCE CASE)
    # ------------------------------------------------------------------
    files["rahu_jupiter.json"] = {
        "meta": {
            "period_group": "RA_JU",
            "passage_id": "BPHS-055-RA-JU",
            "source": {**SOURCE_BASE, "chapter": 55, "verse_start": 8, "verse_end": 20},
            "source_distinctions": [
                "Ch. 55 v. 8-12 covers Lagna-based dignity, Navamsha dignity, and Kendra/Trikona placement.",
                "Ch. 55 v. 13-14 covers debilitation, combustion, 6/8/12 from Lagna, enemy sign, and malefic association.",
                "Ch. 55 v. 15-17 requires BOTH favourable placement from Rahu [1,2,3,4,5,7,9,10,11] AND strength.",
                "Ch. 55 v. 18-20 covers 6/8/12 from Rahu OR malefic association, and 2nd/7th lord maraka.",
            ],
        },
        "clauses": [
            _clause(
                clause_id="RA-JU-C01",
                parent_passage="BPHS-055-RA-JU",
                chapter=55,
                verse_start=8,
                verse_end=12,
                md="RA",
                ad="JU",
                conditions={
                    "any": [
                        _leaf("RA-JU-C01-L1", "JU", "DIGNITY", "IN", ["EXALTED", "OWN"]),
                        _leaf("RA-JU-C01-L2", "JU", "NAVAMSHA_SIGN", "IN", [4, 9, 12]),
                    ]
                },
                outcomes=[
                    _out(
                        "RA-JU-C01-O1",
                        "RA-JU-C01",
                        "career",
                        "dignity_position_and_wealth",
                        "SUPPORT",
                        "BPHS Ch. 55 v. 8-12: Jupiter exalted, in own sign, own Navamsha (9, 12), or exalted Navamsha (4) grants position, royal favour, waxing wealth, conveyances, pilgrimage, and family happiness.",
                        "गुरु उच्च, स्वराशि, स्वनवांश (धनु/मीन) या उच्चनवांश (कर्क) में होने पर पद-प्रतिष्ठा, राज-कृपा, बढ़ती समृद्धि, वाहन, तीर्थयात्रा व पारिवारिक सुख देता है।",
                        ["professional_recognition", "financial_gain", "vehicle_acquisition", "spiritual_development"],
                    )
                ],
                source_notes="Separated dignity/Navamsha clause from Lagna Kendra/Trikona placement.",
            ),
            _clause(
                clause_id="RA-JU-C02",
                parent_passage="BPHS-055-RA-JU",
                chapter=55,
                verse_start=8,
                verse_end=12,
                md="RA",
                ad="JU",
                conditions=_leaf("RA-JU-C02-L1", "JU", "HOUSE", "IN", [1, 4, 5, 7, 9, 10]),
                outcomes=[
                    _out(
                        "RA-JU-C02-O1",
                        "RA-JU-C02",
                        "career",
                        "kendra_trikona_elevation",
                        "SUPPORT",
                        "BPHS Ch. 55 v. 8-12: Jupiter in a Kendra or Trikona from Lagna supports gain of position, success in desired ventures, and devotion to preceptors/deities.",
                        "लग्न से केंद्र या त्रिकोण में स्थित गुरु पद-लाभ, अभीष्ट कार्यों की सिद्धि और धर्म-कर्म में सहायक होता है।",
                        ["professional_recognition", "spiritual_development"],
                    )
                ],
                exceptions=[],
                source_notes="No explicit cancellation instruction in BPHS Ch. 55 v. 8-14; favourable (RA-JU-C02) and adverse (RA-JU-C03) evidence are preserved separately as mixed where both match.",
            ),
            _clause(
                clause_id="RA-JU-C03",
                parent_passage="BPHS-055-RA-JU",
                chapter=55,
                verse_start=13,
                verse_end=14,
                md="RA",
                ad="JU",
                conditions={
                    "any": [
                        _leaf("RA-JU-C03-L1", "JU", "DIGNITY", "IN", ["DEBILITATED", "ENEMY"]),
                        _leaf("RA-JU-C03-L2", "JU", "COMBUST", "IS", True),
                        _leaf("RA-JU-C03-L3", "JU", "HOUSE", "IN", [6, 8, 12]),
                        _leaf("RA-JU-C03-L4", "JU", "CONJUNCTION", "IN", ["SU", "MA", "SA", "RA", "KE"]),
                    ]
                },
                outcomes=[
                    _out(
                        "RA-JU-C03-O1",
                        "RA-JU-C03",
                        "finance",
                        "wealth_loss_obstacles_defamation",
                        "CAUTION",
                        "BPHS Ch. 55 v. 13-14: Debilitated, combust, enemy-sign, 6/8/12, or malefic-associated Jupiter warns of wealth loss, obstacles, defamation, and distress to spouse/children.",
                        "नीच, अस्त, शत्रु-राशि, ६/८/१२ भाव या पाप-युत गुरु धन-हानि, कार्य-बाधा, अपयश व परिवार-कष्ट का संकेत देता है।",
                        ["financial_pressure"],
                    )
                ],
                source_notes="Note v. 14 also mentions 'entrustment of governmental authority' — preserved in ambiguities.",
                ambiguities=["Ch. 55 v. 14 anomalously includes 'entrustment of governmental authority' inside an adverse verse; kept separate pending Sanskrit verification."],
            ),
            _clause(
                clause_id="RA-JU-C04",
                parent_passage="BPHS-055-RA-JU",
                chapter=55,
                verse_start=15,
                verse_end=17,
                md="RA",
                ad="JU",
                conditions={
                    "all": [
                        _leaf("RA-JU-C04-L1", "JU", "RELATIVE_HOUSE", "IN", [1, 2, 3, 4, 5, 7, 9, 10, 11], ref="RA"),
                        _leaf("RA-JU-C04-L2", "JU", "STRENGTH", "IS", "STRONG"),
                    ]
                },
                outcomes=[
                    _out(
                        "RA-JU-C04-O1",
                        "RA-JU-C04",
                        "property",
                        "land_good_food_charity",
                        "SUPPORT",
                        "BPHS Ch. 55 v. 15-17: Jupiter in Kendra, Trikona, 11th, 2nd, or 3rd FROM Rahu AND endowed with strength gives land gains, good food, and charitable/religious inclinations.",
                        "राहु से केंद्र, त्रिकोण, २, ३ या ११ भाव में तथा बली गुरु भूमि लाभ, उत्तम भोजन और धर्म-कर्म देता है।",
                        ["property_acquisition", "spiritual_development"],
                    )
                ],
                source_notes="Cumulative AND: relative house from RA AND strength BOTH required; missing strength stays UNKNOWN.",
            ),
            _clause(
                clause_id="RA-JU-C05",
                parent_passage="BPHS-055-RA-JU",
                chapter=55,
                verse_start=18,
                verse_end=19,
                md="RA",
                ad="JU",
                conditions={
                    "any": [
                        _leaf("RA-JU-C05-L1", "JU", "RELATIVE_HOUSE", "IN", [6, 8, 12], ref="RA"),
                        _leaf("RA-JU-C05-L2", "JU", "CONJUNCTION", "IN", ["SU", "MA", "SA", "RA", "KE"]),
                    ]
                },
                outcomes=[
                    _out(
                        "RA-JU-C05-O1",
                        "RA-JU-C05",
                        "finance",
                        "loss_and_body_distress",
                        "CAUTION",
                        "BPHS Ch. 55 v. 18-19: Jupiter in 6th, 8th, or 12th FROM Rahu, or associated with malefics, brings loss of wealth and physical distress.",
                        "राहु से ६/८/१२ भाव में अथवा पाप ग्रह युत गुरु धन-हानि और शारीरिक कष्ट दर्शाता है।",
                        ["financial_pressure"],
                    )
                ],
            ),
            _clause(
                clause_id="RA-JU-C06",
                parent_passage="BPHS-055-RA-JU",
                chapter=55,
                verse_start=19,
                verse_end=20,
                md="RA",
                ad="JU",
                conditions=_leaf("RA-JU-C06-L1", "JU", "OWNS_HOUSE", "IN", [2, 7]),
                outcomes=[
                    _out(
                        "RA-JU-C06-O1",
                        "RA-JU-C06",
                        "health",
                        "maraka_lordship_caution",
                        "CAUTION",
                        "BPHS Ch. 55 v. 19-20: Jupiter owning 2nd or 7th house indicates heightened health caution; remedy is worship of Lord Shiva.",
                        "द्वितीय या सप्तम भाव स्वामी गुरु होने पर स्वास्थ्य के प्रति विशेष सावधानी; उपाय: शिव आराधना।",
                        [],
                    )
                ],
                remedy={"en": "Worship of Lord Shiva for health and relief.", "hi": "स्वास्थ्य और शांति हेतु भगवान शिव की आराधना।"},
            ),
        ],
    }

    # ------------------------------------------------------------------
    # 04. Rahu–Saturn — BPHS Ch. 55 v. 21-29
    # ------------------------------------------------------------------
    files["rahu_saturn.json"] = {
        "meta": {
            "period_group": "RA_SA",
            "passage_id": "BPHS-055-RA-SA",
            "source": {**SOURCE_BASE, "chapter": 55, "verse_start": 21, "verse_end": 29},
        },
        "clauses": [
            _clause(
                clause_id="RA-SA-C01",
                parent_passage="BPHS-055-RA-SA",
                chapter=55,
                verse_start=21,
                verse_end=24,
                md="RA",
                ad="SA",
                conditions={
                    "any": [
                        _leaf("RA-SA-C01-L1", "SA", "DIGNITY", "IN", ["EXALTED", "OWN", "MOOLATRIKONA"]),
                        _leaf("RA-SA-C01-L2", "SA", "HOUSE", "IN", [1, 3, 4, 5, 7, 9, 10, 11]),
                    ]
                },
                outcomes=[
                    _out(
                        "RA-SA-C01-O1",
                        "RA-SA-C01",
                        "family",
                        "auspicious_functions_and_service",
                        "SUPPORT",
                        "BPHS Ch. 55 v. 21-24: Saturn in Kendra, Trikona, exaltation, own, Moolatrikona, 3rd, or 11th brings royal pleasure for devoted service, marriage/auspicious home functions, and wealth/cattle.",
                        "केंद्र, त्रिकोण, उच्च, स्व, मूलत्रिकोण, ३ या ११ भाव में शनि सेवा से राज-प्रसन्नता, मांगलिक कार्य और धन-लाभ देता है।",
                        ["marriage_opportunity", "family_responsibilities", "financial_gain"],
                    )
                ],
                ambiguities=["v. 23-24 also notes wealth loss during western journey and reduced income from lethargy within the same sentence block."],
            ),
            _clause(
                clause_id="RA-SA-C02",
                parent_passage="BPHS-055-RA-SA",
                chapter=55,
                verse_start=25,
                verse_end=26,
                md="RA",
                ad="SA",
                conditions={
                    "any": [
                        _leaf("RA-SA-C02-L1", "SA", "DIGNITY", "IN", ["DEBILITATED", "ENEMY"]),
                        _leaf("RA-SA-C02-L2", "SA", "HOUSE", "IN", [8, 12]),
                    ]
                },
                outcomes=[
                    _out(
                        "RA-SA-C02-O1",
                        "RA-SA-C02",
                        "family",
                        "disputes_and_authority_danger",
                        "CAUTION",
                        "BPHS Ch. 55 v. 25-26: Debilitated, enemy-sign, or 8th/12th Saturn cautions of danger from officials/enemies and disputes with kinsmen and coparceners (note verse also mentions sudden ornament gain).",
                        "नीच, शत्रु-राशि या ८/१२ भाव में शनि अधिकारियों/शत्रुओं से भय और परिजनों से विवाद देता है।",
                        ["career_setbacks"],
                    )
                ],
                ambiguities=["Ch. 55 v. 26 explicitly notes 'but sudden gain of ornaments' as a mixed sub-clause."],
            ),
            _clause(
                clause_id="RA-SA-C03",
                parent_passage="BPHS-055-RA-SA",
                chapter=55,
                verse_start=27,
                verse_end=28,
                md="RA",
                ad="SA",
                conditions=_leaf("RA-SA-C03-L1", "SA", "RELATIVE_HOUSE", "IN", [6, 8, 12], ref="RA"),
                outcomes=[
                    _out(
                        "RA-SA-C03-O1",
                        "RA-SA-C03",
                        "health",
                        "defamation_foreign_health",
                        "CAUTION",
                        "BPHS Ch. 55 v. 27-28: Saturn in 6th, 8th, or 12th FROM Rahu indicates heart/digestive caution, defamation, quarrels, and foreign journeys.",
                        "राहु से ६/८/१२ भाव में शनि स्वास्थ्य सावधानी, अपयश, विवाद और विदेश यात्रा का संकेत देता है।",
                        ["foreign_travel"],
                    )
                ],
            ),
            _clause(
                clause_id="RA-SA-C04",
                parent_passage="BPHS-055-RA-SA",
                chapter=55,
                verse_start=28,
                verse_end=29,
                md="RA",
                ad="SA",
                conditions=_leaf("RA-SA-C04-L1", "SA", "OWNS_HOUSE", "IN", [2, 7]),
                outcomes=[
                    _out(
                        "RA-SA-C04-O1",
                        "RA-SA-C04",
                        "health",
                        "maraka_lordship_caution",
                        "CAUTION",
                        "BPHS Ch. 55 v. 28-29: Saturn as 2nd or 7th lord calls for health vigilance; traditional charity remedy specified.",
                        "द्वितीय या सप्तम भाव स्वामी शनि होने पर स्वास्थ्य सावधानी; पारंपरिक दान उपाय।",
                        [],
                    )
                ],
            ),
        ],
    }

    # ------------------------------------------------------------------
    # 05. Rahu–Mercury — BPHS Ch. 55 v. 30-39
    # ------------------------------------------------------------------
    files["rahu_mercury.json"] = {
        "meta": {
            "period_group": "RA_ME",
            "passage_id": "BPHS-055-RA-ME",
            "source": {**SOURCE_BASE, "chapter": 55, "verse_start": 30, "verse_end": 39},
        },
        "clauses": [
            _clause(
                clause_id="RA-ME-C01",
                parent_passage="BPHS-055-RA-ME",
                chapter=55,
                verse_start=30,
                verse_end=33,
                md="RA",
                ad="ME",
                conditions={
                    "all": [
                        {
                            "any": [
                                _leaf("RA-ME-C01-L1", "ME", "DIGNITY", "EQ", "EXALTED"),
                                _leaf("RA-ME-C01-L2", "ME", "HOUSE", "IN", [1, 4, 5, 7, 10]),
                            ]
                        },
                        _leaf("RA-ME-C01-L3", "ME", "STRENGTH", "IS", "STRONG"),
                    ]
                },
                outcomes=[
                    _out(
                        "RA-ME-C01-O1",
                        "RA-ME-C01",
                        "business",
                        "raja_yoga_business_profits",
                        "SUPPORT",
                        "BPHS Ch. 55 v. 30-33: Mercury exalted, in Kendra, or in 5th AND endowed with strength gives Raja Yoga, family well-being, business profits, conveyances, and auspicious functions.",
                        "उच्च, केंद्र या पंचम भाव में बली बुध राजयोग, पारिवारिक सुख, व्यापार लाभ और वाहन सुख देता है।",
                        ["business_expansion", "financial_gain", "vehicle_acquisition", "marriage_opportunity"],
                    )
                ],
                source_notes="Ch. 55 v. 30-31 specifies 5th (NOT 9th) alongside Kendra and exaltation, PLUS strength.",
            ),
            _clause(
                clause_id="RA-ME-C02",
                parent_passage="BPHS-055-RA-ME",
                chapter=55,
                verse_start=34,
                verse_end=35,
                md="RA",
                ad="ME",
                conditions=_leaf("RA-ME-C02-L1", "ME", "RELATIVE_HOUSE", "IN", [1, 3, 4, 7, 9, 10, 11], ref="RA"),
                outcomes=[
                    _out(
                        "RA-ME-C02-O1",
                        "RA-ME-C02",
                        "education",
                        "health_isht_siddhi_learning",
                        "SUPPORT",
                        "BPHS Ch. 55 v. 34-35: Mercury in Kendra, 11th, 3rd, 9th, or 10th FROM Rahu supports sound health, fulfillment of aims, sacred discourse/learning, marriage, and charity.",
                        "राहु से केंद्र, ३, ९, १० या ११ भाव में बुध स्वास्थ्य, कार्य-सिद्धि, शास्त्र-श्रवण व विवाह का योग देता है।",
                        ["higher_education", "marriage_opportunity", "spiritual_development"],
                    )
                ],
            ),
            _clause(
                clause_id="RA-ME-C03",
                parent_passage="BPHS-055-RA-ME",
                chapter=55,
                verse_start=36,
                verse_end=38,
                md="RA",
                ad="ME",
                conditions={
                    "any": [
                        _leaf("RA-ME-C03-L1", "ME", "HOUSE", "IN", [6, 8, 12]),
                        _leaf("RA-ME-C03-L2", "ME", "CONJUNCTION", "IN", ["SA"]),
                    ]
                },
                outcomes=[
                    _out(
                        "RA-ME-C03-O1",
                        "RA-ME-C03",
                        "family",
                        "loss_of_fortune_quarrels",
                        "CAUTION",
                        "BPHS Ch. 55 v. 36-38: Mercury in 6th, 8th, or 12th, or afflicted by Saturn, warns of loss of fortune, unwise actions, quarrels, and family distress.",
                        "६/८/१२ भाव में या शनि-प्रभावित बुध भाग्य-हानि, विवाद और पारिवारिक कष्ट का संकेत देता है।",
                        ["financial_pressure"],
                    )
                ],
                ambiguities=["Ch. 55 v. 38 specifies Saturn aspect on Mercury; conjunction is evaluated pending aspect table integration."],
            ),
            _clause(
                clause_id="RA-ME-C04",
                parent_passage="BPHS-055-RA-ME",
                chapter=55,
                verse_start=39,
                verse_end=39,
                md="RA",
                ad="ME",
                conditions=_leaf("RA-ME-C04-L1", "ME", "OWNS_HOUSE", "IN", [2, 7]),
                outcomes=[
                    _out(
                        "RA-ME-C04-O1",
                        "RA-ME-C04",
                        "health",
                        "maraka_lordship_caution",
                        "CAUTION",
                        "BPHS Ch. 55 v. 39: Mercury as 2nd or 7th lord calls for health vigilance; remedy is recitation of Vishnu Sahasranama.",
                        "द्वितीय/सप्तम भाव स्वामी बुध होने पर स्वास्थ्य सावधानी; उपाय: विष्णु सहस्रनाम पाठ।",
                        [],
                    )
                ],
                remedy={"en": "Recitation of Vishnu Sahasranama.", "hi": "विष्णु सहस्रनाम का पाठ।"},
            ),
        ],
    }

    # ------------------------------------------------------------------
    # 06. Rahu–Ketu — BPHS Ch. 55 v. 40-45
    # ------------------------------------------------------------------
    files["rahu_ketu.json"] = {
        "meta": {
            "period_group": "RA_KE",
            "passage_id": "BPHS-055-RA-KE",
            "source": {**SOURCE_BASE, "chapter": 55, "verse_start": 40, "verse_end": 45},
        },
        "clauses": [
            _clause(
                clause_id="RA-KE-C01",
                parent_passage="BPHS-055-RA-KE",
                chapter=55,
                verse_start=40,
                verse_end=40,
                md="RA",
                ad="KE",
                conditions=None,
                unconditional=True,
                outcomes=[
                    _out(
                        "RA-KE-C01-O1",
                        "RA-KE-C01",
                        "foreign_travel",
                        "general_ketu_ad_travel_caution",
                        "CAUTION",
                        "BPHS Ch. 55 v. 40: General Rahu–Ketu period indicates foreign journeys, official friction, fever, and loss of cattle.",
                        "राहु–केतु का सामान्य फल: विदेश यात्रा, शासकीय असुविधा, ज्वर एवं पशु/संपत्ति हानि की सावधानी।",
                        ["foreign_travel"],
                    )
                ],
            ),
            _clause(
                clause_id="RA-KE-C02",
                parent_passage="BPHS-055-RA-KE",
                chapter=55,
                verse_start=41,
                verse_end=41,
                md="RA",
                ad="KE",
                conditions=_leaf("RA-KE-C02-L1", "KE", "BENEFIC_INFLUENCE", "IS", True),
                outcomes=[
                    _out(
                        "RA-KE-C02-O1",
                        "RA-KE-C02",
                        "finance",
                        "benefic_recognition_gold",
                        "SUPPORT",
                        "BPHS Ch. 55 v. 41: Ketu associated with OR receiving a full aspect from benefics gives enjoyment, wealth gain, royal recognition, and gold.",
                        "शुभ ग्रह से युत अथवा शुभ ग्रह से पूर्ण दृष्ट केतु सुख, धन लाभ, राज-सम्मान और स्वर्ण लाभ देता है।",
                        ["financial_gain", "professional_recognition"],
                    )
                ],
                source_notes="Evaluates benefic conjunction OR full Parashari Graha Drishti (7th all, 5/9 JU).",
            ),
            _clause(
                clause_id="RA-KE-C05", parent_passage="BPHS-055-RA-KE",
                chapter=55,verse_start=40,verse_end=41,md="RA",ad="KE",
                conditions={**_leaf("RA-KE-C05-L1","KE","CONJUNCT_HOUSE_LORD","IS",True),"house":8},
                outcomes=[_out("RA-KE-C05-O1","RA-KE-C05","health","strain_and_tension","CAUTION",
                    "The passage associates Ketu joining the eighth lord with strain and mental tension.",
                    "अष्टमेश से केतु की युति को ग्रन्थ में थकान और मानसिक तनाव से जोड़ा गया है।")],
                source_notes="The edition groups verses 40–41. Use the eighth lord from Lagna.",
            ),
            _clause(
                clause_id="RA-KE-C06", parent_passage="BPHS-055-RA-KE",
                chapter=55,verse_start=42,verse_end=42,md="RA",ad="KE",
                conditions={**_leaf("RA-KE-C06-L1","KE","CONJUNCT_HOUSE_LORD","IS",True),"house":1},
                outcomes=[
                    _out("RA-KE-C06-O1","RA-KE-C06","finance","wealth_gain","SUPPORT",
                         "Ketu joining the Ascendant lord is traditionally associated with financial gain.",
                         "लग्नेश से केतु की युति को धन लाभ का संकेत माना गया है।",["financial_gain"]),
                    _out("RA-KE-C06-O2","RA-KE-C06","general","goal_fulfilment","SUPPORT",
                         "A conjunction with the Ascendant lord may favour a desired undertaking.",
                         "लग्नेश से केतु की युति अभीष्ट कार्य की सिद्धि में सहायक मानी गई है।"),
                ],
                source_notes="Only whole-sign conjunction is implemented as an association.",
                ambiguities=["Review whether other relationships with the Lagna lord qualify for goal fulfilment."],
            ),
            _clause(
                clause_id="RA-KE-C03",
                parent_passage="BPHS-055-RA-KE",
                chapter=55,
                verse_start=42,
                verse_end=42,
                md="RA",
                ad="KE",
                conditions=_leaf("RA-KE-C03-L1", "KE", "HOUSE", "IN", [1, 4, 5, 7, 9, 10]),
                outcomes=[
                    _out(
                        "RA-KE-C03-O1",
                        "RA-KE-C03",
                        "property",
                        "kendra_trikona_cattle_increase",
                        "SUPPORT",
                        "BPHS Ch. 55 v. 42: Ketu in a Kendra or Trikona brings definite increase in cattle/livestock and resources.",
                        "केंद्र या त्रिकोण में स्थित केतु संसाधनों और पशु-धन में निश्चित वृद्धि देता है।",
                        ["financial_gain"],
                    )
                ],
                source_notes="v. 42 also specifies relation to Lagna lord for Isht Siddhi & wealth.",
            ),
            _clause(
                clause_id="RA-KE-C04",
                parent_passage="BPHS-055-RA-KE",
                chapter=55,
                verse_start=43,
                verse_end=45,
                md="RA",
                ad="KE",
                conditions={
                    "all": [
                        _leaf("RA-KE-C04-L1", "KE", "HOUSE", "IN", [8, 12]),
                        _leaf("RA-KE-C04-L2", "KE", "STRENGTH", "IS", "WEAK"),
                    ]
                },
                outcomes=[
                    _out(
                        "RA-KE-C04-O1",
                        "RA-KE-C04",
                        "family",
                        "weak_dusthana_agony",
                        "CAUTION",
                        "BPHS Ch. 55 v. 43-45: Ketu WITHOUT strength AND in 8th or 12th brings danger from thieves/snakes, wounds, separation from parents, and mental agony.",
                        "बलहीन केतु ८ या १२ भाव में होने पर चोर/सर्प भय, चोट, माता-पिता से वियोग और मानसिक पीड़ा देता है।",
                        [],
                    )
                ],
                source_notes="Cumulative AND: BOTH 8th/12th house AND weak strength required.",
            ),
        ],
    }

    # ------------------------------------------------------------------
    # 07. Rahu–Venus — BPHS Ch. 55 v. 46-59
    # ------------------------------------------------------------------
    files["rahu_venus.json"] = {
        "meta": {
            "period_group": "RA_VE",
            "passage_id": "BPHS-055-RA-VE",
            "source": {**SOURCE_BASE, "chapter": 55, "verse_start": 46, "verse_end": 59},
        },
        "clauses": [
            _clause(
                clause_id="RA-VE-C01",
                parent_passage="BPHS-055-RA-VE",
                chapter=55,
                verse_start=46,
                verse_end=47,
                md="RA",
                ad="VE",
                conditions={
                    "all": [
                        _leaf("RA-VE-C01-L1", "VE", "HOUSE", "IN", [1, 4, 5, 7, 9, 10, 11]),
                        _leaf("RA-VE-C01-L2", "VE", "STRENGTH", "IS", "STRONG"),
                    ]
                },
                outcomes=[
                    _out(
                        "RA-VE-C01-O1",
                        "RA-VE-C01",
                        "career",
                        "high_position_and_comforts",
                        "SUPPORT",
                        "BPHS Ch. 55 v. 46-47: Strong Venus in Kendra, Trikona, or 11th grants wealth, cattle, birth of a son, government recognition, high position, and great comforts.",
                        "केंद्र, त्रिकोण या ११ भाव में बली शुक्र धन, संतान-सुख, राज-सम्मान, उच्च पद और सुख-सुविधाएँ देता है।",
                        ["professional_recognition", "financial_gain"],
                    )
                ],
                source_notes="Cumulative AND: [1,4,5,7,9,10,11] AND STRONG.",
            ),
            _clause(
                clause_id="RA-VE-C02",
                parent_passage="BPHS-055-RA-VE",
                chapter=55,
                verse_start=48,
                verse_end=50,
                md="RA",
                ad="VE",
                conditions={
                    "any": [
                        _leaf("RA-VE-C02-L1", "VE", "DIGNITY", "IN", ["EXALTED", "OWN"]),
                        _leaf("RA-VE-C02-L2", "VE", "NAVAMSHA_SIGN", "IN", [2, 7, 12]),
                    ]
                },
                outcomes=[
                    _out(
                        "RA-VE-C02-O1",
                        "RA-VE-C02",
                        "property",
                        "new_house_business_conveyances",
                        "SUPPORT",
                        "BPHS Ch. 55 v. 48-50: Venus exalted, in own sign, or in exalted/own Navamsha (2, 7, 12) grants a new house, family happiness, conveyances, and extraordinary business profits.",
                        "उच्च, स्वराशि या उच्च/स्वनवांश (वृषभ/तुला/मीन) में शुक्र नवीन गृह, पारिवारिक सुख, वाहन और विशेष व्यापार लाभ देता है।",
                        ["property_acquisition", "vehicle_acquisition", "business_expansion"],
                    )
                ],
            ),
            _clause(
                clause_id="RA-VE-C03",
                parent_passage="BPHS-055-RA-VE",
                chapter=55,
                verse_start=51,
                verse_end=53,
                md="RA",
                ad="VE",
                conditions={
                    "any": [
                        _leaf("RA-VE-C03-L1", "VE", "HOUSE", "IN", [6, 8, 12]),
                        _leaf("RA-VE-C03-L2", "VE", "DIGNITY", "IN", ["DEBILITATED", "ENEMY"]),
                        _leaf("RA-VE-C03-L3", "VE", "CONJUNCTION", "IN", ["SA", "MA", "RA"]),
                    ]
                },
                outcomes=[
                    _out(
                        "RA-VE-C03-O1",
                        "RA-VE-C03",
                        "health",
                        "disease_quarrels_separation",
                        "CAUTION",
                        "BPHS Ch. 55 v. 51-53: Venus in 6/8/12, debilitated, enemy sign, or conjunct Saturn/Mars/Rahu cautions of diseases, quarrels, family separation, and disputes.",
                        "६/८/१२ भाव, नीच, शत्रु राशि या शनि/मंगल/राहु युत शुक्र रोग, विवाद और पारिवारिक वियोग की सावधानी देता है।",
                        [],
                    )
                ],
                source_notes="Verse specifically names Saturn, Mars, or Rahu (NOT Sun/Ketu).",
            ),
            _clause(
                clause_id="RA-VE-C04",
                parent_passage="BPHS-055-RA-VE",
                chapter=55,
                verse_start=54,
                verse_end=55,
                md="RA",
                ad="VE",
                conditions=_leaf("RA-VE-C04-L1", "VE", "RELATIVE_HOUSE", "IN", [1, 4, 5, 7, 9, 10, 11], ref="RA"),
                outcomes=[
                    _out(
                        "RA-VE-C04-O1",
                        "RA-VE-C04",
                        "family",
                        "fulfillment_of_desires",
                        "SUPPORT",
                        "BPHS Ch. 55 v. 54-55: Venus in Kendra, Trikona, 11th, or 10th FROM Rahu grants comforts and fulfillment of desired objects.",
                        "राहु से केंद्र, त्रिकोण या ११ भाव में शुक्र सुख-सुविधाएँ और मनोकामना-पूर्ति देता है।",
                        ["family_responsibilities"],
                    )
                ],
            ),
            _clause(
                clause_id="RA-VE-C05",
                parent_passage="BPHS-055-RA-VE",
                chapter=55,
                verse_start=56,
                verse_end=58,
                md="RA",
                ad="VE",
                conditions={
                    "all": [
                        _leaf("RA-VE-C05-L1", "VE", "RELATIVE_HOUSE", "IN", [6, 8, 12], ref="RA"),
                        _leaf("RA-VE-C05-L2", "VE", "CONJUNCTION", "IN", ["SU", "MA", "SA", "RA", "KE"]),
                    ]
                },
                outcomes=[
                    _out(
                        "RA-VE-C05-O1",
                        "RA-VE-C05",
                        "finance",
                        "penalties_disease_loss",
                        "CAUTION",
                        "BPHS Ch. 55 v. 56-58: Venus associated with malefics AND in 6th, 8th, or 12th FROM Rahu warns of fines, wealth loss, imprisonment, and nervous/urinary illness.",
                        "राहु से ६/८/१२ भाव में पाप ग्रह युत शुक्र आर्थिक दंड, धन-हानि और स्वास्थ्य सावधानी दर्शाता है।",
                        ["financial_pressure"],
                    )
                ],
                source_notes="Cumulative AND: BOTH 6/8/12 from RA AND malefic conjunction required.",
            ),
            _clause(
                clause_id="RA-VE-C06",
                parent_passage="BPHS-055-RA-VE",
                chapter=55,
                verse_start=58,
                verse_end=59,
                md="RA",
                ad="VE",
                conditions=_leaf("RA-VE-C06-L1", "VE", "OWNS_HOUSE", "IN", [2, 7]),
                outcomes=[
                    _out(
                        "RA-VE-C06-O1",
                        "RA-VE-C06",
                        "health",
                        "maraka_lordship_caution",
                        "CAUTION",
                        "BPHS Ch. 55 v. 58-59: Venus as 2nd or 7th lord cautions of family/health distress; remedy is worship of Durga and Lakshmi.",
                        "द्वितीय/सप्तम भाव स्वामी शुक्र होने पर स्वास्थ्य व पारिवारिक सावधानी; उपाय: दुर्गा व लक्ष्मी पूजा।",
                        [],
                    )
                ],
                remedy={"en": "Worship of Goddess Durga and Goddess Lakshmi.", "hi": "माँ दुर्गा और माँ लक्ष्मी की आराधना।"},
            ),
        ],
    }

    # ------------------------------------------------------------------
    # 08. Rahu–Sun — BPHS Ch. 55 v. 60-67
    # ------------------------------------------------------------------
    files["rahu_sun.json"] = {
        "meta": {
            "period_group": "RA_SU",
            "passage_id": "BPHS-055-RA-SU",
            "source": {**SOURCE_BASE, "chapter": 55, "verse_start": 60, "verse_end": 67},
        },
        "clauses": [
            _clause(
                clause_id="RA-SU-C01",
                parent_passage="BPHS-055-RA-SU",
                chapter=55,
                verse_start=60,
                verse_end=61,
                md="RA",
                ad="SU",
                conditions={
                    "any": [
                        _leaf("RA-SU-C01-L1", "SU", "DIGNITY", "IN", ["EXALTED", "OWN"]),
                        _leaf("RA-SU-C01-L2", "SU", "HOUSE", "IN", [1, 4, 5, 7, 9, 10, 11]),
                        _leaf("RA-SU-C01-L3", "SU", "NAVAMSHA_SIGN", "IN", [1, 5]),
                    ]
                },
                outcomes=[
                    _out(
                        "RA-SU-C01-O1",
                        "RA-SU-C01",
                        "career",
                        "respect_grains_leadership",
                        "SUPPORT",
                        "BPHS Ch. 55 v. 60-61: Sun exalted, own sign, 11th, Kendra, Trikona, or exalted/own Navamsha (1, 5) gives royal cordiality, wealth, grains, respect, and local leadership.",
                        "उच्च, स्वराशि, ११, केंद्र, त्रिकोण या उच्च/स्वनवांश (मेष/सिंह) में सूर्य राज-कृपा, धन-धान्य और सम्मान देता है।",
                        ["professional_recognition", "financial_gain"],
                    )
                ],
                source_notes="v. 62-63 (association with 1st/2nd/10th lord) awaits dynamic house-lord ID conjunction predicate.",
            ),
            _clause(
                clause_id="RA-SU-C05",parent_passage="BPHS-055-RA-SU",
                chapter=55,verse_start=62,verse_end=63,md="RA",ad="SU",
                conditions={"any":[
                   {**_leaf(f"RA-SU-C05-H{h}-{attr}","SU",attr,"IS",True),"house":h}
                   for h in (1,2,10)
                   for attr in ("CONJUNCT_HOUSE_LORD","ASPECTED_BY_HOUSE_LORD")
                ]},
                outcomes=[
                    _out(f"RA-SU-C05-O{i}","RA-SU-C05",domain,event,"SUPPORT",en,hi,keys)
                    for i,(domain,event,en,hi,keys) in enumerate((
                        ("public_status","reputation","Good reputation","सुयश",[]),
                        ("public_status","official_support","Government support","राजकीय सहयोग",[]),
                        ("foreign_travel","foreign_journey","Foreign travel","विदेश यात्रा",["foreign_travel"]),
                        ("career","authority","Public authority","शासनाधिकार",[]),
                        ("property","animals","Acquisition of elephants and horses","हाथी और घोड़ों की प्राप्ति",[]),
                        ("property","clothes","New garments","वस्त्र लाभ",[]),
                        ("property","ornaments","Ornaments","आभूषण लाभ",[]),
                        ("general","ambitions","Fulfilment of ambitions","अभीष्ट सिद्धि",[]),
                        ("children","child_happiness","Happiness for children","सन्तान का सुख",[]),
                    ),1)
                ],
                source_notes="Sun joins or receives a full aspect from the first, second or tenth lord.",
            ),
            _clause(
                clause_id="RA-SU-C02",
                parent_passage="BPHS-055-RA-SU",
                chapter=55,
                verse_start=64,
                verse_end=65,
                md="RA",
                ad="SU",
                conditions={
                    "any": [
                        _leaf("RA-SU-C02-L1", "SU", "DIGNITY", "EQ", "DEBILITATED"),
                        _leaf("RA-SU-C02-L2", "SU", "RELATIVE_HOUSE", "IN", [6, 8, 12], ref="RA"),
                    ]
                },
                outcomes=[
                    _out(
                        "RA-SU-C02-O1",
                        "RA-SU-C02",
                        "health",
                        "fevers_quarrels_official_friction",
                        "CAUTION",
                        "BPHS Ch. 55 v. 64-65: Sun debilitated OR in 6th, 8th, or 12th FROM Rahu indicates fevers, quarrels, antagonism with authority, travels, and danger from foes/thieves/fire.",
                        "नीच सूर्य अथवा राहु से ६/८/१२ भाव में सूर्य ज्वर, विवाद, अधिकारियों से तनाव व यात्रा की सावधानी देता है।",
                        ["career_setbacks", "foreign_travel"],
                    )
                ],
            ),
            _clause(
                clause_id="RA-SU-C03",
                parent_passage="BPHS-055-RA-SU",
                chapter=55,
                verse_start=66,
                verse_end=66,
                md="RA",
                ad="SU",
                conditions=_leaf("RA-SU-C03-L1", "SU", "RELATIVE_HOUSE", "IN", [1, 3, 4, 5, 7, 9, 10, 11], ref="RA"),
                outcomes=[
                    _out(
                        "RA-SU-C03-O1",
                        "RA-SU-C03",
                        "foreign_travel",
                        "well_being_foreign_recognition",
                        "SUPPORT",
                        "BPHS Ch. 55 v. 66: Sun in Kendra, Trikona, 3rd, or 11th FROM Rahu grants all-round well-being and recognition from authorities in foreign countries.",
                        "राहु से केंद्र, त्रिकोण, ३ या ११ भाव में सूर्य कल्याण और विदेश में सम्मान प्रदान करता है।",
                        ["foreign_travel", "professional_recognition"],
                    )
                ],
            ),
            _clause(
                clause_id="RA-SU-C04",
                parent_passage="BPHS-055-RA-SU",
                chapter=55,
                verse_start=67,
                verse_end=67,
                md="RA",
                ad="SU",
                conditions=_leaf("RA-SU-C04-L1", "SU", "OWNS_HOUSE", "IN", [2, 7]),
                outcomes=[
                    _out(
                        "RA-SU-C04-O1",
                        "RA-SU-C04",
                        "health",
                        "critical_illness_caution",
                        "CAUTION",
                        "BPHS Ch. 55 v. 67: Sun as 2nd or 7th lord calls for health vigilance; remedy is Sun worship.",
                        "द्वितीय/सप्तम भाव स्वामी सूर्य होने पर स्वास्थ्य सावधानी; उपाय: सूर्य आराधना।",
                        [],
                    )
                ],
                remedy={"en": "Worship of the Sun (Surya Arghya / Aditya Hridayam).", "hi": "सूर्य आराधना एवं अर्घ्य।"},
            ),
        ],
    }

    # ------------------------------------------------------------------
    # 09. Rahu–Moon — BPHS Ch. 55 v. 68-75
    # ------------------------------------------------------------------
    files["rahu_moon.json"] = {
        "meta": {
            "period_group": "RA_MO",
            "passage_id": "BPHS-055-RA-MO",
            "source": {**SOURCE_BASE, "chapter": 55, "verse_start": 68, "verse_end": 75},
            "source_distinctions": [
                "BPHS Ch. 55 v. 74 explicitly specifies 2nd OR 12th lord (NOT 7th lord!) for Moon in RA-MO."
            ],
        },
        "clauses": [
            _clause(
                clause_id="RA-MO-C01",
                parent_passage="BPHS-055-RA-MO",
                chapter=55,
                verse_start=68,
                verse_end=70,
                md="RA",
                ad="MO",
                conditions={
                    "any": [
                        _leaf("RA-MO-C01-L1", "MO", "DIGNITY", "IN", ["EXALTED", "OWN"]),
                        _leaf("RA-MO-C01-L2", "MO", "HOUSE", "IN", [1, 4, 5, 7, 9, 10, 11]),
                        {
                            "all": [
                                _leaf("RA-MO-C01-L3", "MO", "DIGNITY", "EQ", "FRIEND"),
                                _leaf("RA-MO-C01-L4", "MO", "CONJUNCTION", "IN", ["JU", "VE", "ME"]),
                            ]
                        },
                    ]
                },
                outcomes=[
                    _out(
                        "RA-MO-C01-O1",
                        "RA-MO-C01",
                        "property",
                        "wealth_health_land_conveyance",
                        "SUPPORT",
                        "BPHS Ch. 55 v. 68-70: Moon exalted, own sign, Kendra, Trikona, 11th, or friendly sign with benefic influence brings authority, wealth, sound health, conveyances, house, and landed property.",
                        "उच्च, स्वराशि, केंद्र, त्रिकोण, ११ या शुभ प्रभाव सहित मित्र राशि में चन्द्र अधिकार, धन, स्वास्थ्य, वाहन और भूमि लाभ देता है।",
                        ["financial_gain", "property_acquisition", "vehicle_acquisition", "professional_recognition"],
                    )
                ],
            ),
            _clause(
                clause_id="RA-MO-C02",
                parent_passage="BPHS-055-RA-MO",
                chapter=55,
                verse_start=71,
                verse_end=72,
                md="RA",
                ad="MO",
                conditions=_leaf("RA-MO-C02-L1", "MO", "RELATIVE_HOUSE", "IN", [1, 4, 5, 7, 9, 10, 11], ref="RA"),
                outcomes=[
                    _out(
                        "RA-MO-C02-O1",
                        "RA-MO-C02",
                        "finance",
                        "lakshmi_grace_success",
                        "SUPPORT",
                        "BPHS Ch. 55 v. 71-72: Moon in 5th, 9th, Kendra, or 11th FROM Rahu brings Goddess Lakshmi's beneficence, all-round success, wealth, and good reputation.",
                        "राहु से ५, ९, केंद्र या ११ भाव में चन्द्र लक्ष्मी-कृपा, सफलता, धन और सुयश देता है।",
                        ["financial_gain", "professional_recognition", "spiritual_development"],
                    )
                ],
            ),
            _clause(
                clause_id="RA-MO-C03",
                parent_passage="BPHS-055-RA-MO",
                chapter=55,
                verse_start=73,
                verse_end=74,
                md="RA",
                ad="MO",
                conditions={
                    "all": [
                        _leaf("RA-MO-C03-L1", "MO", "RELATIVE_HOUSE", "IN", [6, 8, 12], ref="RA"),
                        _leaf("RA-MO-C03-L2", "MO", "STRENGTH", "IS", "WEAK"),
                    ]
                },
                outcomes=[
                    _out(
                        "RA-MO-C03-O1",
                        "RA-MO-C03",
                        "health",
                        "weak_dusthana_travel_distress",
                        "CAUTION",
                        "BPHS Ch. 55 v. 73-74: Moon bereft of strength AND in 6th, 8th, or 12th FROM Rahu cautions of domestic disturbances, theft during travel, and digestive disorders.",
                        "राहु से ६/८/१२ भाव में बलहीन चन्द्र गृह-बाधा, यात्रा में हानि और उदर विकार की सावधानी देता है।",
                        [],
                    )
                ],
                source_notes="Cumulative AND: BOTH 6/8/12 from RA AND WEAK strength required.",
            ),
            _clause(
                clause_id="RA-MO-C04",
                parent_passage="BPHS-055-RA-MO",
                chapter=55,
                verse_start=74,
                verse_end=75,
                md="RA",
                ad="MO",
                conditions=_leaf("RA-MO-C04-L1", "MO", "OWNS_HOUSE", "IN", [2, 12]),
                outcomes=[
                    _out(
                        "RA-MO-C04-O1",
                        "RA-MO-C04",
                        "health",
                        "lordship_2_12_caution",
                        "CAUTION",
                        "BPHS Ch. 55 v. 74-75: Moon as 2nd or 12th lord calls for health vigilance; note BPHS explicitly cites 2nd or 12th (NOT 7th).",
                        "द्वितीय या द्वादश भाव स्वामी चन्द्र होने पर स्वास्थ्य सावधानी।",
                        [],
                    )
                ],
            ),
        ],
    }

    # ------------------------------------------------------------------
    # 10. Rahu–Mars — BPHS Ch. 55 v. 76-83
    # ------------------------------------------------------------------
    files["rahu_mars.json"] = {
        "meta": {
            "period_group": "RA_MA",
            "passage_id": "BPHS-055-RA-MA",
            "source": {**SOURCE_BASE, "chapter": 55, "verse_start": 76, "verse_end": 83},
        },
        "clauses": [
            _clause(
                clause_id="RA-MA-C01",
                parent_passage="BPHS-055-RA-MA",
                chapter=55,
                verse_start=76,
                verse_end=77,
                md="RA",
                ad="MA",
                conditions={
                    "any": [
                        _leaf("RA-MA-C01-L1", "MA", "HOUSE", "IN", [5, 9, 11]),
                        _leaf("RA-MA-C01-L2", "MA", "DIGNITY", "IN", ["EXALTED", "OWN"]),
                        {
                            "all": [
                                _leaf("RA-MA-C01-L3", "MA", "HOUSE", "IN", [1, 4, 7, 10]),
                                _leaf("RA-MA-C01-L4", "MA", "CONJUNCTION", "IN", ["JU", "VE", "MO", "ME"]),
                            ]
                        },
                    ]
                },
                outcomes=[
                    _out(
                        "RA-MA-C01-O1",
                        "RA-MA-C01",
                        "property",
                        "recovery_wealth_property",
                        "SUPPORT",
                        "BPHS Ch. 55 v. 76-77: Mars in 5/9/11, exalted/own sign, or Kendra with benefic influence grants recovery of lost position/wealth, property, agricultural yield, and family happiness.",
                        "५/९/११, उच्च/स्वराशि या शुभ प्रभाव सहित केंद्र में मंगल खोये धन/पद की पुनर्प्राप्ति, संपत्ति व कृषि लाभ देता है।",
                        ["financial_gain", "property_acquisition"],
                    )
                ],
                ambiguities=["Ch. 55 v. 76 specifies benefic aspect when in Kendra; conjunction used pending aspect table integration."],
            ),
            _clause(
                clause_id="RA-MA-C02",
                parent_passage="BPHS-055-RA-MA",
                chapter=55,
                verse_start=78,
                verse_end=79,
                md="RA",
                ad="MA",
                conditions=_leaf("RA-MA-C02-L1", "MA", "RELATIVE_HOUSE", "IN", [1, 3, 4, 5, 7, 9, 10, 11], ref="RA"),
                outcomes=[
                    _out(
                        "RA-MA-C02-O1",
                        "RA-MA-C02",
                        "career",
                        "commander_position_wealth",
                        "SUPPORT",
                        "BPHS Ch. 55 v. 78-79: Mars in Kendra, 5th, 9th, 3rd, or 11th FROM Rahu supports journeys, royal audience, command/leadership authority, enthusiasm, and wealth through kinsmen.",
                        "राहु से केंद्र, ३, ५, ९ या ११ भाव में मंगल नेतृत्व/सेनापति पद, उत्साह और परिजनों से धन-लाभ देता है।",
                        ["professional_recognition", "financial_gain"],
                    )
                ],
            ),
            _clause(
                clause_id="RA-MA-C03",
                parent_passage="BPHS-055-RA-MA",
                chapter=55,
                verse_start=80,
                verse_end=82,
                md="RA",
                ad="MA",
                conditions={
                    "all": [
                        _leaf("RA-MA-C03-L1", "MA", "RELATIVE_HOUSE", "IN", [6, 8, 12], ref="RA"),
                        _leaf("RA-MA-C03-L2", "MA", "CONJUNCTION", "IN", ["SU", "SA", "RA", "KE"]),
                    ]
                },
                outcomes=[
                    _out(
                        "RA-MA-C03-O1",
                        "RA-MA-C03",
                        "career",
                        "loss_position_wounds_conflict",
                        "CAUTION",
                        "BPHS Ch. 55 v. 80-82: Mars in 6th, 8th, or 12th FROM Rahu AND afflicted by malefics cautions of distress to family, loss of position, antagonism, theft, wounds, and body pain.",
                        "राहु से ६/८/१२ भाव में पाप-प्रभावित मंगल पद-हानि, पारिवारिक विरोध, चोट व शारीरिक कष्ट की सावधानी देता है।",
                        ["career_setbacks"],
                    )
                ],
                source_notes="Cumulative AND: BOTH 6/8/12 from RA AND malefic affliction required.",
            ),
            _clause(
                clause_id="RA-MA-C04",
                parent_passage="BPHS-055-RA-MA",
                chapter=55,
                verse_start=83,
                verse_end=83,
                md="RA",
                ad="MA",
                conditions=_leaf("RA-MA-C04-L1", "MA", "OWNS_HOUSE", "IN", [2, 7]),
                outcomes=[
                    _out(
                        "RA-MA-C04-O1",
                        "RA-MA-C04",
                        "health",
                        "lethargy_maraka_caution",
                        "CAUTION",
                        "BPHS Ch. 55 v. 83: Mars as 2nd or 7th lord cautions of lethargy and health risk; traditional charity remedy specified.",
                        "द्वितीय/सप्तम भाव स्वामी मंगल होने पर आलस्य व स्वास्थ्य सावधानी; पारंपरिक दान उपाय।",
                        [],
                    )
                ],
            ),
        ],
    }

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
