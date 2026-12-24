"""V8.3 — Build all 10 source-faithful Moon Mahadasha classical JSON files.

Directly derived from verbatim BPHS PDF text (Santhanam edition):
- Ch. 47 v. 16-26 (Moon Mahadasha general principles)
- Ch. 53 v. 1-70 (all nine Moon Antardashas)

Zero generic templates. Every condition tree preserves the exact planets,
reference points (LAGNA / MO), signs, houses, dignities, waning/strength,
Navamsha, conjunction, aspect, Yogakaraka, and lordship qualifications stated
in each verse. All clauses keep expert_review_status="NOT_REVIEWED" and
scoring_eligibility=False.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "src" / "parashar" / "knowledge" / "classical" / "moon"

SOURCE_BASE = {
    "book": "Brihat Parashara Hora Shastra",
    "edition": "BPHS_SANTHANAM_S3_PDF",
    "url": "https://vedic-astro.s3.amazonaws.com/books/bhrihat_parasara_hora_shastra.pdf",
}

MALEFICS = ["SU", "MA", "SA", "RA", "KE"]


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
    ad: str | None,
    conditions: dict[str, Any],
    outcomes: list[dict[str, Any]],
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
        "period": {"md": "MO", "ad": ad, "pd": None},
        "scope": "MD_ONLY" if ad is None else "MD_AD",
        "unconditional": False,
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


def _encode(cid: str, planet: str, spec: Any) -> dict[str, Any]:
    seq = iter(range(1, 200))

    def build(node: Any) -> dict[str, Any]:
        if isinstance(node, dict):
            return {k: [build(child) for child in v] for k, v in node.items()}
        attr, value = node[0], node[1]
        ref = node[2] if len(node) > 2 else "LAGNA"
        lid = f"{cid}-L{next(seq)}"
        if attr == "CONJUNCT_HOUSE_LORD":
            return _leaf(lid, planet, attr, "IS", True, ref, house=int(value))
        if attr in ("HOUSE_FROM_MOON", "HOUSE_FROM_MD"):
            op = "IN" if isinstance(value, list) else "IS"
            return _leaf(lid, planet, attr, op, value, "MO")
        op = "IN" if isinstance(value, list) else "IS"
        return _leaf(lid, planet, attr, op, value, ref)

    return build(spec)


# (event, domain, en, hi, event_keys)
EFFECTS: dict[str, tuple[str, str, str, str, list[str]]] = {
    "opulence": ("finance", "Opulence, glory and good fortune", "वैभव, यश और सौभाग्य", ["financial_gain"]),
    "gain": ("finance", "Gain of wealth", "धन लाभ", ["financial_gain"]),
    "extra_gain": ("finance", "Extraordinary gains of wealth and luxuries", "असाधारण धन और विलास लाभ", ["financial_gain"]),
    "loss": ("finance", "Loss of wealth", "धन हानि", ["financial_pressure"]),
    "auspicious_home": ("family", "Auspicious functions and celebrations at home", "घर में मांगलिक कार्य और उत्सव", []),
    "govt_high_pos": ("career", "Attainment of high government position", "शासन में उच्च पद की प्राप्ति", ["promotion", "professional_recognition"]),
    "govt_honour": ("public_status", "Recognition and favours from the government", "राजकीय सम्मान और अनुग्रह", ["professional_recognition"]),
    "govt_hostility": ("public_status", "Antagonism or danger from government authorities", "शासन से विरोध या भय", []),
    "govt_close": ("public_status", "Close relations with authorities and learned persons", "शासन और विद्वानों से निकट सम्बन्ध", ["professional_recognition"]),
    "kingdom": ("career", "Acquisition of kingdom or high authority", "राज्य या उच्च अधिकार प्राप्ति", ["promotion"]),
    "recover_kingdom": ("career", "Recovery of lost position, kingdom and wealth", "खोये हुए पद, राज्य और धन की पुनः प्राप्ति", ["promotion", "financial_gain"]),
    "vehicles": ("property", "Acquisition of conveyances and comforts", "वाहन और सुख सुविधाओं की प्राप्ति", ["vehicle_acquisition"]),
    "clothes": ("property", "Gain of clothes and ornaments", "वस्त्र और आभूषण लाभ", []),
    "jewels": ("property", "Acquisition of pearls, corals and jewels", "मोती, मूंगा और रत्न प्राप्ति", []),
    "children": ("children", "Birth of children or happiness from children", "सन्तान प्राप्ति या सन्तान सुख", []),
    "son_birth": ("children", "Birth of a son and gains from progeny", "पुत्र प्राप्ति और सन्तान से लाभ", []),
    "child_spouse_distress": ("relationships", "Distress or quarrels involving spouse and children", "जीवनसाथी और सन्तान सम्बन्धी कष्ट या विवाद", ["relationship_difficulties"]),
    "family_happiness": ("family", "Happiness to spouse, children and family", "जीवनसाथी, सन्तान और परिवार सुख", []),
    "cattle": ("property", "Acquisition of cattle and livestock", "पशुधन लाभ", []),
    "cattle_distress": ("property", "Distress or loss of cattle", "पशुधन हानि या कष्ट", []),
    "intermittent_comfort": ("general", "Happiness and relief off and on", "कभी-कभी सुख और राहत", []),
    "intermittent_trouble": ("general", "Troubles occurring intermittently", "समय-समय पर बाधाएँ और कष्ट", []),
    "mental_tension": ("health", "Mental tension and agony", "मानसिक तनाव और पीड़ा", []),
    "poor_judgement": ("general", "Clouded judgement and lethargy", "विवेक में कमी और आलस्य", []),
    "employee_trouble": ("career", "Trouble or antagonism with employees", "कर्मचारियों से कष्ट या विरोध", []),
    "mother_distress": ("family", "Distress or concern for mother", "माता को कष्ट या चिन्ता", []),
    "position_loss": ("career", "Loss of position or status", "पद और प्रतिष्ठा की हानि", ["career_setbacks"]),
    "imprisonment": ("legal_disputes", "Risk of imprisonment or confinement", "बन्धन या कारावास की आशंका", []),
    "kin_loss": ("family", "Separation from or loss of kinsmen", "बन्धु-बान्धवों से वियोग या हानि", []),
    "devotion": ("spiritual_growth", "Devotion to deities, preceptor and religious hymns", "देव-गुरु भक्ति और धार्मिक आस्था", ["spiritual_development"]),
    "isht_grace": ("spiritual_growth", "Beneficence of Isht Devata and spiritual merit", "इष्ट देवता की कृपा और पुण्य वृद्धि", ["spiritual_development"]),
    "pilgrimage": ("spiritual_growth", "Pilgrimage to holy places and charitable deeds", "तीर्थयात्रा और दान-पुण्य", ["spiritual_development", "foreign_travel"]),
    "holy_bath": ("spiritual_growth", "Visits to holy places and sacred rivers", "तीर्थ दर्शन और पवित्र नदियों में स्नान", ["spiritual_development"]),
    "rites": ("spiritual_growth", "Oblations, charities and religious rites", "यज्ञ, दान और धार्मिक अनुष्ठान", ["spiritual_development"]),
    "fame": ("public_status", "Good name, fame and reputation", "यश, कीर्ति और प्रतिष्ठा", ["professional_recognition"]),
    "disrepute": ("public_status", "Loss of reputation", "अपयश और मान-हानि", []),
    "body_pain": ("health", "Physical distress, pains in the body or ailments", "शारीरिक पीड़ा और रोग भय", []),
    "maraka_risk": ("health", "Danger of premature death (Maraka indication)", "अकाल मृत्यु का भय (मारक योग)", []),
    "fever": ("health", "Fear or suffering from fever", "ज्वर का भय या कष्ट", []),
    "good_health": ("health", "Physical soundness and good health", "उत्तम स्वास्थ्य और आरोग्य", []),
    "fortune": ("general", "Advancement of fortune and success in ventures", "भाग्योदय और प्रयासों में सफलता", []),
    "agriculture_gain": ("business", "Increase in agricultural production and business profits", "कृषि वृद्धि और व्यापार लाभ", ["financial_gain"]),
    "agriculture_loss": ("business", "Losses at home, agriculture and business dealings", "गृह, कृषि और व्यापार में हानि", ["financial_pressure"]),
    "comfort": ("family", "Great happiness and enjoyment of comforts", "अत्यधिक सुख और भोग विलास", []),
    "hot_temper": ("relationships", "Hot temperament and interpersonal friction", "क्रोध की अधिकता और आपसी विवाद", ["relationship_difficulties"]),
    "start_good": ("general", "Some auspicious results at the commencement", "अन्तर्दशा के आरम्भ में कुछ शुभ फल", []),
    "thief_snake": ("health", "Danger from thieves, snakes or scorpions", "चोर, सर्प और बिच्छू से भय", []),
    "disease_risk": ("health", "Danger of diseases and physical affliction", "रोगों का भय और शारीरिक कष्ट", []),
    "southwest_gain": ("finance", "Conveyances and garments via authority in the South-West", "नैऋत्य दिशा से शासन द्वारा वाहन और वस्त्र लाभ", ["vehicle_acquisition"]),
    "land": ("property", "Gain of land, house property and villages", "भूमि, गृह और ग्राम लाभ", ["property_acquisition"]),
    "land_loss": ("property", "Loss of house, conveyances and agricultural land", "गृह, वाहन और कृषि भूमि की हानि", []),
    "preceptor_distress": ("family", "Distress to preceptor, father and children", "गुरु, पिता और सन्तान को कष्ट", []),
    "quarrels": ("relationships", "Quarrels and obstacles from enemies", "कलह और शत्रुओं से बाधाएँ", ["relationship_difficulties"]),
    "brothers_happiness": ("family", "Happiness from brothers and growth of grains", "भाइयों से सुख और अन्न लाभ", []),
    "marriage": ("marriage", "Celebrations such as marriage", "विवाह आदि मांगलिक उत्सव", ["marriage_opportunity"]),
    "bad_food_travel": ("general", "Unpalatable food and journeys away from homeland", "अप्रिय भोजन और परदेश यात्रा", ["foreign_travel"]),
    "friendship": ("relationships", "Friendship and profits with help of subordinates", "मित्रता और अधीनस्थों के सहयोग से लाभ", ["financial_gain"]),
    "public_trouble": ("relationships", "Troubles created by many people and enemies", "अनेक लोगों और शत्रुओं से कष्ट", []),
    "knowledge": ("education", "Shastra discussions and company of learned people", "शास्त्र चर्चा और विद्वानों की संगति", []),
    "tasty_drinks": ("health", "Enjoyments and availability of sweet drinks and syrups", "मधुर पेय और सुख-भोग की प्राप्ति", []),
    "ketu_wealth": ("finance", "Gain of wealth, enjoyment and cattle", "धन, भोग और पशुधन लाभ", ["financial_gain"]),
    "new_house": ("property", "Construction of a new house and land acquisition", "नवीन गृह निर्माण और भूमि लाभ", ["property_acquisition"]),
    "sweet_luxury": ("general", "Sweet preparations, perfumes and fine pleasures", "मिष्टान्न, सुगन्ध और सुख-भोग", []),
    "hidden_treasure": ("finance", "Acquisition of hidden treasure and landed wealth", "गुप्त धन और भूमि लाभ", ["financial_gain", "property_acquisition"]),
    "exile": ("general", "Deportation to foreign lands and sorrow", "विदेश गमन/निर्वासन और दुःख", ["foreign_travel"]),
    "lakshmi_grace": ("finance", "Beneficence of Goddess Lakshmi and family happiness", "लक्ष्मी कृपा और पारिवारिक सुख", ["financial_gain"]),
}


def _outcomes(cid: str, items: list[tuple[str, str]]) -> list[dict[str, Any]]:
    res = []
    for idx, (key, direction) in enumerate(items, 1):
        domain, en, hi, event_keys = EFFECTS[key]
        res.append(_out(f"{cid}-O{idx}", cid, domain, key, direction, en, hi, event_keys))
    return res


def build_all() -> dict[str, dict[str, Any]]:
    files: dict[str, dict[str, Any]] = {}

    def register(
        filename: str,
        period_group: str,
        passage_id: str,
        chapter: int,
        meta_vs: int,
        meta_ve: int,
        ad: str | None,
        defs: list[dict[str, Any]],
    ) -> None:
        subject = "MO" if ad is None else ad
        clauses = []
        for d in defs:
            cid = d["id"]
            clauses.append(
                _clause(
                    clause_id=cid,
                    parent_passage=passage_id,
                    chapter=chapter,
                    verse_start=d["vs"],
                    verse_end=d["ve"],
                    ad=ad,
                    conditions=_encode(cid, d.get("planet", subject), d["cond"]),
                    outcomes=_outcomes(cid, d["outcomes"]),
                    timing_notes=d.get("timing", ""),
                    source_notes=d.get("note", ""),
                    ambiguities=d.get("ambiguities", []),
                    remedy=d.get("remedy"),
                )
            )
        files[filename] = {
            "meta": {
                "period_group": period_group,
                "passage_id": passage_id,
                "source": {
                    **SOURCE_BASE,
                    "chapter": chapter,
                    "verse_start": meta_vs,
                    "verse_end": meta_ve,
                },
            },
            "clauses": clauses,
        }

    # 1. Moon Mahadasha — Ch. 47 v. 16-26
    register(
        "moon_md.json",
        "MO_MD",
        "BPHS-047-MO",
        47,
        16,
        26,
        None,
        [
            {
                "id": "MO-MD-C01",
                "vs": 16,
                "ve": 22,
                "cond": {
                    "any": [
                        ("DIGNITY", ["EXALTED", "OWN"]),
                        ("HOUSE", [1, 4, 5, 7, 9, 10, 11]),
                        ("BENEFIC_INFLUENCE", True),
                        ("STRENGTH", "STRONG"),
                        ("CONJUNCT_HOUSE_LORD", 10),
                        ("CONJUNCT_HOUSE_LORD", 9),
                        ("CONJUNCT_HOUSE_LORD", 4),
                    ]
                },
                "outcomes": [
                    ("opulence", "SUPPORT"),
                    ("auspicious_home", "SUPPORT"),
                    ("govt_high_pos", "SUPPORT"),
                    ("vehicles", "SUPPORT"),
                    ("clothes", "SUPPORT"),
                    ("children", "SUPPORT"),
                    ("cattle", "SUPPORT"),
                ],
                "timing": "Throughout Moon Mahadasha from commencement to end.",
                "note": "Exalted/own sign, Kendra/Trikona/11th, benefic influence, full strength, or conjunct 10th/9th/4th lord.",
                "ambiguities": [
                    "BPHS syntax lists these qualifiers in series; modeled as disjunctive ANY pending SME confirmation on whether 'fully powerful' is mandatory."
                ],
            },
            {
                "id": "MO-MD-C02",
                "vs": 22,
                "ve": 22,
                "cond": {
                    "all": [
                        ("HOUSE", 2),
                        {
                            "any": [
                                ("DIGNITY", ["EXALTED", "OWN"]),
                                ("STRENGTH", "STRONG"),
                                ("BENEFIC_INFLUENCE", True),
                            ]
                        },
                    ]
                },
                "outcomes": [("extra_gain", "SUPPORT")],
                "note": "Extraordinary wealth and luxuries when 'such a Moon' (dignified, strong, or benefic-influenced) occupies the 2nd house.",
                "ambiguities": [
                    "'Such a Moon' refers back to v.16-21 favourable qualifiers."
                ],
            },
            {
                "id": "MO-MD-C03",
                "vs": 23,
                "ve": 23,
                "cond": {"any": [("WANING", True), ("DIGNITY", "DEBILITATED")]},
                "outcomes": [("loss", "CAUTION")],
                "note": "Waning Moon or debilitated Moon yields loss of wealth.",
            },
            {
                "id": "MO-MD-C04",
                "vs": 23,
                "ve": 23,
                "cond": ("HOUSE", 3),
                "outcomes": [("intermittent_comfort", "SUPPORT")],
                "note": "Moon in the 3rd house brings happiness off and on.",
            },
            {
                "id": "MO-MD-C05",
                "vs": 23,
                "ve": 24,
                "cond": ("CONJUNCTION", MALEFICS),
                "outcomes": [
                    ("poor_judgement", "CAUTION"),
                    ("mental_tension", "CAUTION"),
                    ("employee_trouble", "CAUTION"),
                    ("mother_distress", "CAUTION"),
                    ("loss", "CAUTION"),
                ],
                "note": "Moon associated with natural malefics.",
            },
            {
                "id": "MO-MD-C06",
                "vs": 24,
                "ve": 25,
                "cond": {
                    "any": [
                        {"all": [("WANING", True), ("HOUSE", [6, 8, 12])]},
                        ("CONJUNCTION", MALEFICS),
                    ]
                },
                "outcomes": [
                    ("govt_hostility", "CAUTION"),
                    ("loss", "CAUTION"),
                    ("mother_distress", "CAUTION"),
                ],
                "note": "Waning Moon in 6th/8th/12th or associated with malefics.",
            },
            {
                "id": "MO-MD-C07",
                "vs": 26,
                "ve": 26,
                "cond": {"all": [("STRENGTH", "STRONG"), ("HOUSE", [6, 8, 12])]},
                "outcomes": [
                    ("intermittent_trouble", "CAUTION"),
                    ("intermittent_comfort", "SUPPORT"),
                ],
                "note": "Strong Moon in 6th, 8th, or 12th brings troubles and good times off and on.",
            },
        ],
    )

    # 2. Moon - Moon AD — Ch. 53 v. 1-6
    register(
        "moon_moon.json",
        "MO_MO",
        "BPHS-053-MO-MO",
        53,
        1,
        6,
        "MO",
        [
            {
                "id": "MO-MO-C01",
                "vs": 1,
                "ve": 2,
                "cond": {
                    "any": [
                        ("DIGNITY", ["EXALTED", "OWN"]),
                        ("HOUSE", [1, 4, 5, 7, 9, 10]),
                        ("CONJUNCT_HOUSE_LORD", 9),
                        ("CONJUNCT_HOUSE_LORD", 10),
                    ]
                },
                "outcomes": [
                    ("vehicles", "SUPPORT"),
                    ("clothes", "SUPPORT"),
                    ("devotion", "SUPPORT"),
                    ("kingdom", "SUPPORT"),
                    ("comfort", "SUPPORT"),
                    ("fame", "SUPPORT"),
                ],
                "note": "Moon in exaltation, own sign, Kendra, Trikona, or conjunct 9th/10th lord.",
            },
            {
                "id": "MO-MO-C02",
                "vs": 3,
                "ve": 4,
                "cond": {
                    "any": [
                        ("DIGNITY", "DEBILITATED"),
                        ("CONJUNCTION", MALEFICS),
                        ("HOUSE", [6, 8, 12]),
                    ]
                },
                "outcomes": [
                    ("loss", "CAUTION"),
                    ("position_loss", "CAUTION"),
                    ("poor_judgement", "CAUTION"),
                    ("mental_tension", "CAUTION"),
                    ("govt_hostility", "CAUTION"),
                    ("mother_distress", "CAUTION"),
                    ("imprisonment", "CAUTION"),
                    ("kin_loss", "CAUTION"),
                ],
                "note": "Moon debilitated, conjunct malefics, or in 6th/8th/12th from Lagna.",
            },
            {
                "id": "MO-MO-C03",
                "vs": 5,
                "ve": 6,
                "cond": {
                    "any": [
                        ("OWNS_HOUSE", [2, 7]),
                        ("CONJUNCT_HOUSE_LORD", 8),
                        ("CONJUNCT_HOUSE_LORD", 12),
                    ]
                },
                "outcomes": [
                    ("body_pain", "CAUTION"),
                    ("maraka_risk", "CAUTION"),
                ],
                "note": "Moon owns 2nd/7th (maraka) or is conjunct 8th/12th lord.",
                "remedy": {
                    "en": "Charity of a tawny-coloured cow or female buffalo.",
                    "hi": "कपिला गौ या भैंस का दान।",
                },
            },
        ],
    )

    # 3. Moon - Mars AD — Ch. 53 v. 7-12
    register(
        "moon_mars.json",
        "MO_MA",
        "BPHS-053-MO-MA",
        53,
        7,
        12,
        "MA",
        [
            {
                "id": "MO-MA-C01",
                "vs": 7,
                "ve": 8,
                "cond": ("HOUSE", [1, 4, 5, 7, 9, 10]),
                "outcomes": [
                    ("fortune", "SUPPORT"),
                    ("govt_honour", "SUPPORT"),
                    ("clothes", "SUPPORT"),
                    ("agriculture_gain", "SUPPORT"),
                ],
                "note": "Mars in a Kendra or Trikona from Lagna.",
            },
            {
                "id": "MO-MA-C02",
                "vs": 8,
                "ve": 8,
                "cond": ("DIGNITY", ["EXALTED", "OWN"]),
                "outcomes": [("comfort", "SUPPORT")],
                "note": "Mars in exaltation or own sign gives great happiness and comforts.",
            },
            {
                "id": "MO-MA-C03",
                "vs": 9,
                "ve": 12,
                "cond": {
                    "any": [
                        ("HOUSE", [6, 8, 12]),
                        {
                            "all": [
                                ("HOUSE_FROM_MOON", [6, 8, 12]),
                                {
                                    "any": [
                                        ("CONJUNCTION", MALEFICS),
                                        ("ASPECTED_BY_MALEFIC", True),
                                    ]
                                },
                            ]
                        },
                    ]
                },
                "outcomes": [
                    ("body_pain", "CAUTION"),
                    ("agriculture_loss", "CAUTION"),
                    ("employee_trouble", "CAUTION"),
                    ("govt_hostility", "CAUTION"),
                    ("kin_loss", "CAUTION"),
                    ("hot_temper", "CAUTION"),
                ],
                "note": "Mars in 6th/8th/12th from Lagna, or conjunct/aspected by malefics in 6th/8th/12th from Moon.",
                "ambiguities": [
                    "Source sentence allows reading malefic association/aspect as qualifying only 6/8/12 from Moon or both Lagna and Moon placements."
                ],
            },
        ],
    )

    # 4. Moon - Rahu AD — Ch. 53 v. 13-21
    register(
        "moon_rahu.json",
        "MO_RA",
        "BPHS-053-MO-RA",
        53,
        13,
        21,
        "RA",
        [
            {
                "id": "MO-RA-C01",
                "vs": 13,
                "ve": 14,
                "cond": ("HOUSE", [1, 4, 5, 7, 9, 10]),
                "outcomes": [
                    ("start_good", "SUPPORT"),
                    ("govt_hostility", "CAUTION"),
                    ("thief_snake", "CAUTION"),
                    ("cattle_distress", "CAUTION"),
                    ("kin_loss", "CAUTION"),
                    ("disrepute", "CAUTION"),
                    ("mental_tension", "CAUTION"),
                ],
                "timing": "Some auspicious results at commencement; adverse effects follow later in the Antardasha.",
                "note": "Rahu in a Kendra or Trikona from Lagna.",
            },
            {
                "id": "MO-RA-C02",
                "vs": 15,
                "ve": 16,
                "cond": {
                    "any": [
                        ("ASPECTED_BY_BENEFIC", True),
                        ("HOUSE", [3, 6, 10, 11]),
                        ("CONJUNCT_WITH_FUNCTIONAL_YOGAKARAKA", True),
                    ]
                },
                "outcomes": [
                    ("fortune", "SUPPORT"),
                    ("southwest_gain", "SUPPORT"),
                ],
                "note": "Rahu aspected by benefics, in 3rd/6th/10th/11th from Lagna, or conjunct a Yogakaraka planet.",
            },
            {
                "id": "MO-RA-C03",
                "vs": 17,
                "ve": 18,
                "cond": {
                    "all": [
                        ("STRENGTH", "WEAK"),
                        ("HOUSE_FROM_MOON", [8, 12]),
                    ]
                },
                "outcomes": [
                    ("position_loss", "CAUTION"),
                    ("mental_tension", "CAUTION"),
                    ("child_spouse_distress", "CAUTION"),
                    ("disease_risk", "CAUTION"),
                    ("govt_hostility", "CAUTION"),
                    ("thief_snake", "CAUTION"),
                ],
                "note": "Rahu weak and placed in the 8th or 12th from Moon (MD lord).",
                "ambiguities": [
                    "Rahu has no canonical Shadbala threshold in this engine; STRENGTH evaluates UNKNOWN until an SME rule for Rahu strength is supplied."
                ],
            },
            {
                "id": "MO-RA-C04",
                "vs": 19,
                "ve": 20,
                "cond": ("HOUSE_FROM_MOON", [1, 3, 4, 5, 7, 9, 10, 11]),
                "outcomes": [("pilgrimage", "SUPPORT")],
                "note": "Rahu in a Kendra, Trikona, 3rd, or 11th from Moon.",
            },
            {
                "id": "MO-RA-C05",
                "vs": 20,
                "ve": 21,
                "cond": ("HOUSE", [2, 7]),
                "outcomes": [("body_pain", "CAUTION")],
                "note": "Rahu in 2nd or 7th house causes physical afflictions.",
                "ambiguities": [
                    "Verse immediately follows v.19-20 (from Moon); interpreted as Lagna 2nd/7th maraka houses pending SME confirmation."
                ],
                "remedy": {
                    "en": "Rahu Japa and giving a goat in charity.",
                    "hi": "राहु जप और बकरा दान।",
                },
            },
        ],
    )

    # 5. Moon - Jupiter AD — Ch. 53 v. 22-31
    register(
        "moon_jupiter.json",
        "MO_JU",
        "BPHS-053-MO-JU",
        53,
        22,
        31,
        "JU",
        [
            {
                "id": "MO-JU-C01",
                "vs": 22,
                "ve": 24,
                "cond": {
                    "any": [
                        ("HOUSE", [1, 4, 5, 7, 9, 10]),
                        ("DIGNITY", ["OWN", "EXALTED"]),
                    ]
                },
                "outcomes": [
                    ("kingdom", "SUPPORT"),
                    ("auspicious_home", "SUPPORT"),
                    ("clothes", "SUPPORT"),
                    ("govt_honour", "SUPPORT"),
                    ("isht_grace", "SUPPORT"),
                    ("gain", "SUPPORT"),
                    ("land", "SUPPORT"),
                    ("vehicles", "SUPPORT"),
                    ("fortune", "SUPPORT"),
                ],
                "note": "Jupiter in Kendra/Trikona from Lagna, or in own/exaltation sign.",
            },
            {
                "id": "MO-JU-C02",
                "vs": 25,
                "ve": 26,
                "cond": {
                    "any": [
                        ("HOUSE", [6, 8, 12]),
                        ("COMBUST", True),
                        ("DIGNITY", "DEBILITATED"),
                        ("CONJUNCTION", MALEFICS),
                    ]
                },
                "outcomes": [
                    ("preceptor_distress", "CAUTION"),
                    ("position_loss", "CAUTION"),
                    ("mental_tension", "CAUTION"),
                    ("quarrels", "CAUTION"),
                    ("land_loss", "CAUTION"),
                ],
                "note": "Jupiter in 6th/8th/12th, combust, debilitated, or associated with malefics.",
            },
            {
                "id": "MO-JU-C03",
                "vs": 27,
                "ve": 28,
                "cond": ("HOUSE_FROM_MOON", [3, 11]),
                "outcomes": [
                    ("cattle", "SUPPORT"),
                    ("clothes", "SUPPORT"),
                    ("brothers_happiness", "SUPPORT"),
                    ("land", "SUPPORT"),
                    ("rites", "SUPPORT"),
                    ("marriage", "SUPPORT"),
                    ("kingdom", "SUPPORT"),
                ],
                "note": "Jupiter in 3rd or 11th from Moon (MD lord).",
            },
            {
                "id": "MO-JU-C04",
                "vs": 29,
                "ve": 30,
                "cond": {
                    "all": [
                        ("STRENGTH", "WEAK"),
                        ("HOUSE_FROM_MOON", [6, 8, 12]),
                    ]
                },
                "outcomes": [
                    ("start_good", "SUPPORT"),
                    ("bad_food_travel", "CAUTION"),
                ],
                "timing": "Good effects at the commencement of the Antardasha and distress at its end.",
                "note": "Weak Jupiter in 6th, 8th, or 12th from Moon.",
            },
            {
                "id": "MO-JU-C05",
                "vs": 30,
                "ve": 31,
                "cond": ("OWNS_HOUSE", [2, 7]),
                "outcomes": [("maraka_risk", "CAUTION")],
                "note": "Jupiter as lord of the 2nd or 7th house indicates premature death danger.",
                "remedy": {
                    "en": "Recitation of Shiva Sahasranam Japa and giving gold in charity.",
                    "hi": "शिव सहस्रनाम जप और स्वर्ण दान।",
                },
            },
        ],
    )

    # 6. Moon - Saturn AD — Ch. 53 v. 32-38
    register(
        "moon_saturn.json",
        "MO_SA",
        "BPHS-053-MO-SA",
        53,
        32,
        38,
        "SA",
        [
            {
                "id": "MO-SA-C01",
                "vs": 32,
                "ve": 34,
                "cond": {
                    "any": [
                        ("HOUSE", [1, 4, 5, 7, 9, 10]),
                        ("DIGNITY", ["OWN", "EXALTED"]),
                        ("NAVAMSHA_SIGN", [10, 11]),
                        ("BENEFIC_INFLUENCE", True),
                        {"all": [("HOUSE", 11), ("STRENGTH", "STRONG")]},
                    ]
                },
                "outcomes": [
                    ("son_birth", "SUPPORT"),
                    ("friendship", "SUPPORT"),
                    ("gain", "SUPPORT"),
                    ("land", "SUPPORT"),
                    ("agriculture_gain", "SUPPORT"),
                    ("govt_honour", "SUPPORT"),
                ],
                "note": "Saturn in Kendra/Trikona, own/exalted sign, own Navamsha (Capricorn/Aquarius), benefic-influenced, or 11th with strength.",
            },
            {
                "id": "MO-SA-C02",
                "vs": 35,
                "ve": 35,
                "cond": {
                    "any": [
                        ("HOUSE", [2, 6, 8, 12]),
                        ("DIGNITY", "DEBILITATED"),
                    ]
                },
                "outcomes": [
                    ("holy_bath", "SUPPORT"),
                    ("public_trouble", "CAUTION"),
                ],
                "note": "Saturn in 6th/8th/12th/2nd or debilitated brings pilgrimage alongside troubles from enemies.",
            },
            {
                "id": "MO-SA-C03",
                "vs": 36,
                "ve": 37,
                "cond": {
                    "any": [
                        ("HOUSE_FROM_MOON", [1, 4, 5, 7, 9, 10]),
                        ("STRENGTH", "STRONG"),
                    ]
                },
                "outcomes": [
                    ("gain", "SUPPORT"),
                    ("child_spouse_distress", "CAUTION"),
                ],
                "timing": "Enjoyments and wealth gains at some times; opposition/quarrels with spouse and children at other times.",
                "note": "Saturn in Kendra or Trikona from Moon, or endowed with strength.",
            },
            {
                "id": "MO-SA-C04",
                "vs": 37,
                "ve": 38,
                "cond": ("HOUSE", [2, 7, 8]),
                "outcomes": [("body_pain", "CAUTION")],
                "note": "Saturn in 2nd, 7th, or 8th house causes physical distress.",
                "ambiguities": [
                    "2nd/7th/8th placement interpreted from Lagna pending SME check against Moon-reference reading."
                ],
                "remedy": {
                    "en": "Mrityunjaya Japa and giving a black cow or female buffalo in charity.",
                    "hi": "मृत्युंजय जप और काली गौ या भैंस का दान।",
                },
            },
        ],
    )

    # 7. Moon - Mercury AD — Ch. 53 v. 39-46
    register(
        "moon_mercury.json",
        "MO_ME",
        "BPHS-053-MO-ME",
        53,
        39,
        46,
        "ME",
        [
            {
                "id": "MO-ME-C01",
                "vs": 39,
                "ve": 41,
                "cond": {
                    "any": [
                        ("HOUSE", [1, 4, 5, 7, 9, 10]),
                        ("DIGNITY", ["OWN", "EXALTED"]),
                        ("NAVAMSHA_SIGN", [3, 6]),
                    ]
                },
                "outcomes": [
                    ("gain", "SUPPORT"),
                    ("govt_honour", "SUPPORT"),
                    ("clothes", "SUPPORT"),
                    ("knowledge", "SUPPORT"),
                    ("comfort", "SUPPORT"),
                    ("children", "SUPPORT"),
                    ("agriculture_gain", "SUPPORT"),
                    ("vehicles", "SUPPORT"),
                ],
                "note": "Mercury in Kendra/Trikona, own/exalted sign, or own Navamsha (Gemini/Virgo).",
                "ambiguities": [
                    "Whether 'endowed with strength' modifies all listed placements or only exaltation requires SME confirmation."
                ],
            },
            {
                "id": "MO-ME-C02",
                "vs": 42,
                "ve": 43,
                "cond": ("HOUSE_FROM_MOON", [1, 2, 4, 5, 7, 9, 10, 11]),
                "outcomes": [
                    ("marriage", "SUPPORT"),
                    ("rites", "SUPPORT"),
                    ("govt_close", "SUPPORT"),
                    ("jewels", "SUPPORT"),
                    ("vehicles", "SUPPORT"),
                    ("clothes", "SUPPORT"),
                    ("good_health", "SUPPORT"),
                    ("tasty_drinks", "SUPPORT"),
                ],
                "note": "Mercury in Kendra, Trikona, 11th, or 2nd from Moon (MD lord).",
            },
            {
                "id": "MO-ME-C03",
                "vs": 44,
                "ve": 45,
                "cond": {
                    "any": [
                        ("HOUSE_FROM_MOON", [6, 8, 12]),
                        ("DIGNITY", "DEBILITATED"),
                    ]
                },
                "outcomes": [
                    ("body_pain", "CAUTION"),
                    ("agriculture_loss", "CAUTION"),
                    ("imprisonment", "CAUTION"),
                    ("child_spouse_distress", "CAUTION"),
                ],
                "note": "Mercury in 6th, 8th, or 12th from Moon, or in debilitation sign.",
            },
            {
                "id": "MO-ME-C04",
                "vs": 45,
                "ve": 46,
                "cond": ("OWNS_HOUSE", [2, 7]),
                "outcomes": [("fever", "CAUTION")],
                "note": "Mercury as lord of 2nd or 7th brings fear of fever.",
                "remedy": {
                    "en": "Recitation of Vishnu Sahasranam and giving a goat in charity.",
                    "hi": "विष्णु सहस्रनाम पाठ और बकरा दान।",
                },
            },
        ],
    )

    # 8. Moon - Ketu AD — Ch. 53 v. 47-52
    register(
        "moon_ketu.json",
        "MO_KE",
        "BPHS-053-MO-KE",
        53,
        47,
        52,
        "KE",
        [
            {
                "id": "MO-KE-C01",
                "vs": 47,
                "ve": 48,
                "cond": {
                    "all": [
                        ("HOUSE", [1, 3, 4, 5, 7, 9, 10]),
                        ("STRENGTH", "STRONG"),
                    ]
                },
                "outcomes": [
                    ("ketu_wealth", "SUPPORT"),
                    ("family_happiness", "SUPPORT"),
                    ("devotion", "SUPPORT"),
                    ("loss", "CAUTION"),
                ],
                "timing": "Some loss of wealth at commencement; later all will be well.",
                "note": "Ketu in Kendra, Trikona, or 3rd from Lagna and endowed with strength.",
                "ambiguities": [
                    "Ketu has no canonical Shadbala threshold in this engine; STRENGTH evaluates UNKNOWN until SME defines Ketu strength criteria."
                ],
            },
            {
                "id": "MO-KE-C02",
                "vs": 49,
                "ve": 49,
                "cond": {
                    "all": [
                        ("HOUSE_FROM_MOON", [1, 4, 5, 7, 9, 10, 11]),
                        ("STRENGTH", "STRONG"),
                    ]
                },
                "outcomes": [
                    ("ketu_wealth", "SUPPORT"),
                    ("loss", "CAUTION"),
                ],
                "timing": "Gain of wealth and cattle during the period; loss of wealth at the end of the Antardasha.",
                "note": "Ketu in Kendra, 9th, 5th, or 11th from Moon and equipped with strength.",
                "ambiguities": [
                    "Ketu has no canonical Shadbala threshold in this engine; STRENGTH evaluates UNKNOWN until SME defines Ketu strength criteria."
                ],
            },
            {
                "id": "MO-KE-C03",
                "vs": 50,
                "ve": 51,
                "cond": {
                    "any": [
                        ("HOUSE_FROM_MOON", [8, 12]),
                        ("ASPECTED_BY_MALEFIC", True),
                        ("CONJUNCTION", MALEFICS),
                    ]
                },
                "outcomes": [("quarrels", "CAUTION")],
                "note": "Ketu in 8th or 12th from Moon, or aspected/associated with malefics.",
            },
            {
                "id": "MO-KE-C04",
                "vs": 51,
                "ve": 52,
                "cond": ("HOUSE", [2, 7]),
                "outcomes": [("disease_risk", "CAUTION")],
                "note": "Ketu in 2nd or 7th brings danger of physical disease.",
                "ambiguities": [
                    "2nd/7th interpreted from Lagna pending SME check against Moon-reference reading."
                ],
                "remedy": {
                    "en": "Mrityunjaya Japa for relief from evil effects and gain of wealth/property through Lord Shiva.",
                    "hi": "मृत्युंजय जप से अरिष्ट निवारण और शिव कृपा से धन-सम्पत्ति लाभ।",
                },
            },
        ],
    )

    # 9. Moon - Venus AD — Ch. 53 v. 53-64
    register(
        "moon_venus.json",
        "MO_VE",
        "BPHS-053-MO-VE",
        53,
        53,
        64,
        "VE",
        [
            {
                "id": "MO-VE-C01",
                "vs": 53,
                "ve": 55,
                "cond": {
                    "any": [
                        ("HOUSE", [1, 4, 5, 7, 9, 10, 11]),
                        ("DIGNITY", ["EXALTED", "OWN"]),
                    ]
                },
                "outcomes": [
                    ("kingdom", "SUPPORT"),
                    ("clothes", "SUPPORT"),
                    ("cattle", "SUPPORT"),
                    ("vehicles", "SUPPORT"),
                    ("family_happiness", "SUPPORT"),
                    ("new_house", "SUPPORT"),
                    ("sweet_luxury", "SUPPORT"),
                    ("good_health", "SUPPORT"),
                ],
                "note": "Venus in Kendra, Trikona, 11th, 4th, 9th, or in exaltation/own sign.",
            },
            {
                "id": "MO-VE-C02",
                "vs": 56,
                "ve": 56,
                "cond": ("CONJUNCTION", ["MO"]),
                "outcomes": [
                    ("good_health", "SUPPORT"),
                    ("fame", "SUPPORT"),
                    ("new_house", "SUPPORT"),
                ],
                "note": "Venus conjunct Moon (MD lord).",
            },
            {
                "id": "MO-VE-C03",
                "vs": 57,
                "ve": 57,
                "cond": {
                    "any": [
                        ("DIGNITY", "DEBILITATED"),
                        ("COMBUST", True),
                        ("ASPECTED_BY_MALEFIC", True),
                        ("CONJUNCTION", MALEFICS),
                    ]
                },
                "outcomes": [
                    ("land_loss", "CAUTION"),
                    ("child_spouse_distress", "CAUTION"),
                    ("cattle_distress", "CAUTION"),
                    ("govt_hostility", "CAUTION"),
                ],
                "note": "Venus debilitated, combust, or aspected/associated with malefics.",
            },
            {
                "id": "MO-VE-C04",
                "vs": 58,
                "ve": 59,
                "cond": {
                    "all": [
                        ("HOUSE", 2),
                        {
                            "any": [
                                ("DIGNITY", ["EXALTED", "OWN"]),
                                ("CONJUNCT_HOUSE_LORD", 11),
                            ]
                        },
                    ]
                },
                "outcomes": [
                    ("hidden_treasure", "SUPPORT"),
                    ("comfort", "SUPPORT"),
                    ("son_birth", "SUPPORT"),
                ],
                "note": "Venus in 2nd in exaltation/own sign, or there associated with 11th lord.",
            },
            {
                "id": "MO-VE-C05",
                "vs": 59,
                "ve": 60,
                "cond": {
                    "any": [
                        ("CONJUNCT_HOUSE_LORD", 9),
                        ("CONJUNCT_HOUSE_LORD", 11),
                    ]
                },
                "outcomes": [
                    ("fortune", "SUPPORT"),
                    ("govt_honour", "SUPPORT"),
                    ("devotion", "SUPPORT"),
                    ("jewels", "SUPPORT"),
                ],
                "note": "Venus conjunct 9th or 11th lord.",
            },
            {
                "id": "MO-VE-C06",
                "vs": 61,
                "ve": 61,
                "cond": ("HOUSE_FROM_MOON", [1, 4, 5, 7, 9, 10]),
                "outcomes": [
                    ("new_house", "SUPPORT"),
                    ("gain", "SUPPORT"),
                    ("comfort", "SUPPORT"),
                ],
                "note": "Venus in Kendra or Trikona from Moon (MD lord).",
            },
            {
                "id": "MO-VE-C07",
                "vs": 62,
                "ve": 62,
                "cond": ("HOUSE_FROM_MOON", [6, 8, 12]),
                "outcomes": [
                    ("exile", "CAUTION"),
                    ("maraka_risk", "CAUTION"),
                    ("thief_snake", "CAUTION"),
                ],
                "note": "Venus in 6th, 8th, or 12th from Moon (MD lord).",
            },
            {
                "id": "MO-VE-C08",
                "vs": 63,
                "ve": 64,
                "cond": ("OWNS_HOUSE", [2, 7]),
                "outcomes": [("maraka_risk", "CAUTION")],
                "note": "Venus as lord of 2nd or 7th indicates premature death danger.",
                "remedy": {
                    "en": "Rudra Japa and giving a white cow and silver in charity.",
                    "hi": "रुद्र जप और श्वेत गौ तथा चाँदी का दान।",
                },
            },
        ],
    )

    # 10. Moon - Sun AD — Ch. 53 v. 65-70
    register(
        "moon_sun.json",
        "MO_SU",
        "BPHS-053-MO-SU",
        53,
        65,
        70,
        "SU",
        [
            {
                "id": "MO-SU-C01",
                "vs": 65,
                "ve": 67,
                "cond": {
                    "any": [
                        ("DIGNITY", ["EXALTED", "OWN"]),
                        ("HOUSE", [1, 2, 3, 4, 5, 7, 9, 10, 11]),
                    ]
                },
                "outcomes": [
                    ("recover_kingdom", "SUPPORT"),
                    ("family_happiness", "SUPPORT"),
                    ("land", "SUPPORT"),
                    ("son_birth", "SUPPORT"),
                    ("lakshmi_grace", "SUPPORT"),
                    ("fever", "CAUTION"),
                ],
                "timing": "At the end of the Antardasha there is likelihood of attacks of fever and lethargy.",
                "note": "Sun exalted, own sign, or in Kendra, 5th, 9th, 11th, 2nd, or 3rd from Lagna.",
            },
            {
                "id": "MO-SU-C02",
                "vs": 68,
                "ve": 69,
                "cond": ("HOUSE_FROM_MOON", [8, 12]),
                "outcomes": [
                    ("govt_hostility", "CAUTION"),
                    ("thief_snake", "CAUTION"),
                    ("fever", "CAUTION"),
                    ("bad_food_travel", "CAUTION"),
                ],
                "note": "Sun in 8th or 12th from Moon (MD lord).",
            },
            {
                "id": "MO-SU-C03",
                "vs": 69,
                "ve": 70,
                "cond": ("OWNS_HOUSE", [2, 7]),
                "outcomes": [("fever", "CAUTION")],
                "note": "Sun as lord of 2nd or 7th brings sufferings from fever.",
                "remedy": {
                    "en": "Worship of Lord Shiva.",
                    "hi": "भगवान शिव की आराधना।",
                },
            },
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
