"""Generate V10B classical knowledge files for adverse yogas and cancellations.

Outputs:
- src/parashar/knowledge/classical/yogas/daridra_yogas.json
- src/parashar/knowledge/classical/cancellations/neecha_bhanga.json
- src/parashar/knowledge/classical/cancellations/arishta_bhanga.json
- src/parashar/knowledge/classical/cancellations/other_cancellations.json

All clauses strictly follow src/parashar/knowledge/classical/SCHEMA_V9_V11.md,
maintain expert_review_status="NOT_REVIEWED" and scoring_eligibility=False,
and use non-deterministic, safety-compliant traditional wording.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
CLASSICAL_DIR = ROOT / "src" / "parashar" / "knowledge" / "classical"
YOGAS_DIR = CLASSICAL_DIR / "yogas"
CANCELLATIONS_DIR = CLASSICAL_DIR / "cancellations"

SOURCE_URL = "https://vedic-astro.s3.amazonaws.com/books/bhrihat_parasara_hora_shastra.pdf"
SOURCE_BOOK = "Brihat Parashara Hora Shastra"
SOURCE_EDITION = "BPHS_SANTHANAM_S3_PDF"


def _source(chapter: int, verse_start: int, verse_end: int) -> dict[str, Any]:
    return {
        "book": SOURCE_BOOK,
        "edition": SOURCE_EDITION,
        "url": SOURCE_URL,
        "chapter": chapter,
        "verse_start": verse_start,
        "verse_end": verse_end,
    }


def _clause_source(chapter: int, verse_start: int, verse_end: int) -> dict[str, Any]:
    return {
        "book": SOURCE_BOOK,
        "edition": SOURCE_EDITION,
        "chapter": chapter,
        "verse_start": verse_start,
        "verse_end": verse_end,
    }


def _outcome(
    clause_id: str,
    idx: int,
    *,
    domain: str,
    event: str,
    direction: str,
    en: str,
    hi: str,
    event_keys: list[str] | None = None,
) -> dict[str, Any]:
    return {
        "outcome_id": f"{clause_id}-O{idx}",
        "clause_id": clause_id,
        "domain": domain,
        "event": event,
        "event_keys": list(event_keys or []),
        "direction": direction,
        "en": en,
        "hi": hi,
        "expert_review_status": "NOT_REVIEWED",
        "scoring_eligibility": False,
    }


def _yoga_clause(
    clause_id: str,
    parent_passage: str,
    chapter: int,
    verse_start: int,
    verse_end: int,
    *,
    subject_house: int | None,
    subject_planet: str | None,
    conditions: dict[str, Any] | None,
    outcomes: list[dict[str, Any]],
    source_notes: str,
    reference_frame: str = "FROM_LAGNA",
    exceptions: list[dict[str, Any]] | None = None,
    cancellations: list[dict[str, Any]] | None = None,
    ambiguities: list[str] | None = None,
) -> dict[str, Any]:
    return {
        "clause_id": clause_id,
        "parent_passage": parent_passage,
        "source": _clause_source(chapter, verse_start, verse_end),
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


def _cancellation_clause(
    clause_id: str,
    parent_passage: str,
    chapter: int,
    verse_start: int,
    verse_end: int,
    *,
    target_rule_or_condition: str,
    affected_planet: str | None,
    affected_house: int | None,
    extent: str,
    remaining_adverse_conditions: list[str],
    conditions: dict[str, Any] | None,
    outcomes: list[dict[str, Any]],
    source_notes: str,
    reference_frame: str = "FROM_LAGNA",
    ambiguities: list[str] | None = None,
) -> dict[str, Any]:
    if extent not in ("PARTIAL", "FULL"):
        raise ValueError(f"Invalid cancellation extent {extent!r} for {clause_id}")
    return {
        "clause_id": clause_id,
        "parent_passage": parent_passage,
        "source": _clause_source(chapter, verse_start, verse_end),
        "category": "CANCELLATION",
        "period": {"md": None, "ad": None, "pd": None},
        "scope": "NATAL",
        "subject_house": affected_house,
        "subject_planet": affected_planet,
        "reference_frame": reference_frame,
        "unconditional": False,
        "target_rule_or_condition": target_rule_or_condition,
        "affected_planet": affected_planet,
        "affected_house": affected_house,
        "extent": extent,
        "remaining_adverse_conditions": remaining_adverse_conditions,
        "conditions": conditions,
        "exceptions": [],
        "cancellations": [],
        "outcomes": outcomes,
        "source_notes": source_notes,
        "ambiguities": list(ambiguities or []),
        "expert_review_status": "NOT_REVIEWED",
        "scoring_eligibility": False,
        "status": "YELLOW",
    }


def build_daridra_yogas() -> dict[str, Any]:
    clauses: list[dict[str, Any]] = [
        _yoga_clause(
            "V10B-DARIDRA-C01",
            "BPHS-042-DARIDRA",
            42,
            2,
            2,
            subject_house=12,
            subject_planet=None,
            conditions={
                "all": [
                    {
                        "planet": "LORD_01",
                        "attribute": "HOUSE",
                        "reference": "LAGNA",
                        "operator": "EQ",
                        "value": 12,
                    },
                    {
                        "planet": "LORD_12",
                        "attribute": "HOUSE",
                        "reference": "LAGNA",
                        "operator": "EQ",
                        "value": 1,
                    },
                    {
                        "any": [
                            {
                                "planet": "LORD_12",
                                "attribute": "CONJUNCT_HOUSE_LORD",
                                "house": 2,
                                "operator": "EQ",
                                "value": True,
                            },
                            {
                                "planet": "LORD_12",
                                "attribute": "ASPECTED_BY_HOUSE_LORD",
                                "house": 2,
                                "operator": "EQ",
                                "value": True,
                            },
                            {
                                "planet": "LORD_12",
                                "attribute": "CONJUNCT_HOUSE_LORD",
                                "house": 7,
                                "operator": "EQ",
                                "value": True,
                            },
                            {
                                "planet": "LORD_12",
                                "attribute": "ASPECTED_BY_HOUSE_LORD",
                                "house": 7,
                                "operator": "EQ",
                                "value": True,
                            },
                        ]
                    },
                ]
            },
            outcomes=[
                _outcome(
                    "V10B-DARIDRA-C01",
                    1,
                    domain="wealth",
                    event="financial_strain_1_12_exchange",
                    direction="CAUTION",
                    en=(
                        "Traditionally indicates heightened financial strain and high outflow when "
                        "the 1st lord occupies the 12th and the 12th lord occupies the 1st under "
                        "maraka-lord (2nd/7th) association; results depend on overall chart support."
                    ),
                    hi=(
                        "परंपरागत रूप से जब लग्नेश द्वादश भाव में और द्वादशेश लग्न में मारक भावों "
                        "(द्वितीय/सप्तम) के स्वामी से संबद्ध हों, तो वित्तीय दबाव और व्यय बढ़ने का "
                        "संकेत मिलता है; अंतिम फल संपूर्ण कुंडली के सहयोग पर निर्भर करता है।"
                    ),
                )
            ],
            source_notes="BPHS Ch. 42 v. 2: exchange of Lagna and 12th lords with maraka association.",
            ambiguities=["Requires LORD_01/LORD_12 runtime resolution in evaluator."],
        ),
        _yoga_clause(
            "V10B-DARIDRA-C02",
            "BPHS-042-DARIDRA",
            42,
            3,
            3,
            subject_house=6,
            subject_planet=None,
            conditions={
                "all": [
                    {
                        "planet": "LORD_01",
                        "attribute": "HOUSE",
                        "reference": "LAGNA",
                        "operator": "EQ",
                        "value": 6,
                    },
                    {
                        "planet": "LORD_06",
                        "attribute": "HOUSE",
                        "reference": "LAGNA",
                        "operator": "EQ",
                        "value": 1,
                    },
                    {
                        "any": [
                            {
                                "planet": "LORD_06",
                                "attribute": "CONJUNCT_HOUSE_LORD",
                                "house": 2,
                                "operator": "EQ",
                                "value": True,
                            },
                            {
                                "planet": "LORD_06",
                                "attribute": "ASPECTED_BY_HOUSE_LORD",
                                "house": 2,
                                "operator": "EQ",
                                "value": True,
                            },
                            {
                                "planet": "LORD_06",
                                "attribute": "CONJUNCT_HOUSE_LORD",
                                "house": 7,
                                "operator": "EQ",
                                "value": True,
                            },
                            {
                                "planet": "LORD_06",
                                "attribute": "ASPECTED_BY_HOUSE_LORD",
                                "house": 7,
                                "operator": "EQ",
                                "value": True,
                            },
                        ]
                    },
                ]
            },
            outcomes=[
                _outcome(
                    "V10B-DARIDRA-C02",
                    1,
                    domain="wealth",
                    event="financial_strain_1_6_exchange",
                    direction="CAUTION",
                    en=(
                        "Traditionally indicates vulnerability to debt, obligations, or reduced "
                        "resource retention when the 1st and 6th lords exchange houses with "
                        "maraka-lord (2nd/7th) influence; mitigating yogas may soften the impact."
                    ),
                    hi=(
                        "परंपरागत रूप से जब लग्नेश और षष्ठेश का राशि परिवर्तन मारक स्वामी "
                        "(द्वितीय/सप्तम) के प्रभाव के साथ हो, तो ऋण, दायित्व या बचत में कमी की "
                        "संभावना बढ़ती है; अन्य शुभ योग इसे कम कर सकते हैं।"
                    ),
                )
            ],
            source_notes="BPHS Ch. 42 v. 3: exchange of Lagna and 6th lords with maraka influence.",
            ambiguities=["Requires LORD_01/LORD_06 runtime resolution in evaluator."],
        ),
        _yoga_clause(
            "V10B-DARIDRA-C03",
            "BPHS-042-DARIDRA",
            42,
            4,
            4,
            subject_house=8,
            subject_planet="KE",
            conditions={
                "all": [
                    {
                        "planet": "LORD_01",
                        "attribute": "HOUSE",
                        "reference": "LAGNA",
                        "operator": "EQ",
                        "value": 8,
                    },
                    {
                        "any": [
                            {
                                "planet": "KE",
                                "attribute": "HOUSE",
                                "reference": "LAGNA",
                                "operator": "EQ",
                                "value": 1,
                            },
                            {
                                "planet": "MO",
                                "attribute": "CONJUNCTION",
                                "operator": "IN",
                                "value": ["KE"],
                            },
                        ]
                    },
                ]
            },
            outcomes=[
                _outcome(
                    "V10B-DARIDRA-C03",
                    1,
                    domain="wealth",
                    event="financial_instability_ketu_8th",
                    direction="CAUTION",
                    en=(
                        "Traditionally signals periods of financial uncertainty or detachment from "
                        "material stability when the 1st lord is in the 8th house and Ketu occupies "
                        "the Lagna or joins the Moon."
                    ),
                    hi=(
                        "परंपरागत रूप से जब लग्नेश अष्टम भाव में हो और केतु लग्न में या चंद्रमा के "
                        "साथ स्थित हो, तो आर्थिक अस्थिरता या भौतिक स्थिरता में उतार-चढ़ाव के संकेत "
                        "माने जाते हैं।"
                    ),
                )
            ],
            source_notes="BPHS Ch. 42 v. 4: Lagna or Moon with Ketu while Lagna lord is in 8th.",
            ambiguities=["Requires LORD_01 runtime resolution in evaluator."],
        ),
        _yoga_clause(
            "V10B-DARIDRA-C04",
            "BPHS-042-DARIDRA",
            42,
            5,
            5,
            subject_house=2,
            subject_planet=None,
            conditions={
                "all": [
                    {
                        "planet": "LORD_01",
                        "attribute": "HOUSE",
                        "reference": "LAGNA",
                        "operator": "IN",
                        "value": [6, 8, 12],
                    },
                    {
                        "planet": "LORD_01",
                        "attribute": "CONJUNCTION",
                        "operator": "IN",
                        "value": ["SU", "MA", "SA", "RA", "KE"],
                    },
                    {
                        "planet": "LORD_02",
                        "attribute": "DIGNITY",
                        "operator": "IN",
                        "value": ["ENEMY", "DEBILITATED"],
                    },
                ]
            },
            outcomes=[
                _outcome(
                    "V10B-DARIDRA-C04",
                    1,
                    domain="wealth",
                    event="erosion_of_accumulated_resources",
                    direction="CAUTION",
                    en=(
                        "Traditionally cautions of erosion in accumulated resources when the 1st "
                        "lord is afflicted by a malefic in a dusthana (6/8/12) while the 2nd lord "
                        "occupies an enemy or debilitation sign."
                    ),
                    hi=(
                        "परंपरागत रूप से जब लग्नेश पाप ग्रह के साथ त्रिक भाव (6/8/12) में हो और "
                        "द्वितीयेश शत्रु या नीच राशि में हो, तो संचित संसाधनों में कमी के प्रति "
                        "सावधानी दर्शाई गई है।"
                    ),
                )
            ],
            source_notes=(
                "BPHS Ch. 42 v. 5: Lagna lord with malefic in 6/8/12 and 2nd lord in enemy or "
                "debilitation sign."
            ),
            ambiguities=["Requires LORD_01/LORD_02 runtime resolution in evaluator."],
        ),
        _yoga_clause(
            "V10B-DARIDRA-C05",
            "BPHS-042-DARIDRA",
            42,
            6,
            6,
            subject_house=1,
            subject_planet=None,
            conditions={
                "all": [
                    {
                        "any": [
                            {
                                "planet": "LORD_01",
                                "attribute": "CONJUNCT_HOUSE_LORD",
                                "house": 6,
                                "operator": "EQ",
                                "value": True,
                            },
                            {
                                "planet": "LORD_01",
                                "attribute": "CONJUNCT_HOUSE_LORD",
                                "house": 8,
                                "operator": "EQ",
                                "value": True,
                            },
                            {
                                "planet": "LORD_01",
                                "attribute": "CONJUNCT_HOUSE_LORD",
                                "house": 12,
                                "operator": "EQ",
                                "value": True,
                            },
                            {
                                "planet": "LORD_01",
                                "attribute": "CONJUNCTION",
                                "operator": "IN",
                                "value": ["SA"],
                            },
                        ]
                    },
                    {
                        "planet": "LORD_01",
                        "attribute": "ASPECTED_BY_BENEFIC",
                        "operator": "EQ",
                        "value": False,
                    },
                ]
            },
            outcomes=[
                _outcome(
                    "V10B-DARIDRA-C05",
                    1,
                    domain="wealth",
                    event="financial_restriction_unassisted_lagna_lord",
                    direction="CAUTION",
                    en=(
                        "Traditionally indicates financial restrictions and heavier effort to build "
                        "stability when the 1st lord joins Saturn or a dusthana lord without "
                        "benefic aspect."
                    ),
                    hi=(
                        "परंपरागत रूप से जब लग्नेश शनि या त्रिकेश के साथ हो और उस पर किसी शुभ ग्रह "
                        "की दृष्टि न हो, तो आर्थिक बाधाओं और अधिक परिश्रम के संकेत मिलते हैं।"
                    ),
                )
            ],
            source_notes=(
                "BPHS Ch. 42 v. 6: Lagna lord conjunct 6th/8th/12th lord or Saturn, without "
                "benefic aspect."
            ),
            ambiguities=["Requires LORD_01 runtime resolution in evaluator."],
        ),
        _yoga_clause(
            "V10B-DARIDRA-C06",
            "BPHS-042-DARIDRA",
            42,
            7,
            7,
            subject_house=6,
            subject_planet=None,
            conditions={
                "all": [
                    {
                        "planet": "LORD_05",
                        "attribute": "HOUSE",
                        "reference": "LAGNA",
                        "operator": "EQ",
                        "value": 6,
                    },
                    {
                        "planet": "LORD_09",
                        "attribute": "HOUSE",
                        "reference": "LAGNA",
                        "operator": "EQ",
                        "value": 12,
                    },
                    {
                        "any": [
                            {
                                "planet": "LORD_05",
                                "attribute": "ASPECTED_BY_HOUSE_LORD",
                                "house": 2,
                                "operator": "EQ",
                                "value": True,
                            },
                            {
                                "planet": "LORD_05",
                                "attribute": "ASPECTED_BY_HOUSE_LORD",
                                "house": 7,
                                "operator": "EQ",
                                "value": True,
                            },
                            {
                                "planet": "LORD_09",
                                "attribute": "ASPECTED_BY_HOUSE_LORD",
                                "house": 2,
                                "operator": "EQ",
                                "value": True,
                            },
                            {
                                "planet": "LORD_09",
                                "attribute": "ASPECTED_BY_HOUSE_LORD",
                                "house": 7,
                                "operator": "EQ",
                                "value": True,
                            },
                        ]
                    },
                ]
            },
            outcomes=[
                _outcome(
                    "V10B-DARIDRA-C06",
                    1,
                    domain="wealth",
                    event="weakened_trikona_prosperity_support",
                    direction="CAUTION",
                    en=(
                        "Traditionally indicates reduced support from fortune and speculation when "
                        "the 5th lord occupies the 6th and the 9th lord occupies the 12th with "
                        "maraka-lord aspect."
                    ),
                    hi=(
                        "परंपरागत रूप से जब पंचमेश षष्ठ भाव में और नवमेश द्वादश भाव में मारक दृष्टि "
                        "के साथ हों, तो भाग्य और पूर्वार्जित समर्थन से आर्थिक लाभ में कमी का संकेत "
                        "माना जाता है।"
                    ),
                )
            ],
            source_notes="BPHS Ch. 42 v. 7: 5th lord in 6th and 9th lord in 12th aspected by marakas.",
            ambiguities=["Requires LORD_05/LORD_09 runtime resolution in evaluator."],
        ),
        _yoga_clause(
            "V10B-DARIDRA-C07",
            "BPHS-042-DARIDRA",
            42,
            8,
            8,
            subject_house=1,
            subject_planet=None,
            conditions=None,
            outcomes=[
                _outcome(
                    "V10B-DARIDRA-C07",
                    1,
                    domain="wealth",
                    event="malefics_in_lagna_maraka_link",
                    direction="CAUTION",
                    en=(
                        "Traditionally notes financial pressure when natural malefics (excluding "
                        "9th and 10th lords) occupy the Lagna in association with maraka planets."
                    ),
                    hi=(
                        "परंपरागत रूप से जब नवमेश और दशमेश को छोड़कर पाप ग्रह लग्न में मारक ग्रहों "
                        "से संबद्ध हों, तो आर्थिक दबाव की संभावना दर्शाई गई है।"
                    ),
                )
            ],
            source_notes="BPHS Ch. 42 v. 8: non-9th/10th-lord malefics in Lagna with maraka influence.",
            ambiguities=[
                "Requires dynamic filtering of natural malefics that are not 9th/10th lords."
            ],
        ),
        _yoga_clause(
            "V10B-DARIDRA-C08",
            "BPHS-042-DARIDRA",
            42,
            9,
            9,
            subject_house=8,
            subject_planet=None,
            conditions=None,
            outcomes=[
                _outcome(
                    "V10B-DARIDRA-C08",
                    1,
                    domain="wealth",
                    event="dusthana_dispositors_in_dusthana",
                    direction="CAUTION",
                    en=(
                        "Traditionally signals prolonged financial struggle when the dispositors "
                        "of the 6th, 8th, and 12th lords are themselves placed in dusthana houses "
                        "under malefic influence."
                    ),
                    hi=(
                        "परंपरागत रूप से जब षष्ठेश, अष्टमेश और द्वादशेश के राशि स्वामी भी पाप प्रभाव "
                        "में त्रिक भावों में स्थित हों, तो दीर्घकालीन आर्थिक संघर्ष की आशंका रहती है।"
                    ),
                )
            ],
            source_notes=(
                "BPHS Ch. 42 v. 9: dispositors of 6th, 8th, and 12th lords placed in evil houses "
                "with malefic association or aspect."
            ),
            ambiguities=["Requires chained dispositor-of-house-lord lookup not yet in evaluator."],
        ),
        _yoga_clause(
            "V10B-DARIDRA-C09",
            "BPHS-042-DARIDRA",
            42,
            10,
            11,
            subject_house=1,
            subject_planet="MO",
            conditions=None,
            outcomes=[
                _outcome(
                    "V10B-DARIDRA-C09",
                    1,
                    domain="wealth",
                    event="navamsha_lagna_moon_maraka_link",
                    direction="CAUTION",
                    en=(
                        "Traditionally cautions of financial fragility when the Navamsha dispositor "
                        "of the Moon or the natal and Navamsha Lagna lords associate with maraka "
                        "planets or houses."
                    ),
                    hi=(
                        "परंपरागत रूप से जब चंद्र के नवांश स्वामी अथवा जन्म व नवांश लग्नेश का मारक "
                        "ग्रहों या भावों से संबंध हो, तो आर्थिक संवेदनशीलता का संकेत मिलता है।"
                    ),
                )
            ],
            source_notes="BPHS Ch. 42 v. 10-11: Moon Navamsha lord and Lagna/Navamsha Lagna lord.",
            ambiguities=["Requires Navamsha Lagna and Navamsha-dispositor lordship evaluation."],
        ),
        _yoga_clause(
            "V10B-DARIDRA-C10",
            "BPHS-042-DARIDRA",
            42,
            12,
            12,
            subject_house=None,
            subject_planet=None,
            conditions={
                "all": [
                    {
                        "planet": "JU",
                        "attribute": "HOUSE",
                        "reference": "LAGNA",
                        "operator": "IN",
                        "value": [6, 8, 12],
                    },
                    {
                        "planet": "VE",
                        "attribute": "HOUSE",
                        "reference": "LAGNA",
                        "operator": "IN",
                        "value": [6, 8, 12],
                    },
                    {
                        "planet": "SA",
                        "attribute": "HOUSE",
                        "reference": "LAGNA",
                        "operator": "IN",
                        "value": [1, 4, 5, 7, 9, 10],
                    },
                    {
                        "planet": "MA",
                        "attribute": "HOUSE",
                        "reference": "LAGNA",
                        "operator": "IN",
                        "value": [1, 4, 5, 7, 9, 10],
                    },
                ]
            },
            outcomes=[
                _outcome(
                    "V10B-DARIDRA-C10",
                    1,
                    domain="wealth",
                    event="benefic_malefic_inversion",
                    direction="CAUTION",
                    en=(
                        "Traditionally indicates strain on comfort and basic material stability "
                        "when major benefics (represented here by Jupiter and Venus) occupy "
                        "dusthana houses while malefics (Mars and Saturn) occupy auspicious houses."
                    ),
                    hi=(
                        "परंपरागत रूप से जब प्रमुख शुभ ग्रह (जैसे गुरु और शुक्र) त्रिक भावों में "
                        "और पाप ग्रह (जैसे मंगल और शनि) शुभ भावों में हों, तो सुख-सुविधा और मूल "
                        "आर्थिक स्थिरता में कठिनाई का संकेत मिलता है।"
                    ),
                )
            ],
            source_notes=(
                "BPHS Ch. 42 v. 12: benefics in inauspicious houses while malefics occupy "
                "auspicious houses (executable representative subset using JU/VE and MA/SA)."
            ),
            ambiguities=[
                "Representative subset checks JU/VE in 6/8/12 and MA/SA in 1/4/5/7/9/10; "
                "classical verse generalizes across all benefics and malefics."
            ],
        ),
        _yoga_clause(
            "V10B-DARIDRA-C11",
            "BPHS-042-DARIDRA",
            42,
            13,
            13,
            subject_house=None,
            subject_planet=None,
            conditions=None,
            outcomes=[
                _outcome(
                    "V10B-DARIDRA-C11",
                    1,
                    domain="wealth",
                    event="dusthana_associated_dasha_strain",
                    direction="CAUTION",
                    en=(
                        "Traditionally indicates financial headwinds during the dasha of a planet "
                        "associated with the 6th, 8th, or 12th lord when it lacks aspect from a "
                        "trikona lord."
                    ),
                    hi=(
                        "परंपरागत रूप से त्रिकेश (6/8/12 स्वामी) से संबद्ध तथा त्रिकोणेश की दृष्टि "
                        "से रहित ग्रह की दशा में आर्थिक चुनौतियों की संभावना रहती है।"
                    ),
                )
            ],
            source_notes=(
                "BPHS Ch. 42 v. 13: planet associated with 6/8/12 lord without trikona lord "
                "aspect causes financial harm during its dasha."
            ),
            ambiguities=["Applies per active dasha lord; requires runtime dasha-planet binding."],
        ),
        _yoga_clause(
            "V10B-DARIDRA-C12",
            "BPHS-042-DARIDRA",
            42,
            14,
            15,
            subject_house=12,
            subject_planet=None,
            conditions=None,
            outcomes=[
                _outcome(
                    "V10B-DARIDRA-C12",
                    1,
                    domain="wealth",
                    event="atmakaraka_outflow_tendency",
                    direction="CAUTION",
                    en=(
                        "Traditionally indicates a tendency toward elevated spending or low asset "
                        "retention when the 8th/12th from Atmakaraka or the 12th from Lagna "
                        "receives aspects from the Lagna lord or Atmakaraka's dispositor."
                    ),
                    hi=(
                        "परंपरागत रूप से जब आत्मकारक से अष्टम/द्वादश अथवा लग्न से द्वादश भाव पर "
                        "लग्नेश या आत्मकारक के स्वामी की दृष्टि हो, तो अधिक व्यय और कम संचय की "
                        "प्रवृत्ति मानी जाती है।"
                    ),
                )
            ],
            source_notes="BPHS Ch. 42 v. 14-15: Atmakaraka 8th/12th and spendthrift indications.",
            ambiguities=["Requires Jaimini Atmakaraka and its Navamsha lord calculation."],
        ),
        _yoga_clause(
            "V10B-DARIDRA-C13",
            "BPHS-042-DARIDRA",
            42,
            16,
            17,
            subject_house=2,
            subject_planet="MA",
            conditions={
                "all": [
                    {
                        "planet": "MA",
                        "attribute": "HOUSE",
                        "reference": "LAGNA",
                        "operator": "EQ",
                        "value": 2,
                    },
                    {
                        "planet": "SA",
                        "attribute": "HOUSE",
                        "reference": "LAGNA",
                        "operator": "EQ",
                        "value": 2,
                    },
                ]
            },
            exceptions=[
                {
                    "reason": (
                        "BPHS Ch. 42 v. 16-17: Mercury aspecting Mars and Saturn in the 2nd house "
                        "(i.e. Mercury in the 8th house) nullifies this poverty yoga and indicates "
                        "prosperity."
                    ),
                    "condition": {
                        "planet": "ME",
                        "attribute": "HOUSE",
                        "reference": "LAGNA",
                        "operator": "EQ",
                        "value": 8,
                    },
                }
            ],
            cancellations=[{"cancellation_clause_id": "V10B-OTHER-CANCEL-C03"}],
            outcomes=[
                _outcome(
                    "V10B-DARIDRA-C13",
                    1,
                    domain="wealth",
                    event="mars_saturn_2nd_wealth_erosion",
                    direction="CAUTION",
                    en=(
                        "Traditionally cautions of erosion of accumulated wealth when Mars and "
                        "Saturn are conjunct in the 2nd house without Mercury's aspect on that "
                        "house; Mercury's 7th aspect from the 8th reverses this indicator."
                    ),
                    hi=(
                        "परंपरागत रूप से जब मंगल और शनि द्वितीय भाव में बुध की दृष्टि के बिना युत "
                        "हों, तो संचित धन में कमी की चेतावनी मानी जाती है; अष्टम भाव से बुध की "
                        "सप्तम दृष्टि इसे निरस्त करती है।"
                    ),
                )
            ],
            source_notes=(
                "BPHS Ch. 42 v. 16-17: Mars and Saturn together in 2nd house; explicitly "
                "nullified by Mercury's aspect (7th aspect from 8th house)."
            ),
        ),
        _yoga_clause(
            "V10B-DARIDRA-C14",
            "BPHS-042-DARIDRA",
            42,
            17,
            18,
            subject_house=2,
            subject_planet="SU",
            conditions={
                "any": [
                    {
                        "all": [
                            {
                                "planet": "SU",
                                "attribute": "HOUSE",
                                "reference": "LAGNA",
                                "operator": "EQ",
                                "value": 2,
                            },
                            {
                                "planet": "SU",
                                "attribute": "RELATIVE_HOUSE",
                                "reference": "SA",
                                "operator": "IN",
                                "value": [3, 7, 10],
                            },
                        ]
                    },
                    {
                        "all": [
                            {
                                "planet": "SA",
                                "attribute": "HOUSE",
                                "reference": "LAGNA",
                                "operator": "EQ",
                                "value": 2,
                            },
                            {
                                "planet": "SA",
                                "attribute": "RELATIVE_HOUSE",
                                "reference": "SU",
                                "operator": "EQ",
                                "value": 7,
                            },
                        ]
                    },
                ]
            },
            cancellations=[{"cancellation_clause_id": "V10B-OTHER-CANCEL-C04"}],
            outcomes=[
                _outcome(
                    "V10B-DARIDRA-C14",
                    1,
                    domain="wealth",
                    event="sun_saturn_2nd_aspect_strain",
                    direction="CAUTION",
                    en=(
                        "Traditionally indicates financial hardship when the Sun in the 2nd house "
                        "receives Saturn's full aspect, or when Saturn in the 2nd house receives "
                        "the Sun's 7th aspect; absence of Saturn's aspect reverses the Sun-in-2nd "
                        "reading toward wealth and recognition."
                    ),
                    hi=(
                        "परंपरागत रूप से जब द्वितीय भाव में स्थित सूर्य पर शनि की पूर्ण दृष्टि हो "
                        "या द्वितीयस्थ शनि पर सूर्य की सप्तम दृष्टि हो, तो आर्थिक कठिनाई के संकेत "
                        "मिलते हैं; शनि की दृष्टि न होने पर द्वितीयस्थ सूर्य समृद्धि व यश देता है।"
                    ),
                )
            ],
            source_notes=(
                "BPHS Ch. 42 v. 17-18: Sun in 2nd aspected by Saturn, or Saturn in 2nd aspected "
                "by Sun. Parashari full aspects encoded explicitly via RELATIVE_HOUSE."
            ),
        ),
    ]
    return {
        "meta": {
            "domain_group": "YOGAS",
            "module": "daridra_yogas",
            "source": _source(42, 1, 18),
        },
        "clauses": clauses,
    }


def build_arishta_bhanga() -> dict[str, Any]:
    clauses: list[dict[str, Any]] = [
        _cancellation_clause(
            "V10B-ARISHTA-B-C01",
            "BPHS-010-ARISHTA-BHANGA",
            10,
            2,
            2,
            target_rule_or_condition="BPHS-009-ARISHTA-GENERAL",
            affected_planet=None,
            affected_house=1,
            extent="FULL",
            remaining_adverse_conditions=[
                "Benefic planetary strength, combustion, and malefic affliction must still be checked.",
                "Does not guarantee specific longevity or medical outcomes.",
            ],
            conditions={
                "any": [
                    {
                        "planet": "ME",
                        "attribute": "HOUSE",
                        "reference": "LAGNA",
                        "operator": "IN",
                        "value": [1, 4, 7, 10],
                    },
                    {
                        "planet": "JU",
                        "attribute": "HOUSE",
                        "reference": "LAGNA",
                        "operator": "IN",
                        "value": [1, 4, 7, 10],
                    },
                    {
                        "planet": "VE",
                        "attribute": "HOUSE",
                        "reference": "LAGNA",
                        "operator": "IN",
                        "value": [1, 4, 7, 10],
                    },
                ]
            },
            outcomes=[
                _outcome(
                    "V10B-ARISHTA-B-C01",
                    1,
                    domain="health",
                    event="arishta_mitigation_benefic_kendra",
                    direction="SUPPORT",
                    en=(
                        "Traditionally serves as a major protective counterbalance against general "
                        "arishta vulnerabilities when Mercury, Jupiter, or Venus occupies a kendra "
                        "(1/4/7/10) from the Lagna."
                    ),
                    hi=(
                        "परंपरागत रूप से जब बुध, गुरु या शुक्र लग्न से केंद्र भाव (1/4/7/10) में "
                        "स्थित हों, तो सामान्य अरिष्ट संवेदनशीलताओं के विरुद्ध यह एक प्रमुख सुरक्षात्मक "
                        "प्रभाव माना जाता है।"
                    ),
                )
            ],
            source_notes="BPHS Ch. 10 v. 2: Mercury, Jupiter, or Venus in an angle from Lagna.",
        ),
        _cancellation_clause(
            "V10B-ARISHTA-B-C02",
            "BPHS-010-ARISHTA-BHANGA",
            10,
            3,
            3,
            target_rule_or_condition="BPHS-009-ARISHTA-GENERAL",
            affected_planet="JU",
            affected_house=1,
            extent="FULL",
            remaining_adverse_conditions=[
                "Requires Jupiter to possess genuine strength (not severely weakened or afflicted).",
                "Specific house-level challenges elsewhere in the chart remain active.",
            ],
            conditions={
                "all": [
                    {
                        "planet": "JU",
                        "attribute": "HOUSE",
                        "reference": "LAGNA",
                        "operator": "EQ",
                        "value": 1,
                    },
                    {
                        "planet": "JU",
                        "attribute": "STRENGTH",
                        "operator": "EQ",
                        "value": "STRONG",
                    },
                ]
            },
            outcomes=[
                _outcome(
                    "V10B-ARISHTA-B-C02",
                    1,
                    domain="health",
                    event="arishta_mitigation_strong_jupiter_lagna",
                    direction="SUPPORT",
                    en=(
                        "Traditionally acts as a strong protective antidote against general "
                        "arishta patterns when a strong Jupiter occupies the Lagna."
                    ),
                    hi=(
                        "परंपरागत रूप से लग्न में स्थित बलवान गुरु को सामान्य अरिष्ट योगों के विरुद्ध "
                        "एक सशक्त रक्षात्मक कारक माना गया है।"
                    ),
                )
            ],
            source_notes="BPHS Ch. 10 v. 3: single strong Jupiter in Lagna wards off evils.",
        ),
        _cancellation_clause(
            "V10B-ARISHTA-B-C03",
            "BPHS-010-ARISHTA-BHANGA",
            10,
            4,
            4,
            target_rule_or_condition="BPHS-009-ARISHTA-GENERAL",
            affected_planet="LORD_01",
            affected_house=1,
            extent="FULL",
            remaining_adverse_conditions=[
                "Combustion, debilitation, or heavy malefic conjunction can reduce mitigation.",
            ],
            conditions={
                "all": [
                    {
                        "planet": "LORD_01",
                        "attribute": "HOUSE",
                        "reference": "LAGNA",
                        "operator": "IN",
                        "value": [1, 4, 7, 10],
                    },
                    {
                        "planet": "LORD_01",
                        "attribute": "STRENGTH",
                        "operator": "EQ",
                        "value": "STRONG",
                    },
                ]
            },
            outcomes=[
                _outcome(
                    "V10B-ARISHTA-B-C03",
                    1,
                    domain="health",
                    event="arishta_mitigation_strong_lagna_lord_kendra",
                    direction="SUPPORT",
                    en=(
                        "Traditionally indicates strong resilience and mitigation of general "
                        "arishta vulnerabilities when the Lagna lord is strong and placed in a "
                        "kendra (1/4/7/10)."
                    ),
                    hi=(
                        "परंपरागत रूप से जब लग्नेश बलवान होकर केंद्र भाव (1/4/7/10) में स्थित हो, तो "
                        "सामान्य अरिष्ट संवेदनशीलता कम होकर उच्च प्रतिरोधक क्षमता के संकेत मिलते हैं।"
                    ),
                )
            ],
            source_notes="BPHS Ch. 10 v. 4: strong Lagna lord in an angle counteracts evils.",
            ambiguities=["Requires LORD_01 runtime resolution in evaluator."],
        ),
        _cancellation_clause(
            "V10B-ARISHTA-B-C04",
            "BPHS-010-ARISHTA-BHANGA",
            10,
            5,
            5,
            target_rule_or_condition="BPHS-009-ARISHTA-GENERAL",
            affected_planet=None,
            affected_house=1,
            extent="PARTIAL",
            remaining_adverse_conditions=[
                "Requires birth-time day/night and lunar paksha verification.",
                "Other specific arishta configurations remain to be checked.",
            ],
            conditions=None,
            outcomes=[
                _outcome(
                    "V10B-ARISHTA-B-C04",
                    1,
                    domain="health",
                    event="arishta_mitigation_paksha_daynight_aspect",
                    direction="SUPPORT",
                    en=(
                        "Traditionally mitigates general vulnerability when a benefic aspects "
                        "the Lagna for a bright-half night birth, or when a malefic aspects the "
                        "Lagna for a dark-half day birth."
                    ),
                    hi=(
                        "परंपरागत रूप से शुक्ल पक्ष की रात्रि में जन्म होने पर लग्न पर शुभ दृष्टि, "
                        "या कृष्ण पक्ष के दिन में जन्म होने पर लग्न पर पाप दृष्टि को अरिष्ट शमन कारक "
                        "माना गया है।"
                    ),
                )
            ],
            source_notes="BPHS Ch. 10 v. 5: paksha + day/night birth aspect rule on Lagna.",
            ambiguities=["Requires paksha (bright/dark half) and diurnal/nocturnal birth flags."],
        ),
        _cancellation_clause(
            "V10B-ARISHTA-B-C05",
            "BPHS-010-ARISHTA-BHANGA",
            10,
            6,
            6,
            target_rule_or_condition="BPHS-009-TWELFTH-HOUSE-ARISHTA",
            affected_planet="SU",
            affected_house=12,
            extent="PARTIAL",
            remaining_adverse_conditions=[
                "Applies specifically to Libra Lagna charts.",
                "Sun's debilitation in Libra applies only to house 1, not house 12 (Virgo).",
                "Does not guarantee any fixed numerical lifespan.",
            ],
            conditions={
                "all": [
                    {
                        "planet": "SU",
                        "attribute": "HOUSE",
                        "reference": "LAGNA",
                        "operator": "EQ",
                        "value": 12,
                    },
                    {
                        "planet": "SU",
                        "attribute": "SIGN",
                        "operator": "EQ",
                        "value": 6,
                    },
                ]
            },
            outcomes=[
                _outcome(
                    "V10B-ARISHTA-B-C05",
                    1,
                    domain="health",
                    event="arishta_mitigation_libra_sun_12th",
                    direction="SUPPORT",
                    en=(
                        "For Libra Lagna (Sun in Virgo as 12th house), traditional texts treat "
                        "this placement as protective against 12th-house arishta vulnerabilities "
                        "and supportive of vitality."
                    ),
                    hi=(
                        "तुला लग्न के लिए (द्वादश भाव कन्या राशि में सूर्य), परंपरागत ग्रंथ इसे "
                        "द्वादश भाव संबंधी अरिष्ट संवेदनशीलता से सुरक्षा और जीवन-शक्ति के लिए "
                        "सहायक मानते हैं।"
                    ),
                )
            ],
            source_notes=(
                "BPHS Ch. 10 v. 6: Sun in 12th for Libra Lagna (encoded as Sun in house 12 "
                "and sign 6/Virgo). Literal 100-year claim intentionally softened for safety."
            ),
        ),
        _cancellation_clause(
            "V10B-ARISHTA-B-C06",
            "BPHS-010-ARISHTA-BHANGA",
            10,
            7,
            7,
            target_rule_or_condition="BPHS-009-MARS-ARISHTA",
            affected_planet="MA",
            affected_house=None,
            extent="PARTIAL",
            remaining_adverse_conditions=[
                "Mitigates Mars-driven strain; other planetary afflictions remain unaffected.",
            ],
            conditions={
                "any": [
                    {
                        "planet": "MA",
                        "attribute": "CONJUNCTION",
                        "operator": "IN",
                        "value": ["JU"],
                    },
                    {
                        "planet": "MA",
                        "attribute": "RELATIVE_HOUSE",
                        "reference": "JU",
                        "operator": "IN",
                        "value": [5, 7, 9],
                    },
                ]
            },
            outcomes=[
                _outcome(
                    "V10B-ARISHTA-B-C06",
                    1,
                    domain="family",
                    event="arishta_mitigation_mars_jupiter_link",
                    direction="SUPPORT",
                    en=(
                        "Traditionally indicates supportive protection for both the native and "
                        "maternal significations when Mars is conjunct with or receives Jupiter's "
                        "full aspect (5th, 7th, or 9th)."
                    ),
                    hi=(
                        "परंपरागत रूप से जब मंगल गुरु से युत हो या गुरु की पूर्ण दृष्टि (5/7/9) में "
                        "हो, तो जातक और मातृ-संबंधी पक्ष दोनों के लिए शुभ सुरक्षात्मक प्रभाव माना जाता है।"
                    ),
                )
            ],
            source_notes="BPHS Ch. 10 v. 7: Mars joined or aspected by Jupiter.",
        ),
        _cancellation_clause(
            "V10B-ARISHTA-B-C07",
            "BPHS-010-ARISHTA-BHANGA",
            10,
            8,
            8,
            target_rule_or_condition="BPHS-009-ARISHTA-GENERAL",
            affected_planet=None,
            affected_house=1,
            extent="FULL",
            remaining_adverse_conditions=[
                "Full clause requires verifying Shubha-Kartari (benefic hemming) around malefics.",
            ],
            conditions={
                "any": [
                    {
                        "planet": "JU",
                        "attribute": "HOUSE",
                        "reference": "LAGNA",
                        "operator": "IN",
                        "value": [1, 4, 5, 7, 9, 10],
                    },
                    {
                        "planet": "VE",
                        "attribute": "HOUSE",
                        "reference": "LAGNA",
                        "operator": "IN",
                        "value": [1, 4, 5, 7, 9, 10],
                    },
                ]
            },
            outcomes=[
                _outcome(
                    "V10B-ARISHTA-B-C07",
                    1,
                    domain="health",
                    event="arishta_mitigation_benefics_kendra_trikona",
                    direction="SUPPORT",
                    en=(
                        "Traditionally indicates rapid mitigation of house-level vulnerabilities "
                        "when malefics are surrounded by benefics while kendras or trikonas are "
                        "occupied by benefics."
                    ),
                    hi=(
                        "परंपरागत रूप से जब पाप ग्रह शुभ ग्रहों से घिरे हों और केंद्र या त्रिकोण "
                        "भावों में शुभ ग्रह स्थित हों, तो संबंधित भावों की अशुभता शीघ्र शांत होने के "
                        "संकेत माने जाते हैं।"
                    ),
                )
            ],
            source_notes=(
                "BPHS Ch. 10 v. 8: malefics hemmed by benefics with benefics in kendra/trikona. "
                "Executable subset checks Jupiter or Venus in kendra/trikona."
            ),
            ambiguities=[
                "Shubha-Kartari hemming check around each malefic is not yet encoded as a leaf op."
            ],
        ),
        _cancellation_clause(
            "V10B-ARISHTA-B-C08",
            "BPHS-009-MOON-DUSTHANA-ARISHTA",
            9,
            3,
            4,
            target_rule_or_condition="BPHS-009-V03-MOON-IN-DUSTHANA",
            affected_planet="MO",
            affected_house=8,
            extent="PARTIAL",
            remaining_adverse_conditions=[
                "If a malefic also aspects the Moon, vulnerability may remain partially active.",
                "Non-deterministic framing only; no lifespan or medical claim.",
            ],
            conditions={
                "all": [
                    {
                        "planet": "MO",
                        "attribute": "HOUSE",
                        "reference": "LAGNA",
                        "operator": "IN",
                        "value": [6, 8, 12],
                    },
                    {
                        "planet": "MO",
                        "attribute": "ASPECTED_BY_BENEFIC",
                        "operator": "EQ",
                        "value": True,
                    },
                ]
            },
            outcomes=[
                _outcome(
                    "V10B-ARISHTA-B-C08",
                    1,
                    domain="health",
                    event="arishta_partial_relief_moon_benefic_aspect",
                    direction="SUPPORT",
                    en=(
                        "Traditionally provides partial mitigation to Moon-in-dusthana (6/8/12) "
                        "vulnerability when the Moon receives a benefic full aspect."
                    ),
                    hi=(
                        "परंपरागत रूप से त्रिक भाव (6/8/12) में स्थित चंद्रमा पर शुभ ग्रह की पूर्ण "
                        "दृष्टि होने से अरिष्ट संवेदनशीलता में आंशिक राहत मानी जाती है।"
                    ),
                )
            ],
            source_notes=(
                "BPHS Ch. 9 v. 3-4: benefic aspect mitigates Moon in 6th/8th/12th. "
                "Specific age figure ('up to 8') intentionally omitted for safety."
            ),
        ),
        _cancellation_clause(
            "V10B-ARISHTA-B-C09",
            "BPHS-009-TWELFTH-HOUSE-ARISHTA",
            9,
            11,
            11,
            target_rule_or_condition="BPHS-009-V11-TWELFTH-HOUSE-PLANETS",
            affected_planet=None,
            affected_house=12,
            extent="PARTIAL",
            remaining_adverse_conditions=[
                "Applies specifically to 12th-house vulnerability; other chart factors remain.",
            ],
            conditions={
                "any": [
                    {
                        "planet": "SU",
                        "attribute": "HOUSE",
                        "reference": "LAGNA",
                        "operator": "EQ",
                        "value": 6,
                    },
                    {
                        "planet": "MO",
                        "attribute": "HOUSE",
                        "reference": "LAGNA",
                        "operator": "EQ",
                        "value": 6,
                    },
                    {
                        "planet": "VE",
                        "attribute": "HOUSE",
                        "reference": "LAGNA",
                        "operator": "EQ",
                        "value": 6,
                    },
                ]
            },
            outcomes=[
                _outcome(
                    "V10B-ARISHTA-B-C09",
                    1,
                    domain="health",
                    event="arishta_partial_relief_12th_aspect",
                    direction="SUPPORT",
                    en=(
                        "Traditionally indicates partial counteraction of 12th-house arishta "
                        "patterns when the luminaries or Venus aspect the 12th house from the 6th."
                    ),
                    hi=(
                        "परंपरागत रूप से सूर्य, चंद्रमा या शुक्र की षष्ठ भाव से द्वादश भाव पर दृष्टि "
                        "द्वादश भाव संबंधी अरिष्ट प्रभाव को आंशिक रूप से संतुलित करती है।"
                    ),
                )
            ],
            source_notes=(
                "BPHS Ch. 9 v. 11: aspect of luminaries, Venus, or Rahu on the 12th house "
                "counteracts 12th-house evils. Rahu aspect omitted pending Rahu-aspect convention."
            ),
            ambiguities=["Santhanam PDF also lists Rahu's aspect on 12th; Rahu aspect omitted."],
        ),
    ]
    return {
        "meta": {
            "domain_group": "CANCELLATIONS",
            "module": "arishta_bhanga",
            "source": _source(10, 1, 8),
        },
        "clauses": clauses,
    }


def build_neecha_bhanga() -> dict[str, Any]:
    graha_meta = [
        ("SU", "Sun", "सूर्य"),
        ("MO", "Moon", "चंद्रमा"),
        ("MA", "Mars", "मंगल"),
        ("ME", "Mercury", "बुध"),
        ("JU", "Jupiter", "गुरु"),
        ("VE", "Venus", "शुक्र"),
        ("SA", "Saturn", "शनि"),
    ]
    clauses: list[dict[str, Any]] = []
    for idx, (pid, en_name, hi_name) in enumerate(graha_meta, start=1):
        cid = f"V10B-NB-C{idx:02d}"
        clauses.append(
            _cancellation_clause(
                cid,
                "PARASHARI-NEECHA-BHANGA",
                39,
                19,
                20,
                target_rule_or_condition=f"DEBILITATION_{pid}",
                affected_planet=pid,
                affected_house=None,
                extent="PARTIAL",
                remaining_adverse_conditions=[
                    "Debilitation sign placement remains; early effort or delayed fruition may persist.",
                    "Combustion, enemy-varga, or severe malefic affliction can still dampen recovery.",
                ],
                conditions={
                    "all": [
                        {
                            "planet": pid,
                            "attribute": "DIGNITY",
                            "operator": "EQ",
                            "value": "DEBILITATED",
                        },
                        {
                            "planet": pid,
                            "attribute": "NEECHA_BHANGA",
                            "operator": "EQ",
                            "value": True,
                        },
                    ]
                },
                outcomes=[
                    _outcome(
                        cid,
                        1,
                        domain="strength",
                        event=f"neecha_bhanga_{en_name.lower()}",
                        direction="SUPPORT",
                        en=(
                            f"When {en_name} is debilitated and satisfies classical Neecha Bhanga "
                            f"cancellation criteria, its adverse debilitation effects are "
                            f"mitigated and may gradually convert into resilient, constructive "
                            f"expression over time."
                        ),
                        hi=(
                            f"जब {hi_name} नीच राशि में होकर शास्त्रीय नीच भंग शर्तों को पूरा करता है, "
                            f"तो नीचत्व का प्रतिकूल प्रभाव कम होकर समय के साथ सशक्त और रचनात्मक "
                            f"परिणामों में बदल सकता है।"
                        ),
                    )
                ],
                source_notes=(
                    "Traditional Parashari Neecha Bhanga cancellation using the precomputed "
                    "NEECHA_BHANGA evaluator attribute. Note: /tmp/bphs.txt (Santhanam PDF) does "
                    "not contain a standalone Neecha Bhanga chapter; BPHS Ch. 39 v. 19-20/28 "
                    "referenced for contextual dignity-reversal framing."
                ),
                ambiguities=[
                    "Standalone Neecha Bhanga verses are absent from /tmp/bphs.txt; relies on "
                    "classical Parashari tradition and engine-supplied NEECHA_BHANGA boolean."
                ],
            )
        )

    clauses.append(
        _cancellation_clause(
            "V10B-NB-C08",
            "BPHS-039-RAJA-YOGA",
            39,
            28,
            28,
            target_rule_or_condition="DUSTHANA_LORD_DEBILITATION",
            affected_planet="LORD_06",
            affected_house=1,
            extent="PARTIAL",
            remaining_adverse_conditions=[
                "Applies to the 6th, 8th, or 12th lord specifically when aspecting Lagna.",
                "Underlying dusthana themes (effort, obligations, change) remain present.",
            ],
            conditions={
                "any": [
                    {
                        "all": [
                            {
                                "planet": "LORD_06",
                                "attribute": "DIGNITY",
                                "operator": "EQ",
                                "value": "DEBILITATED",
                            },
                            {
                                "planet": "LORD_06",
                                "attribute": "ASPECTED_BY_HOUSE_LORD",
                                "house": 1,
                                "operator": "EQ",
                                "value": True,
                            },
                        ]
                    },
                    {
                        "all": [
                            {
                                "planet": "LORD_08",
                                "attribute": "DIGNITY",
                                "operator": "EQ",
                                "value": "DEBILITATED",
                            },
                            {
                                "planet": "LORD_08",
                                "attribute": "ASPECTED_BY_HOUSE_LORD",
                                "house": 1,
                                "operator": "EQ",
                                "value": True,
                            },
                        ]
                    },
                    {
                        "all": [
                            {
                                "planet": "LORD_12",
                                "attribute": "DIGNITY",
                                "operator": "EQ",
                                "value": "DEBILITATED",
                            },
                            {
                                "planet": "LORD_12",
                                "attribute": "ASPECTED_BY_HOUSE_LORD",
                                "house": 1,
                                "operator": "EQ",
                                "value": True,
                            },
                        ]
                    },
                ]
            },
            outcomes=[
                _outcome(
                    "V10B-NB-C08",
                    1,
                    domain="career",
                    event="debilitated_dusthana_lord_reversal",
                    direction="SUPPORT",
                    en=(
                        "Traditionally indicates conversion of a debilitated dusthana lord "
                        "(6th/8th/12th) into supportive, Raja-yoga-like elevation when it is "
                        "connected with the Lagna."
                    ),
                    hi=(
                        "परंपरागत रूप से नीच राशिस्थ त्रिकेश (षष्ठ, अष्टम या द्वादश भाव के स्वामी) "
                        "का लग्न से संबंध उसके नकारात्मक प्रभाव को कम कर राजयोग-सदृश उन्नति का "
                        "संकेत देता है।"
                    ),
                )
            ],
            source_notes=(
                "BPHS Ch. 39 v. 28: even one among 6th, 8th, and 12th lords, being in "
                "debilitation and aspecting Lagna, forms a Raja Yoga."
            ),
            ambiguities=[
                "Requires LORD_06/LORD_08/LORD_12 resolution and direct aspect-on-Lagna-house check."
            ],
        )
    )

    return {
        "meta": {
            "domain_group": "CANCELLATIONS",
            "module": "neecha_bhanga",
            "source": _source(39, 19, 28),
        },
        "clauses": clauses,
    }


def build_other_cancellations() -> dict[str, Any]:
    clauses: list[dict[str, Any]] = [
        _cancellation_clause(
            "V10B-OTHER-CANCEL-C01",
            "BPHS-037-KEMADRUMA",
            37,
            11,
            13,
            target_rule_or_condition="KEMADRUMA_YOGA",
            affected_planet="MO",
            affected_house=None,
            extent="FULL",
            remaining_adverse_conditions=[
                "Sun is excluded by classical definition; only non-luminaries cancel via 2nd/12th.",
                "If Moon is separately afflicted or weak, emotional/financial variability may persist.",
            ],
            conditions={
                "any": [
                    {
                        "planet": pid,
                        "attribute": "HOUSE_FROM_MOON",
                        "operator": "IN",
                        "value": [1, 2, 12],
                    }
                    for pid in ("MA", "ME", "JU", "VE", "SA")
                ]
            },
            outcomes=[
                _outcome(
                    "V10B-OTHER-CANCEL-C01",
                    1,
                    domain="mind",
                    event="kemadruma_cancelled_moon_flanking",
                    direction="SUPPORT",
                    en=(
                        "Cancels Kemadruma Yoga when Mars, Mercury, Jupiter, Venus, or Saturn "
                        "joins the Moon or occupies the 2nd or 12th house from the Moon."
                    ),
                    hi=(
                        "जब मंगल, बुध, गुरु, शुक्र या शनि चंद्रमा के साथ हों या चंद्रमा से द्वितीय "
                        "या द्वादश भाव में स्थित हों, तो केमद्रुम योग भंग माना जाता है।"
                    ),
                )
            ],
            source_notes=(
                "BPHS Ch. 37 v. 11-13: Kemadruma is formed only when no planet (excluding Sun) "
                "is with Moon or in 2nd/12th from Moon."
            ),
            reference_frame="FROM_MOON",
        ),
        _cancellation_clause(
            "V10B-OTHER-CANCEL-C02",
            "BPHS-037-KEMADRUMA",
            37,
            11,
            13,
            target_rule_or_condition="KEMADRUMA_YOGA",
            affected_planet="MO",
            affected_house=1,
            extent="PARTIAL",
            remaining_adverse_conditions=[
                "Lunar isolation themes may still appear mildly if no planet flanks the Moon.",
            ],
            conditions={
                "any": [
                    {
                        "planet": pid,
                        "attribute": "HOUSE",
                        "reference": "LAGNA",
                        "operator": "IN",
                        "value": [1, 4, 7, 10],
                    }
                    for pid in ("MA", "ME", "JU", "VE", "SA")
                ]
            },
            outcomes=[
                _outcome(
                    "V10B-OTHER-CANCEL-C02",
                    1,
                    domain="mind",
                    event="kemadruma_cancelled_planet_in_kendra",
                    direction="SUPPORT",
                    en=(
                        "Traditionally cancels or strongly mitigates Kemadruma Yoga when a "
                        "non-luminary classical planet (Mars, Mercury, Jupiter, Venus, or Saturn) "
                        "occupies a kendra (1/4/7/10) from the Lagna."
                    ),
                    hi=(
                        "परंपरागत रूप से जब मंगल, बुध, गुरु, शुक्र या शनि लग्न से केंद्र भाव "
                        "(1/4/7/10) में स्थित हों, तो केमद्रुम योग भंग या पर्याप्त शांत हो जाता है।"
                    ),
                )
            ],
            source_notes=(
                "BPHS Ch. 37 v. 11-13: '...or in a Kendra from Lagna' condition prevents Kemadruma."
            ),
        ),
        _cancellation_clause(
            "V10B-OTHER-CANCEL-C03",
            "BPHS-042-DARIDRA",
            42,
            16,
            17,
            target_rule_or_condition="V10B-DARIDRA-C13",
            affected_planet="ME",
            affected_house=2,
            extent="FULL",
            remaining_adverse_conditions=[
                "Requires Mercury itself not to be severely debilitated or combust for full benefit.",
            ],
            conditions={
                "all": [
                    {
                        "planet": "MA",
                        "attribute": "HOUSE",
                        "reference": "LAGNA",
                        "operator": "EQ",
                        "value": 2,
                    },
                    {
                        "planet": "SA",
                        "attribute": "HOUSE",
                        "reference": "LAGNA",
                        "operator": "EQ",
                        "value": 2,
                    },
                    {
                        "planet": "ME",
                        "attribute": "HOUSE",
                        "reference": "LAGNA",
                        "operator": "EQ",
                        "value": 8,
                    },
                ]
            },
            outcomes=[
                _outcome(
                    "V10B-OTHER-CANCEL-C03",
                    1,
                    domain="wealth",
                    event="daridra_mars_saturn_cancelled_by_mercury",
                    direction="SUPPORT",
                    en=(
                        "Nullifies the Mars-Saturn-in-2nd poverty yoga and traditionally turns the "
                        "combination toward strong wealth potential when Mercury aspects the 2nd "
                        "house from the 8th."
                    ),
                    hi=(
                        "अष्टम भाव से बुध की सप्तम दृष्टि द्वितीयस्थ मंगल-शनि योग से उत्पन्न दारिद्र्य "
                        "संकेत को निरस्त कर परंपरागत रूप से समृद्धि की ओर परिवर्तित करती है।"
                    ),
                )
            ],
            source_notes=(
                "BPHS Ch. 42 v. 16-17: Mercury aspecting Mars and Saturn in 2nd house reverses "
                "wealth destruction into great wealth."
            ),
        ),
        _cancellation_clause(
            "V10B-OTHER-CANCEL-C04",
            "BPHS-042-DARIDRA",
            42,
            17,
            18,
            target_rule_or_condition="V10B-DARIDRA-C14",
            affected_planet="SU",
            affected_house=2,
            extent="FULL",
            remaining_adverse_conditions=[
                "Other 2nd-house or 2nd-lord afflictions remain independent considerations.",
            ],
            conditions={
                "all": [
                    {
                        "planet": "SU",
                        "attribute": "HOUSE",
                        "reference": "LAGNA",
                        "operator": "EQ",
                        "value": 2,
                    },
                    {
                        "planet": "SU",
                        "attribute": "RELATIVE_HOUSE",
                        "reference": "SA",
                        "operator": "NOT_IN",
                        "value": [3, 7, 10],
                    },
                ]
            },
            outcomes=[
                _outcome(
                    "V10B-OTHER-CANCEL-C04",
                    1,
                    domain="wealth",
                    event="sun_in_2nd_without_saturn_aspect",
                    direction="SUPPORT",
                    en=(
                        "When the Sun occupies the 2nd house free from Saturn's full aspect "
                        "(3rd, 7th, or 10th), traditional doctrine indicates wealth and recognition "
                        "rather than financial strain."
                    ),
                    hi=(
                        "जब द्वितीय भाव में स्थित सूर्य शनि की पूर्ण दृष्टि (3/7/10) से मुक्त हो, तो "
                        "शास्त्रीय मत से आर्थिक कठिनाई के स्थान पर समृद्धि और प्रतिष्ठा के संकेत "
                        "मिलते हैं।"
                    ),
                )
            ],
            source_notes="BPHS Ch. 42 v. 17-18: Sun in 2nd without Saturn's aspect yields riches/fame.",
        ),
        _cancellation_clause(
            "V10B-OTHER-CANCEL-C05",
            "BPHS-039-RAJA-YOGA",
            39,
            19,
            20,
            target_rule_or_condition="DUSTHANA_LORD_AFFLICTION",
            affected_planet="LORD_01",
            affected_house=1,
            extent="PARTIAL",
            remaining_adverse_conditions=[
                "Requires Lagna lord to be in own or exaltation sign and linked to Lagna.",
                "Does not eliminate dusthana themes completely.",
            ],
            conditions={
                "all": [
                    {
                        "planet": "LORD_01",
                        "attribute": "DIGNITY",
                        "operator": "IN",
                        "value": ["OWN", "EXALTED"],
                    },
                    {
                        "planet": "LORD_06",
                        "attribute": "DIGNITY",
                        "operator": "IN",
                        "value": ["DEBILITATED", "ENEMY"],
                    },
                    {
                        "planet": "LORD_08",
                        "attribute": "DIGNITY",
                        "operator": "IN",
                        "value": ["DEBILITATED", "ENEMY"],
                    },
                    {
                        "planet": "LORD_12",
                        "attribute": "DIGNITY",
                        "operator": "IN",
                        "value": ["DEBILITATED", "ENEMY"],
                    },
                ]
            },
            outcomes=[
                _outcome(
                    "V10B-OTHER-CANCEL-C05",
                    1,
                    domain="career",
                    event="viparita_style_dusthana_weakness_reversal",
                    direction="SUPPORT",
                    en=(
                        "Traditionally forms a Viparita-style protective Raja Yoga when the 6th, "
                        "8th, and 12th lords are weak (debilitated/enemy/combust) while a strong "
                        "Lagna lord in own or exaltation sign supports the Lagna."
                    ),
                    hi=(
                        "परंपरागत रूप से जब षष्ठेश, अष्टमेश और द्वादशेश कमजोर (नीच/शत्रु/अस्त) हों "
                        "और स्वराशि या उच्च राशिस्थ लग्नेश लग्न को बल दे, तो विपरीत-सदृश राजयोग का "
                        "सुरक्षात्मक फल मिलता है।"
                    ),
                )
            ],
            source_notes=(
                "BPHS Ch. 39 v. 19-20: 6/8/12 lords in fall, inimical sign, or combustion while "
                "Lagna lord in own/exaltation aspects Lagna."
            ),
            ambiguities=["Requires LORD_01/06/08/12 runtime resolution in evaluator."],
        ),
        _cancellation_clause(
            "V10B-OTHER-CANCEL-C06",
            "BPHS-039-RAJA-YOGA",
            39,
            29,
            31,
            target_rule_or_condition="DEBILITATED_PLANET_IN_3_6_8_11",
            affected_planet=None,
            affected_house=1,
            extent="PARTIAL",
            remaining_adverse_conditions=[
                "Requires the debilitated planet to cast a full aspect on the Lagna.",
                "Other adverse indicators for the planet's own karakatvas may remain.",
            ],
            conditions=None,
            outcomes=[
                _outcome(
                    "V10B-OTHER-CANCEL-C06",
                    1,
                    domain="career",
                    event="debilitated_dusthana_upachaya_aspect_lagna",
                    direction="SUPPORT",
                    en=(
                        "Traditionally mitigates debilitation and supports elevation when a "
                        "debilitated planet placed in the 3rd, 6th, 8th, or 11th house aspects "
                        "the Lagna."
                    ),
                    hi=(
                        "परंपरागत रूप से जब 3, 6, 8 या 11वें भाव में स्थित नीच ग्रह लग्न पर दृष्टि "
                        "डाले, तो नीचत्व का प्रभाव शांत होकर उन्नति के संकेत माने जाते हैं।"
                    ),
                )
            ],
            source_notes=(
                "BPHS Ch. 39 v. 29-31: debilitated planet in 6th/8th/3rd/11th aspecting Lagna."
            ),
            ambiguities=["Requires house-level aspect check on Lagna from arbitrary graha."],
        ),
        _cancellation_clause(
            "V10B-OTHER-CANCEL-C07",
            "BPHS-048-DASHA-MITIGATION",
            48,
            14,
            17,
            target_rule_or_condition="DUSTHANA_LORD_DASHA_ADVERSITY",
            affected_planet="LORD_06",
            affected_house=None,
            extent="PARTIAL",
            remaining_adverse_conditions=[
                "Mitigates dasha adversity of 6th/8th/12th lords; natal house themes remain.",
            ],
            conditions={
                "any": [
                    {
                        "planet": dusthana_lord,
                        "attribute": "CONJUNCT_HOUSE_LORD",
                        "house": trikona,
                        "operator": "EQ",
                        "value": True,
                    }
                    for dusthana_lord in ("LORD_06", "LORD_08", "LORD_12")
                    for trikona in (5, 9)
                ]
            },
            outcomes=[
                _outcome(
                    "V10B-OTHER-CANCEL-C07",
                    1,
                    domain="general",
                    event="dusthana_dasha_mitigated_by_trikona_lord",
                    direction="SUPPORT",
                    en=(
                        "Traditionally turns the dasha of a 6th, 8th, or 12th lord more favourable "
                        "when it associates with a trikona lord (5th or 9th)."
                    ),
                    hi=(
                        "परंपरागत रूप से जब षष्ठेश, अष्टमेश या द्वादशेश का त्रिकोणेश (पंचमेश या "
                        "नवमेश) से संयोग हो, तो उसकी दशा अधिक अनुकूल मानी जाती है।"
                    ),
                )
            ],
            source_notes=(
                "BPHS Ch. 48 v. 14-17: dasha of 6th, 8th, or 12th lord becomes favourable when "
                "associated with a trikona lord."
            ),
            ambiguities=["Requires LORD_06/LORD_08/LORD_12 runtime resolution in evaluator."],
        ),
        _cancellation_clause(
            "V10B-OTHER-CANCEL-C08",
            "BPHS-012-LAGNA-RELIEF",
            12,
            1,
            2,
            target_rule_or_condition="BPHS-012-AFFLICTED-LAGNA-LORD",
            affected_planet=None,
            affected_house=1,
            extent="PARTIAL",
            remaining_adverse_conditions=[
                "Does not replace professional medical advice or guarantee health outcomes.",
                "Strength and affliction of the benefic itself remain relevant.",
            ],
            conditions={
                "any": [
                    {
                        "planet": pid,
                        "attribute": "HOUSE",
                        "reference": "LAGNA",
                        "operator": "IN",
                        "value": [1, 4, 5, 7, 9, 10],
                    }
                    for pid in ("JU", "VE", "ME")
                ]
            },
            outcomes=[
                _outcome(
                    "V10B-OTHER-CANCEL-C08",
                    1,
                    domain="health",
                    event="health_strain_mitigated_by_benefic_kendra_trikona",
                    direction="SUPPORT",
                    en=(
                        "Traditionally serves as a supportive counterbalance against vitality "
                        "strain when a natural benefic (Jupiter, Venus, or Mercury) occupies a "
                        "kendra or trikona from the Lagna."
                    ),
                    hi=(
                        "परंपरागत रूप से जब कोई शुभ ग्रह (गुरु, शुक्र या बुध) लग्न से केंद्र या "
                        "त्रिकोण भाव में स्थित हो, तो शारीरिक अस्वस्थता संबंधी तनाव में सहायक "
                        "संतुलन माना जाता है।"
                    ),
                )
            ],
            source_notes=(
                "BPHS Ch. 12 v. 1-2: a benefic in Lagna's angle or trine is a powerful remedy "
                "for health-related difficulties. Deterministic wording softened for safety."
            ),
        ),
    ]
    return {
        "meta": {
            "domain_group": "CANCELLATIONS",
            "module": "other_cancellations",
            "source": _source(37, 11, 13),
        },
        "clauses": clauses,
    }


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main() -> None:
    outputs = {
        YOGAS_DIR / "daridra_yogas.json": build_daridra_yogas(),
        CANCELLATIONS_DIR / "neecha_bhanga.json": build_neecha_bhanga(),
        CANCELLATIONS_DIR / "arishta_bhanga.json": build_arishta_bhanga(),
        CANCELLATIONS_DIR / "other_cancellations.json": build_other_cancellations(),
    }
    for path, payload in outputs.items():
        _write_json(path, payload)
        clauses = payload["clauses"]
        outcomes = sum(len(c["outcomes"]) for c in clauses)
        print(f"Wrote {path.relative_to(ROOT)}: {len(clauses)} clauses, {outcomes} outcomes")


if __name__ == "__main__":
    main()
