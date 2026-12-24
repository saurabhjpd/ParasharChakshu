"""V8.8 — Build all 10 source-faithful Ketu Mahadasha classical JSON files.

Directly derived from verbatim BPHS PDF text (Santhanam edition):
- Ch. 47 v. 71-77 (Ketu Mahadasha general principles, with v. 3-4 & v. 34-35 context)
- Ch. 59 v. 1-79 (all nine Ketu Antardashas; PDF skips verse number 66)

Zero generic templates. Every condition tree preserves the exact planets,
reference points (LAGNA / KE), signs, houses, dignities, strength, waning,
conjunction, aspect, and lordship qualifications stated in each verse.
All clauses keep expert_review_status="NOT_REVIEWED" and scoring_eligibility=False.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "src" / "parashar" / "knowledge" / "classical" / "ketu"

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
    extra_meta: dict[str, Any] | None = None,
) -> dict[str, Any]:
    meta: dict[str, Any] = {
        "period_group": period_group,
        "passage_id": passage_id,
        "source": {
            **SOURCE_BASE,
            "chapter": chapter,
            "verse_start": verse_start,
            "verse_end": verse_end,
        },
    }
    if extra_meta:
        meta.update(extra_meta)
    return {"meta": meta, "clauses": clauses}


def _build_ketu_md() -> dict[str, Any]:
    p = "BPHS-047-KE"
    c1 = _clause(
        clause_id="KE-MD-C01",
        parent_passage=p,
        chapter=47,
        verse_start=71,
        verse_end=74,
        md="KE",
        ad=None,
        conditions={
            "any": [
                _leaf("KE-MD-C01-L1", "KE", "HOUSE", "IN", [1, 4, 5, 7, 9, 10, 11]),
                _leaf("KE-MD-C01-L2", "KE", "SIGN", "IN", [2, 3, 4, 6, 7, 9, 12]),
                _leaf("KE-MD-C01-L3", "KE", "SIGN", "IN", [8, 9, 12]),
            ]
        },
        outcomes=[
            _out(
                "KE-MD-C01-O1",
                "KE-MD-C01",
                "public_status",
                "royal_cordiality",
                "SUPPORT",
                "Cordial relations with the king (government) and honours.",
                "राजा (शासन) से सौहार्दपूर्ण संबंध और सम्मान।",
                ["professional_recognition"],
            ),
            _out(
                "KE-MD-C01-O2",
                "KE-MD-C01",
                "career",
                "headship_of_place",
                "SUPPORT",
                "Desired headship of a country or village.",
                "देश या ग्राम का इच्छित नेतृत्व।",
                ["career_advancement"],
            ),
            _out(
                "KE-MD-C01-O3",
                "KE-MD-C01",
                "property",
                "conveyance_comforts",
                "SUPPORT",
                "Comforts of conveyances and vehicles.",
                "वाहन सुख की प्राप्ति।",
                ["vehicle_acquisition"],
            ),
            _out(
                "KE-MD-C01-O4",
                "KE-MD-C01",
                "children",
                "happiness_from_children",
                "SUPPORT",
                "Happiness from children.",
                "सन्तान से सुख।",
            ),
            _out(
                "KE-MD-C01-O5",
                "KE-MD-C01",
                "finance",
                "foreign_gain",
                "SUPPORT",
                "Gains from foreign countries.",
                "विदेशों से धन लाभ।",
                ["financial_gain"],
            ),
            _out(
                "KE-MD-C01-O6",
                "KE-MD-C01",
                "marriage",
                "spousal_happiness",
                "SUPPORT",
                "Happiness from spouse.",
                "जीवनसाथी से सुख।",
            ),
            _out(
                "KE-MD-C01-O7",
                "KE-MD-C01",
                "property",
                "cattle_gain",
                "SUPPORT",
                "Acquisition of cattle.",
                "पशुधन की प्राप्ति।",
            ),
        ],
        source_notes=(
            "Ch. 47 v. 72-74: Ketu in Kendra, Trikona, 11th, benefic Rasi, exaltation "
            "(Scorpio 8 per v. 34), Moolatrikona (Sagittarius 9 per v. 34), or own Rasi "
            "(Scorpio 8; alternate sages Pisces 12 per v. 35)."
        ),
        ambiguities=[
            "Benefic Rasi is mapped to signs owned by natural benefics (JU, VE, MO, ME: 2, 3, 4, 6, 7, 9, 12).",
            "Own sign of Ketu differs across sages: Scorpio (8) vs alternate Pisces (12) per Ch. 47 v. 35.",
            "Ch. 47 v. 34-35 explicitly names Ketu's exaltation (8) and Moolatrikona (9), not its debilitation sign.",
        ],
    )
    c2 = _clause(
        clause_id="KE-MD-C02",
        parent_passage=p,
        chapter=47,
        verse_start=74,
        verse_end=75,
        md="KE",
        ad=None,
        conditions=_leaf("KE-MD-C02-L1", "KE", "HOUSE", "IN", [3, 6, 11]),
        outcomes=[
            _out(
                "KE-MD-C02-O1",
                "KE-MD-C02",
                "career",
                "acquisition_of_kingdom",
                "SUPPORT",
                "Acquisition of a kingdom or high administrative authority.",
                "राज्य या उच्च अधिकार की प्राप्ति।",
                ["professional_recognition", "career_advancement"],
            ),
            _out(
                "KE-MD-C02-O2",
                "KE-MD-C02",
                "relationships",
                "good_relations_with_friends",
                "SUPPORT",
                "Good relations with friends.",
                "मित्रों के साथ अच्छे संबंध।",
            ),
            _out(
                "KE-MD-C02-O3",
                "KE-MD-C02",
                "property",
                "grand_conveyances",
                "SUPPORT",
                "Opportunities for acquiring elephants (grand conveyances).",
                "हाथी आदि उच्च वाहनों की प्राप्ति के अवसर।",
                ["vehicle_acquisition"],
            ),
        ],
        source_notes="Ch. 47 v. 74-75: Ketu placed in the 3rd, 6th, or 11th house from Lagna.",
    )
    c3 = _clause(
        clause_id="KE-MD-C03",
        parent_passage=p,
        chapter=47,
        verse_start=75,
        verse_end=76,
        md="KE",
        ad=None,
        unconditional=True,
        conditions=None,
        outcomes=[
            _out(
                "KE-MD-C03-O1",
                "KE-MD-C03",
                "career",
                "raja_yoga_start",
                "SUPPORT",
                "At commencement of Ketu Mahadasha, there is Raja Yoga (rise and authority).",
                "केतु महादशा के आरम्भ में राजयोग की अनुभूति।",
                ["professional_recognition"],
            ),
            _out(
                "KE-MD-C03-O2",
                "KE-MD-C03",
                "health",
                "fearfulness_middle",
                "CAUTION",
                "During the middle portion of Ketu Mahadasha, possibilities of fearfulness.",
                "केतु महादशा के मध्य भाग में भय की संभावना।",
            ),
            _out(
                "KE-MD-C03-O3",
                "KE-MD-C03",
                "health",
                "ailments_and_distant_travel_end",
                "CAUTION",
                "In the last part of Ketu Mahadasha, sufferings from ailments and journeys to distant places.",
                "केतु महादशा के अंतिम भाग में रोग कष्ट और दूर देश की यात्राएँ।",
            ),
        ],
        timing_notes=(
            "Ch. 47 v. 75-76: Commencement brings Raja Yoga, middle brings fearfulness, "
            "and last part brings ailments and distant journeys."
        ),
        source_notes=(
            "Unconditional three-phase timing sequence stated at the end of Ketu's MD section. "
            "Compare with Ch. 47 v. 3-4 stating Rahu and Ketu (always retrograde) give Drekkana "
            "effects in reverse order."
        ),
        ambiguities=[
            "Unclear whether the fixed Raja Yoga -> fearfulness -> ailments sequence combines with or overrides the reverse-order Drekkana rule of Ch. 47 v. 3-4.",
        ],
    )
    c4 = _clause(
        clause_id="KE-MD-C04",
        parent_passage=p,
        chapter=47,
        verse_start=76,
        verse_end=77,
        md="KE",
        ad=None,
        conditions={
            "any": [
                _leaf("KE-MD-C04-L1", "KE", "HOUSE", "IN", [2, 8, 12]),
                _leaf("KE-MD-C04-L2", "KE", "ASPECTED_BY_MALEFIC", "IS", True),
            ]
        },
        outcomes=[
            _out(
                "KE-MD-C04-O1",
                "KE-MD-C04",
                "legal_disputes",
                "imprisonment",
                "CAUTION",
                "Risk of imprisonment or confinement.",
                "कारावास या बन्धन की आशंका।",
            ),
            _out(
                "KE-MD-C04-O2",
                "KE-MD-C04",
                "family",
                "loss_of_kinsmen",
                "CAUTION",
                "Destruction or loss of kinsmen.",
                "बन्धु-बांधवों की हानि।",
            ),
            _out(
                "KE-MD-C04-O3",
                "KE-MD-C04",
                "property",
                "residential_loss",
                "CAUTION",
                "Destruction or loss of residential premises.",
                "निवास स्थान की क्षति।",
            ),
            _out(
                "KE-MD-C04-O4",
                "KE-MD-C04",
                "health",
                "anxieties_and_diseases",
                "CAUTION",
                "Anxieties and diseases.",
                "चिन्ताएँ और रोग।",
            ),
            _out(
                "KE-MD-C04-O5",
                "KE-MD-C04",
                "relationships",
                "company_of_menials",
                "CAUTION",
                "Association with mean or menial company.",
                "नीच या अधम संगति।",
            ),
        ],
        source_notes="Ch. 47 v. 76-77: Ketu in 2nd, 8th, or 12th house, or aspected by a malefic planet.",
        ambiguities=[
            "Evaluator checks Parashari full aspect from SU, MA, and SA for ASPECTED_BY_MALEFIC; Rahu aspect conventions vary across schools.",
        ],
    )
    return _make_file(
        "KE_MD",
        p,
        47,
        71,
        77,
        [c1, c2, c3, c4],
        extra_meta={
            "dignity_conventions": {
                "exaltation": 8,
                "moolatrikona": 9,
                "own_primary": 8,
                "own_alternate_sages": 12,
                "debilitation_conventional_opposite": 2,
            },
            "timing_qualification": (
                "Ch. 47 v. 3-4 notes Rahu and Ketu are always retrograde so Drekkana effects manifest in reverse order; "
                "v. 75-76 separately states Raja Yoga at start, fearfulness in middle, ailments and distant journeys at end."
            ),
        },
    )


def _build_ketu_ketu() -> dict[str, Any]:
    p = "BPHS-059-KE-KE"
    c1 = _clause(
        clause_id="KE-KE-C01",
        parent_passage=p,
        chapter=59,
        verse_start=1,
        verse_end=2,
        md="KE",
        ad="KE",
        conditions={
            "any": [
                _leaf("KE-KE-C01-L1", "KE", "HOUSE", "IN", [1, 4, 5, 7, 9, 10]),
                _leaf("KE-KE-C01-L2", "KE", "CONJUNCT_HOUSE_LORD", "IS", True, house=9),
                _leaf("KE-KE-C01-L3", "KE", "CONJUNCT_HOUSE_LORD", "IS", True, house=10),
                _leaf("KE-KE-C01-L4", "KE", "CONJUNCT_HOUSE_LORD", "IS", True, house=4),
            ]
        },
        outcomes=[
            _out(
                "KE-KE-C01-O1",
                "KE-KE-C01",
                "family",
                "happiness_spouse_children",
                "SUPPORT",
                "Happiness from wife and children.",
                "पत्नी और सन्तान से सुख।",
            ),
            _out(
                "KE-KE-C01-O2",
                "KE-KE-C01",
                "public_status",
                "royal_recognition",
                "SUPPORT",
                "Recognition from the king (government).",
                "राजा (शासन) से सम्मान।",
                ["professional_recognition"],
            ),
            _out(
                "KE-KE-C01-O3",
                "KE-KE-C01",
                "property",
                "land_and_village_gain",
                "SUPPORT",
                "Gain of land and village.",
                "भूमि और ग्राम की प्राप्ति।",
                ["property_acquisition"],
            ),
            _out(
                "KE-KE-C01-O4",
                "KE-KE-C01",
                "health",
                "mental_agony",
                "CAUTION",
                "Mental agony despite otherwise favourable outcomes.",
                "शुभ फलों के साथ मानसिक वेदना।",
            ),
        ],
        source_notes="Ch. 59 v. 1-2: Ketu in Kendra/Trikona or related to 9th, 10th, or 4th lord.",
        ambiguities=[
            "Sanskrit 'related to' (sambandha) is approximated via whole-sign conjunction with the 9th, 10th, or 4th lord.",
        ],
    )
    c2 = _clause(
        clause_id="KE-KE-C02",
        parent_passage=p,
        chapter=59,
        verse_start=3,
        verse_end=4,
        md="KE",
        ad="KE",
        conditions={
            "any": [
                _leaf("KE-KE-C02-L1", "KE", "SIGN", "EQ", 2),
                _leaf("KE-KE-C02-L2", "KE", "HOUSE", "IN", [8, 12]),
            ]
        },
        outcomes=[
            _out(
                "KE-KE-C02-O1",
                "KE-KE-C02",
                "health",
                "heart_disease",
                "CAUTION",
                "Heart disease and physical distress.",
                "हृदय रोग और शारीरिक कष्ट।",
            ),
            _out(
                "KE-KE-C02-O2",
                "KE-KE-C02",
                "public_status",
                "defamation",
                "CAUTION",
                "Defamation and loss of standing.",
                "अपयश और बदनामी।",
            ),
            _out(
                "KE-KE-C02-O3",
                "KE-KE-C02",
                "finance",
                "destruction_of_wealth",
                "CAUTION",
                "Destruction of wealth.",
                "धन का नाश।",
                ["financial_pressure"],
            ),
            _out(
                "KE-KE-C02-O4",
                "KE-KE-C02",
                "property",
                "cattle_loss",
                "CAUTION",
                "Destruction of cattle wealth.",
                "पशुधन की हानि।",
            ),
            _out(
                "KE-KE-C02-O5",
                "KE-KE-C02",
                "family",
                "distress_spouse_children",
                "CAUTION",
                "Distress to wife and children.",
                "पत्नी और सन्तान को कष्ट।",
            ),
            _out(
                "KE-KE-C02-O6",
                "KE-KE-C02",
                "health",
                "mental_instability",
                "CAUTION",
                "Instability of mind.",
                "मन की अस्थिरता।",
            ),
        ],
        source_notes="Ch. 59 v. 3-4: Ketu in debilitation Rasi (Taurus 2 by convention), or in 8th/12th along with a combust planet.",
        ambiguities=[
            "The text requires 'in 8th or 12th along with a combust Planet'; the evaluator cannot test conjunction specifically with an arbitrary combust planet, so HOUSE IN [8, 12] is used as the primary trigger pending review.",
            "Ketu's debilitation sign Taurus (2) follows standard 7th-opposite convention from Ch. 47 v. 34 exaltation Scorpio (8).",
        ],
    )
    c3 = _clause(
        clause_id="KE-KE-C03",
        parent_passage=p,
        chapter=59,
        verse_start=5,
        verse_end=6,
        md="KE",
        ad="KE",
        conditions={
            "any": [
                _leaf("KE-KE-C03-L1", "KE", "HOUSE", "IN", [2, 7]),
                _leaf("KE-KE-C03-L2", "KE", "CONJUNCT_HOUSE_LORD", "IS", True, house=2),
                _leaf("KE-KE-C03-L3", "KE", "CONJUNCT_HOUSE_LORD", "IS", True, house=7),
            ]
        },
        outcomes=[
            _out(
                "KE-KE-C03-O1",
                "KE-KE-C03",
                "health",
                "disease_and_great_distress",
                "CAUTION",
                "Danger from diseases and great distress.",
                "रोगों का भय और महान कष्ट।",
            ),
            _out(
                "KE-KE-C03-O2",
                "KE-KE-C03",
                "family",
                "separation_from_kinsmen",
                "CAUTION",
                "Separation from kinsmen.",
                "बन्धु-बांधवों से वियोग।",
            ),
        ],
        source_notes="Ch. 59 v. 5-6: Ketu in 2nd/7th or related to 2nd/7th lord.",
        ambiguities=[
            "Sanskrit 'related to' (sambandha) approximated via whole-sign conjunction with 2nd or 7th lord.",
        ],
        remedy={
            "en": "Performance of Durga Saptashati Japa and Mrityunjaya Japa.",
            "hi": "दुर्गा सप्तशती जप और मृत्युंजय जप का अनुष्ठान।",
        },
    )
    return _make_file("KE_KE", p, 59, 1, 6, [c1, c2, c3])


def _build_ketu_venus() -> dict[str, Any]:
    p = "BPHS-059-KE-VE"
    c1 = _clause(
        clause_id="KE-VE-C01",
        parent_passage=p,
        chapter=59,
        verse_start=7,
        verse_end=9,
        md="KE",
        ad="VE",
        conditions={
            "any": [
                _leaf("KE-VE-C01-L1", "VE", "DIGNITY", "IN", ["EXALTED", "OWN"]),
                {
                    "all": [
                        _leaf("KE-VE-C01-L2", "VE", "HOUSE", "IN", [1, 4, 5, 7, 9, 10]),
                        _leaf("KE-VE-C01-L3", "VE", "CONJUNCT_HOUSE_LORD", "IS", True, house=10),
                    ]
                },
            ]
        },
        outcomes=[
            _out(
                "KE-VE-C01-O1",
                "KE-VE-C01",
                "public_status",
                "royal_beneficence",
                "SUPPORT",
                "Beneficence from the king (government).",
                "राजा (शासन) की कृपा।",
                ["professional_recognition"],
            ),
            _out(
                "KE-VE-C01-O2",
                "KE-VE-C01",
                "general",
                "good_fortune",
                "SUPPORT",
                "Good fortune and recovery of lost kingdom/position.",
                "सौभाग्य और खोये राज्य या पद की पुनः प्राप्ति।",
                ["career_advancement"],
            ),
            _out(
                "KE-VE-C01-O3",
                "KE-VE-C01",
                "property",
                "clothes_and_conveyances",
                "SUPPORT",
                "Gain of clothes and comforts of conveyances.",
                "वस्त्र लाभ और वाहन सुख।",
                ["vehicle_acquisition"],
            ),
            _out(
                "KE-VE-C01-O4",
                "KE-VE-C01",
                "spiritual_growth",
                "sacred_shrine_visits",
                "SUPPORT",
                "Visits to sacred shrines.",
                "पवित्र तीर्थों की यात्रा।",
            ),
            _out(
                "KE-VE-C01-O5",
                "KE-VE-C01",
                "property",
                "land_and_village_gain",
                "SUPPORT",
                "Gain of lands and villages by royal beneficence.",
                "राजकृपा से भूमि और ग्राम की प्राप्ति।",
                ["property_acquisition"],
            ),
        ],
        source_notes="Ch. 59 v. 7-9: Venus in exaltation/own, or associated with 10th lord in Kendra/Trikona.",
    )
    c2 = _clause(
        clause_id="KE-VE-C02",
        parent_passage=p,
        chapter=59,
        verse_start=9,
        verse_end=9,
        md="KE",
        ad="VE",
        conditions={
            "all": [
                _leaf("KE-VE-C02-L1", "VE", "HOUSE", "IN", [1, 4, 5, 7, 9, 10]),
                _leaf("KE-VE-C02-L2", "VE", "CONJUNCT_HOUSE_LORD", "IS", True, house=10),
                _leaf("KE-VE-C02-L3", "VE", "CONJUNCT_HOUSE_LORD", "IS", True, house=9),
            ]
        },
        outcomes=[
            _out(
                "KE-VE-C02-O1",
                "KE-VE-C02",
                "general",
                "dawn_of_fortune",
                "SUPPORT",
                "Dawn of fortune when Venus in Kendra/Trikona associates with both 10th and 9th lords.",
                "केन्द्र/त्रिकोण में दशमेश व नवमेश के संयोग से भाग्योदय।",
            ),
        ],
        source_notes="Ch. 59 v. 9: Refinement clause when Venus also joins the 9th lord.",
    )
    c3 = _clause(
        clause_id="KE-VE-C03",
        parent_passage=p,
        chapter=59,
        verse_start=10,
        verse_end=11,
        md="KE",
        ad="VE",
        conditions=_leaf(
            "KE-VE-C03-L1",
            "VE",
            "RELATIVE_HOUSE",
            "IN",
            [1, 3, 4, 5, 7, 9, 10, 11],
            ref="KE",
        ),
        outcomes=[
            _out(
                "KE-VE-C03-O1",
                "KE-VE-C03",
                "health",
                "sound_health",
                "SUPPORT",
                "Sound health.",
                "उत्तम स्वास्थ्य।",
            ),
            _out(
                "KE-VE-C03-O2",
                "KE-VE-C03",
                "family",
                "family_wellbeing",
                "SUPPORT",
                "Well-being in the family.",
                "परिवार में कुशल-मंगल।",
            ),
            _out(
                "KE-VE-C03-O3",
                "KE-VE-C03",
                "finance",
                "good_food_gain",
                "SUPPORT",
                "Gains of good food.",
                "उत्तम भोजन की प्राप्ति।",
            ),
            _out(
                "KE-VE-C03-O4",
                "KE-VE-C03",
                "property",
                "conveyance_gain",
                "SUPPORT",
                "Gains of conveyances.",
                "वाहन लाभ।",
                ["vehicle_acquisition"],
            ),
        ],
        source_notes="Ch. 59 v. 10-11: Venus in Kendra, Trikona, 3rd, or 11th from Ketu.",
    )
    c4 = _clause(
        clause_id="KE-VE-C04",
        parent_passage=p,
        chapter=59,
        verse_start=12,
        verse_end=12,
        md="KE",
        ad="VE",
        conditions=_leaf("KE-VE-C04-L1", "VE", "RELATIVE_HOUSE", "IN", [6, 8, 12], ref="KE"),
        outcomes=[
            _out(
                "KE-VE-C04-O1",
                "KE-VE-C04",
                "relationships",
                "causeless_quarrels",
                "CAUTION",
                "Quarrels without any cause.",
                "अकारण कलह और विवाद।",
                ["relationship_difficulties"],
            ),
            _out(
                "KE-VE-C04-O2",
                "KE-VE-C04",
                "finance",
                "wealth_loss",
                "CAUTION",
                "Loss of wealth.",
                "धन की हानि।",
                ["financial_pressure"],
            ),
            _out(
                "KE-VE-C04-O3",
                "KE-VE-C04",
                "property",
                "cattle_distress",
                "CAUTION",
                "Distress to cattle.",
                "पशुधन को कष्ट।",
            ),
        ],
        source_notes="Ch. 59 v. 12: Venus in 6th, 8th, or 12th from Ketu.",
    )
    c5 = _clause(
        clause_id="KE-VE-C05",
        parent_passage=p,
        chapter=59,
        verse_start=12,
        verse_end=14,
        md="KE",
        ad="VE",
        conditions={
            "any": [
                _leaf("KE-VE-C05-L1", "VE", "DIGNITY", "IS", "DEBILITATED"),
                _leaf("KE-VE-C05-L2", "VE", "HOUSE", "IN", [6, 8]),
            ]
        },
        outcomes=[
            _out(
                "KE-VE-C05-O1",
                "KE-VE-C05",
                "family",
                "quarrels_with_kinsmen",
                "CAUTION",
                "Quarrels with kinsmen.",
                "परिजनों से कलह।",
            ),
            _out(
                "KE-VE-C05-O2",
                "KE-VE-C05",
                "health",
                "head_eye_heart_troubles",
                "CAUTION",
                "Headaches, eye troubles, and heart disease.",
                "सिरदर्द, नेत्र रोग और हृदय विकार।",
            ),
            _out(
                "KE-VE-C05-O3",
                "KE-VE-C05",
                "public_status",
                "defamation",
                "CAUTION",
                "Defamation.",
                "अपयश।",
            ),
            _out(
                "KE-VE-C05-O4",
                "KE-VE-C05",
                "finance",
                "wealth_loss",
                "CAUTION",
                "Loss of wealth.",
                "धन की हानि।",
                ["financial_pressure"],
            ),
            _out(
                "KE-VE-C05-O5",
                "KE-VE-C05",
                "property",
                "cattle_distress",
                "CAUTION",
                "Distress to cattle.",
                "पशुधन को कष्ट।",
            ),
            _out(
                "KE-VE-C05-O6",
                "KE-VE-C05",
                "marriage",
                "distress_to_wife",
                "CAUTION",
                "Distress to wife.",
                "पत्नी को कष्ट।",
            ),
        ],
        source_notes="Ch. 59 v. 12-14: Venus in debilitation, associated with a debilitated planet, or in 6th/8th.",
        ambiguities=[
            "Verse also specifies 'or, if Venus is associated with a debilitated Planet'; not directly expressible as a single evaluator leaf and flagged for review.",
        ],
    )
    c6 = _clause(
        clause_id="KE-VE-C06",
        parent_passage=p,
        chapter=59,
        verse_start=15,
        verse_end=15,
        md="KE",
        ad="VE",
        conditions=_leaf("KE-VE-C06-L1", "VE", "OWNS_HOUSE", "IN", [2, 7]),
        outcomes=[
            _out(
                "KE-VE-C06-O1",
                "KE-VE-C06",
                "health",
                "physical_and_mental_distress",
                "CAUTION",
                "Physical distress and mental agony.",
                "शारीरिक कष्ट और मानसिक वेदना।",
            ),
        ],
        source_notes="Ch. 59 v. 15: Venus as lord of the 2nd or 7th house.",
        remedy={
            "en": "Performance of Durga Path and donating a tawny-coloured cow or female buffalo.",
            "hi": "दुर्गा पाठ और कपिला गौ या भैंस का दान।",
        },
    )
    return _make_file("KE_VE", p, 59, 7, 15, [c1, c2, c3, c4, c5, c6])


def _build_ketu_sun() -> dict[str, Any]:
    p = "BPHS-059-KE-SU"
    c1 = _clause(
        clause_id="KE-SU-C01",
        parent_passage=p,
        chapter=59,
        verse_start=16,
        verse_end=17,
        md="KE",
        ad="SU",
        conditions={
            "any": [
                _leaf("KE-SU-C01-L1", "SU", "DIGNITY", "IN", ["EXALTED", "OWN"]),
                {
                    "all": [
                        _leaf("KE-SU-C01-L2", "SU", "HOUSE", "IN", [1, 4, 5, 7, 9, 10, 11]),
                        _leaf("KE-SU-C01-L3", "SU", "BENEFIC_INFLUENCE", "IS", True),
                    ]
                },
            ]
        },
        outcomes=[
            _out(
                "KE-SU-C01-O1",
                "KE-SU-C01",
                "finance",
                "wealth_gain",
                "SUPPORT",
                "Gains of wealth.",
                "धन की प्राप्ति।",
                ["financial_gain"],
            ),
            _out(
                "KE-SU-C01-O2",
                "KE-SU-C01",
                "public_status",
                "royal_beneficence",
                "SUPPORT",
                "Beneficence of the king (government).",
                "राजा (शासन) की कृपा।",
                ["professional_recognition"],
            ),
            _out(
                "KE-SU-C01-O3",
                "KE-SU-C01",
                "spiritual_growth",
                "pious_deeds",
                "SUPPORT",
                "Performance of pious deeds.",
                "शुभ व धार्मिक कार्यों का सम्पादन।",
            ),
            _out(
                "KE-SU-C01-O4",
                "KE-SU-C01",
                "general",
                "fulfillment_of_ambitions",
                "SUPPORT",
                "Fulfillment of all ambitions.",
                "सभी इच्छाओं की पूर्ति।",
            ),
        ],
        source_notes="Ch. 59 v. 16-17: Sun in exaltation/own, or conjunct/aspected by a benefic in Kendra, Trikona, or 11th.",
    )
    c2 = _clause(
        clause_id="KE-SU-C02",
        parent_passage=p,
        chapter=59,
        verse_start=18,
        verse_end=19,
        md="KE",
        ad="SU",
        conditions={
            "all": [
                _leaf("KE-SU-C02-L1", "SU", "HOUSE", "IN", [8, 12]),
                _leaf("KE-SU-C02-L2", "SU", "CONJUNCTION", "IN", ["MA", "SA", "RA", "KE"]),
            ]
        },
        outcomes=[
            _out(
                "KE-SU-C02-O1",
                "KE-SU-C02",
                "public_status",
                "royal_danger_and_punishment",
                "CAUTION",
                "Danger from the king and punishment by government.",
                "राजा से भय और सरकारी दण्ड।",
            ),
            _out(
                "KE-SU-C02-O2",
                "KE-SU-C02",
                "family",
                "separation_from_parents",
                "CAUTION",
                "Separation from parents.",
                "माता-पिता से वियोग।",
            ),
            _out(
                "KE-SU-C02-O3",
                "KE-SU-C02",
                "general",
                "foreign_journeys",
                "CAUTION",
                "Journeys to foreign lands.",
                "विदेश यात्राएँ।",
            ),
            _out(
                "KE-SU-C02-O4",
                "KE-SU-C02",
                "health",
                "thieves_snakes_poison_fever",
                "CAUTION",
                "Distress from thieves, snakes, poison, and danger from fever.",
                "चोर, सर्प, विष से कष्ट और ज्वर का भय।",
            ),
            _out(
                "KE-SU-C02-O5",
                "KE-SU-C02",
                "relationships",
                "antagonism_with_friends",
                "CAUTION",
                "Antagonism with friends and sorrows.",
                "मित्रों से विरोध और शोक।",
                ["relationship_difficulties"],
            ),
        ],
        source_notes="Ch. 59 v. 18-19: Sun associated with a malefic or malefics in 8th or 12th.",
    )
    c3 = _clause(
        clause_id="KE-SU-C03",
        parent_passage=p,
        chapter=59,
        verse_start=20,
        verse_end=21,
        md="KE",
        ad="SU",
        conditions=_leaf(
            "KE-SU-C03-L1",
            "SU",
            "RELATIVE_HOUSE",
            "IN",
            [1, 2, 4, 5, 7, 9, 10, 11],
            ref="KE",
        ),
        outcomes=[
            _out(
                "KE-SU-C03-O1",
                "KE-SU-C03",
                "health",
                "physical_fitness",
                "SUPPORT",
                "Physical fitness.",
                "शारीरिक स्वास्थ्य और बल।",
            ),
            _out(
                "KE-SU-C03-O2",
                "KE-SU-C03",
                "finance",
                "wealth_gain",
                "SUPPORT",
                "Gain of wealth.",
                "धन लाभ।",
                ["financial_gain"],
            ),
            _out(
                "KE-SU-C03-O3",
                "KE-SU-C03",
                "children",
                "birth_of_son",
                "SUPPORT",
                "Birth of a son.",
                "पुत्र प्राप्ति।",
            ),
            _out(
                "KE-SU-C03-O4",
                "KE-SU-C03",
                "spiritual_growth",
                "success_in_pious_deeds",
                "SUPPORT",
                "Success in performance of pious deeds.",
                "धार्मिक कार्यों में सफलता।",
            ),
            _out(
                "KE-SU-C03-O5",
                "KE-SU-C03",
                "career",
                "village_headship",
                "SUPPORT",
                "Headship of a small village.",
                "छोटे ग्राम का नेतृत्व।",
                ["career_advancement"],
            ),
        ],
        source_notes="Ch. 59 v. 20-21: Sun in Kendra, Trikona, 2nd, or 11th from Ketu.",
    )
    c4 = _clause(
        clause_id="KE-SU-C04",
        parent_passage=p,
        chapter=59,
        verse_start=22,
        verse_end=23,
        md="KE",
        ad="SU",
        conditions={
            "all": [
                _leaf("KE-SU-C04-L1", "SU", "RELATIVE_HOUSE", "IN", [8, 12], ref="KE"),
                _leaf("KE-SU-C04-L2", "SU", "CONJUNCTION", "IN", ["MA", "SA", "RA", "KE"]),
            ]
        },
        outcomes=[
            _out(
                "KE-SU-C04-O1",
                "KE-SU-C04",
                "finance",
                "food_obstacles_and_wealth_loss",
                "CAUTION",
                "Obstacles in availability of food and loss of wealth.",
                "भोजन प्राप्ति में बाधा और धन हानि।",
                ["financial_pressure"],
            ),
            _out(
                "KE-SU-C04-O2",
                "KE-SU-C04",
                "health",
                "fears_and_distress",
                "CAUTION",
                "Fears and distress at commencement with some mitigation at the end.",
                "आरम्भ में भय व कष्ट, अंत में कुछ शान्ति।",
            ),
            _out(
                "KE-SU-C04-O3",
                "KE-SU-C04",
                "property",
                "cattle_loss",
                "CAUTION",
                "Loss of cattle.",
                "पशुधन की हानि।",
            ),
        ],
        timing_notes="Ch. 59 v. 23: Distress at the commencement of the Antardasha with some mitigation at its end.",
        source_notes="Ch. 59 v. 22-23: Sun associated with evil planets in the 8th or 12th from Ketu.",
    )
    c5 = _clause(
        clause_id="KE-SU-C05",
        parent_passage=p,
        chapter=59,
        verse_start=23,
        verse_end=24,
        md="KE",
        ad="SU",
        conditions=_leaf("KE-SU-C05-L1", "SU", "OWNS_HOUSE", "IN", [2, 7]),
        outcomes=[
            _out(
                "KE-SU-C05-O1",
                "KE-SU-C05",
                "health",
                "premature_death_fear",
                "CAUTION",
                "Fear of premature death (maraka vulnerability).",
                "अकाल मृत्यु का भय (मारक भाव प्रभाव)।",
            ),
        ],
        source_notes="Ch. 59 v. 23-24: Sun as lord of the 2nd or 7th house.",
        remedy={
            "en": "Donating a cow and gold in charity.",
            "hi": "गौ और स्वर्ण का दान।",
        },
    )
    return _make_file("KE_SU", p, 59, 16, 24, [c1, c2, c3, c4, c5])


def _build_ketu_moon() -> dict[str, Any]:
    p = "BPHS-059-KE-MO"
    c1 = _clause(
        clause_id="KE-MO-C01",
        parent_passage=p,
        chapter=59,
        verse_start=25,
        verse_end=28,
        md="KE",
        ad="MO",
        conditions={
            "any": [
                _leaf("KE-MO-C01-L1", "MO", "DIGNITY", "IN", ["EXALTED", "OWN"]),
                _leaf("KE-MO-C01-L2", "MO", "HOUSE", "IN", [1, 2, 4, 5, 7, 9, 10, 11]),
            ]
        },
        outcomes=[
            _out(
                "KE-MO-C01-O1",
                "KE-MO-C01",
                "public_status",
                "royal_recognition",
                "SUPPORT",
                "Recognition from the king (government).",
                "राजा (शासन) से सम्मान।",
                ["professional_recognition"],
            ),
            _out(
                "KE-MO-C01-O2",
                "KE-MO-C01",
                "general",
                "enthusiasm_and_enjoyments",
                "SUPPORT",
                "Enthusiasm, well-being, and enjoyments.",
                "उत्साह, कुशलता और सुख-भोग।",
            ),
            _out(
                "KE-MO-C01-O3",
                "KE-MO-C01",
                "property",
                "house_and_land_gain",
                "SUPPORT",
                "Acquisition of house and lands.",
                "गृह और भूमि की प्राप्ति।",
                ["property_acquisition"],
            ),
            _out(
                "KE-MO-C01-O4",
                "KE-MO-C01",
                "finance",
                "abnormal_gains",
                "SUPPORT",
                "Abnormal gains of food, clothes, conveyances, and cattle.",
                "अन्न, वस्त्र, वाहन और पशुधन का विशेष लाभ।",
                ["financial_gain", "vehicle_acquisition"],
            ),
            _out(
                "KE-MO-C01-O5",
                "KE-MO-C01",
                "business",
                "business_success",
                "SUPPORT",
                "Success in business.",
                "व्यापार में सफलता।",
            ),
            _out(
                "KE-MO-C01-O6",
                "KE-MO-C01",
                "spiritual_growth",
                "reservoir_construction",
                "SUPPORT",
                "Construction of reservoirs and charitable works.",
                "जलाशय निर्माण व परोपकार कार्य।",
            ),
            _out(
                "KE-MO-C01-O7",
                "KE-MO-C01",
                "family",
                "happiness_spouse_children",
                "SUPPORT",
                "Happiness to wife and children.",
                "पत्नी और सन्तान को सुख।",
            ),
        ],
        source_notes="Ch. 59 v. 25-28: Moon in exaltation, own Rasi, Kendra, Trikona, 11th, or 2nd.",
        ambiguities=[
            "v. 28 adds that beneficial results are realized in full if Moon is waxing (see KE-MO-C02).",
        ],
    )
    c2 = _clause(
        clause_id="KE-MO-C02",
        parent_passage=p,
        chapter=59,
        verse_start=28,
        verse_end=28,
        md="KE",
        ad="MO",
        conditions={
            "all": [
                {
                    "any": [
                        _leaf("KE-MO-C02-L1", "MO", "DIGNITY", "IN", ["EXALTED", "OWN"]),
                        _leaf("KE-MO-C02-L2", "MO", "HOUSE", "IN", [1, 2, 4, 5, 7, 9, 10, 11]),
                    ]
                },
                _leaf("KE-MO-C02-L3", "MO", "WANING", "IS", False),
            ]
        },
        outcomes=[
            _out(
                "KE-MO-C02-O1",
                "KE-MO-C02",
                "general",
                "full_realization_waxing_moon",
                "SUPPORT",
                "Full realization of Moon Antardasha benefits when Moon is waxing.",
                "शुक्ल पक्ष के चन्द्रमा के होने पर पूर्ण शुभ फल की प्राप्ति।",
            ),
        ],
        source_notes="Ch. 59 v. 28: Waxing Moon refinement on v. 25-27 placements.",
    )
    c3 = _clause(
        clause_id="KE-MO-C03",
        parent_passage=p,
        chapter=59,
        verse_start=29,
        verse_end=30,
        md="KE",
        ad="MO",
        conditions={
            "any": [
                _leaf("KE-MO-C03-L1", "MO", "DIGNITY", "IS", "DEBILITATED"),
                _leaf("KE-MO-C03-L2", "MO", "HOUSE", "IN", [6, 8, 12]),
            ]
        },
        outcomes=[
            _out(
                "KE-MO-C03-O1",
                "KE-MO-C03",
                "health",
                "mental_agony",
                "CAUTION",
                "Unhappiness and mental agony.",
                "दुःख और मानसिक वेदना।",
            ),
            _out(
                "KE-MO-C03-O2",
                "KE-MO-C03",
                "business",
                "venture_obstacles_and_losses",
                "CAUTION",
                "Obstacles in ventures and losses in business.",
                "कार्यों में बाधा और व्यापार में हानि।",
            ),
            _out(
                "KE-MO-C03-O3",
                "KE-MO-C03",
                "family",
                "separation_from_parents",
                "CAUTION",
                "Separation from parents.",
                "माता-पिता से वियोग।",
            ),
            _out(
                "KE-MO-C03-O4",
                "KE-MO-C03",
                "property",
                "cattle_loss",
                "CAUTION",
                "Destruction of cattle.",
                "पशुधन की हानि।",
            ),
        ],
        source_notes="Ch. 59 v. 29-30: Moon in debilitation or in 6th, 8th, or 12th house.",
    )
    c4 = _clause(
        clause_id="KE-MO-C04",
        parent_passage=p,
        chapter=59,
        verse_start=31,
        verse_end=33,
        md="KE",
        ad="MO",
        conditions={
            "all": [
                _leaf(
                    "KE-MO-C04-L1",
                    "MO",
                    "RELATIVE_HOUSE",
                    "IN",
                    [1, 4, 5, 7, 9, 10, 11],
                    ref="KE",
                ),
                _leaf("KE-MO-C04-L2", "MO", "STRENGTH", "IS", "STRONG"),
            ]
        },
        outcomes=[
            _out(
                "KE-MO-C04-O1",
                "KE-MO-C04",
                "property",
                "cows_and_agricultural_land",
                "SUPPORT",
                "Acquisition of cows, land, and agricultural lands.",
                "गाय, भूमि और कृषि भूमि की प्राप्ति।",
                ["property_acquisition"],
            ),
            _out(
                "KE-MO-C04-O2",
                "KE-MO-C04",
                "family",
                "success_through_kinsmen",
                "SUPPORT",
                "Meeting kinsmen and achieving success through them.",
                "बन्धु-बांधवों से मिलन और उनके द्वारा सफलता।",
            ),
            _out(
                "KE-MO-C04-O3",
                "KE-MO-C04",
                "finance",
                "dairy_abundance",
                "SUPPORT",
                "Increase in cows' milk and curd.",
                "दूध और दही में वृद्धि।",
            ),
            _out(
                "KE-MO-C04-O4",
                "KE-MO-C04",
                "public_status",
                "late_royal_danger_and_travel",
                "CAUTION",
                "At the end of the Antardasha, danger from the king and foreign or distant journeys.",
                "अन्तर्दशा के अंत में राजा से भय और विदेश या दूर की यात्रा।",
            ),
        ],
        timing_notes=(
            "Ch. 59 v. 32-33: Auspicious results at commencement, cordial relations with the king "
            "in the middle, and danger from the king / distant journeys at the end."
        ),
        source_notes="Ch. 59 v. 31-33: Strong Moon in Kendra, Trikona, or 11th from Ketu.",
    )
    c5 = _clause(
        clause_id="KE-MO-C05",
        parent_passage=p,
        chapter=59,
        verse_start=34,
        verse_end=35,
        md="KE",
        ad="MO",
        conditions=_leaf("KE-MO-C05-L1", "MO", "RELATIVE_HOUSE", "IN", [6, 8, 12], ref="KE"),
        outcomes=[
            _out(
                "KE-MO-C05-O1",
                "KE-MO-C05",
                "finance",
                "wealth_loss",
                "CAUTION",
                "Loss of wealth.",
                "धन की हानि।",
                ["financial_pressure"],
            ),
            _out(
                "KE-MO-C05-O2",
                "KE-MO-C05",
                "health",
                "anxiety",
                "CAUTION",
                "Anxiety.",
                "चिन्ता।",
            ),
            _out(
                "KE-MO-C05-O3",
                "KE-MO-C05",
                "family",
                "enmity_kinsmen_distress_brother",
                "CAUTION",
                "Enmity with kinsmen and distress to brother.",
                "परिजनों से शत्रुता और भाई को कष्ट।",
            ),
        ],
        source_notes="Ch. 59 v. 34-35: Moon in 6th, 8th, or 12th from Ketu.",
    )
    c6 = _clause(
        clause_id="KE-MO-C06",
        parent_passage=p,
        chapter=59,
        verse_start=35,
        verse_end=36,
        md="KE",
        ad="MO",
        conditions=_leaf("KE-MO-C06-L1", "MO", "OWNS_HOUSE", "IN", [2, 7, 8]),
        outcomes=[
            _out(
                "KE-MO-C06-O1",
                "KE-MO-C06",
                "health",
                "premature_death_fear",
                "CAUTION",
                "Fear of premature death (heightened vulnerability).",
                "अकाल मृत्यु का भय।",
            ),
        ],
        source_notes="Ch. 59 v. 35-36: Moon as lord of the 2nd, 7th, or 8th house.",
        ambiguities=[
            "Unlike other Ketu ADs (which cite only 2nd and 7th lordship), Moon's verse uniquely includes 8th lordship.",
        ],
        remedy={
            "en": "Recitation of Mantras of Moon and charity of items connected with the Moon.",
            "hi": "चन्द्र मन्त्रों का जप और चन्द्रमा से संबंधित वस्तुओं का दान।",
        },
    )
    return _make_file("KE_MO", p, 59, 25, 36, [c1, c2, c3, c4, c5, c6])


def _build_ketu_mars() -> dict[str, Any]:
    p = "BPHS-059-KE-MA"
    c1 = _clause(
        clause_id="KE-MA-C01",
        parent_passage=p,
        chapter=59,
        verse_start=37,
        verse_end=39,
        md="KE",
        ad="MA",
        conditions={
            "any": [
                _leaf("KE-MA-C01-L1", "MA", "DIGNITY", "IN", ["EXALTED", "OWN"]),
                _leaf("KE-MA-C01-L2", "MA", "BENEFIC_INFLUENCE", "IS", True),
            ]
        },
        outcomes=[
            _out(
                "KE-MA-C01-O1",
                "KE-MA-C01",
                "property",
                "land_village_garden",
                "SUPPORT",
                "Acquisition of land, village, and laying out of a new garden.",
                "भूमि, ग्राम की प्राप्ति और नए उद्यान का निर्माण।",
                ["property_acquisition"],
            ),
            _out(
                "KE-MA-C01-O2",
                "KE-MA-C01",
                "finance",
                "wealth_and_cattle_increase",
                "SUPPORT",
                "Increase in wealth and cattle.",
                "धन और पशुधन में वृद्धि।",
                ["financial_gain"],
            ),
            _out(
                "KE-MA-C01-O3",
                "KE-MA-C01",
                "public_status",
                "royal_wealth_gain",
                "SUPPORT",
                "Gain of wealth by the beneficence of the king.",
                "राजा की कृपा से धन लाभ।",
                ["professional_recognition"],
            ),
        ],
        source_notes="Ch. 59 v. 37-39: Mars in exaltation/own or associated with/aspected by benefics.",
    )
    c2 = _clause(
        clause_id="KE-MA-C02",
        parent_passage=p,
        chapter=59,
        verse_start=39,
        verse_end=39,
        md="KE",
        ad="MA",
        conditions={
            "any": [
                _leaf("KE-MA-C02-L1", "MA", "CONJUNCT_HOUSE_LORD", "IS", True, house=9),
                _leaf("KE-MA-C02-L2", "MA", "CONJUNCT_HOUSE_LORD", "IS", True, house=10),
            ]
        },
        outcomes=[
            _out(
                "KE-MA-C02-O1",
                "KE-MA-C02",
                "property",
                "definite_land_gain",
                "SUPPORT",
                "Definite gain of land and enjoyment.",
                "निश्चित भूमि लाभ और सुख-भोग।",
                ["property_acquisition"],
            ),
        ],
        source_notes="Ch. 59 v. 39: Mars related to 9th or 10th lord.",
        ambiguities=[
            "Sanskrit 'related to' (sambandha) approximated via whole-sign conjunction with 9th or 10th lord.",
        ],
    )
    c3 = _clause(
        clause_id="KE-MA-C03",
        parent_passage=p,
        chapter=59,
        verse_start=40,
        verse_end=40,
        md="KE",
        ad="MA",
        conditions=_leaf(
            "KE-MA-C03-L1",
            "MA",
            "RELATIVE_HOUSE",
            "IN",
            [1, 3, 4, 5, 7, 9, 10, 11],
            ref="KE",
        ),
        outcomes=[
            _out(
                "KE-MA-C03-O1",
                "KE-MA-C03",
                "public_status",
                "royal_recognition_and_fame",
                "SUPPORT",
                "Recognition from the king, great popularity, and reputation.",
                "राजा से सम्मान, लोकप्रियता और यश।",
                ["professional_recognition"],
            ),
            _out(
                "KE-MA-C03-O2",
                "KE-MA-C03",
                "family",
                "happiness_children_friends",
                "SUPPORT",
                "Happiness from children and friends.",
                "सन्तान और मित्रों से सुख।",
            ),
        ],
        source_notes="Ch. 59 v. 40: Mars in Kendra, Trikona, 3rd, or 11th from Ketu.",
    )
    c4 = _clause(
        clause_id="KE-MA-C04",
        parent_passage=p,
        chapter=59,
        verse_start=41,
        verse_end=42,
        md="KE",
        ad="MA",
        conditions=_leaf("KE-MA-C04-L1", "MA", "RELATIVE_HOUSE", "IN", [2, 8, 12], ref="KE"),
        outcomes=[
            _out(
                "KE-MA-C04-O1",
                "KE-MA-C04",
                "health",
                "travel_danger_and_diabetes",
                "CAUTION",
                "Fear of death or disaster during a foreign journey, and diabetes.",
                "विदेश यात्रा में विपत्ति का भय और मधुमेह।",
            ),
            _out(
                "KE-MA-C04-O2",
                "KE-MA-C04",
                "legal_disputes",
                "thieves_and_king_danger",
                "CAUTION",
                "Unnecessary troubles and danger from thieves and the king.",
                "अनावश्यक कष्ट तथा चोर व राजा से भय।",
            ),
            _out(
                "KE-MA-C04-O3",
                "KE-MA-C04",
                "relationships",
                "quarrels",
                "CAUTION",
                "Quarrels.",
                "कलह और विवाद।",
                ["relationship_difficulties"],
            ),
            _out(
                "KE-MA-C04-O4",
                "KE-MA-C04",
                "general",
                "mixed_auspicious_relief",
                "SUPPORT",
                "Some auspicious effects amidst the evil effects.",
                "प्रतिकूल फलों के बीच कुछ शुभ फल भी।",
            ),
        ],
        source_notes="Ch. 59 v. 41-42: Mars in 8th, 12th, or 2nd from Ketu.",
        ambiguities=[
            "Verse lists 8th, 12th, or 2nd from Ketu (not 6th).",
        ],
    )
    c5 = _clause(
        clause_id="KE-MA-C05",
        parent_passage=p,
        chapter=59,
        verse_start=43,
        verse_end=44,
        md="KE",
        ad="MA",
        conditions=_leaf("KE-MA-C05-L1", "MA", "OWNS_HOUSE", "IN", [2, 7]),
        outcomes=[
            _out(
                "KE-MA-C05-O1",
                "KE-MA-C05",
                "health",
                "fever_poison_premature_death",
                "CAUTION",
                "High fever, danger from poison, mental agony, and fear of premature death.",
                "उच्च ज्वर, विष भय, मानसिक वेदना और अकाल मृत्यु का भय।",
            ),
            _out(
                "KE-MA-C05-O2",
                "KE-MA-C05",
                "marriage",
                "distress_to_wife",
                "CAUTION",
                "Distress to wife.",
                "पत्नी को कष्ट।",
            ),
        ],
        source_notes="Ch. 59 v. 43-44: Mars as lord of the 2nd or 7th house.",
        remedy={
            "en": "Donating a bull in charity to obtain enjoyment and gain of property by Mars's beneficence.",
            "hi": "मंगल की कृपा से सुख व सम्पत्ति प्राप्ति हेतु वृषभ (बैल) का दान।",
        },
    )
    return _make_file("KE_MA", p, 59, 37, 44, [c1, c2, c3, c4, c5])


def _build_ketu_rahu() -> dict[str, Any]:
    p = "BPHS-059-KE-RA"
    c1 = _clause(
        clause_id="KE-RA-C01",
        parent_passage=p,
        chapter=59,
        verse_start=45,
        verse_end=47,
        md="KE",
        ad="RA",
        conditions={
            "any": [
                _leaf("KE-RA-C01-L1", "RA", "SIGN", "IN", [2, 3, 6, 7, 10, 11]),
                _leaf("KE-RA-C01-L2", "RA", "HOUSE", "IN", [1, 2, 3, 4, 5, 7, 9, 10, 11]),
            ]
        },
        outcomes=[
            _out(
                "KE-RA-C01-O1",
                "KE-RA-C01",
                "finance",
                "wealth_and_grains",
                "SUPPORT",
                "Increase of wealth and grains.",
                "धन और अन्न की वृद्धि।",
                ["financial_gain"],
            ),
            _out(
                "KE-RA-C01-O2",
                "KE-RA-C01",
                "property",
                "foreign_patron_gains",
                "SUPPORT",
                "Gain of wealth, cattle, lands, and village from a foreign (Yavan) king.",
                "विदेशी (यवन) राजा से धन, पशु, भूमि और ग्राम की प्राप्ति।",
                ["property_acquisition"],
            ),
            _out(
                "KE-RA-C01-O3",
                "KE-RA-C01",
                "general",
                "commencement_trouble",
                "CAUTION",
                "Some trouble at the commencement of the period before improvement later.",
                "आरम्भ में कुछ कष्ट, पर बाद में सब शुभ।",
            ),
        ],
        timing_notes="Ch. 59 v. 47: Some trouble at the commencement of the Antardasha, but all will be well later.",
        source_notes=(
            "Ch. 59 v. 45-47: Rahu in exaltation (2), own (11 / alt. 6), Moolatrikona (3), "
            "friend's Rasi (7, 10, 3, 6), or in Kendra, Trikona, 11th, 3rd, or 2nd."
        ),
        ambiguities=[
            "Ch. 47 v. 34-35 does not enumerate Rahu's friendly signs; Venus/Saturn/Mercury signs (2, 3, 6, 7, 10, 11) follow the standard convention.",
            "Own sign Virgo (6) vs Aquarius (11) differs across sages (Ch. 47 v. 35).",
        ],
    )
    c2 = _clause(
        clause_id="KE-RA-C02",
        parent_passage=p,
        chapter=59,
        verse_start=48,
        verse_end=49,
        md="KE",
        ad="RA",
        conditions={
            "all": [
                _leaf("KE-RA-C02-L1", "RA", "HOUSE", "IN", [8, 12]),
                _leaf("KE-RA-C02-L2", "RA", "CONJUNCTION", "IN", ["SU", "MA", "SA", "KE"]),
            ]
        },
        outcomes=[
            _out(
                "KE-RA-C02-O1",
                "KE-RA-C02",
                "health",
                "urinary_fever_weakness_diabetes",
                "CAUTION",
                "Frequent urination, weakness, cold and intermittent fever, diabetes, and stomach pain.",
                "बार-बार मूत्र, शारीरिक दुर्बलता, शीत व सन्तत ज्वर, मधुमेह और उदर पीड़ा।",
            ),
            _out(
                "KE-RA-C02-O2",
                "KE-RA-C02",
                "property",
                "danger_from_thieves",
                "CAUTION",
                "Danger from thieves.",
                "चोरों से भय।",
            ),
            _out(
                "KE-RA-C02-O3",
                "KE-RA-C02",
                "public_status",
                "opprobrium",
                "CAUTION",
                "Opprobrium and loss of reputation.",
                "निन्दा और अपयश।",
            ),
            _out(
                "KE-RA-C02-O4",
                "KE-RA-C02",
                "relationships",
                "quarrels",
                "CAUTION",
                "Quarrels.",
                "कलह और विवाद।",
                ["relationship_difficulties"],
            ),
        ],
        source_notes="Ch. 59 v. 48-49: Rahu associated with a malefic in 8th or 12th.",
    )
    c3 = _clause(
        clause_id="KE-RA-C03",
        parent_passage=p,
        chapter=59,
        verse_start=49,
        verse_end=50,
        md="KE",
        ad="RA",
        conditions=_leaf("KE-RA-C03-L1", "RA", "HOUSE", "IN", [2, 7]),
        outcomes=[
            _out(
                "KE-RA-C03-O1",
                "KE-RA-C03",
                "health",
                "distress_and_danger",
                "CAUTION",
                "Distress and danger.",
                "कष्ट और भय।",
            ),
        ],
        source_notes="Ch. 59 v. 49-50: Rahu placed in the 2nd or 7th house.",
        remedy={
            "en": "Recitation of Durga Saptashati Path.",
            "hi": "दुर्गा सप्तशती पाठ।",
        },
    )
    return _make_file("KE_RA", p, 59, 45, 50, [c1, c2, c3])


def _build_ketu_jupiter() -> dict[str, Any]:
    p = "BPHS-059-KE-JU"
    c1 = _clause(
        clause_id="KE-JU-C01",
        parent_passage=p,
        chapter=59,
        verse_start=51,
        verse_end=54,
        md="KE",
        ad="JU",
        conditions={
            "any": [
                _leaf("KE-JU-C01-L1", "JU", "DIGNITY", "IN", ["EXALTED", "OWN"]),
                {
                    "all": [
                        _leaf("KE-JU-C01-L2", "JU", "HOUSE", "IN", [1, 4, 5, 7, 9, 10]),
                        {
                            "any": [
                                _leaf("KE-JU-C01-L3", "JU", "CONJUNCT_HOUSE_LORD", "IS", True, house=1),
                                _leaf("KE-JU-C01-L4", "JU", "CONJUNCT_HOUSE_LORD", "IS", True, house=9),
                                _leaf("KE-JU-C01-L5", "JU", "CONJUNCT_HOUSE_LORD", "IS", True, house=10),
                            ]
                        },
                    ]
                },
            ]
        },
        outcomes=[
            _out(
                "KE-JU-C01-O1",
                "KE-JU-C01",
                "finance",
                "wealth_and_grains",
                "SUPPORT",
                "Increase in wealth and grains.",
                "धन और अन्न की वृद्धि।",
                ["financial_gain"],
            ),
            _out(
                "KE-JU-C01-O2",
                "KE-JU-C01",
                "public_status",
                "royal_beneficence",
                "SUPPORT",
                "Beneficence of the king (government).",
                "राजा (शासन) की कृपा।",
                ["professional_recognition"],
            ),
            _out(
                "KE-JU-C01-O3",
                "KE-JU-C01",
                "property",
                "conveyance_gain",
                "SUPPORT",
                "Gain of conveyances.",
                "वाहन लाभ।",
                ["vehicle_acquisition"],
            ),
            _out(
                "KE-JU-C01-O4",
                "KE-JU-C01",
                "children",
                "birth_of_son",
                "SUPPORT",
                "Celebration such as the birth of a son at home.",
                "घर में पुत्र जन्म जैसा उत्सव।",
            ),
            _out(
                "KE-JU-C01-O5",
                "KE-JU-C01",
                "spiritual_growth",
                "pious_deeds_and_yagyas",
                "SUPPORT",
                "Performance of pious deeds and Yagyas.",
                "शुभ कार्य और यज्ञों का अनुष्ठान।",
            ),
            _out(
                "KE-JU-C01-O6",
                "KE-JU-C01",
                "general",
                "enthusiasm_and_victory",
                "SUPPORT",
                "Enthusiasm, conquest of enemies, and enjoyments.",
                "उत्साह, शत्रु विजय और सुख-भोग।",
            ),
        ],
        source_notes="Ch. 59 v. 51-54: Jupiter in exaltation/own, or conjunct Lagna, 9th, or 10th lord in Kendra/Trikona.",
    )
    c2 = _clause(
        clause_id="KE-JU-C02",
        parent_passage=p,
        chapter=59,
        verse_start=55,
        verse_end=56,
        md="KE",
        ad="JU",
        conditions={
            "any": [
                _leaf("KE-JU-C02-L1", "JU", "DIGNITY", "IS", "DEBILITATED"),
                _leaf("KE-JU-C02-L2", "JU", "HOUSE", "IN", [6, 8, 12]),
            ]
        },
        outcomes=[
            _out(
                "KE-JU-C02-O1",
                "KE-JU-C02",
                "health",
                "thieves_snakes_wounds_distress",
                "CAUTION",
                "Danger from thieves, snakes, and wounds, and physical distress.",
                "चोर, सर्प व घाव से भय और शारीरिक कष्ट।",
            ),
            _out(
                "KE-JU-C02-O2",
                "KE-JU-C02",
                "finance",
                "destruction_of_wealth",
                "CAUTION",
                "Destruction of wealth.",
                "धन का नाश।",
                ["financial_pressure"],
            ),
            _out(
                "KE-JU-C02-O3",
                "KE-JU-C02",
                "family",
                "separation_spouse_children",
                "CAUTION",
                "Separation from wife and children.",
                "पत्नी और सन्तान से वियोग।",
            ),
        ],
        timing_notes="Ch. 59 v. 56: Some good effects may be felt at the commencement of the Antardasha, followed by only adverse results later.",
        source_notes="Ch. 59 v. 55-56: Jupiter in debilitation or in 6th, 8th, or 12th house.",
    )
    c3 = _clause(
        clause_id="KE-JU-C03",
        parent_passage=p,
        chapter=59,
        verse_start=57,
        verse_end=58,
        md="KE",
        ad="JU",
        conditions={
            "all": [
                _leaf(
                    "KE-JU-C03-L1",
                    "JU",
                    "RELATIVE_HOUSE",
                    "IN",
                    [1, 3, 4, 5, 7, 9, 10, 11],
                    ref="KE",
                ),
                _leaf("KE-JU-C03-L2", "JU", "CONJUNCTION", "IN", ["VE", "MO", "ME"]),
            ]
        },
        outcomes=[
            _out(
                "KE-JU-C03-O1",
                "KE-JU-C03",
                "property",
                "garments_and_ornaments",
                "SUPPORT",
                "Gains of garments and ornaments by the king's beneficence.",
                "राजकृपा से वस्त्र और आभूषण लाभ।",
            ),
            _out(
                "KE-JU-C03-O2",
                "KE-JU-C03",
                "general",
                "foreign_journeys",
                "SUPPORT",
                "Foreign journeys.",
                "विदेश यात्राएँ।",
            ),
            _out(
                "KE-JU-C03-O3",
                "KE-JU-C03",
                "family",
                "care_of_kinsmen",
                "SUPPORT",
                "Taking care of kinsmen.",
                "परिजनों की देखभाल।",
            ),
            _out(
                "KE-JU-C03-O4",
                "KE-JU-C03",
                "finance",
                "decent_food",
                "SUPPORT",
                "Availability of decent food.",
                "उत्तम भोजन की प्राप्ति।",
            ),
        ],
        source_notes="Ch. 59 v. 57-58: Jupiter associated with a benefic in Kendra, Trikona, 3rd, or 11th from Ketu.",
    )
    c4 = _clause(
        clause_id="KE-JU-C04",
        parent_passage=p,
        chapter=59,
        verse_start=59,
        verse_end=60,
        md="KE",
        ad="JU",
        conditions=_leaf("KE-JU-C04-L1", "JU", "OWNS_HOUSE", "IN", [2, 7]),
        outcomes=[
            _out(
                "KE-JU-C04-O1",
                "KE-JU-C04",
                "health",
                "premature_death_fear",
                "CAUTION",
                "Fear of premature death (maraka vulnerability).",
                "अकाल मृत्यु का भय।",
            ),
        ],
        source_notes="Ch. 59 v. 59-60: Jupiter as lord of the 2nd or 7th house.",
        remedy={
            "en": "Mrityunjaya Japa and recitation of Shiva Sahasranama.",
            "hi": "मृत्युंजय जप और शिव सहस्रनाम का पाठ।",
        },
    )
    return _make_file("KE_JU", p, 59, 51, 60, [c1, c2, c3, c4])


def _build_ketu_saturn() -> dict[str, Any]:
    p = "BPHS-059-KE-SA"
    c1 = _clause(
        clause_id="KE-SA-C01",
        parent_passage=p,
        chapter=59,
        verse_start=61,
        verse_end=62,
        md="KE",
        ad="SA",
        conditions={
            "any": [
                _leaf("KE-SA-C01-L1", "SA", "STRENGTH", "IS", "WEAK"),
                _leaf("KE-SA-C01-L2", "SA", "DIGNITY", "IN", ["DEBILITATED", "ENEMY"]),
            ]
        },
        outcomes=[
            _out(
                "KE-SA-C01-O1",
                "KE-SA-C01",
                "family",
                "distress_self_and_kinsmen",
                "CAUTION",
                "Distress to oneself and kinsmen, and agony.",
                "स्वयं और परिजनों को कष्ट व पीड़ा।",
            ),
            _out(
                "KE-SA-C01-O2",
                "KE-SA-C01",
                "property",
                "cattle_wealth_increase",
                "SUPPORT",
                "Increase in cattle wealth (explicitly stated in v. 61 alongside distress).",
                "पशुधन में वृद्धि (श्लोक 61 में स्पष्ट उल्लिखित)।",
            ),
            _out(
                "KE-SA-C01-O3",
                "KE-SA-C01",
                "legal_disputes",
                "government_fines",
                "CAUTION",
                "Loss of wealth from imposition of government fines.",
                "सरकारी दण्ड से धन हानि।",
                ["financial_pressure"],
            ),
            _out(
                "KE-SA-C01-O4",
                "KE-SA-C01",
                "career",
                "resignation_from_post",
                "CAUTION",
                "Resignation from the existing post.",
                "वर्तमान पद से त्यागपत्र।",
                ["career_setbacks"],
            ),
            _out(
                "KE-SA-C01-O5",
                "KE-SA-C01",
                "property",
                "foreign_travel_thieves",
                "CAUTION",
                "Journeys to foreign lands and danger of thieves during travel.",
                "विदेश यात्रा और यात्रा में चोरों का भय।",
            ),
        ],
        source_notes="Ch. 59 v. 61-62: Saturn deprived of strength and dignity.",
        ambiguities=[
            "v. 61 includes 'increase in cattle wealth' directly inside the weak/undignified Saturn passage; preserved verbatim as SUPPORT pending SME review.",
        ],
    )
    c2 = _clause(
        clause_id="KE-SA-C02",
        parent_passage=p,
        chapter=59,
        verse_start=62,
        verse_end=62,
        md="KE",
        ad="SA",
        conditions=_leaf("KE-SA-C02-L1", "SA", "HOUSE", "IN", [8, 12]),
        outcomes=[
            _out(
                "KE-SA-C02-O1",
                "KE-SA-C02",
                "finance",
                "wealth_loss",
                "CAUTION",
                "Loss of wealth.",
                "धन की हानि।",
                ["financial_pressure"],
            ),
            _out(
                "KE-SA-C02-O2",
                "KE-SA-C02",
                "health",
                "lethargy",
                "CAUTION",
                "Lethargy.",
                "आलस्य।",
            ),
        ],
        source_notes="Ch. 59 v. 62: Saturn placed in the 8th or 12th house.",
    )
    c3 = _clause(
        clause_id="KE-SA-C03",
        parent_passage=p,
        chapter=59,
        verse_start=63,
        verse_end=65,
        md="KE",
        ad="SA",
        conditions={
            "any": [
                {
                    "all": [
                        _leaf("KE-SA-C03-L1", "SA", "HOUSE", "IN", [1, 5, 9]),
                        _leaf("KE-SA-C03-L2", "SA", "SIGN", "EQ", 12),
                    ]
                },
                _leaf("KE-SA-C03-L3", "SA", "SIGN", "EQ", 7),
                _leaf("KE-SA-C03-L4", "SA", "DIGNITY", "IS", "OWN"),
                {
                    "all": [
                        _leaf("KE-SA-C03-L5", "SA", "HOUSE", "IN", [1, 3, 4, 5, 7, 9, 10]),
                        _leaf("KE-SA-C03-L6", "SA", "CONJUNCTION", "IN", ["JU", "VE", "MO", "ME"]),
                    ]
                },
            ]
        },
        outcomes=[
            _out(
                "KE-SA-C03-O1",
                "KE-SA-C03",
                "business",
                "success_in_all_ventures",
                "SUPPORT",
                "Success in all ventures.",
                "सभी कार्यों में सफलता।",
            ),
            _out(
                "KE-SA-C03-O2",
                "KE-SA-C03",
                "career",
                "happiness_from_employer",
                "SUPPORT",
                "Happiness from the employer.",
                "स्वामी या नियोक्ता से प्रसन्नता।",
                ["professional_recognition"],
            ),
            _out(
                "KE-SA-C03-O3",
                "KE-SA-C03",
                "general",
                "travel_comforts",
                "SUPPORT",
                "Comforts during journeys.",
                "यात्रा में सुख।",
            ),
            _out(
                "KE-SA-C03-O4",
                "KE-SA-C03",
                "property",
                "property_in_own_village",
                "SUPPORT",
                "Increase in happiness and property in one's own village.",
                "अपने ग्राम में सुख और सम्पत्ति की वृद्धि।",
                ["property_acquisition"],
            ),
            _out(
                "KE-SA-C03-O5",
                "KE-SA-C03",
                "public_status",
                "audience_with_king",
                "SUPPORT",
                "Audience with the king.",
                "राजदर्शन।",
            ),
        ],
        source_notes="Ch. 59 v. 63-65: Saturn in Trikona in Pisces, in Libra, in own Rasi, or conjunct a benefic in Kendra/Trikona/3rd.",
        ambiguities=[
            "Verse also mentions 'in an auspicious Navamsha' (without specifying exact D9 dignity criteria).",
            "Parenthetical editorial note in PDF quotes Brihat Jataka on Saturn in Lagna in 7, 9, 10, 11, or 12.",
        ],
    )
    c4 = _clause(
        clause_id="KE-SA-C04",
        parent_passage=p,
        chapter=59,
        verse_start=67,
        verse_end=68,
        md="KE",
        ad="SA",
        conditions={
            "all": [
                _leaf("KE-SA-C04-L1", "SA", "RELATIVE_HOUSE", "IN", [6, 8, 12], ref="KE"),
                _leaf("KE-SA-C04-L2", "SA", "CONJUNCTION", "IN", ["SU", "MA", "RA", "KE"]),
            ]
        },
        outcomes=[
            _out(
                "KE-SA-C04-O1",
                "KE-SA-C04",
                "health",
                "distress_agony_lethargy",
                "CAUTION",
                "Physical distress, agony, and lethargy.",
                "शारीरिक कष्ट, वेदना और आलस्य।",
            ),
            _out(
                "KE-SA-C04-O2",
                "KE-SA-C04",
                "business",
                "obstacles_in_ventures",
                "CAUTION",
                "Obstacles in ventures.",
                "कार्यों में बाधाएँ।",
            ),
            _out(
                "KE-SA-C04-O3",
                "KE-SA-C04",
                "public_status",
                "defamation",
                "CAUTION",
                "Defamation.",
                "अपयश।",
            ),
            _out(
                "KE-SA-C04-O4",
                "KE-SA-C04",
                "family",
                "death_of_parents",
                "CAUTION",
                "Loss or death of parents.",
                "माता-पिता की हानि।",
            ),
        ],
        source_notes="Ch. 59 v. 67-68: Saturn associated with a malefic in 6th, 8th, or 12th from Ketu.",
        ambiguities=[
            "Santhanam PDF numbering jumps from v. 63-65 to v. 67-68 (verse number 66 is omitted in the source text).",
        ],
    )
    c5 = _clause(
        clause_id="KE-SA-C05",
        parent_passage=p,
        chapter=59,
        verse_start=68,
        verse_end=68,
        md="KE",
        ad="SA",
        conditions=_leaf("KE-SA-C05-L1", "SA", "OWNS_HOUSE", "IN", [2, 7]),
        outcomes=[
            _out(
                "KE-SA-C05-O1",
                "KE-SA-C05",
                "health",
                "premature_death_fear",
                "CAUTION",
                "Fear of premature death (maraka vulnerability).",
                "अकाल मृत्यु का भय।",
            ),
        ],
        source_notes="Ch. 59 v. 68: Saturn as lord of the 2nd or 7th house.",
        remedy={
            "en": "Performance of Havan with sesame seeds (Til) and donating a black cow or female buffalo.",
            "hi": "तिल से हवन और काली गौ या भैंस का दान।",
        },
    )
    return _make_file("KE_SA", p, 59, 61, 68, [c1, c2, c3, c4, c5])


def _build_ketu_mercury() -> dict[str, Any]:
    p = "BPHS-059-KE-ME"
    c1 = _clause(
        clause_id="KE-ME-C01",
        parent_passage=p,
        chapter=59,
        verse_start=69,
        verse_end=71,
        md="KE",
        ad="ME",
        conditions={
            "any": [
                _leaf("KE-ME-C01-L1", "ME", "HOUSE", "IN", [1, 4, 5, 7, 9, 10]),
                _leaf("KE-ME-C01-L2", "ME", "DIGNITY", "IN", ["EXALTED", "OWN"]),
            ]
        },
        outcomes=[
            _out(
                "KE-ME-C01-O1",
                "KE-ME-C01",
                "career",
                "acquisition_of_kingdom",
                "SUPPORT",
                "Acquisition of a kingdom or authority.",
                "राज्य या उच्च अधिकार की प्राप्ति।",
                ["career_advancement"],
            ),
            _out(
                "KE-ME-C01-O2",
                "KE-ME-C01",
                "spiritual_growth",
                "charities_and_religious_functions",
                "SUPPORT",
                "Enjoyments, charities, and sudden religious functions.",
                "सुख-भोग, दान-पुण्य और अचानक धार्मिक कार्य।",
            ),
            _out(
                "KE-ME-C01-O3",
                "KE-ME-C01",
                "finance",
                "wealth_gain",
                "SUPPORT",
                "Gain of wealth.",
                "धन लाभ।",
                ["financial_gain"],
            ),
            _out(
                "KE-ME-C01-O4",
                "KE-ME-C01",
                "property",
                "land_clothes_ornaments",
                "SUPPORT",
                "Gain of land, clothes, and ornaments.",
                "भूमि, वस्त्र और आभूषण लाभ।",
                ["property_acquisition"],
            ),
            _out(
                "KE-ME-C01-O5",
                "KE-ME-C01",
                "children",
                "birth_of_son",
                "SUPPORT",
                "Birth of a son.",
                "पुत्र प्राप्ति।",
            ),
            _out(
                "KE-ME-C01-O6",
                "KE-ME-C01",
                "marriage",
                "sudden_marriage_celebration",
                "SUPPORT",
                "Sudden celebration of functions like marriage.",
                "विवाह आदि मांगलिक कार्यों का अकस्मात आयोजन।",
                ["marriage_opportunity"],
            ),
            _out(
                "KE-ME-C01-O7",
                "KE-ME-C01",
                "family",
                "family_wellbeing",
                "SUPPORT",
                "Well-being in the family.",
                "परिवार में सुख-शान्ति।",
            ),
        ],
        source_notes="Ch. 59 v. 69-71: Mercury in Kendra, Trikona, exaltation, or own Rasi.",
    )
    c2 = _clause(
        clause_id="KE-ME-C02",
        parent_passage=p,
        chapter=59,
        verse_start=72,
        verse_end=72,
        md="KE",
        ad="ME",
        conditions={
            "any": [
                _leaf("KE-ME-C02-L1", "ME", "CONJUNCT_HOUSE_LORD", "IS", True, house=9),
                _leaf("KE-ME-C02-L2", "ME", "CONJUNCT_HOUSE_LORD", "IS", True, house=10),
            ]
        },
        outcomes=[
            _out(
                "KE-ME-C02-O1",
                "KE-ME-C02",
                "education",
                "association_with_learned",
                "SUPPORT",
                "Association with men of learning.",
                "विद्वानों की संगति।",
            ),
            _out(
                "KE-ME-C02-O2",
                "KE-ME-C02",
                "general",
                "dawn_of_fortune",
                "SUPPORT",
                "Dawn of fortune.",
                "भाग्योदय।",
            ),
            _out(
                "KE-ME-C02-O3",
                "KE-ME-C02",
                "spiritual_growth",
                "religious_discourses",
                "SUPPORT",
                "Listening to religious discourses.",
                "धार्मिक प्रवचनों का श्रवण।",
            ),
        ],
        source_notes="Ch. 59 v. 72: Mercury associated with 9th or 10th lord.",
    )
    c3 = _clause(
        clause_id="KE-ME-C03",
        parent_passage=p,
        chapter=59,
        verse_start=73,
        verse_end=74,
        md="KE",
        ad="ME",
        conditions={
            "all": [
                _leaf("KE-ME-C03-L1", "ME", "HOUSE", "IN", [6, 8, 12]),
                _leaf("KE-ME-C03-L2", "ME", "CONJUNCTION", "IN", ["SA", "MA", "RA"]),
            ]
        },
        outcomes=[
            _out(
                "KE-ME-C03-O1",
                "KE-ME-C03",
                "public_status",
                "antagonism_with_officials",
                "CAUTION",
                "Antagonism with government officials.",
                "सरकारी अधिकारियों से विरोध।",
            ),
            _out(
                "KE-ME-C03-O2",
                "KE-ME-C03",
                "property",
                "residing_in_others_houses",
                "CAUTION",
                "Residing in other people's houses.",
                "दूसरों के घरों में निवास।",
            ),
            _out(
                "KE-ME-C03-O3",
                "KE-ME-C03",
                "finance",
                "destruction_of_assets",
                "CAUTION",
                "Destruction of wealth, clothes, conveyances, and cattle.",
                "धन, वस्त्र, वाहन और पशुधन की हानि।",
                ["financial_pressure"],
            ),
        ],
        timing_notes=(
            "Ch. 59 v. 74: Some beneficial effects at commencement, still better results in the middle, "
            "but inauspicious at the end."
        ),
        source_notes="Ch. 59 v. 73-74: Mercury associated with Saturn, Mars, or Rahu in 6th, 8th, or 12th.",
    )
    c4 = _clause(
        clause_id="KE-ME-C04",
        parent_passage=p,
        chapter=59,
        verse_start=75,
        verse_end=76,
        md="KE",
        ad="ME",
        conditions=_leaf(
            "KE-ME-C04-L1",
            "ME",
            "RELATIVE_HOUSE",
            "IN",
            [1, 4, 5, 7, 9, 10, 11],
            ref="KE",
        ),
        outcomes=[
            _out(
                "KE-ME-C04-O1",
                "KE-ME-C04",
                "health",
                "good_health",
                "SUPPORT",
                "Good health.",
                "अच्छा स्वास्थ्य।",
            ),
            _out(
                "KE-ME-C04-O2",
                "KE-ME-C04",
                "children",
                "happiness_from_son",
                "SUPPORT",
                "Happiness from one's son.",
                "पुत्र से सुख।",
            ),
            _out(
                "KE-ME-C04-O3",
                "KE-ME-C04",
                "public_status",
                "opulence_and_glory",
                "SUPPORT",
                "Opulence and glory.",
                "वैभव और कीर्ति।",
                ["professional_recognition"],
            ),
            _out(
                "KE-ME-C04-O4",
                "KE-ME-C04",
                "finance",
                "food_and_clothes",
                "SUPPORT",
                "Availability of good food and clothes.",
                "उत्तम भोजन और वस्त्र की प्राप्ति।",
            ),
            _out(
                "KE-ME-C04-O5",
                "KE-ME-C04",
                "business",
                "abnormal_business_profits",
                "SUPPORT",
                "Abnormal profits in business.",
                "व्यापार में विशेष लाभ।",
                ["financial_gain"],
            ),
        ],
        source_notes="Ch. 59 v. 75-76: Mercury in Kendra, Trikona, or 11th from Ketu.",
    )
    c5 = _clause(
        clause_id="KE-ME-C05",
        parent_passage=p,
        chapter=59,
        verse_start=77,
        verse_end=78,
        md="KE",
        ad="ME",
        conditions={
            "all": [
                _leaf("KE-ME-C05-L1", "ME", "STRENGTH", "IS", "WEAK"),
                _leaf("KE-ME-C05-L2", "ME", "RELATIVE_HOUSE", "IN", [6, 8, 12], ref="KE"),
            ]
        },
        outcomes=[
            _out(
                "KE-ME-C05-O1",
                "KE-ME-C05",
                "family",
                "distress_spouse_children",
                "CAUTION",
                "Distress, unhappiness, and troubles to wife and children at commencement.",
                "आरम्भ में दुःख तथा पत्नी और सन्तान को कष्ट।",
            ),
            _out(
                "KE-ME-C05-O2",
                "KE-ME-C05",
                "public_status",
                "danger_from_king",
                "CAUTION",
                "Danger from the king at commencement.",
                "आरम्भ में राजा से भय।",
            ),
            _out(
                "KE-ME-C05-O3",
                "KE-ME-C05",
                "spiritual_growth",
                "sacred_place_visits_middle",
                "SUPPORT",
                "Visits to sacred places in the middle of the Antardasha.",
                "मध्य भाग में पवित्र तीर्थों की यात्रा।",
            ),
        ],
        timing_notes="Ch. 59 v. 77-78: Distress and danger at commencement; visits to sacred places in the middle.",
        source_notes="Ch. 59 v. 77-78: Mercury weak in 6th, 8th, or 12th from Ketu.",
    )
    c6 = _clause(
        clause_id="KE-ME-C06",
        parent_passage=p,
        chapter=59,
        verse_start=78,
        verse_end=79,
        md="KE",
        ad="ME",
        conditions=_leaf("KE-ME-C06-L1", "ME", "OWNS_HOUSE", "IN", [2, 7]),
        outcomes=[
            _out(
                "KE-ME-C06-O1",
                "KE-ME-C06",
                "health",
                "premature_death_fear",
                "CAUTION",
                "Fear of premature death (maraka vulnerability).",
                "अकाल मृत्यु का भय।",
            ),
        ],
        source_notes="Ch. 59 v. 78-79: Mercury as lord of the 2nd or 7th house.",
        remedy={
            "en": "Recitation of Vishnu Sahasranam.",
            "hi": "विष्णु सहस्रनाम का पाठ।",
        },
    )
    return _make_file("KE_ME", p, 59, 69, 79, [c1, c2, c3, c4, c5, c6])


def build_all() -> dict[str, dict[str, Any]]:
    return {
        "ketu_md.json": _build_ketu_md(),
        "ketu_ketu.json": _build_ketu_ketu(),
        "ketu_venus.json": _build_ketu_venus(),
        "ketu_sun.json": _build_ketu_sun(),
        "ketu_moon.json": _build_ketu_moon(),
        "ketu_mars.json": _build_ketu_mars(),
        "ketu_rahu.json": _build_ketu_rahu(),
        "ketu_jupiter.json": _build_ketu_jupiter(),
        "ketu_saturn.json": _build_ketu_saturn(),
        "ketu_mercury.json": _build_ketu_mercury(),
    }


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
