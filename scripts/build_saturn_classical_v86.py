"""V8.6 — Build all 10 source-faithful Saturn Mahadasha classical JSON files.

Directly derived from verbatim BPHS PDF text (Santhanam edition):
- Ch. 47 v. 52-60 (Saturn Mahadasha general principles)
- Ch. 57 v. 1-82 (all nine Saturn Antardashas)

Zero generic templates. Every condition tree preserves the exact planets,
reference points (LAGNA / SA), signs, houses, dignities, strength, Navamsha,
conjunction, aspect, and lordship qualifications stated in each verse.
All clauses keep expert_review_status="NOT_REVIEWED" and scoring_eligibility=False.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "src" / "parashar" / "knowledge" / "classical" / "saturn"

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
    *,
    house: int | None = None,
) -> dict[str, Any]:
    node: dict[str, Any] = {
        "condition_id": cid,
        "planet": planet,
        "reference": ref,
        "attribute": attr,
        "operator": op,
        "value": value,
    }
    if house is not None:
        node["house"] = house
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


def _make_file(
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


def _build_md() -> dict[str, Any]:
    p = "BPHS-047-SA"
    clauses = [
        _clause(
            clause_id="SA-MD-C01",
            parent_passage=p,
            chapter=47,
            verse_start=53,
            verse_end=56,
            md="SA",
            ad=None,
            conditions={
                "any": [
                    _leaf(
                        "SA-MD-C01-L1",
                        "SA",
                        "DIGNITY",
                        "IN",
                        ["EXALTED", "OWN", "MOOLATRIKONA", "FRIEND"],
                    ),
                    _leaf("SA-MD-C01-L2", "SA", "NAVAMSHA_SIGN", "IN", [7, 10, 11]),
                    _leaf("SA-MD-C01-L3", "SA", "HOUSE", "IN", [3, 11]),
                ]
            },
            outcomes=[
                _out("SA-MD-C01-O1", "SA-MD-C01", "public_status", "govt_recognition", "SUPPORT", "Recognition and favours from Government", "राजकीय सम्मान और अनुग्रह", ["professional_recognition"]),
                _out("SA-MD-C01-O2", "SA-MD-C01", "public_status", "opulence_fame", "SUPPORT", "Opulence, glory, name and fame", "ऐश्वर्य, गौरव, नाम और यश", ["professional_recognition"]),
                _out("SA-MD-C01-O3", "SA-MD-C01", "education", "educational_success", "SUPPORT", "Success in the educational sphere", "शिक्षा के क्षेत्र में सफलता", ["higher_education"]),
                _out("SA-MD-C01-O4", "SA-MD-C01", "property", "conveyances_ornaments", "SUPPORT", "Acquisition of conveyances and ornaments", "वाहन और आभूषणों की प्राप्ति", ["vehicle_acquisition"]),
                _out("SA-MD-C01-O5", "SA-MD-C01", "finance", "wealth_gain", "SUPPORT", "Gain of wealth and benevolence of Goddess Lakshmi", "धन लाभ और लक्ष्मी की कृपा", ["financial_gain"]),
                _out("SA-MD-C01-O6", "SA-MD-C01", "career", "high_authority", "SUPPORT", "High position such as Commander of an Army or rulership", "सेनापति जैसे उच्च अधिकार पद या राज्य प्राप्ति", ["promotion"]),
                _out("SA-MD-C01-O7", "SA-MD-C01", "property", "property_gain", "SUPPORT", "Gain of property", "सम्पत्ति लाभ", ["property_acquisition"]),
                _out("SA-MD-C01-O8", "SA-MD-C01", "children", "birth_of_children", "SUPPORT", "Birth of children", "सन्तान प्राप्ति", []),
            ],
            source_notes="Ch. 47 v.52 introduces Saturn as the most inferior among planets; v.53-56 lists auspicious results when Saturn is exalted, own sign, Moolatrikona, friendly sign, own/exalted Navamsha (Libra/Capricorn/Aquarius), or 3rd/11th house.",
            ambiguities=[
                "English phrasing lists dignity, own/exalted Navamsha, and 3rd/11th house without explicit disjunction markers; encoded as ANY pending SME review of whether compound conjunction (AND) was intended.",
                "Moolatrikona of Saturn (Aquarius 0-20 deg) is approximated at whole-sign level via OWN/MOOLATRIKONA dignity; degree boundary not enforced.",
            ],
        ),
        _clause(
            clause_id="SA-MD-C02",
            parent_passage=p,
            chapter=47,
            verse_start=57,
            verse_end=60,
            md="SA",
            ad=None,
            conditions={
                "any": [
                    _leaf("SA-MD-C02-L1", "SA", "HOUSE", "IN", [6, 8, 12]),
                    _leaf("SA-MD-C02-L2", "SA", "DIGNITY", "IS", "DEBILITATED"),
                    _leaf("SA-MD-C02-L3", "SA", "COMBUST", "IS", True),
                ]
            },
            outcomes=[
                _out("SA-MD-C02-O1", "SA-MD-C02", "health", "poison_or_weapon_injury", "CAUTION", "Ill effects from poison and injury from weapons", "विष का कुप्रभाव और शस्त्र से चोट की आशंका", []),
                _out("SA-MD-C02-O2", "SA-MD-C02", "family", "separation_from_father", "CAUTION", "Separation from father", "पिता से वियोग", ["family_responsibilities"]),
                _out("SA-MD-C02-O3", "SA-MD-C02", "family", "distress_spouse_children", "CAUTION", "Distress to wife and children", "पत्नी और सन्तान को कष्ट", ["relationship_difficulties"]),
                _out("SA-MD-C02-O4", "SA-MD-C02", "public_status", "govt_displeasure", "CAUTION", "Disaster from displeasure of Government", "शासन के कोप से विपत्ति", ["career_setbacks"]),
                _out("SA-MD-C02-O5", "SA-MD-C02", "legal_disputes", "imprisonment_risk", "CAUTION", "Risk of imprisonment or confinement", "कारावास या बन्धन की आशंका", []),
            ],
            source_notes="Ch. 47 v.57-60 first sentence: Saturn in 6th, 8th, or 12th, debilitation sign (Aries), or combust.",
        ),
        _clause(
            clause_id="SA-MD-C03",
            parent_passage=p,
            chapter=47,
            verse_start=57,
            verse_end=60,
            md="SA",
            ad=None,
            conditions={
                "any": [
                    _leaf("SA-MD-C03-L1", "SA", "BENEFIC_INFLUENCE", "IS", True),
                    _leaf("SA-MD-C03-L2", "SA", "HOUSE", "IN", [1, 4, 5, 7, 9, 10]),
                    _leaf("SA-MD-C03-L3", "SA", "SIGN", "IN", [9, 12]),
                ]
            },
            outcomes=[
                _out("SA-MD-C03-O1", "SA-MD-C03", "public_status", "kingdom_acquisition", "SUPPORT", "Acquisition of a kingdom or high authority", "राज्य या उच्च अधिकार की प्राप्ति", ["professional_recognition"]),
                _out("SA-MD-C03-O2", "SA-MD-C03", "property", "conveyances", "SUPPORT", "Acquisition of conveyances", "वाहन प्राप्ति", ["vehicle_acquisition"]),
                _out("SA-MD-C03-O3", "SA-MD-C03", "property", "clothes_gain", "SUPPORT", "Gain of clothes", "वस्त्र लाभ", []),
            ],
            source_notes="Ch. 47 v.57-60 second sentence: Saturn aspected by or associated with a benefic, in a Kendra or Trikona, or in Sagittarius (9) or Pisces (12).",
            ambiguities=[
                "Whether benefic influence, Kendra/Trikona placement, and Sagittarius/Pisces operate independently (ANY) or jointly (ALL) is ambiguous in the English translation.",
            ],
        ),
    ]
    return _make_file("SA_MD", p, 47, 52, 60, clauses)


def _build_saturn() -> dict[str, Any]:
    p = "BPHS-057-SA-SA"
    clauses = [
        _clause(
            clause_id="SA-SA-C01",
            parent_passage=p,
            chapter=57,
            verse_start=1,
            verse_end=3,
            md="SA",
            ad="SA",
            conditions={
                "any": [
                    _leaf("SA-SA-C01-L1", "SA", "DIGNITY", "IN", ["OWN", "EXALTED"]),
                    _leaf("SA-SA-C01-L2", "SA", "HOUSE", "IN", [1, 4, 5, 7, 9, 10]),
                    _leaf("SA-SA-C01-L3", "SA", "FUNCTIONAL_NATURE", "IS", "YOGAKARAKA"),
                ]
            },
            outcomes=[
                _out("SA-SA-C01-O1", "SA-SA-C01", "public_status", "kingdom_acquisition", "SUPPORT", "Acquisition of a kingdom or high status", "राज्य या उच्च पद की प्राप्ति", ["professional_recognition"]),
                _out("SA-SA-C01-O2", "SA-SA-C01", "family", "spouse_children_happiness", "SUPPORT", "Happiness from wife and children", "पत्नी और सन्तान से सुख", []),
                _out("SA-SA-C01-O3", "SA-SA-C01", "property", "conveyances_clothes", "SUPPORT", "Acquisition of conveyances (like elephants) and clothes", "वाहन (हाथी आदि) और वस्त्रों की प्राप्ति", ["vehicle_acquisition"]),
                _out("SA-SA-C01-O4", "SA-SA-C01", "career", "commander_position", "SUPPORT", "Position of Commander of the Army by royal beneficence", "राजा की कृपा से सेनापति पद की प्राप्ति", ["promotion"]),
                _out("SA-SA-C01-O5", "SA-SA-C01", "property", "cattle_villages_land", "SUPPORT", "Acquisition of cattle, villages and land", "पशुधन, ग्राम और भूमि की प्राप्ति", ["property_acquisition"]),
            ],
            source_notes="Ch. 57 v.1-3: Saturn in own, exaltation, or deep exaltation, in Kendra/Trikona, or Yogakaraka.",
            ambiguities=[
                "Deep exaltation (20 deg Libra) is represented at whole-sign level via EXALTED; exact degree proximity not encoded.",
            ],
        ),
        _clause(
            clause_id="SA-SA-C02",
            parent_passage=p,
            chapter=57,
            verse_start=4,
            verse_end=5,
            md="SA",
            ad="SA",
            conditions={
                "any": [
                    _leaf("SA-SA-C02-L1", "SA", "HOUSE", "IN", [8, 12]),
                    {
                        "all": [
                            _leaf("SA-SA-C02-L2", "SA", "DIGNITY", "IS", "DEBILITATED"),
                            _leaf("SA-SA-C02-L3", "SA", "CONJUNCTION", "IN", ["SU", "MA", "RA", "KE"]),
                        ]
                    },
                ]
            },
            outcomes=[
                _out("SA-SA-C02-O1", "SA-SA-C02", "public_status", "danger_from_king", "CAUTION", "Fear or danger from the king/government at commencement", "प्रारम्भ में राजा से भय या संकट", ["career_setbacks"]),
                _out("SA-SA-C02-O2", "SA-SA-C02", "health", "injuries_gums_dysentery", "CAUTION", "Weapon injuries, bleeding gums and dysentery at commencement", "प्रारम्भ में शस्त्र चोट, मसूड़ों से रक्त और पेचिश", []),
                _out("SA-SA-C02-O3", "SA-SA-C02", "legal_disputes", "theft_danger", "CAUTION", "Danger from thieves in the middle portion", "मध्य भाग में चोरों से भय", []),
                _out("SA-SA-C02-O4", "SA-SA-C02", "foreign_travel", "leaving_homeland", "CAUTION", "Going away from the homeland in the middle portion", "मध्य भाग में स्वदेश त्याग", ["foreign_travel"]),
                _out("SA-SA-C02-O5", "SA-SA-C02", "health", "mental_agony", "CAUTION", "Mental agony in the middle portion", "मध्य भाग में मानसिक व्यथा", []),
            ],
            timing_notes="Commencement: king danger, weapon injury, bleeding gums, dysentery. Middle portion: thieves, leaving homeland, mental agony. Last part: beneficial results (see SA-SA-C03).",
            source_notes="Ch. 57 v.4-5: Saturn in 8th or 12th, or associated with malefics in his debilitation Rashi.",
        ),
        _clause(
            clause_id="SA-SA-C03",
            parent_passage=p,
            chapter=57,
            verse_start=4,
            verse_end=5,
            md="SA",
            ad="SA",
            conditions={
                "any": [
                    _leaf("SA-SA-C03-L1", "SA", "HOUSE", "IN", [8, 12]),
                    {
                        "all": [
                            _leaf("SA-SA-C03-L2", "SA", "DIGNITY", "IS", "DEBILITATED"),
                            _leaf("SA-SA-C03-L3", "SA", "CONJUNCTION", "IN", ["SU", "MA", "RA", "KE"]),
                        ]
                    },
                ]
            },
            outcomes=[
                _out("SA-SA-C03-O1", "SA-SA-C03", "general", "late_period_benefit", "SUPPORT", "Beneficial results in the last part of the Antardasha", "अन्तर्दशा के अन्तिम भाग में शुभ फल", []),
            ],
            timing_notes="Applies strictly to the last part of the afflicted Saturn-Saturn Antardasha.",
            source_notes="Ch. 57 v.4-5 final sentence: 'The last part of the Dasha will yield beneficial results.'",
        ),
        _clause(
            clause_id="SA-SA-C04",
            parent_passage=p,
            chapter=57,
            verse_start=6,
            verse_end=7,
            md="SA",
            ad="SA",
            conditions={
                "any": [
                    _leaf("SA-SA-C04-L1", "SA", "OWNS_HOUSE", "IN", [2, 7]),
                ]
            },
            outcomes=[
                _out("SA-SA-C04-O1", "SA-SA-C04", "longevity_risk", "maraka_vulnerability", "CAUTION", "Period of heightened vulnerability requiring caution (classical maraka phrasing: danger of premature death)", "सावधानी अपेक्षित (शास्त्रीय मारक फल: अकाल मृत्यु का भय)", []),
            ],
            source_notes="Ch. 57 v.6-7: Saturn as 2nd or 7th lord (maraka). Encoded conservatively as longevity_risk caution, never deterministic mortality.",
            remedy={
                "en": "Perform Mrityunjaya Japa in the prescribed manner; Lord Shiva affords protection and relief.",
                "hi": "विधिपूर्वक महामृत्युंजय जप करें; भगवान शिव रक्षा और राहत प्रदान करते हैं।",
            },
        ),
    ]
    return _make_file("SA_SA", p, 57, 1, 7, clauses)


def _build_mercury() -> dict[str, Any]:
    p = "BPHS-057-SA-ME"
    clauses = [
        _clause(
            clause_id="SA-ME-C01",
            parent_passage=p,
            chapter=57,
            verse_start=8,
            verse_end=11,
            md="SA",
            ad="ME",
            conditions={
                "all": [
                    _leaf("SA-ME-C01-L1", "ME", "HOUSE", "IN", [1, 4, 5, 7, 9, 10]),
                ]
            },
            outcomes=[
                _out("SA-ME-C01-O1", "SA-ME-C01", "public_status", "reverence_reputation", "SUPPORT", "Reverence from people, good reputation and Raja Yoga", "जन सम्मान, यश और राजयोग", ["professional_recognition"]),
                _out("SA-ME-C01-O2", "SA-ME-C01", "finance", "wealth_gain", "SUPPORT", "Gain of wealth", "धन लाभ", ["financial_gain"]),
                _out("SA-ME-C01-O3", "SA-ME-C01", "property", "conveyances_comfort", "SUPPORT", "Comforts of conveyances", "वाहन सुख", ["vehicle_acquisition"]),
                _out("SA-ME-C01-O4", "SA-ME-C01", "spiritual_growth", "religious_rites_yagya", "SUPPORT", "Inclination toward Yagyas, religious rites, pilgrimage, listening to Puranas and charities", "यज्ञ, धार्मिक अनुष्ठान, तीर्थयात्रा, पुराण श्रवण और दान में रुचि", ["spiritual_development"]),
                _out("SA-ME-C01-O5", "SA-ME-C01", "health", "bodily_felicity_enthusiasm", "SUPPORT", "Bodily felicity, enthusiasm and availability of sweetish preparations", "शारीरिक सुख, उत्साह और मिष्ठान्न प्राप्ति", []),
                _out("SA-ME-C01-O6", "SA-ME-C01", "family", "family_wellbeing", "SUPPORT", "Well-being in the family", "परिवार में कुशलता", []),
            ],
            source_notes="Ch. 57 v.8-11: Mercury in a Kendra (1,4,7,10) or Trikona (1,5,9).",
        ),
        _clause(
            clause_id="SA-ME-C02",
            parent_passage=p,
            chapter=57,
            verse_start=12,
            verse_end=13,
            md="SA",
            ad="ME",
            conditions={
                "any": [
                    _leaf("SA-ME-C02-L1", "ME", "HOUSE", "IN", [6, 8, 12]),
                    _leaf("SA-ME-C02-L2", "ME", "RELATIVE_HOUSE", "IN", [6, 8, 12], ref="SA"),
                    _leaf("SA-ME-C02-L3", "ME", "CONJUNCTION", "IN", ["SU", "MA", "RA"]),
                ]
            },
            outcomes=[
                _out("SA-ME-C02-O1", "SA-ME-C02", "public_status", "early_kingdom_headship", "SUPPORT", "Acquisition of a kingdom and headship of a village at commencement", "प्रारम्भ में राज्य प्राप्ति और ग्राम नेतृत्व", ["professional_recognition"]),
                _out("SA-ME-C02-O2", "SA-ME-C02", "finance", "early_wealth_gain", "SUPPORT", "Gain of wealth at commencement", "प्रारम्भ में धन लाभ", ["financial_gain"]),
            ],
            timing_notes="Commencement of Mercury AD yields kingdom, wealth, and village headship despite affliction; middle and last parts are adverse (see SA-ME-C03).",
            source_notes="Ch. 57 v.12-13 first sentence: Mercury in 6th/8th/12th from Lagna or Saturn, or associated with Sun, Mars, and Rahu.",
            ambiguities=[
                "Source reads 'associated with Sun, Mars and Rahu'; encoded via ANY-match conjunction IN [SU, MA, RA] rather than requiring simultaneous triple conjunction.",
            ],
        ),
        _clause(
            clause_id="SA-ME-C03",
            parent_passage=p,
            chapter=57,
            verse_start=12,
            verse_end=13,
            md="SA",
            ad="ME",
            conditions={
                "any": [
                    _leaf("SA-ME-C03-L1", "ME", "HOUSE", "IN", [6, 8, 12]),
                    _leaf("SA-ME-C03-L2", "ME", "RELATIVE_HOUSE", "IN", [6, 8, 12], ref="SA"),
                    _leaf("SA-ME-C03-L3", "ME", "CONJUNCTION", "IN", ["SU", "MA", "RA"]),
                ]
            },
            outcomes=[
                _out("SA-ME-C03-O1", "SA-ME-C03", "health", "diseases_anxiety", "CAUTION", "Affliction with diseases, anxiety and feeling of danger in middle and last parts", "मध्य और अन्तिम भाग में रोग, चिन्ता और भय", []),
                _out("SA-ME-C03-O2", "SA-ME-C03", "business", "failure_in_ventures", "CAUTION", "Failure in all ventures in middle and last parts", "मध्य और अन्तिम भाग में सभी उद्यमों में विफलता", ["career_setbacks"]),
            ],
            timing_notes="Applies to the middle portion and last part of the Antardasha.",
            source_notes="Ch. 57 v.12-13 second sentence.",
            ambiguities=[
                "Source reads 'associated with Sun, Mars and Rahu'; encoded via ANY-match conjunction IN [SU, MA, RA].",
            ],
        ),
        _clause(
            clause_id="SA-ME-C04",
            parent_passage=p,
            chapter=57,
            verse_start=14,
            verse_end=15,
            md="SA",
            ad="ME",
            conditions={
                "any": [
                    _leaf("SA-ME-C04-L1", "ME", "OWNS_HOUSE", "IN", [2, 7]),
                ]
            },
            outcomes=[
                _out("SA-ME-C04-O1", "SA-ME-C04", "health", "physical_distress", "CAUTION", "Physical distress when Mercury is 2nd or 7th lord", "द्वितीय या सप्तमेश बुध होने पर शारीरिक कष्ट", []),
            ],
            source_notes="Ch. 57 v.14-15.",
            remedy={
                "en": "Recitation of Vishnu Sahasranam and giving grains in charity.",
                "hi": "विष्णु सहस्रनाम का पाठ और अन्न दान।",
            },
        ),
    ]
    return _make_file("SA_ME", p, 57, 8, 15, clauses)


def _build_ketu() -> dict[str, Any]:
    p = "BPHS-057-SA-KE"
    clauses = [
        _clause(
            clause_id="SA-KE-C01",
            parent_passage=p,
            chapter=57,
            verse_start=16,
            verse_end=18,
            md="SA",
            ad="KE",
            conditions={
                "any": [
                    _leaf("SA-KE-C01-L1", "KE", "DIGNITY", "IN", ["EXALTED", "OWN"]),
                    _leaf("SA-KE-C01-L2", "KE", "HOUSE", "IN", [1, 4, 5, 7, 9, 10]),
                    _leaf("SA-KE-C01-L3", "KE", "BENEFIC_INFLUENCE", "IS", True),
                ]
            },
            outcomes=[
                _out("SA-KE-C01-O1", "SA-KE-C01", "career", "loss_of_position", "CAUTION", "Loss of position even in auspicious placement", "शुभ स्थिति होने पर भी पद हानि", ["career_setbacks"]),
                _out("SA-KE-C01-O2", "SA-KE-C01", "finance", "poverty_distress", "CAUTION", "Poverty, dangers and distress", "दरिद्रता, संकट और कष्ट", ["financial_pressure"]),
                _out("SA-KE-C01-O3", "SA-KE-C01", "foreign_travel", "foreign_journeys", "CAUTION", "Foreign journeys", "विदेश यात्राएँ", ["foreign_travel"]),
            ],
            source_notes="Ch. 57 v.16-18 first sentence: remarkable 'even if' clause — Saturn-Ketu yields adverse results even when Ketu is exalted, in own/benefic Rashi, in Kendra/Trikona, or influenced by benefics.",
            ambiguities=[
                "Ketu exaltation/own signs vary across classical traditions (Scorpio/Sagittarius vs Gemini/Pisces); evaluator relies on precomputed dignity when supplied.",
                "'Benefic Rashi' is not explicitly enumerated by sign id in this clause.",
            ],
        ),
        _clause(
            clause_id="SA-KE-C02",
            parent_passage=p,
            chapter=57,
            verse_start=16,
            verse_end=18,
            md="SA",
            ad="KE",
            conditions={
                "all": [
                    _leaf("SA-KE-C02-L1", "KE", "CONJUNCT_HOUSE_LORD", "IS", True, house=1),
                ]
            },
            outcomes=[
                _out("SA-KE-C02-O1", "SA-KE-C02", "finance", "wealth_enjoyment", "SUPPORT", "Gain of wealth and enjoyment at commencement", "प्रारम्भ में धन लाभ और सुख-भोग", ["financial_gain"]),
                _out("SA-KE-C02-O2", "SA-KE-C02", "spiritual_growth", "pilgrimage_holy_bath", "SUPPORT", "Bathing in holy places and visit to a sacred shrine at commencement", "प्रारम्भ में पवित्र स्नान और तीर्थ दर्शन", ["spiritual_development"]),
            ],
            timing_notes="Applies at the commencement of the Ketu Antardasha.",
            source_notes="Ch. 57 v.16-18 second sentence: Ketu related to the Lagna lord.",
            ambiguities=[
                "Source says 'related to the Lagna's lord'; encoded strictly as conjunction with 1st lord. Aspectual or exchange relations are not encoded here.",
            ],
        ),
        _clause(
            clause_id="SA-KE-C03",
            parent_passage=p,
            chapter=57,
            verse_start=19,
            verse_end=19,
            md="SA",
            ad="KE",
            conditions={
                "all": [
                    _leaf("SA-KE-C03-L1", "KE", "RELATIVE_HOUSE", "IN", [1, 3, 4, 5, 7, 9, 10, 11], ref="SA"),
                ]
            },
            outcomes=[
                _out("SA-KE-C03-O1", "SA-KE-C03", "health", "strength_courage", "SUPPORT", "Gain of physical strength and courage", "शारीरिक बल और साहस में वृद्धि", []),
                _out("SA-KE-C03-O2", "SA-KE-C03", "spiritual_growth", "religious_thoughts", "SUPPORT", "Religious thoughts", "धार्मिक विचार", ["spiritual_development"]),
                _out("SA-KE-C03-O3", "SA-KE-C03", "public_status", "audience_with_king", "SUPPORT", "Audience with high dignitaries and all kinds of enjoyments", "उच्चाधिकारियों से भेंट और सर्वसुख", ["professional_recognition"]),
            ],
            source_notes="Ch. 57 v.19: Ketu in a Kendra, Trikona, 3rd, or 11th from Saturn.",
        ),
        _clause(
            clause_id="SA-KE-C04",
            parent_passage=p,
            chapter=57,
            verse_start=20,
            verse_end=21,
            md="SA",
            ad="KE",
            conditions={
                "any": [
                    _leaf("SA-KE-C04-L1", "KE", "HOUSE", "IN", [8, 12]),
                    _leaf("SA-KE-C04-L2", "KE", "RELATIVE_HOUSE", "IN", [8, 12], ref="SA"),
                ]
            },
            outcomes=[
                _out("SA-KE-C04-O1", "SA-KE-C04", "longevity_risk", "fear_premature_death", "CAUTION", "Period of heightened fear/vulnerability (classical phrasing: fear of premature death)", "अकाल मृत्यु का भय (सावधानी का समय)", []),
                _out("SA-KE-C04-O2", "SA-KE-C04", "health", "fever_dysentery_wounds", "CAUTION", "Coarse food, cold fever, dysentery and wounds", "कठोर भोजन, शीत ज्वर, पेचिश और घाव", []),
                _out("SA-KE-C04-O3", "SA-KE-C04", "legal_disputes", "danger_from_thieves", "CAUTION", "Danger from thieves", "चोरों से भय", []),
                _out("SA-KE-C04-O4", "SA-KE-C04", "family", "separation_spouse_children", "CAUTION", "Separation from wife and children", "पत्नी और सन्तान से वियोग", ["relationship_difficulties"]),
            ],
            source_notes="Ch. 57 v.20-21: Ketu in 8th or 12th from Lagna or from Saturn.",
        ),
        _clause(
            clause_id="SA-KE-C05",
            parent_passage=p,
            chapter=57,
            verse_start=22,
            verse_end=23,
            md="SA",
            ad="KE",
            conditions={
                "all": [
                    _leaf("SA-KE-C05-L1", "KE", "HOUSE", "IN", [2, 7]),
                ]
            },
            outcomes=[
                _out("SA-KE-C05-O1", "SA-KE-C05", "health", "physical_distress", "CAUTION", "Physical distress when Ketu is placed in 2nd or 7th house", "द्वितीय या सप्तम भाव में केतु होने पर शारीरिक कष्ट", []),
            ],
            source_notes="Ch. 57 v.22-23 explicitly specifies occupancy in 2nd or 7th house (not lordship, since Ketu owns no signs in standard Parashari).",
            remedy={
                "en": "Giving a goat in charity to obtain relief and regain enjoyments.",
                "hi": "कष्ट निवारण और सुख प्राप्ति हेतु बकरे का दान।",
            },
        ),
    ]
    return _make_file("SA_KE", p, 57, 16, 23, clauses)


def _build_venus() -> dict[str, Any]:
    p = "BPHS-057-SA-VE"
    clauses = [
        _clause(
            clause_id="SA-VE-C01",
            parent_passage=p,
            chapter=57,
            verse_start=24,
            verse_end=27,
            md="SA",
            ad="VE",
            conditions={
                "all": [
                    _leaf("SA-VE-C01-L1", "VE", "HOUSE", "IN", [1, 4, 5, 7, 9, 10, 11]),
                    _leaf("SA-VE-C01-L2", "VE", "BENEFIC_INFLUENCE", "IS", True),
                ]
            },
            outcomes=[
                _out("SA-VE-C01-O1", "SA-VE-C01", "marriage", "marriage_event", "SUPPORT", "Marriage", "विवाह योग", ["marriage_opportunity"]),
                _out("SA-VE-C01-O2", "SA-VE-C01", "children", "birth_of_son", "SUPPORT", "Birth of a son", "पुत्र प्राप्ति", []),
                _out("SA-VE-C01-O3", "SA-VE-C01", "finance", "wealth_gain", "SUPPORT", "Gain of wealth", "धन लाभ", ["financial_gain"]),
                _out("SA-VE-C01-O4", "SA-VE-C01", "health", "sound_health", "SUPPORT", "Sound health and well-being in the family", "उत्तम स्वास्थ्य और पारिवारिक कुशलता", []),
                _out("SA-VE-C01-O5", "SA-VE-C01", "public_status", "kingdom_honors", "SUPPORT", "Acquisition of a kingdom, honors and royal enjoyments", "राज्य प्राप्ति, सम्मान और राजकीय सुख", ["professional_recognition"]),
                _out("SA-VE-C01-O6", "SA-VE-C01", "property", "clothes_ornaments_conveyance", "SUPPORT", "Gain of clothes, ornaments, conveyance and desired objects", "वस्त्र, आभूषण, वाहन और इच्छित वस्तुओं की प्राप्ति", ["vehicle_acquisition"]),
            ],
            timing_notes="If Jupiter is favourable in transit during Venus AD: dawn of fortune and growth of property. If Saturn is favourable in transit: Raja Yoga or accomplishment of Yoga rites (Yoga Kriya Siddhi).",
            source_notes="Ch. 57 v.24-27: Venus in Kendra, Trikona, or 11th, associated with or aspected by benefics.",
            ambiguities=[
                "Conditional transit clauses for Jupiter and Saturn (v.26-27) require gochara/transit inputs not represented in natal chart facts.",
            ],
        ),
        _clause(
            clause_id="SA-VE-C02",
            parent_passage=p,
            chapter=57,
            verse_start=28,
            verse_end=29,
            md="SA",
            ad="VE",
            conditions={
                "any": [
                    _leaf("SA-VE-C02-L1", "VE", "DIGNITY", "IS", "DEBILITATED"),
                    _leaf("SA-VE-C02-L2", "VE", "COMBUST", "IS", True),
                    _leaf("SA-VE-C02-L3", "VE", "HOUSE", "IN", [6, 8, 12]),
                ]
            },
            outcomes=[
                _out("SA-VE-C02-O1", "SA-VE-C02", "marriage", "distress_to_wife", "CAUTION", "Distress to wife", "पत्नी को कष्ट", ["relationship_difficulties"]),
                _out("SA-VE-C02-O2", "SA-VE-C02", "career", "loss_of_position", "CAUTION", "Loss of position", "पद हानि", ["career_setbacks"]),
                _out("SA-VE-C02-O3", "SA-VE-C02", "health", "mental_agony", "CAUTION", "Mental agony", "मानसिक व्यथा", []),
                _out("SA-VE-C02-O4", "SA-VE-C02", "relationships", "quarrels_with_kin", "CAUTION", "Quarrels with close relations", "निकट सम्बन्धियों से कलह", ["relationship_difficulties"]),
            ],
            source_notes="Ch. 57 v.28-29: Venus debilitated, combust, or in 6th, 8th, or 12th.",
        ),
        _clause(
            clause_id="SA-VE-C03",
            parent_passage=p,
            chapter=57,
            verse_start=30,
            verse_end=31,
            md="SA",
            ad="VE",
            conditions={
                "all": [
                    _leaf("SA-VE-C03-L1", "VE", "RELATIVE_HOUSE", "IN", [1, 4, 7, 9, 10, 11], ref="SA"),
                ]
            },
            outcomes=[
                _out("SA-VE-C03-O1", "SA-VE-C03", "public_status", "ambitions_fulfilled", "SUPPORT", "Fulfillment of ambitions by beneficence of the king", "राजा की कृपा से अभिलाषाओं की पूर्ति", ["professional_recognition"]),
                _out("SA-VE-C03-O2", "SA-VE-C03", "spiritual_growth", "shastras_vedanta_rites", "SUPPORT", "Charities, religious rites, study of Shastras, poetry, Vedanta and listening to Puranas", "दान, धार्मिक कर्म, शास्त्र अध्ययन, काव्य, वेदान्त और पुराण श्रवण", ["spiritual_development"]),
                _out("SA-VE-C03-O3", "SA-VE-C03", "family", "spouse_children_happiness", "SUPPORT", "Happiness from wife and children", "पत्नी और सन्तान से सुख", []),
            ],
            source_notes="Ch. 57 v.30-31: Venus in 9th, 11th, or Kendra from Saturn.",
        ),
        _clause(
            clause_id="SA-VE-C04",
            parent_passage=p,
            chapter=57,
            verse_start=32,
            verse_end=34,
            md="SA",
            ad="VE",
            conditions={
                "all": [
                    _leaf("SA-VE-C04-L1", "VE", "RELATIVE_HOUSE", "IN", [6, 8, 12], ref="SA"),
                ]
            },
            outcomes=[
                _out("SA-VE-C04-O1", "SA-VE-C04", "health", "eye_dental_heart_arm_trouble", "CAUTION", "Eye trouble, fevers, dental problems, heart disease and pain in arms", "नेत्र रोग, ज्वर, दन्त रोग, हृदय रोग और भुजाओं में पीड़ा", []),
                _out("SA-VE-C04-O2", "SA-VE-C04", "health", "drowning_or_fall_risk", "CAUTION", "Danger from drowning or falling from a tree", "जल में डूबने या वृक्ष से गिरने का भय", []),
                _out("SA-VE-C04-O3", "SA-VE-C04", "relationships", "loss_conduct_antagonism", "CAUTION", "Loss of good conduct and antagonism with government officials and brothers", "सदाचार हानि तथा राज्याधिकारियों और भाइयों से विरोध", ["relationship_difficulties"]),
            ],
            source_notes="Ch. 57 v.32-34: Venus in 6th, 8th, or 12th from Saturn.",
        ),
        _clause(
            clause_id="SA-VE-C05",
            parent_passage=p,
            chapter=57,
            verse_start=35,
            verse_end=36,
            md="SA",
            ad="VE",
            conditions={
                "any": [
                    _leaf("SA-VE-C05-L1", "VE", "OWNS_HOUSE", "IN", [2, 7]),
                ]
            },
            outcomes=[
                _out("SA-VE-C05-O1", "SA-VE-C05", "health", "physical_distress", "CAUTION", "Physical distress when Venus is 2nd or 7th lord", "द्वितीय या सप्तमेश शुक्र होने पर शारीरिक कष्ट", []),
            ],
            source_notes="Ch. 57 v.35-36.",
            remedy={
                "en": "Durga Saptashati Path and giving a cow or female buffalo in charity.",
                "hi": "दुर्गा सप्तशती पाठ और गाय अथवा भैंस का दान।",
            },
        ),
    ]
    return _make_file("SA_VE", p, 57, 24, 36, clauses)


def _build_sun() -> dict[str, Any]:
    p = "BPHS-057-SA-SU"
    clauses = [
        _clause(
            clause_id="SA-SU-C01",
            parent_passage=p,
            chapter=57,
            verse_start=37,
            verse_end=38,
            md="SA",
            ad="SU",
            conditions={
                "any": [
                    _leaf("SA-SU-C01-L1", "SU", "DIGNITY", "IN", ["EXALTED", "OWN"]),
                    _leaf("SA-SU-C01-L2", "SU", "CONJUNCT_HOUSE_LORD", "IS", True, house=9),
                    {
                        "all": [
                            _leaf("SA-SU-C01-L3", "SU", "HOUSE", "IN", [1, 4, 5, 7, 9, 10]),
                            _leaf("SA-SU-C01-L4", "SU", "BENEFIC_INFLUENCE", "IS", True),
                        ]
                    },
                ]
            },
            outcomes=[
                _out("SA-SU-C01-O1", "SA-SU-C01", "career", "good_employer_relations", "SUPPORT", "Good relations with employer", "नियोक्ता से मधुर सम्बन्ध", ["professional_recognition"]),
                _out("SA-SU-C01-O2", "SA-SU-C01", "family", "family_and_children_happiness", "SUPPORT", "Well-being in the family and happiness from children", "परिवार में कुशलता और सन्तान सुख", []),
                _out("SA-SU-C01-O3", "SA-SU-C01", "property", "conveyances_and_cattle", "SUPPORT", "Gain of conveyances and cattle", "वाहन और पशुधन की प्राप्ति", ["vehicle_acquisition"]),
            ],
            source_notes="Ch. 57 v.37-38: Sun exalted, own sign, associated with 9th lord, or in Kendra/Trikona with benefic association or aspect.",
        ),
        _clause(
            clause_id="SA-SU-C02",
            parent_passage=p,
            chapter=57,
            verse_start=39,
            verse_end=41,
            md="SA",
            ad="SU",
            conditions={
                "any": [
                    _leaf("SA-SU-C02-L1", "SU", "HOUSE", "IN", [8, 12]),
                    _leaf("SA-SU-C02-L2", "SU", "RELATIVE_HOUSE", "IN", [8, 12], ref="SA"),
                ]
            },
            outcomes=[
                _out("SA-SU-C02-O1", "SA-SU-C02", "health", "heart_fever_mental_agony", "CAUTION", "Heart disease, fevers, fears and mental agony", "हृदय रोग, ज्वर, भय और मानसिक व्यथा", []),
                _out("SA-SU-C02-O2", "SA-SU-C02", "public_status", "defamation_loss_position", "CAUTION", "Defamation and loss of position", "अपयश और पद हानि", ["career_setbacks"]),
                _out("SA-SU-C02-O3", "SA-SU-C02", "family", "separation_loss_kin", "CAUTION", "Separation from close relatives and loss of kinsmen", "निकट परिजनों से वियोग और बन्धु हानि", ["relationship_difficulties"]),
                _out("SA-SU-C02-O4", "SA-SU-C02", "business", "industrial_obstacles", "CAUTION", "Obstacles in industrial ventures and loss of dear articles", "उद्योगों में बाधाएँ और प्रिय वस्तुओं की हानि", ["financial_pressure"]),
            ],
            source_notes="Ch. 57 v.39-41: Sun in 8th or 12th from Lagna or from Saturn.",
        ),
        _clause(
            clause_id="SA-SU-C03",
            parent_passage=p,
            chapter=57,
            verse_start=42,
            verse_end=42,
            md="SA",
            ad="SU",
            conditions={
                "any": [
                    _leaf("SA-SU-C03-L1", "SU", "OWNS_HOUSE", "IN", [2, 7]),
                ]
            },
            outcomes=[
                _out("SA-SU-C03-O1", "SA-SU-C03", "health", "physical_distress", "CAUTION", "Physical distress when Sun is 2nd or 7th lord", "द्वितीय या सप्तमेश सूर्य होने पर शारीरिक कष्ट", []),
            ],
            source_notes="Ch. 57 v.42.",
            remedy={
                "en": "Worship of the Sun.",
                "hi": "सूर्य उपासना।",
            },
        ),
    ]
    return _make_file("SA_SU", p, 57, 37, 42, clauses)


def _build_moon() -> dict[str, Any]:
    p = "BPHS-057-SA-MO"
    clauses = [
        _clause(
            clause_id="SA-MO-C01",
            parent_passage=p,
            chapter=57,
            verse_start=43,
            verse_end=45,
            md="SA",
            ad="MO",
            conditions={
                "any": [
                    _leaf("SA-MO-C01-L1", "MO", "WANING", "IS", False),
                    _leaf("SA-MO-C01-L2", "MO", "DIGNITY", "IN", ["EXALTED", "OWN"]),
                    _leaf("SA-MO-C01-L3", "MO", "RELATIVE_HOUSE", "IN", [1, 4, 5, 7, 9, 10, 11], ref="SA"),
                    _leaf("SA-MO-C01-L4", "MO", "ASPECTED_BY_BENEFIC", "IS", True),
                ]
            },
            outcomes=[
                _out("SA-MO-C01-O1", "SA-MO-C01", "property", "conveyances_garments_ornaments", "SUPPORT", "Gains of conveyance, garments and ornaments", "वाहन, वस्त्र और आभूषणों की प्राप्ति", ["vehicle_acquisition"]),
                _out("SA-MO-C01-O2", "SA-MO-C01", "general", "fortune_enjoyments", "SUPPORT", "Improvement of fortune and enjoyments", "भाग्योदय और सुख-भोग", []),
                _out("SA-MO-C01-O3", "SA-MO-C01", "family", "brothers_and_parental_homes", "SUPPORT", "Care of brothers and happiness in maternal and paternal homes", "भाइयों का पालन तथा मातृ-पितृ कुल में सुख", []),
                _out("SA-MO-C01-O4", "SA-MO-C01", "property", "cattle_wealth", "SUPPORT", "Increase in cattle wealth", "पशुधन वृद्धि", []),
            ],
            source_notes="Ch. 57 v.43-45: Moon full, exalted, own sign, in Kendra/Trikona/11th from Saturn, or aspected by benefics.",
            ambiguities=[
                "Full Moon is approximated by waxing lunar phase (WANING=false) because exact opposition threshold is not specified.",
            ],
        ),
        _clause(
            clause_id="SA-MO-C02",
            parent_passage=p,
            chapter=57,
            verse_start=46,
            verse_end=48,
            md="SA",
            ad="MO",
            conditions={
                "any": [
                    _leaf("SA-MO-C02-L1", "MO", "WANING", "IS", True),
                    _leaf("SA-MO-C02-L2", "MO", "CONJUNCTION", "IN", ["SU", "MA", "SA", "RA", "KE"]),
                    _leaf("SA-MO-C02-L3", "MO", "ASPECTED_BY_MALEFIC", "IS", True),
                    _leaf("SA-MO-C02-L4", "MO", "DIGNITY", "IS", "DEBILITATED"),
                    _leaf("SA-MO-C02-L5", "MO", "NAVAMSHA_SIGN", "IN", [1, 5, 8, 10, 11]),
                    _leaf("SA-MO-C02-L6", "MO", "SIGN", "IN", [1, 5, 8, 10, 11]),
                ]
            },
            outcomes=[
                _out("SA-MO-C02-O1", "SA-MO-C02", "health", "distress_wrath_medicines", "CAUTION", "Great distress, wrath, irregular meals and administration of medicines", "महाकष्ट, क्रोध, अनियमित भोजन और औषधि सेवन", []),
                _out("SA-MO-C02-O2", "SA-MO-C02", "family", "separation_parents_child_health", "CAUTION", "Separation from parents and ill health of children", "माता-पिता से वियोग और सन्तान का अस्वस्थ होना", ["family_responsibilities"]),
                _out("SA-MO-C02-O3", "SA-MO-C02", "business", "business_losses", "CAUTION", "Losses in business", "व्यवसाय में हानि", ["financial_pressure"]),
            ],
            timing_notes="Commencement brings good effects and some gain of wealth (see SA-MO-C03).",
            source_notes="Ch. 57 v.46-48: waning Moon, malefic conjunction/aspect, debilitation, malefic Navamsha or malefic Rashi (Aries/Leo/Scorpio/Capricorn/Aquarius).",
            ambiguities=[
                "Signs of natural malefics (Mars, Sun, Saturn) are encoded as [1, 5, 8, 10, 11]; Gemini/Virgo ruled by afflicted Mercury are excluded.",
            ],
        ),
        _clause(
            clause_id="SA-MO-C03",
            parent_passage=p,
            chapter=57,
            verse_start=46,
            verse_end=48,
            md="SA",
            ad="MO",
            conditions={
                "any": [
                    _leaf("SA-MO-C03-L1", "MO", "WANING", "IS", True),
                    _leaf("SA-MO-C03-L2", "MO", "CONJUNCTION", "IN", ["SU", "MA", "SA", "RA", "KE"]),
                    _leaf("SA-MO-C03-L3", "MO", "ASPECTED_BY_MALEFIC", "IS", True),
                    _leaf("SA-MO-C03-L4", "MO", "DIGNITY", "IS", "DEBILITATED"),
                    _leaf("SA-MO-C03-L5", "MO", "NAVAMSHA_SIGN", "IN", [1, 5, 8, 10, 11]),
                    _leaf("SA-MO-C03-L6", "MO", "SIGN", "IN", [1, 5, 8, 10, 11]),
                ]
            },
            outcomes=[
                _out("SA-MO-C03-O1", "SA-MO-C03", "finance", "early_wealth_gain", "SUPPORT", "Good effects and some gain of wealth at commencement of the Antardasha", "अन्तर्दशा के प्रारम्भ में शुभ फल और कुछ धन लाभ", ["financial_gain"]),
            ],
            timing_notes="Applies strictly at the commencement of the afflicted Moon Antardasha.",
            source_notes="Ch. 57 v.46-48 final sentence.",
        ),
        _clause(
            clause_id="SA-MO-C04",
            parent_passage=p,
            chapter=57,
            verse_start=49,
            verse_end=50,
            md="SA",
            ad="MO",
            conditions={
                "all": [
                    _leaf("SA-MO-C04-L1", "MO", "RELATIVE_HOUSE", "IN", [1, 4, 5, 7, 9, 10, 11], ref="SA"),
                ]
            },
            outcomes=[
                _out("SA-MO-C04-O1", "SA-MO-C04", "property", "conveyances_garments", "SUPPORT", "Enjoyment of conveyances and garments", "वाहन और वस्त्र सुख", ["vehicle_acquisition"]),
                _out("SA-MO-C04-O2", "SA-MO-C04", "family", "happiness_kin_parents_employer", "SUPPORT", "Happiness from kinsmen, parents, wife and employer", "परिजन, माता-पिता, पत्नी और नियोक्ता से सुख", []),
            ],
            source_notes="Ch. 57 v.49-50: Moon in Kendra, Trikona, or 11th from Saturn.",
        ),
        _clause(
            clause_id="SA-MO-C05",
            parent_passage=p,
            chapter=57,
            verse_start=51,
            verse_end=52,
            md="SA",
            ad="MO",
            conditions={
                "all": [
                    _leaf("SA-MO-C05-L1", "MO", "STRENGTH", "IS", "WEAK"),
                    _leaf("SA-MO-C05-L2", "MO", "RELATIVE_HOUSE", "IN", [6, 8, 12], ref="SA"),
                ]
            },
            outcomes=[
                _out("SA-MO-C05-O1", "SA-MO-C05", "health", "sleepiness_lethargy", "CAUTION", "Sleepiness and lethargy", "निद्राधिक्य और आलस्य", []),
                _out("SA-MO-C05-O2", "SA-MO-C05", "career", "loss_position_enjoyments", "CAUTION", "Loss of position and loss of enjoyments", "पद हानि और सुख हानि", ["career_setbacks"]),
                _out("SA-MO-C05-O3", "SA-MO-C05", "relationships", "enemies_kin_antagonism", "CAUTION", "Increase in enemies and antagonism with kinsmen", "शत्रु वृद्धि और परिजनों से विरोध", ["relationship_difficulties"]),
            ],
            source_notes="Ch. 57 v.51-52: Moon weak and in 6th, 8th, or 12th from Saturn.",
        ),
        _clause(
            clause_id="SA-MO-C06",
            parent_passage=p,
            chapter=57,
            verse_start=53,
            verse_end=54,
            md="SA",
            ad="MO",
            conditions={
                "any": [
                    _leaf("SA-MO-C06-L1", "MO", "OWNS_HOUSE", "IN", [2, 7]),
                ]
            },
            outcomes=[
                _out("SA-MO-C06-O1", "SA-MO-C06", "health", "lethargy_physical_distress", "CAUTION", "Lethargy and physical distress when Moon is 2nd or 7th lord", "द्वितीय या सप्तमेश चन्द्र होने पर आलस्य और शारीरिक कष्ट", []),
            ],
            source_notes="Ch. 57 v.53-54.",
            remedy={
                "en": "Havan and giving jaggery, ghee, rice mixed with curd, and a cow or female buffalo in charity.",
                "hi": "हवन तथा गुड़, घी, दही मिश्रित चावल और गाय अथवा भैंस का दान।",
            },
        ),
    ]
    return _make_file("SA_MO", p, 57, 43, 54, clauses)


def _build_mars() -> dict[str, Any]:
    p = "BPHS-057-SA-MA"
    clauses = [
        _clause(
            clause_id="SA-MA-C01",
            parent_passage=p,
            chapter=57,
            verse_start=55,
            verse_end=57,
            md="SA",
            ad="MA",
            conditions={
                "any": [
                    _leaf("SA-MA-C01-L1", "MA", "DIGNITY", "IN", ["EXALTED", "OWN"]),
                    _leaf("SA-MA-C01-L2", "MA", "CONJUNCT_HOUSE_LORD", "IS", True, house=1),
                    _leaf("SA-MA-C01-L3", "MA", "CONJUNCTION", "IN", ["SA"]),
                ]
            },
            outcomes=[
                _out("SA-MA-C01-O1", "SA-MA-C01", "finance", "wealth_enjoyments", "SUPPORT", "Enjoyments and gain of wealth from the very commencement", "प्रारम्भ से ही सुख-भोग और धन लाभ", ["financial_gain"]),
                _out("SA-MA-C01-O2", "SA-MA-C01", "career", "commander_reverence", "SUPPORT", "Reverence from the king and position of Commander of the Army", "राजा से सम्मान और सेनापति पद", ["promotion"]),
                _out("SA-MA-C01-O3", "SA-MA-C01", "property", "conveyances_clothes_house", "SUPPORT", "Conveyances, clothes, ornaments, agricultural/cattle wealth and construction of a new house", "वाहन, वस्त्र, आभूषण, कृषि-पशुधन और नवीन गृह निर्माण", ["property_acquisition", "vehicle_acquisition"]),
                _out("SA-MA-C01-O4", "SA-MA-C01", "family", "happiness_to_kinsmen", "SUPPORT", "Happiness to kinsmen", "परिजनों को सुख", []),
            ],
            timing_notes="Results are derived from the very commencement of the Mars Antardasha.",
            source_notes="Ch. 57 v.55-57: Mars exalted, own sign, associated with Lagna lord, or with Saturn.",
        ),
        _clause(
            clause_id="SA-MA-C02",
            parent_passage=p,
            chapter=57,
            verse_start=58,
            verse_end=60,
            md="SA",
            ad="MA",
            conditions={
                "all": [
                    {
                        "any": [
                            _leaf("SA-MA-C02-L1", "MA", "DIGNITY", "IS", "DEBILITATED"),
                            _leaf("SA-MA-C02-L2", "MA", "COMBUST", "IS", True),
                            _leaf("SA-MA-C02-L3", "MA", "HOUSE", "IN", [8, 12]),
                        ]
                    },
                    {
                        "any": [
                            _leaf("SA-MA-C02-L4", "MA", "CONJUNCTION", "IN", ["SU", "SA", "RA", "KE"]),
                            _leaf("SA-MA-C02-L5", "MA", "ASPECTED_BY_MALEFIC", "IS", True),
                        ]
                    },
                ]
            },
            outcomes=[
                _out("SA-MA-C02-O1", "SA-MA-C02", "finance", "wealth_loss_expenditure", "CAUTION", "Loss of wealth and unnecessary expenditure", "धन हानि और अनावश्यक व्यय", ["financial_pressure"]),
                _out("SA-MA-C02-O2", "SA-MA-C02", "health", "wounds_gout_snakes", "CAUTION", "Wounds, snakes, weapons, gout and coarse food", "घाव, सर्प, शस्त्र, वातरोग और कठोर भोजन", []),
                _out("SA-MA-C02-O3", "SA-MA-C02", "family", "distress_father_brothers_kin", "CAUTION", "Distress to father and brothers, quarrels with copartners and loss of kinsmen", "पिता-भाइयों को कष्ट, साझेदारों से विवाद और बन्धु हानि", ["relationship_difficulties"]),
                _out("SA-MA-C02-O4", "SA-MA-C02", "foreign_travel", "going_abroad", "CAUTION", "Going away to foreign lands", "विदेश गमन", ["foreign_travel"]),
            ],
            source_notes="Ch. 57 v.58-60: Mars debilitated, combust, or in 8th/12th, and associated with or aspected by malefics.",
            ambiguities=[
                "Whether malefic conjunction/aspect modifies all three base conditions (debilitation, combust, 8th/12th) or only 8th/12th is ambiguous in English syntax.",
            ],
        ),
        _clause(
            clause_id="SA-MA-C03",
            parent_passage=p,
            chapter=57,
            verse_start=61,
            verse_end=62,
            md="SA",
            ad="MA",
            conditions={
                "any": [
                    _leaf("SA-MA-C03-L1", "MA", "HOUSE", "IS", 2),
                    _leaf("SA-MA-C03-L2", "MA", "OWNS_HOUSE", "IN", [7, 8]),
                ]
            },
            outcomes=[
                _out("SA-MA-C03-O1", "SA-MA-C03", "longevity_risk", "distress_dependence_maraka", "CAUTION", "Great distress, dependence on others and fear of premature death", "महाकष्ट, पराधीनता और अकाल मृत्यु का भय", []),
            ],
            source_notes="Ch. 57 v.61-62 explicitly says: 'if Mars is in 2nd, or, if Mars is 7th's, or 8th's Lord.'",
            remedy={
                "en": "Performance of Havan and giving a bull in charity.",
                "hi": "हवन और बैल का दान।",
            },
        ),
    ]
    return _make_file("SA_MA", p, 57, 55, 62, clauses)


def _build_rahu() -> dict[str, Any]:
    p = "BPHS-057-SA-RA"
    clauses = [
        _clause(
            clause_id="SA-RA-C01",
            parent_passage=p,
            chapter=57,
            verse_start=63,
            verse_end=64,
            md="SA",
            ad="RA",
            conditions={
                "not": {
                    "any": [
                        _leaf("SA-RA-C01-L1", "RA", "DIGNITY", "IN", ["EXALTED", "OWN"]),
                        _leaf("SA-RA-C01-L2", "RA", "HOUSE", "IN", [1, 4, 5, 7, 9, 10, 11]),
                        _leaf("SA-RA-C01-L3", "RA", "CONJUNCT_HOUSE_LORD", "IS", True, house=1),
                        _leaf("SA-RA-C01-L4", "RA", "CONJUNCT_WITH_FUNCTIONAL_YOGAKARAKA", "IS", True),
                    ]
                }
            },
            outcomes=[
                _out("SA-RA-C01-O1", "SA-RA-C01", "relationships", "quarrels_discord_sons", "CAUTION", "Quarrels, antagonism with sons and discord with close relations", "कलह, पुत्रों से विरोध और परिजनों से मनमुटाव", ["relationship_difficulties"]),
                _out("SA-RA-C01-O2", "SA-RA-C01", "health", "agony_diseases", "CAUTION", "Mental agony, physical distress and danger from diseases", "मानसिक व्यथा, शारीरिक कष्ट और रोग भय", []),
                _out("SA-RA-C01-O3", "SA-RA-C01", "finance", "unnecessary_expenditure_property_loss", "CAUTION", "Unnecessary expenditure and loss of house and agricultural lands", "अनावश्यक व्यय तथा गृह और कृषि भूमि की हानि", ["financial_pressure"]),
                _out("SA-RA-C01-O4", "SA-RA-C01", "public_status", "danger_from_govt", "CAUTION", "Danger from the government", "शासन से भय", ["career_setbacks"]),
                _out("SA-RA-C01-O5", "SA-RA-C01", "foreign_travel", "foreign_journeys", "CAUTION", "Foreign journeys", "विदेश यात्राएँ", ["foreign_travel"]),
            ],
            source_notes="Ch. 57 v.63-64: if Rahu is NOT in exaltation or any other auspicious position.",
            ambiguities=[
                "'Any other auspicious position' is open-ended in the source; negated against exaltation/own, Kendra/Trikona/11th, Lagna-lord conjunction, and Yogakaraka conjunction.",
            ],
        ),
        _clause(
            clause_id="SA-RA-C02",
            parent_passage=p,
            chapter=57,
            verse_start=65,
            verse_end=67,
            md="SA",
            ad="RA",
            conditions={
                "any": [
                    _leaf("SA-RA-C02-L1", "RA", "CONJUNCT_HOUSE_LORD", "IS", True, house=1),
                    _leaf("SA-RA-C02-L2", "RA", "CONJUNCT_WITH_FUNCTIONAL_YOGAKARAKA", "IS", True),
                    _leaf("SA-RA-C02-L3", "RA", "DIGNITY", "IN", ["EXALTED", "OWN"]),
                    _leaf("SA-RA-C02-L4", "RA", "HOUSE", "IN", [1, 4, 7, 10, 11]),
                    _leaf("SA-RA-C02-L5", "RA", "RELATIVE_HOUSE", "IN", [1, 4, 7, 10, 11], ref="SA"),
                ]
            },
            outcomes=[
                _out("SA-RA-C02-O1", "SA-RA-C02", "finance", "wealth_agriculture_cattle", "SUPPORT", "Enjoyment, wealth, agricultural production and cattle wealth at commencement", "प्रारम्भ में सुख-भोग, धन, कृषि उत्पादन और पशुधन वृद्धि", ["financial_gain"]),
                _out("SA-RA-C02-O2", "SA-RA-C02", "spiritual_growth", "devotion_pilgrimage", "SUPPORT", "Devotion to deities/Brahmins, pilgrimage and family well-being at commencement", "प्रारम्भ में देव-ब्राह्मण भक्ति, तीर्थयात्रा और पारिवारिक कुशलता", ["spiritual_development"]),
                _out("SA-RA-C02-O3", "SA-RA-C02", "public_status", "cordiality_king_friends", "SUPPORT", "Cordiality with king and happiness from friends in the middle portion", "मध्य भाग में राजा से सौहार्द और मित्रों से सुख", ["professional_recognition"]),
            ],
            timing_notes="Commencement: enjoyment, wealth, agriculture, devotion, pilgrimage, cattle, family well-being. Middle portion: cordiality with king and happiness from friends.",
            source_notes="Ch. 57 v.65-67: Rahu with Lagna lord/Yogakaraka, exalted/own sign, or Kendra/11th from Lagna or Saturn.",
        ),
        _clause(
            clause_id="SA-RA-C03",
            parent_passage=p,
            chapter=57,
            verse_start=68,
            verse_end=68,
            md="SA",
            ad="RA",
            conditions={
                "all": [
                    _leaf("SA-RA-C03-L1", "RA", "SIGN", "IN", [1, 2, 4, 6, 9, 12]),
                ]
            },
            outcomes=[
                _out("SA-RA-C03-O1", "SA-RA-C03", "property", "elephants_clothes", "SUPPORT", "Acquisition of elephants and valuable clothes", "हाथी और मूल्यवान वस्त्रों की प्राप्ति", ["vehicle_acquisition"]),
                _out("SA-RA-C03-O2", "SA-RA-C03", "public_status", "opulence_royal_cordiality", "SUPPORT", "Opulence, glory and cordial relations with the king", "ऐश्वर्य, गौरव और राजा से सौहार्दपूर्ण सम्बन्ध", ["professional_recognition"]),
            ],
            source_notes="Ch. 57 v.68: Rahu in Aries (1), Taurus (2), Cancer (4), Virgo (6), Sagittarius (9), or Pisces (12).",
        ),
        _clause(
            clause_id="SA-RA-C04",
            parent_passage=p,
            chapter=57,
            verse_start=69,
            verse_end=70,
            md="SA",
            ad="RA",
            conditions={
                "any": [
                    _leaf("SA-RA-C04-L1", "RA", "CONJUNCT_HOUSE_LORD", "IS", True, house=2),
                    _leaf("SA-RA-C04-L2", "RA", "CONJUNCT_HOUSE_LORD", "IS", True, house=7),
                ]
            },
            outcomes=[
                _out("SA-RA-C04-O1", "SA-RA-C04", "health", "physical_distress", "CAUTION", "Physical distress when Rahu is associated with 2nd or 7th lord", "द्वितीयेश या सप्तमेश से युत राहु होने पर शारीरिक कष्ट", []),
            ],
            source_notes="Ch. 57 v.69-70.",
            remedy={
                "en": "Mrityunjaya Japa and giving a goat in charity.",
                "hi": "महामृत्युंजय जप और बकरे का दान।",
            },
        ),
    ]
    return _make_file("SA_RA", p, 57, 63, 70, clauses)


def _build_jupiter() -> dict[str, Any]:
    p = "BPHS-057-SA-JU"
    clauses = [
        _clause(
            clause_id="SA-JU-C01",
            parent_passage=p,
            chapter=57,
            verse_start=71,
            verse_end=73,
            md="SA",
            ad="JU",
            conditions={
                "any": [
                    _leaf("SA-JU-C01-L1", "JU", "HOUSE", "IN", [1, 4, 5, 7, 9, 10]),
                    _leaf("SA-JU-C01-L2", "JU", "CONJUNCT_HOUSE_LORD", "IS", True, house=1),
                    _leaf("SA-JU-C01-L3", "JU", "DIGNITY", "IN", ["OWN", "EXALTED"]),
                ]
            },
            outcomes=[
                _out("SA-JU-C01-O1", "SA-JU-C01", "general", "all_round_success", "SUPPORT", "All-round success and well-being in the family", "सर्वत्र सफलता और पारिवारिक कुशलता", []),
                _out("SA-JU-C01-O2", "SA-JU-C01", "property", "conveyances_ornaments_clothes", "SUPPORT", "Conveyances, ornaments and clothes by royal beneficence", "राजकृपा से वाहन, आभूषण और वस्त्र प्राप्ति", ["vehicle_acquisition"]),
                _out("SA-JU-C01-O3", "SA-JU-C01", "spiritual_growth", "devotion_learned_company", "SUPPORT", "Reverence, devotion to deities and preceptor, association with learned men", "सम्मान, देव-गुरु भक्ति और विद्वानों की संगति", ["spiritual_development"]),
                _out("SA-JU-C01-O4", "SA-JU-C01", "family", "spouse_children_happiness", "SUPPORT", "Happiness from wife and children", "पत्नी और सन्तान से सुख", []),
            ],
            source_notes="Ch. 57 v.71-73: Jupiter in Kendra or Trikona, associated with Lagna lord, or in own/exaltation Rashi.",
        ),
        _clause(
            clause_id="SA-JU-C02",
            parent_passage=p,
            chapter=57,
            verse_start=74,
            verse_end=75,
            md="SA",
            ad="JU",
            conditions={
                "any": [
                    _leaf("SA-JU-C02-L1", "JU", "DIGNITY", "IS", "DEBILITATED"),
                    _leaf("SA-JU-C02-L2", "JU", "CONJUNCTION", "IN", ["SU", "MA", "SA", "RA", "KE"]),
                    _leaf("SA-JU-C02-L3", "JU", "HOUSE", "IN", [3, 6, 12]),
                ]
            },
            outcomes=[
                _out("SA-JU-C02-O1", "SA-JU-C02", "family", "loss_near_relations", "CAUTION", "Loss/death of near relations", "निकट परिजनों की हानि/वियोग", ["family_responsibilities"]),
                _out("SA-JU-C02-O2", "SA-JU-C02", "finance", "wealth_loss_project_failure", "CAUTION", "Loss of wealth and failure in projects", "धन हानि और कार्यों में विफलता", ["financial_pressure", "career_setbacks"]),
                _out("SA-JU-C02-O3", "SA-JU-C02", "public_status", "govt_antagonism", "CAUTION", "Antagonism with government officials", "राज्याधिकारियों से विरोध", ["career_setbacks"]),
                _out("SA-JU-C02-O4", "SA-JU-C02", "foreign_travel", "foreign_journeys", "CAUTION", "Journeys to foreign lands", "विदेश यात्राएँ", ["foreign_travel"]),
                _out("SA-JU-C02-O5", "SA-JU-C02", "health", "severe_skin_disease", "CAUTION", "Affliction with diseases such as leprosy etc.", "कुष्ठ आदि रोगों की आशंका", []),
            ],
            source_notes="Ch. 57 v.74-75: Jupiter debilitated, associated with malefics, or in 6th, 3rd, or 12th.",
            ambiguities=[
                "Verbatim Santhanam PDF prints '6th, 3rd, or 12th' (NOT 8th); preserved faithfully pending Sanskrit edition comparison.",
            ],
        ),
        _clause(
            clause_id="SA-JU-C03",
            parent_passage=p,
            chapter=57,
            verse_start=76,
            verse_end=78,
            md="SA",
            ad="JU",
            conditions={
                "all": [
                    _leaf("SA-JU-C03-L1", "JU", "RELATIVE_HOUSE", "IN", [1, 2, 4, 5, 7, 9, 10, 11], ref="SA"),
                ]
            },
            outcomes=[
                _out("SA-JU-C03-O1", "SA-JU-C03", "public_status", "opulence_fame_royal_gains", "SUPPORT", "Opulence, glory, name and fame, and gains through the king", "ऐश्वर्य, गौरव, यश और राजा द्वारा लाभ", ["professional_recognition", "financial_gain"]),
                _out("SA-JU-C03-O2", "SA-JU-C03", "family", "happiness_to_wife", "SUPPORT", "Happiness to wife and comforts of good food and clothes", "पत्नी सुख तथा उत्तम भोजन और वस्त्र", []),
                _out("SA-JU-C03-O3", "SA-JU-C03", "spiritual_growth", "vedas_vedanta_sacrifices", "SUPPORT", "Religious-mindedness, interest in Vedas/Vedanta, sacrifices and grain charity", "धर्मपरायणता, वेद-वेदान्त में रुचि, यज्ञ और अन्न दान", ["spiritual_development"]),
            ],
            source_notes="Ch. 57 v.76-78: Jupiter in 5th, 9th, 11th, 2nd, or Kendra from Saturn.",
        ),
        _clause(
            clause_id="SA-JU-C04",
            parent_passage=p,
            chapter=57,
            verse_start=79,
            verse_end=80,
            md="SA",
            ad="JU",
            conditions={
                "all": [
                    _leaf("SA-JU-C04-L1", "JU", "STRENGTH", "IS", "WEAK"),
                    _leaf("SA-JU-C04-L2", "JU", "RELATIVE_HOUSE", "IN", [6, 8, 12], ref="SA"),
                ]
            },
            outcomes=[
                _out("SA-JU-C04-O1", "SA-JU-C04", "relationships", "kin_antagonism_quarrels", "CAUTION", "Antagonism with kinsmen, mental agony and quarrels", "परिजनों से विरोध, मानसिक व्यथा और कलह", ["relationship_difficulties"]),
                _out("SA-JU-C04-O2", "SA-JU-C04", "career", "loss_position_ventures", "CAUTION", "Loss of position and losses in ventures", "पद हानि और उद्यमों में हानि", ["career_setbacks"]),
                _out("SA-JU-C04-O3", "SA-JU-C04", "legal_disputes", "fines_imprisonment", "CAUTION", "Wealth loss from government fines/penalties and imprisonment", "राजकीय दण्ड से धन हानि और कारावास की आशंका", ["financial_pressure"]),
                _out("SA-JU-C04-O4", "SA-JU-C04", "family", "distress_wife_son", "CAUTION", "Distress to wife and son", "पत्नी और पुत्र को कष्ट", []),
            ],
            source_notes="Ch. 57 v.79-80: Jupiter weak and in 6th, 8th, or 12th from Saturn.",
        ),
        _clause(
            clause_id="SA-JU-C05",
            parent_passage=p,
            chapter=57,
            verse_start=81,
            verse_end=82,
            md="SA",
            ad="JU",
            conditions={
                "any": [
                    _leaf("SA-JU-C05-L1", "JU", "OWNS_HOUSE", "IN", [2, 7]),
                ]
            },
            outcomes=[
                _out("SA-JU-C05-O1", "SA-JU-C05", "longevity_risk", "maraka_distress", "CAUTION", "Physical distress, agony and heightened risk to native or family member (classical maraka phrasing)", "शारीरिक कष्ट, व्यथा और स्वयं या परिवार के सदस्य के लिए सावधानी का समय", []),
            ],
            source_notes="Ch. 57 v.81-82.",
            remedy={
                "en": "Recitation of Shiva Sahasranam and giving gold in charity.",
                "hi": "शिव सहस्रनाम का पाठ और स्वर्ण दान।",
            },
        ),
    ]
    return _make_file("SA_JU", p, 57, 71, 82, clauses)


def build_all() -> dict[str, dict[str, Any]]:
    return {
        "saturn_md.json": _build_md(),
        "saturn_saturn.json": _build_saturn(),
        "saturn_mercury.json": _build_mercury(),
        "saturn_ketu.json": _build_ketu(),
        "saturn_venus.json": _build_venus(),
        "saturn_sun.json": _build_sun(),
        "saturn_moon.json": _build_moon(),
        "saturn_mars.json": _build_mars(),
        "saturn_rahu.json": _build_rahu(),
        "saturn_jupiter.json": _build_jupiter(),
    }


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    files = build_all()
    total_clauses = 0
    total_outcomes = 0
    for name, payload in files.items():
        path = OUT_DIR / name
        path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        cl = payload["clauses"]
        total_clauses += len(cl)
        total_outcomes += sum(len(c["outcomes"]) for c in cl)
    print(f"Wrote {len(files)} files, {total_clauses} clauses, {total_outcomes} outcomes to {OUT_DIR}")


if __name__ == "__main__":
    main()
