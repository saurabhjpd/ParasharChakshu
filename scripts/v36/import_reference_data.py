"""Idempotent importer for normalized reference master data (schema: reference & knowledge)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.orm import Session

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "src"))

from parashar.persistence.config import load_persistence_config
from parashar.persistence.database import create_db_engine, create_session_factory
from parashar.persistence.models import knowledge as km
from parashar.persistence.models import reference as rm

LANGUAGES = [
    ("en", "English", "English", "Latin"),
    ("hi", "Hindi", "हिन्दी", "Devanagari"),
    ("sa", "Sanskrit", "संस्कृतम्", "Devanagari"),
]

GRAHAS = [
    ("SU", 1, "Sun", "सूर्य", "सूर्यः", "MALEFIC", True, False, 6.0, 6.5, 1, 7, 10.0),
    ("MO", 2, "Moon", "चन्द्र", "चन्द्रः", "BENEFIC", True, False, 10.0, 6.0, 2, 8, 3.0),
    ("MA", 3, "Mars", "मंगल", "मङ्गलः", "MALEFIC", False, False, 7.0, 5.0, 10, 4, 28.0),
    ("ME", 4, "Mercury", "बुध", "बुधः", "BENEFIC", False, False, 17.0, 7.0, 6, 12, 15.0),
    ("JU", 5, "Jupiter", "गुरु", "बृहस्पतिः", "BENEFIC", False, False, 16.0, 6.5, 4, 10, 5.0),
    ("VE", 6, "Venus", "शुक्र", "शुक्रः", "BENEFIC", False, False, 20.0, 5.5, 12, 6, 27.0),
    ("SA", 7, "Saturn", "शनि", "शनिः", "MALEFIC", False, False, 19.0, 5.0, 7, 1, 20.0),
    ("RA", 8, "Rahu", "राहु", "राहुः", "MALEFIC", False, True, 18.0, None, 2, 8, None),
    ("KE", 9, "Ketu", "केतु", "केतुः", "MALEFIC", False, True, 7.0, None, 8, 2, None),
]

RASHIS = [
    (1, "ARIES", "Aries", "मेष", "मेषः", "MA", "MOVABLE", "FIRE", "MALE", 0.0),
    (2, "TAURUS", "Taurus", "वृषभ", "वृषभः", "VE", "FIXED", "EARTH", "FEMALE", 30.0),
    (3, "GEMINI", "Gemini", "मिथुन", "मिथुनम्", "ME", "DUAL", "AIR", "MALE", 60.0),
    (4, "CANCER", "Cancer", "कर्क", "कर्कटः", "MO", "MOVABLE", "WATER", "FEMALE", 90.0),
    (5, "LEO", "Leo", "सिंह", "सिंहः", "SU", "FIXED", "FIRE", "MALE", 120.0),
    (6, "VIRGO", "Virgo", "कन्या", "कन्या", "ME", "DUAL", "EARTH", "FEMALE", 150.0),
    (7, "LIBRA", "Libra", "तुला", "तुला", "VE", "MOVABLE", "AIR", "MALE", 180.0),
    (8, "SCORPIO", "Scorpio", "वृश्चिक", "वृश्चिकः", "MA", "FIXED", "WATER", "FEMALE", 210.0),
    (9, "SAGITTARIUS", "Sagittarius", "धनु", "धनुः", "JU", "DUAL", "FIRE", "MALE", 240.0),
    (10, "CAPRICORN", "Capricorn", "मकर", "मकरः", "SA", "MOVABLE", "EARTH", "FEMALE", 270.0),
    (11, "AQUARIUS", "Aquarius", "कुंभ", "कुम्भः", "SA", "FIXED", "AIR", "MALE", 300.0),
    (12, "PISCES", "Pisces", "मीन", "मीनः", "JU", "DUAL", "WATER", "FEMALE", 330.0),
]

BHAVAS = [
    (1, "H01", "Self / Lagna", "तनु / लग्न", "तनुः", "SU"),
    (2, "H02", "Wealth / Family", "धन / कुटुम्ब", "धनम्", "JU"),
    (3, "H03", "Siblings / Courage", "सहज / पराक्रम", "सहजः", "MA"),
    (4, "H04", "Home / Mother / Happiness", "सुख / मातृ", "सुखम्", "MO"),
    (5, "H05", "Children / Intellect", "पुत्र / बुद्धि", "पुत्रः", "JU"),
    (6, "H06", "Enemies / Debts / Disease", "रिपु / रोग", "रिपुः", "MA"),
    (7, "H07", "Spouse / Partnerships", "कलत्र / जाया", "कलत्रम्", "VE"),
    (8, "H08", "Longevity / Transformation", "आयु / रन्ध्र", "आयुः", "SA"),
    (9, "H09", "Fortune / Dharma / Father", "धर्म / भाग्य", "धर्मः", "JU"),
    (10, "H10", "Career / Status", "कर्म", "कर्म", "SU"),
    (11, "H11", "Gains / Income", "लाभ / आय", "लाभः", "JU"),
    (12, "H12", "Losses / Moksha", "व्यय / मोक्ष", "व्ययः", "SA"),
]

NAKSHATRAS = [
    (1, "Ashwini", "अश्विनी", "अश्विनी", "KE"),
    (2, "Bharani", "भरणी", "भरणी", "VE"),
    (3, "Krittika", "कृत्तिका", "कृत्तिका", "SU"),
    (4, "Rohini", "रोहिणी", "रोहिणी", "MO"),
    (5, "Mrigashira", "मृगशिरा", "मृगशीर्षम्", "MA"),
    (6, "Ardra", "आर्द्रा", "आर्द्रा", "RA"),
    (7, "Punarvasu", "पुनर्वसु", "पुनर्वसुः", "JU"),
    (8, "Pushya", "पुष्य", "पुष्यः", "SA"),
    (9, "Ashlesha", "आश्लेषा", "आश्लेषा", "ME"),
    (10, "Magha", "मघा", "मघा", "KE"),
    (11, "Purva Phalguni", "पूर्वाफाल्गुनी", "पूर्वफाल्गुनी", "VE"),
    (12, "Uttara Phalguni", "उत्तराफाल्गुनी", "उत्तरफाल्गुनी", "SU"),
    (13, "Hasta", "हस्त", "हस्तः", "MO"),
    (14, "Chitra", "चित्रा", "चित्रा", "MA"),
    (15, "Swati", "स्वाती", "स्वातिः", "RA"),
    (16, "Vishakha", "विशाखा", "विशाखा", "JU"),
    (17, "Anuradha", "अनुराधा", "अनुराधा", "SA"),
    (18, "Jyeshtha", "ज्येष्ठा", "ज्येष्ठा", "ME"),
    (19, "Mula", "मूल", "मूलम्", "KE"),
    (20, "Purva Ashadha", "पूर्वाषाढ़ा", "पूर्वाषाढा", "VE"),
    (21, "Uttara Ashadha", "उत्तराषाढ़ा", "उत्तराषाढा", "SU"),
    (22, "Shravana", "श्रवण", "श्रवणः", "MO"),
    (23, "Dhanishta", "धनिष्ठा", "धनिष्ठा", "MA"),
    (24, "Shatabhisha", "शतभिषा", "शतभिषक्", "RA"),
    (25, "Purva Bhadrapada", "पूर्वभाद्रपदा", "पूर्वभाद्रपदा", "JU"),
    (26, "Uttara Bhadrapada", "उत्तरभाद्रपदा", "उत्तरभाद्रपदा", "SA"),
    (27, "Revati", "रेवती", "रेवती", "ME"),
]

VARGAS = [
    ("D1", 1, "Rashi", "राशि", "राशिः", "Natal promise"),
    ("D2", 2, "Hora", "होरा", "होरा", "Wealth and financial resources"),
    ("D3", 3, "Drekkana", "द्रेक्काण", "द्रेक्काणः", "Siblings and initiative"),
    ("D4", 4, "Chaturthamsha", "चतुर्थांश", "चतुर्थांशः", "Property and fortune"),
    ("D7", 7, "Saptamsha", "सप्तांश", "सप्तांशः", "Children and progeny"),
    ("D9", 9, "Navamsha", "नवांश", "नवांशः", "Dharma, marriage and planetary strength"),
    ("D10", 10, "Dashamsha", "दशांश", "दशांशः", "Career and authority"),
    ("D12", 12, "Dwadashamsha", "द्वादशांश", "द्वादशांशः", "Parents and ancestry"),
    ("D16", 16, "Shodashamsha", "षोडशांश", "षोडशांशः", "Vehicles and comforts"),
    ("D20", 20, "Vimshamsha", "विंशांश", "विंशांशः", "Spiritual practice"),
    ("D24", 24, "Chaturvimshamsha", "चतुर्विंशांश", "चतुर्विंशांशः", "Learning and education"),
    ("D27", 27, "Saptavimshamsha", "सप्तविंशांश", "सप्तविंशांशः", "Vitality and stamina"),
    ("D30", 30, "Trimshamsha", "त्रिंशांश", "त्रिंशांशः", "Misfortunes and vulnerabilities"),
    ("D40", 40, "Khavedamsha", "खवेदांश", "खवेदांशः", "Maternal lineage indications"),
    ("D45", 45, "Akshavedamsha", "अक्षवेदांश", "अक्षवेदांशः", "Paternal lineage indications"),
    ("D60", 60, "Shashtiamsha", "षष्ट्यंश", "षष्ट्यंशः", "Fine karma and distinction"),
]

BHAVA_CATS = [
    ("KENDRA", "Angular", "केन्द्र", [1, 4, 7, 10]),
    ("TRIKONA", "Trinal", "त्रिकोण", [1, 5, 9]),
    ("DUSTHANA", "Difficult", "दुःस्थान", [6, 8, 12]),
    ("UPACHAYA", "Growth", "उपचय", [3, 6, 10, 11]),
    ("MARAKA", "Maraka", "मारक", [2, 7]),
    ("PANAPHARA", "Succedent", "पणफर", [2, 5, 8, 11]),
    ("APOKLIMA", "Cadent", "आपोक्लिम", [3, 6, 9, 12]),
    ("TRISHADAYA", "Trishadaya", "त्रिषडाय", [3, 6, 11]),
]

DASHA_LEVELS = [
    ("MAHADASHA", 1, "Mahadasha", "महादशा", "महादशा"),
    ("ANTARDASHA", 2, "Antardasha", "अन्तर्दशा", "अन्तर्दशा"),
    ("PRATYANTARA", 3, "Pratyantardasha", "प्रत्यन्तर्दशा", "प्रत्यन्तर्दशा"),
    ("SUKSHMA", 4, "Sukshma Dasha", "सूक्ष्मदशा", "सूक्ष्मदशा"),
    ("PRANA", 5, "Prana Dasha", "प्राणदशा", "प्राणदशा"),
]

RULE_CATEGORIES = [
    ("R01", "GRAHA", "Planetary core significations and behaviour"),
    ("R02", "RASHI", "Sign-based rules"),
    ("R03", "BHAVA", "House-based rules"),
    ("R04", "BHAVESHA", "House-lord placement rules"),
    ("R05", "KARAKA", "Significator rules"),
    ("R06", "LORDSHIP", "Functional lordship rules"),
    ("R07", "DIGNITY", "Exaltation, debilitation, own sign, Moolatrikona"),
    ("R08", "CONJUNCTION", "Yuti / conjunction rules"),
    ("R09", "ASPECT", "Drishti / aspect rules"),
    ("R10", "RELATIONSHIP", "Planetary friendship and enmity"),
    ("R11", "VARGA", "Divisional chart rules"),
    ("R12", "SHADBALA", "Six-fold planetary strength"),
    ("R13", "BHAVABALA", "House strength"),
    ("R14", "AVASTHA", "Planetary states"),
    ("R15", "YOGA", "Classical yogas"),
    ("R16", "YOGA_BHANGA", "Yoga cancellations"),
    ("R17", "MAHADASHA", "Major period rules"),
    ("R18", "ANTARDASHA", "Sub-period rules"),
    ("R19", "PRATYANTARA", "Sub-sub-period rules"),
    ("R20", "SUKSHMA", "Sukshma period rules"),
    ("R21", "PRANA", "Prana period rules"),
    ("R22", "ASHTAKAVARGA", "Ashtakavarga bindu rules"),
    ("R23", "GOCHARA", "Transit rules"),
    ("R24", "ARISHTA_BHANGA", "Adversity cancellations"),
    ("R25", "PHALA_NIRNAYA", "Synthesis and judgement rules"),
]

OPERATORS = [
    ("EQ", "COMPARISON", True), ("NEQ", "COMPARISON", True),
    ("IN", "SET", True), ("NOT_IN", "SET", True),
    ("GT", "COMPARISON", True), ("GTE", "COMPARISON", True),
    ("LT", "COMPARISON", True), ("LTE", "COMPARISON", True),
    ("BETWEEN", "COMPARISON", True), ("EXISTS", "EXISTENCE", True),
    ("IN_CATEGORY", "CATEGORY", True), ("CONJUNCT", "RELATION", True),
    ("ASPECTS", "RELATION", True), ("ASPECTED_BY", "RELATION", True),
    ("EXCHANGE", "RELATION", True), ("OWNS_HOUSE", "LORDSHIP", True),
    ("HOUSE_FROM", "POSITION", True), ("FUNCTIONAL_NATURE", "LORDSHIP", True),
    ("DIGNITY", "DIGNITY", True), ("NAVAMSHA_SIGN", "VARGA", True),
    ("STRENGTH", "STRENGTH", True), ("SHADBALA", "STRENGTH", True),
    ("AVASTHA", "STATE", True), ("ASHTAKAVARGA", "STRENGTH", True),
    ("HAS_YOGA", "YOGA", True), ("HAS_CANCELLATION", "YOGA", True),
    ("ALL", "LOGIC", True), ("ANY", "LOGIC", True), ("NOT", "LOGIC", True),
]

LIFE_DOMAINS = [
    ("career", "Career & Work", "करियर और कार्य", [10, 6, 2]),
    ("finance", "Finance & Wealth", "धन और वित्त", [2, 11, 5]),
    ("family", "Family & Home", "परिवार और घर", [2, 4]),
    ("relationships", "Relationships & Marriage", "विवाह और संबंध", [7]),
    ("health", "Health & Vitality", "स्वास्थ्य और ऊर्जा", [1, 6, 8]),
    ("education", "Education & Learning", "शिक्षा और ज्ञान", [4, 5, 9]),
    ("property", "Property & Vehicles", "संपत्ति और वाहन", [4]),
    ("children", "Children & Progeny", "संतान", [5]),
    ("travel", "Travel & Relocation", "यात्रा और विदेश", [3, 9, 12]),
    ("legal", "Legal & Disputes", "कानूनी और विवाद", [6, 8]),
    ("status", "Reputation & Status", "प्रतिष्ठा और मान", [1, 10, 9]),
    ("spirituality", "Spirituality & Dharma", "अध्यात्म और धर्म", [9, 12, 5]),
    ("siblings", "Siblings & Courage", "भाई-बहन और पराक्रम", [3]),
    ("social", "Social Network & Gains", "मित्र और लाभ", [11]),
    ("longevity", "Longevity & Transitions", "आयु और परिवर्तन", [8, 3]),
]

EVENT_TYPES = [
    ("promotion", "career", "Promotion / Elevation", "पदोन्नति", "SUPPORT"),
    ("job_change", "career", "Job Change", "कार्य परिवर्तन", "MIXED"),
    ("employment_strain", "career", "Employment Strain", "कार्य दबाव", "CAUTION"),
    ("financial_gain", "finance", "Financial Gain", "धन लाभ", "SUPPORT"),
    ("financial_loss", "finance", "Financial Loss", "धन हानि", "CAUTION"),
    ("debt_pressure", "finance", "Debt Pressure", "ऋण दबाव", "CAUTION"),
    ("marriage", "relationships", "Marriage", "विवाह", "SUPPORT"),
    ("marital_strain", "relationships", "Marital Strain", "वैवाहिक तनाव", "CAUTION"),
    ("childbirth", "children", "Childbirth / Progeny", "संतान योग", "SUPPORT"),
    ("property_acquisition", "property", "Property Acquisition", "संपत्ति प्राप्ति", "SUPPORT"),
    ("vehicle_gain", "property", "Vehicle Gain", "वाहन सुख", "SUPPORT"),
    ("education_milestone", "education", "Education Milestone", "शिक्षा उपलब्धि", "SUPPORT"),
    ("foreign_travel", "travel", "Foreign Travel", "विदेश यात्रा", "MIXED"),
    ("relocation", "travel", "Relocation", "स्थान परिवर्तन", "MIXED"),
    ("health_caution", "health", "Health Caution", "स्वास्थ्य सावधानी", "CAUTION"),
    ("legal_dispute", "legal", "Legal Dispute", "कानूनी विवाद", "CAUTION"),
    ("professional_recognition", "status", "Professional Recognition", "व्यावसायिक सम्मान", "SUPPORT"),
    ("family_harmony", "family", "Family Harmony", "पारिवारिक सुख", "SUPPORT"),
    ("spiritual_growth", "spirituality", "Spiritual Growth", "आध्यात्मिक उन्नति", "SUPPORT"),
    ("unexpected_change", "longevity", "Unexpected Change", "आकस्मिक परिवर्तन", "MIXED"),
]


def _upsert(session: Session, model: type, rows: list[dict], index_elements: list[str]) -> int:
    if not rows:
        return 0
    stmt = pg_insert(model).values(rows).on_conflict_do_nothing(index_elements=index_elements)
    session.execute(stmt)
    return len(rows)


def import_reference(session: Session) -> dict[str, int]:
    counts: dict[str, int] = {}
    counts["languages"] = _upsert(
        session, rm.Language,
        [{"code": c, "name_en": e, "name_native": n, "script": s} for c, e, n, s in LANGUAGES],
        ["code"],
    )
    counts["grahas"] = _upsert(
        session, rm.Graha,
        [
            {
                "code": g[0], "sort_order": g[1], "name_en": g[2], "name_hi": g[3], "name_sa": g[4],
                "natural_nature": g[5], "is_luminar": g[6], "is_node": g[7],
                "vimshottari_years": g[8], "required_shadbala_rupas": g[9],
                "exaltation_rashi": g[10], "debilitation_rashi": g[11], "deep_exaltation_deg": g[12],
                "extra": {},
            }
            for g in GRAHAS
        ],
        ["code"],
    )
    counts["rashis"] = _upsert(
        session, rm.Rashi,
        [
            {
                "id": r[0], "code": r[1], "name_en": r[2], "name_hi": r[3], "name_sa": r[4],
                "lord_code": r[5], "modality": r[6], "element": r[7], "gender": r[8], "start_deg": r[9],
            }
            for r in RASHIS
        ],
        ["id"],
    )
    counts["bhavas"] = _upsert(
        session, rm.Bhava,
        [
            {
                "id": b[0], "code": b[1], "name_en": b[2], "name_hi": b[3], "name_sa": b[4],
                "primary_karaka_code": b[5], "significations": {},
            }
            for b in BHAVAS
        ],
        ["id"],
    )
    nak_rows = []
    span = 360.0 / 27.0
    for nid, ne, nh, ns, lord in NAKSHATRAS:
        nak_rows.append(
            {
                "id": nid, "name_en": ne, "name_hi": nh, "name_sa": ns, "lord_code": lord,
                "start_deg": (nid - 1) * span, "end_deg": nid * span,
            }
        )
    counts["nakshatras"] = _upsert(session, rm.Nakshatra, nak_rows, ["id"])

    pada_rows = []
    pspan = 360.0 / 108.0
    for pid in range(1, 109):
        nid = ((pid - 1) // 4) + 1
        pno = ((pid - 1) % 4) + 1
        nav_rashi = ((pid - 1) % 12) + 1
        pada_rows.append(
            {
                "id": pid, "nakshatra_id": nid, "pada_no": pno, "navamsha_rashi_id": nav_rashi,
                "start_deg": (pid - 1) * pspan, "end_deg": pid * pspan,
            }
        )
    counts["nakshatra_padas"] = _upsert(session, rm.NakshatraPada, pada_rows, ["id"])

    counts["vargas"] = _upsert(
        session, rm.Varga,
        [
            {"code": c, "division": d, "name_en": e, "name_hi": h, "name_sa": s, "purpose": p}
            for c, d, e, h, s, p in VARGAS
        ],
        ["code"],
    )
    counts["bhava_categories"] = _upsert(
        session, rm.BhavaCategory,
        [{"code": c, "name_en": e, "name_hi": h} for c, e, h, _ in BHAVA_CATS],
        ["code"],
    )
    member_rows = [{"category_code": c, "bhava_id": bh} for c, _, _, bhs in BHAVA_CATS for bh in bhs]
    counts["bhava_category_members"] = _upsert(
        session, rm.BhavaCategoryMember, member_rows, ["category_code", "bhava_id"]
    )
    counts["dasha_systems"] = _upsert(
        session, rm.DashaSystem,
        [{"code": "VIMSHOTTARI", "name_en": "Vimshottari", "name_hi": "विंशोत्तरी", "total_years": 120.0, "is_active_default": True}],
        ["code"],
    )
    counts["dasha_levels"] = _upsert(
        session, rm.DashaLevel,
        [{"code": c, "depth": d, "name_en": e, "name_hi": h, "name_sa": s} for c, d, e, h, s in DASHA_LEVELS],
        ["code"],
    )
    counts["life_domains"] = _upsert(
        session, rm.LifeDomain,
        [{"code": c, "name_en": e, "name_hi": h, "primary_houses": ph} for c, e, h, ph in LIFE_DOMAINS],
        ["code"],
    )
    counts["event_types"] = _upsert(
        session, rm.EventType,
        [{"code": c, "domain_code": d, "name_en": e, "name_hi": h, "polarity": p} for c, d, e, h, p in EVENT_TYPES],
        ["code"],
    )
    counts["comparison_operators"] = _upsert(
        session, rm.ComparisonOperator,
        [{"code": c, "name_en": c, "category": cat, "is_supported": sup} for c, cat, sup in OPERATORS],
        ["code"],
    )
    counts["rule_categories"] = _upsert(
        session, km.RuleCategory,
        [{"code": c, "name_en": n, "description": d} for c, n, d in RULE_CATEGORIES],
        ["code"],
    )
    counts["operator_definitions"] = _upsert(
        session, km.OperatorDefinition,
        [{"code": c, "category": cat, "is_supported": sup, "description": ""} for c, cat, sup in OPERATORS],
        ["code"],
    )

    # Uttara Kalamrita Karakatvas (from private .local-books/v29_v35/uk_significations.json)
    uk_path = REPO_ROOT / ".local-books/v29_v35/uk_significations.json"
    existing_uk = session.query(rm.Karaka).filter(rm.Karaka.source_code == "UK").count()
    if uk_path.exists() and existing_uk == 0:
        uk = json.loads(uk_path.read_text(encoding="utf-8"))
        k_rows: list[dict] = []
        for h_key, h_val in uk.get("houses", {}).items():
            for t in (h_val.get("terms_en") or h_val.get("en") or []):
                k_rows.append({"karaka_type": "uk_karakatva", "entity_type": "BHAVA", "entity_code": str(h_key), "term_en": str(t), "term_hi": None, "source_code": "UK", "is_signification_only": True})
            for t in (h_val.get("terms_hi") or h_val.get("hi") or h_val.get("terms_sa") or []):
                k_rows.append({"karaka_type": "uk_karakatva", "entity_type": "BHAVA", "entity_code": str(h_key), "term_en": None, "term_hi": str(t), "source_code": "UK", "is_signification_only": True})
        for p_key, p_val in uk.get("planets", {}).items():
            for t in (p_val.get("terms_en") or p_val.get("en") or []):
                k_rows.append({"karaka_type": "uk_karakatva", "entity_type": "GRAHA", "entity_code": str(p_key), "term_en": str(t), "term_hi": None, "source_code": "UK", "is_signification_only": True})
            for t in (p_val.get("terms_hi") or p_val.get("hi") or p_val.get("terms_sa") or []):
                k_rows.append({"karaka_type": "uk_karakatva", "entity_type": "GRAHA", "entity_code": str(p_key), "term_en": None, "term_hi": str(t), "source_code": "UK", "is_signification_only": True})
        if k_rows:
            session.bulk_insert_mappings(rm.Karaka, k_rows)
        counts["karakas_uk"] = len(k_rows)
    else:
        counts["karakas_uk"] = existing_uk

    session.commit()
    return counts


if __name__ == "__main__":
    cfg = load_persistence_config()
    eng = create_db_engine(cfg.url_for("migrator"))
    try:
        with create_session_factory(eng)() as s:
            print(json.dumps(import_reference(s), indent=2))
    finally:
        eng.dispose()
