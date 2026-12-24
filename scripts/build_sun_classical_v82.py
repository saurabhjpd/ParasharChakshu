"""V8.2 — Build all 10 source-faithful Sun Mahadasha classical JSON files.

Directly derived from verbatim BPHS PDF text (Santhanam edition):
- Ch. 47 v. 7-15 (Sun Mahadasha general principles)
- Ch. 52 v. 1-73 (all nine Sun Antardashas)

Zero generic templates. Every condition tree preserves the exact planets,
reference points (LAGNA / SU), signs, houses, dignities, strength, Navamsha,
conjunction, aspect, and lordship qualifications stated in each verse.
All clauses keep expert_review_status="NOT_REVIEWED" and scoring_eligibility=False.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "src" / "parashar" / "knowledge" / "classical" / "sun"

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


def build_all() -> dict[str, dict[str, Any]]:
    files: dict[str, dict[str, Any]] = {}

    # BPHS Santhanam pp. 97–98 uses grouped verse numbers. Preserve the ranges.
    effects = {
        "gain": ("finance", "Wealth gain", "धन लाभ", "financial_gain"),
        "loss": ("finance", "Wealth loss", "धन हानि", "financial_pressure"),
        "food": ("finance", "Grain acquisition", "अन्न लाभ"),
        "honour": ("public_status", "Official honours", "राजकीय सम्मान", "professional_recognition"),
        "comfort": ("family", "Domestic happiness", "गृह सुख"),
        "children": ("children", "Childbirth", "सन्तान प्राप्ति"),
        "vehicles": ("property", "Vehicle comforts", "वाहन सुख"),
        "vehicle_gain": ("property", "Vehicle acquisition", "वाहन प्राप्ति", "vehicle_acquisition"),
        "land": ("property", "Land acquisition", "भूमि लाभ", "property_acquisition"),
        "home": ("property", "House acquisition", "गृह प्राप्ति", "property_acquisition"),
        "animals": ("property", "Livestock gain", "पशुधन लाभ"),
        "office": ("career", "Position of authority", "अधिकार पद"),
        "worry": ("health", "Mental strain", "मानसिक तनाव"),
        "penalty": ("legal_disputes", "Official penalty", "राजकीय दण्ड"),
        "reputation": ("public_status", "Reputation under pressure", "अपयश"),
        "kin": ("family", "Opposition from relatives", "परिजनों का विरोध"),
        "father": ("family", "Concern for father", "पिता की चिन्ता"),
        "uncles": ("family", "Concern for uncles", "चाचा और मामा की चिन्ता"),
        "domestic": ("family", "Trouble at home", "घरेलू बाधाएँ"),
        "disputes": (
            "relationships",
            "Disputes with others",
            "आपसी विवाद",
            "relationship_difficulties",
        ),
        "relief": ("general", "Occasional relief", "कभी-कभी राहत"),
        "setbacks": ("general", "Unfavourable circumstances", "प्रतिकूल परिस्थिति"),
        "risk": ("health", "Period of heightened vulnerability", "सावधानी का समय"),
        "marriage": ("marriage", "Marriage festivities", "विवाह समारोह", "marriage_opportunity"),
        "favour": ("public_status", "Government favour", "राजकीय अनुग्रह"),
        "goals": ("general", "Fulfilment of goals", "इच्छापूर्ति"),
        "spouse": ("marriage", "Concern for spouse", "जीवनसाथी की चिन्ता"),
        "child": ("children", "Concern for children", "सन्तान की चिन्ता"),
        "failure": ("business", "Setbacks in ventures", "उद्यम में विफलता"),
        "staff": ("career", "Loss of staff", "कर्मचारी हानि"),
        "friction": ("public_status", "Friction with authorities", "शासन से विरोध"),
        "grain_loss": ("finance", "Grain loss", "अन्न हानि"),
        "water": ("health", "Water hazards", "जल से भय"),
        "detention": ("legal_disputes", "Risk of confinement", "बन्धन की आशंका"),
        "illness": ("health", "Health concerns", "स्वास्थ्य की चिन्ता"),
        "position": ("career", "Loss of position", "पद हानि", "career_setbacks"),
        "travel": ("general", "Difficult journeys", "कठिन यात्राएँ"),
        "coowners": ("legal_disputes", "Disputes over shared interests", "साझेदारों से विवाद"),
        "diet": ("health", "Unsatisfactory meals", "अप्रिय भोजन"),
        "theft": ("property", "Theft concerns", "चोरी की आशंका"),
        "urinary": ("health", "Urinary discomfort", "मूत्र सम्बन्धी कष्ट"),
        "pain": ("health", "Physical discomfort", "शरीर में पीड़ा"),
        "fortune": ("general", "Improving fortunes", "भाग्योदय"),
        "rites": ("spiritual_growth", "Religious ceremonies", "धार्मिक अनुष्ठान"),
        "clothes": ("property", "Clothing gain", "वस्त्र लाभ"),
        "grandchildren": ("children", "Arrival of grandchildren", "पौत्र सुख"),
        "exile": ("general", "Forced displacement", "स्थान त्याग"),
        "victory": ("general", "Overcoming opposition", "शत्रु विजय"),
        "peace": ("health", "Peace of mind", "मानसिक शान्ति"),
        "siblings": ("family", "Growth in sibling group", "सहोदर वृद्धि"),
        "cruelty": ("relationships", "Harsh behaviour", "कठोर व्यवहार"),
        "kin_loss": ("family", "Separation from relatives", "बन्धु वियोग"),
        "brothers": ("family", "Sibling disputes", "भाइयों से विवाद"),
        "snake": ("health", "Snake-related hazards", "सर्प भय"),
        "injury": ("health", "Injury concerns", "चोट की आशंका"),
        "wellbeing": ("health", "Physical well-being", "आरोग्य"),
        "fame": ("public_status", "Growing reputation", "यश वृद्धि"),
        "animal_loss": ("property", "Livestock loss", "पशुधन हानि"),
        "home_loss": ("property", "House damage", "गृह क्षति"),
        "field_loss": ("property", "Field damage", "खेत की क्षति"),
        "digestive": ("health", "Digestive discomfort", "पाचन सम्बन्धी कष्ट"),
    }
    periods = {
        "MD": ("md", 7, 15),
        "SU": ("sun", 1, 3),
        "MO": ("moon", 4, 14),
        "MA": ("mars", 15, 22),
        "RA": ("rahu", 23, 31),
    }

    def add(key, start, end, tree, labels, note, gap="", remedy=None):
        ad = key[:2]
        planet = "SU" if ad == "MD" else ad
        chapter = 47 if ad == "MD" else 52
        passage = "BPHS-047-SU" if ad == "MD" else "BPHS-052-SU-" + ad
        name, first, last = periods[ad]
        file = files.setdefault(
            f"sun_{name}.json",
            {
                "meta": {
                    "period_group": "SU_" + ad,
                    "passage_id": passage,
                    "source": {
                        **SOURCE_BASE,
                        "chapter": chapter,
                        "verse_start": first,
                        "verse_end": last,
                    },
                },
                "clauses": [],
            },
        )
        cid = f"SU-{ad}-C{key[2:]}"
        seq = iter(range(1, 100))

        def encode(node):
            if isinstance(node, dict):
                return {k: [encode(n) for n in v] for k, v in node.items()}
            attr, value, *who = node
            subject = who[0] if who else planet
            lord = attr == "CONJUNCT_HOUSE_LORD"
            leaf = _leaf(
                f"{cid}-L{next(seq)}",
                subject,
                attr,
                "IN" if isinstance(value, list) else "IS",
                True if lord else value,
                "SU" if attr == "RELATIVE_HOUSE" else "LAGNA",
            )
            if lord:
                leaf["house"] = value
            return leaf

        outcomes = []
        for i, label in enumerate(labels.split(), 1):
            event = label.lstrip("-")
            domain, en, hi, *keys = effects[event]
            outcomes.append(
                _out(
                    f"{cid}-O{i}",
                    cid,
                    domain,
                    event,
                    "CAUTION" if label.startswith("-") else "SUPPORT",
                    en,
                    hi,
                    keys,
                )
            )
        file["clauses"].append(
            _clause(
                clause_id=cid,
                parent_passage=passage,
                chapter=chapter,
                verse_start=start,
                verse_end=end,
                md="SU",
                ad=None if ad == "MD" else ad,
                conditions=encode(tree),
                outcomes=outcomes,
                source_notes=note,
                ambiguities=[gap] if gap else [],
                remedy=remedy,
            )
        )

    def either(*args):
        return {"any": args}

    def both(*args):
        return {"all": args}

    def lord(h):
        return ("CONJUNCT_HOUSE_LORD", h)

    good = ("DIGNITY", ["EXALTED", "OWN"])
    low = ("DIGNITY", "DEBILITATED")
    weak = ("STRENGTH", "WEAK")
    angle = ("HOUSE", [1, 4, 5, 7, 9, 10])
    difficult = ("HOUSE", [6, 8, 12])
    maraka = ("OWNS_HOUSE", [2, 7])
    affliction = either(
        low,
        both(difficult, weak),
        ("CONJUNCTION", ["MA", "SA", "RA", "KE"]),
        lord(6),
        lord(8),
        lord(12),
    )
    add(
        "MD01",
        7,
        11,
        either(good, ("HOUSE", [1, 4, 7, 10, 11])),
        "gain comfort honour",
        "Own or exalted sign, angle or eleventh.",
        "Scope of Varga strength and ninth/tenth lord association uncertain. High office, clothing and crops pending clarification of strong and favourable Sun.",
    )
    add(
        "MD02",
        12,
        15,
        affliction,
        "-worry -loss -penalty -reputation -kin -father -domestic -uncles -disputes",
        "Weakness qualifies difficult houses. Lord association uses conjunction.",
        "Home outcome printed as (in)auspicious. Adverse reading provisional.",
    )
    add("MD03", 7, 11, lord(5), "children", "Fifth-lord conjunction.")
    add(
        "MD04",
        7,
        11,
        lord(2),
        "animals gain",
        "Second-lord conjunction. Elephants represented as livestock.",
    )
    add("MD05", 7, 11, lord(4), "vehicles", "Fourth-lord conjunction.")
    add(
        "MD06",
        12,
        15,
        both(affliction, ("ASPECTED_BY_BENEFIC", True)),
        "relief",
        "Relief requires afflicted Sun. Retain adverse evidence.",
    )
    add(
        "MD07",
        12,
        15,
        ("ASPECTED_BY_MALEFIC", True),
        "-setbacks",
        "Malefic aspect indicates adverse results.",
    )
    add(
        "SU01",
        1,
        3,
        either(good, ("HOUSE", [1, 4, 5, 7, 9, 10, 11])),
        "gain food",
        "Favourable Sun placements.",
    )
    add(
        "SU02",
        1,
        3,
        low,
        "-setbacks",
        "Explicit debilitation only.",
        "Inauspicious house/sign not enumerated. Residual medium placements likewise unresolved.",
    )
    add(
        "SU03",
        1,
        3,
        maraka,
        "-risk",
        "Second or seventh lord. No deterministic mortality claim.",
        remedy={
            "en": "Traditional Mrityunjaya recitation or Sun worship.",
            "hi": "महामृत्युंजय जप या सूर्य उपासना।",
        },
    )
    add(
        "MO01",
        4,
        6,
        angle,
        "marriage gain home land animals vehicle_gain",
        "Angles and trines from Lagna.",
    )
    add(
        "MO02",
        7,
        10,
        either(("WANING", True), ("CONJUNCTION", ["SU", "MA", "SA", "RA", "KE"])),
        "-spouse -child -failure -disputes -staff -friction -loss -grain_loss",
        "Waning Moon or malefic conjunction.",
    )
    add(
        "MO03",
        13,
        14,
        either(("RELATIVE_HOUSE", [6, 8, 12]), weak),
        "-diet -exile",
        "Difficult houses counted from Sun, or weak Moon.",
    )
    add(
        "MO04",
        13,
        14,
        maraka,
        "-risk",
        "Maraka interpreted as second or seventh lord.",
        remedy={"en": "Traditional white cow and buffalo donation.", "hi": "श्वेत गाय और भैंस का दान।"},
    )
    add("MO05", 4, 6, good, "marriage children favour goals", "Own or exalted sign.")
    add(
        "MO06",
        7,
        10,
        difficult,
        "-water -worry -detention -illness -position -travel -coowners -diet -theft -friction -urinary -pain",
        "Difficult houses counted from Lagna.",
    )
    add(
        "MO07",
        11,
        12,
        either(*[("RELATIVE_HOUSE", [1, 4, 7, 9, 10], pid) for pid in ("JU", "VE", "ME", "MO")]),
        "comfort fortune office marriage rites clothes land vehicle_gain children grandchildren",
        "Any natural benefic in the specified houses from Sun.",
        "Natural benefic list follows engine convention. Review conditional Moon and Mercury beneficence.",
    )
    add("MA01", 15, 18, either(good, angle), "land gain food home", "Dignity or favourable house.")
    add(
        "MA02",
        19,
        20,
        either(("RELATIVE_HOUSE", [8, 12]), ("CONJUNCTION", ["SU", "SA", "RA", "KE"])),
        "-cruelty -worry -detention -kin_loss -brothers -failure",
        "Eighth or twelfth from Sun, or malefic conjunction.",
        "Without dignity and strength lacks a defined dignity criterion.",
    )
    add(
        "MA03",
        21,
        22,
        either(low, weak),
        "-loss",
        "Financial loss attributed to official displeasure.",
    )
    add(
        "MA04",
        21,
        22,
        maraka,
        "-worry -illness",
        "Maraka lordship. Ritual outcomes require external facts.",
        remedy={
            "en": "Traditional Vedic recitation, Japa and Vrashotsarg.",
            "hi": "वेदपाठ, जप और वृषोत्सर्ग।",
        },
    )
    add(
        "MA05",
        15,
        18,
        lord(1),
        "gain office victory peace comfort siblings",
        "Mars joins Ascendant lord.",
    )
    add(
        "RA01",
        23,
        26,
        both(
            angle,
            ("AD_PHASE", "AFTER_TWO_MONTHS"),
            either(
                ("CONJUNCTION", ["JU", "VE", "ME", "MO"]), ("NAVAMSHA_SIGN", [2, 3, 4, 6, 7, 9, 12])
            ),
        ),
        "comfort wellbeing peace favour",
        "After two months, conjunction or benefic-owned Navamsha.",
        "Read Kendra/Trikona as continuing prerequisite. Review scope.",
    )
    prosperity = either(("HOUSE", [3, 6, 10, 11]), ("CONJUNCT_WITH_FUNCTIONAL_YOGAKARAKA", True))
    add(
        "RA02",
        23,
        26,
        prosperity,
        "honour fortune fame children comfort",
        "Upachaya or functional Yogakaraka association.",
        "Auspicious placement from Sun unspecified. Review coordination of alternatives.",
    )
    hardship = ("RELATIVE_HOUSE", [8, 12])
    add(
        "RA03",
        27,
        29,
        hardship,
        "-detention -position -theft -snake -injury -animal_loss -home_loss -field_loss -illness -digestive",
        "Eighth or twelfth from Sun.",
        "No canonical Rahu strength. Gulma gloss unclear.",
    )
    add(
        "RA04",
        30,
        31,
        either(("HOUSE", [2, 7]), lord(2), lord(7)),
        "-risk -snake",
        "Placement or conjunction with relevant lords.",
        remedy={
            "en": "Traditional Durga worship, Japa and donation of black cow or buffalo.",
            "hi": "दुर्गा पूजा, जप और काली गाय या भैंस का दान।",
        },
    )
    add(
        "RA05",
        23,
        26,
        both(angle, ("AD_PHASE", "FIRST_TWO_MONTHS")),
        "-loss -theft -snake -injury -spouse -child",
        "First two months only.",
    )
    add(
        "RA06",
        23,
        26,
        prosperity,
        "-spouse -child",
        "Preserve family distress alongside honours.",
        "Same placement ambiguity as SU-RA-C02.",
    )
    add(
        "RA07",
        27,
        29,
        hardship,
        "comfort",
        "Edition explicitly describes family happiness alongside hardship.",
        "Review apparent contradictory wording and unsupported nodal weakness.",
    )

    # 06. Sun–Jupiter — BPHS Ch. 52 v. 32-39
    # Chapter 52 grouped verse boundaries follow the Santhanam text.
    # Every tuple carries one independently addressable, bilingual outcome.
    def group(ad, name, first, last):
        data = {
            "meta": {
                "period_group": f"SU_{ad}",
                "passage_id": f"BPHS-052-SU-{ad}",
                "source": {**SOURCE_BASE, "chapter": 52, "verse_start": first, "verse_end": last},
            },
            "clauses": [],
        }
        files[f"sun_{name}.json"] = data

        def add(
            start, end, conditions, direction, items, notes, ambiguities=(), phase="", remedy=None
        ):
            cid = f"SU-{ad}-C{len(data['clauses']) + 1:02d}"
            counter = 0

            def bind(expr):
                nonlocal counter
                if expr is None:
                    return None
                if isinstance(expr, dict):
                    return {k: [bind(x) for x in xs] for k, xs in expr.items()}
                attr, value = expr
                counter += 1
                leaf = _leaf(
                    f"{cid}-L{counter}",
                    ad,
                    attr,
                    "IN" if isinstance(value, list) else "IS",
                    value,
                    "SU" if attr == "RELATIVE_HOUSE" else "LAGNA",
                )
                if attr == "CONJUNCT_HOUSE_LORD":
                    leaf.update(house=value, value=True)
                return leaf

            if phase:
                timer = ("AD_PHASE", phase)
                conditions = {"all": [conditions, timer]} if conditions else timer
                ambiguities = (
                    *ambiguities,
                    "Equal AD thirds are an engineering convention. Exact boundaries are unspecified.",
                )
            outcomes = [
                _out(f"{cid}-O{i}", cid, domain, event, direction, en, hi, keys)
                for i, (domain, event, en, hi, *keys) in enumerate(items, 1)
            ]
            data["clauses"].append(
                _clause(
                    clause_id=cid,
                    parent_passage=data["meta"]["passage_id"],
                    chapter=52,
                    verse_start=start,
                    verse_end=end,
                    md="SU",
                    ad=ad,
                    conditions=bind(conditions),
                    outcomes=outcomes,
                    unconditional=conditions is None,
                    timing_notes=phase,
                    source_notes=notes,
                    ambiguities=list(ambiguities),
                    remedy=remedy,
                )
            )

        return add

    good = "SUPPORT"
    bad = "CAUTION"
    angle = ("HOUSE", [1, 4, 5, 7, 9, 10])
    maraka = ("OWNS_HOUSE", [2, 7])
    varga = "Own Varga is represented only by own Navamsha. Other divisions unspecified."
    marriage = (
        "marriage",
        "wedding",
        "Marriage opportunity",
        "विवाह का अवसर",
        "marriage_opportunity",
    )
    wealth = ("finance", "wealth_gain", "Financial gain", "धन लाभ", "financial_gain")
    grain = ("finance", "grain", "Grain stores increase", "अन्न वृद्धि")
    clothes = ("finance", "garments", "New garments", "वस्त्र लाभ")
    son = ("children", "son", "Traditional indication of a son", "पुत्र प्राप्ति का पारम्परिक संकेत")
    authority = ("public_status", "authority", "Governing authority", "शासनाधिकार")
    honours = (
        "public_status",
        "royal_favour",
        "Official recognition",
        "राजकीय सम्मान",
        "professional_recognition",
    )
    displeasure = ("public_status", "official_disfavour", "Official disapproval", "राजकीय अप्रसन्नता")
    reputation = ("public_status", "renown", "Greater renown", "यश वृद्धि")
    anxiety = ("health", "mental_strain", "Emotional strain", "मानसिक तनाव")
    pain = ("health", "discomfort", "Physical discomfort", "शारीरिक कष्ट")
    loss = ("finance", "loss", "Financial loss", "धन हानि", "financial_pressure")
    caution = (
        "longevity_risk",
        "longevity_caution",
        "Traditional longevity caution, without a specific forecast",
        "आयु सम्बन्धी पारम्परिक सावधानी, निश्चित भविष्यवाणी नहीं",
    )
    spouse = (
        "marriage",
        "spouse_distress",
        "Spouse may encounter difficulties",
        "जीवनसाथी को कठिनाई",
    )
    children = ("children", "child_distress", "Difficulties for children", "सन्तान को कष्ट")
    vehicle = ("property", "conveyance", "Access to a vehicle", "वाहन सुख", "vehicle_acquisition")
    position = ("career", "position_loss", "Loss of position", "पद हानि", "career_setbacks")
    friends = (
        "relationships",
        "friend_loss",
        "Loss of friendships",
        "मित्र वियोग",
        "relationship_difficulties",
    )
    joy = ("health", "wellbeing", "Sense of well-being", "सुख की अनुभूति")
    partner = ("marriage", "spouse_joy", "Happiness with spouse", "दाम्पत्य सुख")
    childjoy = ("children", "children_joy", "Happiness with children", "सन्तान सुख")
    worship = ("spiritual_growth", "worship", "Worship", "देव पूजा", "spiritual_development")
    teacher = (
        "spiritual_growth",
        "teacher",
        "Devotion to a teacher",
        "गुरु भक्ति",
        "spiritual_development",
    )
    charity = ("spiritual_growth", "charity", "Charitable giving", "दान")
    rites = (
        "spiritual_growth",
        "rites",
        "Religious observances",
        "धार्मिक अनुष्ठान",
        "spiritual_development",
    )
    estate = ("property", "estate", "Property acquisition", "सम्पत्ति प्राप्ति", "property_acquisition")
    energy = ("health", "energy", "Renewed enthusiasm", "उत्साह वृद्धि")
    relief = ("general", "relief", "A more favourable interval", "अनुकूल समय")
    strain = ("general", "strain", "A difficult interval", "कठिन समय")
    fever = ("health", "fever", "Traditional fever caution", "ज्वर सम्बन्धी सावधानी")
    festivities = ("family", "festivities", "Household celebrations", "घर में शुभ आयोजन")
    ornaments = ("finance", "jewellery", "Jewellery gains", "आभूषण लाभ")
    cattle = ("finance", "livestock", "Livestock gains", "पशुधन लाभ")
    conflict = (
        "family",
        "kin_conflict",
        "Conflict with relatives",
        "परिजनों से विरोध",
        "relationship_difficulties",
    )

    add = group("JU", "jupiter", 32, 39)
    add(
        32,
        33,
        {"any": [angle, ("SIGN", [4, 9, 12]), ("NAVAMSHA_SIGN", [9, 12])]},
        good,
        [
            marriage,
            honours,
            wealth,
            grain,
            son,
            ("career", "patronage", "Goals advanced by patronage", "राजकीय सहयोग से कार्य सिद्धि"),
            clothes,
        ],
        "Angle or trine, exalted or own sign, or own division.",
        [varga],
    )
    add(
        34,
        36,
        ("OWNS_HOUSE", [9, 10]),
        good,
        [authority, vehicle, ("career", "office", "Gain of office", "पद प्राप्ति", "promotion")],
        "Jupiter rules the ninth or tenth.",
        [
            "Separate well-placed-from-Sun qualification is undefined. Withhold fortune, charity, religious inclination, worship, teacher devotion and goal attainment."
        ],
    )
    add(
        37,
        39,
        {"any": [("RELATIVE_HOUSE", [6, 8]), ("CONJUNCTION", ["SU", "MA", "SA", "RA", "KE"])]},
        bad,
        [
            spouse,
            children,
            pain,
            displeasure,
            ("career", "unrealised_goals", "Goals delayed", "लक्ष्य प्राप्ति में बाधा"),
            (
                "finance",
                "misconduct_loss",
                "Financial loss linked to misconduct",
                "अनुचित कर्म से धन हानि",
                "financial_pressure",
            ),
            anxiety,
        ],
        "Sixth or eighth from Sun, or natural malefic conjunction.",
        remedy={
            "en": "Gold or tawny cow donation and personal deity worship.",
            "hi": "स्वर्ण या कपिला गौ दान और इष्ट पूजा।",
        },
    )

    add = group("SA", "saturn", 40, 47)
    add(
        40,
        42,
        angle,
        good,
        [
            ("legal_disputes", "rivals", "Success against rivals", "शत्रु पर विजय"),
            joy,
            grain,
            festivities,
        ],
        "Angle or trine from Lagna. A household celebration may include marriage.",
    )
    add(
        40,
        42,
        {"all": [("SIGN", [7, 10, 11, 2, 3, 6]), ("CONJUNCTION", ["VE", "ME"])]},
        good,
        [
            joy,
            estate,
            honours,
            reputation,
            (
                "finance",
                "multiple_sources",
                "Gains from multiple sources",
                "अनेक स्रोतों से धन लाभ",
                "financial_gain",
            ),
        ],
        "Exalted, own or naturally friendly sign AND natural friend conjunction.",
    )
    add(
        43,
        44,
        {"any": [("RELATIVE_HOUSE", [8, 12]), ("CONJUNCTION", ["SU", "MA", "RA", "KE"])]},
        bad,
        [
            ("health", "joint", "Joint discomfort", "जोड़ों में कष्ट"),
            pain,
            fever,
            ("health", "digestive", "Digestive discomfort", "पाचन कष्ट"),
            ("legal_disputes", "detention", "Risk of detention", "बन्दी होने की आशंका"),
            ("business", "venture_loss", "Venture setbacks", "उद्यम में हानि"),
            loss,
            ("relationships", "quarrels", "Arguments", "कलह", "relationship_difficulties"),
            ("legal_disputes", "claims", "Disputes over shared claims", "साझे अधिकार पर विवाद"),
        ],
        "Eighth or twelfth from Sun, or natural malefic conjunction.",
    )
    add(
        45,
        47,
        ("SIGN", [1]),
        bad,
        [
            ("family", "parents", "Separation from parents", "माता-पिता से वियोग"),
            ("foreign_travel", "wandering", "Restless travel", "भटकाव"),
        ],
        "Debilitated Saturn.",
    )
    add(
        45,
        47,
        maraka,
        bad,
        [caution],
        "Second or seventh lord.",
        remedy={
            "en": "Livestock donations and Mrityunjaya recitation.",
            "hi": "पशुदान और मृत्युंजय जप।",
        },
    )
    for phase, direction, item in [
        ("START", bad, friends),
        ("MIDDLE", good, relief),
        ("END", bad, strain),
    ]:
        add(45, 47, None, direction, [item], "Saturn period sequence.", phase=phase)

    add = group("ME", "mercury", 48, 57)
    add(
        48,
        49,
        angle,
        good,
        [
            authority,
            energy,
            partner,
            childjoy,
            (
                "property",
                "official_vehicle",
                "Vehicle through official support",
                "राजकीय सहयोग से वाहन लाभ",
                "vehicle_acquisition",
            ),
            clothes,
            ornaments,
            ("spiritual_growth", "pilgrimage", "Pilgrimage", "तीर्थ यात्रा", "spiritual_development"),
            cattle,
        ],
        "Angle or trine from Lagna.",
    )
    add(
        50,
        51,
        ("HOUSE", [5, 9, 10]),
        good,
        [
            reputation,
            ("public_status", "respect", "Public respect", "जन सम्मान"),
            ("spiritual_growth", "piety", "Pious deeds", "पुण्य कर्म"),
            rites,
            teacher,
            worship,
            wealth,
            grain,
            son,
        ],
        "Fifth, ninth or tenth from Lagna.",
    )
    add(
        54,
        57,
        ("RELATIVE_HOUSE", [12]),
        bad,
        [pain, anxiety, spouse, children],
        "Twelfth from Sun. The edition explicitly excludes physically impossible sixth and eighth placements.",
    )
    add(
        54,
        57,
        maraka,
        bad,
        [pain, fever],
        "Second or seventh lord.",
        remedy={
            "en": "Vishnu Sahasranama and grain or silver idol donation.",
            "hi": "विष्णु सहस्रनाम और अन्न या चाँदी की प्रतिमा का दान।",
        },
    )
    add(
        50,
        51,
        ("CONJUNCT_HOUSE_LORD", 9),
        good,
        [
            (
                "general",
                "general_benefit",
                "General favourable influence, no specific event",
                "सामान्य शुभ प्रभाव, कोई विशिष्ट घटना नहीं",
            )
        ],
        "Conjunction with ninth lord.",
        ["No domain is named for this general benefit."],
    )
    add(
        52,
        53,
        ("RELATIVE_HOUSE", [1, 5, 9]),
        good,
        [
            marriage,
            ("spiritual_growth", "offerings", "Ritual offerings", "आहुति"),
            charity,
            rites,
            reputation,
            ("public_status", "alias", "Recognition under a new name", "नए नाम से ख्याति"),
            ("health", "food", "Good food", "उत्तम भोजन"),
            joy,
            wealth,
            clothes,
            ornaments,
        ],
        "Trine from Sun.",
        ["Other auspicious houses are unspecified."],
    )
    for phase, direction, items in [
        ("START", bad, [strain]),
        ("MIDDLE", good, [relief]),
        (
            "END",
            bad,
            [
                displeasure,
                (
                    "foreign_travel",
                    "exile",
                    "Involuntary move abroad",
                    "अनिच्छित विदेश गमन",
                    "foreign_travel",
                ),
            ],
        ),
    ]:
        add(54, 57, None, direction, items, "Mercury period sequence.", phase=phase)

    add = group("KE", "ketu", 58, 64)
    add(
        58,
        59,
        None,
        bad,
        [
            pain,
            anxiety,
            loss,
            ("legal_disputes", "authority_risk", "Difficulty with authorities", "शासन से कठिनाई"),
            conflict,
        ],
        "General Sun–Ketu period.",
    )
    add(
        60,
        61,
        ("RELATIVE_HOUSE", [8, 12]),
        bad,
        [
            ("health", "oral", "Dental or cheek discomfort", "दाँत या गाल में कष्ट"),
            ("health", "urinary", "Urinary discomfort", "मूत्र सम्बन्धी कष्ट"),
            position,
            friends,
            loss,
            ("family", "father", "Concern for father", "पिता के लिए चिन्ता"),
            (
                "foreign_travel",
                "foreign_trip",
                "Foreign journey amid difficulties",
                "कठिन परिस्थितियों में विदेश यात्रा",
                "foreign_travel",
            ),
            ("legal_disputes", "enemies", "Opposition from rivals", "शत्रु बाधा"),
        ],
        "Eighth or twelfth from Sun. Literal fatalism withheld.",
    )
    add(
        62,
        64,
        ("HOUSE", [3, 6, 10, 11]),
        good,
        [
            partner,
            childjoy,
            joy,
            ("relationships", "new_friends", "New friendships", "मित्र वृद्धि"),
            clothes,
            reputation,
        ],
        "Upachaya from Lagna.",
    )
    add(
        62,
        64,
        ("HOUSE", [2, 7]),
        bad,
        [caution],
        "Second or seventh placement.",
        ["Ketu ownership branch unsupported by the canonical sign-lord table."],
        remedy={"en": "Durga recitation and goat donation.", "hi": "शतचण्डी पाठ और बकरी दान।"},
    )
    for phase, direction, item in [
        ("START", good, joy),
        ("MIDDLE", bad, strain),
        (
            "END",
            bad,
            (
                "family",
                "bereavement_news",
                "Potentially upsetting news of bereavement",
                "शोक समाचार की आशंका",
            ),
        ),
    ]:
        add(
            58,
            59,
            ("CONJUNCT_HOUSE_LORD", 1),
            direction,
            [item],
            "Ketu conjunct Lagna lord.",
            phase=phase,
        )

    add = group("VE", "venus", 65, 73)
    add(
        65,
        68,
        {"any": [angle, ("SIGN", [2, 3, 6, 7, 10, 11, 12]), ("NAVAMSHA_SIGN", [2, 7])]},
        good,
        [
            marriage,
            partner,
            estate,
            ("foreign_travel", "journey", "Travel to other places", "अन्य स्थानों की यात्रा"),
            ("spiritual_growth", "scholars", "Meeting religious scholars", "ब्राह्मणों से मिलन"),
            ("public_status", "audience", "Meeting a ruler", "शासक से भेंट"),
            authority,
            wealth,
            ("public_status", "generosity", "Generosity", "उदारता"),
            ("public_status", "majesty", "Dignified presence", "गरिमा"),
            festivities,
            ("health", "sweets", "Enjoyment of sweets", "मिष्ठान्न सुख"),
            ("finance", "gems", "Pearls and jewels", "मोती और रत्न"),
            clothes,
            cattle,
            grain,
            vehicle,
            energy,
            reputation,
        ],
        "Angle, trine, exalted, own, naturally friendly sign or own division.",
        [
            varga,
            "Virgo belongs to Mercury but also debilitates Venus. No automatic cancellation inferred.",
        ],
    )
    add(
        69,
        73,
        ("RELATIVE_HOUSE", [6, 8, 12]),
        bad,
        [displeasure, anxiety, spouse, children],
        "Sixth, eighth or twelfth from Sun.",
        ["Only twelfth is physically reachable."],
    )
    add(
        69,
        73,
        {"all": [("OWNS_HOUSE", [2]), ("OWNS_HOUSE", [7])]},
        bad,
        [pain, ("health", "illness", "Health concerns", "स्वास्थ्य चिन्ता")],
        "Joint second and seventh lordship.",
        ["Parenthetical 'and second' treated cumulatively pending review."],
    )
    add(
        69,
        73,
        {"any": [("CONJUNCT_HOUSE_LORD", 6), ("CONJUNCT_HOUSE_LORD", 8)]},
        bad,
        [caution],
        "Conjunction with sixth or eighth lord.",
        remedy={
            "en": "Mrityunjaya and Rudra recitation, tawny cow or buffalo donation.",
            "hi": "मृत्युंजय और रुद्र जप, कपिला गौ या भैंस दान।",
        },
    )
    for phase, direction, items in [
        ("START", "NEUTRAL", [("general", "moderate", "Moderate results", "मध्यम फल")]),
        ("MIDDLE", good, [relief]),
        (
            "END",
            bad,
            [
                ("public_status", "disrepute", "Reputation concerns", "अपयश"),
                position,
                conflict,
                ("property", "comforts", "Diminished comforts", "सुख सुविधाओं में कमी"),
            ],
        ),
    ]:
        add(69, 73, None, direction, items, "Venus period sequence.", phase=phase)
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
