"""Build V10A Classical Benefic Yogas JSON files under src/parashar/knowledge/classical/yogas/.

Sources (BPHS Santhanam PDF — verbatim text in /tmp/bphs.txt):
- Ch. 35 (v.1-50): Nabhasha Yogas (3 Ashraya, 2 Dala, 20 Akriti, 7 Sankhya)
- Ch. 36 (v.1-37): Other Yogas (Subha, Gaja Kesari, Amala, Parvata, Kahala, Chamara,
  Shankha, Bhairi, Mridanga, Shrinath, Sharada, Matsya, Kurma, Khadga, Lakshmi,
  Kusuma, Kalanidhi, Lagna Adhi)
- Ch. 37 (v.5-13): Moon's Yogas (Adhi, Sunapha, Anapha, Duradhara, Kemadruma)
- Ch. 38 (v.1-4): Sun's Yogas (Vesi, Vosi, Ubhayachari)
- Ch. 39 (v.6-48): Raja Yogas (incl. Dharma-Karmadhipati & Kendra-Trikona)
- Ch. 40 (v.2, 13, 15): Yogas for Royal Association
- Ch. 41 (v.2-17, 28): Combinations for Wealth (Dhana Yogas) & Vishnu-Lakshmi Raja Yoga
- Ch. 75 (v.1-22): Pancha Mahapurusha Yogas (Ruchaka, Bhadra, Hamsa, Malavya, Sasa)

All clauses and outcomes preserve:
- expert_review_status: "NOT_REVIEWED"
- scoring_eligibility: false
- strict safety (no deterministic death, medical diagnosis, or guaranteed adverse outcomes)
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "src" / "parashar" / "knowledge" / "classical" / "yogas"

SOURCE_BASE = {
    "book": "Brihat Parashara Hora Shastra",
    "edition": "BPHS_SANTHANAM_S3_PDF",
    "url": "https://vedic-astro.s3.amazonaws.com/books/bhrihat_parasara_hora_shastra.pdf",
}

SEVEN = ["SU", "MO", "MA", "ME", "JU", "VE", "SA"]
BENEFICS = ["JU", "VE", "ME", "MO"]
MALEFICS = ["SU", "MA", "SA"]
KENDRAS = [1, 4, 7, 10]
TRIKONAS = [1, 5, 9]
PANAPHARAS = [2, 5, 8, 11]
APOKLIMAS = [3, 6, 9, 12]
MOVABLE = [1, 4, 7, 10]
FIXED = [2, 5, 8, 11]
DUAL = [3, 6, 9, 12]
UPACHAYAS = [3, 6, 10, 11]


def leaf(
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


def all_of(cid: str, items: list[dict[str, Any]]) -> dict[str, Any]:
    return {"condition_id": cid, "all": items}


def any_of(cid: str, items: list[dict[str, Any]]) -> dict[str, Any]:
    return {"condition_id": cid, "any": items}


def not_of(cid: str, item: dict[str, Any]) -> dict[str, Any]:
    return {"condition_id": cid, "not": item}


def out(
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


def clause(
    *,
    clause_id: str,
    parent_passage: str,
    chapter: int,
    verse_start: int,
    verse_end: int,
    conditions: dict[str, Any] | None,
    outcomes: list[dict[str, Any]],
    subject_house: int | None = None,
    subject_planet: str | None = None,
    reference_frame: str = "FROM_LAGNA",
    source_notes: str = "",
    ambiguities: list[str] | None = None,
    exceptions: list[dict[str, Any]] | None = None,
    cancellations: list[dict[str, Any]] | None = None,
    source_override: dict[str, Any] | None = None,
) -> dict[str, Any]:
    src = source_override or {
        **SOURCE_BASE,
        "chapter": chapter,
        "verse_start": verse_start,
        "verse_end": verse_end,
    }
    return {
        "clause_id": clause_id,
        "parent_passage": parent_passage,
        "source": src,
        "category": "YOGA",
        "period": {"md": None, "ad": None, "pd": None},
        "scope": "NATAL",
        "subject_house": subject_house,
        "subject_planet": subject_planet,
        "reference_frame": reference_frame,
        "unconditional": False,
        "conditions": conditions,
        "exceptions": list(exceptions or []),
        "cancellations": list(cancellations or []),
        "outcomes": outcomes,
        "source_notes": source_notes,
        "ambiguities": list(ambiguities or []),
        "expert_review_status": "NOT_REVIEWED",
        "scoring_eligibility": False,
        "status": "YELLOW",
    }


def _all_in_houses(prefix: str, planets: list[str], houses: list[int]) -> dict[str, Any]:
    return all_of(
        f"{prefix}-ALL",
        [leaf(f"{prefix}-{p}", p, "HOUSE", "IN", houses) for p in planets],
    )


def _all_in_signs(prefix: str, planets: list[str], signs: list[int]) -> dict[str, Any]:
    return all_of(
        f"{prefix}-ALL",
        [leaf(f"{prefix}-{p}", p, "SIGN", "IN", signs) for p in planets],
    )


# ---------------------------------------------------------------------------
# 1. RAJA YOGAS (BPHS Ch. 39, Ch. 40, Ch. 41 v.28)
# ---------------------------------------------------------------------------
def build_raja_yogas() -> dict[str, Any]:
    clauses: list[dict[str, Any]] = []

    # Ch. 39 v.6-7: Maha Raja Yoga (1st and 5th lord exchange)
    cid = "V10A-RAJA-C01"
    clauses.append(
        clause(
            clause_id=cid,
            parent_passage="BPHS-039-RAJA-YOGA",
            chapter=39,
            verse_start=6,
            verse_end=7,
            subject_house=1,
            conditions=leaf(f"{cid}-1", "LORD_01", "EXCHANGE", "EQ", True, ref="LORD_05"),
            outcomes=[
                out(f"{cid}-O1", cid, "status", "fame_recognition", "SUPPORT",
                    "Maha Raja Yoga: mutual sign exchange between the 1st and 5th lords indicates notable fame and public recognition.",
                    "महा राजयोग: लग्नेश और पंचमेश का परस्पर राशि परिवर्तन उल्लेखनीय यश और सामाजिक प्रतिष्ठा का संकेत देता है।"),
                out(f"{cid}-O2", cid, "general", "happiness_fulfillment", "SUPPORT",
                    "Supports overall happiness, dignity, and fortunate life direction.",
                    "समग्र सुख, गरिमा और शुभ जीवन दिशा का समर्थन करता है।"),
            ],
            source_notes="BPHS Ch. 39 v.6-7 (first limb: Lagna lord & 5th lord exchange). Uses LORD_01/LORD_05 placeholders for lead integration.",
            ambiguities=["Second limb (Atmakaraka & Putrakaraka in Lagna/5th/exaltation/own/Navamsha aspected by benefic) requires Jaimini Chara Karaka facts."],
        )
    )

    # Ch. 39 v.17: Benefics in 1, 2, 4 and malefic in 3
    cid = "V10A-RAJA-C02"
    clauses.append(
        clause(
            clause_id=cid,
            parent_passage="BPHS-039-RAJA-YOGA",
            chapter=39,
            verse_start=17,
            verse_end=17,
            subject_house=1,
            conditions=all_of(
                f"{cid}-ALL",
                [
                    any_of(f"{cid}-H1", [leaf(f"{cid}-H1-{p}", p, "HOUSE", "EQ", 1) for p in BENEFICS]),
                    any_of(f"{cid}-H2", [leaf(f"{cid}-H2-{p}", p, "HOUSE", "EQ", 2) for p in BENEFICS]),
                    any_of(f"{cid}-H4", [leaf(f"{cid}-H4-{p}", p, "HOUSE", "EQ", 4) for p in BENEFICS]),
                    any_of(f"{cid}-H3", [leaf(f"{cid}-H3-{p}", p, "HOUSE", "EQ", 3) for p in MALEFICS]),
                ],
            ),
            outcomes=[
                out(f"{cid}-O1", cid, "status", "authority_royal_status", "SUPPORT",
                    "Benefics occupying the 1st, 2nd, and 4th houses with a malefic in the 3rd house indicate high authority or royal-like status.",
                    "लग्न, द्वितीय और चतुर्थ भाव में शुभ ग्रह तथा तृतीय भाव में पाप ग्रह उच्च अधिकार या राजतुल्य स्थिति का संकेत देते हैं।"),
            ],
            source_notes="BPHS Ch. 39 v.17 verbatim.",
        )
    )

    # Ch. 39 v.18: Exalted Moon, Jupiter, Venus, or Mercury in 2nd house
    cid = "V10A-RAJA-C03"
    clauses.append(
        clause(
            clause_id=cid,
            parent_passage="BPHS-039-RAJA-YOGA",
            chapter=39,
            verse_start=18,
            verse_end=18,
            subject_house=2,
            conditions=any_of(
                f"{cid}-ANY",
                [
                    all_of(
                        f"{cid}-{p}",
                        [
                            leaf(f"{cid}-{p}-H", p, "HOUSE", "EQ", 2),
                            leaf(f"{cid}-{p}-D", p, "DIGNITY", "EQ", "EXALTED"),
                        ],
                    )
                    for p in ["MO", "JU", "VE", "ME"]
                ],
            ),
            outcomes=[
                out(f"{cid}-O1", cid, "wealth", "wealth_prosperity", "SUPPORT",
                    "An exalted Moon, Jupiter, Venus, or Mercury in the 2nd house strongly favors wealth accumulation and prosperity.",
                    "द्वितीय भाव में उच्च के चंद्र, गुरु, शुक्र या बुध धन संचय और समृद्धि का प्रबल समर्थन करते हैं।"),
            ],
            source_notes="BPHS Ch. 39 v.18 verbatim.",
        )
    )

    # Ch. 39 v.20: 6th, 8th, 12th lords weak/afflicted while Lagna lord strong
    cid = "V10A-RAJA-C04"
    clauses.append(
        clause(
            clause_id=cid,
            parent_passage="BPHS-039-RAJA-YOGA",
            chapter=39,
            verse_start=20,
            verse_end=20,
            subject_house=1,
            conditions=all_of(
                f"{cid}-ALL",
                [
                    leaf(f"{cid}-L1", "LORD_01", "DIGNITY", "IN", ["OWN", "EXALTED"]),
                    any_of(
                        f"{cid}-L6",
                        [
                            leaf(f"{cid}-L6-D", "LORD_06", "DIGNITY", "IN", ["DEBILITATED", "ENEMY"]),
                            leaf(f"{cid}-L6-C", "LORD_06", "COMBUST", "EQ", True),
                        ],
                    ),
                    any_of(
                        f"{cid}-L8",
                        [
                            leaf(f"{cid}-L8-D", "LORD_08", "DIGNITY", "IN", ["DEBILITATED", "ENEMY"]),
                            leaf(f"{cid}-L8-C", "LORD_08", "COMBUST", "EQ", True),
                        ],
                    ),
                    any_of(
                        f"{cid}-L12",
                        [
                            leaf(f"{cid}-L12-D", "LORD_12", "DIGNITY", "IN", ["DEBILITATED", "ENEMY"]),
                            leaf(f"{cid}-L12-C", "LORD_12", "COMBUST", "EQ", True),
                        ],
                    ),
                ],
            ),
            outcomes=[
                out(f"{cid}-O1", cid, "status", "authority_rise", "SUPPORT",
                    "With 6th, 8th, and 12th lords debilitated, in enemy signs, or combust while the 1st lord is in own/exalted sign, Raja Yoga favors rise in stature.",
                    "षष्ठेश, अष्टमेश और द्वादशेश नीच, शत्रु राशि या अस्त हों तथा लग्नेश स्वराशि या उच्च का हो तो राजयोग से पद-प्रतिष्ठा में वृद्धि होती है।"),
            ],
            source_notes="BPHS Ch. 39 v.20. Full aspect of Lagna lord on Lagna requires house-lord aspect support.",
            ambiguities=["Verse also states Lagna lord 'gives a Aspect to Lagna'; pending dynamic LORD_01 aspect evaluation."],
        )
    )

    # Ch. 39 v.21: 10th lord in own/exalted sign (plus aspect to Lagna noted)
    cid = "V10A-RAJA-C05"
    clauses.append(
        clause(
            clause_id=cid,
            parent_passage="BPHS-039-RAJA-YOGA",
            chapter=39,
            verse_start=21,
            verse_end=21,
            subject_house=10,
            conditions=leaf(f"{cid}-L10", "LORD_10", "DIGNITY", "IN", ["OWN", "EXALTED"]),
            outcomes=[
                out(f"{cid}-O1", cid, "career", "leadership_authority", "SUPPORT",
                    "A 10th lord in own or exaltation sign aspecting the Lagna indicates strong career authority and royal-like recognition.",
                    "स्वराशि या उच्च के दशमेश की लग्न पर दृष्टि प्रबल कार्यक्षेत्रीय अधिकार और राजतुल्य सम्मान का संकेत देती है।"),
            ],
            source_notes="BPHS Ch. 39 v.21 (first half). Uses LORD_10 placeholder.",
            ambiguities=["Full clause requires verifying 10th lord's aspect on Lagna; alternative limb 'benefics in Kendras' is covered separately."],
        )
    )

    # Ch. 39 v.33-34: 9th lord and 5th lord conjunction / mutual 7th
    cid = "V10A-RAJA-C06"
    clauses.append(
        clause(
            clause_id=cid,
            parent_passage="BPHS-039-RAJA-YOGA",
            chapter=39,
            verse_start=33,
            verse_end=34,
            subject_house=9,
            conditions=any_of(
                f"{cid}-ANY",
                [
                    leaf(f"{cid}-CONJ", "LORD_09", "CONJUNCTION", "IN", ["LORD_05"]),
                    leaf(f"{cid}-H7", "LORD_09", "RELATIVE_HOUSE", "EQ", 7, ref="LORD_05"),
                ],
            ),
            outcomes=[
                out(f"{cid}-O1", cid, "status", "authority_kingdom", "SUPPORT",
                    "Mutual connection between the 9th and 5th lords (conjunction or mutual 7th) forms a premier Raja Yoga supporting high command and honour.",
                    "नवमेश और पंचमेश की युति अथवा परस्पर सप्तम स्थिति श्रेष्ठ राजयोग बनाती है, जो उच्च पद और सम्मान का समर्थन करती है।"),
            ],
            source_notes="BPHS Ch. 39 v.33-34. Uses LORD_09/LORD_05 placeholders.",
            ambiguities=["Mutual aspect beyond 7th (e.g., special aspects of Mars, Jupiter, Saturn) should also be checked in the evaluator integration."],
        )
    )

    # Ch. 39 v.35: 4th lord in 10th and 10th lord in 4th
    cid = "V10A-RAJA-C07"
    clauses.append(
        clause(
            clause_id=cid,
            parent_passage="BPHS-039-RAJA-YOGA",
            chapter=39,
            verse_start=35,
            verse_end=35,
            subject_house=10,
            conditions=all_of(
                f"{cid}-ALL",
                [
                    leaf(f"{cid}-L4", "LORD_04", "HOUSE", "EQ", 10),
                    leaf(f"{cid}-L10", "LORD_10", "HOUSE", "EQ", 4),
                ],
            ),
            outcomes=[
                out(f"{cid}-O1", cid, "status", "authority_rise", "SUPPORT",
                    "Exchange between the 4th lord in the 10th and the 10th lord in the 4th creates a strong Kendra Raja Yoga when linked with the 5th and 9th lords.",
                    "चतुर्थेश दशम भाव में और दशमेश चतुर्थ भाव में होने पर (तथा पंचमेश-नवमेश से संबंध होने पर) प्रबल केंद्र राजयोग बनता है।"),
            ],
            source_notes="BPHS Ch. 39 v.35. Uses LORD_04/LORD_10 placeholders.",
            ambiguities=["Verse also requires these planets to aspect the 5th and 9th lords."],
        )
    )

    # Ch. 39 v.36: Lords of 1, 4, 5, 10 conjunct in 9th house
    cid = "V10A-RAJA-C08"
    clauses.append(
        clause(
            clause_id=cid,
            parent_passage="BPHS-039-RAJA-YOGA",
            chapter=39,
            verse_start=36,
            verse_end=36,
            subject_house=9,
            conditions=all_of(
                f"{cid}-ALL",
                [
                    leaf(f"{cid}-L1", "LORD_01", "HOUSE", "EQ", 9),
                    leaf(f"{cid}-L4", "LORD_04", "HOUSE", "EQ", 9),
                    leaf(f"{cid}-L5", "LORD_05", "HOUSE", "EQ", 9),
                    leaf(f"{cid}-L10", "LORD_10", "HOUSE", "EQ", 9),
                ],
            ),
            outcomes=[
                out(f"{cid}-O1", cid, "status", "widespread_fame", "SUPPORT",
                    "Lords of the 1st, 4th, 5th, and 10th houses occupying the 9th house together signify rulership and fame spreading in all directions.",
                    "लग्नेश, चतुर्थेश, पंचमेश और दशमेश की नवम भाव में युति चारों दिशाओं में फैलने वाले यश और नेतृत्व का संकेत देती है।"),
            ],
            source_notes="BPHS Ch. 39 v.36 verbatim.",
        )
    )

    # Ch. 39 v.37: Dharma-Karmadhipati / Kendra-Trikona conjunction
    cid = "V10A-RAJA-C09"
    clauses.append(
        clause(
            clause_id=cid,
            parent_passage="BPHS-039-RAJA-YOGA",
            chapter=39,
            verse_start=37,
            verse_end=37,
            subject_house=10,
            conditions=any_of(
                f"{cid}-ANY",
                [
                    leaf(f"{cid}-10-9", "LORD_10", "CONJUNCTION", "IN", ["LORD_09"]),
                    leaf(f"{cid}-10-5", "LORD_10", "CONJUNCTION", "IN", ["LORD_05"]),
                    leaf(f"{cid}-4-9", "LORD_04", "CONJUNCTION", "IN", ["LORD_09"]),
                    leaf(f"{cid}-4-5", "LORD_04", "CONJUNCTION", "IN", ["LORD_05"]),
                ],
            ),
            outcomes=[
                out(f"{cid}-O1", cid, "career", "dharma_karmadhipati_status", "SUPPORT",
                    "Dharma-Karmadhipati / Kendra-Trikona Yoga: union of the 4th or 10th lord with the 5th or 9th lord indicates high status, leadership, and righteous achievement.",
                    "धर्म-कर्माधिपति / केंद्र-त्रिकोण राजयोग: चतुर्थेश या दशमेश की पंचमेश या नवमेश के साथ युति उच्च पद, नेतृत्व और धर्मसम्मत सफलता का संकेत देती है।"),
            ],
            source_notes="BPHS Ch. 39 v.37 verbatim.",
        )
    )

    # Ch. 39 v.38: 5th lord in 1/4/10 conjunct 9th or 1st lord
    cid = "V10A-RAJA-C10"
    clauses.append(
        clause(
            clause_id=cid,
            parent_passage="BPHS-039-RAJA-YOGA",
            chapter=39,
            verse_start=38,
            verse_end=38,
            subject_house=5,
            conditions=all_of(
                f"{cid}-ALL",
                [
                    leaf(f"{cid}-H", "LORD_05", "HOUSE", "IN", [1, 4, 10]),
                    any_of(
                        f"{cid}-C",
                        [
                            leaf(f"{cid}-C9", "LORD_05", "CONJUNCTION", "IN", ["LORD_09"]),
                            leaf(f"{cid}-C1", "LORD_05", "CONJUNCTION", "IN", ["LORD_01"]),
                        ],
                    ),
                ],
            ),
            outcomes=[
                out(f"{cid}-O1", cid, "status", "authority_rise", "SUPPORT",
                    "The 5th lord placed in the 1st, 4th, or 10th house and conjunct the 9th or 1st lord indicates attainment of commanding status.",
                    "पंचमेश लग्न, चतुर्थ या दशम भाव में होकर नवमेश या लग्नेश से युत हो तो उच्च पद एवं प्रतिष्ठा की प्राप्ति का संकेत मिलता है।"),
            ],
            source_notes="BPHS Ch. 39 v.38 verbatim.",
        )
    )

    # Ch. 39 v.39: Jupiter in own sign in 9th conjunct Venus or 5th lord (DIRECTLY EXECUTABLE!)
    cid = "V10A-RAJA-C11"
    clauses.append(
        clause(
            clause_id=cid,
            parent_passage="BPHS-039-RAJA-YOGA",
            chapter=39,
            verse_start=39,
            verse_end=39,
            subject_house=9,
            subject_planet="JU",
            conditions=all_of(
                f"{cid}-ALL",
                [
                    leaf(f"{cid}-H", "JU", "HOUSE", "EQ", 9),
                    leaf(f"{cid}-S", "JU", "SIGN", "IN", [9, 12]),
                    any_of(
                        f"{cid}-C",
                        [
                            leaf(f"{cid}-VE", "JU", "CONJUNCTION", "IN", ["VE"]),
                            leaf(f"{cid}-L5", "JU", "CONJUNCT_HOUSE_LORD", "EQ", True, house=5),
                        ],
                    ),
                ],
            ),
            outcomes=[
                out(f"{cid}-O1", cid, "status", "royal_status", "SUPPORT",
                    "Jupiter in its own sign in the 9th house conjunct Venus or the 5th lord indicates attainment of high or royal status.",
                    "नवम भाव में स्वराशि का गुरु शुक्र अथवा पंचमेश के साथ युत हो तो उच्च या राजतुल्य पद का संकेत मिलता है।"),
                out(f"{cid}-O2", cid, "fortune", "dharma_fortune", "SUPPORT",
                    "Strongly supports fortune, wisdom, and honorable patronage.",
                    "भाग्य, विवेक और सम्मानजनक संरक्षण का प्रबल समर्थन करता है।"),
            ],
            source_notes="BPHS Ch. 39 v.39 verbatim. Directly executable using CONJUNCT_HOUSE_LORD.",
        )
    )

    # Ch. 39 v.41: Moon and Venus mutually in 3rd and 11th houses (DIRECTLY EXECUTABLE!)
    cid = "V10A-RAJA-C12"
    clauses.append(
        clause(
            clause_id=cid,
            parent_passage="BPHS-039-RAJA-YOGA",
            chapter=39,
            verse_start=41,
            verse_end=41,
            subject_planet="MO",
            conditions=any_of(
                f"{cid}-ANY",
                [
                    all_of(
                        f"{cid}-A",
                        [
                            leaf(f"{cid}-A-MO", "MO", "HOUSE", "EQ", 3),
                            leaf(f"{cid}-A-VE", "VE", "HOUSE", "EQ", 11),
                        ],
                    ),
                    all_of(
                        f"{cid}-B",
                        [
                            leaf(f"{cid}-B-MO", "MO", "HOUSE", "EQ", 11),
                            leaf(f"{cid}-B-VE", "VE", "HOUSE", "EQ", 3),
                        ],
                    ),
                ],
            ),
            outcomes=[
                out(f"{cid}-O1", cid, "status", "raja_yoga_influence", "SUPPORT",
                    "Moon and Venus placed mutually in the 3rd and 11th houses form a Raja Yoga supporting charm, influence, and worldly elevation.",
                    "चंद्र और शुक्र का परस्पर तृतीय एवं एकादश भाव में स्थित होना राजयोग का निर्माण करता है, जो प्रभाव और उन्नति का समर्थन करता है।"),
            ],
            source_notes="BPHS Ch. 39 v.41 (house-axis limb; verse adds 'and receiving Aspects from each other, while they are placed elsewhere').",
            ambiguities=["Text phrase 'receiving Aspects from each other, while they are placed elsewhere' has differing editorial readings (3-11 axis vs mutual 7th aspect)."],
        )
    )

    # Ch. 39 v.47: Jupiter, Venus, or Mercury exalted while a benefic is in a Kendra (DIRECTLY EXECUTABLE!)
    cid = "V10A-RAJA-C13"
    clauses.append(
        clause(
            clause_id=cid,
            parent_passage="BPHS-039-RAJA-YOGA",
            chapter=39,
            verse_start=47,
            verse_end=47,
            conditions=all_of(
                f"{cid}-ALL",
                [
                    any_of(
                        f"{cid}-EX",
                        [leaf(f"{cid}-EX-{p}", p, "DIGNITY", "EQ", "EXALTED") for p in ["JU", "VE", "ME"]],
                    ),
                    any_of(
                        f"{cid}-KD",
                        [leaf(f"{cid}-KD-{p}", p, "HOUSE", "IN", KENDRAS) for p in BENEFICS],
                    ),
                ],
            ),
            outcomes=[
                out(f"{cid}-O1", cid, "status", "royal_status", "SUPPORT",
                    "If Jupiter, Venus, or Mercury is exalted while a natural benefic occupies a Kendra, the native may rise to royal or eminent standing.",
                    "यदि गुरु, शुक्र या बुध उच्च राशि में हों और कोई शुभ ग्रह केंद्र में स्थित हो तो जातक उच्च या राजतुल्य पद प्राप्त कर सकता है।"),
            ],
            source_notes="BPHS Ch. 39 v.47 verbatim.",
        )
    )

    # Ch. 39 v.48: All benefics in Kendras and malefics in 3, 6, 11 (DIRECTLY EXECUTABLE!)
    cid = "V10A-RAJA-C14"
    clauses.append(
        clause(
            clause_id=cid,
            parent_passage="BPHS-039-RAJA-YOGA",
            chapter=39,
            verse_start=48,
            verse_end=48,
            conditions=all_of(
                f"{cid}-ALL",
                [
                    _all_in_houses(f"{cid}-BEN", BENEFICS, KENDRAS),
                    _all_in_houses(f"{cid}-MAL", MALEFICS, [3, 6, 11]),
                ],
            ),
            outcomes=[
                out(f"{cid}-O1", cid, "status", "ascend_high_position", "SUPPORT",
                    "With all natural benefics in Kendras and natural malefics in the 3rd, 6th, and 11th houses, strong elevation to authority is indicated regardless of birth station.",
                    "सभी शुभ ग्रह केंद्र में और पाप ग्रह तृतीय, षष्ठ एवं एकादश भाव में हों तो साधारण पृष्ठभूमि से भी उच्च पद की प्राप्ति का संकेत मिलता है।"),
            ],
            source_notes="BPHS Ch. 39 v.48 verbatim.",
            ambiguities=["Classical classification includes Mercury and Moon among benefics here; conditional malefic/waxing-waning nuances may vary by tradition."],
        )
    )

    # Ch. 40 v.13: Exchange between 10th lord and 1st lord
    cid = "V10A-RAJA-C15"
    clauses.append(
        clause(
            clause_id=cid,
            parent_passage="BPHS-040-ROYAL-ASSOC",
            chapter=40,
            verse_start=13,
            verse_end=13,
            subject_house=10,
            conditions=leaf(f"{cid}-EX", "LORD_10", "EXCHANGE", "EQ", True, ref="LORD_01"),
            outcomes=[
                out(f"{cid}-O1", cid, "career", "royal_association", "SUPPORT",
                    "Sign exchange between the 10th and 1st lords strongly supports close association with high authority, leadership, and governmental circles.",
                    "दशमेश और लग्नेश का परस्पर राशि परिवर्तन उच्च सत्ता, नेतृत्व और शासन वर्ग से घनिष्ठ संबंध का प्रबल समर्थन करता है।"),
            ],
            source_notes="BPHS Ch. 40 v.13 verbatim. Uses LORD_10/LORD_01 placeholders.",
        )
    )

    # Ch. 40 v.15: Lagna lord conjunct 5th lord in Kendra or Trikona
    cid = "V10A-RAJA-C16"
    clauses.append(
        clause(
            clause_id=cid,
            parent_passage="BPHS-040-ROYAL-ASSOC",
            chapter=40,
            verse_start=15,
            verse_end=15,
            subject_house=1,
            conditions=all_of(
                f"{cid}-ALL",
                [
                    leaf(f"{cid}-CONJ", "LORD_01", "CONJUNCTION", "IN", ["LORD_05"]),
                    leaf(f"{cid}-HT", "LORD_01", "HOUSE", "IN", [1, 4, 5, 7, 9, 10]),
                ],
            ),
            outcomes=[
                out(f"{cid}-O1", cid, "status", "ministerial_authority", "SUPPORT",
                    "The Lagna lord conjunct the 5th lord in a Kendra or Trikona indicates royal, ministerial, or high advisory standing.",
                    "लग्नेश और पंचमेश की केंद्र या त्रिकोण में युति राजतुल्य, मंत्री या उच्च परामर्शदात्री स्थिति का संकेत देती है।"),
            ],
            source_notes="BPHS Ch. 40 v.15 (Lagna-lord limb; alternative Atmakaraka limb requires Jaimini Karaka facts).",
        )
    )

    # Ch. 41 v.28: Vishnu-Lakshmi Raja Yoga (Kendra-Trikona lord relationship)
    cid = "V10A-RAJA-C17"
    clauses.append(
        clause(
            clause_id=cid,
            parent_passage="BPHS-041-DHANA-RAJA",
            chapter=41,
            verse_start=28,
            verse_end=28,
            conditions=any_of(
                f"{cid}-ANY",
                [
                    leaf(f"{cid}-{k}-{t}", k, "CONJUNCTION", "IN", [t])
                    for k in ("LORD_04", "LORD_07", "LORD_10")
                    for t in ("LORD_05", "LORD_09")
                ]
                + [
                    leaf(f"{cid}-EX-{k}-{t}", k, "EXCHANGE", "EQ", True, ref=t)
                    for k in ("LORD_04", "LORD_07", "LORD_10")
                    for t in ("LORD_05", "LORD_09")
                ],
            ),
            outcomes=[
                out(f"{cid}-O1", cid, "status", "kendra_trikona_raja_yoga", "SUPPORT",
                    "A relationship between a Kendra lord (Vishnu Sthana) and a Trikona lord (Lakshmi Sthana) produces a classic Raja Yoga.",
                    "केंद्रेश (विष्णु स्थान) और त्रिकोणेश (लक्ष्मी स्थान) के बीच संबंध होने से प्रसिद्ध राजयोग का निर्माण होता है।"),
            ],
            source_notes="BPHS Ch. 41 v.28. Covers conjunction and sign exchange; Santhanam notes additional mutual aspect and Navamsha exchange relationships.",
            ambiguities=["Includes conjunction and sign exchange; mutual aspect relationship should be added once dynamic LORD_XX aspect checks exist."],
        )
    )

    return {
        "meta": {
            "domain_group": "YOGAS",
            "module": "raja_yogas",
            "source": {
                **SOURCE_BASE,
                "chapter": 39,
                "verse_start": 6,
                "verse_end": 48,
            },
        },
        "clauses": clauses,
    }


# ---------------------------------------------------------------------------
# 2. DHANA YOGAS (BPHS Ch. 41 v.2-17, Ch. 36 v.25-28)
# ---------------------------------------------------------------------------
def build_dhana_yogas() -> dict[str, Any]:
    clauses: list[dict[str, Any]] = []

    # Ch. 41 v.2-8: 5th/11th Great Affluence Yogas (all 7 DIRECTLY EXECUTABLE!)
    affluence_specs = [
        ("C01", 2, "VE", [2, 7], ["MA"], "Venus in its own sign (Taurus/Libra) in the 5th house with Mars in the 11th house", "पंचम भाव में स्वराशि (वृष/तुला) का शुक्र और एकादश भाव में मंगल"),
        ("C02", 3, "ME", [3, 6], ["MO", "MA", "JU"], "Mercury in its own sign (Gemini/Virgo) in the 5th house with Moon, Mars, and Jupiter in the 11th house", "पंचम भाव में स्वराशि (मिथुन/कन्या) का बुध तथा एकादश भाव में चंद्र, मंगल और गुरु"),
        ("C03", 4, "SU", [5], ["SA", "MO", "JU"], "Sun in Leo in the 5th house with Saturn, Moon, and Jupiter in the 11th house", "पंचम भाव में सिंह राशि का सूर्य तथा एकादश भाव में शनि, चंद्र और गुरु"),
        ("C04", 5, "SA", [10, 11], ["SU", "MO"], "Saturn in its own sign (Capricorn/Aquarius) in the 5th house with Sun and Moon in the 11th house", "पंचम भाव में स्वराशि (मकर/कुंभ) का शनि तथा एकादश भाव में सूर्य और चंद्र"),
        ("C05", 6, "JU", [9, 12], ["ME"], "Jupiter in its own sign (Sagittarius/Pisces) in the 5th house with Mercury in the 11th house", "पंचम भाव में स्वराशि (धनु/मीन) का गुरु और एकादश भाव में बुध"),
        ("C06", 7, "MA", [1, 8], ["VE"], "Mars in its own sign (Aries/Scorpio) in the 5th house with Venus in the 11th house", "पंचम भाव में स्वराशि (मेष/वृश्चिक) का मंगल और एकादश भाव में शुक्र"),
        ("C07", 8, "MO", [4], ["SA"], "Moon in Cancer in the 5th house with Saturn in the 11th house", "पंचम भाव में कर्क राशि का चंद्र और एकादश भाव में शनि"),
    ]
    for suffix, verse, p5, signs5, p11_list, en_desc, hi_desc in affluence_specs:
        cid = f"V10A-DHANA-{suffix}"
        clauses.append(
            clause(
                clause_id=cid,
                parent_passage="BPHS-041-DHANA-AFFLUENCE",
                chapter=41,
                verse_start=verse,
                verse_end=verse,
                subject_house=5,
                subject_planet=p5,
                conditions=all_of(
                    f"{cid}-ALL",
                    [
                        leaf(f"{cid}-{p5}-H", p5, "HOUSE", "EQ", 5),
                        leaf(f"{cid}-{p5}-S", p5, "SIGN", "IN", signs5),
                        *[leaf(f"{cid}-{p11}-H", p11, "HOUSE", "EQ", 11) for p11 in p11_list],
                    ],
                ),
                outcomes=[
                    out(f"{cid}-O1", cid, "wealth", "great_affluence", "SUPPORT",
                        f"Dhana Yoga for great affluence: {en_desc} indicates substantial riches and financial abundance.",
                        f"महाधन योग: {hi_desc} प्रचुर धन और आर्थिक समृद्धि का संकेत देता है।"),
                ],
                source_notes=f"BPHS Ch. 41 v.{verse} verbatim. Subject to planetary strength and disposition per Ch. 41 v.17.",
            )
        )

    # Ch. 41 v.9-15: Lagna own-sign Wealth Yogas (all 7 DIRECTLY EXECUTABLE!)
    lagna_wealth_specs = [
        ("C08", 9, "SU", [5], ["MA", "JU"], "Sun in Leo Lagna conjunct Mars and Jupiter", "लग्न में सिंह राशि का सूर्य, मंगल और गुरु के साथ युत"),
        ("C09", 10, "MO", [4], ["ME", "JU"], "Moon in Cancer Lagna conjunct Mercury and Jupiter", "लग्न में कर्क राशि का चंद्र, बुध और गुरु के साथ युत"),
        ("C10", 11, "MA", [1, 8], ["ME", "VE", "SA"], "Mars in own-sign Lagna (Aries/Scorpio) conjunct Mercury, Venus, and Saturn", "लग्न में स्वराशि का मंगल, बुध, शुक्र और शनि के साथ युत"),
        ("C11", 12, "ME", [3, 6], ["SA", "JU"], "Mercury in own-sign Lagna (Gemini/Virgo) conjunct Saturn and Jupiter", "लग्न में स्वराशि का बुध, शनि और गुरु के साथ युत"),
        ("C12", 13, "JU", [9, 12], ["ME", "MA"], "Jupiter in own-sign Lagna (Sagittarius/Pisces) conjunct Mercury and Mars", "लग्न में स्वराशि का गुरु, बुध और मंगल के साथ युत"),
        ("C13", 14, "VE", [2, 7], ["SA", "ME"], "Venus in own-sign Lagna (Taurus/Libra) conjunct Saturn and Mercury", "लग्न में स्वराशि का शुक्र, शनि और बुध के साथ युत"),
        ("C14", 15, "SA", [10, 11], ["MA", "JU"], "Saturn in own-sign Lagna (Capricorn/Aquarius) conjunct Mars and Jupiter", "लग्न में स्वराशि का शनि, मंगल और गुरु के साथ युत"),
    ]
    for suffix, verse, p1, signs1, friends, en_desc, hi_desc in lagna_wealth_specs:
        cid = f"V10A-DHANA-{suffix}"
        clauses.append(
            clause(
                clause_id=cid,
                parent_passage="BPHS-041-DHANA-LAGNA",
                chapter=41,
                verse_start=verse,
                verse_end=verse,
                subject_house=1,
                subject_planet=p1,
                conditions=all_of(
                    f"{cid}-ALL",
                    [
                        leaf(f"{cid}-{p1}-H", p1, "HOUSE", "EQ", 1),
                        leaf(f"{cid}-{p1}-S", p1, "SIGN", "IN", signs1),
                        *[leaf(f"{cid}-{f}-C", p1, "CONJUNCTION", "IN", [f]) for f in friends],
                    ],
                ),
                outcomes=[
                    out(f"{cid}-O1", cid, "wealth", "wealth_prosperity", "SUPPORT",
                        f"Dhana Yoga: {en_desc} strongly supports material wealth and prosperity.",
                        f"धन योग: {hi_desc} भौतिक धन और समृद्धि का प्रबल समर्थन करता है।"),
                ],
                source_notes=f"BPHS Ch. 41 v.{verse} (conjunction limb). Subject to Ch. 41 v.17 strength caveat.",
                ambiguities=[f"Verse states 'conjunct with, or receiving a Aspect from' {', '.join(friends)}; aspect-only limb can be added when per-planet aspect attribute is exposed."],
            )
        )

    # Ch. 41 v.16: 9th lord and 5th lord bestow wealth
    cid = "V10A-DHANA-C15"
    clauses.append(
        clause(
            clause_id=cid,
            parent_passage="BPHS-041-DHANA-LORDS",
            chapter=41,
            verse_start=16,
            verse_end=16,
            subject_house=9,
            conditions=any_of(
                f"{cid}-ANY",
                [
                    leaf(f"{cid}-L9", "LORD_09", "STRENGTH", "EQ", "STRONG"),
                    leaf(f"{cid}-L5", "LORD_05", "STRENGTH", "EQ", "STRONG"),
                ],
            ),
            outcomes=[
                out(f"{cid}-O1", cid, "wealth", "trikona_wealth_potential", "SUPPORT",
                    "The 9th and 5th lords (and planets conjunct them) are classically capable of bestowing wealth during their Dasha periods.",
                    "नवमेश और पंचमेश (तथा उनसे युत ग्रह) अपनी दशा में धन प्रदान करने में समर्थ माने जाते हैं।"),
            ],
            source_notes="BPHS Ch. 41 v.16-17. Strength qualifier incorporated from v.17.",
        )
    )

    # Ch. 36 v.25-26: Khadga Yoga (2nd & 9th lord exchange + Lagna lord in Kendra/Trikona)
    cid = "V10A-DHANA-C16"
    clauses.append(
        clause(
            clause_id=cid,
            parent_passage="BPHS-036-KHADGA-YOGA",
            chapter=36,
            verse_start=25,
            verse_end=26,
            subject_house=2,
            conditions=all_of(
                f"{cid}-ALL",
                [
                    leaf(f"{cid}-EX", "LORD_02", "EXCHANGE", "EQ", True, ref="LORD_09"),
                    leaf(f"{cid}-L1", "LORD_01", "HOUSE", "IN", [1, 4, 5, 7, 9, 10]),
                ],
            ),
            outcomes=[
                out(f"{cid}-O1", cid, "wealth", "wealth_fortune", "SUPPORT",
                    "Khadga Yoga: exchange between the 2nd and 9th lords with Lagna lord in a Kendra or Trikona brings wealth, fortune, and happiness.",
                    "खड्ग योग: द्वितीयेश और नवमेश का राशि परिवर्तन तथा लग्नेश की केंद्र या त्रिकोण स्थिति धन, भाग्य और सुख का संकेत देती है।"),
                out(f"{cid}-O2", cid, "education", "learning_intelligence", "SUPPORT",
                    "Supports learning in traditional sciences, intelligence, courage, and gratitude.",
                    "शास्त्र ज्ञान, बुद्धि, पराक्रम और कृतज्ञता का समर्थन करता है।"),
            ],
            source_notes="BPHS Ch. 36 v.25-26 verbatim.",
        )
    )

    # Ch. 36 v.27-28: Lakshmi Yoga
    cid = "V10A-DHANA-C17"
    clauses.append(
        clause(
            clause_id=cid,
            parent_passage="BPHS-036-LAKSHMI-YOGA",
            chapter=36,
            verse_start=27,
            verse_end=28,
            subject_house=9,
            conditions=all_of(
                f"{cid}-ALL",
                [
                    leaf(f"{cid}-L9-H", "LORD_09", "HOUSE", "IN", KENDRAS),
                    leaf(f"{cid}-L9-D", "LORD_09", "DIGNITY", "IN", ["OWN", "EXALTED", "MOOLATRIKONA"]),
                    leaf(f"{cid}-L1-S", "LORD_01", "STRENGTH", "EQ", "STRONG"),
                ],
            ),
            outcomes=[
                out(f"{cid}-O1", cid, "wealth", "abundant_wealth", "SUPPORT",
                    "Lakshmi Yoga: strong Lagna lord with the 9th lord in a Kendra in own, Moolatrikona, or exaltation sign signifies abundant wealth and high stature.",
                    "लक्ष्मी योग: बलवान लग्नेश तथा केंद्र में स्वराशि, मूलत्रिकोण या उच्च का नवमेश प्रचुर धन और उच्च प्रतिष्ठा का संकेत देता है।"),
                out(f"{cid}-O2", cid, "status", "virtue_fame", "SUPPORT",
                    "Associated with charm, virtue, fame, and moral merit.",
                    "आकर्षण, सद्गुण, यश और नैतिक योग्यता से जुड़ा है।"),
            ],
            source_notes="BPHS Ch. 36 v.27-28 verbatim.",
        )
    )

    return {
        "meta": {
            "domain_group": "YOGAS",
            "module": "dhana_yogas",
            "source": {
                **SOURCE_BASE,
                "chapter": 41,
                "verse_start": 2,
                "verse_end": 17,
            },
        },
        "clauses": clauses,
    }


# ---------------------------------------------------------------------------
# 3. NABHASA YOGAS (BPHS Ch. 35 v.1-50 — all 32 Yogas)
# ---------------------------------------------------------------------------
def build_nabhasa_yogas() -> dict[str, Any]:
    clauses: list[dict[str, Any]] = []

    def add_nabhasa(
        num: int,
        name: str,
        v_def: int,
        v_eff: int,
        group: str,
        conditions: dict[str, Any] | None,
        outcomes: list[tuple[str, str, str, str, str]],
        note: str = "",
        ambiguities: list[str] | None = None,
    ) -> None:
        cid = f"V10A-NABHASA-C{num:02d}"
        clauses.append(
            clause(
                clause_id=cid,
                parent_passage=f"BPHS-035-NABHASA-{group}",
                chapter=35,
                verse_start=v_def,
                verse_end=v_eff,
                conditions=conditions,
                outcomes=[
                    out(f"{cid}-O{i + 1}", cid, dom, evt, direc, en, hi)
                    for i, (dom, evt, direc, en, hi) in enumerate(outcomes)
                ],
                source_notes=(note + " " if note else "") + "BPHS Ch. 35 v.50: Nabhasha Yoga results operate throughout all Dasha periods.",
                ambiguities=ambiguities,
            )
        )

    # 3 Ashraya Yogas (v.7, 18-20)
    add_nabhasa(1, "Rajju", 7, 18, "ASHRAYA", _all_in_signs("N01", SEVEN, MOVABLE), [
        ("personality", "fond_of_travel", "SUPPORT", "Rajju Yoga: all seven planets in movable signs indicate fondness for wandering, charm, and earning in distant lands.", "रज्जु योग: सभी सातों ग्रह चर राशियों में होने से भ्रमण प्रियता, आकर्षण और विदेश/दूर स्थान से उपार्जन का संकेत मिलता है।"),
        ("temperament", "restless_mischievous", "CAUTION", "Traditionally cautions against restlessness or a sharp, mischievous streak.", "परंपरागत रूप से अस्थिरता या चंचल/कठोर प्रवृत्ति के प्रति सावधानी का संकेत देता है।"),
    ])
    add_nabhasa(2, "Musala", 7, 19, "ASHRAYA", _all_in_signs("N02", SEVEN, FIXED), [
        ("status", "honour_wisdom_wealth", "SUPPORT", "Musala Yoga: all seven planets in fixed signs indicate honour, wisdom, wealth, fame, and a firm disposition.", "मुसल योग: सभी सातों ग्रह स्थिर राशियों में होने से सम्मान, ज्ञान, धन, यश और स्थिर स्वभाव का संकेत मिलता है।"),
    ])
    add_nabhasa(3, "Nala", 7, 20, "ASHRAYA", _all_in_signs("N03", SEVEN, DUAL), [
        ("wealth", "skill_accumulation", "SUPPORT", "Nala Yoga: all seven planets in dual signs indicate skillfulness, charm, helpfulness to relatives, and interest in accumulating money.", "नल योग: सभी सातों ग्रह द्विस्वभाव राशियों में होने से कौशल, आकर्षण, संबंधियों की सहायता और धन संचय में रुचि का संकेत मिलता है।"),
    ])

    # 2 Dala Yogas (v.8, 21-22)
    add_nabhasa(4, "Mala", 8, 21, "DALA", _all_in_houses("N04", ["JU", "VE", "ME"], KENDRAS), [
        ("comforts", "happiness_conveyances", "SUPPORT", "Mala Yoga: benefics occupying three Kendras indicate lasting happiness, comforts, conveyances, and splendour.", "माला योग: शुभ ग्रहों का तीन केंद्र भावों में स्थित होना सुख, वाहन, वस्त्र और वैभव का संकेत देता है।"),
    ], note="BPHS Ch. 35 v.8 specifies 3 Kendras occupied by benefics (JU, VE, ME; distinct-kendra check approximated via KENDRAS).", ambiguities=["Exact check requires counting exactly 3 distinct Kendras occupied by benefics."])
    add_nabhasa(5, "Sarpa", 8, 22, "DALA", _all_in_houses("N05", MALEFICS, KENDRAS), [
        ("general", "struggles_hardship", "CAUTION", "Sarpa (Bhujanga) Yoga: malefics occupying three Kendras traditionally caution of hardship, strained resources, and harshness.", "सर्प (भुजंग) योग: पाप ग्रहों का तीन केंद्र भावों में स्थित होना परंपरागत रूप से कठिनाई और संसाधन संकट के प्रति सावधानी दर्शाता है।"),
    ], ambiguities=["Exact check requires counting exactly 3 distinct Kendras occupied by malefics; phrased as traditional caution."])

    # 20 Akriti Yogas (v.9-15, 23-42)
    add_nabhasa(6, "Gada", 9, 23, "AKRITI", any_of("N06-ANY", [
        _all_in_houses("N06-A", SEVEN, [1, 4]),
        _all_in_houses("N06-B", SEVEN, [4, 7]),
        _all_in_houses("N06-C", SEVEN, [7, 10]),
        _all_in_houses("N06-D", SEVEN, [10, 1]),
    ]), [
        ("wealth", "wealth_learning_effort", "SUPPORT", "Gada Yoga: all seven planets in two successive Kendras indicate persistent effort to earn wealth, skill in arts/scriptures, and prosperity.", "गदा योग: सभी सातों ग्रह दो क्रमिक केंद्र भावों में होने से धनार्जन का सतत प्रयास, शास्त्र/संगीत कौशल और समृद्धि का संकेत मिलता है।"),
    ])
    add_nabhasa(7, "Sakata", 9, 24, "AKRITI", _all_in_houses("N07", SEVEN, [1, 7]), [
        ("general", "instability_struggles", "CAUTION", "Sakata Yoga: all seven planets confined to the 1st and 7th houses traditionally caution of struggles, modest means, and strained support.", "शकट योग: सभी सातों ग्रह लग्न और सप्तम भाव में होने से परंपरागत रूप से संघर्ष, सीमित साधन और सहयोग में कमी के प्रति सावधानी का संकेत मिलता है।"),
    ])
    add_nabhasa(8, "Vihaga", 9, 25, "AKRITI", _all_in_houses("N08", SEVEN, [4, 10]), [
        ("personality", "wandering_messenger", "CAUTION", "Vihaga Yoga: all seven planets confined to the 4th and 10th houses indicate restlessness, frequent travel, and a tendency toward disputes.", "विहग योग: सभी सातों ग्रह चतुर्थ और दशम भाव में होने से भ्रमणशीलता, दूत-वृत्ति और विवाद की प्रवृत्ति के प्रति सावधानी दर्शाता है।"),
    ])
    add_nabhasa(9, "Shringataka", 9, 26, "AKRITI", _all_in_houses("N09", SEVEN, [1, 5, 9]), [
        ("status", "wealth_honour_happiness", "SUPPORT", "Shringataka Yoga: all seven planets in the Trikonas (1, 5, 9) indicate happiness, wealth, and royal favour.", "श्रृंगाटक योग: सभी सातों ग्रह त्रिकोण (1, 5, 9) में होने से सुख, धन और राज-कृपा का संकेत मिलता है।"),
        ("temperament", "quarrelsome_tendency", "CAUTION", "Traditionally notes a combative or quarrelsome streak.", "परंपरागत रूप से कलह या संघर्षप्रिय स्वभाव के प्रति सावधानी दर्शाता है।"),
    ])
    add_nabhasa(10, "Hala", 9, 27, "AKRITI", any_of("N10-ANY", [
        _all_in_houses("N10-A", SEVEN, [2, 6, 10]),
        _all_in_houses("N10-B", SEVEN, [3, 7, 11]),
        _all_in_houses("N10-C", SEVEN, [4, 8, 12]),
    ]), [
        ("general", "material_hardship", "CAUTION", "Hala Yoga: all seven planets in a non-Lagna triplicity (2-6-10, 3-7-11, or 4-8-12) traditionally caution of heavy labour, agitation, and modest means.", "हल योग: सभी सातों ग्रह 2-6-10, 3-7-11 या 4-8-12 भावों में होने से परंपरागत रूप से परिश्रम, चिंता और सीमित साधनों के प्रति सावधानी दर्शाता है।"),
    ])
    add_nabhasa(11, "Vajra", 9, 28, "AKRITI", any_of("N11-ANY", [
        all_of("N11-A", [_all_in_houses("N11-AB", BENEFICS, [1, 7]), _all_in_houses("N11-AM", MALEFICS, [4, 10])]),
    ]), [
        ("status", "valour_early_late_happiness", "SUPPORT", "Vajra Yoga: benefics in 1/7 and malefics in 4/10 indicate valour, charm, and happiness in the beginning and end of life.", "वज्र योग: शुभ ग्रह 1/7 और पाप ग्रह 4/10 में होने से पराक्रम, आकर्षण तथा जीवन के आरंभ एवं अंत में सुख का संकेत मिलता है।"),
    ], ambiguities=["BPHS Ch. 35 v.10-11 phrasing allows 'benefics in 1/7 OR malefics in 4/10'; strict classical reading requires both simultaneously."])
    add_nabhasa(12, "Yava", 9, 29, "AKRITI", all_of("N12-ALL", [
        _all_in_houses("N12-B", BENEFICS, [4, 10]),
        _all_in_houses("N12-M", MALEFICS, [1, 7]),
    ]), [
        ("fortune", "midlife_happiness_dharma", "SUPPORT", "Yava Yoga: benefics in 4/10 and malefics in 1/7 indicate religious observance, charity, firmness, and happiness/wealth in mid-life.", "यव योग: शुभ ग्रह 4/10 और पाप ग्रह 1/7 में होने से धार्मिक आचरण, दानशीलता, दृढ़ता और मध्यावस्था में सुख-धन का संकेत मिलता है।"),
    ])
    add_nabhasa(13, "Kamala", 12, 30, "AKRITI", _all_in_houses("N13", SEVEN, KENDRAS), [
        ("status", "wealth_virtue_fame", "SUPPORT", "Kamala Yoga: all seven planets in the four Kendras indicate great wealth, virtue, fame, purity, and high leadership.", "कमल योग: सभी सातों ग्रह चार केंद्र भावों में होने से प्रचुर धन, सद्गुण, यश, पवित्रता और उच्च नेतृत्व का संकेत मिलता है।"),
    ])
    add_nabhasa(14, "Vapi", 12, 31, "AKRITI", any_of("N14-ANY", [
        _all_in_houses("N14-A", SEVEN, APOKLIMAS),
        _all_in_houses("N14-B", SEVEN, PANAPHARAS),
    ]), [
        ("wealth", "lasting_wealth", "SUPPORT", "Vapi Yoga: all seven planets in Apoklimas (3,6,9,12) or Panapharas (2,5,8,11) indicate capacity to accumulate lasting wealth, happiness, and stature.", "वापी योग: सभी सातों ग्रह अपोक्लिम (3,6,9,12) या पणफर (2,5,8,11) में होने से स्थायी धन संचय, सुख और प्रतिष्ठा का संकेत मिलता है।"),
    ])
    add_nabhasa(15, "Yupa", 13, 32, "AKRITI", _all_in_houses("N15", SEVEN, [1, 2, 3, 4]), [
        ("spirituality", "spiritual_knowledge_strength", "SUPPORT", "Yupa Yoga: all seven planets in houses 1–4 indicate spiritual knowledge, religious observance, strength, and distinction.", "यूप योग: सभी सातों ग्रह 1 से 4 भावों में होने से आध्यात्मिक ज्ञान, धार्मिक निष्ठा, बल और विशिष्टता का संकेत मिलता है।"),
    ])
    add_nabhasa(16, "Shara", 13, 33, "AKRITI", _all_in_houses("N16", SEVEN, [4, 5, 6, 7]), [
        ("general", "harsh_vocations_caution", "CAUTION", "Shara Yoga: all seven planets in houses 4–7 traditionally caution of harsh temperaments or austere, demanding lines of work.", "शर योग: सभी सातों ग्रह 4 से 7 भावों में होने से परंपरागत रूप से कठोर कार्यक्षेत्र या संघर्षपूर्ण प्रवृत्ति के प्रति सावधानी दर्शाता है।"),
    ])
    add_nabhasa(17, "Shakti", 13, 34, "AKRITI", _all_in_houses("N17", SEVEN, [7, 8, 9, 10]), [
        ("general", "financial_struggle_caution", "CAUTION", "Shakti Yoga: all seven planets in houses 7–10 traditionally caution of financial setbacks alongside firmness and martial skill.", "शक्ति योग: सभी सातों ग्रह 7 से 10 भावों में होने से परंपरागत रूप से आर्थिक उतार-चढ़ाव के साथ दृढ़ता और रणकौशल दर्शाता है।"),
    ])
    add_nabhasa(18, "Danda", 13, 35, "AKRITI", _all_in_houses("N18", SEVEN, [10, 11, 12, 1]), [
        ("general", "isolation_hardship_caution", "CAUTION", "Danda Yoga: all seven planets in houses 10–1 traditionally caution of separation from close kin and modest circumstances.", "दंड योग: सभी सातों ग्रह 10 से 1 भावों में होने से परंपरागत रूप से परिजनों से दूरी और कठिन परिस्थितियों के प्रति सावधानी दर्शाता है।"),
    ])
    add_nabhasa(19, "Nauka", 14, 36, "AKRITI", _all_in_houses("N19", SEVEN, [1, 2, 3, 4, 5, 6, 7]), [
        ("wealth", "water_livelihood_fame", "SUPPORT", "Nauka Yoga: all seven planets in houses 1–7 indicate wealth, fame, and livelihood connected with water or travel.", "नौका योग: सभी सातों ग्रह 1 से 7 भावों में होने से धन, यश और जल/यात्रा से जुड़ी आजीविका का संकेत मिलता है।"),
    ])
    add_nabhasa(20, "Koota", 14, 37, "AKRITI", _all_in_houses("N20", SEVEN, [4, 5, 6, 7, 8, 9, 10]), [
        ("general", "craftiness_hardship_caution", "CAUTION", "Koota Yoga: all seven planets in houses 4–10 traditionally caution of guardedness, hardship, and living in remote or fortified places.", "कूट योग: सभी सातों ग्रह 4 से 10 भावों में होने से परंपरागत रूप से कठोर जीवनशैली और सावधानी की आवश्यकता दर्शाता है।"),
    ])
    add_nabhasa(21, "Chatra", 14, 38, "AKRITI", _all_in_houses("N21", SEVEN, [7, 8, 9, 10, 11, 12, 1]), [
        ("status", "kindness_intelligence_favour", "SUPPORT", "Chatra Yoga: all seven planets in houses 7–1 indicate kindness, intelligence, favour from authorities, and happiness in early and late life.", "छत्र योग: सभी सातों ग्रह 7 से 1 भावों में होने से दयालुता, बुद्धि, उच्च अधिकारियों की कृपा तथा जीवन के आरंभ एवं अंत में सुख का संकेत मिलता है।"),
    ])
    add_nabhasa(22, "Chapa", 14, 39, "AKRITI", _all_in_houses("N22", SEVEN, [10, 11, 12, 1, 2, 3, 4]), [
        ("general", "wandering_mixed_fortune", "CAUTION", "Chapa Yoga: all seven planets in houses 10–4 traditionally indicate wandering, secrecy, and mixed luck with happiness centered in mid-life.", "चाप योग: सभी सातों ग्रह 10 से 4 भावों में होने से भ्रमणशीलता, गोपनीयता और मध्यावस्था में सुख के साथ मिश्रित भाग्य का संकेत मिलता है।"),
    ])
    add_nabhasa(23, "Ardha Chandra", 14, 40, "AKRITI", any_of("N23-ANY", [
        _all_in_houses(f"N23-{s}", SEVEN, [((s + i - 1) % 12) + 1 for i in range(7)])
        for s in (2, 3, 5, 6, 8, 9, 11, 12)
    ]), [
        ("status", "leadership_strength_gems", "SUPPORT", "Ardha Chandra Yoga: all seven planets in 7 continuous houses starting from a non-Kendra indicate leadership, strength, royal favour, and ornaments.", "अर्धचंद्र योग: अकेंद्र भाव से प्रारंभ लगातार 7 भावों में सभी ग्रह होने से नेतृत्व, बल, राज-कृपा और समृद्धि का संकेत मिलता है।"),
    ], note="BPHS Ch. 35 v.14 notes quotation from Saravali.")
    add_nabhasa(24, "Chakra", 15, 41, "AKRITI", _all_in_houses("N24", SEVEN, [1, 3, 5, 7, 9, 11]), [
        ("status", "imperial_authority", "SUPPORT", "Chakra Yoga: all seven planets in the six odd houses (1,3,5,7,9,11) signify commanding authority and supreme status.", "चक्र योग: सभी सातों ग्रह विषम भावों (1,3,5,7,9,11) में होने से सर्वोच्च अधिकार और प्रतिष्ठा का संकेत मिलता है।"),
    ])
    add_nabhasa(25, "Samudra", 15, 42, "AKRITI", _all_in_houses("N25", SEVEN, [2, 4, 6, 8, 10, 12]), [
        ("wealth", "abundant_wealth_pleasures", "SUPPORT", "Samudra Yoga: all seven planets in the six even houses (2,4,6,8,10,12) indicate abundant, stable wealth, gems, and popularity.", "समुद्र योग: सभी सातों ग्रह सम भावों (2,4,6,8,10,12) में होने से स्थायी प्रचुर धन, रत्न और लोकप्रियता का संकेत मिलता है।"),
    ])

    # 7 Sankhya Yogas (v.16-17, 43-49) — distinct sign count aggregation not yet a leaf operator
    sankhya_specs = [
        (26, "Veena (Vallaki)", 7, 43, "comforts", "arts_leadership", "SUPPORT", "Veena Yoga: all seven planets occupying exactly 7 distinct signs indicate fondness for music, dance, skill, wealth, and leadership.", "वीणा (वल्लकी) योग: सभी सातों ग्रह 7 भिन्न राशियों में होने से संगीत, नृत्य, कौशल, धन और नेतृत्व का संकेत मिलता है।"),
        (27, "Daamini", 6, 44, "wealth", "righteous_wealth", "SUPPORT", "Daamini Yoga: all seven planets occupying exactly 6 distinct signs indicate helpfulness, righteously earned affluence, fame, and courage.", "दामिनी योग: सभी सातों ग्रह 6 भिन्न राशियों में होने से परोपकार, धर्मानुकूल धन, यश और साहस का संकेत मिलता है।"),
        (28, "Paasha", 5, 45, "general", "restraint_skill_caution", "CAUTION", "Paasha Yoga: all seven planets occupying exactly 5 distinct signs indicate skill and many helpers alongside a traditional caution regarding restraint or confinement.", "पाश योग: सभी सातों ग्रह 5 भिन्न राशियों में होने से कार्यकौशल के साथ परंपरागत रूप से बंधन या संकोच के प्रति सावधानी दर्शाता है।"),
        (29, "Kedara", 4, 46, "wealth", "agriculture_utility", "SUPPORT", "Kedara Yoga: all seven planets occupying exactly 4 distinct signs indicate usefulness to many, agriculture/land ties, truthfulness, and wealth.", "केदार योग: सभी सातों ग्रह 4 भिन्न राशियों में होने से जनोपयोगिता, कृषि/भूमि संबंध, सत्यता और धन का संकेत मिलता है।"),
        (30, "Soola", 3, 47, "temperament", "sharpness_caution", "CAUTION", "Soola Yoga: all seven planets occupying exactly 3 distinct signs indicate valour alongside a traditional caution regarding sharpness, tension, and financial strain.", "शूल योग: सभी सातों ग्रह 3 भिन्न राशियों में होने से पराक्रम के साथ तीक्ष्णता, तनाव और आर्थिक संघर्ष के प्रति सावधानी दर्शाता है।"),
        (31, "Yuga", 2, 48, "general", "nonconformity_caution", "CAUTION", "Yuga Yoga: all seven planets occupying exactly 2 distinct signs traditionally caution of unconventional outlook and strained material or family support.", "युग योग: सभी सातों ग्रह 2 भिन्न राशियों में होने से परंपरागत रूप से असंगत दृष्टिकोण और संसाधन/परिवार सहयोग में कमी के प्रति सावधानी दर्शाता है।"),
        (32, "Gola", 1, 49, "general", "concentration_hardship_caution", "CAUTION", "Gola Yoga: all seven planets occupying a single sign indicate strong concentration/force alongside traditional caution of hardship and limited support.", "गोल योग: सभी सातों ग्रह एक ही राशि में होने से बल के साथ परंपरागत रूप से संघर्ष और सीमित सहयोग के प्रति सावधानी दर्शाता है।"),
    ]
    for num, name, cnt, v_eff, dom, evt, direc, en, hi in sankhya_specs:
        add_nabhasa(
            num, name, 16, v_eff, "SANKHYA", None,
            [(dom, evt, direc, en, hi)],
            note=f"BPHS Ch. 35 v.16-17, {v_eff}. Requires exactly {cnt} distinct signs occupied by the 7 classical planets, and no other Nabhasha Yoga may apply.",
            ambiguities=["Distinct-sign-count aggregation across 7 planets is not yet a single evaluator leaf operator; conditions left null pending DISTINCT_SIGN_COUNT support."],
        )

    return {
        "meta": {
            "domain_group": "YOGAS",
            "module": "nabhasa_yogas",
            "source": {
                **SOURCE_BASE,
                "chapter": 35,
                "verse_start": 1,
                "verse_end": 50,
            },
        },
        "clauses": clauses,
    }


# ---------------------------------------------------------------------------
# 4. OTHER YOGAS (Mahapurusha, Gaja Kesari, Budha Aditya, Adhi, Solar/Lunar, etc.)
# ---------------------------------------------------------------------------
def build_other_yogas() -> dict[str, Any]:
    clauses: list[dict[str, Any]] = []

    # Pancha Mahapurusha Yogas (BPHS Ch. 75 v.1-22 — all 5 DIRECTLY EXECUTABLE!)
    maha_specs = [
        ("C01", "Ruchaka", "MA", [1, 8, 10], 3, 7, "leadership_valour",
         "Ruchaka Yoga (Pancha Mahapurusha): Mars in its own or exaltation sign in a Kendra indicates enthusiasm, lustre, valour, victory over rivals, and command.",
         "रुचक योग (पंच महापुरुष): केंद्र में स्वराशि या उच्च का मंगल उत्साह, तेज, पराक्रम, शत्रु-विजय और नेतृत्व का संकेत देता है।"),
        ("C02", "Bhadra", "ME", [3, 6], 8, 12, "intellect_learning",
         "Bhadra Yoga (Pancha Mahapurusha): Mercury in its own or exaltation sign in a Kendra indicates deep learning, sattvic poise, independence, comforts, and family leadership.",
         "भद्र योग (पंच महापुरुष): केंद्र में स्वराशि या उच्च का बुध गहन विद्या, सात्विकता, स्वतंत्रता, सुख-सुविधा और परिवार-नेतृत्व का संकेत देता है।"),
        ("C03", "Hamsa", "JU", [9, 12, 4], 13, 16, "wisdom_status",
         "Hamsa Yoga (Pancha Mahapurusha): Jupiter in its own or exaltation sign in a Kendra indicates sharp intelligence, refined bearing, enjoyment of life, and high standing.",
         "हंस योग (पंच महापुरुष): केंद्र में स्वराशि या उच्च का गुरु तीक्ष्ण बुद्धि, सौम्य व्यक्तित्व, जीवन सुख और उच्च प्रतिष्ठा का संकेत देता है।"),
        ("C04", "Malavya", "VE", [2, 7, 12], 17, 19, "comforts_grace",
         "Malavya Yoga (Pancha Mahapurusha): Venus in its own or exaltation sign in a Kendra indicates grace, lustre, refined tastes, comforts, and leadership.",
         "मालव्य योग (पंच महापुरुष): केंद्र में स्वराशि या उच्च का शुक्र सौंदर्य, तेज, कला-रुचि, सुख-सुविधा और नेतृत्व का संकेत देता है।"),
        ("C05", "Sasa", "SA", [10, 11, 7], 20, 22, "authority_strategy",
         "Sasa Yoga (Pancha Mahapurusha): Saturn in its own or exaltation sign in a Kendra indicates valour, strategic insight, wisdom, and wide authority.",
         "शश योग (पंच महापुरुष): केंद्र में स्वराशि या उच्च का शनि पराक्रम, रणनीतिक सूझबूझ, विवेक और व्यापक अधिकार का संकेत देता है।"),
    ]
    for suffix, name, pid, signs, vs, ve, evt, en, hi in maha_specs:
        cid = f"V10A-OTHER-{suffix}"
        clauses.append(
            clause(
                clause_id=cid,
                parent_passage=f"BPHS-075-MAHAPURUSHA-{name.upper()}",
                chapter=75,
                verse_start=vs,
                verse_end=ve,
                subject_planet=pid,
                conditions=all_of(
                    f"{cid}-ALL",
                    [
                        leaf(f"{cid}-H", pid, "HOUSE", "IN", KENDRAS),
                        leaf(f"{cid}-S", pid, "SIGN", "IN", signs),
                    ],
                ),
                outcomes=[
                    out(f"{cid}-O1", cid, "status", evt, "SUPPORT", en, hi),
                ],
                source_notes=f"BPHS Ch. 75 v.1-2, {vs}-{ve}. Traditional lifespan statements omitted per safety guidelines.",
            )
        )

    # Gaja Kesari Yoga (BPHS Ch. 36 v.3-4 — DIRECTLY EXECUTABLE!)
    cid = "V10A-OTHER-C06"
    clauses.append(
        clause(
            clause_id=cid,
            parent_passage="BPHS-036-GAJA-KESARI",
            chapter=36,
            verse_start=3,
            verse_end=4,
            subject_planet="JU",
            reference_frame="FROM_MOON",
            conditions=all_of(
                f"{cid}-ALL",
                [
                    any_of(
                        f"{cid}-KD",
                        [
                            leaf(f"{cid}-KDL", "JU", "HOUSE", "IN", KENDRAS),
                            leaf(f"{cid}-KDM", "JU", "HOUSE_FROM_MOON", "IN", KENDRAS),
                        ],
                    ),
                    leaf(f"{cid}-BEN", "JU", "BENEFIC_INFLUENCE", "EQ", True),
                    leaf(f"{cid}-DIG", "JU", "DIGNITY", "NOT_IN", ["DEBILITATED", "ENEMY"]),
                    leaf(f"{cid}-CMB", "JU", "COMBUST", "EQ", False),
                ],
            ),
            outcomes=[
                out(f"{cid}-O1", cid, "status", "fame_virtues_wealth", "SUPPORT",
                    "Gaja Kesari Yoga: well-placed Jupiter in a Kendra from Lagna or Moon with benefic influence indicates splendour, wealth, intelligence, virtue, and honour from authorities.",
                    "गजकेसरी योग: लग्न या चंद्र से केंद्र में शुभ प्रभावयुक्त, अनीच और अनस्त गुरु तेज, धन, बुद्धि, सद्गुण और राज-सम्मान का संकेत देता है।"),
            ],
            source_notes="BPHS Ch. 36 v.3-4 verbatim (includes debilitation, enemy sign, and combustion exclusions).",
        )
    )

    # Amala Yoga (BPHS Ch. 36 v.5-6 — DIRECTLY EXECUTABLE!)
    cid = "V10A-OTHER-C07"
    clauses.append(
        clause(
            clause_id=cid,
            parent_passage="BPHS-036-AMALA",
            chapter=36,
            verse_start=5,
            verse_end=6,
            subject_house=10,
            conditions=any_of(
                f"{cid}-ANY",
                [
                    all_of(
                        f"{cid}-L",
                        [
                            any_of(f"{cid}-LB", [leaf(f"{cid}-LB-{p}", p, "HOUSE", "EQ", 10) for p in BENEFICS]),
                            *[leaf(f"{cid}-LM-{p}", p, "HOUSE", "NE", 10) for p in MALEFICS],
                        ],
                    ),
                    all_of(
                        f"{cid}-M",
                        [
                            any_of(f"{cid}-MB", [leaf(f"{cid}-MB-{p}", p, "HOUSE_FROM_MOON", "EQ", 10) for p in BENEFICS]),
                            *[leaf(f"{cid}-MM-{p}", p, "HOUSE_FROM_MOON", "NE", 10) for p in MALEFICS],
                        ],
                    ),
                ],
            ),
            outcomes=[
                out(f"{cid}-O1", cid, "status", "lasting_fame_virtue", "SUPPORT",
                    "Amala Yoga: exclusively benefic planets in the 10th from Lagna or Moon indicate enduring fame, honours, charity, piety, and abundant comforts.",
                    "अमल योग: लग्न या चंद्र से दशम भाव में केवल शुभ ग्रह होने से स्थायी यश, सम्मान, दानशीलता, धर्मपरायणता और सुख का संकेत मिलता है।"),
            ],
            source_notes="BPHS Ch. 36 v.5-6 verbatim.",
        )
    )

    # Budha-Aditya Yoga (traditional Solar-Mercury conjunction — source note explicit!)
    cid = "V10A-OTHER-C08"
    clauses.append(
        clause(
            clause_id=cid,
            parent_passage="CLASSICAL-BUDHA-ADITYA",
            chapter=38,
            verse_start=1,
            verse_end=4,
            subject_planet="ME",
            conditions=all_of(
                f"{cid}-ALL",
                [
                    leaf(f"{cid}-C", "SU", "CONJUNCTION", "IN", ["ME"]),
                    leaf(f"{cid}-CMB", "ME", "COMBUST", "EQ", False),
                ],
            ),
            outcomes=[
                out(f"{cid}-O1", cid, "intellect", "sharp_intellect_fame", "SUPPORT",
                    "Budha-Aditya Yoga: Sun conjunct uncombust Mercury indicates sharp intellect, skill, clarity, and recognition.",
                    "बुधादित्य योग: अनस्त बुध और सूर्य की युति तीक्ष्ण बुद्धि, कौशल, स्पष्टता और प्रतिष्ठा का संकेत देती है।"),
            ],
            source_notes="Traditional classical yoga (not separately named as a verse in BPHS Ch. 38 Santhanam PDF; grouped with solar yogas for completeness). Combustion guard added.",
            ambiguities=["Not explicitly named in BPHS Ch. 35-41 Santhanam PDF; retained as widely accepted classical rule with combustion exclusion."],
        )
    )

    # Lagna Adhi Yoga (BPHS Ch. 36 v.37)
    cid = "V10A-OTHER-C09"
    clauses.append(
        clause(
            clause_id=cid,
            parent_passage="BPHS-036-LAGNA-ADHI",
            chapter=36,
            verse_start=37,
            verse_end=37,
            subject_house=7,
            conditions=all_of(
                f"{cid}-ALL",
                [
                    any_of(f"{cid}-H7", [leaf(f"{cid}-H7-{p}", p, "HOUSE", "EQ", 7) for p in BENEFICS]),
                    any_of(f"{cid}-H8", [leaf(f"{cid}-H8-{p}", p, "HOUSE", "EQ", 8) for p in BENEFICS]),
                ],
            ),
            outcomes=[
                out(f"{cid}-O1", cid, "status", "greatness_learning", "SUPPORT",
                    "Lagna Adhi Yoga: benefics in the 7th and 8th houses from Lagna without malefic affliction indicate eminence, scholarly learning, and happiness.",
                    "लग्नाधि योग: लग्न से सप्तम और अष्टम भाव में पाप-प्रभाव रहित शुभ ग्रह महानता, शास्त्र ज्ञान और सुख का संकेत देते हैं।"),
            ],
            source_notes="BPHS Ch. 36 v.37.",
            ambiguities=["Verse requires benefics to be devoid of malefic conjunction or aspect; aspect exclusion should be tightened via per-house malefic check."],
        )
    )

    # Chandra Adhi Yoga (BPHS Ch. 37 v.5 — DIRECTLY EXECUTABLE!)
    cid = "V10A-OTHER-C10"
    clauses.append(
        clause(
            clause_id=cid,
            parent_passage="BPHS-037-CHANDRA-ADHI",
            chapter=37,
            verse_start=5,
            verse_end=5,
            reference_frame="FROM_MOON",
            conditions=all_of(
                f"{cid}-ALL",
                [
                    leaf(f"{cid}-JU", "JU", "HOUSE_FROM_MOON", "IN", [6, 7, 8]),
                    leaf(f"{cid}-VE", "VE", "HOUSE_FROM_MOON", "IN", [6, 7, 8]),
                    leaf(f"{cid}-ME", "ME", "HOUSE_FROM_MOON", "IN", [6, 7, 8]),
                ],
            ),
            outcomes=[
                out(f"{cid}-O1", cid, "status", "king_minister_commander", "SUPPORT",
                    "Adhi Yoga from Moon: Jupiter, Venus, and Mercury in the 6th, 7th, and 8th from the Moon indicate leadership as a king, minister, or commander according to their strength.",
                    "चंद्र से अधियोग: चंद्र से षष्ठ, सप्तम और अष्टम भाव में गुरु, शुक्र और बुध बलानुसार उच्च नेतृत्व (राजा, मंत्री या सेनापति तुल्य) का संकेत देते हैं।"),
            ],
            source_notes="BPHS Ch. 37 v.5 verbatim.",
        )
    )

    # Sunapha Yoga (BPHS Ch. 37 v.7-8 — DIRECTLY EXECUTABLE!)
    cid = "V10A-OTHER-C11"
    clauses.append(
        clause(
            clause_id=cid,
            parent_passage="BPHS-037-SUNAPHA",
            chapter=37,
            verse_start=7,
            verse_end=8,
            reference_frame="FROM_MOON",
            conditions=any_of(
                f"{cid}-ANY",
                [leaf(f"{cid}-{p}", p, "HOUSE_FROM_MOON", "EQ", 2) for p in ["MA", "ME", "JU", "VE", "SA"]],
            ),
            outcomes=[
                out(f"{cid}-O1", cid, "wealth", "self_earned_wealth_fame", "SUPPORT",
                    "Sunapha Yoga: a planet other than the Sun (or nodes) in the 2nd from the Moon indicates intelligence, self-earned wealth, fame, and kingly status.",
                    "सुनफा योग: चंद्र से द्वितीय भाव में सूर्य को छोड़कर कोई ग्रह होने से बुद्धि, स्वार्जित धन, यश और उच्च स्थिति का संकेत मिलता है।"),
            ],
            source_notes="BPHS Ch. 37 v.7-8 verbatim.",
        )
    )

    # Anapha Yoga (BPHS Ch. 37 v.7, 9 — DIRECTLY EXECUTABLE!)
    cid = "V10A-OTHER-C12"
    clauses.append(
        clause(
            clause_id=cid,
            parent_passage="BPHS-037-ANAPHA",
            chapter=37,
            verse_start=7,
            verse_end=9,
            reference_frame="FROM_MOON",
            conditions=any_of(
                f"{cid}-ANY",
                [leaf(f"{cid}-{p}", p, "HOUSE_FROM_MOON", "EQ", 12) for p in ["MA", "ME", "JU", "VE", "SA"]],
            ),
            outcomes=[
                out(f"{cid}-O1", cid, "status", "health_virtue_fame", "SUPPORT",
                    "Anapha Yoga: a planet other than the Sun in the 12th from the Moon indicates good health, virtue, fame, charm, and happiness.",
                    "अनफा योग: चंद्र से द्वादश भाव में सूर्य को छोड़कर कोई ग्रह होने से आरोग्य, सद्गुण, यश, आकर्षण और सुख का संकेत मिलता है।"),
            ],
            source_notes="BPHS Ch. 37 v.7, 9 verbatim.",
        )
    )

    # Duradhara Yoga (BPHS Ch. 37 v.7, 10 — DIRECTLY EXECUTABLE!)
    cid = "V10A-OTHER-C13"
    clauses.append(
        clause(
            clause_id=cid,
            parent_passage="BPHS-037-DURADHARA",
            chapter=37,
            verse_start=7,
            verse_end=10,
            reference_frame="FROM_MOON",
            conditions=all_of(
                f"{cid}-ALL",
                [
                    any_of(f"{cid}-2", [leaf(f"{cid}-2-{p}", p, "HOUSE_FROM_MOON", "EQ", 2) for p in ["MA", "ME", "JU", "VE", "SA"]]),
                    any_of(f"{cid}-12", [leaf(f"{cid}-12-{p}", p, "HOUSE_FROM_MOON", "EQ", 12) for p in ["MA", "ME", "JU", "VE", "SA"]]),
                ],
            ),
            outcomes=[
                out(f"{cid}-O1", cid, "wealth", "wealth_comforts_charity", "SUPPORT",
                    "Duradhara Yoga: planets other than the Sun in both the 2nd and 12th from the Moon indicate wealth, charity, conveyances, and enjoyment of comforts.",
                    "दुरुधरा योग: चंद्र से द्वितीय और द्वादश दोनों भावों में सूर्य को छोड़कर ग्रह होने से धन, दानशीलता, वाहन और सुख-सुविधाओं का संकेत मिलता है।"),
            ],
            source_notes="BPHS Ch. 37 v.7, 10 verbatim.",
        )
    )

    # Vesi Yoga (BPHS Ch. 38 v.1-2, 4 — DIRECTLY EXECUTABLE!)
    cid = "V10A-OTHER-C14"
    clauses.append(
        clause(
            clause_id=cid,
            parent_passage="BPHS-038-VESI",
            chapter=38,
            verse_start=1,
            verse_end=2,
            reference_frame="FROM_SUN",
            conditions=any_of(
                f"{cid}-ANY",
                [leaf(f"{cid}-{p}", p, "RELATIVE_HOUSE", "EQ", 2, ref="SU") for p in ["MA", "ME", "JU", "VE", "SA"]],
            ),
            outcomes=[
                out(f"{cid}-O1", cid, "temperament", "balanced_truthful", "SUPPORT",
                    "Vesi Yoga: a planet other than the Moon in the 2nd from the Sun indicates even-sightedness, truthfulness, and happiness (especially with benefics).",
                    "वेशि योग: सूर्य से द्वितीय भाव में चंद्र को छोड़कर कोई ग्रह होने से समदृष्टि, सत्यवादिता और सुख का संकेत मिलता है (विशेषकर शुभ ग्रहों से)।"),
            ],
            source_notes="BPHS Ch. 38 v.1-2, 4. Note: malefics yield contrary effects per v.4.",
        )
    )

    # Vosi Yoga (BPHS Ch. 38 v.1, 3-4 — DIRECTLY EXECUTABLE!)
    cid = "V10A-OTHER-C15"
    clauses.append(
        clause(
            clause_id=cid,
            parent_passage="BPHS-038-VOSI",
            chapter=38,
            verse_start=1,
            verse_end=3,
            reference_frame="FROM_SUN",
            conditions=any_of(
                f"{cid}-ANY",
                [leaf(f"{cid}-{p}", p, "RELATIVE_HOUSE", "EQ", 12, ref="SU") for p in ["MA", "ME", "JU", "VE", "SA"]],
            ),
            outcomes=[
                out(f"{cid}-O1", cid, "intellect", "skill_charity_fame", "SUPPORT",
                    "Vosi Yoga: a planet other than the Moon in the 12th from the Sun indicates skill, charity, fame, learning, and strength (especially with benefics).",
                    "वाशि योग: सूर्य से द्वादश भाव में चंद्र को छोड़कर कोई ग्रह होने से कौशल, दानशीलता, यश, विद्या और बल का संकेत मिलता है (विशेषकर शुभ ग्रहों से)।"),
            ],
            source_notes="BPHS Ch. 38 v.1, 3-4. Note: malefics yield contrary effects per v.4.",
        )
    )

    # Ubhayachari Yoga (BPHS Ch. 38 v.1, 3-4 — DIRECTLY EXECUTABLE!)
    cid = "V10A-OTHER-C16"
    clauses.append(
        clause(
            clause_id=cid,
            parent_passage="BPHS-038-UBHAYACHARI",
            chapter=38,
            verse_start=1,
            verse_end=4,
            reference_frame="FROM_SUN",
            conditions=all_of(
                f"{cid}-ALL",
                [
                    any_of(f"{cid}-2", [leaf(f"{cid}-2-{p}", p, "RELATIVE_HOUSE", "EQ", 2, ref="SU") for p in ["MA", "ME", "JU", "VE", "SA"]]),
                    any_of(f"{cid}-12", [leaf(f"{cid}-12-{p}", p, "RELATIVE_HOUSE", "EQ", 12, ref="SU") for p in ["MA", "ME", "JU", "VE", "SA"]]),
                ],
            ),
            outcomes=[
                out(f"{cid}-O1", cid, "status", "royal_happiness", "SUPPORT",
                    "Ubhayachari Yoga: planets other than the Moon in both the 2nd and 12th from the Sun indicate happiness and kingly stature (especially with benefics).",
                    "उभयचरी योग: सूर्य से द्वितीय और द्वादश दोनों भावों में चंद्र को छोड़कर ग्रह होने से सुख और राजतुल्य स्थिति का संकेत मिलता है (विशेषकर शुभ ग्रहों से)।"),
            ],
            source_notes="BPHS Ch. 38 v.1, 3-4 verbatim.",
        )
    )

    # Parivartana Yoga (Maha Parivartana: mutual sign exchange between auspicious houses)
    cid = "V10A-OTHER-C17"
    good_lords = ["LORD_01", "LORD_02", "LORD_04", "LORD_05", "LORD_07", "LORD_09", "LORD_10", "LORD_11"]
    pairs = [(good_lords[i], good_lords[j]) for i in range(len(good_lords)) for j in range(i + 1, len(good_lords))]
    clauses.append(
        clause(
            clause_id=cid,
            parent_passage="BPHS-039-041-PARIVARTANA",
            chapter=39,
            verse_start=6,
            verse_end=35,
            conditions=any_of(
                f"{cid}-ANY",
                [leaf(f"{cid}-{a}-{b}", a, "EXCHANGE", "EQ", True, ref=b) for a, b in pairs],
            ),
            outcomes=[
                out(f"{cid}-O1", cid, "general", "maha_parivartana_support", "SUPPORT",
                    "Maha Parivartana Yoga: mutual sign exchange between lords of auspicious houses (1,2,4,5,7,9,10,11) strengthens both houses and supports prosperity and status.",
                    "महा परिवर्तन योग: शुभ भावों (1,2,4,5,7,9,10,11) के स्वामियों का परस्पर राशि परिवर्तन दोनों भावों को बल देता है और समृद्धि व प्रतिष्ठा का समर्थन करता है।"),
            ],
            source_notes="Synthesizes BPHS Ch. 36 v.25 (2-9), Ch. 39 v.6 (1-5), Ch. 39 v.35 (4-10), Ch. 40 v.13 (1-10) Parivartana exchanges.",
            ambiguities=["Khala (3rd house) and Dainya (6,8,12) Parivartana yogas are excluded here as non-benefic exchanges."],
        )
    )

    # Subha Yoga (BPHS Ch. 36 v.1-2 — DIRECTLY EXECUTABLE!)
    cid = "V10A-OTHER-C18"
    clauses.append(
        clause(
            clause_id=cid,
            parent_passage="BPHS-036-SUBHA",
            chapter=36,
            verse_start=1,
            verse_end=2,
            subject_house=1,
            conditions=any_of(
                f"{cid}-ANY",
                [
                    any_of(f"{cid}-H1", [leaf(f"{cid}-H1-{p}", p, "HOUSE", "EQ", 1) for p in BENEFICS]),
                    all_of(
                        f"{cid}-H12-2",
                        [
                            any_of(f"{cid}-H12", [leaf(f"{cid}-H12-{p}", p, "HOUSE", "EQ", 12) for p in BENEFICS]),
                            any_of(f"{cid}-H2", [leaf(f"{cid}-H2-{p}", p, "HOUSE", "EQ", 2) for p in BENEFICS]),
                        ],
                    ),
                ],
            ),
            outcomes=[
                out(f"{cid}-O1", cid, "personality", "eloquence_charm_virtue", "SUPPORT",
                    "Subha Yoga: benefics in the Lagna or flanking it in both the 12th and 2nd houses indicate eloquence, charm, and virtue.",
                    "शुभ योग: लग्न में अथवा द्वादश और द्वितीय दोनों भावों में शुभ ग्रह होने से वाक्पटुता, आकर्षण और सद्गुण का संकेत मिलता है।"),
            ],
            source_notes="BPHS Ch. 36 v.1-2 (benefic Subha Yoga limb).",
        )
    )

    # Chamara Yoga (BPHS Ch. 36 v.11-12 — second limb directly executable!)
    cid = "V10A-OTHER-C19"
    clauses.append(
        clause(
            clause_id=cid,
            parent_passage="BPHS-036-CHAMARA",
            chapter=36,
            verse_start=11,
            verse_end=12,
            subject_house=1,
            conditions=any_of(
                f"{cid}-ANY",
                [
                    all_of(
                        f"{cid}-H{h}-{BENEFICS[i]}-{BENEFICS[j]}",
                        [
                            leaf(f"{cid}-H{h}-{BENEFICS[i]}", BENEFICS[i], "HOUSE", "EQ", h),
                            leaf(f"{cid}-H{h}-{BENEFICS[j]}", BENEFICS[j], "HOUSE", "EQ", h),
                        ],
                    )
                    for h in (1, 7, 9, 10)
                    for i in range(len(BENEFICS))
                    for j in range(i + 1, len(BENEFICS))
                ],
            ),
            outcomes=[
                out(f"{cid}-O1", cid, "status", "scholarly_honour", "SUPPORT",
                    "Chamara Yoga: two natural benefics occupying the 1st, 7th, 9th, or 10th house indicate honours from authorities, scholarship, eloquence, and mastery of arts.",
                    "चामर योग: लग्न, सप्तम, नवम या दशम भाव में दो शुभ ग्रह होने से राज-सम्मान, विद्वत्ता, वाक्पटुता और कला-निपुणता का संकेत मिलता है।"),
            ],
            source_notes="BPHS Ch. 36 v.11-12 (second limb: two benefics in Lagna, 7th, 9th, or 10th).",
            ambiguities=["First limb (exalted Lagna lord in Kendra aspected by Jupiter) depends on dynamic LORD_01 resolution."],
        )
    )

    # Kalanidhi Yoga (BPHS Ch. 36 v.31-32 — DIRECTLY EXECUTABLE!)
    cid = "V10A-OTHER-C20"
    clauses.append(
        clause(
            clause_id=cid,
            parent_passage="BPHS-036-KALANIDHI",
            chapter=36,
            verse_start=31,
            verse_end=32,
            subject_planet="JU",
            conditions=all_of(
                f"{cid}-ALL",
                [
                    leaf(f"{cid}-H", "JU", "HOUSE", "IN", [2, 5]),
                    leaf(f"{cid}-BEN", "JU", "ASPECTED_BY_BENEFIC", "EQ", True),
                ],
            ),
            outcomes=[
                out(f"{cid}-O1", cid, "status", "virtue_wealth_learning", "SUPPORT",
                    "Kalanidhi Yoga: Jupiter in the 2nd or 5th house with benefic aspect (classically Mercury and Venus) indicates virtue, honour, happiness, wealth, and learning.",
                    "कलानिधि योग: द्वितीय या पंचम भाव में शुभ दृष्ट (परंपरागत रूप से बुध व शुक्र) गुरु सद्गुण, सम्मान, सुख, धन और विद्या का संकेत देता है।"),
            ],
            source_notes="BPHS Ch. 36 v.31-32. Uses ASPECTED_BY_BENEFIC as closest supported evaluator predicate.",
            ambiguities=["Verse specifically requires aspects from both Mercury and Venus; evaluator currently exposes general ASPECTED_BY_BENEFIC."],
        )
    )

    return {
        "meta": {
            "domain_group": "YOGAS",
            "module": "other_yogas",
            "source": {
                **SOURCE_BASE,
                "chapter": 36,
                "verse_start": 1,
                "verse_end": 37,
            },
        },
        "clauses": clauses,
    }


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    outputs = {
        "raja_yogas.json": build_raja_yogas(),
        "dhana_yogas.json": build_dhana_yogas(),
        "nabhasa_yogas.json": build_nabhasa_yogas(),
        "other_yogas.json": build_other_yogas(),
    }
    for filename, payload in outputs.items():
        path = OUT_DIR / filename
        path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        n_cl = len(payload["clauses"])
        n_out = sum(len(c["outcomes"]) for c in payload["clauses"])
        print(f"Wrote {path.relative_to(ROOT)}: {n_cl} clauses, {n_out} outcomes")


if __name__ == "__main__":
    main()
