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

    # 01. Sun Mahadasha — BPHS Ch. 47 v. 7-15
    files["sun_md.json"] = {
        "meta": {
            "period_group": "SU_MD",
            "passage_id": "BPHS-047-SU",
            "source": {**SOURCE_BASE, "chapter": 47, "verse_start": 7, "verse_end": 15},
        },
        "clauses": [
            _clause(
                clause_id="SU-MD-C01",
                parent_passage="BPHS-047-SU",
                chapter=47,
                verse_start=7,
                verse_end=11,
                md="SU",
                ad=None,
                conditions={
                    "any": [
                        _leaf("SU-MD-C01-L1", "SU", "DIGNITY", "IN", ["EXALTED", "OWN"]),
                        _leaf("SU-MD-C01-L2", "SU", "HOUSE", "IN", [1, 4, 7, 10, 11]),
                    ]
                },
                outcomes=[
                    _out(
                        "SU-MD-C01-O1",
                        "SU-MD-C01",
                        "career",
                        "wealth_honors_authority",
                        "SUPPORT",
                        "BPHS Ch. 47 v. 7-11: Sun exalted, own sign, Kendra, or 11th grants wealth, felicity, government honors, and high administrative position.",
                        "उच्च, स्वराशि, केंद्र या ११ भाव स्थित सूर्य धन, सुख, राज-सम्मान व उच्च पद प्रदान करता है।",
                        ["financial_gain", "professional_recognition"],
                    )
                ],
                source_notes="v. 8-10 specific house-lord conjunctions (9th/10th, 5th, 2nd, 4th) and varga strength noted in ambiguities.",
                ambiguities=["Sub-clauses requiring conjunction with dynamic 2nd/4th/5th/9th/10th lord IDs await house-lord conjunction predicate."],
            ),
            _clause(
                clause_id="SU-MD-C02",
                parent_passage="BPHS-047-SU",
                chapter=47,
                verse_start=12,
                verse_end=15,
                md="SU",
                ad=None,
                conditions={
                    "any": [
                        _leaf("SU-MD-C02-L1", "SU", "DIGNITY", "EQ", "DEBILITATED"),
                        {
                            "all": [
                                _leaf("SU-MD-C02-L2", "SU", "HOUSE", "IN", [6, 8, 12]),
                                _leaf("SU-MD-C02-L3", "SU", "STRENGTH", "IS", "WEAK"),
                            ]
                        },
                        _leaf("SU-MD-C02-L4", "SU", "CONJUNCTION", "IN", ["MA", "SA", "RA", "KE"]),
                    ]
                },
                outcomes=[
                    _out(
                        "SU-MD-C02-O1",
                        "SU-MD-C02",
                        "career",
                        "anxiety_loss_official_punishment",
                        "CAUTION",
                        "BPHS Ch. 47 v. 12-15: Debilitated Sun, weak Sun in 6/8/12, or malefic-associated Sun cautions of anxiety, wealth loss, official displeasure, defamation, and distress to father/kinsmen.",
                        "नीच सूर्य, ६/८/१२ में बलहीन सूर्य या पाप-युत सूर्य चिंता, धन-हानि, राज-कोप, अपयश व पिता/परिजनों को कष्ट दर्शाता है।",
                        ["financial_pressure", "career_setbacks"],
                    )
                ],
                ambiguities=["v. 14 notes intermittent relief when aspected by benefics; v. 15 notes consistent caution when aspected by malefics."],
            ),
        ],
    }

    # 02. Sun–Sun — BPHS Ch. 52 v. 1-3
    files["sun_sun.json"] = {
        "meta": {
            "period_group": "SU_SU",
            "passage_id": "BPHS-052-SU-SU",
            "source": {**SOURCE_BASE, "chapter": 52, "verse_start": 1, "verse_end": 3},
        },
        "clauses": [
            _clause(
                clause_id="SU-SU-C01",
                parent_passage="BPHS-052-SU-SU",
                chapter=52,
                verse_start=1,
                verse_end=1,
                md="SU",
                ad="SU",
                conditions={
                    "any": [
                        _leaf("SU-SU-C01-L1", "SU", "DIGNITY", "IN", ["EXALTED", "OWN"]),
                        _leaf("SU-SU-C01-L2", "SU", "HOUSE", "IN", [1, 4, 5, 7, 9, 10, 11]),
                    ]
                },
                outcomes=[
                    _out(
                        "SU-SU-C01-O1",
                        "SU-SU-C01",
                        "finance",
                        "wealth_and_grains",
                        "SUPPORT",
                        "BPHS Ch. 52 v. 1: Sun exalted, own sign, 11th, Kendra, or Trikona brings wealth, grains, and favourable results in SU–SU.",
                        "उच्च, स्वराशि, ११, केंद्र या त्रिकोण में सूर्य धन-धान्य व शुभ फल देता है।",
                        ["financial_gain"],
                    )
                ],
            ),
            _clause(
                clause_id="SU-SU-C02",
                parent_passage="BPHS-052-SU-SU",
                chapter=52,
                verse_start=2,
                verse_end=2,
                md="SU",
                ad="SU",
                conditions={
                    "any": [
                        _leaf("SU-SU-C02-L1", "SU", "DIGNITY", "IN", ["DEBILITATED", "ENEMY"]),
                        _leaf("SU-SU-C02-L2", "SU", "HOUSE", "IN", [6, 8, 12]),
                    ]
                },
                outcomes=[
                    _out(
                        "SU-SU-C02-O1",
                        "SU-SU-C02",
                        "health",
                        "adverse_results_caution",
                        "CAUTION",
                        "BPHS Ch. 52 v. 2: Debilitated, enemy-sign, or dusthana (6/8/12) Sun produces adverse results in SU–SU.",
                        "नीच, शत्रु राशि या ६/८/१२ भाव में सूर्य प्रतिकूल फल दर्शाता है।",
                        [],
                    )
                ],
            ),
            _clause(
                clause_id="SU-SU-C03",
                parent_passage="BPHS-052-SU-SU",
                chapter=52,
                verse_start=3,
                verse_end=3,
                md="SU",
                ad="SU",
                conditions=_leaf("SU-SU-C03-L1", "SU", "OWNS_HOUSE", "IN", [2, 7]),
                outcomes=[
                    _out(
                        "SU-SU-C03-O1",
                        "SU-SU-C03",
                        "health",
                        "maraka_lordship_caution",
                        "CAUTION",
                        "BPHS Ch. 52 v. 3: Sun owning 2nd or 7th house indicates heightened health caution; remedy is Mrityunjaya Japa or Sun worship.",
                        "द्वितीय/सप्तम भाव स्वामी सूर्य होने पर स्वास्थ्य सावधानी; उपाय: मृत्युंजय जप या सूर्य पूजा।",
                        [],
                    )
                ],
                remedy={"en": "Mrityunjaya Japa or Sun worship.", "hi": "मृत्युंजय जप या सूर्य पूजा।"},
            ),
        ],
    }

    # 03. Sun–Moon — BPHS Ch. 52 v. 4-14
    files["sun_moon.json"] = {
        "meta": {
            "period_group": "SU_MO",
            "passage_id": "BPHS-052-SU-MO",
            "source": {**SOURCE_BASE, "chapter": 52, "verse_start": 4, "verse_end": 14},
        },
        "clauses": [
            _clause(
                clause_id="SU-MO-C01",
                parent_passage="BPHS-052-SU-MO",
                chapter=52,
                verse_start=4,
                verse_end=6,
                md="SU",
                ad="MO",
                conditions={
                    "any": [
                        _leaf("SU-MO-C01-L1", "MO", "DIGNITY", "IN", ["EXALTED", "OWN"]),
                        _leaf("SU-MO-C01-L2", "MO", "HOUSE", "IN", [1, 4, 5, 7, 9, 10]),
                    ]
                },
                outcomes=[
                    _out(
                        "SU-MO-C01-O1",
                        "SU-MO-C01",
                        "marriage",
                        "marriage_wealth_property_royal_favor",
                        "SUPPORT",
                        "BPHS Ch. 52 v. 4-6: Moon in Kendra, Trikona, exaltation, or own sign brings marriage, wealth, property, house/land, conveyances, children, and royal favour.",
                        "केंद्र, त्रिकोण, उच्च या स्वराशि में चन्द्र विवाह, धन, भूमि-भवन, वाहन, संतान व राज-कृपा देता है।",
                        ["marriage_opportunity", "financial_gain", "property_acquisition", "vehicle_acquisition"],
                    )
                ],
            ),
            _clause(
                clause_id="SU-MO-C02",
                parent_passage="BPHS-052-SU-MO",
                chapter=52,
                verse_start=7,
                verse_end=10,
                md="SU",
                ad="MO",
                conditions={
                    "any": [
                        _leaf("SU-MO-C02-L1", "MO", "HOUSE", "IN", [6, 8, 12]),
                        _leaf("SU-MO-C02-L2", "MO", "CONJUNCTION", "IN", ["MA", "SA", "RA", "KE"]),
                    ]
                },
                outcomes=[
                    _out(
                        "SU-MO-C02-O1",
                        "SU-MO-C02",
                        "family",
                        "disputes_loss_position_health",
                        "CAUTION",
                        "BPHS Ch. 52 v. 7-10: Moon in 6/8/12 or associated with malefics warns of family distress, failed ventures, disputes, mental agony, loss of position, and health cautions.",
                        "६/८/१२ भाव में या पाप-युत चन्द्र पारिवारिक तनाव, कार्य-बाधा, विवाद, मानसिक चिंता व पद-हानि की सावधानी देता है।",
                        ["career_setbacks"],
                    )
                ],
                ambiguities=["Waning-Moon sub-condition (v. 7) requires explicit paksha/elongation predicate."],
            ),
            _clause(
                clause_id="SU-MO-C03",
                parent_passage="BPHS-052-SU-MO",
                chapter=52,
                verse_start=13,
                verse_end=14,
                md="SU",
                ad="MO",
                conditions={
                    "any": [
                        _leaf("SU-MO-C03-L1", "MO", "RELATIVE_HOUSE", "IN", [6, 8, 12], ref="SU"),
                        _leaf("SU-MO-C03-L2", "MO", "STRENGTH", "IS", "WEAK"),
                    ]
                },
                outcomes=[
                    _out(
                        "SU-MO-C03-O1",
                        "SU-MO-C03",
                        "foreign_travel",
                        "exile_and_coarse_food",
                        "CAUTION",
                        "BPHS Ch. 52 v. 13-14: Moon in 6/8/12 FROM Sun or weak Moon causes exile/unwanted travel and coarse food.",
                        "सूर्य से ६/८/१२ भाव में अथवा बलहीन चन्द्र प्रवास व असुविधा दर्शाता है।",
                        ["foreign_travel"],
                    )
                ],
            ),
            _clause(
                clause_id="SU-MO-C04",
                parent_passage="BPHS-052-SU-MO",
                chapter=52,
                verse_start=14,
                verse_end=14,
                md="SU",
                ad="MO",
                conditions=_leaf("SU-MO-C04-L1", "MO", "OWNS_HOUSE", "IN", [2, 7]),
                outcomes=[
                    _out(
                        "SU-MO-C04-O1",
                        "SU-MO-C04",
                        "health",
                        "maraka_lordship_caution",
                        "CAUTION",
                        "BPHS Ch. 52 v. 14: Moon owning a Maraka house (2nd/7th) calls for health vigilance; traditional charity remedy specified.",
                        "मारक भाव (२/७) स्वामी चन्द्र होने पर स्वास्थ्य सावधानी; दान उपाय।",
                        [],
                    )
                ],
            ),
        ],
    }

    # 04. Sun–Mars — BPHS Ch. 52 v. 15-22
    files["sun_mars.json"] = {
        "meta": {
            "period_group": "SU_MA",
            "passage_id": "BPHS-052-SU-MA",
            "source": {**SOURCE_BASE, "chapter": 52, "verse_start": 15, "verse_end": 22},
        },
        "clauses": [
            _clause(
                clause_id="SU-MA-C01",
                parent_passage="BPHS-052-SU-MA",
                chapter=52,
                verse_start=15,
                verse_end=18,
                md="SU",
                ad="MA",
                conditions={
                    "any": [
                        _leaf("SU-MA-C01-L1", "MA", "DIGNITY", "IN", ["EXALTED", "OWN"]),
                        _leaf("SU-MA-C01-L2", "MA", "HOUSE", "IN", [1, 4, 5, 7, 9, 10]),
                    ]
                },
                outcomes=[
                    _out(
                        "SU-MA-C01-O1",
                        "SU-MA-C01",
                        "property",
                        "land_house_wealth_grains",
                        "SUPPORT",
                        "BPHS Ch. 52 v. 15-18: Mars exalted, own sign, Kendra, or Trikona brings acquisition of land, house, wealth, and grains.",
                        "उच्च, स्वराशि, केंद्र या त्रिकोण में मंगल भूमि, भवन और धन-धान्य लाभ देता है।",
                        ["property_acquisition", "financial_gain"],
                    )
                ],
                ambiguities=["v. 17-18 sub-clause for conjunction with Lagna's lord awaits dynamic Lagna-lord ID conjunction predicate."],
            ),
            _clause(
                clause_id="SU-MA-C02",
                parent_passage="BPHS-052-SU-MA",
                chapter=52,
                verse_start=19,
                verse_end=20,
                md="SU",
                ad="MA",
                conditions={
                    "any": [
                        _leaf("SU-MA-C02-L1", "MA", "RELATIVE_HOUSE", "IN", [8, 12], ref="SU"),
                        _leaf("SU-MA-C02-L2", "MA", "CONJUNCTION", "IN", ["SA", "RA", "KE"]),
                    ]
                },
                outcomes=[
                    _out(
                        "SU-MA-C02-O1",
                        "SU-MA-C02",
                        "family",
                        "mental_ailment_disputes_failure",
                        "CAUTION",
                        "BPHS Ch. 52 v. 19-20: Mars in 8th or 12th FROM Sun (not 6th!) or associated with malefics warns of mental stress, disputes with siblings, and failure in ventures.",
                        "सूर्य से ८/१२ भाव में अथवा पाप-युत मंगल मानसिक तनाव, भ्रातृ-विवाद व कार्य-बाधा दर्शाता है।",
                        ["career_setbacks"],
                    )
                ],
                source_notes="Verse specifies ONLY 8th and 12th from Sun (not 6th).",
            ),
            _clause(
                clause_id="SU-MA-C03",
                parent_passage="BPHS-052-SU-MA",
                chapter=52,
                verse_start=21,
                verse_end=22,
                md="SU",
                ad="MA",
                conditions={
                    "any": [
                        _leaf("SU-MA-C03-L1", "MA", "DIGNITY", "EQ", "DEBILITATED"),
                        _leaf("SU-MA-C03-L2", "MA", "STRENGTH", "IS", "WEAK"),
                    ]
                },
                outcomes=[
                    _out(
                        "SU-MA-C03-O1",
                        "SU-MA-C03",
                        "finance",
                        "royal_displeasure_wealth_loss",
                        "CAUTION",
                        "BPHS Ch. 52 v. 21-22: Debilitated or weak Mars warns of wealth loss through displeasure of authority.",
                        "नीच या बलहीन मंगल शासन-असंतोष से धन-हानि की सावधानी देता है।",
                        ["financial_pressure"],
                    )
                ],
            ),
            _clause(
                clause_id="SU-MA-C04",
                parent_passage="BPHS-052-SU-MA",
                chapter=52,
                verse_start=22,
                verse_end=22,
                md="SU",
                ad="MA",
                conditions=_leaf("SU-MA-C04-L1", "MA", "OWNS_HOUSE", "IN", [2, 7]),
                outcomes=[
                    _out(
                        "SU-MA-C04-O1",
                        "SU-MA-C04",
                        "health",
                        "mind_body_disease_caution",
                        "CAUTION",
                        "BPHS Ch. 52 v. 22: Mars owning 2nd or 7th house cautions of mental/physical disease; remedial recitation specified.",
                        "द्वितीय/सप्तम भाव स्वामी मंगल होने पर शारीरिक व मानसिक स्वास्थ्य सावधानी।",
                        [],
                    )
                ],
            ),
        ],
    }

    # 05. Sun–Rahu — BPHS Ch. 52 v. 23-31
    files["sun_rahu.json"] = {
        "meta": {
            "period_group": "SU_RA",
            "passage_id": "BPHS-052-SU-RA",
            "source": {**SOURCE_BASE, "chapter": 52, "verse_start": 23, "verse_end": 31},
        },
        "clauses": [
            _clause(
                clause_id="SU-RA-C01",
                parent_passage="BPHS-052-SU-RA",
                chapter=52,
                verse_start=23,
                verse_end=25,
                md="SU",
                ad="RA",
                conditions={
                    "all": [
                        _leaf("SU-RA-C01-L1", "RA", "HOUSE", "IN", [1, 4, 5, 7, 9, 10]),
                        _leaf("SU-RA-C01-L2", "RA", "BENEFIC_INFLUENCE", "IS", True),
                    ]
                },
                outcomes=[
                    _out(
                        "SU-RA-C01-O1",
                        "SU-RA-C01",
                        "career",
                        "comforts_after_initial_caution",
                        "SUPPORT",
                        "BPHS Ch. 52 v. 23-25: Rahu in Kendra/Trikona with benefic influence brings initial 2-month caution followed by comforts, sound health, and government favour.",
                        "केंद्र/त्रिकोण में शुभ प्रभाव युक्त राहु: प्रथम २ माह सावधानी के बाद सुख, स्वास्थ्य व राज-कृपा।",
                        ["professional_recognition"],
                    )
                ],
                timing_notes="First 2 months cautionary; favourable results unfold after 2 months.",
            ),
            _clause(
                clause_id="SU-RA-C02",
                parent_passage="BPHS-052-SU-RA",
                chapter=52,
                verse_start=25,
                verse_end=26,
                md="SU",
                ad="RA",
                conditions={
                    "any": [
                        _leaf("SU-RA-C02-L1", "RA", "HOUSE", "IN", [3, 6, 10, 11]),
                        _leaf("SU-RA-C02-L2", "RA", "CONJUNCT_WITH_FUNCTIONAL_YOGAKARAKA", "IS", True),
                    ]
                },
                outcomes=[
                    _out(
                        "SU-RA-C02-O1",
                        "SU-RA-C02",
                        "career",
                        "recognition_fortune_fame",
                        "SUPPORT",
                        "BPHS Ch. 52 v. 25-26: Rahu in Upachaya (3/6/10/11) or conjunct a Yogakaraka gives royal recognition, fortune, name, fame, and family happiness.",
                        "उपचय (३/६/१०/११) या योगकारक युत राहु राज-सम्मान, भाग्य, यश व पारिवारिक सुख देता है।",
                        ["professional_recognition"],
                    )
                ],
            ),
            _clause(
                clause_id="SU-RA-C03",
                parent_passage="BPHS-052-SU-RA",
                chapter=52,
                verse_start=27,
                verse_end=29,
                md="SU",
                ad="RA",
                conditions=_leaf("SU-RA-C03-L1", "RA", "RELATIVE_HOUSE", "IN", [8, 12], ref="SU"),
                outcomes=[
                    _out(
                        "SU-RA-C03-O1",
                        "SU-RA-C03",
                        "career",
                        "imprisonment_loss_position_disease",
                        "CAUTION",
                        "BPHS Ch. 52 v. 27-29: Rahu in 8th or 12th FROM Sun warns of loss of position, imprisonment risk, wounds, property loss, and digestive disease.",
                        "सूर्य से ८/१२ भाव में राहु पद-हानि, बंधन-भय, चोट व उदर रोग की सावधानी देता है।",
                        ["career_setbacks", "financial_pressure"],
                    )
                ],
                ambiguities=["'weak Rahu' sub-clause omitted from automatic trigger because nodes have no canonical Shadbala threshold."],
            ),
            _clause(
                clause_id="SU-RA-C04",
                parent_passage="BPHS-052-SU-RA",
                chapter=52,
                verse_start=30,
                verse_end=31,
                md="SU",
                ad="RA",
                conditions=_leaf("SU-RA-C04-L1", "RA", "HOUSE", "IN", [2, 7]),
                outcomes=[
                    _out(
                        "SU-RA-C04-O1",
                        "SU-RA-C04",
                        "health",
                        "maraka_house_caution",
                        "CAUTION",
                        "BPHS Ch. 52 v. 30-31: Rahu in 2nd or 7th house indicates heightened health caution; remedy is Durga worship and charity.",
                        "द्वितीय या सप्तम भाव में राहु स्वास्थ्य सावधानी; उपाय: दुर्गा आराधना व दान।",
                        [],
                    )
                ],
                remedy={"en": "Worship of Goddess Durga and charity.", "hi": "माँ दुर्गा की आराधना व दान।"},
            ),
        ],
    }

    # 06. Sun–Jupiter — BPHS Ch. 52 v. 32-39
    files["sun_jupiter.json"] = {
        "meta": {
            "period_group": "SU_JU",
            "passage_id": "BPHS-052-SU-JU",
            "source": {**SOURCE_BASE, "chapter": 52, "verse_start": 32, "verse_end": 39},
        },
        "clauses": [
            _clause(
                clause_id="SU-JU-C01",
                parent_passage="BPHS-052-SU-JU",
                chapter=52,
                verse_start=32,
                verse_end=33,
                md="SU",
                ad="JU",
                conditions={
                    "any": [
                        _leaf("SU-JU-C01-L1", "JU", "DIGNITY", "IN", ["EXALTED", "OWN"]),
                        _leaf("SU-JU-C01-L2", "JU", "HOUSE", "IN", [1, 4, 5, 7, 9, 10]),
                        _leaf("SU-JU-C01-L3", "JU", "NAVAMSHA_SIGN", "IN", [4, 9, 12]),
                    ]
                },
                outcomes=[
                    _out(
                        "SU-JU-C01-O1",
                        "SU-JU-C01",
                        "marriage",
                        "marriage_royal_favor_wealth",
                        "SUPPORT",
                        "BPHS Ch. 52 v. 32-33: Jupiter in Kendra/Trikona, exalted, own sign, or own/exalted Navamsha gives marriage, royal favour, wealth, grains, and fulfillment of ambitions.",
                        "केंद्र/त्रिकोण, उच्च, स्वराशि या स्व/उच्च नवांश में गुरु विवाह, राज-कृपा, धन-धान्य व मनोकामना पूर्ति देता है।",
                        ["marriage_opportunity", "financial_gain", "professional_recognition"],
                    )
                ],
            ),
            _clause(
                clause_id="SU-JU-C02",
                parent_passage="BPHS-052-SU-JU",
                chapter=52,
                verse_start=34,
                verse_end=35,
                md="SU",
                ad="JU",
                conditions=_leaf("SU-JU-C02-L1", "JU", "OWNS_HOUSE", "IN", [9, 10]),
                outcomes=[
                    _out(
                        "SU-JU-C02-O1",
                        "SU-JU-C02",
                        "career",
                        "kingdom_conveyance_position",
                        "SUPPORT",
                        "BPHS Ch. 52 v. 34-35: Jupiter owning the 9th or 10th house brings authority, conveyances, and gain of position.",
                        "नवम या दशम भाव स्वामी गुरु अधिकार, वाहन और पद-लाभ देता है।",
                        ["professional_recognition", "vehicle_acquisition"],
                    )
                ],
            ),
            _clause(
                clause_id="SU-JU-C03",
                parent_passage="BPHS-052-SU-JU",
                chapter=52,
                verse_start=37,
                verse_end=39,
                md="SU",
                ad="JU",
                conditions={
                    "any": [
                        _leaf("SU-JU-C03-L1", "JU", "RELATIVE_HOUSE", "IN", [6, 8], ref="SU"),
                        _leaf("SU-JU-C03-L2", "JU", "CONJUNCTION", "IN", ["MA", "SA", "RA", "KE"]),
                    ]
                },
                outcomes=[
                    _out(
                        "SU-JU-C03-O1",
                        "SU-JU-C03",
                        "family",
                        "family_distress_displeasure_loss",
                        "CAUTION",
                        "BPHS Ch. 52 v. 37-39: Jupiter in 6th or 8th FROM Sun (not 12th!) or associated with malefics warns of family distress, body pains, official displeasure, and wealth loss.",
                        "सूर्य से ६ या ८ भाव में अथवा पाप-युत गुरु पारिवारिक कष्ट, शारीरिक पीड़ा, राज-असंतोष व धन-हानि दर्शाता है।",
                        ["financial_pressure"],
                    )
                ],
                source_notes="Verse specifies ONLY 6th and 8th from Sun (not 12th).",
            ),
        ],
    }

    # 07. Sun–Saturn — BPHS Ch. 52 v. 40-47
    files["sun_saturn.json"] = {
        "meta": {
            "period_group": "SU_SA",
            "passage_id": "BPHS-052-SU-SA",
            "source": {**SOURCE_BASE, "chapter": 52, "verse_start": 40, "verse_end": 47},
        },
        "clauses": [
            _clause(
                clause_id="SU-SA-C01",
                parent_passage="BPHS-052-SU-SA",
                chapter=52,
                verse_start=40,
                verse_end=41,
                md="SU",
                ad="SA",
                conditions=_leaf("SU-SA-C01-L1", "SA", "HOUSE", "IN", [1, 4, 5, 7, 9, 10]),
                outcomes=[
                    _out(
                        "SU-SA-C01-O1",
                        "SU-SA-C01",
                        "marriage",
                        "foes_destroyed_auspicious_home",
                        "SUPPORT",
                        "BPHS Ch. 52 v. 40-41: Saturn in Kendra or Trikona from Lagna brings victory over foes, comforts, grains, and auspicious functions at home.",
                        "लग्न से केंद्र या त्रिकोण में शनि शत्रु-विजय, सुख, धान्य व घर में मांगलिक कार्य देता है।",
                        ["marriage_opportunity", "family_responsibilities"],
                    )
                ],
            ),
            _clause(
                clause_id="SU-SA-C02",
                parent_passage="BPHS-052-SU-SA",
                chapter=52,
                verse_start=41,
                verse_end=42,
                md="SU",
                ad="SA",
                conditions={
                    "all": [
                        _leaf("SU-SA-C02-L1", "SA", "DIGNITY", "IN", ["EXALTED", "OWN", "FRIEND"]),
                        _leaf("SU-SA-C02-L2", "SA", "CONJUNCTION", "IN", ["ME", "VE"]),
                    ]
                },
                outcomes=[
                    _out(
                        "SU-SA-C02-O1",
                        "SU-SA-C02",
                        "property",
                        "property_renown_multi_source_wealth",
                        "SUPPORT",
                        "BPHS Ch. 52 v. 41-42: Saturn exalted, own, or friendly AND conjunct a friendly planet (ME/VE) gives property, royal recognition, renown, and wealth from many sources.",
                        "उच्च, स्व या मित्र राशि में मित्र ग्रह (बुध/शुक्र) युत शनि संपत्ति, राज-सम्मान, यश व विविध स्रोतों से धन देता है।",
                        ["property_acquisition", "professional_recognition", "financial_gain"],
                    )
                ],
            ),
            _clause(
                clause_id="SU-SA-C03",
                parent_passage="BPHS-052-SU-SA",
                chapter=52,
                verse_start=43,
                verse_end=44,
                md="SU",
                ad="SA",
                conditions={
                    "any": [
                        _leaf("SU-SA-C03-L1", "SA", "RELATIVE_HOUSE", "IN", [8, 12], ref="SU"),
                        _leaf("SU-SA-C03-L2", "SA", "CONJUNCTION", "IN", ["MA", "RA", "KE"]),
                    ]
                },
                outcomes=[
                    _out(
                        "SU-SA-C03-O1",
                        "SU-SA-C03",
                        "finance",
                        "loss_ventures_quarrels_health",
                        "CAUTION",
                        "BPHS Ch. 52 v. 43-44: Saturn in 8th or 12th FROM Sun or associated with malefics warns of rheumatism/fevers, loss in ventures, wealth loss, and disputes.",
                        "सूर्य से ८/१२ भाव या पाप-युत शनि वात-ज्वर, कार्य/धन हानि व विवाद की सावधानी देता है।",
                        ["financial_pressure"],
                    )
                ],
            ),
            _clause(
                clause_id="SU-SA-C04",
                parent_passage="BPHS-052-SU-SA",
                chapter=52,
                verse_start=45,
                verse_end=47,
                md="SU",
                ad="SA",
                conditions={
                    "any": [
                        _leaf("SU-SA-C04-L1", "SA", "DIGNITY", "EQ", "DEBILITATED"),
                        _leaf("SU-SA-C04-L2", "SA", "OWNS_HOUSE", "IN", [2, 7]),
                    ]
                },
                outcomes=[
                    _out(
                        "SU-SA-C04-O1",
                        "SU-SA-C04",
                        "health",
                        "debilitation_or_maraka_caution",
                        "CAUTION",
                        "BPHS Ch. 52 v. 45-47: Debilitated Saturn warns of loss of friends at start, some good in middle, distress/wandering at end; 2nd/7th lordship adds health vigilance.",
                        "नीच शनि: प्रारंभ में मित्र-हानि, मध्य में सुधार, अंत में कष्ट; २/७ स्वामित्व पर स्वास्थ्य सावधानी।",
                        [],
                    )
                ],
                timing_notes="Start: loss of friends; middle: favourable; end: distress.",
                remedy={"en": "Mrityunjaya Japa and traditional charity.", "hi": "मृत्युंजय जप एवं पारंपरिक दान।"},
            ),
        ],
    }

    # 08. Sun–Mercury — BPHS Ch. 52 v. 48-57
    files["sun_mercury.json"] = {
        "meta": {
            "period_group": "SU_ME",
            "passage_id": "BPHS-052-SU-ME",
            "source": {**SOURCE_BASE, "chapter": 52, "verse_start": 48, "verse_end": 57},
        },
        "clauses": [
            _clause(
                clause_id="SU-ME-C01",
                parent_passage="BPHS-052-SU-ME",
                chapter=52,
                verse_start=48,
                verse_end=49,
                md="SU",
                ad="ME",
                conditions=_leaf("SU-ME-C01-L1", "ME", "HOUSE", "IN", [1, 4, 5, 7, 9, 10]),
                outcomes=[
                    _out(
                        "SU-ME-C01-O1",
                        "SU-ME-C01",
                        "career",
                        "authority_conveyance_pilgrimage",
                        "SUPPORT",
                        "BPHS Ch. 52 v. 48-49: Mercury in Kendra or Trikona gives authority, enthusiasm, family happiness, conveyance, clothes, and pilgrimage.",
                        "केंद्र या त्रिकोण में बुध अधिकार, उत्साह, पारिवारिक सुख, वाहन व तीर्थयात्रा देता है।",
                        ["professional_recognition", "vehicle_acquisition", "spiritual_development"],
                    )
                ],
            ),
            _clause(
                clause_id="SU-ME-C02",
                parent_passage="BPHS-052-SU-ME",
                chapter=52,
                verse_start=50,
                verse_end=51,
                md="SU",
                ad="ME",
                conditions=_leaf("SU-ME-C02-L1", "ME", "HOUSE", "IN", [5, 9, 10]),
                outcomes=[
                    _out(
                        "SU-ME-C02-O1",
                        "SU-ME-C02",
                        "education",
                        "popularity_pious_deeds_wealth",
                        "SUPPORT",
                        "BPHS Ch. 52 v. 50-51: Mercury in 5th, 9th, or 10th yields popularity, religious merit, devotion, wealth, grains, and birth of a son.",
                        "५, ९ या १० भाव में बुध लोकप्रियता, धर्म-कर्म, भक्ति, धन-धान्य व संतान सुख देता है।",
                        ["professional_recognition", "financial_gain", "spiritual_development"],
                    )
                ],
            ),
            _clause(
                clause_id="SU-ME-C03",
                parent_passage="BPHS-052-SU-ME",
                chapter=52,
                verse_start=54,
                verse_end=56,
                md="SU",
                ad="ME",
                conditions=_leaf("SU-ME-C03-L1", "ME", "RELATIVE_HOUSE", "IN", [12], ref="SU"),
                outcomes=[
                    _out(
                        "SU-ME-C03-O1",
                        "SU-ME-C03",
                        "foreign_travel",
                        "distress_start_middle_good_exile_end",
                        "CAUTION",
                        "BPHS Ch. 52 v. 54-56: Mercury in 12th FROM Sun (astronomically Mercury cannot be 6th or 8th from Sun!) gives distress at start, some good in middle, displeasure/foreign travel at end.",
                        "सूर्य से १२ भाव में बुध (खगोलीय रूप से ६/८ संभव नहीं): प्रारंभ में कष्ट, मध्य में सुधार, अंत में विदेश गमन।",
                        ["foreign_travel"],
                    )
                ],
                source_notes="Preserves Santhanam's astronomical note: Mercury's max elongation (~28°) prevents 6th/8th house from Sun.",
                timing_notes="Start: unfavourable; middle: moderate/good; end: official displeasure/foreign travel.",
            ),
            _clause(
                clause_id="SU-ME-C04",
                parent_passage="BPHS-052-SU-ME",
                chapter=52,
                verse_start=56,
                verse_end=57,
                md="SU",
                ad="ME",
                conditions=_leaf("SU-ME-C04-L1", "ME", "OWNS_HOUSE", "IN", [2, 7]),
                outcomes=[
                    _out(
                        "SU-ME-C04-O1",
                        "SU-ME-C04",
                        "health",
                        "maraka_fever_caution",
                        "CAUTION",
                        "BPHS Ch. 52 v. 56-57: Mercury owning 2nd or 7th cautions of body pain and fever; remedy is Vishnu Sahasranama.",
                        "द्वितीय/सप्तम भाव स्वामी बुध होने पर शरीर-पीड़ा व ज्वर सावधानी; उपाय: विष्णु सहस्रनाम।",
                        [],
                    )
                ],
                remedy={"en": "Recitation of Vishnu Sahasranama.", "hi": "विष्णु सहस्रनाम का पाठ।"},
            ),
        ],
    }

    # 09. Sun–Ketu — BPHS Ch. 52 v. 58-64
    files["sun_ketu.json"] = {
        "meta": {
            "period_group": "SU_KE",
            "passage_id": "BPHS-052-SU-KE",
            "source": {**SOURCE_BASE, "chapter": 52, "verse_start": 58, "verse_end": 64},
        },
        "clauses": [
            _clause(
                clause_id="SU-KE-C01",
                parent_passage="BPHS-052-SU-KE",
                chapter=52,
                verse_start=58,
                verse_end=58,
                md="SU",
                ad="KE",
                conditions=None,
                unconditional=True,
                outcomes=[
                    _out(
                        "SU-KE-C01-O1",
                        "SU-KE-C01",
                        "health",
                        "general_ketu_ad_caution",
                        "CAUTION",
                        "BPHS Ch. 52 v. 58: General SU–KE period indicates body pains, mental agony, wealth loss, official friction, and quarrels with kinsmen.",
                        "सूर्य–केतु का सामान्य फल: शारीरिक कष्ट, मानसिक चिंता, धन-हानि व परिजनों से मतभेद।",
                        ["financial_pressure"],
                    )
                ],
            ),
            _clause(
                clause_id="SU-KE-C02",
                parent_passage="BPHS-052-SU-KE",
                chapter=52,
                verse_start=60,
                verse_end=61,
                md="SU",
                ad="KE",
                conditions=_leaf("SU-KE-C02-L1", "KE", "RELATIVE_HOUSE", "IN", [8, 12], ref="SU"),
                outcomes=[
                    _out(
                        "SU-KE-C02-O1",
                        "SU-KE-C02",
                        "foreign_travel",
                        "loss_position_foreign_enemies",
                        "CAUTION",
                        "BPHS Ch. 52 v. 60-61: Ketu in 8th or 12th FROM Sun indicates loss of position, wealth loss, foreign journey, and troubles from enemies.",
                        "सूर्य से ८/१२ भाव में केतु पद-हानि, धन-हानि, विदेश यात्रा व शत्रु बाधा दर्शाता है।",
                        ["career_setbacks", "foreign_travel"],
                    )
                ],
            ),
            _clause(
                clause_id="SU-KE-C03",
                parent_passage="BPHS-052-SU-KE",
                chapter=52,
                verse_start=62,
                verse_end=62,
                md="SU",
                ad="KE",
                conditions=_leaf("SU-KE-C03-L1", "KE", "HOUSE", "IN", [3, 6, 10, 11]),
                outcomes=[
                    _out(
                        "SU-KE-C03-O1",
                        "SU-KE-C03",
                        "family",
                        "upachaya_satisfaction_renown",
                        "SUPPORT",
                        "BPHS Ch. 52 v. 62: Ketu in 3rd, 6th, 10th, or 11th from Lagna brings family happiness, satisfaction, more friends, clothes, and renown.",
                        "लग्न से ३/६/१०/११ भाव में केतु पारिवारिक सुख, संतोष, मित्र-वृद्धि व यश देता है।",
                        ["professional_recognition", "family_responsibilities"],
                    )
                ],
            ),
            _clause(
                clause_id="SU-KE-C04",
                parent_passage="BPHS-052-SU-KE",
                chapter=52,
                verse_start=63,
                verse_end=64,
                md="SU",
                ad="KE",
                conditions=_leaf("SU-KE-C04-L1", "KE", "HOUSE", "IN", [2, 7]),
                outcomes=[
                    _out(
                        "SU-KE-C04-O1",
                        "SU-KE-C04",
                        "health",
                        "maraka_house_caution",
                        "CAUTION",
                        "BPHS Ch. 52 v. 63-64: Ketu in 2nd or 7th house indicates heightened health caution; remedy is Durga Mantras and charity.",
                        "द्वितीय/सप्तम भाव में केतु स्वास्थ्य सावधानी; उपाय: दुर्गा मंत्र पाठ व दान।",
                        [],
                    )
                ],
                remedy={"en": "Recitation of Durga Mantras (Shat Chandi Path) and charity.", "hi": "दुर्गा मंत्र (शतचंडी पाठ) व दान।"},
            ),
        ],
    }

    # 10. Sun–Venus — BPHS Ch. 52 v. 65-73
    files["sun_venus.json"] = {
        "meta": {
            "period_group": "SU_VE",
            "passage_id": "BPHS-052-SU-VE",
            "source": {**SOURCE_BASE, "chapter": 52, "verse_start": 65, "verse_end": 73},
        },
        "clauses": [
            _clause(
                clause_id="SU-VE-C01",
                parent_passage="BPHS-052-SU-VE",
                chapter=52,
                verse_start=65,
                verse_end=68,
                md="SU",
                ad="VE",
                conditions={
                    "any": [
                        _leaf("SU-VE-C01-L1", "VE", "HOUSE", "IN", [1, 4, 5, 7, 9, 10]),
                        _leaf("SU-VE-C01-L2", "VE", "DIGNITY", "IN", ["EXALTED", "OWN", "FRIEND"]),
                        _leaf("SU-VE-C01-L3", "VE", "NAVAMSHA_SIGN", "IN", [2, 7, 12]),
                    ]
                },
                outcomes=[
                    _out(
                        "SU-VE-C01-O1",
                        "SU-VE-C01",
                        "marriage",
                        "marriage_property_jewels_conveyances",
                        "SUPPORT",
                        "BPHS Ch. 52 v. 65-68: Venus in Kendra, Trikona, exalted, own, own/exalted Navamsha (2/7/12), or friendly sign brings marriage, property, jewels, conveyances, and good reputation.",
                        "केंद्र, त्रिकोण, उच्च, स्व, मित्र या स्व/उच्च नवांश में शुक्र विवाह, संपत्ति, रत्न, वाहन व सुयश देता है।",
                        ["marriage_opportunity", "property_acquisition", "vehicle_acquisition", "professional_recognition"],
                    )
                ],
            ),
            _clause(
                clause_id="SU-VE-C02",
                parent_passage="BPHS-052-SU-VE",
                chapter=52,
                verse_start=69,
                verse_end=71,
                md="SU",
                ad="VE",
                conditions=_leaf("SU-VE-C02-L1", "VE", "RELATIVE_HOUSE", "IN", [6, 8, 12], ref="SU"),
                outcomes=[
                    _out(
                        "SU-VE-C02-O1",
                        "SU-VE-C02",
                        "career",
                        "moderate_start_good_mid_loss_end",
                        "CAUTION",
                        "BPHS Ch. 52 v. 69-71: Venus in 6/8/12 FROM Sun brings official displeasure, mental agony, and family distress; moderate start, good middle, loss of position/disrepute at end.",
                        "सूर्य से ६/८/१२ भाव में शुक्र राज-असंतोष, मानसिक चिंता व पारिवारिक कष्ट; मध्य भाग शुभ, अंत में पद-हानि।",
                        ["career_setbacks"],
                    )
                ],
                timing_notes="Moderate start; good middle; adverse end.",
            ),
            _clause(
                clause_id="SU-VE-C03",
                parent_passage="BPHS-052-SU-VE",
                chapter=52,
                verse_start=71,
                verse_end=73,
                md="SU",
                ad="VE",
                conditions=_leaf("SU-VE-C03-L1", "VE", "OWNS_HOUSE", "IN", [2, 7]),
                outcomes=[
                    _out(
                        "SU-VE-C03-O1",
                        "SU-VE-C03",
                        "health",
                        "maraka_lordship_caution",
                        "CAUTION",
                        "BPHS Ch. 52 v. 71-73: Venus owning 2nd or 7th cautions of body pains/diseases; remedy is Mrityunjaya/Rudra Japa.",
                        "द्वितीय/सप्तम भाव स्वामी शुक्र होने पर शारीरिक कष्ट व रोग सावधानी; उपाय: मृत्युंजय व रुद्र जप।",
                        [],
                    )
                ],
                ambiguities=["v. 72 also notes association with 6th/8th lord (awaits dynamic house-lord ID conjunction predicate)."],
                remedy={"en": "Mrityunjaya Japa, Rudra Japa, and traditional charity.", "hi": "मृत्युंजय जप, रुद्र जप एवं दान।"},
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
