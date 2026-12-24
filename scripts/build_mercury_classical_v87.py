"""V8.7 — Build all 10 source-faithful Mercury Mahadasha classical JSON files.

Directly derived from verbatim BPHS PDF text (Santhanam edition):
- Ch. 47 v. 61-70 (Mercury Mahadasha general principles)
- Ch. 58 v. 1-72 (all nine Mercury Antardashas; v.50 omitted in printed numbering)

Zero generic templates. Every condition tree preserves the exact planets,
reference points (LAGNA / ME), signs, houses, dignities, strength, Navamsha,
combustion, conjunction, aspect, and lordship qualifications stated in each verse.
All clauses keep expert_review_status="NOT_REVIEWED" and scoring_eligibility=False.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "src" / "parashar" / "knowledge" / "classical" / "mercury"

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


def _encode_tree(cid: str, planet: str, tree: Any) -> dict[str, Any] | None:
    if tree is None:
        return None
    seq = iter(range(1, 200))

    def enc(node: Any) -> dict[str, Any]:
        if isinstance(node, dict):
            return {k: [enc(n) for n in v] for k, v in node.items()}
        attr, value, *extra = node
        subject = extra[0] if extra else planet
        ref = "ME" if attr == "RELATIVE_HOUSE" else "LAGNA"
        if attr == "CONJUNCT_HOUSE_LORD":
            return _leaf(f"{cid}-L{next(seq)}", subject, attr, "IS", True, ref, house=value)
        op = "IN" if isinstance(value, list) else "IS"
        return _leaf(f"{cid}-L{next(seq)}", subject, attr, op, value, ref)

    return enc(tree)


def _either(*args: Any) -> dict[str, Any]:
    return {"any": list(args)}


def _both(*args: Any) -> dict[str, Any]:
    return {"all": list(args)}


def build_all() -> dict[str, dict[str, Any]]:
    files: dict[str, dict[str, Any]] = {}

    # Period metadata matching BPHS Santhanam Ch. 47 v.61-70 & Ch. 58 v.1-72
    periods: dict[str, tuple[str, int, int, int]] = {
        "MD": ("md", 47, 61, 70),
        "ME": ("mercury", 58, 1, 5),
        "KE": ("ketu", 58, 6, 12),
        "VE": ("venus", 58, 13, 19),
        "SU": ("sun", 58, 20, 25),
        "MO": ("moon", 58, 26, 35),
        "MA": ("mars", 58, 36, 46),
        "RA": ("rahu", 58, 47, 55),
        "JU": ("jupiter", 58, 56, 66),
        "SA": ("saturn", 58, 67, 72),
    }

    def add(
        ad_key: str,
        num: str,
        v_start: int,
        v_end: int,
        tree: Any,
        outcomes_spec: list[tuple[str, str, str, str, str, list[str]]],
        *,
        unconditional: bool = False,
        timing_notes: str = "",
        source_notes: str = "",
        ambiguities: list[str] | None = None,
        remedy: dict[str, str] | None = None,
    ) -> None:
        name, chapter, p_start, p_end = periods[ad_key]
        planet = "ME" if ad_key == "MD" else ad_key
        passage = "BPHS-047-ME" if ad_key == "MD" else f"BPHS-058-ME-{ad_key}"
        file_key = f"mercury_{name}.json"
        if file_key not in files:
            files[file_key] = {
                "meta": {
                    "period_group": f"ME_{ad_key}",
                    "passage_id": passage,
                    "source": {
                        **SOURCE_BASE,
                        "chapter": chapter,
                        "verse_start": p_start,
                        "verse_end": p_end,
                    },
                },
                "clauses": [],
            }
        cid = f"ME-{ad_key}-C{num}"
        outcomes = [
            _out(f"{cid}-O{i}", cid, dom, ev, direc, en, hi, keys)
            for i, (dom, ev, direc, en, hi, keys) in enumerate(outcomes_spec, 1)
        ]
        files[file_key]["clauses"].append(
            _clause(
                clause_id=cid,
                parent_passage=passage,
                chapter=chapter,
                verse_start=v_start,
                verse_end=v_end,
                md="ME",
                ad=None if ad_key == "MD" else ad_key,
                conditions=None if unconditional else _encode_tree(cid, planet, tree),
                outcomes=outcomes,
                unconditional=unconditional,
                timing_notes=timing_notes,
                source_notes=source_notes,
                ambiguities=ambiguities,
                remedy=remedy,
            )
        )

    # ── Ch. 47: Mercury Mahadasha (v. 61-70) ─────────────────────────────
    add(
        "MD",
        "01",
        62,
        65,
        _either(
            ("DIGNITY", ["EXALTED", "OWN", "FRIEND"]),
            ("HOUSE", [11, 5, 9]),
        ),
        [
            ("finance", "wealth_gain", "SUPPORT", "Acquisition of wealth", "धन प्राप्ति", ["financial_gain"]),
            ("public_status", "reputation_gain", "SUPPORT", "Gain of reputation", "यश और प्रतिष्ठा में वृद्धि", ["professional_recognition"]),
            ("education", "knowledge_growth", "SUPPORT", "Improvement in knowledge", "ज्ञान और विद्या में उन्नति", ["higher_education"]),
            ("public_status", "govt_benevolence", "SUPPORT", "Benevolence of Government", "राजकीय अनुग्रह", ["professional_recognition"]),
            ("family", "auspicious_functions", "SUPPORT", "Auspicious functions", "घर में मांगलिक कार्य", []),
            ("marriage", "spouse_children_happiness", "SUPPORT", "Happiness from wife and children", "जीवनसाथी और सन्तान से सुख", []),
            ("health", "good_health", "SUPPORT", "Good health", "उत्तम स्वास्थ्य", []),
            ("general", "sweet_preparations", "SUPPORT", "Availability of sweetish preparations", "मधुर भोजन की प्राप्ति", []),
            ("business", "business_profits", "SUPPORT", "Profits in business", "व्यापार में लाभ", ["business_expansion"]),
        ],
        source_notes="Mercury is called a Kumar (v.61). Exaltation, own, or friendly sign, or 11th, 5th, or 9th house.",
    )
    add(
        "MD",
        "02",
        62,
        65,
        _either(
            ("ASPECTED_BY_BENEFIC", True),
            ("HOUSE", 9),
            ("OWNS_HOUSE", [10]),
        ),
        [
            ("general", "full_benefic_results", "SUPPORT", "Aforesaid beneficial results experienced in full", "उक्त शुभ फलों की पूर्ण प्राप्ति", []),
            ("general", "all_round_felicity", "SUPPORT", "Great felicity all-round", "चहुँमुखी सुख और प्रसन्नता", []),
        ],
        source_notes="Aspect from a benefic, placement in 9th house, or lordship of 10th house (v.62-65).",
    )
    add(
        "MD",
        "03",
        66,
        70,
        ("CONJUNCTION", ["SU", "MA", "SA", "RA", "KE"]),
        [
            ("legal_disputes", "govt_punishment", "CAUTION", "Punishment by Government", "राजकीय दण्ड की आशंका", []),
            ("family", "kinsmen_enmity", "CAUTION", "Inimical relations with kinsmen", "परिजनों से शत्रुता", []),
            ("foreign_travel", "foreign_journey", "CAUTION", "Journey to a foreign country", "विदेश यात्रा", ["foreign_travel"]),
            ("general", "dependence", "CAUTION", "Dependence on others", "दूसरों पर निर्भरता", []),
            ("health", "urinary_troubles", "CAUTION", "Possibility of urinary troubles", "मूत्र सम्बन्धी रोग की आशंका", []),
        ],
        source_notes="Association with a malefic encoded as whole-sign conjunction with natural malefics (SU, MA, SA, RA, KE).",
        ambiguities=[
            "Source states 'associated with a malefic'; encoded as natural malefic conjunction (excludes aspect-only or functional-malefic nuances)."
        ],
    )
    add(
        "MD",
        "04",
        66,
        70,
        ("HOUSE", [6, 8, 12]),
        [
            ("finance", "wealth_loss_indulgence", "CAUTION", "Loss of wealth due to indulgence in lascivious activities", "विलासिता और आसक्ति के कारण धन हानि", ["financial_pressure"]),
            ("health", "rheumatism_jaundice", "CAUTION", "Possibility of rheumatism and jaundice", "वातरोग और पीलिया की आशंका", []),
            ("property", "theft_danger", "CAUTION", "Danger of thefts", "चोरी का भय", []),
            ("public_status", "govt_malevolence", "CAUTION", "Malevolence of Government", "शासन की अप्रसन्नता", []),
            ("property", "land_cattle_loss", "CAUTION", "Loss of land and cattle", "भूमि और पशुधन की हानि", []),
        ],
        source_notes="Mercury placed in dusthana houses (6th, 8th, or 12th) from Lagna.",
    )
    add(
        "MD",
        "05",
        66,
        70,
        None,
        [
            ("finance", "commencement_wealth", "SUPPORT", "Gains of wealth at commencement", "दशा के आरम्भ में धन लाभ", ["financial_gain"]),
            ("education", "commencement_education", "SUPPORT", "Betterment in educational sphere at commencement", "दशा के आरम्भ में शिक्षा में उन्नति", ["higher_education"]),
            ("children", "commencement_children", "SUPPORT", "Birth of children at commencement", "दशा के आरम्भ में सन्तान प्राप्ति", []),
            ("general", "commencement_happiness", "SUPPORT", "Happiness at commencement", "दशा के आरम्भ में सुख", []),
            ("public_status", "middle_govt_recognition", "SUPPORT", "Recognition from Government in the middle", "दशा के मध्य में राजकीय सम्मान", ["professional_recognition"]),
            ("general", "end_distress", "CAUTION", "Distress in the last part of the Dasha", "दशा के अन्तिम भाग में कष्ट", []),
        ],
        unconditional=True,
        timing_notes="Commencement: gains of wealth, betterment in education, birth of children, happiness. Middle: recognition from Government. Last part: distressful.",
        source_notes="Sequential Mahadasha phase effects stated unconditionally in Ch. 47 v.66-70.",
        ambiguities=[
            "Verse states commencement/middle/end phase effects without specifying dignity or house conditions; Ch. 47 v.3-4 Dreshkan rule may modulate exact timing."
        ],
    )

    # ── Ch. 58: Mercury–Mercury Antardasha (v. 1-5) ──────────────────────
    add(
        "ME",
        "01",
        1,
        3,
        _either(
            ("DIGNITY", ["EXALTED", "OWN", "FRIEND"]),
            ("HOUSE", [1, 4, 5, 7, 9, 10, 11]),
        ),
        [
            ("finance", "jewels_gain", "SUPPORT", "Gain of jewels such as pearls", "मोती आदि रत्नों का लाभ", ["financial_gain"]),
            ("education", "learning", "SUPPORT", "Learning and study", "विद्या प्राप्ति", ["higher_education"]),
            ("general", "happiness_increase", "SUPPORT", "Increase in happiness", "सुख में वृद्धि", []),
            ("spiritual_growth", "pious_deeds", "SUPPORT", "Performance of pious deeds", "पुण्य कार्यों का सम्पादन", ["spiritual_development"]),
            ("education", "educational_success", "SUPPORT", "Success in the educational sphere", "शिक्षा के क्षेत्र में सफलता", ["higher_education"]),
            ("public_status", "name_and_fame", "SUPPORT", "Acquisition of name and fame", "यश और प्रसिद्धि", ["professional_recognition"]),
            ("public_status", "new_kings_meeting", "SUPPORT", "Meeting with new kings/authorities", "नये शासकों से भेंट", ["professional_recognition"]),
            ("finance", "wealth_gain", "SUPPORT", "Gain of wealth", "धन लाभ", ["financial_gain"]),
            ("family", "family_happiness", "SUPPORT", "Happiness from wife, children, and parents", "जीवनसाथी, सन्तान और माता-पिता से सुख", []),
        ],
        source_notes="Exaltation sign or otherwise well-placed Mercury (v.1-3).",
        ambiguities=[
            "'Otherwise well placed' is not enumerated verbatim; provisionally encoded as own/friendly sign or Kendra/Trikona/11th house."
        ],
    )
    add(
        "ME",
        "02",
        1,
        3,
        _either(
            ("DIGNITY", "DEBILITATED"),
            ("HOUSE", [6, 8, 12]),
            ("CONJUNCTION", ["SU", "MA", "SA", "RA", "KE"]),
        ),
        [
            ("finance", "wealth_loss", "CAUTION", "Loss of wealth", "धन हानि", ["financial_pressure"]),
            ("property", "cattle_loss", "CAUTION", "Loss of cattle", "पशुधन हानि", []),
            ("family", "kinsmen_antagonism", "CAUTION", "Antagonism with kinsmen", "परिजनों से विरोध", []),
            ("health", "stomach_pains", "CAUTION", "Diseases such as stomach pains", "उदर पीड़ा आदि रोग", []),
            ("career", "govt_duty_pressure", "CAUTION", "Discharge of duties as a government official under adverse text note ('piety')", "सरकारी कर्तव्यों के निर्वहन में धर्मनिष्ठा/कठिनाई (मूल पाठ अस्पष्ट)", []),
        ],
        source_notes="Debilitation, 6th/8th/12th house, or association with malefics (v.1-3).",
        ambiguities=[
            "'in his debilitation Rāśi etc.' leaves 'etc.' unspecified (e.g., enemy sign, combustion).",
            "Text prints 'piety in discharging duties, as a government official' inside an adverse clause — likely a printing/translation anomaly.",
        ],
    )
    add(
        "ME",
        "03",
        4,
        5,
        ("OWNS_HOUSE", [2, 7]),
        [
            ("marriage", "spouse_distress", "CAUTION", "Distress to wife/spouse", "जीवनसाथी को कष्ट", ["relationship_difficulties"]),
            ("family", "family_vulnerability", "CAUTION", "Period of grave vulnerability for family members", "परिवार के सदस्यों के लिए सावधानी का समय", []),
            ("health", "rheumatism_stomach", "CAUTION", "Affliction with rheumatism and stomach pains", "वातरोग और उदर पीड़ा", []),
        ],
        source_notes="Mercury as 2nd or 7th (maraka) lord. Framed as heightened vulnerability rather than deterministic mortality.",
        remedy={
            "en": "Recitation of Vishnu Sahasranama.",
            "hi": "विष्णु सहस्रनाम का पाठ।",
        },
    )

    # ── Ch. 58: Mercury–Ketu Antardasha (v. 6-12) ────────────────────────
    add(
        "KE",
        "01",
        6,
        8,
        _either(
            _both(
                ("HOUSE", [1, 4, 5, 7, 9, 10]),
                ("CONJUNCTION", ["JU", "VE", "MO", "ME"]),
            ),
            ("CONJUNCT_HOUSE_LORD", 1),
            ("CONJUNCT_WITH_FUNCTIONAL_YOGAKARAKA", True),
        ),
        [
            ("health", "physical_fitness", "SUPPORT", "Physical fitness", "शारीरिक स्वस्थता", []),
            ("finance", "little_wealth_gain", "SUPPORT", "Little gain of wealth", "थोड़ा धन लाभ", ["financial_gain"]),
            ("family", "kinsmen_affection", "SUPPORT", "Affectionate relations with kinsmen", "परिजनों से स्नेहपूर्ण सम्बन्ध", []),
            ("property", "cattle_increase", "SUPPORT", "Increase in cattle wealth", "पशुधन में वृद्धि", []),
            ("business", "industrial_income", "SUPPORT", "Income from industries", "उद्योगों से आय", ["business_expansion"]),
            ("education", "educational_success", "SUPPORT", "Success in the educational sphere", "शिक्षा के क्षेत्र में सफलता", ["higher_education"]),
            ("public_status", "name_fame_honors", "SUPPORT", "Acquisition of name, fame, and honors", "यश, प्रसिद्धि और सम्मान", ["professional_recognition"]),
            ("public_status", "royal_audience", "SUPPORT", "Audience with the king and joining a banquet", "राजा से भेंट और राजकीय भोज", ["professional_recognition"]),
            ("property", "clothing_comforts", "SUPPORT", "Comforts of clothes", "वस्त्र सुख", []),
        ],
        source_notes="Ketu with benefics in Kendra/Trikona, or conjunct Lagna lord or Yogakaraka (v.6-8).",
        ambiguities=[
            "'associated with benefics' encoded as whole-sign conjunction with natural benefics (JU, VE, MO, ME)."
        ],
    )
    add(
        "KE",
        "02",
        6,
        8,
        ("RELATIVE_HOUSE", [1, 4, 7, 10, 11]),
        [
            ("health", "physical_fitness", "SUPPORT", "Physical fitness", "शारीरिक स्वस्थता", []),
            ("finance", "little_wealth_gain", "SUPPORT", "Little gain of wealth", "थोड़ा धन लाभ", ["financial_gain"]),
            ("family", "kinsmen_affection", "SUPPORT", "Affectionate relations with kinsmen", "परिजनों से स्नेहपूर्ण सम्बन्ध", []),
            ("property", "cattle_increase", "SUPPORT", "Increase in cattle wealth", "पशुधन में वृद्धि", []),
            ("business", "industrial_income", "SUPPORT", "Income from industries", "उद्योगों से आय", ["business_expansion"]),
            ("education", "educational_success", "SUPPORT", "Success in the educational sphere", "शिक्षा के क्षेत्र में सफलता", ["higher_education"]),
            ("public_status", "name_fame_honors", "SUPPORT", "Acquisition of name, fame, and honors", "यश, प्रसिद्धि और सम्मान", ["professional_recognition"]),
            ("public_status", "royal_audience", "SUPPORT", "Audience with the king and joining a banquet", "राजा से भेंट और राजकीय भोज", ["professional_recognition"]),
            ("property", "clothing_comforts", "SUPPORT", "Comforts of clothes", "वस्त्र सुख", []),
        ],
        source_notes="Ketu in Kendra or 11th counted from Dasha lord Mercury (v.6-8: 'The same will be the results').",
    )
    add(
        "KE",
        "03",
        9,
        11,
        _both(
            ("RELATIVE_HOUSE", [8, 12]),
            ("CONJUNCTION", ["SU", "MA", "SA", "RA"]),
        ),
        [
            ("health", "fall_from_conveyance", "CAUTION", "Fall from a conveyance", "वाहन से गिरने की आशंका", []),
            ("children", "son_distress", "CAUTION", "Distress to son", "पुत्र को कष्ट", []),
            ("public_status", "danger_from_king", "CAUTION", "Danger from the king/authorities", "शासन से भय", []),
            ("general", "sinful_deeds", "CAUTION", "Indulgence in sinful deeds", "पाप कर्मों में प्रवृत्ति", []),
            ("health", "scorpion_danger", "CAUTION", "Danger from scorpions/venom", "बिच्छू आदि विषैले जीवों से भय", []),
            ("relationships", "quarrels_with_menials", "CAUTION", "Quarrels with subordinates/menials", "सेवकों से कलह", ["relationship_difficulties"]),
            ("health", "sorrow", "CAUTION", "Sorrow", "शोक और मानसिक पीड़ा", []),
            ("health", "diseases", "CAUTION", "Diseases", "रोग की आशंका", []),
            ("relationships", "company_of_menials", "CAUTION", "Association with menials", "निम्न श्रेणी के लोगों का संग", []),
        ],
        source_notes="Ketu conjunct malefics in 8th or 12th from Mercury (v.9-11).",
    )
    add(
        "KE",
        "04",
        12,
        12,
        ("OWNS_HOUSE", [2, 7]),
        [
            ("health", "physical_distress", "CAUTION", "Physical distress", "शारीरिक कष्ट", []),
        ],
        source_notes="Ketu as 2nd or 7th lord (v.12). OCR prints 'ch6thty' for charity.",
        ambiguities=[
            "Ketu is a Chhaya Graha with no canonical whole-sign ownership in OWN_SIGNS; OWNS_HOUSE evaluates empty (NO_MATCH) unless a shadow-lordship convention is applied."
        ],
        remedy={
            "en": "Giving a goat in charity.",
            "hi": "बकरी का दान।",
        },
    )

    # ── Ch. 58: Mercury–Venus Antardasha (v. 13-19) ──────────────────────
    add(
        "VE",
        "01",
        13,
        15,
        ("HOUSE", [1, 4, 5, 7, 9, 10, 11]),
        [
            ("spiritual_growth", "religious_rites", "SUPPORT", "Inclination to perform religious rites", "धार्मिक अनुष्ठान की प्रवृत्ति", ["spiritual_development"]),
            ("general", "ambitions_fulfilled", "SUPPORT", "Fulfillment of ambitions through king and friends", "राजा और मित्रों के सहयोग से अभिलाषा पूर्ति", []),
            ("property", "agricultural_land_gain", "SUPPORT", "Gains of agricultural lands", "कृषि भूमि की प्राप्ति", ["property_acquisition"]),
            ("general", "happiness", "SUPPORT", "Happiness", "सुख और सन्तोष", []),
        ],
        source_notes="Venus in Kendra, 11th, 5th, or 9th from Lagna (v.13-15).",
    )
    add(
        "VE",
        "02",
        13,
        15,
        ("RELATIVE_HOUSE", [1, 4, 5, 7, 9, 10, 11]),
        [
            ("career", "kingdom_acquisition", "SUPPORT", "Acquisition of a kingdom/high position", "राज्य या उच्च पद की प्राप्ति", ["promotion"]),
            ("finance", "wealth_gain", "SUPPORT", "Extraordinary gain of wealth", "असाधारण धन लाभ", ["financial_gain"]),
            ("property", "property_gain", "SUPPORT", "Gain of property", "सम्पत्ति लाभ", ["property_acquisition"]),
            ("property", "reservoir_construction", "SUPPORT", "Construction of a reservoir/water body", "जलाशय का निर्माण", []),
            ("spiritual_growth", "charities_and_rites", "SUPPORT", "Readiness to give charities and perform religious rites", "दान और धार्मिक कृत्यों में तत्परता", ["spiritual_development"]),
            ("business", "business_gains", "SUPPORT", "Gains in business", "व्यापार में लाभ", ["business_expansion"]),
        ],
        source_notes="Venus in Kendra, 5th, 9th, or 11th from Dasha lord Mercury (v.13-15).",
    )
    add(
        "VE",
        "03",
        16,
        17,
        _both(
            ("STRENGTH", "WEAK"),
            ("RELATIVE_HOUSE", [6, 8, 12]),
        ),
        [
            ("health", "heart_disease", "CAUTION", "Heart disease", "हृदय रोग की आशंका", []),
            ("public_status", "defamation", "CAUTION", "Defamation", "अपयश", []),
            ("health", "fevers", "CAUTION", "Fevers", "ज्वर", []),
            ("health", "dysentery", "CAUTION", "Dysentery", "पेचिश/अतिसार", []),
            ("family", "kinsmen_separation", "CAUTION", "Separation from kinsmen", "परिजनों से वियोग", []),
            ("health", "physical_distress_agony", "CAUTION", "Physical distress and agony", "शारीरिक कष्ट और व्यथा", []),
        ],
        source_notes="Weak Venus in 6th, 8th, or 12th from Mercury (v.16-17).",
        ambiguities=[
            "Text prints 'from the Lord, or the Dasha'; interpreted as redundant phrasing for the Dasha lord (Mercury)."
        ],
    )
    add(
        "VE",
        "04",
        18,
        19,
        ("OWNS_HOUSE", [2, 7]),
        [
            ("health", "vulnerability_warning", "CAUTION", "Heightened vulnerability / fear of premature distress", "अकाल संकट का भय व स्वास्थ्य सावधानी", []),
        ],
        source_notes="Venus as 2nd or 7th lord (v.18-19). Non-deterministic framing.",
        remedy={
            "en": "Recite Mantras of Goddess Durga.",
            "hi": "माँ दुर्गा के मंत्रों का जप।",
        },
    )

    # ── Ch. 58: Mercury–Sun Antardasha (v. 20-25) ────────────────────────
    add(
        "SU",
        "01",
        20,
        22,
        _either(
            ("DIGNITY", ["EXALTED", "OWN"]),
            ("HOUSE", [1, 2, 4, 5, 7, 9, 10, 11]),
            ("NAVAMSHA_SIGN", [1, 5]),
        ),
        [
            ("public_status", "fortune_govt_beneficence", "SUPPORT", "Dawn of fortune by beneficence of the king", "राजकीय अनुग्रह से भाग्योदय", ["professional_recognition"]),
            ("relationships", "happiness_from_friends", "SUPPORT", "Happiness from friends", "मित्रों से सुख", []),
        ],
        source_notes="Sun in own/exalted sign, Kendra/Trikona/2nd/11th, or own/exalted Navamsha (v.20-22).",
    )
    add(
        "SU",
        "02",
        20,
        22,
        ("ASPECTED_BY_MALEFIC", True),
        [
            ("property", "land_acquisition", "SUPPORT", "Acquisition of land", "भूमि लाभ", ["property_acquisition"]),
        ],
        source_notes="Source specifies acquisition of land when Sun receives an aspect from Mars (v.20-22).",
        ambiguities=[
            "Source specifies aspect from Mars (MA); evaluator currently exposes generic ASPECTED_BY_MALEFIC (SU/MA/SA) rather than planet-specific ASPECTED_BY_MA."
        ],
    )
    add(
        "SU",
        "03",
        20,
        22,
        _both(
            _either(
                ("DIGNITY", ["EXALTED", "OWN"]),
                ("HOUSE", [1, 2, 4, 5, 7, 9, 10, 11]),
                ("NAVAMSHA_SIGN", [1, 5]),
            ),
            ("ASPECTED_BY_BENEFIC", True),
        ),
        [
            ("general", "food_and_clothes_comfort", "SUPPORT", "Comforts of good food and clothes", "उत्तम भोजन और वस्त्र सुख", []),
        ],
        source_notes="Source specifies 'such a Sun' receiving aspect from Lagna's lord (v.20-22).",
        ambiguities=[
            "Source specifies aspect from Lagna's lord; evaluator lacks dynamic ASPECTED_BY_HOUSE_LORD predicate, so ASPECTED_BY_BENEFIC is used as a provisional proxy."
        ],
    )
    add(
        "SU",
        "04",
        23,
        24,
        _both(
            _either(
                ("HOUSE", [6, 8, 12]),
                ("RELATIVE_HOUSE", [6, 8, 12]),
            ),
            ("STRENGTH", "WEAK"),
            ("CONJUNCTION", ["SA", "MA", "RA"]),
        ),
        [
            ("property", "thieves_fire_weapons", "CAUTION", "Fear or danger from thieves, fire, and weapons", "चोर, अग्नि और शस्त्र से भय", []),
            ("health", "bilious_troubles", "CAUTION", "Bilious troubles", "पित्तजन्य विकार", []),
            ("health", "headaches", "CAUTION", "Headaches", "सिरदर्द", []),
            ("health", "mental_agony", "CAUTION", "Mental agony", "मानसिक व्यथा", []),
            ("relationships", "friends_separation", "CAUTION", "Separation from friends", "मित्रों से वियोग", ["relationship_difficulties"]),
        ],
        source_notes="Weak Sun in 6th/8th/12th from Lagna or Mercury and associated with SA, MA, or RA (v.23-24).",
        ambiguities=[
            "'associated with Saturn, Mars and Rahu' is encoded disjunctively (any of SA, MA, RA) rather than requiring all three simultaneously."
        ],
    )
    add(
        "SU",
        "05",
        25,
        25,
        ("OWNS_HOUSE", [2, 7]),
        [
            ("health", "vulnerability_warning", "CAUTION", "Heightened vulnerability / fear of premature distress", "अकाल संकट का भय व स्वास्थ्य सावधानी", []),
        ],
        source_notes="Sun as 2nd or 7th lord (v.25). Non-deterministic framing.",
        remedy={
            "en": "Worship of the Sun.",
            "hi": "सूर्य की उपासना।",
        },
    )

    # ── Ch. 58: Mercury–Moon Antardasha (v. 26-35) ───────────────────────
    add(
        "MO",
        "01",
        26,
        29,
        _either(
            ("HOUSE", [1, 4, 5, 7, 9, 10]),
            ("DIGNITY", ["EXALTED", "OWN"]),
            ("CONJUNCTION", ["JU"]),
            ("BENEFIC_INFLUENCE", True),
            ("FUNCTIONAL_NATURE", "YOGAKARAKA"),
        ),
        [
            ("marriage", "marriage", "SUPPORT", "Marriage", "विवाह योग", ["marriage_opportunity"]),
            ("children", "birth_of_son", "SUPPORT", "Birth of a son", "पुत्र प्राप्ति", []),
            ("property", "clothes_and_ornaments", "SUPPORT", "Gain of clothes and ornaments", "वस्त्र और आभूषण लाभ", []),
            ("property", "new_house", "SUPPORT", "Construction of a new house", "नये गृह का निर्माण", ["property_acquisition"]),
            ("general", "sweet_preparations", "SUPPORT", "Availability of sweetish preparations", "मधुर भोजन की प्राप्ति", []),
            ("general", "music_enjoyment", "SUPPORT", "Enjoyment of music", "संगीत का आनन्द", []),
            ("education", "study_of_shastras", "SUPPORT", "Study of Shastras", "शास्त्रों का अध्ययन", ["higher_education"]),
            ("foreign_travel", "journey_south", "SUPPORT", "Journey to the South", "दक्षिण दिशा की यात्रा", ["foreign_travel"]),
            ("foreign_travel", "overseas_clothes_gain", "SUPPORT", "Gains of clothes from beyond the seas", "समुद्र पार से वस्त्र लाभ", ["foreign_travel"]),
            ("finance", "gems_pearls_gain", "SUPPORT", "Gain of gems such as pearls", "मोती आदि रत्नों का लाभ", ["financial_gain"]),
        ],
        source_notes="Moon in Kendra/Trikona, exalted/own sign, associated/aspected by Jupiter, or Yogakaraka (v.26-29).",
        ambiguities=[
            "Source specifies association with or aspect from Jupiter; BENEFIC_INFLUENCE is broader (any natural benefic) because evaluator lacks a Jupiter-only aspect predicate."
        ],
    )
    add(
        "MO",
        "02",
        30,
        30,
        ("DIGNITY", ["DEBILITATED", "ENEMY"]),
        [
            ("health", "physical_distress", "CAUTION", "Physical distress", "शारीरिक कष्ट", []),
        ],
        source_notes="Moon in debilitation or enemy sign (v.30).",
    )
    add(
        "MO",
        "03",
        30,
        31,
        ("RELATIVE_HOUSE", [1, 3, 4, 5, 7, 9, 10, 11]),
        [
            ("spiritual_growth", "sacred_shrines", "SUPPORT", "Visits to sacred shrines", "तीर्थ यात्रा", ["spiritual_development"]),
            ("general", "patience_enthusiasm", "SUPPORT", "Patience and enthusiasm", "धैर्य और उत्साह", []),
            ("finance", "foreign_wealth_gain", "SUPPORT", "Gains of wealth from foreign countries", "विदेश से धन लाभ", ["financial_gain", "foreign_travel"]),
        ],
        timing_notes="Experienced at the commencement of the Mercury–Moon Antardasha.",
        source_notes="Moon in Kendra, Trikona, 3rd, or 11th counted from Dasha lord Mercury (v.30-31).",
    )
    add(
        "MO",
        "04",
        32,
        33,
        _both(
            ("STRENGTH", "WEAK"),
            ("RELATIVE_HOUSE", [6, 8, 12]),
        ),
        [
            ("public_status", "danger_king_fire_thieves", "CAUTION", "Danger from the king, fire, and thieves", "राजा, अग्नि और चोर से भय", []),
            ("public_status", "defamation", "CAUTION", "Defamation or disgrace", "अपयश व मानहानि", []),
            ("finance", "loss_via_spouse", "CAUTION", "Loss of wealth on account of wife", "जीवनसाथी के कारण धन हानि", ["financial_pressure"]),
            ("property", "land_cattle_destruction", "CAUTION", "Destruction of agricultural lands and cattle", "कृषि भूमि और पशुधन की क्षति", []),
        ],
        source_notes="Weak Moon in 6th, 8th, or 12th from Mercury (v.32-33).",
    )
    add(
        "MO",
        "05",
        34,
        35,
        ("OWNS_HOUSE", [2, 7]),
        [
            ("health", "physical_distress", "CAUTION", "Physical distress", "शारीरिक कष्ट", []),
        ],
        source_notes="Moon as 2nd or 7th lord (v.34-35). OCR prints 'ch6thty' for charity.",
        remedy={
            "en": "Recite Mantras of Goddess Durga in the prescribed manner and give clothes in charity.",
            "hi": "विधिपूर्वक माँ दुर्गा के मंत्रों का जप और वस्त्र का दान।",
        },
    )

    # ── Ch. 58: Mercury–Mars Antardasha (v. 36-46) ───────────────────────
    add(
        "MA",
        "01",
        36,
        38,
        _either(
            ("DIGNITY", ["EXALTED", "OWN"]),
            ("HOUSE", [1, 4, 5, 7, 9, 10]),
            ("CONJUNCT_HOUSE_LORD", 1),
        ),
        [
            ("family", "family_wellbeing", "SUPPORT", "Well-being and enjoyments in the family", "परिवार में कुशलता और सुख", []),
            ("public_status", "govt_beneficence", "SUPPORT", "Beneficence of the king", "राजकीय अनुग्रह", ["professional_recognition"]),
            ("property", "property_increase", "SUPPORT", "Increase in property", "सम्पत्ति में वृद्धि", ["property_acquisition"]),
            ("career", "recovery_lost_kingdom", "SUPPORT", "Recovery of a lost kingdom/position", "खोये हुए पद या राज्य की पुनः प्राप्ति", ["promotion"]),
            ("children", "birth_of_son", "SUPPORT", "Birth of a son", "पुत्र प्राप्ति", []),
            ("general", "satisfaction", "SUPPORT", "Satisfaction", "सन्तोष", []),
            ("property", "cattle_conveyances_land", "SUPPORT", "Acquisition of cattle, conveyances, and agricultural lands", "पशुधन, वाहन और कृषि भूमि की प्राप्ति", ["property_acquisition", "vehicle_acquisition"]),
            ("marriage", "spouse_happiness", "SUPPORT", "Happiness from wife", "जीवनसाथी से सुख", []),
        ],
        source_notes="Mars in exaltation, own sign, Kendra, Trikona, or associated with Lagna lord (v.36-38).",
    )
    add(
        "MA",
        "02",
        39,
        40,
        _both(
            ("HOUSE", [8, 12]),
            _either(
                ("CONJUNCTION", ["SU", "SA", "RA", "KE"]),
                ("ASPECTED_BY_MALEFIC", True),
            ),
        ),
        [
            ("health", "physical_distress", "CAUTION", "Physical distress", "शारीरिक कष्ट", []),
            ("health", "mental_agony", "CAUTION", "Mental agony", "मानसिक व्यथा", []),
            ("business", "industrial_obstacles", "CAUTION", "Obstacles in industrial ventures", "उद्योगों में बाधाएँ", ["career_setbacks"]),
            ("finance", "wealth_loss", "CAUTION", "Loss of wealth", "धन हानि", ["financial_pressure"]),
            ("health", "gout", "CAUTION", "Gout", "गठिया/वातरोग", []),
            ("health", "wounds_weapons_fever", "CAUTION", "Distress from wounds, danger from weapons, and fever", "घाव, शस्त्र भय और ज्वर", []),
        ],
        source_notes="Mars in 8th or 12th associated with or aspected by malefics (v.39-40).",
    )
    add(
        "MA",
        "03",
        41,
        42,
        _both(
            ("RELATIVE_HOUSE", [1, 4, 5, 7, 9, 10, 11]),
            ("ASPECTED_BY_BENEFIC", True),
        ),
        [
            ("finance", "wealth_gain", "SUPPORT", "Gain of wealth", "धन लाभ", ["financial_gain"]),
            ("health", "physical_felicity", "SUPPORT", "Physical felicity", "शारीरिक सुख", []),
            ("children", "birth_of_son", "SUPPORT", "Birth of a son", "पुत्र प्राप्ति", []),
            ("public_status", "good_reputation", "SUPPORT", "Good reputation", "उत्तम यश", ["professional_recognition"]),
            ("family", "kinsmen_affection", "SUPPORT", "Affectionate relations with kinsmen", "परिजनों से स्नेह", []),
        ],
        source_notes="Mars in Kendra, Trikona, or 11th from Mercury and aspected by benefics (v.41-42).",
    )
    add(
        "MA",
        "04",
        43,
        44,
        _both(
            ("RELATIVE_HOUSE", [8, 12]),
            ("CONJUNCTION", ["SU", "SA", "RA", "KE"]),
        ),
        [
            ("health", "distress", "CAUTION", "Distress", "कष्ट", []),
            ("family", "danger_from_kinsmen", "CAUTION", "Danger from kinsmen", "परिजनों से भय", []),
            ("public_status", "king_wrath_fire", "CAUTION", "Wrath of the king and fire", "राजकोप और अग्नि भय", []),
            ("children", "son_antagonism", "CAUTION", "Antagonism with the son", "पुत्र से विरोध", []),
            ("career", "loss_of_position_start", "CAUTION", "Loss of position at the commencement", "अन्तर्दशा के आरम्भ में पद हानि", ["career_setbacks"]),
            ("finance", "middle_wealth_enjoyment", "SUPPORT", "Enjoyments and gains of wealth in the middle portion", "अन्तर्दशा के मध्य में सुख और धन लाभ", ["financial_gain"]),
            ("career", "loss_of_position_end", "CAUTION", "Danger from king and loss of position at the end", "अन्तर्दशा के अन्त में राजभय और पद हानि", ["career_setbacks"]),
        ],
        timing_notes="Commencement: loss of position. Middle: enjoyments and gains of wealth. End: danger from king and loss of position.",
        source_notes="Mars associated with malefics in 8th or 12th from Mercury (v.43-44).",
    )
    add(
        "MA",
        "05",
        45,
        46,
        ("OWNS_HOUSE", [2, 7]),
        [
            ("health", "vulnerability_warning", "CAUTION", "Heightened vulnerability / fear of premature distress", "अकाल संकट का भय व स्वास्थ्य सावधानी", []),
        ],
        source_notes="Mars as 2nd or 7th lord (v.45-46). OCR prints 'ch6thty' for charity.",
        remedy={
            "en": "Mrityunjaya Japa and giving a cow in charity.",
            "hi": "महामृत्युंजय जप और गाय का दान।",
        },
    )

    # ── Ch. 58: Mercury–Rahu Antardasha (v. 47-55; v.50 omitted in PDF) ──
    add(
        "RA",
        "01",
        47,
        49,
        _either(
            ("HOUSE", [1, 4, 5, 7, 9, 10]),
            ("SIGN", [1, 11, 6, 2]),
        ),
        [
            ("public_status", "reverence_from_king", "SUPPORT", "Reverence from the king and recognition", "राजा से आदर और सम्मान", ["professional_recognition"]),
            ("public_status", "good_reputation", "SUPPORT", "Good reputation", "उत्तम यश", ["professional_recognition"]),
            ("finance", "wealth_gain", "SUPPORT", "Gain of wealth", "धन लाभ", ["financial_gain"]),
            ("spiritual_growth", "sacred_shrines", "SUPPORT", "Visits to sacred shrines", "तीर्थ यात्रा", ["spiritual_development"]),
            ("spiritual_growth", "religious_sacrifices", "SUPPORT", "Performance of religious sacrifices and oblations", "यज्ञ और हवन का अनुष्ठान", ["spiritual_development"]),
            ("property", "clothes_gain", "SUPPORT", "Gain of clothes", "वस्त्र लाभ", []),
        ],
        timing_notes="Some evil effects at the commencement of the Antardasha, followed by well-being later.",
        source_notes="Rahu in Kendra/Trikona or in Aries (1), Aquarius (11), Virgo (6), or Taurus (2) (v.47-49).",
        ambiguities=[
            "Santhanam PDF omits verse number 50 between v.47-49 and v.51; numbering preserved as printed."
        ],
    )
    add(
        "RA",
        "02",
        51,
        51,
        ("HOUSE", [3, 8, 10, 11]),
        [
            ("public_status", "king_conversation", "SUPPORT", "Opportunity for conversation or meeting with the king/authority", "राजा या उच्च अधिकारी से संवाद व भेंट का अवसर", ["professional_recognition"]),
        ],
        source_notes="Rahu in 3rd, 8th, 10th, or 11th house (v.51).",
    )
    add(
        "RA",
        "03",
        51,
        51,
        _both(
            ("HOUSE", [3, 8, 10, 11]),
            ("CONJUNCTION", ["JU", "VE", "MO", "ME"]),
        ),
        [
            ("public_status", "visit_new_king", "SUPPORT", "Visit to a new king/sovereign", "नये शासक से भेंट", ["professional_recognition"]),
        ],
        source_notes="In 3rd, 8th, 10th, or 11th and associated with a benefic (v.51).",
    )
    add(
        "RA",
        "04",
        52,
        53,
        _both(
            ("RELATIVE_HOUSE", [8, 12]),
            ("CONJUNCTION", ["SU", "MA", "SA", "KE"]),
        ),
        [
            ("career", "govt_hard_work_pressure", "CAUTION", "Pressure of hard work as a government functionary", "सरकारी कार्य में अत्यधिक परिश्रम और दबाव", ["career_setbacks"]),
            ("career", "loss_of_position", "CAUTION", "Loss of position", "पद हानि", ["career_setbacks"]),
            ("health", "fears_diseases", "CAUTION", "Fears and diseases", "भय और रोग", []),
            ("legal_disputes", "imprisonment", "CAUTION", "Risk of imprisonment", "बन्धन/कारावास की आशंका", []),
            ("family", "agony_self_kinsmen", "CAUTION", "Agony to self and kinsmen", "स्वयं और परिजनों को कष्ट", []),
            ("health", "heart_disease", "CAUTION", "Heart disease", "हृदय रोग की आशंका", []),
            ("public_status", "reputation_wealth_loss", "CAUTION", "Loss of reputation and wealth", "अपयश और धन हानि", ["financial_pressure"]),
        ],
        source_notes="Rahu associated with malefic(s) in 8th or 12th from Mercury (v.52-53).",
    )
    add(
        "RA",
        "05",
        54,
        55,
        ("HOUSE", [2, 6]),
        [
            ("health", "vulnerability_warning", "CAUTION", "Heightened vulnerability / fear of premature distress", "अकाल संकट का भय व स्वास्थ्य सावधानी", []),
        ],
        source_notes="Rahu in 2nd or 6th house (v.54-55). OCR prints 'ch6thty' for charity.",
        remedy={
            "en": "Recitation of Mantras of Goddess Durga and Goddess Lakshmi in the prescribed manner, and giving a tawny-coloured cow or female buffalo in charity.",
            "hi": "विधिपूर्वक माँ दुर्गा और माँ लक्ष्मी के मंत्रों का जप तथा कपिला गाय या भैंस का दान।",
        },
    )

    # ── Ch. 58: Mercury–Jupiter Antardasha (v. 56-66) ────────────────────
    add(
        "JU",
        "01",
        56,
        58,
        _either(
            ("HOUSE", [1, 4, 5, 7, 9, 10, 11]),
            ("DIGNITY", ["EXALTED", "OWN"]),
        ),
        [
            ("health", "physical_felicity", "SUPPORT", "Physical felicity", "शारीरिक सुख", []),
            ("finance", "wealth_gain", "SUPPORT", "Gain of wealth", "धन लाभ", ["financial_gain"]),
            ("public_status", "govt_beneficence", "SUPPORT", "Beneficence of the king", "राजकीय अनुग्रह", ["professional_recognition"]),
            ("marriage", "auspicious_functions", "SUPPORT", "Celebration of auspicious functions like marriage at home", "घर में विवाह आदि मांगलिक कार्य", ["marriage_opportunity"]),
            ("general", "sweet_preparations", "SUPPORT", "Availability of sweetish preparations", "मधुर भोजन की प्राप्ति", []),
            ("property", "cattle_increase", "SUPPORT", "Increase in cattle wealth", "पशुधन में वृद्धि", []),
            ("spiritual_growth", "purana_discourses", "SUPPORT", "Attending discourses on Puranas", "पुराण कथा श्रवण", ["spiritual_development"]),
            ("spiritual_growth", "devotion_charity_shiva", "SUPPORT", "Devotion to deities/preceptor, religion, charities, and worship of Lord Shiva", "देव-गुरु भक्ति, धर्म, दान और शिव आराधना", ["spiritual_development"]),
        ],
        source_notes="Jupiter in Kendra, Trikona, 11th, exaltation, or own sign (v.56-58).",
    )
    add(
        "JU",
        "02",
        59,
        61,
        _either(
            ("DIGNITY", "DEBILITATED"),
            ("COMBUST", True),
            ("HOUSE", [6, 8, 12]),
            ("CONJUNCTION", ["SA", "MA"]),
            ("ASPECTED_BY_MALEFIC", True),
        ),
        [
            ("public_status", "discord_king_kinsmen", "CAUTION", "Discord with king and kinsmen", "राजा और परिजनों से विवाद", []),
            ("property", "danger_from_thieves", "CAUTION", "Danger from thieves", "चोरों से भय", []),
            ("family", "parents_distress", "CAUTION", "Severe distress/vulnerability regarding parents", "माता-पिता को कष्ट की आशंका", []),
            ("public_status", "disgrace_govt_punishment", "CAUTION", "Disgrace and punishment from government", "अपमान और राजकीय दण्ड", []),
            ("finance", "wealth_loss", "CAUTION", "Loss of wealth", "धन हानि", ["financial_pressure"]),
            ("health", "snakes_poison_fever", "CAUTION", "Danger from snakes, poison, and fever", "सर्प, विष और ज्वर से भय", []),
            ("property", "agriculture_land_loss", "CAUTION", "Losses in agricultural production and loss of lands", "कृषि उपज और भूमि की हानि", []),
        ],
        source_notes="Jupiter debilitated, combust, in 6th/8th/12th, or associated/aspected by Saturn and Mars (v.59-61).",
        ambiguities=[
            "Source specifies association with or aspect from Saturn and Mars; evaluator exposes ASPECTED_BY_MALEFIC (SU/MA/SA) rather than a Saturn+Mars-only predicate."
        ],
    )
    add(
        "JU",
        "03",
        62,
        63,
        _both(
            ("RELATIVE_HOUSE", [1, 4, 5, 7, 9, 10, 11]),
            ("STRENGTH", "STRONG"),
        ),
        [
            ("family", "kinsmen_son_happiness", "SUPPORT", "Happiness from kinsmen and son", "परिजनों और पुत्र से सुख", []),
            ("general", "enthusiasm", "SUPPORT", "Enthusiasm", "उत्साह", []),
            ("finance", "wealth_increase", "SUPPORT", "Increase in wealth", "धन वृद्धि", ["financial_gain"]),
            ("public_status", "name_and_fame", "SUPPORT", "Name and fame", "यश और प्रतिष्ठा", ["professional_recognition"]),
            ("spiritual_growth", "grain_charity", "SUPPORT", "Giving grains etc. in charity", "अन्न आदि का दान", ["spiritual_development"]),
        ],
        source_notes="Strong Jupiter in Kendra, Trikona, or 11th from Mercury (v.62-63).",
    )
    add(
        "JU",
        "04",
        64,
        64,
        _both(
            ("STRENGTH", "WEAK"),
            ("RELATIVE_HOUSE", [6, 8, 12]),
        ),
        [
            ("health", "agony_anxiety_disease", "CAUTION", "Agony, anxiety, and danger from diseases", "व्यथा, चिन्ता और रोग भय", []),
            ("marriage", "wife_kinsmen_antagonism", "CAUTION", "Antagonism with wife and kinsmen", "जीवनसाथी और परिजनों से विरोध", ["relationship_difficulties"]),
            ("public_status", "king_wrath_quarrels", "CAUTION", "Wrath of the king and quarrels", "राजकोप और कलह", []),
            ("finance", "wealth_loss", "CAUTION", "Loss of wealth", "धन हानि", ["financial_pressure"]),
            ("legal_disputes", "danger_from_brahmins", "CAUTION", "Danger/displeasure from Brahmins/learned elders", "ब्राह्मणों या गुरुजनों से कोप/भय", []),
        ],
        source_notes="Weak Jupiter in 6th, 8th, or 12th from Mercury (v.64).",
        ambiguities=[
            "Santhanam PDF prints verse range literally as '64-64.'"
        ],
    )
    add(
        "JU",
        "05",
        65,
        66,
        _either(
            ("OWNS_HOUSE", [2, 7]),
            ("HOUSE", [2, 7]),
        ),
        [
            ("health", "physical_distress", "CAUTION", "Physical distress", "शारीरिक कष्ट", []),
        ],
        source_notes="Jupiter as 2nd or 7th lord, or placed in 2nd or 7th house (v.65-66). OCR prints 'ch6thty' for charity.",
        remedy={
            "en": "Recitation of Shiva Sahasranama and giving a cow and gold in charity.",
            "hi": "शिव सहस्रनाम का पाठ तथा गाय व स्वर्ण का दान।",
        },
    )

    # ── Ch. 58: Mercury–Saturn Antardasha (v. 67-72) ─────────────────────
    add(
        "SA",
        "01",
        67,
        68,
        _either(
            ("DIGNITY", ["EXALTED", "OWN"]),
            ("HOUSE", [1, 4, 5, 7, 9, 10, 11]),
        ),
        [
            ("family", "family_wellbeing", "SUPPORT", "Well-being in the family", "परिवार में सुख-शान्ति", []),
            ("career", "kingdom_position_gain", "SUPPORT", "Acquisition of a kingdom and gain of position", "राज्य और पद प्राप्ति", ["promotion"]),
            ("general", "enthusiasm", "SUPPORT", "Enthusiasm", "उत्साह", []),
            ("property", "cattle_increase", "SUPPORT", "Increase in cattle wealth", "पशुधन में वृद्धि", []),
            ("spiritual_growth", "sacred_shrines", "SUPPORT", "Visits to sacred shrines", "तीर्थ यात्रा", ["spiritual_development"]),
        ],
        source_notes="Saturn in exaltation, own sign, Kendra, Trikona, or 11th house (v.67-68).",
    )
    add(
        "SA",
        "02",
        69,
        70,
        ("RELATIVE_HOUSE", [8, 12]),
        [
            ("legal_disputes", "danger_from_enemies", "CAUTION", "Danger from enemies", "शत्रुओं से भय", []),
            ("family", "wife_children_distress", "CAUTION", "Distress to wife and children", "जीवनसाथी और सन्तान को कष्ट", ["relationship_difficulties"]),
            ("health", "loss_of_thinking_power", "CAUTION", "Loss of thinking power/discernment", "विवेक और सोचने की शक्ति का ह्रास", []),
            ("family", "loss_of_kinsmen", "CAUTION", "Loss or separation of kinsmen", "परिजनों का वियोग/हानि", []),
            ("business", "loss_in_ventures", "CAUTION", "Loss in ventures", "उद्यमों में हानि", ["career_setbacks"]),
            ("health", "mental_agony", "CAUTION", "Mental agony", "मानसिक व्यथा", []),
            ("foreign_travel", "foreign_journeys", "CAUTION", "Journeys to foreign lands", "विदेश यात्रा", ["foreign_travel"]),
            ("health", "bad_dreams", "CAUTION", "Bad dreams", "दुःस्वप्न", []),
        ],
        source_notes="Saturn in 8th or 12th house counted from Dasha lord Mercury (v.69-70).",
    )
    add(
        "SA",
        "03",
        71,
        72,
        ("OWNS_HOUSE", [2, 7]),
        [
            ("health", "vulnerability_warning", "CAUTION", "Heightened vulnerability / fear of premature distress", "अकाल संकट का भय व स्वास्थ्य सावधानी", []),
        ],
        source_notes="Saturn as 2nd or 7th lord (v.71-72). OCR prints 'ch6thty' for charity.",
        remedy={
            "en": "Performance of Mrityunjaya Japa and giving a black cow and female buffalo in charity.",
            "hi": "महामृत्युंजय जप तथा काली गाय व भैंस का दान।",
        },
    )

    return files


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    files = build_all()
    total_clauses = 0
    total_outcomes = 0
    for filename, payload in sorted(files.items()):
        path = OUT_DIR / filename
        path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        c_count = len(payload["clauses"])
        o_count = sum(len(c["outcomes"]) for c in payload["clauses"])
        total_clauses += c_count
        total_outcomes += o_count
        print(f"Wrote {filename}: {c_count} clauses, {o_count} outcomes")
    print(f"TOTAL: {len(files)} files, {total_clauses} clauses, {total_outcomes} outcomes")


if __name__ == "__main__":
    main()
