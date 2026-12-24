#!/usr/bin/env python3
"""Build V11A classical knowledge JSON files for Drishti & Planetary Relationships.

Source: Brihat Parashara Hora Shastra (BPHS), R. Santhanam English translation
PDF (`BPHS_SANTHANAM_S3_PDF`), extracted to `/tmp/bphs.txt`:
- Ch. 3, vv. 55-60: Natural, Temporary, and Compound Relationships; Ratio of Effects
- Ch. 8, vv. 1-9: Rashi Drishti (Sign Aspects)
- Ch. 26, vv. 1-12: Graha Drishti (Planetary Aspects & Evaluation)
- Ch. 34, vv. 1-46: Yoga Karakas & Functional Nature for all 12 Lagnas

Outputs (all kept NOT_REVIEWED and scoring_eligibility: false):
- src/parashar/knowledge/classical/aspects/graha_drishti.json
- src/parashar/knowledge/classical/aspects/rashi_drishti.json
- src/parashar/knowledge/classical/relationships/natural.json
- src/parashar/knowledge/classical/relationships/functional.json
- src/parashar/knowledge/classical/relationships/compound.json
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
CLASSICAL_DIR = ROOT / "src" / "parashar" / "knowledge" / "classical"

BOOK = "Brihat Parashara Hora Shastra"
EDITION = "BPHS_SANTHANAM_S3_PDF"
SOURCE_URL = "https://vedic-astro.s3.amazonaws.com/books/bhrihat_parasara_hora_shastra.pdf"


def _meta(
    domain_group: str,
    module: str,
    chapter: int,
    verse_start: int,
    verse_end: int,
) -> dict[str, Any]:
    return {
        "domain_group": domain_group,
        "module": module,
        "source": {
            "book": BOOK,
            "edition": EDITION,
            "url": SOURCE_URL,
            "chapter": chapter,
            "verse_start": verse_start,
            "verse_end": verse_end,
        },
    }


def _outcome(
    clause_id: str,
    idx: int,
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
        "event_keys": event_keys or [],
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
    category: str,
    subject_house: int | None,
    subject_planet: str | None,
    reference_frame: str,
    conditions: dict[str, Any] | None,
    outcomes: list[dict[str, Any]],
    source_notes: str = "",
    ambiguities: list[str] | None = None,
    unconditional: bool = False,
    exceptions: list[dict[str, Any]] | None = None,
    cancellations: list[dict[str, Any]] | None = None,
    status: str = "YELLOW",
) -> dict[str, Any]:
    return {
        "clause_id": clause_id,
        "parent_passage": parent_passage,
        "source": {
            "book": BOOK,
            "edition": EDITION,
            "chapter": chapter,
            "verse_start": verse_start,
            "verse_end": verse_end,
        },
        "category": category,
        "period": {"md": None, "ad": None, "pd": None},
        "scope": "NATAL",
        "subject_house": subject_house,
        "subject_planet": subject_planet,
        "reference_frame": reference_frame,
        "unconditional": unconditional,
        "conditions": conditions,
        "exceptions": exceptions or [],
        "cancellations": cancellations or [],
        "outcomes": outcomes,
        "source_notes": source_notes,
        "ambiguities": ambiguities or [],
        "expert_review_status": "NOT_REVIEWED",
        "scoring_eligibility": False,
        "status": status,
    }


def build_graha_drishti() -> dict[str, Any]:
    clauses: list[dict[str, Any]] = []

    # General 7th full aspect for all 7 classical grahas (Ch. 26 vv. 2-5)
    clauses.append(
        _clause(
            clause_id="V11A-GDR-C01",
            parent_passage="BPHS-026-GRAHA-DRISHTI-GEN",
            chapter=26,
            verse_start=2,
            verse_end=5,
            category="ASPECT",
            subject_house=1,
            subject_planet=None,
            reference_frame="FROM_LAGNA",
            conditions={
                "any": [
                    {
                        "planet": p,
                        "attribute": "HOUSE",
                        "reference": "LAGNA",
                        "operator": "EQ",
                        "value": 7,
                    }
                    for p in ("SU", "MO", "MA", "ME", "JU", "VE", "SA")
                ]
            },
            outcomes=[
                _outcome(
                    "V11A-GDR-C01",
                    1,
                    "general",
                    "full_seventh_aspect",
                    "NEUTRAL",
                    "Every classical planet (Sun through Saturn) casts a full (1 rupa / 60 virupas) aspect upon the 7th house from its placement; the quality of results follows the aspecting planet's natural and functional dignity.",
                    "प्रत्येक शास्त्रीय ग्रह (सूर्य से शनि तक) अपनी स्थिति से सातवें भाव पर पूर्ण दृष्टि (1 रूप / 60 विरूप) डालता है; परिणाम की गुणवत्ता दृष्टि डालने वाले ग्रह की नैसर्गिक व कार्यात्मक मर्यादा पर निर्भर करती है।",
                    ["graha_drishti", "seventh_aspect"],
                )
            ],
            source_notes="BPHS Ch. 26 vv. 2-5: All planets give a full aspect to the 7th place.",
            ambiguities=[
                "Ch. 26 vv. 2-5 explicitly enumerate the seven classical grahas; Rahu and Ketu are not mentioned in this verse.",
            ],
        )
    )

    # Graduated quarter-slab aspect rule (Ch. 26 vv. 2-5)
    clauses.append(
        _clause(
            clause_id="V11A-GDR-C02",
            parent_passage="BPHS-026-GRAHA-DRISHTI-SLABS",
            chapter=26,
            verse_start=2,
            verse_end=5,
            category="ASPECT",
            subject_house=None,
            subject_planet=None,
            reference_frame="FROM_PLANET",
            conditions=None,
            outcomes=[
                _outcome(
                    "V11A-GDR-C02",
                    1,
                    "general",
                    "graduated_aspect_strength",
                    "NEUTRAL",
                    "Ordinary planetary aspects increase in quarter slabs: 1/4 (15 virupas) on the 3rd and 10th, 1/2 (30 virupas) on the 5th and 9th, 3/4 (45 virupas) on the 4th and 8th, and full (60 virupas) on the 7th.",
                    "सामान्य ग्रह-दृष्टियाँ चतुर्थांश के क्रम में बढ़ती हैं: तृतीय व दशम भाव पर 1/4 (15 विरूप), पंचम व नवम पर 1/2 (30 विरूप), चतुर्थ व अष्टम पर 3/4 (45 विरूप), तथा सप्तम भाव पर पूर्ण (60 विरूप) दृष्टि होती है।",
                    ["graha_drishti", "aspect_slabs"],
                )
            ],
            source_notes="BPHS Ch. 26 vv. 2-5: Effects are proportionate to the quarter-slab aspect value.",
            ambiguities=[
                "The Santhanam PDF text shows minor OCR symbol corruption for fractions 1/4, 1/2, 3/4 ('i.e ｼ , , ｾ and full'); classical Sanskrit 'pāda' slabs unambiguously mean 1/4, 1/2, 3/4, and 1.",
            ],
        )
    )

    # Saturn special full aspects: 3rd and 10th (Ch. 26 vv. 2-5, 9-10)
    clauses.append(
        _clause(
            clause_id="V11A-GDR-C03",
            parent_passage="BPHS-026-GRAHA-DRISHTI-SA",
            chapter=26,
            verse_start=2,
            verse_end=5,
            category="ASPECT",
            subject_house=1,
            subject_planet="SA",
            reference_frame="FROM_LAGNA",
            conditions={
                "planet": "SA",
                "attribute": "HOUSE",
                "reference": "LAGNA",
                "operator": "IN",
                "value": [4, 7, 11],
            },
            outcomes=[
                _outcome(
                    "V11A-GDR-C03",
                    1,
                    "general",
                    "saturn_special_aspect",
                    "MIXED",
                    "Saturn casts full special aspects on the 3rd and 10th places (in addition to the 7th), so Saturn placed in house 4, 7, or 11 throws a full aspect onto Lagna. This tends to introduce discipline, delay, endurance, and structural scrutiny to the aspected house.",
                    "शनि सप्तम के अतिरिक्त अपने से तृतीय और दशम भाव पर पूर्ण विशेष दृष्टि डालता है; अतः चतुर्थ, सप्तम या एकादश भाव में स्थित शनि लग्न पर पूर्ण दृष्टि रखता है। यह दृष्टि संबंधित भाव में अनुशासन, विलंब, धैर्य और गंभीर परीक्षण की प्रवृत्ति बढ़ा सकती है।",
                    ["graha_drishti", "saturn_aspect"],
                )
            ],
            source_notes="BPHS Ch. 26 vv. 2-5: Saturn has special full aspects on the 3rd and 10th places. House 11 -> 3rd onto H1; House 4 -> 10th onto H1; House 7 -> 7th onto H1.",
        )
    )

    # Jupiter special full aspects: 5th and 9th (Ch. 26 vv. 2-5, 12)
    clauses.append(
        _clause(
            clause_id="V11A-GDR-C04",
            parent_passage="BPHS-026-GRAHA-DRISHTI-JU",
            chapter=26,
            verse_start=2,
            verse_end=5,
            category="ASPECT",
            subject_house=1,
            subject_planet="JU",
            reference_frame="FROM_LAGNA",
            conditions={
                "planet": "JU",
                "attribute": "HOUSE",
                "reference": "LAGNA",
                "operator": "IN",
                "value": [5, 7, 9],
            },
            outcomes=[
                _outcome(
                    "V11A-GDR-C04",
                    1,
                    "general",
                    "jupiter_special_aspect",
                    "SUPPORT",
                    "Jupiter casts full special aspects on the 5th and 9th places (in addition to the 7th), so Jupiter in house 5, 7, or 9 throws a full aspect onto Lagna. This generally supports wisdom, protection, expansion, and righteous guidance for the aspected matters.",
                    "बृहस्पति सप्तम के अतिरिक्त अपने से पंचम और नवम भाव पर पूर्ण विशेष दृष्टि डालता है; अतः पंचम, सप्तम या नवम भाव में स्थित गुरु लग्न पर पूर्ण दृष्टि रखता है। यह दृष्टि सामान्यतः संबंधित विषयों में विवेक, संरक्षण, विस्तार और शुभ मार्गदर्शन का समर्थन करती है।",
                    ["graha_drishti", "jupiter_aspect"],
                )
            ],
            source_notes="BPHS Ch. 26 vv. 2-5: Jupiter has special full aspects on the 5th and 9th places. House 9 -> 5th onto H1; House 5 -> 9th onto H1; House 7 -> 7th onto H1.",
        )
    )

    # Mars special full aspects: 4th and 8th (Ch. 26 vv. 2-5, 11)
    clauses.append(
        _clause(
            clause_id="V11A-GDR-C05",
            parent_passage="BPHS-026-GRAHA-DRISHTI-MA",
            chapter=26,
            verse_start=2,
            verse_end=5,
            category="ASPECT",
            subject_house=1,
            subject_planet="MA",
            reference_frame="FROM_LAGNA",
            conditions={
                "planet": "MA",
                "attribute": "HOUSE",
                "reference": "LAGNA",
                "operator": "IN",
                "value": [6, 7, 10],
            },
            outcomes=[
                _outcome(
                    "V11A-GDR-C05",
                    1,
                    "general",
                    "mars_special_aspect",
                    "MIXED",
                    "Mars casts full special aspects on the 4th and 8th places (in addition to the 7th), so Mars in house 6, 7, or 10 throws a full aspect onto Lagna. This tends to energize the aspected house with drive, assertiveness, and competitive friction.",
                    "मंगल सप्तम के अतिरिक्त अपने से चतुर्थ और अष्टम भाव पर पूर्ण विशेष दृष्टि डालता है; अतः षष्ठ, सप्तम या दशम भाव में स्थित मंगल लग्न पर पूर्ण दृष्टि रखता है। यह दृष्टि संबंधित भाव में ऊर्जा, सक्रियता और प्रतिस्पर्धात्मक तनाव की प्रवृत्ति बढ़ाती है।",
                    ["graha_drishti", "mars_aspect"],
                )
            ],
            source_notes="BPHS Ch. 26 vv. 2-5: Mars has special full aspects on the 4th and 8th places. House 10 -> 4th onto H1; House 6 -> 8th onto H1; House 7 -> 7th onto H1.",
        )
    )

    # Benefic aspect check (executable using existing ASPECTED_BY_BENEFIC)
    clauses.append(
        _clause(
            clause_id="V11A-GDR-C06",
            parent_passage="BPHS-026-GRAHA-DRISHTI-BENEFIC",
            chapter=26,
            verse_start=1,
            verse_end=5,
            category="ASPECT",
            subject_house=None,
            subject_planet="MO",
            reference_frame="FROM_MOON",
            conditions={
                "planet": "MO",
                "attribute": "ASPECTED_BY_BENEFIC",
                "operator": "IS",
                "value": True,
            },
            outcomes=[
                _outcome(
                    "V11A-GDR-C06",
                    1,
                    "wellbeing",
                    "benefic_aspect_on_moon",
                    "SUPPORT",
                    "When the Moon receives a full Parashari aspect from a natural benefic, emotional steadiness, receptivity, and supportive counsel tend to be strengthened.",
                    "जब चंद्रमा पर किसी नैसर्गिक शुभ ग्रह की पूर्ण पराशरी दृष्टि हो, तब मानसिक स्थिरता, संवेदनशीलता और सहायक मार्गदर्शन को बल मिलने की प्रवृत्ति रहती है।",
                    ["graha_drishti", "benefic_aspect"],
                )
            ],
            source_notes="Executable Parashari full-aspect check using existing ASPECTED_BY_BENEFIC attribute.",
            ambiguities=[
                "In dasha_clause_evaluator.py, _NATURAL_BENEFICS includes JU, VE, MO, and ME unconditionally; classical BPHS Ch. 34 vv. 8-10 qualifies Mercury as association-dependent and Moon by lunar phase.",
            ],
        )
    )

    # Malefic aspect check (executable using existing ASPECTED_BY_MALEFIC)
    clauses.append(
        _clause(
            clause_id="V11A-GDR-C07",
            parent_passage="BPHS-026-GRAHA-DRISHTI-MALEFIC",
            chapter=26,
            verse_start=1,
            verse_end=5,
            category="ASPECT",
            subject_house=None,
            subject_planet="MO",
            reference_frame="FROM_MOON",
            conditions={
                "planet": "MO",
                "attribute": "ASPECTED_BY_MALEFIC",
                "operator": "IS",
                "value": True,
            },
            outcomes=[
                _outcome(
                    "V11A-GDR-C07",
                    1,
                    "wellbeing",
                    "malefic_aspect_on_moon",
                    "CAUTION",
                    "When the Moon receives a full Parashari aspect from a natural malefic (Sun, Mars, or Saturn), the chart tends to reflect heightened pressure, restlessness, or tests of resilience unless balanced by benefic influence.",
                    "जब चंद्रमा पर किसी नैसर्गिक पाप ग्रह (सूर्य, मंगल या शनि) की पूर्ण पराशरी दृष्टि हो, तब शुभ प्रभाव के अभाव में मानसिक दबाव, बेचैनी या धैर्य की परीक्षा की प्रवृत्ति बढ़ सकती है।",
                    ["graha_drishti", "malefic_aspect"],
                )
            ],
            source_notes="Executable Parashari full-aspect check using existing ASPECTED_BY_MALEFIC attribute.",
            ambiguities=[
                "dasha_clause_evaluator.py treats Sun, Mars, and Saturn as malefics for ASPECTED_BY_MALEFIC; Rahu and Ketu are excluded because their graha drishti is contested.",
            ],
        )
    )

    # Mathematical Drishti Bala evaluation rule (Ch. 26 vv. 6-8)
    clauses.append(
        _clause(
            clause_id="V11A-GDR-C08",
            parent_passage="BPHS-026-DRISHTI-BALA-GEN",
            chapter=26,
            verse_start=6,
            verse_end=8,
            category="ASPECT",
            subject_house=None,
            subject_planet=None,
            reference_frame="LONGITUDE_DIFF",
            conditions=None,
            outcomes=[
                _outcome(
                    "V11A-GDR-C08",
                    1,
                    "general",
                    "drishti_bala_formula",
                    "NEUTRAL",
                    "Continuous aspectual strength (Drishti Kona) is computed by subtracting the aspecting planet's longitude from the recipient's longitude (in the order stated by Santhanam: recipient minus aspector, mod 360°) and mapping the angular separation through piecewise linear slabs between 30° and 300° up to a maximum of 60 virupas (1 rupa).",
                    "निरंतर दृष्टि-बल (दृष्टि कोण) की गणना दृष्टि डालने वाले व दृष्टि प्राप्त करने वाले ग्रह के भोगांश अंतर से की जाती है, और 30° से 300° के बीच खंडित रैखिक सूत्रों द्वारा अधिकतम 60 विरूप (1 रूप) तक मान निकाला जाता है।",
                    ["drishti_bala", "continuous_aspect"],
                )
            ],
            source_notes="BPHS Ch. 26 vv. 6-8 piecewise virupa formula across signs 1..10.",
            ambiguities=[
                "Santhanam v. 6 reads 'Deduct the longitude of the Planet (or House), that receives a Aspect, from that of the Planet, which gives the Aspect', which reverses the standard modern Parashari convention (recipient − aspector). Verify sign convention against the Shadbala module before enabling scoring.",
            ],
        )
    )

    # Special mathematical evaluation for Saturn (Ch. 26 vv. 9-10)
    clauses.append(
        _clause(
            clause_id="V11A-GDR-C09",
            parent_passage="BPHS-026-DRISHTI-BALA-SA",
            chapter=26,
            verse_start=9,
            verse_end=10,
            category="ASPECT",
            subject_house=None,
            subject_planet="SA",
            reference_frame="LONGITUDE_DIFF",
            conditions=None,
            outcomes=[
                _outcome(
                    "V11A-GDR-C09",
                    1,
                    "general",
                    "saturn_drishti_bala_override",
                    "NEUTRAL",
                    "Saturn's mathematical Drishti Bala overrides the generic curve in the 2nd-3rd sign span (rising to 60 virupas at 60°), 3rd-4th sign span (descending from 60), 9th-10th sign span (rising from 30 to 60), and 10th-11th sign span (descending from 60), peaking full strength at 3rd (60°) and 10th (270°) aspect points.",
                    "शनि का गणितीय दृष्टि-बल तृतीय (60°) और दशम (270°) बिंदु के आसपास सामान्य वक्र का स्थान लेकर पूर्ण मान (60 विरूप) प्राप्त करता है, तथा अन्य कोणों पर सामान्य सूत्र लागू होता है।",
                    ["drishti_bala", "saturn_aspect"],
                )
            ],
            source_notes="BPHS Ch. 26 vv. 9-10 special adjustments for Saturn's 3rd and 10th aspects.",
        )
    )

    # Special mathematical evaluation for Mars (Ch. 26 v. 11)
    clauses.append(
        _clause(
            clause_id="V11A-GDR-C10",
            parent_passage="BPHS-026-DRISHTI-BALA-MA",
            chapter=26,
            verse_start=11,
            verse_end=11,
            category="ASPECT",
            subject_house=None,
            subject_planet="MA",
            reference_frame="LONGITUDE_DIFF",
            conditions=None,
            outcomes=[
                _outcome(
                    "V11A-GDR-C10",
                    1,
                    "general",
                    "mars_drishti_bala_override",
                    "NEUTRAL",
                    "Mars's mathematical Drishti Bala adds +15 virupas (peaking at 60) across its special 4th (90°) and 8th (210°) aspect zones and equals 1 rupa (60 virupas) at the exact 7th (180°) opposition.",
                    "मंगल का गणितीय दृष्टि-बल अपनी विशेष चतुर्थ (90°) व अष्टम (210°) दृष्टि के क्षेत्रों में 15 विरूप की वृद्धि के साथ पूर्ण मान (60 विरूप) प्राप्त करता है और सप्तम (180°) पर 1 रूप होता है।",
                    ["drishti_bala", "mars_aspect"],
                )
            ],
            source_notes="BPHS Ch. 26 v. 11 special adjustments for Mars's 4th and 8th aspects.",
        )
    )

    # Special mathematical evaluation for Jupiter (Ch. 26 v. 12)
    clauses.append(
        _clause(
            clause_id="V11A-GDR-C11",
            parent_passage="BPHS-026-DRISHTI-BALA-JU",
            chapter=26,
            verse_start=12,
            verse_end=12,
            category="ASPECT",
            subject_house=None,
            subject_planet="JU",
            reference_frame="LONGITUDE_DIFF",
            conditions=None,
            outcomes=[
                _outcome(
                    "V11A-GDR-C11",
                    1,
                    "general",
                    "jupiter_drishti_bala_override",
                    "NEUTRAL",
                    "Jupiter's mathematical Drishti Bala overrides the generic curve across its special 5th (120°) and 9th (240°) aspect zones (increasing through 3–4 and 7–8 signs and declining from 60 through 4–5 and 8–9 signs).",
                    "बृहस्पति का गणितीय दृष्टि-बल अपनी विशेष पंचम (120°) व नवम (240°) दृष्टि के क्षेत्रों में सामान्य वक्र का स्थान लेकर पूर्ण मान (60 विरूप) तक पहुँचता है।",
                    ["drishti_bala", "jupiter_aspect"],
                )
            ],
            source_notes="BPHS Ch. 26 v. 12 special adjustments for Jupiter's 5th and 9th aspects.",
        )
    )

    # Contested Rahu/Ketu Graha Drishti (explicit ambiguity clause)
    clauses.append(
        _clause(
            clause_id="V11A-GDR-C12",
            parent_passage="BPHS-026-GRAHA-DRISHTI-NODES",
            chapter=26,
            verse_start=2,
            verse_end=5,
            category="ASPECT",
            subject_house=None,
            subject_planet="RA",
            reference_frame="FROM_PLANET",
            conditions=None,
            outcomes=[
                _outcome(
                    "V11A-GDR-C12",
                    1,
                    "general",
                    "rahu_ketu_contested_aspects",
                    "NEUTRAL",
                    "Rahu and Ketu are not assigned special Graha Drishti in BPHS Ch. 26 vv. 2-5. Later classical traditions and commentaries differ sharply on nodal aspects; therefore nodal aspects are recorded as contested and must remain ineligible for scoring until a school convention is explicitly chosen.",
                    "बृहत् पाराशर होरा शास्त्र के अध्याय 26, श्लोक 2-5 में राहु और केतु को कोई विशेष ग्रह-दृष्टि नहीं दी गई है। परवर्ती ग्रंथों व टीकाओं में छाया ग्रहों की दृष्टि पर तीव्र मतभेद हैं; अतः इन्हें विवादास्पद मानकर स्कोरिंग से बाहर रखा गया है।",
                    ["graha_drishti", "rahu_ketu_aspect", "contested_rule"],
                )
            ],
            source_notes="Omission in BPHS Ch. 26 vv. 2-5 verified directly in /tmp/bphs.txt.",
            ambiguities=[
                "School A (strict BPHS Ch. 26): Rahu and Ketu have no Graha Drishti; evaluate them by conjunction, dispositor, and Rashi Drishti (Ch. 8) only.",
                "School B (popular North Indian / later commentaries): Rahu and Ketu cast 5th, 7th, and 9th full aspects (sometimes also 12th for Rahu in Phaladeepika-derived usages).",
                "School C (strict 7th-only): Nodes cast only the 7th opposition aspect (which always falls on the other node).",
                "Do not conflate nodal Graha Drishti with Rashi Drishti until an explicit tradition flag is introduced.",
            ],
        )
    )

    return {
        "meta": _meta("ASPECTS", "graha_drishti", 26, 1, 12),
        "clauses": clauses,
    }


def build_rashi_drishti() -> dict[str, Any]:
    clauses: list[dict[str, Any]] = []

    movable_specs = [
        (1, "Aries", "मेष", [5, 8, 11], "Leo, Scorpio, Aquarius", "सिंह, वृश्चिक, कुंभ", 2),
        (4, "Cancer", "कर्क", [2, 8, 11], "Taurus, Scorpio, Aquarius", "वृषभ, वृश्चिक, कुंभ", 5),
        (7, "Libra", "तुला", [2, 5, 11], "Taurus, Leo, Aquarius", "वृषभ, सिंह, कुंभ", 8),
        (10, "Capricorn", "मकर", [2, 5, 8], "Taurus, Leo, Scorpio", "वृषभ, सिंह, वृश्चिक", 11),
    ]
    for sign_num, en_name, hi_name, targets, en_t, hi_t, excluded in movable_specs:
        cid = f"V11A-RDR-M{sign_num:02d}"
        clauses.append(
            _clause(
                clause_id=cid,
                parent_passage="BPHS-008-RASHI-DRISHTI-MOVABLE",
                chapter=8,
                verse_start=1,
                verse_end=3,
                category="ASPECT",
                subject_house=None,
                subject_planet=None,
                reference_frame="FROM_SIGN",
                conditions=None,
                outcomes=[
                    _outcome(
                        cid,
                        1,
                        "general",
                        "rashi_drishti_movable",
                        "NEUTRAL",
                        f"{en_name} (movable/chara sign {sign_num}) casts mutual Rashi Drishti on the three non-adjacent fixed signs: {en_t} (signs {targets}), excluding adjacent fixed sign {excluded}.",
                        f"{hi_name} (चर राशि {sign_num}) निकटस्थ स्थिर राशि {excluded} को छोड़कर शेष तीन स्थिर राशियों ({hi_t}) पर परस्पर राशि-दृष्टि डालती है।",
                        ["rashi_drishti", "movable_sign"],
                    )
                ],
                source_notes="BPHS Ch. 8 vv. 1-3: Every Movable Rashi aspects the 3 Fixed Rashis barring the adjacent Fixed Rashi.",
                ambiguities=[
                    "dasha_clause_evaluator.py currently evaluates Graha Drishti only; Rashi Drishti predicates require sign-aspect evaluator support in lead integration.",
                ],
            )
        )

    fixed_specs = [
        (2, "Taurus", "वृषभ", [4, 7, 10], "Cancer, Libra, Capricorn", "कर्क, तुला, मकर", 1),
        (5, "Leo", "सिंह", [1, 7, 10], "Aries, Libra, Capricorn", "मेष, तुला, मकर", 4),
        (8, "Scorpio", "वृश्चिक", [1, 4, 10], "Aries, Cancer, Capricorn", "मेष, कर्क, मकर", 7),
        (11, "Aquarius", "कुंभ", [1, 4, 7], "Aries, Cancer, Libra", "मेष, कर्क, तुला", 10),
    ]
    for sign_num, en_name, hi_name, targets, en_t, hi_t, excluded in fixed_specs:
        cid = f"V11A-RDR-F{sign_num:02d}"
        clauses.append(
            _clause(
                clause_id=cid,
                parent_passage="BPHS-008-RASHI-DRISHTI-FIXED",
                chapter=8,
                verse_start=1,
                verse_end=3,
                category="ASPECT",
                subject_house=None,
                subject_planet=None,
                reference_frame="FROM_SIGN",
                conditions=None,
                outcomes=[
                    _outcome(
                        cid,
                        1,
                        "general",
                        "rashi_drishti_fixed",
                        "NEUTRAL",
                        f"{en_name} (fixed/sthira sign {sign_num}) casts mutual Rashi Drishti on the three non-adjacent movable signs: {en_t} (signs {targets}), excluding adjacent movable sign {excluded}.",
                        f"{hi_name} (स्थिर राशि {sign_num}) निकटस्थ चर राशि {excluded} को छोड़कर शेष तीन चर राशियों ({hi_t}) पर परस्पर राशि-दृष्टि डालती है।",
                        ["rashi_drishti", "fixed_sign"],
                    )
                ],
                source_notes="BPHS Ch. 8 vv. 1-3: Every Fixed Rashi aspects the 3 Movable Rashis barring the adjacent Movable Rashi.",
                ambiguities=[
                    "dasha_clause_evaluator.py currently evaluates Graha Drishti only; Rashi Drishti predicates require sign-aspect evaluator support in lead integration.",
                ],
            )
        )

    dual_specs = [
        (3, "Gemini", "मिथुन", [6, 9, 12], "Virgo, Sagittarius, Pisces", "कन्या, धनु, मीन"),
        (6, "Virgo", "कन्या", [3, 9, 12], "Gemini, Sagittarius, Pisces", "मिथुन, धनु, मीन"),
        (9, "Sagittarius", "धनु", [3, 6, 12], "Gemini, Virgo, Pisces", "मिथुन, कन्या, मीन"),
        (12, "Pisces", "मीन", [3, 6, 9], "Gemini, Virgo, Sagittarius", "मिथुन, कन्या, धनु"),
    ]
    for sign_num, en_name, hi_name, targets, en_t, hi_t in dual_specs:
        cid = f"V11A-RDR-D{sign_num:02d}"
        clauses.append(
            _clause(
                clause_id=cid,
                parent_passage="BPHS-008-RASHI-DRISHTI-DUAL",
                chapter=8,
                verse_start=1,
                verse_end=3,
                category="ASPECT",
                subject_house=None,
                subject_planet=None,
                reference_frame="FROM_SIGN",
                conditions=None,
                outcomes=[
                    _outcome(
                        cid,
                        1,
                        "general",
                        "rashi_drishti_dual",
                        "NEUTRAL",
                        f"{en_name} (dual/common sign {sign_num}) casts mutual Rashi Drishti on the other three dual signs: {en_t} (signs {targets}).",
                        f"{hi_name} (द्विस्वभाव राशि {sign_num}) अन्य तीनों द्विस्वभाव राशियों ({hi_t}) पर परस्पर राशि-दृष्टि डालती है।",
                        ["rashi_drishti", "dual_sign"],
                    )
                ],
                source_notes="BPHS Ch. 8 vv. 1-3: A Common (Dual) Rashi aspects the other three Common Rashis.",
                ambiguities=[
                    "dasha_clause_evaluator.py currently evaluates Graha Drishti only; Rashi Drishti predicates require sign-aspect evaluator support in lead integration.",
                ],
            )
        )

    # Occupants transmit sign aspects (Ch. 8 vv. 4-5)
    clauses.append(
        _clause(
            clause_id="V11A-RDR-C13",
            parent_passage="BPHS-008-RASHI-DRISHTI-PLANETS",
            chapter=8,
            verse_start=4,
            verse_end=5,
            category="ASPECT",
            subject_house=None,
            subject_planet=None,
            reference_frame="FROM_SIGN",
            conditions=None,
            outcomes=[
                _outcome(
                    "V11A-RDR-C13",
                    1,
                    "general",
                    "planet_inherits_rashi_drishti",
                    "NEUTRAL",
                    "Any planet occupying a Rashi casts the exact same Rashi Drishti as that sign, and any planet placed in a receiving Rashi is mutually subjected to that sign-based aspect.",
                    "किसी राशि में स्थित ग्रह वही राशि-दृष्टि डालता है जो उस राशि की होती है, और दृष्टि प्राप्त करने वाली राशि में स्थित ग्रह भी उसी दृष्टि के प्रभाव में आता है।",
                    ["rashi_drishti", "planetary_inheritance"],
                )
            ],
            source_notes="BPHS Ch. 8 vv. 4-5: Occupants mirror the aspect of their Rashi.",
            ambiguities=[
                "Rashi Drishti is commonly prioritized in Jaimini / Chara Dasha / Arudha Lagna analysis, whereas Graha Drishti dominates Parashari Vimshottari judgement.",
            ],
        )
    )

    # Directional diagram (Ch. 8 vv. 6-9)
    clauses.append(
        _clause(
            clause_id="V11A-RDR-C14",
            parent_passage="BPHS-008-RASHI-DRISHTI-DIAGRAM",
            chapter=8,
            verse_start=6,
            verse_end=9,
            category="ASPECT",
            subject_house=None,
            subject_planet=None,
            reference_frame="FROM_SIGN",
            conditions=None,
            outcomes=[
                _outcome(
                    "V11A-RDR-C14",
                    1,
                    "general",
                    "rashi_drishti_compass_diagram",
                    "NEUTRAL",
                    "In the traditional directional diagram of BPHS Ch. 8, Aries/Taurus occupy East, Gemini NE, Cancer/Leo North, Virgo NW, Libra/Scorpio West, Sagittarius SW, Capricorn/Aquarius South, and Pisces SE—giving an immediate visual check of sign aspects.",
                    "अध्याय 8 के पारंपरिक दिशा-चक्र में मेष/वृषभ पूर्व, मिथुन ईशान, कर्क/सिंह उत्तर, कन्या वायव्य, तुला/वृश्चिक पश्चिम, धनु नैऋत्य, मकर/कुंभ दक्षिण तथा मीन आग्नेय में रखी जाती हैं, जिससे राशि-दृष्टियों की सहज पुष्टि होती है।",
                    ["rashi_drishti", "diagram"],
                )
            ],
            source_notes="BPHS Ch. 8 vv. 6-9 compass-diagram arrangement of the 12 signs.",
        )
    )

    return {
        "meta": _meta("ASPECTS", "rashi_drishti", 8, 1, 9),
        "clauses": clauses,
    }


def build_natural_relationships() -> dict[str, Any]:
    clauses: list[dict[str, Any]] = []

    # Derivation rule (Ch. 3 v. 55)
    clauses.append(
        _clause(
            clause_id="V11A-NAT-C01",
            parent_passage="BPHS-003-NAISARGIKA-RULE",
            chapter=3,
            verse_start=55,
            verse_end=55,
            category="RELATIONSHIP",
            subject_house=None,
            subject_planet=None,
            reference_frame="FROM_MOOLATRIKONA",
            conditions=None,
            outcomes=[
                _outcome(
                    "V11A-NAT-C01",
                    1,
                    "general",
                    "naisargika_maitri_rule",
                    "NEUTRAL",
                    "Natural friendship (Naisargika Maitri) is derived by taking the lords of the 2nd, 4th, 5th, 8th, 9th, and 12th signs from a planet's Moolatrikona sign plus the lord of its exaltation sign as friends; remaining lords are enemies, and a planet qualifying as both friend and enemy is neutral (sama).",
                    "नैसर्गिक मैत्री किसी ग्रह की मूलत्रिकोण राशि से 2, 4, 5, 8, 9 और 12वें भाव के स्वामियों तथा उसकी उच्च राशि के स्वामी को मित्र मानकर निकाली जाती है; शेष ग्रह शत्रु होते हैं और दोनों श्रेणी में आने वाला ग्रह सम (तटस्थ) होता है।",
                    ["naisargika_maitri", "natural_relationship"],
                )
            ],
            source_notes="BPHS Ch. 3 v. 55 derivation rule for the seven classical grahas.",
            ambiguities=[
                "Rahu and Ketu are absent from the Ch. 3 v. 55 Moolatrikona/exaltation derivation; later texts assign differing natural friendships to the nodes.",
            ],
        )
    )

    # 7-graha Naisargika Maitri table (matching both BPHS Ch. 3 v. 55 and contracts/dignity.py)
    nat_table = [
        ("SU", "Sun", "सूर्य", "MO, MA, JU", "ME", "VE, SA", "चंद्रमा, मंगल, गुरु", "बुध", "शुक्र, शनि"),
        ("MO", "Moon", "चंद्रमा", "SU, ME", "MA, JU, VE, SA", "None", "सूर्य, बुध", "मंगल, गुरु, शुक्र, शनि", "कोई नहीं"),
        ("MA", "Mars", "मंगल", "SU, MO, JU", "VE, SA", "ME", "सूर्य, चंद्रमा, गुरु", "शुक्र, शनि", "बुध"),
        ("ME", "Mercury", "बुध", "SU, VE", "MA, JU, SA", "MO", "सूर्य, शुक्र", "मंगल, गुरु, शनि", "चंद्रमा"),
        ("JU", "Jupiter", "बृहस्पति", "SU, MO, MA", "SA", "ME, VE", "सूर्य, चंद्रमा, मंगल", "शनि", "बुध, शुक्र"),
        ("VE", "Venus", "शुक्र", "ME, SA", "MA, JU", "SU, MO", "बुध, शनि", "मंगल, गुरु", "सूर्य, चंद्रमा"),
        ("SA", "Saturn", "शनि", "ME, VE", "JU", "SU, MO, MA", "बुध, शुक्र", "गुरु", "सूर्य, चंद्रमा, मंगल"),
    ]
    for code, en_p, hi_p, fr_en, ne_en, en_en, fr_hi, ne_hi, en_hi in nat_table:
        cid = f"V11A-NAT-{code}"
        clauses.append(
            _clause(
                clause_id=cid,
                parent_passage=f"BPHS-003-NAISARGIKA-{code}",
                chapter=3,
                verse_start=55,
                verse_end=55,
                category="RELATIONSHIP",
                subject_house=None,
                subject_planet=code,
                reference_frame="FROM_MOOLATRIKONA",
                conditions=None,
                outcomes=[
                    _outcome(
                        cid,
                        1,
                        "general",
                        "naisargika_maitri_table",
                        "NEUTRAL",
                        f"Natural relationships of {en_p} ({code}): Friends = {fr_en}; Neutrals = {ne_en}; Enemies = {en_en}.",
                        f"{hi_p} ({code}) के नैसर्गिक संबंध: मित्र = {fr_hi}; सम = {ne_hi}; शत्रु = {en_hi}।",
                        ["naisargika_maitri", code.lower()],
                    )
                ],
                source_notes="Cross-verified with BPHS Ch. 3 v. 55 and parashar.contracts.dignity.NATURAL_FRIENDS/NATURAL_ENEMIES.",
            )
        )

    # Natural benefics and malefics (Ch. 34 vv. 8-10)
    clauses.append(
        _clause(
            clause_id="V11A-NAT-C09",
            parent_passage="BPHS-034-NATURAL-BENEFICS",
            chapter=34,
            verse_start=8,
            verse_end=10,
            category="RELATIONSHIP",
            subject_house=None,
            subject_planet="JU",
            reference_frame="GLOBAL",
            conditions={
                "all": [
                    {
                        "planet": "JU",
                        "attribute": "NATURAL_NATURE",
                        "operator": "EQ",
                        "value": "BENEFIC",
                    },
                    {
                        "planet": "VE",
                        "attribute": "NATURAL_NATURE",
                        "operator": "EQ",
                        "value": "BENEFIC",
                    },
                ]
            },
            outcomes=[
                _outcome(
                    "V11A-NAT-C09",
                    1,
                    "general",
                    "natural_benefics_hierarchy",
                    "SUPPORT",
                    "Jupiter and Venus are prime natural benefics; full/waxing Moon is moderate benefic, and Mercury is conditionally benefic when associated with benefics. Ascending benefic strength runs: Full Moon < Mercury < Jupiter < Venus.",
                    "बृहस्पति और शुक्र प्रमुख नैसर्गिक शुभ ग्रह हैं; पूर्ण/शुक्ल चंद्र मध्यम शुभ है और बुध शुभ साहचर्य में शुभ होता है। शुभ बल का आरोही क्रम: पूर्ण चंद्र < बुध < गुरु < शुक्र।",
                    ["natural_nature", "natural_benefics"],
                )
            ],
            source_notes="BPHS Ch. 34 vv. 8-10: Ascending order of beneficence and Kendradhipati revelation.",
            ambiguities=[
                "dasha_clause_evaluator.py classifies MO and ME as unconditional _NATURAL_BENEFICS; it does not yet dynamically flip Mercury to malefic when conjunct malefics or Moon when waning.",
            ],
        )
    )

    clauses.append(
        _clause(
            clause_id="V11A-NAT-C10",
            parent_passage="BPHS-034-NATURAL-MALEFICS",
            chapter=34,
            verse_start=8,
            verse_end=10,
            category="RELATIONSHIP",
            subject_house=None,
            subject_planet="SA",
            reference_frame="GLOBAL",
            conditions={
                "all": [
                    {
                        "planet": "SU",
                        "attribute": "NATURAL_NATURE",
                        "operator": "EQ",
                        "value": "MALEFIC",
                    },
                    {
                        "planet": "MA",
                        "attribute": "NATURAL_NATURE",
                        "operator": "EQ",
                        "value": "MALEFIC",
                    },
                    {
                        "planet": "SA",
                        "attribute": "NATURAL_NATURE",
                        "operator": "EQ",
                        "value": "MALEFIC",
                    },
                ]
            },
            outcomes=[
                _outcome(
                    "V11A-NAT-C10",
                    1,
                    "general",
                    "natural_malefics_hierarchy",
                    "CAUTION",
                    "Sun, Saturn, and Mars are natural malefics (along with weak/waning Moon and malefic-associated Mercury). Ascending order of natural malefic disposition runs: Weak Moon < Sun < Saturn < Mars.",
                    "सूर्य, शनि और मंगल नैसर्गिक पाप/क्रूर ग्रह हैं (क्षीण चंद्र और पाप-युत बुध सहित)। नैसर्गिक पापत्व का आरोही क्रम: क्षीण चंद्र < सूर्य < शनि < मंगल।",
                    ["natural_nature", "natural_malefics"],
                )
            ],
            source_notes="BPHS Ch. 34 vv. 8-10: Natural malefics and ascending malefic order.",
        )
    )

    return {
        "meta": _meta("RELATIONSHIPS", "natural", 3, 55, 55),
        "clauses": clauses,
    }


def build_functional_relationships() -> dict[str, Any]:
    clauses: list[dict[str, Any]] = []

    # General lordship rules (Ch. 34 vv. 2-7)
    clauses.append(
        _clause(
            clause_id="V11A-FUN-C01",
            parent_passage="BPHS-034-LORDSHIP-PRINCIPLES",
            chapter=34,
            verse_start=2,
            verse_end=7,
            category="RELATIONSHIP",
            subject_house=None,
            subject_planet=None,
            reference_frame="FROM_LAGNA",
            conditions=None,
            outcomes=[
                _outcome(
                    "V11A-FUN-C01",
                    1,
                    "general",
                    "kendra_trikona_lordship",
                    "NEUTRAL",
                    "Natural benefics owning Kendras lose unmixed beneficence (Kendradhipati effect), whereas natural malefics owning Kendras shed raw harshness. Trikona lords (1, 5, 9) are auspicious, especially Lagna lord (both Kendra and Trikona). Lords of 3, 6, and 11 act malefically; 8th and 12th depend on association, with Sun and Moon exempt from 8th-lord taint.",
                    "केंद्र स्वामी नैसर्गिक शुभ ग्रह पूर्ण शुभफल नहीं देते (केंद्राधिपत्य प्रभाव), जबकि केंद्र स्वामी नैसर्गिक पाप ग्रह अपनी कठोरता त्यागते हैं। त्रिकोण स्वामी (1, 5, 9) शुभ होते हैं, विशेषकर लग्नेश। तृतीय, षष्ठ व एकादश स्वामी अशुभ फल देते हैं; अष्टम व द्वादश का फल साहचर्य पर निर्भर करता है तथा सूर्य व चंद्रमा को अष्टमेश दोष नहीं लगता।",
                    ["functional_nature", "kendradhipati"],
                )
            ],
            source_notes="BPHS Ch. 34 vv. 2-7 core lordship hierarchy.",
            ambiguities=[
                "Ch. 34 v. 14 clarifies that a malefic owning a Kendra becomes fully auspicious only when it simultaneously owns a Trikona, qualifying the looser phrasing in v. 2.",
            ],
        )
    )

    # Single-planet Yogakaraka & Kendra-Kona Raja Yoga (Ch. 34 vv. 11-15)
    clauses.append(
        _clause(
            clause_id="V11A-FUN-C02",
            parent_passage="BPHS-034-YOGAKARAKA-RULE",
            chapter=34,
            verse_start=11,
            verse_end=15,
            category="RELATIONSHIP",
            subject_house=None,
            subject_planet=None,
            reference_frame="FROM_LAGNA",
            conditions=None,
            outcomes=[
                _outcome(
                    "V11A-FUN-C02",
                    1,
                    "career",
                    "kendra_kona_yogakaraka",
                    "SUPPORT",
                    "A planet owning both a Kendra (4, 7, 10) and a Trikona (5, 9) becomes a Yogakaraka capable of conferring prominence and elevation. Exchange, conjunction, or full mutual aspect between a Kendra lord and a Trikona lord similarly creates Raja Yoga potential, unless tainted by simultaneous dusthana lordship.",
                    "यदि एक ही ग्रह केंद्र (4, 7, 10) और त्रिकोण (5, 9) दोनों का स्वामी हो तो वह योगकारक बनकर प्रतिष्ठा व उन्नति देने में सक्षम होता है। केंद्रेश व त्रिकोणेश का परिवर्तन, युति या पूर्ण परस्पर दृष्टि भी राजयोग की क्षमता बनाती है, जब तक कि वे साथ ही दुष्ट भाव के स्वामी न हों।",
                    ["yogakaraka", "raja_yoga"],
                )
            ],
            source_notes="BPHS Ch. 34 vv. 11-15.",
        )
    )

    # Rahu/Ketu functional nature & Yogakaraka rule (Ch. 34 vv. 16-17)
    clauses.append(
        _clause(
            clause_id="V11A-FUN-C03",
            parent_passage="BPHS-034-RAHU-KETU-FUNCTIONAL",
            chapter=34,
            verse_start=16,
            verse_end=17,
            category="RELATIONSHIP",
            subject_house=None,
            subject_planet="RA",
            reference_frame="FROM_LAGNA",
            conditions={
                "planet": "RA",
                "attribute": "HOUSE",
                "reference": "LAGNA",
                "operator": "IN",
                "value": [1, 4, 7, 10],
            },
            outcomes=[
                _outcome(
                    "V11A-FUN-C03",
                    1,
                    "career",
                    "node_kendra_yogakaraka",
                    "SUPPORT",
                    "Rahu and Ketu predominantly channel the results of the house they occupy and the house lord they conjoin. When placed in a Kendra and associated with or aspected by a Trikona or Kendra lord, a node can act as a Yogakaraka.",
                    "राहु और केतु मुख्यतः जिस भाव में स्थित हों और जिस भावेश के साथ युत हों, उसके अनुसार फल देते हैं। केंद्र में स्थित होकर किसी त्रिकोणेश या केंद्रेश से युत या दृष्ट होने पर वे योगकारक जैसा शुभ फल दे सकते हैं।",
                    ["yogakaraka", "rahu_ketu_functional"],
                )
            ],
            source_notes="BPHS Ch. 34 vv. 16-17. Executable condition covers Kendra placement; association/aspect by Kendra/Kona lord requires relational sub-check.",
            ambiguities=[
                "Ch. 34 vv. 16-17 state two triggers (house occupied and conjunct lord) plus Kendra + Kendra/Kona-lord link; the order of priority when these conflict is a matter of astrological judgement.",
            ],
        )
    )

    # All 12 Lagna profiles verbatim-aligned with BPHS Ch. 34 vv. 19-44
    # NOTE: All 'maraka'/'killer' references are framed safely as non-deterministic
    # vulnerability / depletion / stress tendencies per SCHEMA_V9_V11.md strict safety.
    lagna_profiles = [
        (
            1, "Aries", "मेष", 19, 22, "JU", "BENEFIC",
            "Aries Lagna: Jupiter and Sun are auspicious; Mars (lagna/8th lord) supports auspicious planets. Saturn, Mercury, and Venus are functional malefics. Saturn+Jupiter conjunction alone does not yield unmixed yoga. Venus holds strong maraka signification (non-deterministic vulnerability/depletion tendency).",
            "मेष लग्न: बृहस्पति और सूर्य शुभ हैं; मंगल (लग्नेश/अष्टमेश) शुभ ग्रहों का सहायक है। शनि, बुध और शुक्र कार्यात्मक अशुभ हैं। केवल शनि-गुरु युति पूर्ण शुभयोग नहीं देती। शुक्र प्रबल मारक संकेत रखता है (संवेदनशीलता व क्षय की प्रवृत्ति, निश्चित भविष्यवाणी नहीं)।",
            ["Santhanam notes that mere conjunction of Saturn (10th/11th) and Jupiter (9th/12th) does not create unmixed Raja Yoga for Aries Lagna due to dusthana/trishadaya lordships."],
        ),
        (
            2, "Taurus", "वृषभ", 23, 24, "SA", "YOGAKARAKA",
            "Taurus Lagna: Saturn (9th/10th) is the prime Yogakaraka; Sun is auspicious. Jupiter, Venus, and Moon are functional malefics; Mercury is somewhat inauspicious. The Jupiter group (JU, MO, VE) and Mars carry maraka sensitivity (symbolic stress/depletion tendency, never deterministic).",
            "वृषभ लग्न: शनि (नवम/दशमेश) प्रमुख योगकारक हैं; सूर्य शुभ हैं। बृहस्पति, शुक्र और चंद्रमा कार्यात्मक अशुभ हैं; बुध कुछ अशुभ हैं। गुरु-समूह (गुरु, चंद्र, शुक्र) तथा मंगल मारक संवेदनशीलता रखते हैं।",
            ["Lagna lord Venus is listed among malefics in Ch. 34 v. 23 due to 6th lordship alongside Lagna; commentators debate the degree of Venus's beneficence for Taurus."],
        ),
        (
            3, "Gemini", "मिथुन", 25, 26, "VE", "BENEFIC",
            "Gemini Lagna: Venus is the sole auspicious planet. Mars, Jupiter, and Sun are functional malefics. Jupiter+Saturn conjunction behaves similarly to Aries Lagna. Moon acts as prime maraka dependent on association (non-deterministic vulnerability tendency).",
            "मिथुन लग्न: शुक्र एकमात्र शुभ ग्रह हैं। मंगल, बृहस्पति और सूर्य कार्यात्मक अशुभ हैं। गुरु-शनि युति मेष लग्न जैसी ही मिश्रित रहती है। चंद्रमा साहचर्य पर आधारित प्रमुख मारक प्रवृत्ति रखता है।",
            ["Note: Santhanam translates 'auspicious' for Venus (5th/12th) while omitting Mercury's dual role as Lagna/4th lord from the explicit malefic list."],
        ),
        (
            4, "Cancer", "कर्क", 27, 28, "MA", "YOGAKARAKA",
            "Cancer Lagna: Mars (5th/10th) is the full-fledged Yogakaraka; Jupiter and Moon are auspicious. Venus and Mercury are functional malefics. Saturn and Sun carry association-dependent maraka sensitivity (symbolic vulnerability tendency, never deterministic).",
            "कर्क लग्न: मंगल (पंचम/दशमेश) पूर्ण योगकारक हैं; बृहस्पति और चंद्रमा शुभ हैं। शुक्र और बुध कार्यात्मक अशुभ हैं। शनि और सूर्य साहचर्य पर आधारित मारक संवेदनशीलता रखते हैं।",
            [],
        ),
        (
            5, "Leo", "सिंह", 29, 30, "MA", "YOGAKARAKA",
            "Leo Lagna: Mars (4th/9th), Jupiter, and Sun are auspicious (Mars acts as Yogakaraka). Mercury, Venus, and Saturn are functional malefics. Jupiter+Venus conjunction does not yield unmixed yoga. Saturn and Moon carry association-dependent maraka sensitivity (non-deterministic).",
            "सिंह लग्न: मंगल (चतुर्थ/नवमेश), बृहस्पति और सूर्य शुभ हैं (मंगल योगकारक हैं)। बुध, शुक्र और शनि कार्यात्मक अशुभ हैं। गुरु-शुक्र युति पूर्ण शुभफल नहीं देती। शनि और चंद्रमा साहचर्य-आधारित मारक संवेदनशीलता रखते हैं।",
            [],
        ),
        (
            6, "Virgo", "कन्या", 31, 32, "VE", "BENEFIC",
            "Virgo Lagna: Mercury and Venus are auspicious; Venus conjunct Mercury forms strong Yoga. Mars, Jupiter, and Moon are functional malefics. Sun acts according to association. Venus also carries maraka signification due to 2nd lordship (non-deterministic vulnerability tendency).",
            "कन्या लग्न: बुध और शुक्र शुभ हैं; बुध-शुक्र युति प्रबल योग बनाती है। मंगल, बृहस्पति और चंद्रमा कार्यात्मक अशुभ हैं। सूर्य का फल साहचर्य पर निर्भर है। शुक्र द्वितीयेश होने से मारक संवेदनशीलता भी रखते हैं।",
            [],
        ),
        (
            7, "Libra", "तुला", 33, 34, "SA", "YOGAKARAKA",
            "Libra Lagna: Saturn (4th/5th) and Mercury are auspicious (Saturn is the classic single-planet Yogakaraka). Jupiter, Sun, and Mars are functional malefics. Moon and Mercury together form Raja Yoga. Venus is neutral. Mars (and Jupiter/malefics) carry maraka sensitivity (non-deterministic).",
            "तुला लग्न: शनि (चतुर्थ/पंचमेश) और बुध शुभ हैं (शनि प्रमुख योगकारक हैं)। बृहस्पति, सूर्य और मंगल कार्यात्मक अशुभ हैं। चंद्र-बुध युति राजयोग बनाती है। शुक्र सम हैं। मंगल आदि मारक संवेदनशीलता रखते हैं।",
            ["Ch. 34 v. 33 explicitly notes Moon (10th) and Mercury (9th/12th) forming Raja Yoga for Libra Lagna alongside Saturn's single-planet Yogakaraka role."],
        ),
        (
            8, "Scorpio", "वृश्चिक", 35, 36, "JU", "BENEFIC",
            "Scorpio Lagna: Jupiter and Moon are auspicious; Sun (10th) and Moon (9th) are named Yoga Karakas. Mars is neutral. Venus, Mercury, and Saturn are functional malefics and acquire maraka sensitivity (non-deterministic vulnerability tendency).",
            "वृश्चिक लग्न: बृहस्पति और चंद्रमा शुभ हैं; सूर्य (दशमेश) और चंद्रमा (नवमेश) योगकारक कहे गए हैं। मंगल सम हैं। शुक्र, बुध और शनि कार्यात्मक अशुभ होकर मारक संवेदनशीलता रखते हैं।",
            [],
        ),
        (
            9, "Sagittarius", "धनु", 37, 38, "SU", "BENEFIC",
            "Sagittarius Lagna: Mars and Sun are auspicious; Sun (9th) and Mercury (7th/10th) can confer Yoga. Only Venus is singled out as inauspicious. Jupiter is neutral. Saturn and Venus carry maraka sensitivity (non-deterministic vulnerability tendency).",
            "धनु लग्न: मंगल और सूर्य शुभ हैं; सूर्य और बुध योग देने में सक्षम हैं। केवल शुक्र को स्पष्ट अशुभ बताया गया है। बृहस्पति सम हैं। शनि और शुक्र मारक संवेदनशीलता रखते हैं।",
            [],
        ),
        (
            10, "Capricorn", "मकर", 39, 40, "VE", "YOGAKARAKA",
            "Capricorn Lagna: Venus (5th/10th) is the sole superior Yogakaraka; Mercury is auspicious. Mars, Jupiter, and Moon are functional malefics. Sun is neutral. Saturn does not act independently as a maraka; Mars and other malefics carry maraka sensitivity (non-deterministic).",
            "मकर लग्न: शुक्र (पंचम/दशमेश) एकमात्र श्रेष्ठ योगकारक हैं; बुध शुभ हैं। मंगल, बृहस्पति और चंद्रमा कार्यात्मक अशुभ हैं। सूर्य सम हैं। शनि स्वतंत्र मारक नहीं होते; मंगल आदि मारक संवेदनशीलता रखते हैं।",
            [],
        ),
        (
            11, "Aquarius", "कुंभ", 41, 42, "VE", "YOGAKARAKA",
            "Aquarius Lagna: Venus (4th/9th) is the only Raja Yoga Karaka; Saturn is auspicious. Jupiter, Moon, and Mars are functional malefics. Mercury gives mixed/mediocre effects. Jupiter, Sun, and Mars carry maraka sensitivity (non-deterministic).",
            "कुंभ लग्न: शुक्र (चतुर्थ/नवमेश) एकमात्र राजयोगकारक हैं; शनि शुभ हैं। बृहस्पति, चंद्रमा और मंगल कार्यात्मक अशुभ हैं। बुध मिश्रित फल देते हैं। गुरु, सूर्य और मंगल मारक संवेदनशीलता रखते हैं।",
            [],
        ),
        (
            12, "Pisces", "मीन", 43, 44, "MA", "BENEFIC",
            "Pisces Lagna: Mars and Moon are auspicious; Mars and Jupiter form Raja Yoga. Saturn, Venus, Sun, and Mercury are functional malefics. Mars does not act independently as a maraka despite 2nd lordship; Saturn and Mercury carry maraka sensitivity (non-deterministic).",
            "मीन लग्न: मंगल और चंद्रमा शुभ हैं; मंगल और बृहस्पति योग बनाते हैं। शनि, शुक्र, सूर्य और बुध कार्यात्मक अशुभ हैं। द्वितीयेश होने पर भी मंगल स्वतंत्र मारक नहीं होते; शनि और बुध मारक संवेदनशीलता रखते हैं।",
            [],
        ),
    ]

    for sign_num, en_l, hi_l, v_start, v_end, key_planet, expected_nat, en_txt, hi_txt, ambs in lagna_profiles:
        cid = f"V11A-FUN-L{sign_num:02d}"
        clauses.append(
            _clause(
                clause_id=cid,
                parent_passage=f"BPHS-034-LAGNA-{sign_num:02d}",
                chapter=34,
                verse_start=v_start,
                verse_end=v_end,
                category="RELATIONSHIP",
                subject_house=1,
                subject_planet=key_planet,
                reference_frame="FROM_LAGNA",
                conditions={
                    "planet": key_planet,
                    "attribute": "FUNCTIONAL_NATURE",
                    "operator": "EQ",
                    "value": expected_nat,
                },
                outcomes=[
                    _outcome(
                        cid,
                        1,
                        "general",
                        f"lagna_{en_l.lower()}_functional_nature",
                        "SUPPORT",
                        en_txt,
                        hi_txt,
                        ["functional_nature", f"lagna_{en_l.lower()}"],
                    )
                ],
                source_notes=f"BPHS Ch. 34 vv. {v_start}-{v_end} ({en_l} Lagna). Maraka phrasing softened per SCHEMA_V9_V11.md strict safety.",
                ambiguities=ambs,
            )
        )

    return {
        "meta": _meta("RELATIONSHIPS", "functional", 34, 1, 46),
        "clauses": clauses,
    }


def build_compound_relationships() -> dict[str, Any]:
    clauses: list[dict[str, Any]] = []

    # Tatkalika (Temporary) Friendship — Ch. 3 v. 56
    clauses.append(
        _clause(
            clause_id="V11A-CMP-C01",
            parent_passage="BPHS-003-TATKALIKA-FRIEND",
            chapter=3,
            verse_start=56,
            verse_end=56,
            category="RELATIONSHIP",
            subject_house=None,
            subject_planet="MO",
            reference_frame="FROM_PLANET",
            conditions={
                "planet": "MO",
                "attribute": "RELATIVE_HOUSE",
                "reference": "SU",
                "operator": "IN",
                "value": [2, 3, 4, 10, 11, 12],
            },
            outcomes=[
                _outcome(
                    "V11A-CMP-C01",
                    1,
                    "general",
                    "tatkalika_friend",
                    "SUPPORT",
                    "Temporary (Tatkalika) friendship: in a given natal chart, planets placed in the 2nd, 3rd, 4th, 10th, 11th, or 12th house from one another are mutual temporary friends.",
                    "तात्कालिक मैत्री: किसी जन्म कुंडली में परस्पर 2, 3, 4, 10, 11 या 12वें भाव में स्थित ग्रह एक-दूसरे के तात्कालिक मित्र होते हैं।",
                    ["tatkalika_maitri", "temporary_friend"],
                )
            ],
            source_notes="BPHS Ch. 3 v. 56. Matches parashar.contracts.dignity.TEMPORARY_FRIEND_HOUSES.",
        )
    )

    clauses.append(
        _clause(
            clause_id="V11A-CMP-C02",
            parent_passage="BPHS-003-TATKALIKA-ENEMY",
            chapter=3,
            verse_start=56,
            verse_end=56,
            category="RELATIONSHIP",
            subject_house=None,
            subject_planet="MO",
            reference_frame="FROM_PLANET",
            conditions={
                "planet": "MO",
                "attribute": "RELATIVE_HOUSE",
                "reference": "SU",
                "operator": "IN",
                "value": [1, 5, 6, 7, 8, 9],
            },
            outcomes=[
                _outcome(
                    "V11A-CMP-C02",
                    1,
                    "general",
                    "tatkalika_enemy",
                    "CAUTION",
                    "Temporary (Tatkalika) enmity: in a given natal chart, planets placed in the 1st, 5th, 6th, 7th, 8th, or 9th house from one another are mutual temporary enemies.",
                    "तात्कालिक शत्रुता: किसी जन्म कुंडली में परस्पर 1, 5, 6, 7, 8 या 9वें भाव में स्थित ग्रह एक-दूसरे के तात्कालिक शत्रु होते हैं।",
                    ["tatkalika_maitri", "temporary_enemy"],
                )
            ],
            source_notes="BPHS Ch. 3 v. 56. Complement of TEMPORARY_FRIEND_HOUSES.",
        )
    )

    # Panchadha Maitri (5-fold compound relationship) — Ch. 3 vv. 57-58
    tiers = [
        ("V11A-CMP-C03", "ADHI_MITRA", "SUPPORT",
         "Adhi Mitra (Extreme/Great Friend): Natural Friend (+1) + Temporary Friend (+1) = +2.",
         "अधिमित्र (परम मित्र): नैसर्गिक मित्र (+1) + तात्कालिक मित्र (+1) = +2।"),
        ("V11A-CMP-C04", "MITRA", "SUPPORT",
         "Mitra (Friend): Friend (+1) on one count combined with Neutral (0) on the other = +1.",
         "मित्र: एक गणना में मित्र (+1) तथा दूसरी में सम (0) = +1।"),
        ("V11A-CMP-C05", "SAMA", "NEUTRAL",
         "Sama (Neutral/Equal): Friend (+1) on one count combined with Enemy (-1) on the other = 0.",
         "सम (तटस्थ): एक गणना में मित्र (+1) तथा दूसरी में शत्रु (-1) = 0।"),
        ("V11A-CMP-C06", "SHATRU", "CAUTION",
         "Shatru (Enemy): Enemy (-1) on one count combined with Neutral (0) on the other = -1.",
         "शत्रु: एक गणना में शत्रु (-1) तथा दूसरी में सम (0) = -1।"),
        ("V11A-CMP-C07", "ADHI_SHATRU", "CAUTION",
         "Adhi Shatru (Extreme/Great Enemy): Natural Enemy (-1) + Temporary Enemy (-1) = -2.",
         "अधिशत्रु (परम शत्रु): नैसर्गिक शत्रु (-1) + तात्कालिक शत्रु (-1) = -2।"),
    ]
    for cid, code, direction, en_txt, hi_txt in tiers:
        clauses.append(
            _clause(
                clause_id=cid,
                parent_passage=f"BPHS-003-PANCHADHA-{code}",
                chapter=3,
                verse_start=57,
                verse_end=58,
                category="RELATIONSHIP",
                subject_house=None,
                subject_planet=None,
                reference_frame="GLOBAL",
                conditions=None,
                outcomes=[
                    _outcome(
                        cid,
                        1,
                        "general",
                        f"panchadha_{code.lower()}",
                        direction,
                        en_txt,
                        hi_txt,
                        ["panchadha_maitri", code.lower()],
                    )
                ],
                source_notes="BPHS Ch. 3 vv. 57-58. Exact 5-tier score matches parashar.contracts.dignity.relation_code().",
                ambiguities=[
                    "Because Tatkalika (temporary) relationship is strictly binary (+1 or -1) in BPHS Ch. 3 v. 56, neutrality (0) enters the sum only from the Naisargika (natural) relationship.",
                ],
            )
        )

    # Ratio of Effects by dignity/relationship — Ch. 3 vv. 59-60
    clauses.append(
        _clause(
            clause_id="V11A-CMP-C08",
            parent_passage="BPHS-003-DIGNITY-RATIO",
            chapter=3,
            verse_start=59,
            verse_end=60,
            category="RELATIONSHIP",
            subject_house=None,
            subject_planet="SU",
            reference_frame="GLOBAL",
            conditions={
                "planet": "SU",
                "attribute": "DIGNITY",
                "operator": "IN",
                "value": ["EXALTED", "MOOLATRIKONA", "OWN", "FRIEND"],
            },
            outcomes=[
                _outcome(
                    "V11A-CMP-C08",
                    1,
                    "general",
                    "ratio_of_effects",
                    "SUPPORT",
                    "Classical dignity proportion (BPHS Ch. 3 vv. 59-60): auspicious yield is full (1) in Exaltation, 3/4 in Moolatrikona, 1/2 in Own sign, 1/4 in Friendly sign, 1/8 in Neutral sign, and nil (0) in Debilitation or Enemy sign; inauspicious proportion reverses this scale.",
                    "शास्त्रीय फलानुपात (अध्याय 3, श्लोक 59-60): शुभ फल उच्च राशि में पूर्ण (1), मूलत्रिकोण में 3/4, स्वराशि में 1/2, मित्र राशि में 1/4, सम राशि में 1/8 तथा नीच/शत्रु राशि में शून्य (0) होता है; अशुभ फल का अनुपात इसके विपरीत होता है।",
                    ["dignity_ratio", "compound_relationship"],
                )
            ],
            source_notes="BPHS Ch. 3 vv. 59-60.",
            ambiguities=[
                "Some classical traditions treat 'Friendly/Enemy sign' in Ch. 3 vv. 59-60 using Panchadha Maitri (compound) rather than Naisargika Maitri (natural) alone.",
            ],
        )
    )

    return {
        "meta": _meta("RELATIONSHIPS", "compound", 3, 56, 60),
        "clauses": clauses,
    }


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def main() -> None:
    outputs = {
        CLASSICAL_DIR / "aspects" / "graha_drishti.json": build_graha_drishti(),
        CLASSICAL_DIR / "aspects" / "rashi_drishti.json": build_rashi_drishti(),
        CLASSICAL_DIR / "relationships" / "natural.json": build_natural_relationships(),
        CLASSICAL_DIR / "relationships" / "functional.json": build_functional_relationships(),
        CLASSICAL_DIR / "relationships" / "compound.json": build_compound_relationships(),
    }
    for path, data in outputs.items():
        _write_json(path, data)
        n_clauses = len(data["clauses"])
        n_outcomes = sum(len(c["outcomes"]) for c in data["clauses"])
        print(f"Wrote {path.relative_to(ROOT)}: {n_clauses} clauses, {n_outcomes} outcomes")


if __name__ == "__main__":
    main()
