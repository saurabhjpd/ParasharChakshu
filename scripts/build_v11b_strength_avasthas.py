#!/usr/bin/env python3
"""Build V11B classical knowledge JSON files for Shadbala, Bhavabala & Avasthas.

Source: Brihat Parashara Hora Shastra (Santhanam English translation, S3 PDF)
  - Ch. 27: Evaluation of Strengths (Shadbala & Bhavabala)
  - Ch. 28: Ishta & Kashta Bala (with Saptavargaja / Vimshopaka-adjacent context)
  - Ch. 45: Avasthas of Planets (Baladi, Jagradadi, Deeptadi, Lajjitadi, Shayanadi)

Outputs under src/parashar/knowledge/classical/strength/:
  - shadbala.json
  - bhavabala.json
  - avasthas.json

All clauses and outcomes strictly preserve:
  - expert_review_status: "NOT_REVIEWED"
  - scoring_eligibility: false
  - status: "YELLOW"
  - bilingual EN + HI outcomes
  - explicit ambiguities
  - NO invented nodal Shadbala threshold for Rahu (RA) or Ketu (KE)
  - NO deterministic death, medical diagnoses, or guaranteed adverse outcomes
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = REPO_ROOT / "src" / "parashar" / "knowledge" / "classical" / "strength"

SOURCE_BOOK = "Brihat Parashara Hora Shastra"
SOURCE_EDITION = "BPHS_SANTHANAM_S3_PDF"
SOURCE_URL = "https://vedic-astro.s3.amazonaws.com/books/bhrihat_parasara_hora_shastra.pdf"

CANONICAL_SHADBALA_RUPAS: dict[str, float] = {
    "SU": 6.5,
    "MO": 6.0,
    "MA": 5.0,
    "ME": 7.0,
    "JU": 6.5,
    "VE": 5.5,
    "SA": 5.0,
}

CANONICAL_SHADBALA_VIRUPAS: dict[str, int] = {
    "SU": 390,
    "MO": 360,
    "MA": 300,
    "ME": 420,
    "JU": 390,
    "VE": 330,
    "SA": 300,
}

PLANET_NAMES: dict[str, tuple[str, str]] = {
    "SU": ("Sun", "सूर्य"),
    "MO": ("Moon", "चन्द्र"),
    "MA": ("Mars", "मंगल"),
    "ME": ("Mercury", "बुध"),
    "JU": ("Jupiter", "गुरु"),
    "VE": ("Venus", "शुक्र"),
    "SA": ("Saturn", "शनि"),
    "RA": ("Rahu", "राहु"),
    "KE": ("Ketu", "केतु"),
}


def _src(chapter: int, verse_start: int, verse_end: int) -> dict[str, Any]:
    return {
        "book": SOURCE_BOOK,
        "edition": SOURCE_EDITION,
        "chapter": chapter,
        "verse_start": verse_start,
        "verse_end": verse_end,
    }


def _meta(
    module: str,
    chapter: int,
    verse_start: int,
    verse_end: int,
    **extra: Any,
) -> dict[str, Any]:
    out: dict[str, Any] = {
        "domain_group": "STRENGTH",
        "module": module,
        "source": {
            "book": SOURCE_BOOK,
            "edition": SOURCE_EDITION,
            "url": SOURCE_URL,
            "chapter": chapter,
            "verse_start": verse_start,
            "verse_end": verse_end,
        },
    }
    out.update(extra)
    return out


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
    unconditional: bool,
    conditions: dict[str, Any],
    outcomes: list[dict[str, Any]],
    source_notes: str,
    ambiguities: list[str] | None = None,
    exceptions: list[dict[str, Any]] | None = None,
    cancellations: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    return {
        "clause_id": clause_id,
        "parent_passage": parent_passage,
        "source": _src(chapter, verse_start, verse_end),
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
        "status": "YELLOW",
    }


def build_shadbala() -> dict[str, Any]:
    """Build shadbala.json from BPHS Ch. 27 (and Ch. 28 Ishta/Kashta context)."""
    clauses: list[dict[str, Any]] = []

    # --- 1. Six primary Shadbala components (Ch. 27 intro & vv. 1–25) ---
    primary_components = [
        (
            "V11B-SHADBALA-COMP-01",
            "BPHS-027-STHANA-BALA",
            1,
            6,
            "sthana_bala",
            "SUPPORT",
            (
                "Sthana Bala (positional strength) aggregates five sub-strengths: Uchcha Bala "
                "(distance from deep debilitation divided by 3), Saptavargaja Bala (dignity across "
                "Rashi, Hora, Drekkana, Saptamsha, Navamsha, Dvadashamsha, and Trimshamsha), "
                "Ojayugmarashyamsha Bala (Moon/Venus in even signs/Navamshas; others in odd), "
                "Kendradi Bala (Kendra full, Panaphara half, Apoklima quarter), and Drekkana Bala "
                "(male/female/neutral planets in 1st/2nd/3rd decanate)."
            ),
            (
                "स्थान बल (स्थिति-जनित बल) पाँच उप-बलों का योग है: उच्च बल (परम नीच बिंदु से "
                "दूरी को 3 से भाग देकर), सप्तवर्गज बल (राशि, होरा, द्रेष्काण, सप्तांश, नवांश, "
                "द्वादशांश और त्रिंशांश में मर्यादा), ओजयुग्मराश्यंश बल (चन्द्र/शुक्र सम राशि/नवांश "
                "में तथा अन्य विषम में), केन्द्रादि बल (केन्द्र पूर्ण, पणफर आधा, आपोक्लिम चौथाई), "
                "और द्रेष्काण बल (पुरुष/स्त्री/नपुंसक ग्रह क्रमशः प्रथम/द्वितीय/तृतीय द्रेष्काण में)।"
            ),
            "BPHS Ch. 27 intro and vv. 1–6.",
            [
                "Saptavargaja Virupas in Ch. 27 vv. 2–4 list 45/30/20/15/10/4/2 for "
                "Moolatrikona, Svasth, Pramudit, Shant, Din, Dukhita, Khal, omitting separate "
                "exaltation/great-enemy entries compared to some later commentaries."
            ],
        ),
        (
            "V11B-SHADBALA-COMP-02",
            "BPHS-027-DIG-BALA",
            7,
            7,
            "dig_bala",
            "SUPPORT",
            (
                "Dig Bala (directional strength) measures angular distance from each planet's "
                "weakest cardinal cusp divided by 3 (capped at 180 degrees arc, max 60 Virupas): "
                "Sun and Mars peak at the 10th house (nadir subtracted), Jupiter and Mercury at "
                "the 1st house (7th subtracted), Moon and Venus at the 4th house (10th subtracted), "
                "and Saturn at the 7th house (Lagna subtracted)."
            ),
            (
                "दिग्बल (दिशा-जनित बल) प्रत्येक ग्रह की उसकी निर्बलतम केन्द्र भाव से कोणीय दूरी "
                "को 3 से भाग देकर निकाला जाता है (अधिकतम 180° चाप / 60 विरूप): सूर्य और मंगल "
                "दशम भाव में (चतुर्थ घटाकर), गुरु और बुध लग्न में (सप्तम घटाकर), चन्द्र और शुक्र "
                "चतुर्थ भाव में (दशम घटाकर), तथा शनि सप्तम भाव में (लग्न घटाकर) पूर्ण बली होते हैं।"
            ),
            "BPHS Ch. 27 v. 7.",
            [
                "Santhanam's translation writes '4th House (Nadir)' for Sun/Mars; modern "
                "ephemerides use the exact Sripati/Bhava cusp or Whole-Sign midpoint, which can "
                "shift Virupas near cusp boundaries."
            ],
        ),
        (
            "V11B-SHADBALA-COMP-03",
            "BPHS-027-KALA-BALA",
            8,
            17,
            "kala_bala",
            "SUPPORT",
            (
                "Kala Bala (temporal strength) combines Nathonnata Bala (diurnal/nocturnal; "
                "Mercury always full), Paksha Bala (lunar phase; benefics receive Moon-Sun arc/3, "
                "malefics receive 60 minus that value), Tribhaga Bala (1/3 parts of day/night; "
                "Jupiter always full), Varsha-Masa-Dina-Hora Bala (15, 30, 45, 60 Virupas), "
                "Ayana Bala (equinoctial declination; Sun's doubled), and Yuddha Bala "
                "(adjustments from planetary war)."
            ),
            (
                "काल बल (समय-जनित बल) में नतोन्नत बल (दिन/रात्रि बल; बुध सर्वदा पूर्ण), पक्ष बल "
                "(तिथि/शुक्ल-कृष्ण पक्ष अनुसार), त्रिभाग बल (दिन-रात के तीन भाग; गुरु सर्वदा पूर्ण), "
                "वर्ष-मास-दिन-होरा बल (क्रमशः 15, 30, 45, 60 विरूप), अयन बल (क्रांति अनुसार; "
                "सूर्य का दोगुना), और युद्ध बल (ग्रह युद्ध से समायोजन) सम्मिलित हैं।"
            ),
            "BPHS Ch. 27 vv. 8–17.",
            [
                "Santhanam notes two methods for Ayana Bala: classical Khanda table (45, 33, 12) "
                "and modern declination approximation (23°27' ± Kranti) * 1.2793."
            ],
        ),
        (
            "V11B-SHADBALA-COMP-04",
            "BPHS-027-CHESHTA-BALA",
            18,
            25,
            "cheshta_bala",
            "SUPPORT",
            (
                "Cheshta Bala (motional strength) reflects apparent motion: Sun's Cheshta Bala "
                "equals its Ayana Bala, Moon's equals its Paksha Bala, and Mars through Saturn "
                "derive Cheshta Bala from Cheshta Kendra (mean/true longitude midpoint subtracted "
                "from Seeghrochcha, converted to degrees and divided by 3). Eight motion grades "
                "(Vakra 60, Anuvakra 30, Vikala 15, Manda 30, Mandatara 15, Sama 7.5, Chara 45, "
                "Atichara 30) are also enumerated."
            ),
            (
                "चेष्टा बल (गति-जनित बल) ग्रह की दृश्य गति दर्शाता है: सूर्य का चेष्टा बल उसके "
                "अयन बल के समान, चन्द्र का पक्ष बल के समान होता है, तथा मंगल से शनि का चेष्टा "
                "केन्द्र से गणना करके निकाला जाता है। आठ गतियाँ (वक्र 60, अनुवक्र 30, विकल 15, "
                "मंद 30, मंदतर 15, सम 7.5, चर 45, अतिचर 30 विरूप) भी वर्णित हैं।"
            ),
            "BPHS Ch. 27 vv. 18, 21–25.",
            [
                "BPHS lists both the continuous Cheshta Kendra formula (vv. 24–25) and discrete "
                "8-motion Virupa weights (vv. 21–23) without specifying whether one supersedes the other."
            ],
        ),
        (
            "V11B-SHADBALA-COMP-05",
            "BPHS-027-NAISARGIKA-BALA",
            14,
            14,
            "naisargika_bala",
            "SUPPORT",
            (
                "Naisargika Bala (natural inherent strength) is fixed across all charts by "
                "dividing 1 Rupa (60 Virupas) by 7 and multiplying by 1 through 7 in order: "
                "Saturn 8.57, Mars 17.14, Mercury 25.71, Jupiter 34.29, Venus 42.86, "
                "Moon 51.43, and Sun 60.00 Virupas."
            ),
            (
                "नैसर्गिक बल (स्वाभाविक बल) सभी कुंडलियों में स्थिर होता है (1 रूप = 60 विरूप को "
                "7 से भाग देकर क्रमशः 1 से 7 से गुणा करने पर): शनि 8.57, मंगल 17.14, बुध 25.71, "
                "गुरु 34.29, शुक्र 42.86, चन्द्र 51.43, और सूर्य 60.00 विरूप।"
            ),
            "BPHS Ch. 27 v. 14.",
            [],
        ),
        (
            "V11B-SHADBALA-COMP-06",
            "BPHS-027-DRIK-BALA",
            19,
            19,
            "drik_bala",
            "SUPPORT",
            (
                "Drik Bala (aspectual strength) reduces a planet's strength by one-fourth of the "
                "malefic aspect Pinda received and adds one-fourth of the benefic aspect Pinda "
                "received, with Mercury and Jupiter receiving full aspectual credit in Santhanam's "
                "rendering."
            ),
            (
                "दृक् बल (दृष्टि-जनित बल) के अनुसार ग्रह पर पड़ने वाली अशुभ दृष्टि पिंड का चौथाई "
                "घटाया जाता है और शुभ दृष्टि पिंड का चौथाई जोड़ा जाता है; संथानम अनुवाद में बुध "
                "तथा गुरु की पूर्ण दृष्टि जोड़ने का विशेष नियम भी उल्लिखित है।"
            ),
            "BPHS Ch. 27 v. 19.",
            [
                "Santhanam v. 19 states 'Super add the entire Aspect of Mercury and Jupiter'; "
                "some classical implementations treat Jupiter/Mercury as adding +1/4 like other "
                "benefics while others add full aspectual strength."
            ],
        ),
    ]

    for cid, parent, vs, ve, event, direction, en, hi, notes, amb in primary_components:
        clauses.append(
            _clause(
                clause_id=cid,
                parent_passage=parent,
                chapter=27,
                verse_start=vs,
                verse_end=ve,
                category="STRENGTH",
                subject_house=None,
                subject_planet=None,
                reference_frame="PLANET_SELF",
                unconditional=True,
                conditions={},
                outcomes=[_outcome(cid, 1, "strength", event, direction, en, hi)],
                source_notes=notes,
                ambiguities=amb,
            )
        )

    # --- 2. Planetary war (Graha Yuddha) adjustment (Ch. 27 v. 20) ---
    cid = "V11B-SHADBALA-YUDDHA-01"
    clauses.append(
        _clause(
            clause_id=cid,
            parent_passage="BPHS-027-GRAHA-YUDDHA",
            chapter=27,
            verse_start=20,
            verse_end=20,
            category="STRENGTH",
            subject_house=None,
            subject_planet=None,
            reference_frame="PLANET_SELF",
            unconditional=True,
            conditions={},
            outcomes=[
                _outcome(
                    cid,
                    1,
                    "strength",
                    "graha_yuddha_adjustment",
                    "MIXED",
                    (
                        "When two starry planets (Mars through Saturn) engage in planetary war "
                        "(Graha Yuddha), the difference between their Shadbala totals is added to "
                        "the victor's Shadbala and subtracted from the vanquished planet's Shadbala."
                    ),
                    (
                        "जब दो ताराग्रह (मंगल से शनि) ग्रह युद्ध में संलग्न हों, तो दोनों के षड्बल "
                        "का अंतर विजेता ग्रह के षड्बल में जोड़ा जाता है और पराजित ग्रह के षड्बल से "
                        "घटाया जाता है।"
                    ),
                )
            ],
            source_notes="BPHS Ch. 27 v. 20.",
            ambiguities=[
                "Ch. 27 v. 20 defines the Shadbala transfer but does not itself specify the orb "
                "or victor criterion (e.g., northern latitude vs brightness vs longitude)."
            ],
        )
    )

    # --- 3. Canonical Rupa thresholds (Ch. 27 vv. 32–33) — executable per 7 planets ---
    for pid, rupa in CANONICAL_SHADBALA_RUPAS.items():
        en_name, hi_name = PLANET_NAMES[pid]
        virupa = CANONICAL_SHADBALA_VIRUPAS[pid]
        amb: list[str] = []
        strong_dir = "SUPPORT"
        extra_en = ""
        extra_hi = ""
        if pid == "SA":
            strong_dir = "MIXED"
            extra_en = (
                " Note BPHS Ch. 27 vv. 32–33 caveat: Saturn's extreme strength may confer "
                "endurance/longevity alongside hardships or heavy responsibilities."
            )
            extra_hi = (
                " बृहत्पाराशर होराशास्त्र अ. 27 श्लोक 32–33 के अनुसार शनि का अत्यधिक बल "
                "दीर्घायु/सहनशक्ति के साथ-साथ कष्ट या भारी उत्तरदायित्व भी दे सकता है।"
            )
            amb.append(
                "BPHS Ch. 27 vv. 32–33 uniquely notes mixed consequences for Saturn when "
                "extremely strong."
            )

        cid_s = f"V11B-SHADBALA-THR-{pid}-STRONG"
        clauses.append(
            _clause(
                clause_id=cid_s,
                parent_passage="BPHS-027-REQUIRED-RUPAS",
                chapter=27,
                verse_start=32,
                verse_end=33,
                category="STRENGTH",
                subject_house=None,
                subject_planet=pid,
                reference_frame="PLANET_SELF",
                unconditional=False,
                conditions={
                    "planet": pid,
                    "attribute": "SHADBALA",
                    "operator": "GTE",
                    "value": rupa,
                },
                outcomes=[
                    _outcome(
                        cid_s,
                        1,
                        "strength",
                        f"{pid.lower()}_shadbala_strong",
                        strong_dir,
                        (
                            f"{en_name} meets or exceeds its canonical Shadbala threshold of "
                            f"{rupa} Rupas ({virupa} Virupas), enabling fuller expression of its "
                            f"significations.{extra_en}"
                        ),
                        (
                            f"{hi_name} अपने मानक षड्बल मानदंड {rupa} रूप ({virupa} विरूप) के "
                            f"बराबर या उससे अधिक है, जिससे वह अपने कारकत्वों का बेहतर फल देने में "
                            f"सक्षम होता है।{extra_hi}"
                        ),
                    )
                ],
                source_notes=(
                    f"BPHS Ch. 27 vv. 32–33 canonical minimum for {en_name}: "
                    f"{virupa} Virupas ({rupa} Rupas)."
                ),
                ambiguities=amb,
            )
        )

        cid_w = f"V11B-SHADBALA-THR-{pid}-WEAK"
        clauses.append(
            _clause(
                clause_id=cid_w,
                parent_passage="BPHS-027-REQUIRED-RUPAS",
                chapter=27,
                verse_start=32,
                verse_end=33,
                category="STRENGTH",
                subject_house=None,
                subject_planet=pid,
                reference_frame="PLANET_SELF",
                unconditional=False,
                conditions={
                    "planet": pid,
                    "attribute": "SHADBALA",
                    "operator": "LT",
                    "value": rupa,
                },
                outcomes=[
                    _outcome(
                        cid_w,
                        1,
                        "strength",
                        f"{pid.lower()}_shadbala_below_threshold",
                        "CAUTION",
                        (
                            f"{en_name} falls below its canonical Shadbala threshold of "
                            f"{rupa} Rupas ({virupa} Virupas), indicating reduced capacity to "
                            "deliver its promised results consistently."
                        ),
                        (
                            f"{hi_name} अपने मानक षड्बल मानदंड {rupa} रूप ({virupa} विरूप) से "
                            "कम है, जो इसके शुभ फलों की पूर्ण अभिव्यक्ति में कमी दर्शाता है।"
                        ),
                    )
                ],
                source_notes=(
                    f"BPHS Ch. 27 vv. 32–33 canonical minimum for {en_name}: "
                    f"{virupa} Virupas ({rupa} Rupas)."
                ),
                ambiguities=[],
            )
        )

    # --- 4. Dig Bala peak-house executable checks (Ch. 27 v. 7) ---
    dig_peaks = [
        ("SU", 10),
        ("MA", 10),
        ("JU", 1),
        ("ME", 1),
        ("MO", 4),
        ("VE", 4),
        ("SA", 7),
    ]
    for pid, peak_house in dig_peaks:
        en_name, hi_name = PLANET_NAMES[pid]
        cid = f"V11B-SHADBALA-DIG-{pid}"
        clauses.append(
            _clause(
                clause_id=cid,
                parent_passage="BPHS-027-DIG-BALA",
                chapter=27,
                verse_start=7,
                verse_end=7,
                category="STRENGTH",
                subject_house=peak_house,
                subject_planet=pid,
                reference_frame="FROM_LAGNA",
                unconditional=False,
                conditions={
                    "planet": pid,
                    "attribute": "HOUSE",
                    "operator": "EQ",
                    "value": peak_house,
                },
                outcomes=[
                    _outcome(
                        cid,
                        1,
                        "strength",
                        f"{pid.lower()}_dig_bala_peak",
                        "SUPPORT",
                        (
                            f"{en_name} occupies house {peak_house}, its classical zone of "
                            "maximum directional strength (Dig Bala)."
                        ),
                        (
                            f"{hi_name} भाव {peak_house} में स्थित है, जो इसका शास्त्रीय "
                            "सर्वाधिक दिग्बल स्थान है।"
                        ),
                    )
                ],
                source_notes=f"BPHS Ch. 27 v. 7 directional strength peak for {en_name}.",
                ambiguities=[
                    "Exact Dig Bala uses angular degrees from the nadir/ascendant/descendant/"
                    "midheaven cusp rather than whole-sign house occupancy alone."
                ],
            )
        )

    # --- 5. Component minimums discrepancy (Ch. 27 vv. 34–36) ---
    cid = "V11B-SHADBALA-SUBMIN-01"
    clauses.append(
        _clause(
            clause_id=cid,
            parent_passage="BPHS-027-COMPONENT-MINIMUMS",
            chapter=27,
            verse_start=34,
            verse_end=36,
            category="STRENGTH",
            subject_house=None,
            subject_planet=None,
            reference_frame="PLANET_SELF",
            unconditional=True,
            conditions={},
            outcomes=[
                _outcome(
                    cid,
                    1,
                    "strength",
                    "component_minimum_virupas",
                    "MIXED",
                    (
                        "BPHS Ch. 27 vv. 34–36 lists component Virupa benchmarks grouped as: "
                        "Jupiter/Mercury/Sun (165, 35, 50, 112, 30), Moon/Venus "
                        "(133, 50, 30, 100, 40), and Mars/Saturn (96, 30, 40, 67, 20) for "
                        "Sthana, Dig, Kala, Cheshta, and Ayana Balas respectively in Santhanam's text."
                    ),
                    (
                        "बृहत्पाराशर होराशास्त्र अ. 27 श्लोक 34–36 में उप-बलों के न्यूनतम विरूप "
                        "मानदंड इस प्रकार दिए हैं: गुरु/बुध/सूर्य (165, 35, 50, 112, 30), चन्द्र/शुक्र "
                        "(133, 50, 30, 100, 40), तथा मंगल/शनि (96, 30, 40, 67, 20) — स्थान, दिग्, "
                        "काल, चेष्टा एवं अयन बल के क्रम में (संथानम पाठानुसार)।"
                    ),
                )
            ],
            source_notes="BPHS Ch. 27 vv. 34–36.",
            ambiguities=[
                "Notice the sums (392, 353, 253) do not equal the total Pinda thresholds in "
                "vv. 32–33 (390/420, 360/330, 300), and several commentators treat the 4th "
                "value (112/100/67) as Kala Bala and the 3rd (50/30/40) as Cheshta Bala. "
                "Total Rupa thresholds from vv. 32–33 remain the canonical benchmark."
            ],
        )
    )

    # --- 6. Explicit nodal exclusion (Ch. 27 intro) ---
    cid = "V11B-SHADBALA-NODES-EXCLUDED"
    clauses.append(
        _clause(
            clause_id=cid,
            parent_passage="BPHS-027-NODAL-EXCLUSION",
            chapter=27,
            verse_start=1,
            verse_end=1,
            category="STRENGTH",
            subject_house=None,
            subject_planet=None,
            reference_frame="PLANET_SELF",
            unconditional=True,
            conditions={},
            outcomes=[
                _outcome(
                    cid,
                    1,
                    "strength",
                    "nodes_excluded_from_shadbala",
                    "MIXED",
                    (
                        "Shadbala is computed strictly for the seven classical planets (Sun through "
                        "Saturn). Rahu and Ketu are explicitly excluded, so no canonical Rupa "
                        "threshold exists for the lunar nodes."
                    ),
                    (
                        "षड्बल की गणना केवल सात पारंपरिक ग्रहों (सूर्य से शनि) के लिए की जाती है। "
                        "राहु और केतु को स्पष्ट रूप से बाहर रखा गया है, अतः उनके लिए कोई मानक रूप "
                        "मानदंड नहीं है।"
                    ),
                )
            ],
            source_notes=(
                "BPHS Ch. 27 opening prose: 'These strengths are computed for the seven "
                "Planets from Sun to Saturn. The nodes are not considered.'"
            ),
            ambiguities=[
                "Do NOT invent or impute a Shadbala Rupa threshold for RA or KE. Nodal strength "
                "must be evaluated qualitatively via dispositor, dignity conventions, conjunctions, "
                "and aspects."
            ],
        )
    )

    # --- 7. Strongest-planet mediation of house effects (Ch. 27 vv. 37–38) ---
    cid = "V11B-SHADBALA-MEDIATION-01"
    clauses.append(
        _clause(
            clause_id=cid,
            parent_passage="BPHS-027-HOUSE-MEDIATION",
            chapter=27,
            verse_start=37,
            verse_end=38,
            category="STRENGTH",
            subject_house=None,
            subject_planet=None,
            reference_frame="FROM_LAGNA",
            unconditional=True,
            conditions={},
            outcomes=[
                _outcome(
                    cid,
                    1,
                    "strength",
                    "strongest_planet_delivers_effects",
                    "SUPPORT",
                    (
                        "Yogas and house significations manifest most prominently through the "
                        "strongest planet associated with that house or yoga."
                    ),
                    (
                        "किसी भाव या योग से संबंधित फल मुख्यतः उस भाव या योग से जुड़े सर्वाधिक "
                        "बली ग्रह के माध्यम से प्रकट होते हैं।"
                    ),
                )
            ],
            source_notes="BPHS Ch. 27 vv. 37–38.",
            ambiguities=[],
        )
    )

    # --- 8. Ch. 28 Ishta Phala, Kasht Phala & Subhanka context ---
    ch28_clauses = [
        (
            "V11B-SHADBALA-CH28-ISHTA-01",
            "BPHS-028-ISHTA-KASHTA",
            1,
            6,
            "ishta_kashta_phala",
            "MIXED",
            (
                "Ishta Phala (benefic tendency) and Kashta Phala (malefic tendency) synthesize "
                "Uchcha Rashmi (exaltation rays) and Cheshta Rashmi (motional rays) on a 0–60 "
                "scale, where Isht = ((Uchcha - 1)*10 + (Cheshta - 1)*10) / 2 and Kasht = 60 - Isht. "
                "These rays guide Dasha result tendencies."
            ),
            (
                "इष्ट फल (शुभ प्रवृत्ति) और कष्ट फल (अशुभ प्रवृत्ति) उच्च रश्मि और चेष्टा रश्मि "
                "के आधार पर 0–60 के पैमाने पर निकाले जाते हैं: इष्ट = ((उच्च - 1)*10 + "
                "(चेष्टा - 1)*10) / 2 और कष्ट = 60 - इष्ट। ये दशा फल की दिशा समझने में सहायक होते हैं।"
            ),
            "BPHS Ch. 28 vv. 1–6.",
            [
                "Santhanam's Ch. 28 formula gives Sun's Cheshta Kendra as Sayana Sun + 3 Rashis, "
                "whereas some modern tools use ayanamsa-adjusted Sun directly or geometric mean "
                "sqrt(Uchcha_Bala * Cheshta_Bala)."
            ],
        ),
        (
            "V11B-SHADBALA-CH28-SUBHANKA-01",
            "BPHS-028-SAPTA-VARGA-SUBHANKA",
            7,
            14,
            "saptavarga_subhanka",
            "SUPPORT",
            (
                "Ch. 28 assigns Subhankas (auspicious points) by dignity: 60 (exaltation), "
                "45 (Moolatrikona), 30 (own), 22 (great friend), 15 (friend), 8 (neutral), "
                "4 (enemy), 2 (great enemy), and 0 (debilitation); Asubhanka = 60 - Subhanka. "
                "In other Vargas these values are halved. First five ranks are auspicious, "
                "sixth neutral, and last three inauspicious."
            ),
            (
                "अध्याय 28 के अनुसार शुभंक: उच्च 60, मूलत्रिकोण 45, स्वराशि 30, अधिमित्र 22, मित्र 15, "
                "सम 8, शत्रु 4, अधिशत्रु 2, और नीच 0; अशुभंक = 60 - शुभंक। अन्य वर्गों में ये मान "
                "आधे हो जाते हैं। प्रथम पाँच शुभ, छठा सम और अंतिम तीन अशुभ माने जाते हैं।"
            ),
            "BPHS Ch. 28 vv. 7–14.",
            [
                "Unlike Vimshopaka Bala (which weights 6/7/10/16 Vargas summing to 20 points), "
                "BPHS Ch. 28 here describes Saptavarga Subhanka/Asubhanka scoring on a 0–60 scale; "
                "this file does NOT fabricate Vimshopaka weights from Ch. 28."
            ],
        ),
    ]
    for cid, parent, vs, ve, event, direction, en, hi, notes, amb in ch28_clauses:
        clauses.append(
            _clause(
                clause_id=cid,
                parent_passage=parent,
                chapter=28,
                verse_start=vs,
                verse_end=ve,
                category="STRENGTH",
                subject_house=None,
                subject_planet=None,
                reference_frame="PLANET_SELF",
                unconditional=True,
                conditions={},
                outcomes=[_outcome(cid, 1, "strength", event, direction, en, hi)],
                source_notes=notes,
                ambiguities=amb,
            )
        )

    return {
        "meta": _meta(
            "shadbala",
            27,
            1,
            40,
            additional_chapters=[{"chapter": 28, "verse_start": 1, "verse_end": 20}],
            primary_components=[
                "STHANA_BALA",
                "DIG_BALA",
                "KALA_BALA",
                "CHESHTA_BALA",
                "NAISARGIKA_BALA",
                "DRIK_BALA",
            ],
            canonical_rupa_thresholds=CANONICAL_SHADBALA_RUPAS,
            canonical_virupa_thresholds=CANONICAL_SHADBALA_VIRUPAS,
            excluded_planets=["RA", "KE"],
            nodal_threshold_policy=(
                "NO canonical Shadbala threshold exists for RA/KE in BPHS Ch. 27; "
                "never invent nodal Rupa thresholds."
            ),
        ),
        "clauses": clauses,
    }


def build_bhavabala() -> dict[str, Any]:
    """Build bhavabala.json from BPHS Ch. 27 vv. 26–31 & Ch. 28 vv. 15–20."""
    clauses: list[dict[str, Any]] = []

    bhava_components = [
        (
            "V11B-BHAVABALA-COMP-01",
            "BPHS-027-BHAVA-ADHIPATI-BALA",
            27,
            29,
            29,
            "bhava_adhipati_bala",
            "SUPPORT",
            (
                "Bhava Adhipati Bala adds the net Shadbala strength acquired by the lord of "
                "a house to that house's total strength. A strong house lord elevates the "
                "house's capacity to manifest its significations."
            ),
            (
                "भावाधिपति बल के अंतर्गत संबंधित भाव के स्वामी ग्रह का संपूर्ण षड्बल उस भाव के "
                "कुल बल में जोड़ा जाता है। बली भावेश भाव के फलों को सुदृढ़ करता है।"
            ),
            "BPHS Ch. 27 v. 29 ('superadd the strength, acquired by the Lord of that House').",
            [
                "BPHS Ch. 27 does not prescribe a single universal minimum Rupa threshold for "
                "total Bhavabala analogous to the 7-planet Shadbala table."
            ],
        ),
        (
            "V11B-BHAVABALA-COMP-02",
            "BPHS-027-BHAVA-DIG-BALA",
            27,
            26,
            28,
            "bhava_dig_bala",
            "SUPPORT",
            (
                "Bhava Dig Bala (house directional strength) is derived by subtracting a "
                "reference angle from the house cusp based on its sign: 7th house for Gemini, "
                "Virgo, Libra, Aquarius, and first half of Sagittarius; 4th house for Aries, "
                "Taurus, Leo, first half of Capricorn, and second half of Sagittarius; Lagna "
                "for Cancer and Scorpio; 10th house for Pisces and second half of Capricorn. "
                "Arcs above 6 signs are deducted from 12 signs, converted to degrees, and "
                "divided by 3."
            ),
            (
                "भाव दिग्बल भाव में स्थित राशि के अनुसार निश्चित केन्द्र से अंतर निकालकर 3 से "
                "भाग देने पर प्राप्त होता है: मिथुन, कन्या, तुला, कुम्भ व धनु पूर्वार्द्ध के लिए सप्तम; "
                "मेष, वृष, सिंह, मकर पूर्वार्द्ध व धनु उत्तरार्द्ध के लिए चतुर्थ; कर्क व वृश्चिक के "
                "लिए लग्न; तथा मीन व मकर उत्तरार्द्ध के लिए दशम भाव घटाया जाता है।"
            ),
            "BPHS Ch. 27 vv. 26–28.",
            [
                "Santhanam's translation distinguishes Sagittarius 1st/2nd half (Nara vs Chatushpada) "
                "and Capricorn 1st/2nd half (Chatushpada vs Jalachara). House midpoint vs cusp "
                "conventions affect borderline degrees."
            ],
        ),
        (
            "V11B-BHAVABALA-COMP-03",
            "BPHS-027-BHAVA-DRISHTI-BALA",
            27,
            28,
            29,
            "bhava_drishti_bala",
            "SUPPORT",
            (
                "Bhava Drishti Bala (house aspectual strength) increases house strength by "
                "one-fourth of benefic aspect Pinda and reduces it by one-fourth of malefic "
                "aspect Pinda. If Jupiter or Mercury aspects the house, its Drik Bala is "
                "added in full per Santhanam's rendering."
            ),
            (
                "भाव दृक् बल के अनुसार भाव पर शुभ दृष्टि पिंड का चौथाई जोड़ा जाता है और अशुभ "
                "दृष्टि पिंड का चौथाई घटाया जाता है। संथानम पाठानुसार गुरु या बुध की दृष्टि "
                "होने पर उस ग्रह का दृक् बल भी जोड़ा जाता है।"
            ),
            "BPHS Ch. 27 vv. 28–29.",
            [
                "Modern engines differ on whether Jupiter/Mercury aspect adds their full planet "
                "Drik Bala or simply 1/4 aspectual Pinda like other benefics."
            ],
        ),
    ]

    for cid, parent, ch, vs, ve, event, direction, en, hi, notes, amb in bhava_components:
        clauses.append(
            _clause(
                clause_id=cid,
                parent_passage=parent,
                chapter=ch,
                verse_start=vs,
                verse_end=ve,
                category="STRENGTH",
                subject_house=None,
                subject_planet=None,
                reference_frame="FROM_LAGNA",
                unconditional=True,
                conditions={},
                outcomes=[_outcome(cid, 1, "strength", event, direction, en, hi)],
                source_notes=notes,
                ambiguities=amb,
            )
        )

    # Special Bhavabala rules (Ch. 27 vv. 30–31)
    special_rules = [
        (
            "V11B-BHAVABALA-SPEC-01",
            "BPHS-027-HOUSE-OCCUPANCY-BONUS",
            27,
            30,
            30,
            "benefic_occupancy_plus_1_rupa",
            "SUPPORT",
            (
                "A house occupied by Jupiter or Mercury receives an addition of 1 Rupa "
                "(60 Virupas) to its net house strength."
            ),
            (
                "गुरु या बुध से युक्त भाव को उसके कुल भाव बल में 1 रूप (60 विरूप) की "
                "अतिरिक्त वृद्धि मिलती है।"
            ),
            "BPHS Ch. 27 v. 30.",
            [],
        ),
        (
            "V11B-BHAVABALA-SPEC-02",
            "BPHS-027-HOUSE-OCCUPANCY-PENALTY",
            27,
            30,
            30,
            "malefic_occupancy_minus_1_rupa",
            "CAUTION",
            (
                "A house occupied by Saturn, Mars, or the Sun incurs a reduction of 1 Rupa "
                "(60 Virupas) in its net house strength."
            ),
            (
                "शनि, मंगल या सूर्य से युक्त भाव के कुल भाव बल में 1 रूप (60 विरूप) की "
                "कमी होती है।"
            ),
            "BPHS Ch. 27 v. 30.",
            [
                "Verse 30 treats Sun, Mars, and Saturn uniformly as -1 Rupa without carving out "
                "Upachaya (3, 6, 10, 11) exceptions."
            ],
        ),
        (
            "V11B-BHAVABALA-SPEC-03",
            "BPHS-027-RISING-SIGN-BONUS",
            27,
            31,
            31,
            "rising_sign_time_bonus_15_virupas",
            "SUPPORT",
            (
                "15 Virupas are added to houses falling in Seershodaya (head-rising) signs "
                "for daytime births, dual signs for twilight births, and Prishtodaya "
                "(back-rising) signs for nighttime births."
            ),
            (
                "दिन में जन्म होने पर शीर्षोदय राशि वाले भावों को, संध्या में जन्म होने पर "
                "द्विस्वभाव (उभयोदय) राशि वाले भावों को, और रात्रि में जन्म होने पर पृष्ठोदय "
                "राशि वाले भावों को 15 विरूप अतिरिक्त जोड़े जाते हैं।"
            ),
            "BPHS Ch. 27 v. 31.",
            [
                "Twilight duration around sunrise/sunset is not quantitatively bounded in v. 31."
            ],
        ),
        (
            "V11B-BHAVABALA-CH28-01",
            "BPHS-028-HOUSE-EFFECT-SYNTHESIS",
            28,
            15,
            20,
            "house_lord_ashtakavarga_synthesis",
            "MIXED",
            (
                "Actual house results combine the strength of the house, its lord, occupants, "
                "aspects, planetary dignities, and Ashtakavarga Bindus (adding auspicious Bindus "
                "and deducting inauspicious points). If a house spans two signs, both lords are "
                "checked, prioritizing the sign with more Bindus (or averaging if both are high)."
            ),
            (
                "भाव के वास्तविक फल भाव बल, भावेश बल, भावस्थित ग्रह, दृष्टि, मर्यादा और अष्टकवर्ग "
                "बिंदुओं के संयोग से जाने जाते हैं। यदि कोई भाव दो राशियों में फैला हो, तो दोनों "
                "स्वामियों को देखकर अधिक बिंदु वाली राशि को प्राथमिकता (या समान होने पर औसत) दी जाती है।"
            ),
            "BPHS Ch. 28 vv. 15–20.",
            [
                "In whole-sign house systems a house maps to a single sign, so the two-sign "
                "clause applies only to unequal house systems (e.g., Sripati/Bhava Chalit)."
            ],
        ),
    ]

    for cid, parent, ch, vs, ve, event, direction, en, hi, notes, amb in special_rules:
        clauses.append(
            _clause(
                clause_id=cid,
                parent_passage=parent,
                chapter=ch,
                verse_start=vs,
                verse_end=ve,
                category="STRENGTH",
                subject_house=None,
                subject_planet=None,
                reference_frame="FROM_LAGNA",
                unconditional=True,
                conditions={},
                outcomes=[_outcome(cid, 1, "strength", event, direction, en, hi)],
                source_notes=notes,
                ambiguities=amb,
            )
        )

    return {
        "meta": _meta(
            "bhavabala",
            27,
            26,
            31,
            additional_chapters=[{"chapter": 28, "verse_start": 15, "verse_end": 20}],
            primary_components=[
                "BHAVA_ADHIPATI_BALA",
                "BHAVA_DIG_BALA",
                "BHAVA_DRISHTI_BALA",
            ],
            special_adjustments={
                "JU_ME_occupation_virupas": 60,
                "SU_MA_SA_occupation_virupas": -60,
                "rising_sign_time_bonus_virupas": 15,
            },
        ),
        "clauses": clauses,
    }


def build_avasthas() -> dict[str, Any]:
    """Build avasthas.json from BPHS Ch. 45 (5 classical Avastha systems)."""
    clauses: list[dict[str, Any]] = []

    # --- 1. Baladi Avasthas (5 states, Ch. 45 vv. 3–4) ---
    baladi_defs = [
        (
            "BALA",
            "0–6° odd / 24–30° even",
            "1/4 (quarter)",
            "CAUTION",
            "Bala (infant) Avastha yields one-fourth of the planet's full potential results.",
            "बालावस्था में ग्रह अपने संभावित फल का केवल एक-चौथाई (1/4) प्रदान करता है।",
        ),
        (
            "KUMARA",
            "6–12° odd / 18–24° even",
            "1/2 (half)",
            "MIXED",
            "Kumara (adolescent/youthful) Avastha yields half of the planet's potential results.",
            "कुमारावस्था में ग्रह अपने संभावित फल का आधा (1/2) प्रदान करता है।",
        ),
        (
            "YUVA",
            "12–18° odd / 12–18° even",
            "1 (full)",
            "SUPPORT",
            "Yuva (prime/adult) Avastha yields full strength of the planet's promised results.",
            "युवावस्था में ग्रह अपने पूर्ण (100%) फल प्रदान करने में सक्षम होता है।",
        ),
        (
            "VRIDDHA",
            "18–24° odd / 6–12° even",
            "negligible",
            "CAUTION",
            "Vriddha (old/advanced) Avastha yields negligible planetary results.",
            "वृद्धावस्था में ग्रह का फल अत्यंत अल्प या नगण्य होता है।",
        ),
        (
            "MRITA",
            "24–30° odd / 0–6° even",
            "nil",
            "CAUTION",
            (
                "Mrita (dormant/in extremis) Avastha yields virtually nil independent results "
                "from the planet's own agency."
            ),
            "मृतावस्था में ग्रह का स्वतंत्र फल लगभग शून्य/निष्क्रिय माना जाता है।",
        ),
    ]
    for code, band, grade, direction, en, hi in baladi_defs:
        cid = f"V11B-AVASTHA-BALADI-{code}"
        clauses.append(
            _clause(
                clause_id=cid,
                parent_passage="BPHS-045-BALADI",
                chapter=45,
                verse_start=3,
                verse_end=4,
                category="AVASTHA",
                subject_house=None,
                subject_planet=None,
                reference_frame="PLANET_SELF",
                unconditional=True,
                conditions={},
                outcomes=[_outcome(cid, 1, "avastha", f"baladi_{code.lower()}", direction, en, hi)],
                source_notes=f"BPHS Ch. 45 vv. 3–4. Degree band: {band}; classical grade: {grade}.",
                ambiguities=[
                    "Santhanam translates Kumar as 'youthful' and Yuv as 'adolescent', though "
                    "standard Sanskrit usage orders them Bala (infant) -> Kumara (youth) -> "
                    "Yuva (prime adult, full strength) -> Vriddha (old) -> Mrita (extinct/dormant)."
                ]
                if code in ("KUMARA", "YUVA")
                else [],
            )
        )

    # --- 2. Jagradadi Avasthas (3 states, Ch. 45 vv. 5–6) ---
    jagradadi_defs = [
        (
            "JAGRATA",
            "SUPPORT",
            "Own sign or exaltation",
            (
                "Jagrata (awakening/alert) Avastha occurs when a planet occupies its own or "
                "exaltation sign, yielding full results."
            ),
            "जाग्रत अवस्था में ग्रह स्वराशि या उच्च राशि में होता है और पूर्ण फल देता है।",
        ),
        (
            "SWAPNA",
            "MIXED",
            "Friend's or neutral sign",
            (
                "Swapna (dreaming) Avastha occurs when a planet occupies a friendly or neutral "
                "sign, yielding medium results."
            ),
            "स्वप्न अवस्था में ग्रह मित्र या सम राशि में होता है और मध्यम फल देता है।",
        ),
        (
            "SUSHUPTI",
            "CAUTION",
            "Enemy's sign or debilitation",
            (
                "Sushupti (sleeping) Avastha occurs when a planet occupies an enemy or "
                "debilitation sign, yielding negligible/nil favorable results."
            ),
            "सुषुप्ति अवस्था में ग्रह शत्रु या नीच राशि में होता है और अनुकूल फल नगण्य होता है।",
        ),
    ]
    for code, direction, trigger, en, hi in jagradadi_defs:
        cid = f"V11B-AVASTHA-JAGRADADI-{code}"
        clauses.append(
            _clause(
                clause_id=cid,
                parent_passage="BPHS-045-JAGRADADI",
                chapter=45,
                verse_start=5,
                verse_end=6,
                category="AVASTHA",
                subject_house=None,
                subject_planet=None,
                reference_frame="PLANET_SELF",
                unconditional=True,
                conditions={},
                outcomes=[
                    _outcome(cid, 1, "avastha", f"jagradadi_{code.lower()}", direction, en, hi)
                ],
                source_notes=f"BPHS Ch. 45 vv. 5–6. Trigger: {trigger}.",
                ambiguities=[
                    "Verse 5 does not state whether natural or compound (Panchadha) friendship "
                    "governs friendly/neutral/enemy sign classification."
                ],
            )
        )

    # --- 3. Deeptadi Avasthas (9 states, Ch. 45 vv. 7–10) ---
    deeptadi_defs = [
        (
            "DEEPTA",
            "SUPPORT",
            "Exaltation sign",
            "Deepta (radiant) Avastha arises in exaltation, strongly illuminating the occupied house.",
            "दीप्त अवस्था उच्च राशि में होती है और स्थित भाव के शुभ फलों को प्रदीप्त करती है।",
        ),
        (
            "SWASTHA",
            "SUPPORT",
            "Own sign",
            "Swastha (comfortable/self-possessed) Avastha arises in a planet's own sign, stabilizing house results.",
            "स्वस्थ अवस्था स्वराशि में होती है और स्थित भाव के फलों को स्थिर एवं समर्थ बनाती है।",
        ),
        (
            "PRAMUDITA",
            "SUPPORT",
            "Great friend's sign",
            "Pramudita (delighted) Avastha arises in a great friend's sign, favoring harmonious house expression.",
            "प्रमुदित अवस्था अधिमित्र राशि में होती है और भाव में सुखद परिणाम देती है।",
        ),
        (
            "SHANTA",
            "SUPPORT",
            "Friend's sign",
            "Shanta (peaceful) Avastha arises in a friend's sign, conferring calm and balanced house outcomes.",
            "शांत अवस्था मित्र राशि में होती है और भाव के फलों में संतुलन व शांति लाती है।",
        ),
        (
            "DINA",
            "MIXED",
            "Neutral sign",
            "Dina (humble/subdued) Avastha arises in a neutral sign, giving restrained or modest house results.",
            "दीन अवस्था सम राशि में होती है और भाव के फलों को मध्यम या सीमित रखती है।",
        ),
        (
            "VIKALA",
            "CAUTION",
            "Conjunct a malefic",
            "Vikala (disturbed/afflicted) Avastha arises through conjunction with a malefic, introducing friction.",
            "विकल अवस्था अशुभ ग्रह की युति से होती है और भाव के फलों में विघ्न या अस्थिरता लाती है।",
        ),
        (
            "DUKHITA",
            "CAUTION",
            "Enemy's sign",
            "Dukhita (distressed) Avastha arises in an enemy sign, creating strain in the occupied house.",
            "दुखित अवस्था शत्रु राशि में होती है और स्थित भाव में दबाव या असंतोष उत्पन्न करती है।",
        ),
        (
            "KHALA",
            "CAUTION",
            "Great enemy's sign",
            "Khala (depraved/severe strain) Avastha arises in a great enemy's sign, weakening benefic expression.",
            "खल अवस्था अधिशत्रु राशि में होती है और भाव के शुभ फलों को कमजोर करती है।",
        ),
        (
            "KOPA",
            "CAUTION",
            "Eclipsed/combust by the Sun",
            "Kopa (agitated/combust) Avastha arises when eclipsed by the Sun, overshadowing externalized results.",
            "कोप अवस्था सूर्य द्वारा अस्त होने पर होती है और ग्रह के बाह्य फलों को प्रभावित करती है।",
        ),
    ]
    for code, direction, trigger, en, hi in deeptadi_defs:
        cid = f"V11B-AVASTHA-DEEPTADI-{code}"
        clauses.append(
            _clause(
                clause_id=cid,
                parent_passage="BPHS-045-DEEPTADI",
                chapter=45,
                verse_start=7,
                verse_end=10,
                category="AVASTHA",
                subject_house=None,
                subject_planet=None,
                reference_frame="PLANET_SELF",
                unconditional=True,
                conditions={},
                outcomes=[
                    _outcome(cid, 1, "avastha", f"deeptadi_{code.lower()}", direction, en, hi)
                ],
                source_notes=f"BPHS Ch. 45 vv. 7–10. Trigger: {trigger}.",
                ambiguities=[
                    "Multiple Deeptadi conditions can overlap (e.g., own sign while combust "
                    "or conjunct a malefic); BPHS does not specify a tie-breaking precedence order."
                ],
            )
        )

    # --- 4. Lajjitadi Avasthas (6 states, Ch. 45 vv. 11–29) ---
    lajjitadi_defs = [
        (
            "LAJJITA",
            "CAUTION",
            "5th house associated with RA, KE, SU, SA, or MA",
            (
                "Lajjita (ashamed) Avastha arises when a planet in the 5th house is associated "
                "with Rahu, Ketu, Sun, Saturn, or Mars. Classically linked with waning confidence "
                "in creative/progenic matters, clouded judgment, and reluctance toward virtuous "
                "pursuits (especially if placed in 5th or 10th)."
            ),
            (
                "लज्जित अवस्था पंचम भाव में राहु, केतु, सूर्य, शनि या मंगल के संग रहने पर होती है। "
                "शास्त्रानुसार यह संतान/रचनात्मक मामलों में चिंता, विवेक की कमी तथा सद्कार्यों में "
                "उदासीनता से जुड़ी है (विशेषतः पंचम या दशम भाव में)।"
            ),
            "BPHS Ch. 45 vv. 11–13, 20–21, 26.",
            [
                "Classical text uses stark phrasing for 5th-house Lajjita regarding progeny; "
                "interpreted non-deterministically as strain or delay rather than guaranteed loss."
            ],
        ),
        (
            "GARVITA",
            "SUPPORT",
            "Exaltation or Moolatrikona",
            (
                "Garvita (proud/dignified) Avastha arises in exaltation or Moolatrikona, "
                "supporting property/home comforts, leadership status, artistic skill, financial "
                "gains, and business progress."
            ),
            (
                "गर्वित अवस्था उच्च या मूलत्रिकोण राशि में होती है, जो भवन/सुख, सम्मान, कलात्मक "
                "कौशल, निरंतर धन लाभ और व्यापारिक उन्नति में सहायक होती है।"
            ),
            "BPHS Ch. 45 vv. 13–14, 24.",
            [],
        ),
        (
            "KSHUDHITA",
            "CAUTION",
            "Enemy sign, enemy conjunction/aspect, or conjunct Saturn",
            (
                "Kshudhita (hungry) Avastha arises in an enemy sign, under enemy conjunction or "
                "aspect, or conjunct Saturn. Associated with emotional/physical drain, friction "
                "with relatives or rivals, financial pressure, and weakened house vitality."
            ),
            (
                "क्षुधित अवस्था शत्रु राशि, शत्रु की युति/दृष्टि या शनि के साथ युति होने पर होती है। "
                "यह मानसिक-शारीरिक थकान, विरोधियों/परिजनों से कष्ट, आर्थिक दबाव और भाव-बल की "
                "कमी से संबंधित है।"
            ),
            "BPHS Ch. 45 vv. 14–15, 18, 22, 28.",
            [],
        ),
        (
            "TRUSHITA",
            "CAUTION",
            "Watery sign, aspected by malefic, without benefic aspect",
            (
                "Trushita (thirsty) Avastha arises in a watery sign (Cancer, Scorpio, Pisces) "
                "aspected by a malefic and lacking benefic aspect. Associated with vulnerability "
                "in relationships, financial leakage, reduced vitality, and reputational strain."
            ),
            (
                "तृषित अवस्था जल राशि (कर्क, वृश्चिक, मीन) में अशुभ दृष्टि से युक्त और शुभ दृष्टि "
                "से रहित होने पर होती है। यह संबंधों में संवेदनशीलता, धन हानि, शारीरिक कमजोरी "
                "और प्रतिष्ठा पर दबाव का संकेत देती है।"
            ),
            "BPHS Ch. 45 vv. 15–16, 23, 29.",
            [
                "Verse 23 uses severe classical wording for a 7th-house planet in Trushita/Kshobhita; "
                "strictly reframed here as non-deterministic relationship strain."
            ],
        ),
        (
            "MUDITA",
            "SUPPORT",
            "Friendly sign, conjunct/aspected by benefic, or conjunct Jupiter",
            (
                "Mudita (joyful) Avastha arises in a friendly sign, conjunct or aspected by a "
                "benefic, or conjunct Jupiter. Favors home comforts, attire/ornaments, harmonious "
                "family and partner ties, overcoming opposition, and growth in wisdom/learning."
            ),
            (
                "मुदित अवस्था मित्र राशि में, शुभ ग्रह की युति/दृष्टि में या गुरु के साथ युति से "
                "होती है। यह आवास सुख, वस्त्र-आभूषण, परिवार व जीवनसाथी से सामंजस्य, विरोधियों "
                "पर विजय और ज्ञान-वृद्धि में सहायक होती है।"
            ),
            "BPHS Ch. 45 vv. 16–17, 25.",
            [],
        ),
        (
            "KSHOBHITA",
            "CAUTION",
            "Conjunct Sun and conjunct/aspected by malefic or aspected by enemy",
            (
                "Kshobhita (agitated) Avastha arises when a planet is conjunct the Sun and "
                "simultaneously associated with or aspected by a malefic or enemy. Associated with "
                "acute financial obstacles, persistent stress, lowered mood, and institutional "
                "or authority friction."
            ),
            (
                "क्षोभित अवस्था सूर्य से युत तथा अशुभ/शत्रु ग्रह की युति या दृष्टि होने पर बनती है। "
                "यह आर्थिक बाधाओं, निरंतर तनाव, असंतोष और शासन/अधिकारी वर्ग से टकराव का "
                "संकेत देती है।"
            ),
            "BPHS Ch. 45 vv. 17–18, 22–23, 27.",
            [
                "Verse 23 uses severe classical wording for a 7th-house planet in Kshobhita; "
                "strictly reframed here as non-deterministic relationship/vitality strain."
            ],
        ),
    ]
    for code, direction, trigger, en, hi, notes, amb in lajjitadi_defs:
        cid = f"V11B-AVASTHA-LAJJITADI-{code}"
        clauses.append(
            _clause(
                clause_id=cid,
                parent_passage="BPHS-045-LAJJITADI",
                chapter=45,
                verse_start=11,
                verse_end=29,
                category="AVASTHA",
                subject_house=None,
                subject_planet=None,
                reference_frame="PLANET_SELF",
                unconditional=True,
                conditions={},
                outcomes=[
                    _outcome(cid, 1, "avastha", f"lajjitadi_{code.lower()}", direction, en, hi)
                ],
                source_notes=f"{notes} Trigger: {trigger}.",
                ambiguities=amb,
            )
        )

    # Executable Deeptadi/Lajjitadi sample rules using supported evaluator attributes
    # (Demonstrates live evaluation for Garvita/Deepta/Kopa without claiming global coverage)
    for pid in ("SU", "MO", "MA", "ME", "JU", "VE", "SA"):
        en_name, hi_name = PLANET_NAMES[pid]
        cid = f"V11B-AVASTHA-DEEPTA-{pid}"
        clauses.append(
            _clause(
                clause_id=cid,
                parent_passage="BPHS-045-DEEPTADI",
                chapter=45,
                verse_start=8,
                verse_end=8,
                category="AVASTHA",
                subject_house=None,
                subject_planet=pid,
                reference_frame="PLANET_SELF",
                unconditional=False,
                conditions={
                    "planet": pid,
                    "attribute": "DIGNITY",
                    "operator": "EQ",
                    "value": "EXALTED",
                },
                outcomes=[
                    _outcome(
                        cid,
                        1,
                        "avastha",
                        f"{pid.lower()}_deepta_exalted",
                        "SUPPORT",
                        (
                            f"{en_name} in exaltation enters Deepta (and Garvita/Jagrata) "
                            "Avastha, strongly amplifying its constructive significations."
                        ),
                        (
                            f"उच्च राशि में {hi_name} दीप्त (तथा गर्वित/जाग्रत) अवस्था प्राप्त "
                            "करता है, जिससे उसके शुभ कारकत्व प्रबल होते हैं।"
                        ),
                    )
                ],
                source_notes="BPHS Ch. 45 vv. 5, 8, 13.",
                ambiguities=[],
            )
        )
        if pid != "SU":
            cid_k = f"V11B-AVASTHA-KOPA-{pid}"
            clauses.append(
                _clause(
                    clause_id=cid_k,
                    parent_passage="BPHS-045-DEEPTADI",
                    chapter=45,
                    verse_start=9,
                    verse_end=10,
                    category="AVASTHA",
                    subject_house=None,
                    subject_planet=pid,
                    reference_frame="PLANET_SELF",
                    unconditional=False,
                    conditions={
                        "planet": pid,
                        "attribute": "COMBUST",
                        "operator": "EQ",
                        "value": True,
                    },
                    outcomes=[
                        _outcome(
                            cid_k,
                            1,
                            "avastha",
                            f"{pid.lower()}_kopa_combust",
                            "CAUTION",
                            (
                                f"{en_name} when eclipsed/combust by the Sun enters Kopa Avastha, "
                                "creating strain or suppression of its externalized significations."
                            ),
                            (
                                f"सूर्य से अस्त होने पर {hi_name} कोप अवस्था में आता है, जिससे "
                                "उसके बाह्य कारकत्वों में दबाव या मंदता आ सकती है।"
                            ),
                        )
                    ],
                    source_notes="BPHS Ch. 45 vv. 9–10.",
                    ambiguities=[
                        "Combustion orb thresholds vary across Suryasiddhanta and modern texts; "
                        "evaluator relies on upstream ephemeris 'combust' flag."
                    ],
                )
            )

    # --- 5. Shayanadi Avasthas (12 states + formula & sub-states, Ch. 45 vv. 30–39) ---
    cid_formula = "V11B-AVASTHA-SHAYANADI-FORMULA"
    clauses.append(
        _clause(
            clause_id=cid_formula,
            parent_passage="BPHS-045-SHAYANADI-CALC",
            chapter=45,
            verse_start=30,
            verse_end=39,
            category="AVASTHA",
            subject_house=None,
            subject_planet=None,
            reference_frame="PLANET_SELF",
            unconditional=True,
            conditions={},
            outcomes=[
                _outcome(
                    cid_formula,
                    1,
                    "avastha",
                    "shayanadi_calculation_and_substates",
                    "MIXED",
                    (
                        "Shayanadi Avastha index (1–12) is computed as: "
                        "((planet_nakshatra * planet_index * navamsa_in_sign) + janma_nakshatra "
                        "+ birth_ghatis + lagna_sign) mod 12 (remainder 0 treated as 12). "
                        "Sub-state (Drishti/Cheshta/Viccheshta) is computed from "
                        "((avastha_index^2 + name_first_syllable_anka) mod 12 + planet_constant) "
                        "mod 3: remainder 1 = Drishti (medium effect), 2 = Cheshta (full effect), "
                        "0 = Vicheshta (negligible effect). Planet constants: SU 5, MO 2, MA 2, "
                        "ME 3, JU 5, VE 3, SA 3, RA/KE 4."
                    ),
                    (
                        "शयनादि अवस्था (1–12) की गणना: ((ग्रह_नक्षत्र × ग्रह_संख्या × नवांश_संख्या) "
                        "+ जन्म_नक्षत्र + जन्म_घटी + लग्न_राशि) को 12 से भाग देने पर प्राप्त शेष। "
                        "उप-अवस्था (दृष्टि/चेष्टा/विचेष्टा): ((अवस्था^2 + नामाक्षर_अंक) mod 12 + "
                        "ग्रह_नियत) को 3 से भाग देने पर — शेष 1 दृष्टि (मध्यम फल), 2 चेष्टा (पूर्ण फल), "
                        "0 विचेष्टा (नगण्य फल)।"
                    ),
                )
            ],
            source_notes="BPHS Ch. 45 vv. 30–39 (including Santhanam notes on Navamsha & Anka values).",
            ambiguities=[
                "Santhanam OCR prints 'Aspect' where Sanskrit has 'Drishti' (sub-state remainder 1).",
                "Santhanam notes 'navamsa_in_sign' (1..9), whereas some translators mistakenly "
                "multiply by degree (0..29). Birth ghatis and name-syllable Anka conventions also "
                "vary across editions.",
                "Santhanam prints 'Shubh' for state #7 (conventionally 'Sabha') and notes state #6 "
                "'Agaman' is also called 'Gamanechchha' by some exponents.",
            ],
        )
    )

    shayanadi_12 = [
        (1, "SHAYANA", "MIXED", "Resting/lying down; results depend heavily on planet nature and strength."),
        (2, "UPAVESANA", "MIXED", "Sitting; steady or austere themes, often testing patience or resources."),
        (3, "NETRAPANI", "MIXED", "Hand-over-eyes; mixed perceptual clarity, honors, or visual/emotional strain."),
        (4, "PRAKASHA", "SUPPORT", "Shining/radiant; generally elevates visibility, dignity, virtue, and prosperity."),
        (5, "GAMANA", "MIXED", "Departing/traveling; movement, relocation, wandering, or shifting fortunes."),
        (6, "AGAMANA", "MIXED", "Arriving/returning; mixed gains, engagements, or restless activity."),
        (7, "SABHA", "SUPPORT", "In assembly (Santhanam: 'Shubh'); generally favors stature, learning, and honors."),
        (8, "AGAMA", "CAUTION", "Acquiring/coming in (often distressed in Ch. 45); caution on conflict/loss."),
        (9, "BHOJANA", "MIXED", "Eating; sustenance or depletion themes (Ch. 45 v.148 warns for malefics)."),
        (10, "NRITYALIPSA", "SUPPORT", "Desire to dance; skill in arts, assembly recognition, and refinement."),
        (11, "KAUTUKA", "SUPPORT", "Eager/curious; enterprise, learning, social charm, and vitality."),
        (12, "NIDRA", "MIXED", "Sleeping; subdued outward drive, though exceptions exist for benefics/malefics."),
    ]
    hi_labels = {
        "SHAYANA": "शयन (विश्राम)",
        "UPAVESANA": "उपवेशन (आसन)",
        "NETRAPANI": "नेत्रपाणि",
        "PRAKASHA": "प्रकाश",
        "GAMANA": "गमन",
        "AGAMANA": "आगमन",
        "SABHA": "सभा (संथानम पाठ: शुभ)",
        "AGAMA": "आगम",
        "BHOJANA": "भोजन",
        "NRITYALIPSA": "नृत्यलिप्सा",
        "KAUTUKA": "कौतुक",
        "NIDRA": "निद्रा",
    }
    for idx, code, direction, desc in shayanadi_12:
        cid = f"V11B-AVASTHA-SHAYANADI-{idx:02d}-{code}"
        clauses.append(
            _clause(
                clause_id=cid,
                parent_passage="BPHS-045-SHAYANADI-12",
                chapter=45,
                verse_start=30,
                verse_end=39,
                category="AVASTHA",
                subject_house=None,
                subject_planet=None,
                reference_frame="PLANET_SELF",
                unconditional=True,
                conditions={},
                outcomes=[
                    _outcome(
                        cid,
                        1,
                        "avastha",
                        f"shayanadi_{code.lower()}",
                        direction,
                        f"Shayanadi #{idx} ({code}): {desc}",
                        f"शयनादि #{idx} ({hi_labels[code]}): ग्रह के बल, उप-अवस्था और शुभत्व-अशुभत्व के अनुसार फल परिवर्तित होता है।",
                    )
                ],
                source_notes=(
                    "BPHS Ch. 45 vv. 30–39 taxonomy; planet-specific elaborations appear in "
                    "vv. 40–146 and general benefic/malefic rules in vv. 147–152."
                ),
                ambiguities=(
                    ["Santhanam text names state #7 'Shubh'; standard Sanskrit name is 'Sabha'."]
                    if code == "SABHA"
                    else []
                ),
            )
        )

    # Key general Shayanadi modifier rules (Ch. 45 vv. 147–152, safety-reframed)
    general_shayanadi = [
        (
            "V11B-AVASTHA-SHAYANADI-GEN-01",
            147,
            147,
            "benefic_in_shayana",
            "SUPPORT",
            "A natural benefic in Shayana Avastha is classically praised as yielding benefic tendencies.",
            "शयन अवस्था में शुभ ग्रह को शास्त्रीय रूप से शुभ फलदायी माना गया है।",
            [],
        ),
        (
            "V11B-AVASTHA-SHAYANADI-GEN-02",
            148,
            148,
            "malefic_in_bhojana",
            "CAUTION",
            "A malefic in Bhojana Avastha is classically associated with severe depletion or obstacles.",
            "भोजन अवस्था में अशुभ ग्रह को शास्त्रीय रूप से भारी बाधाओं या क्षय का संकेत माना गया है।",
            ["Verse 148 uses hyperbolic phrasing ('everything will be destroyed'); interpreted as heightened caution."],
        ),
        (
            "V11B-AVASTHA-SHAYANADI-GEN-03",
            149,
            150,
            "malefic_nidra_shayana_5_7",
            "SUPPORT",
            (
                "A malefic in the 7th house in Nidra (without another malefic's aspect) or in "
                "the 5th house in Nidra/Shayana is classically said to produce favorable outcomes."
            ),
            (
                "सप्तम भाव में निद्रावस्था में (अन्य अशुभ दृष्टि से रहित) अथवा पंचम भाव में निद्रा/"
                "शयनावस्था में स्थित अशुभ ग्रह को शुभ फल देने वाला कहा गया है।"
            ),
            [],
        ),
        (
            "V11B-AVASTHA-SHAYANADI-GEN-04",
            151,
            152,
            "malefic_nidra_shayana_8",
            "CAUTION",
            (
                "A malefic in the 8th house in Nidra or Shayana carries a classical warning of "
                "heightened vulnerability to sudden setbacks or institutional friction; benefic "
                "aspect or conjunction is said to soften and redirect outcomes toward sacred or "
                "protective settings."
            ),
            (
                "अष्टम भाव में निद्रा या शयनावस्था में अशुभ ग्रह आकस्मिक अवरोध या प्रशासनिक तनाव "
                "की शास्त्रीय चेतावनी देता है; शुभ ग्रह की युति/दृष्टि इसे सौम्य व संरक्षित दिशा "
                "में मोड़ती है।"
            ),
            [
                "Verses 151–152 contain traditional fatalistic wording regarding death; strictly "
                "reframed here as non-deterministic vulnerability and protective mitigation."
            ],
        ),
    ]
    for cid, vs, ve, event, direction, en, hi, amb in general_shayanadi:
        clauses.append(
            _clause(
                clause_id=cid,
                parent_passage="BPHS-045-SHAYANADI-GENERAL",
                chapter=45,
                verse_start=vs,
                verse_end=ve,
                category="AVASTHA",
                subject_house=None,
                subject_planet=None,
                reference_frame="FROM_LAGNA",
                unconditional=True,
                conditions={},
                outcomes=[_outcome(cid, 1, "avastha", event, direction, en, hi)],
                source_notes=f"BPHS Ch. 45 vv. {vs}–{ve}.",
                ambiguities=amb,
            )
        )

    return {
        "meta": _meta(
            "avasthas",
            45,
            1,
            152,
            avastha_systems=[
                "BALADI_5",
                "JAGRADADI_3",
                "DEEPTADI_9",
                "LAJJITADI_6",
                "SHAYANADI_12",
            ],
            shayanadi_planet_constants={
                "SU": 5,
                "MO": 2,
                "MA": 2,
                "ME": 3,
                "JU": 5,
                "VE": 3,
                "SA": 3,
                "RA": 4,
                "KE": 4,
            },
            shayanadi_substates={1: "DRISHTI_MEDIUM", 2: "CHESHTA_FULL", 0: "VICHESHTA_NEGLIGIBLE"},
        ),
        "clauses": clauses,
    }


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    files = {
        "shadbala.json": build_shadbala(),
        "bhavabala.json": build_bhavabala(),
        "avasthas.json": build_avasthas(),
    }
    for name, payload in files.items():
        path = OUT_DIR / name
        path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        clauses = payload["clauses"]
        outcomes = sum(len(c["outcomes"]) for c in clauses)
        print(f"Wrote {path.relative_to(REPO_ROOT)}: {len(clauses)} clauses, {outcomes} outcomes")


if __name__ == "__main__":
    main()
