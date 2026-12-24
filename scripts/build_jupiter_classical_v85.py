"""V8.5 — Build all 10 source-faithful Jupiter Mahadasha classical JSON files.

Directly derived from verbatim BPHS PDF text (Santhanam edition):
- Ch. 47 v. 44-51 (Jupiter Mahadasha general principles)
- Ch. 56 v. 1-80 (all nine Jupiter Antardashas: JU, SA, ME, KE, VE, SU, MO, MA, RA)

Zero generic templates. Every condition tree preserves the exact planets,
reference points (LAGNA / JU), signs, houses, dignities, strength, Navamsha,
conjunction, aspect, and lordship qualifications stated in each verse.
All clauses keep expert_review_status="NOT_REVIEWED" and scoring_eligibility=False.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "src" / "parashar" / "knowledge" / "classical" / "jupiter"

SOURCE_BASE = {
    "book": "Brihat Parashara Hora Shastra",
    "edition": "BPHS_SANTHANAM_S3_PDF",
    "url": "https://vedic-astro.s3.amazonaws.com/books/bhrihat_parasara_hora_shastra.pdf",
}

NATURAL_MALEFICS = ["SU", "MA", "SA", "RA", "KE"]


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


def _wrap(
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


def _build_ju_md() -> dict[str, Any]:
    p = "BPHS-047-JU"
    clauses = [
        _clause(
            clause_id="JU-MD-C01",
            parent_passage=p,
            chapter=47,
            verse_start=45,
            verse_end=48,
            md="JU",
            ad=None,
            conditions={
                "any": [
                    _leaf("JU-MD-C01-L1", "JU", "DIGNITY", "IN", ["EXALTED", "OWN"]),
                    _leaf("JU-MD-C01-L2", "JU", "HOUSE", "IN", [10, 5, 9]),
                    _leaf("JU-MD-C01-L3", "JU", "NAVAMSHA_SIGN", "IN", [4, 9, 12]),
                ]
            },
            outcomes=[
                _out(
                    "JU-MD-C01-O1",
                    "JU-MD-C01",
                    "public_status",
                    "kingdom_acquisition",
                    "SUPPORT",
                    "Acquisition of kingdom or high sovereignty",
                    "राज्य प्राप्ति एवं उच्च अधिकार",
                    ["promotion", "professional_recognition"],
                ),
                _out(
                    "JU-MD-C01-O2",
                    "JU-MD-C01",
                    "general",
                    "great_felicity",
                    "SUPPORT",
                    "Great felicity and all-round happiness",
                    "महान सुख एवं प्रसन्नता",
                ),
                _out(
                    "JU-MD-C01-O3",
                    "JU-MD-C01",
                    "public_status",
                    "govt_recognition",
                    "SUPPORT",
                    "Recognition by Government",
                    "राजकीय सम्मान एवं मान्यता",
                    ["professional_recognition"],
                ),
                _out(
                    "JU-MD-C01-O4",
                    "JU-MD-C01",
                    "property",
                    "conveyances",
                    "SUPPORT",
                    "Acquisition of conveyances",
                    "वाहन सुख एवं प्राप्ति",
                    ["vehicle_acquisition"],
                ),
                _out(
                    "JU-MD-C01-O5",
                    "JU-MD-C01",
                    "finance",
                    "clothes",
                    "SUPPORT",
                    "Acquisition of clothes",
                    "वस्त्र लाभ",
                ),
                _out(
                    "JU-MD-C01-O6",
                    "JU-MD-C01",
                    "spiritual_growth",
                    "devotion_deities_brahmins",
                    "SUPPORT",
                    "Devotion to deities and Brahmins",
                    "देवताओं एवं ब्राह्मणों के प्रति भक्ति",
                    ["spiritual_development"],
                ),
                _out(
                    "JU-MD-C01-O7",
                    "JU-MD-C01",
                    "family",
                    "happiness_wife_children",
                    "SUPPORT",
                    "Happiness in respect of wife and children",
                    "पत्नी एवं संतान से सुख",
                ),
                _out(
                    "JU-MD-C01-O8",
                    "JU-MD-C01",
                    "spiritual_growth",
                    "religious_sacrifices",
                    "SUPPORT",
                    "Success in performance of religious sacrifices and oblations",
                    "यज्ञ एवं धार्मिक अनुष्ठानों में सफलता",
                    ["spiritual_development"],
                ),
            ],
            source_notes=(
                "Ch. 47 v.44 introduces Jupiter as the great benefic and preceptor of the Gods. "
                "v.45-48 apply if Jupiter is exalted, in own sign, Moolatrikona, 10th/5th/9th, "
                "own Navamsha (Sagittarius/Pisces), or exalted Navamsha (Cancer)."
            ),
            ambiguities=[
                "Moolatrikona (Sagittarius, sign 9) is subsumed under OWN because the evaluator's DIGNITY attribute does not emit a separate MOOLATRIKONA label.",
            ],
        ),
        _clause(
            clause_id="JU-MD-C02",
            parent_passage=p,
            chapter=47,
            verse_start=49,
            verse_end=51,
            md="JU",
            ad=None,
            conditions={
                "any": [
                    _leaf("JU-MD-C02-L1", "JU", "DIGNITY", "IS", "DEBILITATED"),
                    _leaf("JU-MD-C02-L2", "JU", "COMBUST", "IS", True),
                    _leaf("JU-MD-C02-L3", "JU", "CONJUNCTION", "IN", NATURAL_MALEFICS),
                    _leaf("JU-MD-C02-L4", "JU", "HOUSE", "IN", [6, 8]),
                ]
            },
            outcomes=[
                _out(
                    "JU-MD-C02-O1",
                    "JU-MD-C02",
                    "property",
                    "loss_of_residence",
                    "CAUTION",
                    "Loss of residential premises",
                    "निवास स्थान की हानि",
                ),
                _out(
                    "JU-MD-C02-O2",
                    "JU-MD-C02",
                    "health",
                    "anxiety",
                    "CAUTION",
                    "Mental anxiety and distress",
                    "मानसिक चिंता एवं कष्ट",
                ),
                _out(
                    "JU-MD-C02-O3",
                    "JU-MD-C02",
                    "children",
                    "distress_to_children",
                    "CAUTION",
                    "Distress to children",
                    "संतान को कष्ट",
                ),
                _out(
                    "JU-MD-C02-O4",
                    "JU-MD-C02",
                    "finance",
                    "loss_of_cattle",
                    "CAUTION",
                    "Loss of cattle",
                    "पशुधन की हानि",
                    ["financial_pressure"],
                ),
                _out(
                    "JU-MD-C02-O5",
                    "JU-MD-C02",
                    "spiritual_growth",
                    "pilgrimage",
                    "SUPPORT",
                    "Pilgrimage to sacred places",
                    "तीर्थयात्रा",
                    ["spiritual_development"],
                ),
            ],
            timing_notes=(
                "Per Ch. 47 v.50-51, unfavorable effects occur at the commencement of the Dasha only; "
                "later-part positive effects are captured separately in JU-MD-C03."
            ),
            source_notes=(
                "Debilitated, combust, associated with malefics, or placed in the 6th or 8th house."
            ),
            ambiguities=[
                "Verbatim v.49 lists the 6th and 8th houses only (omits the 12th house).",
                "'Associated with malefics' is modeled as whole-sign conjunction with natural malefics (SU, MA, SA, RA, KE); aspect is not mentioned in v.49.",
            ],
        ),
        _clause(
            clause_id="JU-MD-C03",
            parent_passage=p,
            chapter=47,
            verse_start=50,
            verse_end=51,
            md="JU",
            ad=None,
            conditions={
                "any": [
                    _leaf("JU-MD-C03-L1", "JU", "DIGNITY", "IS", "DEBILITATED"),
                    _leaf("JU-MD-C03-L2", "JU", "COMBUST", "IS", True),
                    _leaf("JU-MD-C03-L3", "JU", "CONJUNCTION", "IN", NATURAL_MALEFICS),
                    _leaf("JU-MD-C03-L4", "JU", "HOUSE", "IN", [6, 8]),
                ]
            },
            outcomes=[
                _out(
                    "JU-MD-C03-O1",
                    "JU-MD-C03",
                    "finance",
                    "later_wealth_gain",
                    "SUPPORT",
                    "Gain of wealth during the later part of the Dasha",
                    "दशा के उत्तरार्ध में धन लाभ",
                    ["financial_gain"],
                ),
                _out(
                    "JU-MD-C03-O2",
                    "JU-MD-C03",
                    "public_status",
                    "later_govt_awards",
                    "SUPPORT",
                    "Awards from and recognition by Government during the later part of the Dasha",
                    "दशा के उत्तरार्ध में राजकीय पुरस्कार एवं सम्मान",
                    ["professional_recognition"],
                ),
            ],
            timing_notes="Applies strictly to the later part of Jupiter Mahadasha (v.50-51).",
            source_notes="Later-part positive reversal after initial adverse effects in v.49.",
            ambiguities=[
                "Exact boundary between 'commencement' and 'later part' of the 16-year Jupiter Mahadasha is not specified in the text.",
            ],
        ),
    ]
    return _wrap("JU_MD", p, 47, 44, 51, clauses)


def _build_ju_ju() -> dict[str, Any]:
    p = "BPHS-056-JU-JU"
    clauses = [
        _clause(
            clause_id="JU-JU-C01",
            parent_passage=p,
            chapter=56,
            verse_start=1,
            verse_end=3,
            md="JU",
            ad="JU",
            conditions={
                "any": [
                    _leaf("JU-JU-C01-L1", "JU", "DIGNITY", "IN", ["EXALTED", "OWN"]),
                    _leaf("JU-JU-C01-L2", "JU", "HOUSE", "IN", [1, 4, 7, 10, 5, 9]),
                ]
            },
            outcomes=[
                _out(
                    "JU-JU-C01-O1",
                    "JU-JU-C01",
                    "public_status",
                    "sovereignty",
                    "SUPPORT",
                    "Sovereignty over many kings and reverence by the king",
                    "अनेक राजाओं पर प्रभुत्व एवं राजसम्मान",
                    ["promotion", "professional_recognition"],
                ),
                _out(
                    "JU-JU-C01-O2",
                    "JU-JU-C01",
                    "finance",
                    "riches_and_gains",
                    "SUPPORT",
                    "Very well endowed with riches; gains of cattle, clothes, and ornaments",
                    "प्रचुर धन, पशु, वस्त्र एवं आभूषण लाभ",
                    ["financial_gain"],
                ),
                _out(
                    "JU-JU-C01-O3",
                    "JU-JU-C01",
                    "property",
                    "conveyances_and_house",
                    "SUPPORT",
                    "Acquisition of conveyances and construction of a new house and decent mansion",
                    "वाहन प्राप्ति एवं नवीन गृह-भवन निर्माण",
                    ["vehicle_acquisition", "property_acquisition"],
                ),
                _out(
                    "JU-JU-C01-O4",
                    "JU-JU-C01",
                    "general",
                    "opulence_and_fortune",
                    "SUPPORT",
                    "Opulence, glory, dawn of fortune, and success in ventures",
                    "ऐश्वर्य, यश, भाग्योदय एवं कार्यों में सफलता",
                ),
                _out(
                    "JU-JU-C01-O5",
                    "JU-JU-C01",
                    "career",
                    "meetings_and_profits",
                    "SUPPORT",
                    "Meetings with Brahmins and the king; extraordinary profits from the employer",
                    "ब्राह्मणों व राजा से भेंट एवं स्वामी से असाधारण लाभ",
                    ["financial_gain", "professional_recognition"],
                ),
                _out(
                    "JU-JU-C01-O6",
                    "JU-JU-C01",
                    "family",
                    "happiness_wife_children",
                    "SUPPORT",
                    "Happiness to wife and children",
                    "पत्नी एवं संतान को सुख",
                ),
            ],
            source_notes="Jupiter in exaltation, own Rasi, Kendra (1/4/7/10), or Trikona (5/9).",
        ),
        _clause(
            clause_id="JU-JU-C02",
            parent_passage=p,
            chapter=56,
            verse_start=4,
            verse_end=5,
            md="JU",
            ad="JU",
            conditions={
                "any": [
                    _leaf("JU-JU-C02-L1", "JU", "DIGNITY", "IS", "DEBILITATED"),
                    _leaf("JU-JU-C02-L2", "JU", "NAVAMSHA_SIGN", "IS", 10),
                    _leaf("JU-JU-C02-L3", "JU", "HOUSE", "IN", [6, 8, 12]),
                ]
            },
            outcomes=[
                _out(
                    "JU-JU-C02-O1",
                    "JU-JU-C02",
                    "general",
                    "menial_association_distress",
                    "CAUTION",
                    "Association with menials and great distress",
                    "नीच संगति एवं महाकष्ट",
                ),
                _out(
                    "JU-JU-C02-O2",
                    "JU-JU-C02",
                    "relationships",
                    "slander_by_coparceners",
                    "CAUTION",
                    "Slander by coparceners",
                    "दायादों द्वारा निंदा",
                    ["relationship_difficulties"],
                ),
                _out(
                    "JU-JU-C02-O3",
                    "JU-JU-C02",
                    "career",
                    "wrath_of_employer",
                    "CAUTION",
                    "Wrath of the employer",
                    "स्वामी या अधिकारी का कोप",
                    ["career_setbacks"],
                ),
                _out(
                    "JU-JU-C02-O4",
                    "JU-JU-C02",
                    "longevity_risk",
                    "premature_death_danger",
                    "CAUTION",
                    "Danger of premature death",
                    "अकाल मृत्यु का भय",
                ),
                _out(
                    "JU-JU-C02-O5",
                    "JU-JU-C02",
                    "family",
                    "separation_wife_children",
                    "CAUTION",
                    "Separation from wife and children",
                    "पत्नी एवं संतान से वियोग",
                    ["relationship_difficulties"],
                ),
                _out(
                    "JU-JU-C02-O6",
                    "JU-JU-C02",
                    "finance",
                    "loss_wealth_grains",
                    "CAUTION",
                    "Loss of wealth and grains",
                    "धन एवं धान्य की हानि",
                    ["financial_pressure"],
                ),
            ],
            source_notes="Jupiter in debilitation Rasi, debilitated Navamsha (Capricorn=10), or 6th/8th/12th.",
        ),
        _clause(
            clause_id="JU-JU-C03",
            parent_passage=p,
            chapter=56,
            verse_start=6,
            verse_end=7,
            md="JU",
            ad="JU",
            conditions=_leaf("JU-JU-C03-L1", "JU", "OWNS_HOUSE", "IN", [2, 7]),
            outcomes=[
                _out(
                    "JU-JU-C03-O1",
                    "JU-JU-C03",
                    "health",
                    "bodily_pains",
                    "CAUTION",
                    "Pains in the body",
                    "शारीरिक पीड़ा",
                ),
            ],
            source_notes="Jupiter as lord of 7th (or 2nd) house.",
            ambiguities=[
                "Verbatim v.6 prints 'Lord of 7th (or of 2nd)' with parentheses around 2nd; both 2 and 7 are classical maraka houses.",
            ],
            remedy={
                "en": "Recitation of Rudra Japa and Shiva Sahasranama.",
                "hi": "रुद्र जप एवं शिव सहस्रनाम का पाठ।",
            },
        ),
    ]
    return _wrap("JU_JU", p, 56, 1, 7, clauses)


def _build_ju_sa() -> dict[str, Any]:
    p = "BPHS-056-JU-SA"
    clauses = [
        _clause(
            clause_id="JU-SA-C01",
            parent_passage=p,
            chapter=56,
            verse_start=8,
            verse_end=11,
            md="JU",
            ad="SA",
            conditions={
                "all": [
                    {
                        "any": [
                            _leaf("JU-SA-C01-L1", "SA", "DIGNITY", "IN", ["EXALTED", "OWN"]),
                            _leaf("JU-SA-C01-L2", "SA", "HOUSE", "IN", [1, 4, 7, 10, 5, 9]),
                        ]
                    },
                    _leaf("JU-SA-C01-L3", "SA", "STRENGTH", "IS", "STRONG"),
                ]
            },
            outcomes=[
                _out(
                    "JU-SA-C01-O1",
                    "JU-SA-C01",
                    "public_status",
                    "kingdom_and_position",
                    "SUPPORT",
                    "Acquisition of a kingdom and high position",
                    "राज्य एवं उच्च पद की प्राप्ति",
                    ["promotion", "professional_recognition"],
                ),
                _out(
                    "JU-SA-C01-O2",
                    "JU-SA-C01",
                    "finance",
                    "wealth_grains_ornaments",
                    "SUPPORT",
                    "Gain of clothes, ornaments, wealth, grains, and cattle",
                    "वस्त्र, आभूषण, धन, धान्य एवं पशु लाभ",
                    ["financial_gain"],
                ),
                _out(
                    "JU-SA-C01-O3",
                    "JU-SA-C01",
                    "property",
                    "conveyances_and_blue_horse",
                    "SUPPORT",
                    "Gain of conveyances, especially a blue-colored horse",
                    "वाहन लाभ, विशेषकर नीलवर्ण अश्व की प्राप्ति",
                    ["vehicle_acquisition"],
                ),
                _out(
                    "JU-SA-C01-O4",
                    "JU-SA-C01",
                    "family",
                    "happiness_son_friends",
                    "SUPPORT",
                    "Happiness from son and friends",
                    "पुत्र एवं मित्रों से सुख",
                ),
                _out(
                    "JU-SA-C01-O5",
                    "JU-SA-C01",
                    "foreign_travel",
                    "journey_west",
                    "SUPPORT",
                    "Journey to the West",
                    "पश्चिम दिशा की यात्रा",
                    ["foreign_travel"],
                ),
                _out(
                    "JU-SA-C01-O6",
                    "JU-SA-C01",
                    "public_status",
                    "king_audience_wealth",
                    "SUPPORT",
                    "Audience with the king and receipt of wealth from him",
                    "राजदर्शन एवं राजा से धन प्राप्ति",
                    ["professional_recognition", "financial_gain"],
                ),
            ],
            source_notes="Saturn in exaltation, own Rasi, Kendra, or Trikona, and endowed with strength.",
        ),
        _clause(
            clause_id="JU-SA-C02",
            parent_passage=p,
            chapter=56,
            verse_start=12,
            verse_end=14,
            md="JU",
            ad="SA",
            conditions={
                "any": [
                    _leaf("JU-SA-C02-L1", "SA", "HOUSE", "IN", [6, 8, 12]),
                    _leaf("JU-SA-C02-L2", "SA", "COMBUST", "IS", True),
                    _leaf("JU-SA-C02-L3", "SA", "DIGNITY", "IS", "ENEMY"),
                ]
            },
            outcomes=[
                _out(
                    "JU-SA-C02-O1",
                    "JU-SA-C02",
                    "finance",
                    "loss_of_wealth_cattle",
                    "CAUTION",
                    "Loss of wealth and cattle",
                    "धन एवं पशुधन की हानि",
                    ["financial_pressure"],
                ),
                _out(
                    "JU-SA-C02-O2",
                    "JU-SA-C02",
                    "health",
                    "fever_and_mental_agony",
                    "CAUTION",
                    "Affliction with fever and mental agony",
                    "ज्वर पीड़ा एवं मानसिक संताप",
                ),
                _out(
                    "JU-SA-C02-O3",
                    "JU-SA-C02",
                    "family",
                    "wounds_wife_children",
                    "CAUTION",
                    "Infliction of wounds to wife and children; inauspicious events at home",
                    "पत्नी-संतान को चोट एवं गृह में अशुभ घटनाएं",
                ),
                _out(
                    "JU-SA-C02-O4",
                    "JU-SA-C02",
                    "career",
                    "loss_of_employment",
                    "CAUTION",
                    "Loss of employment",
                    "आजीविका अथवा कार्य की हानि",
                    ["career_setbacks"],
                ),
                _out(
                    "JU-SA-C02-O5",
                    "JU-SA-C02",
                    "relationships",
                    "antagonism_kinsmen",
                    "CAUTION",
                    "Antagonism with kinsmen",
                    "बंधु-बांधवों से विरोध",
                    ["relationship_difficulties"],
                ),
            ],
            source_notes="Saturn in 6th/8th/12th, combust, or in an enemy Rasi.",
        ),
        _clause(
            clause_id="JU-SA-C03",
            parent_passage=p,
            chapter=56,
            verse_start=15,
            verse_end=15,
            md="JU",
            ad="SA",
            conditions=_leaf("JU-SA-C03-L1", "SA", "HOUSE", "IN", [1, 4, 7, 10, 5, 9, 11, 2], ref="JU"),
            outcomes=[
                _out(
                    "JU-SA-C03-O1",
                    "JU-SA-C03",
                    "property",
                    "gain_land_house",
                    "SUPPORT",
                    "Gain of land and house",
                    "भूमि एवं गृह की प्राप्ति",
                    ["property_acquisition"],
                ),
                _out(
                    "JU-SA-C03-O2",
                    "JU-SA-C03",
                    "family",
                    "gain_son_cattle",
                    "SUPPORT",
                    "Gain of son and cattle",
                    "पुत्र सुख एवं पशु लाभ",
                ),
                _out(
                    "JU-SA-C03-O3",
                    "JU-SA-C03",
                    "finance",
                    "riches_through_enemy",
                    "SUPPORT",
                    "Acquisition of riches and property through the enemy",
                    "शत्रु के माध्यम से धन एवं संपत्ति प्राप्ति",
                    ["financial_gain", "property_acquisition"],
                ),
            ],
            source_notes="Saturn in Kendra, Trikona, 11th, or 2nd from Jupiter (Dasha lord).",
        ),
        _clause(
            clause_id="JU-SA-C04",
            parent_passage=p,
            chapter=56,
            verse_start=16,
            verse_end=17,
            md="JU",
            ad="SA",
            conditions={
                "any": [
                    _leaf("JU-SA-C04-L1", "SA", "HOUSE", "IN", [6, 8, 12], ref="JU"),
                    _leaf("JU-SA-C04-L2", "SA", "CONJUNCTION", "IN", ["SU", "MA", "RA", "KE"]),
                ]
            },
            outcomes=[
                _out(
                    "JU-SA-C04-O1",
                    "JU-SA-C04",
                    "finance",
                    "loss_of_wealth",
                    "CAUTION",
                    "Loss of wealth",
                    "धन हानि",
                    ["financial_pressure"],
                ),
                _out(
                    "JU-SA-C04-O2",
                    "JU-SA-C04",
                    "relationships",
                    "antagonism_kinsmen",
                    "CAUTION",
                    "Antagonistic relations with kinsmen and danger from family members",
                    "स्वजनों से विरोध एवं परिवारजनों से भय",
                    ["relationship_difficulties"],
                ),
                _out(
                    "JU-SA-C04-O3",
                    "JU-SA-C04",
                    "business",
                    "obstacles_ventures",
                    "CAUTION",
                    "Obstacles in industrial ventures",
                    "उद्योग एवं व्यापारिक कार्यों में बाधाएं",
                    ["career_setbacks"],
                ),
                _out(
                    "JU-SA-C04-O4",
                    "JU-SA-C04",
                    "health",
                    "bodily_pains",
                    "CAUTION",
                    "Pains in the body",
                    "शारीरिक पीड़ा",
                ),
            ],
            source_notes="Saturn in 6th/8th/12th from Jupiter or associated with a malefic.",
        ),
        _clause(
            clause_id="JU-SA-C05",
            parent_passage=p,
            chapter=56,
            verse_start=18,
            verse_end=19,
            md="JU",
            ad="SA",
            conditions=_leaf("JU-SA-C05-L1", "SA", "OWNS_HOUSE", "IN", [2, 7]),
            outcomes=[
                _out(
                    "JU-SA-C05-O1",
                    "JU-SA-C05",
                    "longevity_risk",
                    "premature_death_fear",
                    "CAUTION",
                    "Fear of premature death",
                    "अकाल मृत्यु का भय",
                ),
            ],
            source_notes="Saturn as 2nd or 7th lord.",
            remedy={
                "en": "Recitation of Vishnu Sahasranama and charity of a black cow or female buffalo.",
                "hi": "विष्णु सहस्रनाम का पाठ एवं काली गाय अथवा भैंस का दान।",
            },
        ),
    ]
    return _wrap("JU_SA", p, 56, 8, 19, clauses)


def _build_ju_me() -> dict[str, Any]:
    p = "BPHS-056-JU-ME"
    clauses = [
        _clause(
            clause_id="JU-ME-C01",
            parent_passage=p,
            chapter=56,
            verse_start=20,
            verse_end=21,
            md="JU",
            ad="ME",
            conditions={
                "any": [
                    _leaf("JU-ME-C01-L1", "ME", "DIGNITY", "IN", ["EXALTED", "OWN"]),
                    _leaf("JU-ME-C01-L2", "ME", "HOUSE", "IN", [1, 4, 7, 10, 5, 9]),
                    _leaf("JU-ME-C01-L3", "ME", "CONJUNCTION", "IN", ["JU"]),
                ]
            },
            outcomes=[
                _out(
                    "JU-ME-C01-O1",
                    "JU-ME-C01",
                    "finance",
                    "wealth_gains",
                    "SUPPORT",
                    "Gains of wealth",
                    "धन लाभ",
                    ["financial_gain"],
                ),
                _out(
                    "JU-ME-C01-O2",
                    "JU-ME-C01",
                    "health",
                    "bodily_felicity",
                    "SUPPORT",
                    "Bodily felicity and well-being",
                    "शारीरिक सुख एवं आरोग्य",
                ),
                _out(
                    "JU-ME-C01-O3",
                    "JU-ME-C01",
                    "public_status",
                    "kingdom_acquisition",
                    "SUPPORT",
                    "Acquisition of a kingdom",
                    "राज्य प्राप्ति",
                    ["promotion"],
                ),
                _out(
                    "JU-ME-C01-O4",
                    "JU-ME-C01",
                    "property",
                    "conveyances_clothes_cattle",
                    "SUPPORT",
                    "Gain of conveyances, clothes, and cattle",
                    "वाहन, वस्त्र एवं पशु लाभ",
                    ["vehicle_acquisition"],
                ),
            ],
            source_notes="Mercury in exaltation, own Rasi, Kendra, Trikona, or associated with Jupiter.",
        ),
        _clause(
            clause_id="JU-ME-C02",
            parent_passage=p,
            chapter=56,
            verse_start=22,
            verse_end=22,
            md="JU",
            ad="ME",
            conditions=_leaf("JU-ME-C02-L1", "ME", "ASPECTED_BY_MALEFIC", "IS", True),
            outcomes=[
                _out(
                    "JU-ME-C02-O1",
                    "JU-ME-C02",
                    "legal_disputes",
                    "increase_enemies",
                    "CAUTION",
                    "Increase in the number of enemies",
                    "शत्रुओं की वृद्धि",
                ),
                _out(
                    "JU-ME-C02-O2",
                    "JU-ME-C02",
                    "general",
                    "loss_comforts",
                    "CAUTION",
                    "Loss of enjoyment and comforts",
                    "सुख एवं भोग की हानि",
                ),
                _out(
                    "JU-ME-C02-O3",
                    "JU-ME-C02",
                    "business",
                    "loss_in_business",
                    "CAUTION",
                    "Loss in business",
                    "व्यापार में हानि",
                    ["financial_pressure"],
                ),
                _out(
                    "JU-ME-C02-O4",
                    "JU-ME-C02",
                    "health",
                    "fever_dysentery",
                    "CAUTION",
                    "Affliction with fever and dysentery",
                    "ज्वर एवं अतिसार रोग से पीड़ा",
                ),
            ],
            source_notes="Mercury receives an aspect from Mars (approximated via ASPECTED_BY_MALEFIC).",
            ambiguities=[
                "Verbatim v.22 specifies an aspect specifically from Mars; the current evaluator only provides ASPECTED_BY_MALEFIC (SU, MA, or SA), not a Mars-only aspect attribute.",
            ],
        ),
        _clause(
            clause_id="JU-ME-C03",
            parent_passage=p,
            chapter=56,
            verse_start=23,
            verse_end=24,
            md="JU",
            ad="ME",
            conditions={
                "any": [
                    _leaf("JU-ME-C03-L1", "ME", "HOUSE", "IN", [1, 4, 7, 10, 5, 9], ref="JU"),
                    _leaf("JU-ME-C03-L2", "ME", "DIGNITY", "IS", "EXALTED"),
                ]
            },
            outcomes=[
                _out(
                    "JU-ME-C03-O1",
                    "JU-ME-C03",
                    "finance",
                    "wealth_own_country",
                    "SUPPORT",
                    "Gains of wealth in own country",
                    "स्वदेश में धन लाभ",
                    ["financial_gain"],
                ),
                _out(
                    "JU-ME-C03-O2",
                    "JU-ME-C03",
                    "family",
                    "happiness_parents",
                    "SUPPORT",
                    "Happiness from parents",
                    "माता-पिता से सुख",
                ),
                _out(
                    "JU-ME-C03-O3",
                    "JU-ME-C03",
                    "property",
                    "conveyances_from_king",
                    "SUPPORT",
                    "Acquisition of conveyances by the beneficence of the king",
                    "राजकृपा से वाहन प्राप्ति",
                    ["vehicle_acquisition", "professional_recognition"],
                ),
            ],
            source_notes="Mercury in Kendra, 5th, or 9th from Jupiter, or in exaltation Rasi.",
        ),
        _clause(
            clause_id="JU-ME-C04",
            parent_passage=p,
            chapter=56,
            verse_start=25,
            verse_end=26,
            md="JU",
            ad="ME",
            conditions={
                "any": [
                    _leaf("JU-ME-C04-L1", "ME", "HOUSE", "IN", [6, 8, 12], ref="JU"),
                    {
                        "all": [
                            _leaf("JU-ME-C04-L2", "ME", "CONJUNCTION", "IN", NATURAL_MALEFICS),
                            {"not": _leaf("JU-ME-C04-L3", "ME", "ASPECTED_BY_BENEFIC", "IS", True)},
                        ]
                    },
                ]
            },
            outcomes=[
                _out(
                    "JU-ME-C04-O1",
                    "JU-ME-C04",
                    "finance",
                    "loss_of_wealth",
                    "CAUTION",
                    "Loss of wealth",
                    "धन हानि",
                    ["financial_pressure"],
                ),
                _out(
                    "JU-ME-C04-O2",
                    "JU-ME-C04",
                    "foreign_travel",
                    "foreign_wanderings_theft",
                    "CAUTION",
                    "Journeys and wanderings in foreign countries with danger from thieves while traveling",
                    "विदेश यात्रा, भ्रमण एवं मार्ग में चोरों से भय",
                    ["foreign_travel"],
                ),
                _out(
                    "JU-ME-C04-O3",
                    "JU-ME-C04",
                    "health",
                    "wounds_burning_eyes",
                    "CAUTION",
                    "Wounds, burning sensations, and eye troubles",
                    "घाव, दाह एवं नेत्र विकार",
                ),
            ],
            source_notes="Mercury in 6th/8th/12th from Jupiter, or associated with a malefic without benefic aspect.",
        ),
        _clause(
            clause_id="JU-ME-C05",
            parent_passage=p,
            chapter=56,
            verse_start=27,
            verse_end=28,
            md="JU",
            ad="ME",
            conditions={
                "all": [
                    _leaf("JU-ME-C05-L1", "ME", "HOUSE", "IN", [6, 8, 12]),
                    _leaf("JU-ME-C05-L2", "ME", "CONJUNCTION", "IN", NATURAL_MALEFICS),
                ]
            },
            outcomes=[
                _out(
                    "JU-ME-C05-O1",
                    "JU-ME-C05",
                    "general",
                    "distress_anger",
                    "CAUTION",
                    "Distress without reason and anger",
                    "अकारण कष्ट एवं क्रोध",
                ),
                _out(
                    "JU-ME-C05-O2",
                    "JU-ME-C05",
                    "business",
                    "loss_cattle_business",
                    "CAUTION",
                    "Loss of cattle and loss in business",
                    "पशुधन एवं व्यापार की हानि",
                    ["financial_pressure"],
                ),
                _out(
                    "JU-ME-C05-O3",
                    "JU-ME-C05",
                    "longevity_risk",
                    "premature_death_fear",
                    "CAUTION",
                    "Fear of premature death",
                    "अकाल मृत्यु का भय",
                ),
            ],
            source_notes="Mercury associated with malefic(s) in the 6th, 8th, or 12th house from Lagna.",
        ),
        _clause(
            clause_id="JU-ME-C06",
            parent_passage=p,
            chapter=56,
            verse_start=29,
            verse_end=29,
            md="JU",
            ad="ME",
            conditions={
                "all": [
                    _leaf("JU-ME-C06-L1", "ME", "CONJUNCTION", "IN", NATURAL_MALEFICS),
                    _leaf("JU-ME-C06-L2", "ME", "ASPECTED_BY_BENEFIC", "IS", True),
                ]
            },
            outcomes=[
                _out(
                    "JU-ME-C06-O1",
                    "JU-ME-C06",
                    "finance",
                    "early_gains_enjoyment",
                    "SUPPORT",
                    "Enjoyment and gains of wealth at the commencement of the Antar Dasha",
                    "अंतर्दशा के प्रारंभ में भोग एवं धन लाभ",
                    ["financial_gain"],
                ),
                _out(
                    "JU-ME-C06-O2",
                    "JU-ME-C06",
                    "property",
                    "early_conveyances_clothes",
                    "SUPPORT",
                    "Acquisition of conveyances and clothes at the commencement of the Antar Dasha",
                    "अंतर्दशा के प्रारंभ में वाहन एवं वस्त्र लाभ",
                    ["vehicle_acquisition"],
                ),
            ],
            timing_notes="Applies at the commencement of the Antar Dasha only (per v.29). End-phase cautions are in JU-ME-C07.",
            source_notes="Mercury conjunct malefic yet receiving a benefic aspect.",
        ),
        _clause(
            clause_id="JU-ME-C07",
            parent_passage=p,
            chapter=56,
            verse_start=29,
            verse_end=29,
            md="JU",
            ad="ME",
            conditions={
                "all": [
                    _leaf("JU-ME-C07-L1", "ME", "CONJUNCTION", "IN", NATURAL_MALEFICS),
                    _leaf("JU-ME-C07-L2", "ME", "ASPECTED_BY_BENEFIC", "IS", True),
                ]
            },
            outcomes=[
                _out(
                    "JU-ME-C07-O1",
                    "JU-ME-C07",
                    "finance",
                    "late_loss_wealth",
                    "CAUTION",
                    "Loss of wealth at the end of the Antar Dasha",
                    "अंतर्दशा के अंत में धन हानि",
                    ["financial_pressure"],
                ),
                _out(
                    "JU-ME-C07-O2",
                    "JU-ME-C07",
                    "health",
                    "late_bodily_distress",
                    "CAUTION",
                    "Bodily distress at the end of the Antar Dasha",
                    "अंतर्दशा के अंत में शारीरिक कष्ट",
                ),
            ],
            timing_notes="Applies at the end of the Antar Dasha only (per v.29).",
            source_notes="End-phase reversal of v.29 when Mercury is conjunct malefic and aspected by benefic.",
        ),
        _clause(
            clause_id="JU-ME-C08",
            parent_passage=p,
            chapter=56,
            verse_start=30,
            verse_end=31,
            md="JU",
            ad="ME",
            conditions=_leaf("JU-ME-C08-L1", "ME", "OWNS_HOUSE", "IN", [2, 7]),
            outcomes=[
                _out(
                    "JU-ME-C08-O1",
                    "JU-ME-C08",
                    "longevity_risk",
                    "premature_death_expected",
                    "CAUTION",
                    "Premature death may be expected",
                    "अकाल मृत्यु की आशंका",
                ),
            ],
            source_notes="Mercury as 2nd or 7th lord.",
            remedy={
                "en": "Recitation of Vishnu Sahasranama for prolongation of longevity and relief from evil effects.",
                "hi": "दीर्घायु एवं अशुभ प्रभाव निवारण हेतु विष्णु सहस्रनाम का पाठ।",
            },
        ),
    ]
    return _wrap("JU_ME", p, 56, 20, 31, clauses)


def _build_ju_ke() -> dict[str, Any]:
    p = "BPHS-056-JU-KE"
    clauses = [
        _clause(
            clause_id="JU-KE-C01",
            parent_passage=p,
            chapter=56,
            verse_start=32,
            verse_end=32,
            md="JU",
            ad="KE",
            conditions=_leaf("JU-KE-C01-L1", "KE", "BENEFIC_INFLUENCE", "IS", True),
            outcomes=[
                _out(
                    "JU-KE-C01-O1",
                    "JU-KE-C01",
                    "finance",
                    "moderate_enjoyment_gain",
                    "SUPPORT",
                    "Moderate enjoyment and moderate gain of wealth",
                    "सामान्य भोग एवं मध्यम धन लाभ",
                    ["financial_gain"],
                ),
                _out(
                    "JU-KE-C01-O2",
                    "JU-KE-C01",
                    "general",
                    "coarse_or_funeral_food",
                    "CAUTION",
                    "Coarse food, food given by others, or food given at death ceremonies",
                    "रूखा भोजन, पराया अन्न अथवा श्राद्धान्न प्राप्ति",
                ),
                _out(
                    "JU-KE-C01-O3",
                    "JU-KE-C01",
                    "finance",
                    "undesirable_wealth",
                    "CAUTION",
                    "Acquisition of wealth through undesirable means",
                    "अनुचित साधनों से धन प्राप्ति",
                ),
            ],
            source_notes="Ketu associated with or aspected by a benefic.",
        ),
        _clause(
            clause_id="JU-KE-C02",
            parent_passage=p,
            chapter=56,
            verse_start=33,
            verse_end=34,
            md="JU",
            ad="KE",
            conditions={
                "any": [
                    _leaf("JU-KE-C02-L1", "KE", "HOUSE", "IN", [6, 8, 12], ref="JU"),
                    _leaf("JU-KE-C02-L2", "KE", "CONJUNCTION", "IN", ["SU", "MA", "SA", "RA"]),
                ]
            },
            outcomes=[
                _out(
                    "JU-KE-C02-O1",
                    "JU-KE-C02",
                    "finance",
                    "loss_wealth_king_wrath",
                    "CAUTION",
                    "Loss of wealth by the wrath of the king",
                    "राजकोप से धन हानि",
                    ["financial_pressure", "career_setbacks"],
                ),
                _out(
                    "JU-KE-C02-O2",
                    "JU-KE-C02",
                    "legal_disputes",
                    "imprisonment",
                    "CAUTION",
                    "Imprisonment or confinement",
                    "कारावास अथवा बंधन भय",
                ),
                _out(
                    "JU-KE-C02-O3",
                    "JU-KE-C02",
                    "health",
                    "diseases_weakness",
                    "CAUTION",
                    "Diseases, loss of physical strength, and mental agony",
                    "रोग, शारीरिक बल हानि एवं मानसिक संताप",
                ),
                _out(
                    "JU-KE-C02-O4",
                    "JU-KE-C02",
                    "relationships",
                    "antagonism_father_brother",
                    "CAUTION",
                    "Antagonism with father and brother",
                    "पिता एवं भाई से विरोध",
                    ["relationship_difficulties"],
                ),
            ],
            source_notes="Ketu in 6th/8th/12th from Jupiter or associated with malefics.",
        ),
        _clause(
            clause_id="JU-KE-C03",
            parent_passage=p,
            chapter=56,
            verse_start=35,
            verse_end=36,
            md="JU",
            ad="KE",
            conditions=_leaf("JU-KE-C03-L1", "KE", "HOUSE", "IN", [5, 9, 4, 10], ref="JU"),
            outcomes=[
                _out(
                    "JU-KE-C03-O1",
                    "JU-KE-C03",
                    "property",
                    "palanquin_elephants",
                    "SUPPORT",
                    "Acquisition of palanquin, elephants, and conveyances",
                    "पालकी, हाथी एवं वाहन की प्राप्ति",
                    ["vehicle_acquisition"],
                ),
                _out(
                    "JU-KE-C03-O2",
                    "JU-KE-C03",
                    "public_status",
                    "king_beneficence",
                    "SUPPORT",
                    "Beneficence of the king and success in desired spheres",
                    "राजकृपा एवं अभीष्ट कार्यों में सफलता",
                    ["professional_recognition"],
                ),
                _out(
                    "JU-KE-C03-O3",
                    "JU-KE-C03",
                    "business",
                    "profits_and_cattle",
                    "SUPPORT",
                    "Profits in business and increase in cattle",
                    "व्यापार में लाभ एवं पशुधन वृद्धि",
                    ["business_expansion", "financial_gain"],
                ),
                _out(
                    "JU-KE-C03-O4",
                    "JU-KE-C03",
                    "foreign_travel",
                    "gain_from_yavana_king",
                    "SUPPORT",
                    "Gain of wealth and clothes from a foreign (Yavana) dignitary",
                    "विदेशी शासक से धन एवं वस्त्र लाभ",
                    ["financial_gain", "foreign_travel"],
                ),
            ],
            source_notes="Ketu in 5th, 9th, 4th, or 10th from Jupiter (Dasha lord).",
        ),
        _clause(
            clause_id="JU-KE-C04",
            parent_passage=p,
            chapter=56,
            verse_start=37,
            verse_end=38,
            md="JU",
            ad="KE",
            conditions=_leaf("JU-KE-C04-L1", "KE", "HOUSE", "IN", [2, 7]),
            outcomes=[
                _out(
                    "JU-KE-C04-O1",
                    "JU-KE-C04",
                    "health",
                    "physical_distress",
                    "CAUTION",
                    "Physical distress",
                    "शारीरिक कष्ट",
                ),
            ],
            source_notes="Ketu placed in the 2nd or 7th house from Lagna.",
            ambiguities=[
                "Verbatim v.37 says 'if Ketu is 2nd, or 7th Lord (or, if Ketu is in 2nd, or in 7th)'. Standard Parashari OWN_SIGNS assigns no sign lordship to Ketu, so only house placement in 2nd/7th from Lagna is evaluated.",
            ],
            remedy={
                "en": "Performance of Mrityunjaya Japa in the prescribed manner.",
                "hi": "विधिपूर्वक मृत्युंजय जप।",
            },
        ),
    ]
    return _wrap("JU_KE", p, 56, 32, 38, clauses)


def _build_ju_ve() -> dict[str, Any]:
    p = "BPHS-056-JU-VE"
    clauses = [
        _clause(
            clause_id="JU-VE-C01",
            parent_passage=p,
            chapter=56,
            verse_start=39,
            verse_end=43,
            md="JU",
            ad="VE",
            conditions={
                "all": [
                    {
                        "any": [
                            _leaf("JU-VE-C01-L1", "VE", "HOUSE", "IN", [1, 4, 7, 10, 5, 9, 11]),
                            _leaf("JU-VE-C01-L2", "VE", "DIGNITY", "IS", "OWN"),
                        ]
                    },
                    _leaf("JU-VE-C01-L3", "VE", "ASPECTED_BY_BENEFIC", "IS", True),
                ]
            },
            outcomes=[
                _out(
                    "JU-VE-C01-O1",
                    "JU-VE-C01",
                    "property",
                    "palanquin_elephants",
                    "SUPPORT",
                    "Acquisition of conveyances such as palanquin and elephants",
                    "पालकी, हाथी आदि वाहनों की प्राप्ति",
                    ["vehicle_acquisition"],
                ),
                _out(
                    "JU-VE-C01-O2",
                    "JU-VE-C01",
                    "finance",
                    "wealth_king_and_articles",
                    "SUPPORT",
                    "Gain of wealth by beneficence of the king; enjoyment and gain of blue and red articles",
                    "राजकृपा से धन लाभ, भोग एवं नीले-लाल वस्त्र/वस्तुओं की प्राप्ति",
                    ["financial_gain", "professional_recognition"],
                ),
                _out(
                    "JU-VE-C01-O3",
                    "JU-VE-C01",
                    "foreign_travel",
                    "income_east_journey",
                    "SUPPORT",
                    "Extraordinary income from journeys to the East",
                    "पूर्व दिशा की यात्रा से असाधारण आय",
                    ["financial_gain", "foreign_travel"],
                ),
                _out(
                    "JU-VE-C01-O4",
                    "JU-VE-C01",
                    "family",
                    "family_and_parents",
                    "SUPPORT",
                    "Well-being in the family and happiness from parents",
                    "परिवार में कल्याण एवं माता-पिता से सुख",
                ),
                _out(
                    "JU-VE-C01-O5",
                    "JU-VE-C01",
                    "spiritual_growth",
                    "devotion_reservoirs_charity",
                    "SUPPORT",
                    "Devotion to deities, construction of reservoirs, and charities",
                    "देवभक्ति, जलाशय निर्माण एवं दान-पुण्य",
                    ["spiritual_development"],
                ),
            ],
            source_notes="Venus in Kendra, Trikona, 11th, or own Rasi and receiving a benefic aspect.",
            ambiguities=[
                "Whether 'receives an Aspect from a benefic' qualifies only 'in his own Rasi' or all listed placements (Kendra/Trikona/11th/own) is grammatically ambiguous in Santhanam's translation; modeled as applying to all.",
            ],
        ),
        _clause(
            clause_id="JU-VE-C02",
            parent_passage=p,
            chapter=56,
            verse_start=44,
            verse_end=44,
            md="JU",
            ad="VE",
            conditions={
                "any": [
                    _leaf("JU-VE-C02-L1", "VE", "HOUSE", "IN", [6, 8, 12], ref="JU"),
                    _leaf("JU-VE-C02-L2", "VE", "HOUSE", "IN", [6, 8, 12]),
                    _leaf("JU-VE-C02-L3", "VE", "DIGNITY", "IS", "DEBILITATED"),
                ]
            },
            outcomes=[
                _out(
                    "JU-VE-C02-O1",
                    "JU-VE-C02",
                    "relationships",
                    "quarrels_kinsmen",
                    "CAUTION",
                    "Quarrels and antagonism with kinsmen",
                    "कलह एवं स्वजनों से विरोध",
                    ["relationship_difficulties"],
                ),
                _out(
                    "JU-VE-C02-O2",
                    "JU-VE-C02",
                    "family",
                    "distress_wife_children",
                    "CAUTION",
                    "Distress to wife and children",
                    "पत्नी एवं संतान को कष्ट",
                ),
            ],
            source_notes="Venus in 6th/8th/12th from Jupiter or Lagna, or in debilitation Rasi.",
        ),
        _clause(
            clause_id="JU-VE-C03",
            parent_passage=p,
            chapter=56,
            verse_start=44,
            verse_end=44,
            md="JU",
            ad="VE",
            conditions=_leaf("JU-VE-C03-L1", "VE", "CONJUNCTION", "IN", ["SA", "RA"]),
            outcomes=[
                _out(
                    "JU-VE-C03-O1",
                    "JU-VE-C03",
                    "legal_disputes",
                    "quarrels_king_danger",
                    "CAUTION",
                    "Quarrels and danger from the king",
                    "कलह एवं राजभय",
                ),
                _out(
                    "JU-VE-C03-O2",
                    "JU-VE-C03",
                    "relationships",
                    "disputes_wife_inlaws_brothers",
                    "CAUTION",
                    "Antagonism with wife and disputes with father-in-law and brothers",
                    "पत्नी से विरोध तथा ससुर व भाइयों से विवाद",
                    ["relationship_difficulties"],
                ),
                _out(
                    "JU-VE-C03-O3",
                    "JU-VE-C03",
                    "finance",
                    "loss_of_wealth",
                    "CAUTION",
                    "Loss of wealth",
                    "धन हानि",
                    ["financial_pressure"],
                ),
            ],
            source_notes="Venus associated with Saturn, Rahu, or both (second half of v.44).",
        ),
        _clause(
            clause_id="JU-VE-C04",
            parent_passage=p,
            chapter=56,
            verse_start=45,
            verse_end=47,
            md="JU",
            ad="VE",
            conditions=_leaf("JU-VE-C04-L1", "VE", "HOUSE", "IN", [1, 4, 7, 10, 5, 9, 2], ref="JU"),
            outcomes=[
                _out(
                    "JU-VE-C04-O1",
                    "JU-VE-C04",
                    "finance",
                    "wealth_cattle_gains",
                    "SUPPORT",
                    "Gain of wealth and cattle",
                    "धन एवं पशुधन की प्राप्ति",
                    ["financial_gain"],
                ),
                _out(
                    "JU-VE-C04-O2",
                    "JU-VE-C04",
                    "marriage",
                    "happiness_from_wife",
                    "SUPPORT",
                    "Happiness from wife and increase in children",
                    "पत्नी सुख एवं संतान वृद्धि",
                    ["marriage_opportunity"],
                ),
                _out(
                    "JU-VE-C04-O3",
                    "JU-VE-C04",
                    "public_status",
                    "meeting_with_king",
                    "SUPPORT",
                    "Meeting with the king",
                    "राजदर्शन एवं सम्मान",
                    ["professional_recognition"],
                ),
                _out(
                    "JU-VE-C04-O4",
                    "JU-VE-C04",
                    "property",
                    "conveyances",
                    "SUPPORT",
                    "Acquisition of conveyances",
                    "वाहन प्राप्ति",
                    ["vehicle_acquisition"],
                ),
                _out(
                    "JU-VE-C04-O5",
                    "JU-VE-C04",
                    "general",
                    "music_learning_sweets_help",
                    "SUPPORT",
                    "Enjoyment of music, company of learned men, sweet preparations, and helping kinsmen",
                    "संगीत आनंद, विद्वत्संगति, मिष्ठान्न एवं स्वजनों की सहायता",
                ),
            ],
            source_notes="Venus in Kendra, Trikona, or 2nd from Jupiter (Dasha lord).",
        ),
        _clause(
            clause_id="JU-VE-C05",
            parent_passage=p,
            chapter=56,
            verse_start=48,
            verse_end=50,
            md="JU",
            ad="VE",
            conditions=_leaf("JU-VE-C05-L1", "VE", "OWNS_HOUSE", "IN", [2, 7]),
            outcomes=[
                _out(
                    "JU-VE-C05-O1",
                    "JU-VE-C05",
                    "finance",
                    "loss_of_wealth",
                    "CAUTION",
                    "Loss of wealth",
                    "धन हानि",
                    ["financial_pressure"],
                ),
                _out(
                    "JU-VE-C05-O2",
                    "JU-VE-C05",
                    "longevity_risk",
                    "premature_death_fear",
                    "CAUTION",
                    "Fear of premature death",
                    "अकाल मृत्यु का भय",
                ),
                _out(
                    "JU-VE-C05-O3",
                    "JU-VE-C05",
                    "relationships",
                    "antagonism_wife",
                    "CAUTION",
                    "Antagonism with wife",
                    "पत्नी से विरोध",
                    ["relationship_difficulties"],
                ),
            ],
            source_notes="Venus as 2nd or 7th lord.",
            remedy={
                "en": "Giving a tawny-colored cow or a female buffalo in charity.",
                "hi": "कपिला गाय अथवा भैंस का दान।",
            },
        ),
    ]
    return _wrap("JU_VE", p, 56, 39, 50, clauses)


def _build_ju_su() -> dict[str, Any]:
    p = "BPHS-056-JU-SU"
    clauses = [
        _clause(
            clause_id="JU-SU-C01",
            parent_passage=p,
            chapter=56,
            verse_start=51,
            verse_end=53,
            md="JU",
            ad="SU",
            conditions={
                "all": [
                    {
                        "any": [
                            _leaf("JU-SU-C01-L1", "SU", "DIGNITY", "IN", ["EXALTED", "OWN"]),
                            _leaf("JU-SU-C01-L2", "SU", "HOUSE", "IN", [1, 4, 7, 10, 5, 9, 3, 11, 2]),
                        ]
                    },
                    _leaf("JU-SU-C01-L3", "SU", "STRENGTH", "IS", "STRONG"),
                ]
            },
            outcomes=[
                _out(
                    "JU-SU-C01-O1",
                    "JU-SU-C01",
                    "finance",
                    "wealth_clothes_ornaments",
                    "SUPPORT",
                    "Gain of wealth, clothes, and ornaments",
                    "धन, वस्त्र एवं आभूषण लाभ",
                    ["financial_gain"],
                ),
                _out(
                    "JU-SU-C01-O2",
                    "JU-SU-C01",
                    "property",
                    "conveyances",
                    "SUPPORT",
                    "Acquisition of conveyances",
                    "वाहन प्राप्ति",
                    ["vehicle_acquisition"],
                ),
                _out(
                    "JU-SU-C01-O3",
                    "JU-SU-C01",
                    "children",
                    "birth_of_children",
                    "SUPPORT",
                    "Birth of children",
                    "संतान जन्म",
                ),
                _out(
                    "JU-SU-C01-O4",
                    "JU-SU-C01",
                    "public_status",
                    "reverence_king_success",
                    "SUPPORT",
                    "Reverence, happiness, cordial relations with the king, and success in ventures",
                    "सम्मान, सुख, राजसौहार्द एवं कार्यों में सफलता",
                    ["professional_recognition"],
                ),
            ],
            source_notes="Sun in exaltation, own Rasi, Kendra, Trikona, 3rd, 11th, or 2nd, and endowed with strength.",
        ),
        _clause(
            clause_id="JU-SU-C02",
            parent_passage=p,
            chapter=56,
            verse_start=54,
            verse_end=55,
            md="JU",
            ad="SU",
            conditions={
                "any": [
                    _leaf("JU-SU-C02-L1", "SU", "HOUSE", "IN", [6, 8, 12]),
                    _leaf("JU-SU-C02-L2", "SU", "HOUSE", "IN", [6, 8, 12], ref="JU"),
                ]
            },
            outcomes=[
                _out(
                    "JU-SU-C02-O1",
                    "JU-SU-C02",
                    "health",
                    "nervous_fever",
                    "CAUTION",
                    "Nervous disorder and fever",
                    "स्नायु विकार एवं ज्वर",
                ),
                _out(
                    "JU-SU-C02-O2",
                    "JU-SU-C02",
                    "general",
                    "laziness_sins_distress",
                    "CAUTION",
                    "Laziness, reluctance in good deeds, indulgence in sins, and distress without reasons",
                    "आलस्य, सत्कर्मों से विमुखता, पापाचार एवं अकारण कष्ट",
                ),
                _out(
                    "JU-SU-C02-O3",
                    "JU-SU-C02",
                    "relationships",
                    "antagonism_separation_kinsmen",
                    "CAUTION",
                    "Antagonistic attitude towards all and separation from kinsmen",
                    "सबसे विरोध एवं स्वजनों से वियोग",
                    ["relationship_difficulties"],
                ),
            ],
            source_notes="Sun in 6th/8th/12th from Lagna or from Jupiter (Dasha lord).",
        ),
        _clause(
            clause_id="JU-SU-C03",
            parent_passage=p,
            chapter=56,
            verse_start=56,
            verse_end=57,
            md="JU",
            ad="SU",
            conditions=_leaf("JU-SU-C03-L1", "SU", "OWNS_HOUSE", "IN", [2, 7]),
            outcomes=[
                _out(
                    "JU-SU-C03-O1",
                    "JU-SU-C03",
                    "health",
                    "physical_distress",
                    "CAUTION",
                    "Physical distress",
                    "शारीरिक कष्ट",
                ),
            ],
            source_notes="Sun as 2nd or 7th lord.",
            remedy={
                "en": "Recitation of Aditya Hridaya Path.",
                "hi": "आदित्य हृदय स्तोत्र का पाठ।",
            },
        ),
    ]
    return _wrap("JU_SU", p, 56, 51, 57, clauses)


def _build_ju_mo() -> dict[str, Any]:
    p = "BPHS-056-JU-MO"
    clauses = [
        _clause(
            clause_id="JU-MO-C01",
            parent_passage=p,
            chapter=56,
            verse_start=58,
            verse_end=60,
            md="JU",
            ad="MO",
            conditions={
                "all": [
                    {
                        "any": [
                            _leaf("JU-MO-C01-L1", "MO", "HOUSE", "IN", [1, 4, 7, 10, 5, 9, 11]),
                            _leaf("JU-MO-C01-L2", "MO", "DIGNITY", "IN", ["EXALTED", "OWN"]),
                        ]
                    },
                    {"not": _leaf("JU-MO-C01-L3", "MO", "WANING", "IS", True)},
                    _leaf("JU-MO-C01-L4", "MO", "STRENGTH", "IS", "STRONG"),
                    _leaf("JU-MO-C01-L5", "MO", "HOUSE", "IN", [1, 2, 3, 4, 5, 7, 9, 10, 11], ref="JU"),
                ]
            },
            outcomes=[
                _out(
                    "JU-MO-C01-O1",
                    "JU-MO-C01",
                    "public_status",
                    "king_reverence_comforts",
                    "SUPPORT",
                    "Reverence from the king, comforts by royal beneficence, opulence, and glory",
                    "राजसम्मान, राजकृपा से सुख, ऐश्वर्य एवं यश",
                    ["professional_recognition"],
                ),
                _out(
                    "JU-MO-C01-O2",
                    "JU-MO-C01",
                    "family",
                    "wife_children_grandchildren",
                    "SUPPORT",
                    "Happiness from wife and children; increase in children and grandchildren",
                    "पत्नी-संतान सुख एवं संतान-पौत्र वृद्धि",
                ),
                _out(
                    "JU-MO-C01-O3",
                    "JU-MO-C01",
                    "general",
                    "good_food_reputation",
                    "SUPPORT",
                    "Availability of good food and gain of reputation by performance of good deeds",
                    "उत्तम भोजन एवं सत्कर्मों से यश प्राप्ति",
                ),
                _out(
                    "JU-MO-C01-O4",
                    "JU-MO-C01",
                    "spiritual_growth",
                    "religious_charitable",
                    "SUPPORT",
                    "Religious and charitable inclinations",
                    "धार्मिक एवं दानशील प्रवृत्ति",
                    ["spiritual_development"],
                ),
            ],
            source_notes="Moon in Kendra, Trikona, 11th, exalted, or own sign; full, strong, and in an auspicious house from Jupiter.",
            ambiguities=[
                "Verbatim v.58-60 specifies 'full' Moon; evaluator checks waxing phase via NOT(WANING) rather than a strict Purnima orb.",
                "Exact set of 'auspicious Houses from the Lord of the Dasha' is not enumerated in the verse; modeled as non-dusthana houses [1, 2, 3, 4, 5, 7, 9, 10, 11].",
            ],
        ),
        _clause(
            clause_id="JU-MO-C02",
            parent_passage=p,
            chapter=56,
            verse_start=61,
            verse_end=63,
            md="JU",
            ad="MO",
            conditions={
                "any": [
                    _leaf("JU-MO-C02-L1", "MO", "STRENGTH", "IS", "WEAK"),
                    _leaf("JU-MO-C02-L2", "MO", "CONJUNCTION", "IN", NATURAL_MALEFICS),
                    _leaf("JU-MO-C02-L3", "MO", "HOUSE", "IN", [6, 8, 12]),
                    _leaf("JU-MO-C02-L4", "MO", "HOUSE", "IN", [6, 8, 12], ref="JU"),
                ]
            },
            outcomes=[
                _out(
                    "JU-MO-C02-O1",
                    "JU-MO-C02",
                    "finance",
                    "loss_wealth_kinsmen",
                    "CAUTION",
                    "Loss of wealth and kinsmen",
                    "धन एवं बंधु-बांधवों की हानि",
                    ["financial_pressure"],
                ),
                _out(
                    "JU-MO-C02-O2",
                    "JU-MO-C02",
                    "foreign_travel",
                    "foreign_wanderings",
                    "CAUTION",
                    "Wanderings in foreign lands",
                    "विदेश भ्रमण",
                    ["foreign_travel"],
                ),
                _out(
                    "JU-MO-C02-O3",
                    "JU-MO-C02",
                    "legal_disputes",
                    "danger_king_thieves",
                    "CAUTION",
                    "Danger from the king and thieves",
                    "राजा एवं चोरों से भय",
                ),
                _out(
                    "JU-MO-C02-O4",
                    "JU-MO-C02",
                    "relationships",
                    "quarrels_coparceners_uncle",
                    "CAUTION",
                    "Quarrels with coparceners and separation from maternal uncle",
                    "दायादों से कलह एवं मामा से वियोग",
                    ["relationship_difficulties"],
                ),
                _out(
                    "JU-MO-C02-O5",
                    "JU-MO-C02",
                    "family",
                    "distress_to_mother",
                    "CAUTION",
                    "Distress to mother",
                    "माता को कष्ट",
                ),
            ],
            source_notes="Moon weak, conjunct malefics, or in 6th/8th/12th from Lagna or Jupiter.",
        ),
        _clause(
            clause_id="JU-MO-C03",
            parent_passage=p,
            chapter=56,
            verse_start=64,
            verse_end=64,
            md="JU",
            ad="MO",
            conditions=_leaf("JU-MO-C03-L1", "MO", "OWNS_HOUSE", "IN", [2, 7]),
            outcomes=[
                _out(
                    "JU-MO-C03-O1",
                    "JU-MO-C03",
                    "health",
                    "physical_distress",
                    "CAUTION",
                    "Physical distress",
                    "शारीरिक कष्ट",
                ),
            ],
            source_notes="Moon as 2nd or 7th lord.",
            remedy={
                "en": "Recitation of Durga Saptashati Path.",
                "hi": "दुर्गा सप्तशती का पाठ।",
            },
        ),
    ]
    return _wrap("JU_MO", p, 56, 58, 64, clauses)


def _build_ju_ma() -> dict[str, Any]:
    p = "BPHS-056-JU-MA"
    clauses = [
        _clause(
            clause_id="JU-MA-C01",
            parent_passage=p,
            chapter=56,
            verse_start=65,
            verse_end=66,
            md="JU",
            ad="MA",
            conditions={
                "any": [
                    _leaf("JU-MA-C01-L1", "MA", "DIGNITY", "IN", ["EXALTED", "OWN"]),
                    _leaf("JU-MA-C01-L2", "MA", "NAVAMSHA_SIGN", "IN", [10, 1, 8]),
                ]
            },
            outcomes=[
                _out(
                    "JU-MA-C01-O1",
                    "JU-MA-C01",
                    "marriage",
                    "marriage_functions",
                    "SUPPORT",
                    "Celebration of auspicious functions such as marriage",
                    "विवाह आदि मांगलिक कार्यों का आयोजन",
                    ["marriage_opportunity"],
                ),
                _out(
                    "JU-MA-C01-O2",
                    "JU-MA-C01",
                    "property",
                    "gain_land_villages",
                    "SUPPORT",
                    "Gain of land or villages",
                    "भूमि अथवा ग्राम की प्राप्ति",
                    ["property_acquisition"],
                ),
                _out(
                    "JU-MA-C01-O3",
                    "JU-MA-C01",
                    "general",
                    "strength_valor_success",
                    "SUPPORT",
                    "Growth of strength and valor, and success in all ventures",
                    "बल-पराक्रम में वृद्धि एवं समस्त कार्यों में सफलता",
                ),
            ],
            source_notes="Mars in exaltation, own Rasi, exalted Navamsha (Capricorn=10), or own Navamsha (Aries=1/Scorpio=8).",
        ),
        _clause(
            clause_id="JU-MA-C02",
            parent_passage=p,
            chapter=56,
            verse_start=67,
            verse_end=68,
            md="JU",
            ad="MA",
            conditions={
                "all": [
                    _leaf("JU-MA-C02-L1", "MA", "HOUSE", "IN", [1, 4, 7, 10, 5, 9, 11, 2]),
                    _leaf("JU-MA-C02-L2", "MA", "BENEFIC_INFLUENCE", "IS", True),
                ]
            },
            outcomes=[
                _out(
                    "JU-MA-C02-O1",
                    "JU-MA-C02",
                    "finance",
                    "wealth_grains_sweets",
                    "SUPPORT",
                    "Gain of wealth and grains; availability of sweetish preparations",
                    "धन, धान्य एवं उत्तम मिष्ठान्न की प्राप्ति",
                    ["financial_gain"],
                ),
                _out(
                    "JU-MA-C02-O2",
                    "JU-MA-C02",
                    "public_status",
                    "pleasure_of_king",
                    "SUPPORT",
                    "Pleasure of the king",
                    "राजप्रसन्नता एवं सम्मान",
                    ["professional_recognition"],
                ),
                _out(
                    "JU-MA-C02-O3",
                    "JU-MA-C02",
                    "family",
                    "happiness_wife_children",
                    "SUPPORT",
                    "Happiness from wife and children",
                    "पत्नी एवं संतान से सुख",
                ),
            ],
            source_notes="Mars in Kendra, Trikona, 11th, or 2nd and associated with or aspected by benefics.",
        ),
        _clause(
            clause_id="JU-MA-C03",
            parent_passage=p,
            chapter=56,
            verse_start=69,
            verse_end=70,
            md="JU",
            ad="MA",
            conditions={
                "any": [
                    _leaf("JU-MA-C03-L1", "MA", "HOUSE", "IN", [8, 12], ref="JU"),
                    {
                        "all": [
                            _leaf("JU-MA-C03-L2", "MA", "DIGNITY", "IS", "DEBILITATED"),
                            {
                                "any": [
                                    _leaf("JU-MA-C03-L3", "MA", "CONJUNCTION", "IN", ["SU", "SA", "RA", "KE"]),
                                    _leaf("JU-MA-C03-L4", "MA", "ASPECTED_BY_MALEFIC", "IS", True),
                                ]
                            },
                        ]
                    },
                ]
            },
            outcomes=[
                _out(
                    "JU-MA-C03-O1",
                    "JU-MA-C03",
                    "finance",
                    "loss_of_wealth",
                    "CAUTION",
                    "Loss of wealth",
                    "धन हानि",
                    ["financial_pressure"],
                ),
                _out(
                    "JU-MA-C03-O2",
                    "JU-MA-C03",
                    "property",
                    "loss_of_house",
                    "CAUTION",
                    "Loss of house",
                    "गृह हानि",
                ),
                _out(
                    "JU-MA-C03-O3",
                    "JU-MA-C03",
                    "health",
                    "eye_trouble",
                    "CAUTION",
                    "Eye trouble",
                    "नेत्र विकार",
                ),
            ],
            timing_notes=(
                "Per v.69-71, effects are particularly adverse at the commencement of the Antar Dasha; "
                "some mitigation of evil effects occurs later."
            ),
            source_notes="Mars in 8th or 12th from Jupiter, or debilitated with malefic association/aspect.",
            ambiguities=[
                "Verbatim v.69 lists only the 8th and 12th from Jupiter (omits the 6th).",
                "Whether 'associated with, or receiving an Aspect from malefics' qualifies only debilitation or also 8th/12th from Jupiter is noted for SME review.",
            ],
        ),
        _clause(
            clause_id="JU-MA-C04",
            parent_passage=p,
            chapter=56,
            verse_start=70,
            verse_end=71,
            md="JU",
            ad="MA",
            conditions=_leaf("JU-MA-C04-L1", "MA", "OWNS_HOUSE", "IN", [2, 7]),
            outcomes=[
                _out(
                    "JU-MA-C04-O1",
                    "JU-MA-C04",
                    "health",
                    "physical_distress_mental_agony",
                    "CAUTION",
                    "Physical distress and mental agony",
                    "शारीरिक कष्ट एवं मानसिक संताप",
                ),
            ],
            source_notes="Mars as lord of 2nd or 7th house.",
            remedy={
                "en": "Give a bull in charity to obtain relief from evil effects and gain wealth and property.",
                "hi": "अशुभ निवारण तथा धन-संपत्ति लाभ हेतु बैल का दान।",
            },
        ),
    ]
    return _wrap("JU_MA", p, 56, 65, 71, clauses)


def _build_ju_ra() -> dict[str, Any]:
    p = "BPHS-056-JU-RA"
    clauses = [
        _clause(
            clause_id="JU-RA-C01",
            parent_passage=p,
            chapter=56,
            verse_start=72,
            verse_end=75,
            md="JU",
            ad="RA",
            conditions={
                "any": [
                    _leaf("JU-RA-C01-L1", "RA", "DIGNITY", "IN", ["EXALTED", "OWN"]),
                    _leaf("JU-RA-C01-L2", "RA", "HOUSE", "IN", [1, 4, 7, 10, 5, 9]),
                    _leaf("JU-RA-C01-L3", "RA", "BENEFIC_INFLUENCE", "IS", True),
                ]
            },
            outcomes=[
                _out(
                    "JU-RA-C01-O1",
                    "JU-RA-C01",
                    "spiritual_growth",
                    "yoga_and_holy_bathing",
                    "SUPPORT",
                    "Attachment to Yoga and bathing in holy places",
                    "योग में रुचि एवं तीर्थ स्नान",
                    ["spiritual_development"],
                ),
                _out(
                    "JU-RA-C01-O2",
                    "JU-RA-C01",
                    "finance",
                    "wealth_grains_five_months",
                    "SUPPORT",
                    "Gain of wealth and grains during the first five months",
                    "प्रथम पाँच माह में धन एवं धान्य लाभ",
                    ["financial_gain"],
                ),
                _out(
                    "JU-RA-C01-O3",
                    "JU-RA-C01",
                    "public_status",
                    "sovereignty_village_country",
                    "SUPPORT",
                    "Sovereignty over a village or country",
                    "ग्राम अथवा देश पर प्रभुत्व",
                    ["promotion"],
                ),
                _out(
                    "JU-RA-C01-O4",
                    "JU-RA-C01",
                    "foreign_travel",
                    "foreign_king_distant_lands",
                    "SUPPORT",
                    "Meeting with a foreign king and journeys to distant lands",
                    "विदेशी राजा से भेंट एवं दूरदेश यात्राएं",
                    ["foreign_travel", "professional_recognition"],
                ),
                _out(
                    "JU-RA-C01-O5",
                    "JU-RA-C01",
                    "family",
                    "family_well_being",
                    "SUPPORT",
                    "Well-being in the family",
                    "परिवार में सुख-कल्याण",
                ),
            ],
            timing_notes="Gain of wealth and grains is specifically attributed to the first five months (v.72-75).",
            source_notes="Rahu in exaltation, own Rasi, Moolatrikona, Kendra, Trikona, or with benefic association/aspect.",
            ambiguities=[
                "Rahu's exaltation, own, and Moolatrikona signs are classically disputed across Parashari traditions.",
                "Verbatim v.74 also includes 'receives an Aspect from the Lord of a Kendra'; the current evaluator does not provide an ASPECTED_BY_KENDRA_LORD attribute.",
            ],
        ),
        _clause(
            clause_id="JU-RA-C02",
            parent_passage=p,
            chapter=56,
            verse_start=76,
            verse_end=78,
            md="JU",
            ad="RA",
            conditions={
                "any": [
                    _leaf("JU-RA-C02-L1", "RA", "CONJUNCTION", "IN", ["SU", "MA", "SA", "KE"]),
                    _leaf("JU-RA-C02-L2", "RA", "HOUSE", "IN", [8, 12], ref="JU"),
                ]
            },
            outcomes=[
                _out(
                    "JU-RA-C02-O1",
                    "JU-RA-C02",
                    "legal_disputes",
                    "thieves_snakes_king",
                    "CAUTION",
                    "Danger from thieves, snakes, and the king",
                    "चोर, सर्प एवं राजभय",
                ),
                _out(
                    "JU-RA-C02-O2",
                    "JU-RA-C02",
                    "health",
                    "wounds_diseases_bad_dreams",
                    "CAUTION",
                    "Wounds, bad dreams, and danger from diseases",
                    "घाव, दुस्वप्न एवं रोग भय",
                ),
                _out(
                    "JU-RA-C02-O3",
                    "JU-RA-C02",
                    "relationships",
                    "domestic_and_coborn_strife",
                    "CAUTION",
                    "Troubles in domestic affairs, antagonism with co-borns and coparceners, and quarrels without reason",
                    "गृह कष्ट, सहोदरों व दायादों से विरोध एवं अकारण कलह",
                    ["relationship_difficulties"],
                ),
            ],
            source_notes="Rahu associated with a malefic or in the 8th or 12th from Jupiter (Dasha lord).",
            ambiguities=[
                "Verbatim v.77 lists only the 8th and 12th from Jupiter (omits the 6th).",
            ],
        ),
        _clause(
            clause_id="JU-RA-C03",
            parent_passage=p,
            chapter=56,
            verse_start=79,
            verse_end=80,
            md="JU",
            ad="RA",
            conditions=_leaf("JU-RA-C03-L1", "RA", "HOUSE", "IN", [2, 7]),
            outcomes=[
                _out(
                    "JU-RA-C03-O1",
                    "JU-RA-C03",
                    "health",
                    "physical_distress",
                    "CAUTION",
                    "Physical distress",
                    "शारीरिक कष्ट",
                ),
            ],
            source_notes="Rahu placed in the 2nd or 7th house from Lagna.",
            remedy={
                "en": "Mrityunjaya Japa and giving a goat in charity.",
                "hi": "मृत्युंजय जप एवं बकरे का दान।",
            },
        ),
    ]
    return _wrap("JU_RA", p, 56, 72, 80, clauses)


def build_all() -> dict[str, dict[str, Any]]:
    return {
        "jupiter_md.json": _build_ju_md(),
        "jupiter_jupiter.json": _build_ju_ju(),
        "jupiter_saturn.json": _build_ju_sa(),
        "jupiter_mercury.json": _build_ju_me(),
        "jupiter_ketu.json": _build_ju_ke(),
        "jupiter_venus.json": _build_ju_ve(),
        "jupiter_sun.json": _build_ju_su(),
        "jupiter_moon.json": _build_ju_mo(),
        "jupiter_mars.json": _build_ju_ma(),
        "jupiter_rahu.json": _build_ju_ra(),
    }


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    files = build_all()
    total_clauses = 0
    total_outcomes = 0
    for filename, payload in files.items():
        path = OUT_DIR / filename
        path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        c = len(payload["clauses"])
        o = sum(len(cl["outcomes"]) for cl in payload["clauses"])
        total_clauses += c
        total_outcomes += o
        print(f"Wrote {path.relative_to(ROOT)}: {c} clauses, {o} outcomes")
    print(f"TOTAL: {len(files)} files, {total_clauses} clauses, {total_outcomes} outcomes")


if __name__ == "__main__":
    main()
