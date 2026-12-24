"""V8.9 — Build all 10 source-faithful Venus Mahadasha classical JSON files.

Directly derived from verbatim BPHS PDF text (Santhanam edition):
- Ch. 47 v. 78-89 (Venus Mahadasha general principles)
- Ch. 60 v. 1-74 (all nine Venus Antardashas)

Zero generic templates. Every condition tree preserves the exact planets,
reference points (LAGNA / VE), signs, houses, dignities, strength, Navamsha,
combustion, conjunction, aspect, Yogakaraka, and lordship qualifications stated
in each verse. All clauses keep expert_review_status="NOT_REVIEWED" and
scoring_eligibility=False.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "src" / "parashar" / "knowledge" / "classical" / "venus"

SOURCE_BASE = {
    "book": "Brihat Parashara Hora Shastra",
    "edition": "BPHS_SANTHANAM_S3_PDF",
    "url": "https://vedic-astro.s3.amazonaws.com/books/bhrihat_parasara_hora_shastra.pdf",
}

NATURAL_BENEFICS_NO_VE = ["JU", "MO", "ME"]
NATURAL_BENEFICS_NO_MO = ["JU", "VE", "ME"]
NATURAL_MALEFICS_NO_VE = ["SU", "MA", "SA", "RA", "KE"]
NATURAL_MALEFICS_NO_RA = ["SU", "MA", "SA", "KE"]
NATURAL_MALEFICS_NO_KE = ["SU", "MA", "SA", "RA"]
# Natural friends of Venus (BPHS Ch. 3): ME (3, 6) and SA (10, 11).
VE_FRIENDLY_NAVAMSHA = [3, 6, 10, 11]
VE_OWN_NAVAMSHA = [2, 7]
VE_OWN_OR_EXALT_NAVAMSHA = [2, 7, 12]
SA_OWN_NAVAMSHA = [10, 11]

PHASE_THIRD_AMBIGUITY = (
    "Equal AD thirds (START/MIDDLE/END) are an engineering convention. "
    "Exact phase boundaries are unspecified in BPHS."
)
RAKE_MARAKA_AMBIGUITY = (
    "Rahu and Ketu do not own zodiacal signs in Parashari lordship; "
    "Maraka '2nd or 7th lord' wording is approximated via placement in house 2/7 "
    "or conjunction with the 2nd/7th lord."
)
RAKE_DIGNITY_AMBIGUITY = (
    "No canonical Rahu/Ketu exaltation or own-sign mapping is hardcoded in the "
    "evaluator; DIGNITY must be supplied explicitly by chart facts."
)
MALEFIC_ASPECT_AMBIGUITY = (
    "ASPECTED_BY_MALEFIC covers Parashari full aspects of SU, MA, and SA; "
    "nodal aspects of RA/KE are excluded by evaluator convention."
)
NO_DETERMINISTIC_DEATH = (
    "Traditional Maraka/longevity caution only; never a deterministic mortality forecast."
)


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


def _encode(cid: str, default_planet: str, tree: Any) -> dict[str, Any]:
    seq = iter(range(1, 200))

    def bind(node: Any) -> dict[str, Any]:
        if isinstance(node, dict):
            return {k: [bind(n) for n in v] for k, v in node.items()}
        attr, op, value, *rest = node
        ref = rest[0] if rest else ("VE" if attr == "RELATIVE_HOUSE" else "LAGNA")
        planet = rest[1] if len(rest) > 1 else default_planet
        if attr == "CONJUNCT_HOUSE_LORD":
            return _leaf(f"{cid}-L{next(seq)}", planet, attr, op, True, ref, house=int(value))
        return _leaf(f"{cid}-L{next(seq)}", planet, attr, op, value, ref)

    return bind(tree)


def _builder(files: dict[str, dict[str, Any]], ad: str, name: str, first: int, last: int):
    chapter = 47 if ad == "MD" else 60
    passage = "BPHS-047-VE" if ad == "MD" else f"BPHS-060-VE-{ad}"
    planet = "VE" if ad == "MD" else ad
    data: dict[str, Any] = {
        "meta": {
            "period_group": f"VE_{ad}",
            "passage_id": passage,
            "source": {
                **SOURCE_BASE,
                "chapter": chapter,
                "verse_start": first,
                "verse_end": last,
            },
        },
        "clauses": [],
    }
    files[f"venus_{name}.json"] = data

    def add(
        start: int,
        end: int,
        tree: Any,
        direction: str,
        items: list[tuple[Any, ...]],
        *,
        source_notes: str = "",
        timing_notes: str = "",
        ambiguities: list[str] | None = None,
        remedy: dict[str, str] | None = None,
    ) -> None:
        cid = f"VE-{ad}-C{len(data['clauses']) + 1:02d}"
        outcomes = [
            _out(f"{cid}-O{i}", cid, dom, ev, direction, en, hi, list(keys))
            for i, (dom, ev, en, hi, *keys) in enumerate(items, 1)
        ]
        data["clauses"].append(
            _clause(
                clause_id=cid,
                parent_passage=passage,
                chapter=chapter,
                verse_start=start,
                verse_end=end,
                md="VE",
                ad=None if ad == "MD" else ad,
                conditions=_encode(cid, planet, tree),
                outcomes=outcomes,
                timing_notes=timing_notes,
                source_notes=source_notes,
                ambiguities=ambiguities,
                remedy=remedy,
            )
        )

    return add


def _malefic_assoc(malefic_list: list[str]) -> dict[str, Any]:
    return {
        "any": [
            ("CONJUNCTION", "IN", malefic_list),
            ("ASPECTED_BY_MALEFIC", "IS", True),
        ]
    }


def build_all() -> dict[str, dict[str, Any]]:
    files: dict[str, dict[str, Any]] = {}
    sup = "SUPPORT"
    cau = "CAUTION"

    # 1. Venus Mahadasha — BPHS Ch. 47 v. 78-89
    add = _builder(files, "MD", "md", 78, 89)
    add(
        78,
        82,
        {
            "any": [
                ("DIGNITY", "IN", ["EXALTED", "OWN"]),
                ("HOUSE", "IN", [1, 4, 5, 7, 9, 10]),
            ]
        },
        sup,
        [
            ("property", "clothes_ornaments", "Acquisition of fancy clothes and ornaments", "सुन्दर वस्त्र और आभूषणों की प्राप्ति"),
            ("property", "conveyances", "Acquisition of conveyances", "वाहन प्राप्ति", "vehicle_acquisition"),
            ("property", "cattle_land", "Acquisition of cattle and land", "पशुधन और भूमि की प्राप्ति", "property_acquisition"),
            ("health", "sweet_preparations", "Availability of sweet preparations every day", "प्रतिदिन मधुर भोजन की प्राप्ति"),
            ("public_status", "royal_recognition", "Recognition from the sovereign", "राजकीय सम्मान", "professional_recognition"),
            ("general", "arts_festivities", "Luxurious functions of songs and dances by Lakshmi's grace", "लक्ष्मी की कृपा से गीत-नृत्य आदि वैभवपूर्ण आयोजन"),
        ],
        source_notes="Venus in exaltation, own sign, Kendra, or Trikona (v. 78-82).",
    )
    add(
        79,
        82,
        ("DIGNITY", "IS", "MOOLATRIKONA"),
        sup,
        [
            ("career", "kingdom_attainment", "Acquisition of a kingdom or high sovereignty", "राज्य या उच्च अधिकार की प्राप्ति", "promotion"),
            ("property", "house_acquisition", "Acquisition of a house", "गृह प्राप्ति", "property_acquisition"),
            ("children", "children_grandchildren", "Birth of children and grandchildren", "पुत्र और पौत्र की प्राप्ति"),
            ("marriage", "family_marriage", "Celebration of marriage in the family", "परिवार में विवाह समारोह", "marriage_opportunity"),
            ("career", "high_command", "High position like Commander of an Army", "सेनापति जैसा उच्च पद", "promotion"),
            ("relationships", "friends_visit", "Visits of friends", "मित्रों का आगमन"),
            ("finance", "lost_wealth_recovery", "Recovery of lost wealth, property, or kingdom", "खोए धन, सम्पत्ति या राज्य की पुनः प्राप्ति", "financial_gain"),
        ],
        source_notes="Venus in Moolatrikona (v. 79-82).",
        ambiguities=[
            "Moolatrikona range for Venus is Libra 0°-15° in dignity.py; some editions give 0°-20°."
        ],
    )
    add(
        83,
        84,
        ("HOUSE", "IN", [6, 8, 12]),
        cau,
        [
            ("family", "kinsmen_enmity", "Inimical relations with kinsmen", "बन्धु-बान्धवों से शत्रुता", "relationship_difficulties"),
            ("marriage", "wife_distress", "Distress to wife", "पत्नी को कष्ट"),
            ("business", "business_losses", "Losses in business", "व्यवसाय में हानि", "financial_pressure"),
            ("property", "cattle_destruction", "Destruction of cattle", "पशुधन की हानि"),
            ("family", "relation_separation", "Separation from relations", "परिजनों से वियोग"),
        ],
        source_notes="Venus in 6th, 8th, or 12th house from Lagna (v. 83-84).",
    )
    add(
        85,
        87,
        {"all": [("HOUSE", "IS", 4), ("OWNS_HOUSE", "IN", [9, 10])]},
        sup,
        [
            ("career", "country_village_rule", "Rulership of a country or village", "देश या ग्राम का शासन", "promotion"),
            ("spiritual_growth", "pious_deeds", "Pious deeds such as building reservoirs, temples, and grain charity", "तालाब, मन्दिर निर्माण और अन्नदान जैसे पुण्य कार्य", "spiritual_development"),
            ("health", "sweet_food_daily", "Availability of sweet preparations every day", "प्रतिदिन मधुर भोजन की प्राप्ति"),
            ("career", "vigor_in_work", "Vigor in work", "कार्य में उत्साह और पराक्रम"),
            ("public_status", "name_and_fame", "Name and fame", "यश और कीर्ति", "professional_recognition"),
            ("family", "wife_children_joy", "Happiness from wife and children", "पत्नी और सन्तान से सुख"),
        ],
        source_notes="Venus in 4th house as lord of 9th or 10th (v. 85-87).",
        ambiguities=[
            "Verbatim PDF prints 'ch6thty' as OCR corruption for 'charity'."
        ],
    )
    add(
        88,
        89,
        ("OWNS_HOUSE", "IN", [2, 7]),
        cau,
        [
            ("longevity_risk", "physical_troubles", "Physical pains and troubles as Maraka lord (traditional caution)", "मारक भाव (द्वितीय या सप्तम) के स्वामी रूप में शारीरिक पीड़ा और कष्ट"),
        ],
        source_notes="Venus as lord of 2nd or 7th; v. 88 also states sub-period effects are similar.",
        ambiguities=[NO_DETERMINISTIC_DEATH],
        remedy={
            "en": "Perform Shatarudriya or Mrityunjaya Japa in the prescribed manner and donate a cow or female buffalo.",
            "hi": "विधिपूर्वक शतरुद्रीय या महामृत्युंजय जप तथा गाय या भैंस का दान।",
        },
    )

    # 2. Venus–Venus — BPHS Ch. 60 v. 1-11
    add = _builder(files, "VE", "venus", 1, 11)
    add(
        1,
        2,
        {"all": [("HOUSE", "IN", [1, 4, 5, 7, 9, 10, 11]), ("STRENGTH", "IS", "STRONG")]},
        sup,
        [
            ("finance", "wealth_via_brahmins", "Gain of wealth and cattle through Brahmins", "ब्राह्मणों के माध्यम से धन और पशुधन लाभ", "financial_gain"),
            ("children", "son_birth_celebration", "Celebrations on the birth of a son", "पुत्र जन्म का उत्सव"),
            ("health", "wellbeing", "General well-being", "स्वास्थ्य और कुशलता"),
            ("public_status", "royal_recognition", "Recognition from the king", "राजकीय सम्मान", "professional_recognition"),
            ("career", "kingdom_gain", "Acquisition of a kingdom", "राज्य की प्राप्ति", "promotion"),
        ],
        source_notes="Venus in Kendra, Trikona, or 11th and endowed with strength (v. 1-2).",
    )
    add(
        3,
        6,
        {
            "any": [
                ("DIGNITY", "IN", ["EXALTED", "OWN"]),
                ("NAVAMSHA_SIGN", "IN", VE_OWN_OR_EXALT_NAVAMSHA),
            ]
        },
        sup,
        [
            ("property", "new_house", "Construction of a new house", "नए गृह का निर्माण", "property_acquisition"),
            ("health", "sweet_food", "Availability of sweet preparations", "मधुर भोजन की प्राप्ति"),
            ("family", "wife_children_joy", "Happiness to wife and children", "पत्नी और सन्तान को सुख"),
            ("relationships", "friend_company", "Companionship with a friend", "मित्र की संगति"),
            ("spiritual_growth", "grain_charity", "Giving grains and goods in charity", "अन्न आदि का दान", "spiritual_development"),
            ("public_status", "royal_beneficence", "Beneficence of the king", "राजकीय अनुग्रह"),
            ("property", "clothes_vehicles_ornaments", "Gain of clothes, conveyances, and ornaments", "वस्त्र, वाहन और आभूषणों की प्राप्ति", "vehicle_acquisition"),
            ("business", "business_success", "Success in business", "व्यवसाय में सफलता", "financial_gain"),
            ("property", "cattle_increase", "Increase in the number of cattle", "पशुधन में वृद्धि"),
            ("general", "western_journey_garments", "Gain of garments through journeys in the western direction", "पश्चिम दिशा की यात्रा से वस्त्र लाभ"),
        ],
        source_notes="Venus in exaltation, own Rashi, or exalted/own Navamsha (v. 3-6).",
    )
    add(
        7,
        8,
        {
            "all": [
                ("BENEFIC_INFLUENCE", "IS", True),
                ("NAVAMSHA_SIGN", "IN", VE_FRIENDLY_NAVAMSHA),
                ("HOUSE", "IN", [3, 6, 11]),
            ]
        },
        sup,
        [
            ("career", "kingdom_gain", "Acquisition of a kingdom", "राज्य प्राप्ति", "promotion"),
            ("health", "enthusiasm", "Enthusiasm and vitality", "उत्साह वृद्धि"),
            ("public_status", "royal_beneficence", "Beneficence of the king", "राजकीय अनुग्रह"),
            ("family", "family_wellbeing", "Well-being in the family", "परिवार में कुशलता"),
            ("family", "wives_children_wealth", "Increase in wives, children, and wealth", "स्त्री, सन्तान और धन की वृद्धि", "financial_gain"),
        ],
        source_notes="Venus with benefic conjunction/aspect, in friendly Navamsha (ME/SA signs 3, 6, 10, 11), and in 3rd, 6th, or 11th (v. 7-8).",
        ambiguities=[
            "Friendly Navamsha mapped using natural friendship (Naisargika Maitri): Mercury (3, 6) and Saturn (10, 11)."
        ],
    )
    add(
        9,
        10,
        {"all": [("HOUSE", "IN", [6, 8, 12]), _malefic_assoc(NATURAL_MALEFICS_NO_VE)]},
        cau,
        [
            ("legal_disputes", "thieves_danger", "Danger from thieves", "चोरों से भय"),
            ("public_status", "official_antagonism", "Antagonistic relations with government officials", "राजकीय अधिकारियों से विरोध"),
            ("relationships", "friends_kinsmen_loss", "Destruction of friends and kinsmen", "मित्रों और बन्धुओं की हानि", "relationship_difficulties"),
            ("family", "wife_children_distress", "Distress to wife and children", "पत्नी और सन्तान को कष्ट"),
        ],
        source_notes="Venus associated with or aspected by a malefic in 6th, 8th, or 12th (v. 9-10).",
        ambiguities=[MALEFIC_ASPECT_AMBIGUITY],
    )
    add(
        11,
        11,
        ("OWNS_HOUSE", "IN", [2, 7]),
        cau,
        [
            ("longevity_risk", "fear_of_death", "Traditional fear of death as 2nd or 7th lord (caution only)", "द्वितीय या सप्तम भाव के स्वामी रूप में पारम्परिक मृत्यु-भय सावधानी"),
        ],
        source_notes="Venus as lord of 2nd or 7th (v. 11).",
        ambiguities=[NO_DETERMINISTIC_DEATH],
        remedy={
            "en": "Recite Durga Path and give a cow in charity.",
            "hi": "दुर्गा पाठ और गोदान।",
        },
    )

    # 3. Venus–Sun — BPHS Ch. 60 v. 12-20
    add = _builder(files, "SU", "sun", 12, 20)
    add(
        12,
        12,
        ("DIGNITY", "NOT_IN", ["EXALTED", "DEBILITATED"]),
        cau,
        [
            ("health", "agony", "Period of agony", "मानसिक एवं शारीरिक पीड़ा"),
            ("public_status", "royal_wrath", "Wrath of the king", "राजकोप"),
            ("legal_disputes", "coparcener_quarrels", "Quarrels with coparceners", "सहभागियों या बन्धुओं से विवाद", "relationship_difficulties"),
        ],
        source_notes="Sun in any Rashi other than exaltation or debilitation (v. 12).",
        ambiguities=[
            "Santhanam edition explicitly flags v. 12 as likely misworded compared to the Chowkhamba edition, "
            "since Sun normally gives good results outside debilitation; preserved verbatim pending SME review."
        ],
    )
    add(
        13,
        15,
        {
            "any": [
                ("DIGNITY", "IN", ["EXALTED", "OWN"]),
                ("HOUSE", "IN", [1, 2, 4, 5, 7, 9, 10, 11]),
                ("RELATIVE_HOUSE", "IN", [1, 2, 4, 5, 7, 9, 10, 11], "VE"),
            ]
        },
        sup,
        [
            ("finance", "kingdom_wealth", "Acquisition of kingdom and wealth", "राज्य और धन की प्राप्ति", "financial_gain"),
            ("family", "wife_children_joy", "Happiness from wife and children", "पत्नी और सन्तान से सुख"),
            ("career", "employer_joy", "Happiness from employer", "नियोक्ता या स्वामी से सुख"),
            ("relationships", "friends_meeting", "Meeting with friends", "मित्रों से भेंट"),
            ("family", "parents_joy", "Happiness from parents", "माता-पिता से सुख"),
            ("marriage", "marriage", "Marriage", "विवाह", "marriage_opportunity"),
            ("public_status", "name_fame", "Name and fame", "यश और कीर्ति", "professional_recognition"),
            ("general", "fortune_rise", "Betterment of fortune", "भाग्योदय"),
            ("children", "son_birth", "Birth of a son", "पुत्र जन्म"),
        ],
        source_notes="Sun in exaltation, own Rashi, or Kendra/Trikona/2nd/11th from Lagna or from Venus (v. 13-15).",
    )
    add(
        16,
        18,
        {
            "any": [
                ("HOUSE", "IN", [6, 8, 12]),
                ("DIGNITY", "IN", ["DEBILITATED", "ENEMY"]),
            ]
        },
        cau,
        [
            ("health", "distress_agony", "Distress and agony", "पीड़ा और सन्ताप"),
            ("family", "family_distress", "Distress to family members", "परिवारजनों को कष्ट"),
            ("relationships", "harsh_language", "Harsh language", "कटु वाणी"),
            ("family", "father_distress", "Distress to father", "पिता को कष्ट"),
            ("family", "kinsmen_loss", "Loss of kinsmen", "बन्धु-बान्धवों की हानि"),
            ("public_status", "royal_wrath", "Wrath of the king", "राजकोप"),
            ("family", "home_danger", "Danger at home", "घर में भय"),
            ("health", "many_diseases", "Many diseases", "अनेक रोग"),
            ("finance", "agricultural_loss", "Destruction of agricultural production", "कृषि उपज की हानि", "financial_pressure"),
        ],
        source_notes="Sun in 6th, 8th, or 12th, or in debilitation or enemy Rashi (v. 16-18).",
    )
    add(
        19,
        20,
        ("OWNS_HOUSE", "IN", [2, 7]),
        cau,
        [
            ("longevity_risk", "evil_influence", "Evil influence of the planets as 2nd or 7th lord (traditional caution)", "द्वितीय या सप्तम भाव के स्वामी रूप में ग्रहों का अशुभ प्रभाव"),
        ],
        source_notes="Sun as lord of 2nd or 7th (v. 19-20).",
        ambiguities=[NO_DETERMINISTIC_DEATH],
        remedy={
            "en": "Worship of the Sun (Surya Upasana).",
            "hi": "सूर्य की उपासना।",
        },
    )

    # 4. Venus–Moon — BPHS Ch. 60 v. 21-29
    add = _builder(files, "MO", "moon", 21, 29)
    add(
        21,
        23,
        {
            "any": [
                ("DIGNITY", "IN", ["EXALTED", "OWN"]),
                ("CONJUNCT_HOUSE_LORD", "IS", 9),
                ("CONJUNCT_HOUSE_LORD", "IS", 10),
                ("CONJUNCTION", "IN", NATURAL_BENEFICS_NO_MO),
                ("HOUSE", "IN", [1, 4, 5, 7, 9, 10, 11]),
            ]
        },
        sup,
        [
            ("finance", "wealth_vehicles_clothes", "Gain of wealth, conveyances, and clothes by royal beneficence", "राजकृपा से धन, वाहन और वस्त्र लाभ", "financial_gain", "vehicle_acquisition"),
            ("family", "family_joy", "Happiness in the family", "परिवार में सुख"),
            ("public_status", "opulence_glory", "Great opulence and glory", "महान् वैभव और गौरव", "professional_recognition"),
            ("spiritual_growth", "devotion", "Devotion to deities and Brahmins", "देवताओं और ब्राह्मणों में भक्ति", "spiritual_development"),
            ("relationships", "musicians_scholars", "Association with musicians and men of learning, receiving decorations", "संगीतज्ञों व विद्वानों की संगति और सम्मान"),
            ("property", "cattle_gain", "Gain of cows, buffaloes, and other cattle", "गाय, भैंस और अन्य पशुधन लाभ"),
            ("business", "abnormal_profits", "Abnormal profits in business", "व्यवसाय में असाधारण लाभ", "financial_gain"),
            ("family", "brothers_dining", "Dining with brothers", "भाइयों के साथ भोजन"),
        ],
        source_notes="Moon in exaltation, own sign, with 9th/10th lord or benefics, or in Kendra/Trikona/11th (v. 21-23).",
    )
    add(
        24,
        26,
        {
            "any": [
                ("DIGNITY", "IS", "DEBILITATED"),
                ("COMBUST", "IS", True),
                ("HOUSE", "IN", [6, 8, 12]),
                ("RELATIVE_HOUSE", "IN", [6, 8, 12], "VE"),
            ]
        },
        cau,
        [
            ("finance", "wealth_loss", "Loss of wealth", "धन हानि", "financial_pressure"),
            ("health", "fears_distress_agony", "Fears, physical distress, and agony", "भय, शारीरिक कष्ट और सन्ताप"),
            ("public_status", "royal_wrath", "Wrath of the king", "राजकोप"),
            ("general", "foreign_or_pilgrimage", "Journeys to foreign lands or pilgrimage", "विदेश यात्रा या तीर्थयात्रा"),
            ("family", "wife_children_distress", "Distress to wife and children", "पत्नी और सन्तान को कष्ट"),
            ("family", "kinsmen_separation", "Separation from kinsmen", "बन्धु-बान्धवों से वियोग"),
        ],
        source_notes="Moon debilitated, combust, or in 6th/8th/12th from Lagna or Venus (v. 24-26).",
    )
    add(
        27,
        29,
        ("RELATIVE_HOUSE", "IN", [1, 3, 4, 5, 7, 9, 10, 11], "VE"),
        sup,
        [
            ("career", "province_sovereignty", "Sovereignty over a province or village by royal beneficence", "राजकृपा से प्रदेश या ग्राम का अधिकार", "promotion"),
            ("property", "clothes_gain", "Gain of clothes", "वस्त्र लाभ"),
            ("spiritual_growth", "reservoir_construction", "Construction of a reservoir", "जलाशय का निर्माण"),
            ("finance", "wealth_increase", "Increase in wealth", "धन वृद्धि", "financial_gain"),
        ],
        source_notes="Moon in Kendra, Trikona, 3rd, or 11th from Venus (v. 27-29).",
        timing_notes="Physical fitness at commencement; physical distress in the last portion.",
    )
    add(
        27,
        29,
        {
            "all": [
                ("RELATIVE_HOUSE", "IN", [1, 3, 4, 5, 7, 9, 10, 11], "VE"),
                ("AD_PHASE", "IS", "START"),
            ]
        },
        sup,
        [
            ("health", "commencement_fitness", "Physical fitness at commencement of the Antar Dasha", "अन्तर्दशा के आरम्भ में शारीरिक स्वस्थता"),
        ],
        source_notes="VE-MO timing: commencement phase (v. 27-29).",
        timing_notes="START",
        ambiguities=[PHASE_THIRD_AMBIGUITY],
    )
    add(
        27,
        29,
        {
            "all": [
                ("RELATIVE_HOUSE", "IN", [1, 3, 4, 5, 7, 9, 10, 11], "VE"),
                ("AD_PHASE", "IS", "END"),
            ]
        },
        cau,
        [
            ("health", "end_distress", "Physical distress in the last portion of the Antar Dasha", "अन्तर्दशा के अन्तिम भाग में शारीरिक कष्ट"),
        ],
        source_notes="VE-MO timing: ending phase (v. 27-29).",
        timing_notes="END",
        ambiguities=[PHASE_THIRD_AMBIGUITY],
    )

    # 5. Venus–Mars — BPHS Ch. 60 v. 30-35
    add = _builder(files, "MA", "mars", 30, 35)
    add(
        30,
        31,
        {
            "any": [
                ("HOUSE", "IN", [1, 4, 5, 7, 9, 10, 11]),
                ("DIGNITY", "IN", ["EXALTED", "OWN"]),
                ("CONJUNCT_HOUSE_LORD", "IS", 1),
                ("CONJUNCT_HOUSE_LORD", "IS", 9),
                ("CONJUNCT_HOUSE_LORD", "IS", 10),
            ]
        },
        sup,
        [
            ("career", "kingdom_gain", "Acquisition of a kingdom", "राज्य प्राप्ति", "promotion"),
            ("property", "property_land", "Acquisition of property and land", "सम्पत्ति और भूमि प्राप्ति", "property_acquisition"),
            ("property", "clothes_ornaments", "Acquisition of clothes and ornaments", "वस्त्र और आभूषणों की प्राप्ति"),
            ("general", "desired_objects", "Acquisition of desired objects", "इच्छित वस्तुओं की प्राप्ति"),
        ],
        source_notes="Mars in Kendra/Trikona/11th, exaltation/own sign, or with 1st/9th/10th lord (v. 30-31).",
    )
    add(
        32,
        34,
        {
            "any": [
                ("HOUSE", "IN", [6, 8, 12]),
                ("RELATIVE_HOUSE", "IN", [6, 8, 12], "VE"),
            ]
        },
        cau,
        [
            ("health", "cold_fever", "Fever from cold", "शीत ज्वर"),
            ("family", "parents_disease", "Diseases (like fever) to parents", "माता-पिता को ज्वर आदि रोग"),
            ("career", "position_loss", "Loss of position", "पद हानि", "career_setbacks"),
            ("relationships", "quarrels", "Quarrels", "कलह और विवाद", "relationship_difficulties"),
            ("public_status", "official_antagonism", "Antagonism with the king and government officials", "राजा और अधिकारियों से विरोध"),
            ("finance", "extravagance", "Extravagant expenditure", "अत्यधिक व्यय", "financial_pressure"),
        ],
        source_notes="Mars in 6th, 8th, or 12th from Lagna or from Venus (v. 32-34).",
    )
    add(
        35,
        35,
        ("OWNS_HOUSE", "IN", [2, 7]),
        cau,
        [
            ("longevity_risk", "physical_distress", "Physical distress as 2nd or 7th lord", "द्वितीय या सप्तम भाव के स्वामी रूप में शारीरिक कष्ट"),
            ("career", "profession_losses", "Losses in profession", "व्यवसाय में हानि", "career_setbacks"),
            ("property", "village_land_loss", "Loss of village or land", "ग्राम या भूमि की हानि", "financial_pressure"),
        ],
        source_notes="Mars as lord of 2nd or 7th (v. 35).",
        ambiguities=[NO_DETERMINISTIC_DEATH],
    )

    # 6. Venus–Rahu — BPHS Ch. 60 v. 36-44
    add = _builder(files, "RA", "rahu", 36, 44)
    add(
        36,
        37,
        {
            "any": [
                ("HOUSE", "IN", [1, 4, 5, 7, 9, 10, 11]),
                ("DIGNITY", "IN", ["EXALTED", "OWN"]),
                ("BENEFIC_INFLUENCE", "IS", True),
            ]
        },
        sup,
        [
            ("general", "great_enjoyment", "Great enjoyment", "महान सुख-भोग"),
            ("finance", "wealth_gain", "Gain of wealth", "धन लाभ", "financial_gain"),
            ("relationships", "friends_visit", "Visits of friends", "मित्रों का आगमन"),
            ("general", "successful_journeys", "Successful journeys", "सफल यात्राएँ"),
            ("property", "cattle_land", "Gain of cattle and land", "पशुधन और भूमि लाभ", "property_acquisition"),
        ],
        source_notes="Rahu in Kendra/Trikona/11th, exaltation/own sign, or benefic conjunction/aspect (v. 36-37).",
        ambiguities=[RAKE_DIGNITY_AMBIGUITY],
    )
    add(
        38,
        41,
        ("HOUSE", "IN", [3, 6, 10, 11]),
        sup,
        [
            ("general", "enjoyments_enthusiasm", "Enjoyments and enthusiasm", "सुख-भोग और उत्साह"),
            ("legal_disputes", "enemy_destruction", "Destruction of enemy", "शत्रु का नाश"),
            ("public_status", "royal_beneficence", "Beneficence of the king", "राजकीय अनुग्रह"),
            ("general", "foreign_success", "Successful foreign journeys with safe return to homeland", "विदेश यात्रा में सफलता और सकुशल स्वदेश वापसी"),
            ("spiritual_growth", "brahmin_blessings", "Blessings from Brahmins and auspicious visits to holy places", "ब्राह्मणों का आशीर्वाद और तीर्थयात्रा के शुभ फल", "spiritual_development"),
        ],
        source_notes="Rahu in 3rd, 6th, 10th, or 11th house (v. 38-41).",
        timing_notes="Good effects up to 5 months from commencement; danger from fevers and indigestion at the end.",
    )
    add(
        38,
        39,
        {"all": [("HOUSE", "IN", [3, 6, 10, 11]), ("AD_PHASE", "IS", "START")]},
        sup,
        [
            ("general", "first_five_months_good", "Good effects during the opening portion (text gives up to 5 months)", "अन्तर्दशा के आरम्भिक भाग (मूल पाठ: पाँच माह तक) में शुभ फल"),
        ],
        source_notes="VE-RA timing: opening 5 months mapped to START phase (v. 38-39).",
        timing_notes="START (textual window: up to 5 months)",
        ambiguities=[
            "Text specifies 'up to 5 months from commencement'; mapped to AD_PHASE=START as an engineering approximation."
        ],
    )
    add(
        38,
        39,
        {"all": [("HOUSE", "IN", [3, 6, 10, 11]), ("AD_PHASE", "IS", "END")]},
        cau,
        [
            ("health", "fever_indigestion", "Danger from fevers and indigestion at the end of the Antar Dasha", "अन्तर्दशा के अन्त में ज्वर और अपच का भय"),
        ],
        source_notes="VE-RA timing: ending phase (v. 38-39).",
        timing_notes="END",
        ambiguities=[PHASE_THIRD_AMBIGUITY],
    )
    add(
        40,
        41,
        ("HOUSE", "IN", [3, 6, 10, 11]),
        cau,
        [
            ("business", "venture_journey_obstacles", "Obstacles in ventures and journeys, and worries alongside royal enjoyments", "राजसी सुखों के साथ उद्यम व यात्राओं में बाधाएँ और चिन्ता"),
        ],
        source_notes="Explicit caveat in v. 40-41 accompanying Rahu in 3/6/10/11.",
    )
    add(
        42,
        44,
        {
            "all": [
                ("RELATIVE_HOUSE", "IN", [8, 12], "VE"),
                _malefic_assoc(NATURAL_MALEFICS_NO_RA),
            ]
        },
        cau,
        [
            ("family", "self_parents_harm", "Inauspicious effects on oneself and one's parents", "स्वयं और माता-पिता पर अशुभ प्रभाव"),
            ("relationships", "people_antagonism", "Antagonism with people", "लोगों से विरोध", "relationship_difficulties"),
        ],
        source_notes="Rahu associated with a malefic in 8th or 12th from Venus (v. 42-44).",
        ambiguities=[MALEFIC_ASPECT_AMBIGUITY],
    )
    add(
        42,
        44,
        {
            "any": [
                ("HOUSE", "IN", [2, 7]),
                ("CONJUNCT_HOUSE_LORD", "IS", 2),
                ("CONJUNCT_HOUSE_LORD", "IS", 7),
            ]
        },
        cau,
        [
            ("longevity_risk", "physical_distress", "Physical distress as Maraka indicator (traditional caution)", "मारक संकेत के रूप में शारीरिक कष्ट"),
        ],
        source_notes="Rahu as 2nd or 7th lord (v. 42-44).",
        ambiguities=[RAKE_MARAKA_AMBIGUITY, NO_DETERMINISTIC_DEATH],
        remedy={
            "en": "Perform Mrityunjaya Japa.",
            "hi": "महामृत्युंजय जप।",
        },
    )

    # 7. Venus–Jupiter — BPHS Ch. 60 v. 45-51
    add = _builder(files, "JU", "jupiter", 45, 51)
    add(
        45,
        48,
        {
            "any": [
                ("DIGNITY", "IN", ["EXALTED", "OWN"]),
                ("HOUSE", "IN", [1, 4, 5, 7, 9, 10]),
                ("RELATIVE_HOUSE", "IN", [1, 4, 5, 7, 9, 10], "VE"),
            ]
        },
        sup,
        [
            ("career", "kingdom_recovery", "Recovery of lost kingdom", "खोए राज्य की पुनः प्राप्ति", "promotion"),
            ("property", "grains_clothes_property", "Acquisition of desired grains, clothes, and property", "इच्छित अन्न, वस्त्र और सम्पत्ति प्राप्ति", "property_acquisition"),
            ("finance", "reverence_wealth", "Reverence from friends and king, and gain of wealth", "मित्र व राजा से सम्मान तथा धन लाभ", "financial_gain"),
            ("public_status", "royal_recognition_repute", "Recognition from the king and good reputation", "राजकीय सम्मान और सुयश", "professional_recognition"),
            ("property", "conveyances", "Gain of conveyances", "वाहन लाभ", "vehicle_acquisition"),
            ("spiritual_growth", "shastra_study", "Association with employer and learned men; industrious study of Shastras", "स्वामी व विद्वानों की संगति और शास्त्रों का अध्ययन", "spiritual_development"),
            ("children", "son_birth", "Birth of a son", "पुत्र जन्म"),
            ("family", "parents_son_joy", "Satisfaction, visits of close friends, happiness to parents and son", "सन्तोष, घनिष्ठ मित्रों का आगमन, माता-पिता और पुत्र को सुख"),
        ],
        source_notes="Jupiter in exaltation, own Rashi, or Kendra/Trikona from Lagna or from Venus (v. 45-48).",
    )
    add(
        49,
        50,
        {
            "all": [
                ("RELATIVE_HOUSE", "IN", [6, 8, 12], "VE"),
                _malefic_assoc(NATURAL_MALEFICS_NO_VE),
            ]
        },
        cau,
        [
            ("legal_disputes", "king_thieves_danger", "Danger from the king and thieves", "राजा और चोरों से भय"),
            ("family", "self_kinsmen_distress", "Distress to oneself and kinsmen", "स्वयं और बन्धुओं को कष्ट"),
            ("relationships", "quarrels", "Quarrels", "कलह", "relationship_difficulties"),
            ("health", "mental_agony", "Mental agony", "मानसिक पीड़ा"),
            ("career", "position_loss", "Loss of position", "पद हानि", "career_setbacks"),
            ("general", "foreign_exile", "Going away to foreign lands", "विदेश गमन"),
            ("health", "many_diseases", "Danger of many kinds of diseases", "अनेक प्रकार के रोगों का भय"),
        ],
        source_notes="Jupiter in 6th, 8th, or 12th from Venus and associated with a malefic (v. 49-50).",
        ambiguities=[MALEFIC_ASPECT_AMBIGUITY],
    )
    add(
        51,
        51,
        ("OWNS_HOUSE", "IN", [2, 7]),
        cau,
        [
            ("longevity_risk", "physical_distress", "Physical distress as 2nd or 7th lord (traditional caution)", "द्वितीय या सप्तम भाव के स्वामी रूप में शारीरिक कष्ट"),
        ],
        source_notes="Jupiter as lord of 2nd or 7th (v. 51).",
        ambiguities=[NO_DETERMINISTIC_DEATH],
        remedy={
            "en": "Perform Mrityunjaya Japa.",
            "hi": "महामृत्युंजय जप।",
        },
    )

    # 8. Venus–Saturn — BPHS Ch. 60 v. 52-59
    add = _builder(files, "SA", "saturn", 52, 59)
    add(
        52,
        54,
        {
            "any": [
                ("DIGNITY", "IN", ["EXALTED", "OWN"]),
                ("HOUSE", "IN", [1, 4, 5, 7, 9, 10]),
                ("NAVAMSHA_SIGN", "IN", SA_OWN_NAVAMSHA),
            ]
        },
        sup,
        [
            ("general", "great_enjoyments", "Great enjoyments", "महान सुख-भोग"),
            ("relationships", "friends_kinsmen_visit", "Visits of friends and kinsmen", "मित्रों और बन्धुओं का आगमन"),
            ("public_status", "royal_recognition", "Recognition from the king", "राजकीय सम्मान", "professional_recognition"),
            ("children", "daughter_birth", "Birth of a daughter", "कन्या जन्म"),
            ("spiritual_growth", "holy_places", "Visits to holy places and sacred shrines", "तीर्थों और पवित्र स्थलों की यात्रा", "spiritual_development"),
            ("career", "authority_conferred", "Conferment of authority by the king", "राजा द्वारा अधिकार प्रदान", "promotion"),
        ],
        source_notes="Saturn in exaltation, own Rashi, Kendra/Trikona, or own Navamsha (10, 11) (v. 52-54).",
    )
    add(
        55,
        57,
        ("DIGNITY", "IS", "DEBILITATED"),
        cau,
        [
            ("health", "lethargy", "Lethargy", "आलस्य"),
            ("finance", "excess_expenditure", "Expenditure exceeding income", "आय से अधिक व्यय", "financial_pressure"),
        ],
        source_notes="Saturn in debilitation Rashi (v. 55-57).",
    )
    add(
        55,
        57,
        {
            "any": [
                ("HOUSE", "IN", [8, 11, 12]),
                ("RELATIVE_HOUSE", "IN", [8, 11, 12], "VE"),
            ]
        },
        cau,
        [
            ("family", "family_stress", "Stress to parents, wife, and children", "माता-पिता, पत्नी और सन्तान को तनाव"),
            ("general", "foreign_travel", "Going away to foreign lands", "विदेश गमन"),
            ("career", "profession_losses", "Losses in profession", "व्यवसाय में हानि", "career_setbacks"),
            ("property", "cattle_destruction", "Destruction of cattle", "पशुधन की हानि"),
        ],
        source_notes="Saturn in 8th, 11th, or 12th from Lagna or from Venus (v. 55-57).",
        timing_notes="Distresses appear at the commencement of the Antar Dasha.",
        ambiguities=[
            "Verbatim Santhanam PDF lists 8th, 11th, or 12th (NOT 6th); "
            "inclusion of the 11th house as adverse is preserved verbatim pending SME review."
        ],
    )
    add(
        55,
        57,
        {
            "all": [
                {
                    "any": [
                        ("HOUSE", "IN", [8, 11, 12]),
                        ("RELATIVE_HOUSE", "IN", [8, 11, 12], "VE"),
                    ]
                },
                ("AD_PHASE", "IS", "START"),
            ]
        },
        cau,
        [
            ("general", "commencement_troubles", "Many kinds of distresses and troubles at commencement of the Antar Dasha", "अन्तर्दशा के आरम्भ में अनेक प्रकार के कष्ट"),
        ],
        source_notes="VE-SA timing: commencement distress (v. 55-57).",
        timing_notes="START",
        ambiguities=[PHASE_THIRD_AMBIGUITY],
    )
    add(
        57,
        59,
        ("OWNS_HOUSE", "IN", [2, 7]),
        cau,
        [
            ("longevity_risk", "physical_distress", "Physical distress as 2nd or 7th lord (traditional caution)", "द्वितीय या सप्तम भाव के स्वामी रूप में शारीरिक कष्ट"),
        ],
        source_notes="Saturn as lord of 2nd or 7th (v. 57-59).",
        ambiguities=[NO_DETERMINISTIC_DEATH],
        remedy={
            "en": "Havan with sesame seeds (Til), Mrityunjaya Japa, and Durga Saptashati Path (personally or through a Brahmin).",
            "hi": "तिल से हवन, महामृत्युंजय जप और दुर्गा सप्तशती पाठ (स्वयं या ब्राह्मण द्वारा)।",
        },
    )

    # 9. Venus–Mercury — BPHS Ch. 60 v. 60-66
    add = _builder(files, "ME", "mercury", 60, 66)
    add(
        60,
        62,
        {
            "any": [
                ("HOUSE", "IN", [1, 4, 5, 7, 9, 10, 11]),
                ("RELATIVE_HOUSE", "IN", [1, 4, 5, 7, 9, 10, 11], "VE"),
                ("DIGNITY", "IN", ["EXALTED", "OWN"]),
            ]
        },
        sup,
        [
            ("general", "dawn_of_fortune", "Dawn of fortune", "भाग्योदय"),
            ("children", "son_birth", "Birth of a son", "पुत्र जन्म"),
            ("legal_disputes", "court_wealth", "Gain of wealth through court judgment", "न्यायालय के निर्णय से धन लाभ", "financial_gain"),
            ("spiritual_growth", "purana_listening", "Listening to stories from the Puranas", "पुराण कथा श्रवण", "spiritual_development"),
            ("relationships", "poets_company", "Association with persons competent in poetry", "कवियों और विद्वानों की संगति"),
            ("relationships", "close_friends_visit", "Visits of close friends", "घनिष्ठ मित्रों का आगमन"),
            ("career", "employer_joy", "Happiness from employer", "नियोक्ता से सुख"),
            ("health", "sweet_preparations", "Availability of sweetish preparations", "मधुर भोजन की प्राप्ति"),
        ],
        source_notes="Mercury in Kendra/Trikona/11th from Lagna or Venus, or exaltation/own sign (v. 60-62).",
    )
    me_affliction = {
        "any": [
            ("RELATIVE_HOUSE", "IN", [6, 8, 12], "VE"),
            ("STRENGTH", "IS", "WEAK"),
            ("CONJUNCTION", "IN", NATURAL_MALEFICS_NO_VE),
            ("ASPECTED_BY_MALEFIC", "IS", True),
        ]
    }
    add(
        63,
        65,
        me_affliction,
        cau,
        [
            ("health", "agony", "Agony", "पीड़ा"),
            ("property", "cattle_loss", "Loss of cattle", "पशुधन हानि"),
            ("general", "others_houses", "Residence in other people's houses", "दूसरों के घरों में निवास"),
            ("business", "business_losses", "Losses in business", "व्यवसाय में हानि", "financial_pressure"),
        ],
        source_notes="Mercury in 6th/8th/12th from Venus, weak, or associated with a malefic (v. 63-65).",
        timing_notes="Some good effects at commencement, moderate in middle, fever distress at end.",
        ambiguities=[MALEFIC_ASPECT_AMBIGUITY],
    )
    add(
        63,
        65,
        {"all": [me_affliction, ("AD_PHASE", "IS", "START")]},
        sup,
        [
            ("general", "start_good", "Some good effects at commencement", "आरम्भ में कुछ शुभ फल"),
        ],
        source_notes="VE-ME timing: commencement phase (v. 63-65).",
        timing_notes="START",
        ambiguities=[PHASE_THIRD_AMBIGUITY],
    )
    add(
        63,
        65,
        {"all": [me_affliction, ("AD_PHASE", "IS", "MIDDLE")]},
        sup,
        [
            ("general", "middle_moderate", "Moderate effects in the middle portion", "मध्य भाग में मध्यम फल"),
        ],
        source_notes="VE-ME timing: middle phase (v. 63-65).",
        timing_notes="MIDDLE",
        ambiguities=[PHASE_THIRD_AMBIGUITY],
    )
    add(
        63,
        65,
        {"all": [me_affliction, ("AD_PHASE", "IS", "END")]},
        cau,
        [
            ("health", "end_fever", "Distress from fever at the end of the Antar Dasha", "अन्तर्दशा के अन्त में ज्वर से कष्ट"),
        ],
        source_notes="VE-ME timing: ending phase (v. 63-65).",
        timing_notes="END",
        ambiguities=[PHASE_THIRD_AMBIGUITY],
    )
    add(
        66,
        66,
        ("OWNS_HOUSE", "IN", [2, 7]),
        cau,
        [
            ("longevity_risk", "physical_distress", "Physical distress as 2nd or 7th lord (traditional caution)", "द्वितीय या सप्तम भाव के स्वामी रूप में शारीरिक कष्ट"),
        ],
        source_notes="Mercury as lord of 2nd or 7th (v. 66).",
        ambiguities=[NO_DETERMINISTIC_DEATH],
        remedy={
            "en": "Recitation of Vishnu Sahasranam.",
            "hi": "विष्णु सहस्रनाम का पाठ।",
        },
    )

    # 10. Venus–Ketu — BPHS Ch. 60 v. 67-74
    add = _builder(files, "KE", "ketu", 67, 74)
    ke_strong = {
        "any": [
            ("DIGNITY", "IN", ["EXALTED", "OWN"]),
            ("CONJUNCT_WITH_FUNCTIONAL_YOGAKARAKA", "IS", True),
        ]
    }
    add(
        67,
        69,
        ke_strong,
        sup,
        [
            ("health", "sweet_preparations", "Availability of sweetish preparations", "मधुर भोजन की प्राप्ति"),
            ("career", "abnormal_profession_gains", "Abnormal gains in profession", "व्यवसाय या कर्मक्षेत्र में असाधारण लाभ", "financial_gain"),
            ("property", "cattle_increase", "Increase in cattle wealth", "पशुधन में वृद्धि"),
        ],
        source_notes="Ketu in exaltation, own Rashi, or related to a Yogakaraka planet (v. 67-69).",
        timing_notes="Auspicious from commencement; moderate with occasional distress in middle; victory in war at end.",
        ambiguities=[
            RAKE_DIGNITY_AMBIGUITY,
            "Santhanam notes explicitly: '(It is not laid down anywhere, in which House Ketu does get positional strength)'.",
        ],
    )
    add(
        69,
        69,
        {"all": [ke_strong, ("AD_PHASE", "IS", "MIDDLE")]},
        cau,
        [
            ("general", "middle_moderate_distress", "Moderate results with occasional feeling of distress in middle portion", "मध्य भाग में मध्यम फल और कभी-कभी कष्ट की अनुभूति"),
        ],
        source_notes="VE-KE timing: middle phase (v. 69).",
        timing_notes="MIDDLE",
        ambiguities=[PHASE_THIRD_AMBIGUITY],
    )
    add(
        69,
        69,
        {"all": [ke_strong, ("AD_PHASE", "IS", "END")]},
        sup,
        [
            ("legal_disputes", "victory_in_war", "Definite victory in war or opposition at the end of the Antar Dasha", "अन्तर्दशा के अन्त में युद्ध या विरोध में निश्चित विजय"),
        ],
        source_notes="VE-KE timing: ending phase (v. 69).",
        timing_notes="END",
        ambiguities=[PHASE_THIRD_AMBIGUITY],
    )
    add(
        70,
        72,
        {
            "any": [
                ("RELATIVE_HOUSE", "IN", [8, 12], "VE"),
                ("CONJUNCTION", "IN", NATURAL_MALEFICS_NO_KE),
                ("ASPECTED_BY_MALEFIC", "IS", True),
            ]
        },
        cau,
        [
            ("health", "snakes_thieves_wounds", "Danger from snakes, thieves, and wounds", "सर्प, चोर और घावों से भय"),
            ("health", "thinking_loss_headache", "Loss of power of thinking, headache, and agony", "चिन्तन शक्ति की हानि, सिरदर्द और पीड़ा"),
            ("relationships", "causeless_quarrels", "Quarrels without cause or reason", "अकारण कलह और विवाद", "relationship_difficulties"),
            ("health", "diabetes", "Diabetes risk (traditional indication)", "मधुमेह सम्बन्धी पारम्परिक संकेत"),
            ("finance", "excess_expenditure", "Excessive expenditure", "अत्यधिक व्यय", "financial_pressure"),
            ("family", "wife_children_antagonism", "Antagonism with wife and children", "पत्नी और सन्तान से विरोध"),
            ("general", "foreign_land", "Going away to foreign land", "विदेश गमन"),
            ("business", "venture_losses", "Loss in ventures", "उद्यम में हानि"),
        ],
        source_notes="Ketu in 8th or 12th from Venus, or associated with a malefic (v. 70-72).",
        ambiguities=[MALEFIC_ASPECT_AMBIGUITY],
    )
    add(
        73,
        74,
        {
            "any": [
                ("HOUSE", "IN", [2, 7]),
                ("CONJUNCT_HOUSE_LORD", "IS", 2),
                ("CONJUNCT_HOUSE_LORD", "IS", 7),
            ]
        },
        cau,
        [
            ("longevity_risk", "physical_distress", "Physical distress as Maraka indicator (traditional caution)", "मारक संकेत के रूप में शारीरिक कष्ट"),
        ],
        source_notes="Ketu as 2nd or 7th lord (v. 73-74). Text also advises appeasing Venus.",
        ambiguities=[RAKE_MARAKA_AMBIGUITY, NO_DETERMINISTIC_DEATH],
        remedy={
            "en": "Mrityunjaya Japa, giving a goat in charity, and remedial measures for appeasing Venus.",
            "hi": "महामृत्युंजय जप, बकरी का दान और शुक्र की शान्ति के उपाय।",
        },
    )

    return files


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    all_files = build_all()
    total_clauses = 0
    total_outcomes = 0
    for fname, payload in all_files.items():
        path = OUT_DIR / fname
        path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        cl_count = len(payload["clauses"])
        out_count = sum(len(c["outcomes"]) for c in payload["clauses"])
        total_clauses += cl_count
        total_outcomes += out_count
        print(f"Wrote {fname}: {cl_count} clauses, {out_count} outcomes")
    print(f"Total: {len(all_files)} files, {total_clauses} clauses, {total_outcomes} outcomes")


if __name__ == "__main__":
    main()
