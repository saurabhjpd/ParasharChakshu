"""Explicit rule-level and atomic outcome-level BPHS interpretations (V3).

Replaces keyword-fragment polarity inference with explicit, source-passage-aligned
atomic outcomes. Every outcome preserves source lineage and honest verification status.
"""

from __future__ import annotations

from typing import Any


def _out(
    rule_id: str,
    idx: int,
    domain: str,
    event: str,
    direction: str,
    en: str,
    hi: str,
) -> dict[str, Any]:
    return {
        "outcome_id": f"{rule_id}-OUT-{idx:02d}",
        "source_rule_id": rule_id,
        "domain": domain,
        "event": event,
        "direction": direction,
        "en": en,
        "hi": hi,
        "source_verified": False,
    }


BPHS_EXPLICIT_OUTCOMES: dict[str, tuple[dict[str, Any], ...]] = {
    "BPHS-W2-CH12-001": (
        _out(
            "BPHS-W2-CH12-001",
            1,
            "health",
            "vitality_and_poise",
            "SUPPORT",
            "Strong Ascendant lord in Kendra/Trikona supports self-direction, poise, and resilience.",
            "केन्द्र या त्रिकोण में बली लग्नेश आत्मबल, स्थिरता और जीवनशक्ति का पोषण करता है।",
        ),
    ),
    "BPHS-W2-CH12-002": (
        _out(
            "BPHS-W2-CH12-002",
            1,
            "public_status",
            "calm_demeanour_goodwill",
            "SUPPORT",
            "Natural benefics in or aspecting Lagna encourage calm judgement and goodwill.",
            "लग्न में या लग्न पर शुभ ग्रह की दृष्टि सौम्य स्वभाव और सद्भाव देती है।",
        ),
    ),
    "BPHS-W2-CH12-003": (
        _out(
            "BPHS-W2-CH12-003",
            1,
            "health",
            "adaptability_under_strain",
            "CAUTION",
            "Ascendant lord in 6/8/12 requires measured pacing and adaptability under strain.",
            "त्रिक भाव (६/८/१२) में लग्नेश होने से स्वास्थ्य और ऊर्जा का संतुलित प्रबंधन आवश्यक है।",
        ),
    ),
    "BPHS-W2-CH12-004": (
        _out(
            "BPHS-W2-CH12-004",
            1,
            "public_status",
            "confidence_and_purpose",
            "SUPPORT",
            "Dignified Sun as Lagna karaka strengthens confidence and clarity of purpose.",
            "बलवान सूर्य आत्मविश्वास, स्पष्ट लक्ष्य और नेतृत्व क्षमता को पुष्ट करता है।",
        ),
    ),
    "BPHS-W2-CH12-006": (
        _out(
            "BPHS-W2-CH12-006",
            1,
            "health",
            "low_vitality_support_needed",
            "CAUTION",
            "Uncancelled combust/debilitated Ascendant lord calls for steady routines and mentoring.",
            "नीच या अस्त लग्नेश (बिना नीचभंग) होने से नियमित दिनचर्या और मार्गदर्शन आवश्यक है।",
        ),
    ),
    "BPHS-W2-CH13-001": (
        _out(
            "BPHS-W2-CH13-001",
            1,
            "finance",
            "prudent_resource_stewardship",
            "SUPPORT",
            "Well-placed 2nd lord with benefic support favors steady savings and resource stewardship.",
            "बली द्वितीयेश और शुभ प्रभाव संचित धन और आर्थिक अनुशासन को सुदृढ़ करते हैं।",
        ),
    ),
    "BPHS-W2-CH13-002": (
        _out(
            "BPHS-W2-CH13-002",
            1,
            "family",
            "courteous_speech_family_harmony",
            "SUPPORT",
            "Benefics in the 2nd house encourage courteous speech and family harmony.",
            "द्वितीय भाव में शुभ ग्रह मधुर वाणी और पारिवारिक सौहार्द बढ़ाते हैं।",
        ),
    ),
    "BPHS-W2-CH13-003": (
        _out(
            "BPHS-W2-CH13-003",
            1,
            "family",
            "blunt_speech_or_cashflow_swings",
            "CAUTION",
            "Malefic influence on the 2nd house may cause blunt speech or cashflow swings.",
            "द्वितीय भाव पर पाप प्रभाव कटु वाणी या संचित धन में उतार-चढ़ाव दे सकता है।",
        ),
    ),
    "BPHS-W2-CH13-006": (
        _out(
            "BPHS-W2-CH13-006",
            1,
            "finance",
            "outward_expenditure",
            "CAUTION",
            "2nd lord in the 12th directs resources outward toward travel, learning, or expenses.",
            "द्वादश भाव में द्वितीयेश होने से धन यात्रा, शिक्षा या बाहरी व्यय की ओर प्रवाहित होता है।",
        ),
        _out(
            "BPHS-W2-CH13-006",
            2,
            "foreign_travel",
            "overseas_resource_flow",
            "CONTEXTUAL",
            "2nd lord in the 12th can accompany overseas or distant financial engagements.",
            "द्वितीयेश की द्वादश स्थिति विदेश या दूरस्थ कार्यों से आर्थिक जुड़ाव दर्शाती है।",
        ),
    ),
    "BPHS-W2-CH14-001": (
        _out(
            "BPHS-W2-CH14-001",
            1,
            "relationships",
            "self_reliant_initiative",
            "SUPPORT",
            "Well-placed 3rd lord encourages initiative and steady follow-through.",
            "बली तृतीयेश साहस, पहल और संबंधों में सक्रिय सहयोग देता है।",
        ),
    ),
    "BPHS-W2-CH14-002": (
        _out(
            "BPHS-W2-CH14-002",
            1,
            "career",
            "upachaya_grit_and_resilience",
            "SUPPORT",
            "Natural malefics in the 3rd (Upachaya) house build determination and resilience.",
            "तृतीय उपचय भाव में पाप ग्रह पराक्रम, दृढ़ संकल्प और संघर्ष-क्षमता बढ़ाते हैं।",
        ),
    ),
    "BPHS-W2-CH14-003": (
        _out(
            "BPHS-W2-CH14-003",
            1,
            "relationships",
            "cordial_sibling_peer_ties",
            "SUPPORT",
            "Benefics in or aspecting the 3rd house soften communication and support sibling/peer ties.",
            "तृतीय भाव में शुभ प्रभाव भाई-बहनों और सहयोगियों से मधुर संबंध बनाता है।",
        ),
    ),
    "BPHS-W2-CH15-001": (
        _out(
            "BPHS-W2-CH15-001",
            1,
            "property",
            "stable_home_and_property",
            "SUPPORT",
            "Dignified 4th lord in Kendra/Trikona supports emotional groundedness and domestic stability.",
            "केन्द्र या त्रिकोण में बली चतुर्थेश गृह-सुख और संपत्ति में स्थिरता देता है।",
        ),
    ),
    "BPHS-W2-CH15-004": (
        _out(
            "BPHS-W2-CH15-004",
            1,
            "family",
            "domestic_restlessness",
            "CAUTION",
            "Malefic pressure on the 4th house can create inner restlessness or residence changes.",
            "चतुर्थ भाव पर पाप प्रभाव मन की अशांति या निवास परिवर्तन का संकेत देता है।",
        ),
    ),
    "BPHS-W2-CH15-007": (
        _out(
            "BPHS-W2-CH15-007",
            1,
            "property",
            "relocation_away_from_birthplace",
            "CONTEXTUAL",
            "4th lord in 6/8/12 often indicates peace or residence cultivated away from birthplace.",
            "त्रिक भाव में चतुर्थेश जन्मस्थान से दूर निवास या कार्य से संतोष दर्शाता है।",
        ),
        _out(
            "BPHS-W2-CH15-007",
            2,
            "family",
            "domestic_adjustment_needed",
            "CAUTION",
            "4th lord in 6/8/12 calls for extra care toward domestic comfort and property upkeep.",
            "त्रिक भाव में चतुर्थेश होने से घरेलू सुख और संपत्ति की देखभाल में सावधानी रखें।",
        ),
    ),
    "BPHS-W2-CH16-001": (
        _out(
            "BPHS-W2-CH16-001",
            1,
            "education",
            "analytical_discernment",
            "SUPPORT",
            "Strong 5th lord sharpens analytical discernment, creativity, and learning.",
            "बली पंचमेश विवेक, रचनात्मकता और उच्च शिक्षा में प्रगति देता है।",
        ),
    ),
    "BPHS-W2-CH16-006": (
        _out(
            "BPHS-W2-CH16-006",
            1,
            "education",
            "intense_focused_intellect",
            "CONTEXTUAL",
            "Malefic influence on the 5th house sharpens critical focus suited to research or strategy.",
            "पंचम भाव पर पाप प्रभाव तीक्ष्ण और शोधपरक बुद्धि देता है जिसे सही दिशा देना उपयोगी है।",
        ),
    ),
    "BPHS-W2-CH16-009": (
        _out(
            "BPHS-W2-CH16-009",
            1,
            "education",
            "specialized_unconventional_study",
            "CONTEXTUAL",
            "5th lord in 6/8/12 favors specialized, research-oriented, or unconventional learning.",
            "त्रिक भाव में पंचमेश होने से विशिष्ट, शोधपरक या अपरंपरागत अध्ययन में रुचि बढ़ती है।",
        ),
    ),
    "BPHS-W2-CH17-001": (
        _out(
            "BPHS-W2-CH17-001",
            1,
            "legal_disputes",
            "competitive_upachaya_drive",
            "SUPPORT",
            "Natural malefics in the 6th (Upachaya) house channel competitive drive into overcoming obstacles.",
            "षष्ठ उपचय भाव में पाप ग्रह प्रतिस्पर्धा और विरोधियों पर विजय की क्षमता देते हैं।",
        ),
    ),
    "BPHS-W2-CH17-002": (
        _out(
            "BPHS-W2-CH17-002",
            1,
            "career",
            "service_and_operations_strength",
            "SUPPORT",
            "Strong 6th lord supports careers built on daily discipline, service, analysis, and operations.",
            "बली षष्ठेश सेवा, विश्लेषण और कार्य-प्रणाली में दक्षता प्रदान करता है।",
        ),
    ),
    "BPHS-W2-CH17-003": (
        _out(
            "BPHS-W2-CH17-003",
            1,
            "legal_disputes",
            "conciliatory_dispute_resolution",
            "SUPPORT",
            "Benefics in the 6th house incline toward mediation and fair resolution of disputes.",
            "षष्ठ भाव में शुभ ग्रह विवादों को संवाद और निष्पक्षता से सुलझाने में सहायक होते हैं।",
        ),
    ),
    "BPHS-W2-CH18-001": (
        _out(
            "BPHS-W2-CH18-001",
            1,
            "marriage",
            "steady_partnership_respect",
            "SUPPORT",
            "Dignified 7th lord supports mutual respect and steadiness in marriage and partnerships.",
            "बली सप्तमेश दांपत्य जीवन और साझेदारी में परस्पर सम्मान व स्थिरता देता है।",
        ),
    ),
    "BPHS-W2-CH18-003": (
        _out(
            "BPHS-W2-CH18-003",
            1,
            "marriage",
            "affection_and_harmony",
            "SUPPORT",
            "Well-dignified Venus nurtures affection, aesthetic harmony, and partnership warmth.",
            "बलवान शुक्र प्रेम, सौहार्द और दांपत्य सुख को पुष्ट करता है।",
        ),
    ),
    "BPHS-W2-CH18-004": (
        _out(
            "BPHS-W2-CH18-004",
            1,
            "marriage",
            "partnership_boundary_patience",
            "CAUTION",
            "Malefics in the 7th house call for patience and transparent boundaries in partnerships.",
            "सप्तम भाव में पाप ग्रह होने से संबंधों में धैर्य और स्पष्ट संवाद आवश्यक है।",
        ),
    ),
    "BPHS-W2-CH18-007": (
        _out(
            "BPHS-W2-CH18-007",
            1,
            "marriage",
            "role_and_finance_clarity",
            "CAUTION",
            "7th lord in 6/8/12 advises extra clarity on partnership roles and shared obligations.",
            "त्रिक भाव में सप्तमेश होने से साझेदारी में भूमिकाओं और दायित्वों की स्पष्टता आवश्यक है।",
        ),
    ),
    "BPHS-W2-CH19-004": (
        _out(
            "BPHS-W2-CH19-004",
            1,
            "spiritual_growth",
            "resilience_through_transitions",
            "SUPPORT",
            "Well-placed 8th lord turns major transitions into deeper self-awareness and resilience.",
            "बली अष्टमेश बड़े परिवर्तनों में आत्मिक धैर्य और गहन समझ प्रदान करता है।",
        ),
    ),
    "BPHS-W2-CH19-005": (
        _out(
            "BPHS-W2-CH19-005",
            1,
            "longevity_risk",
            "protective_perspective",
            "SUPPORT",
            "Benefics influencing the 8th house bring calm perspective during uncertain periods.",
            "अष्टम भाव पर शुभ दृष्टि कठिन समय में संतुलित दृष्टिकोण और सुरक्षा देती है।",
        ),
    ),
    "BPHS-W2-CH20-001": (
        _out(
            "BPHS-W2-CH20-001",
            1,
            "spiritual_growth",
            "ethical_conviction_mentorship",
            "SUPPORT",
            "Dignified 9th lord in Kendra/Trikona strengthens ethical conviction and wise guidance.",
            "केन्द्र या त्रिकोण में बली नवमेश धर्म, नैतिकता और गुरुजनों का मार्गदर्शन देता है।",
        ),
    ),
    "BPHS-W2-CH20-007": (
        _out(
            "BPHS-W2-CH20-007",
            1,
            "spiritual_growth",
            "questioning_inherited_beliefs",
            "CONTEXTUAL",
            "Malefic contact with the 9th house prompts independent questioning of inherited beliefs.",
            "नवम भाव पर पाप प्रभाव पारंपरिक मान्यताओं पर स्वतंत्र चिंतन को प्रेरित करता है।",
        ),
    ),
    "BPHS-W2-CH21-001": (
        _out(
            "BPHS-W2-CH21-001",
            1,
            "career",
            "professional_credibility",
            "SUPPORT",
            "Dignified 10th lord supports steady career direction and professional credibility.",
            "बली दशमेश स्थिर करियर दिशा और कार्यक्षेत्र में प्रतिष्ठा देता है।",
        ),
    ),
    "BPHS-W2-CH21-003": (
        _out(
            "BPHS-W2-CH21-003",
            1,
            "public_status",
            "ethical_reputation_goodwill",
            "SUPPORT",
            "Natural benefics influencing the 10th house encourage ethical reputation and goodwill.",
            "दशम भाव पर शुभ प्रभाव कार्यक्षेत्र में सद्भाव और सम्मान बढ़ाता है।",
        ),
    ),
    "BPHS-W2-CH21-007": (
        _out(
            "BPHS-W2-CH21-007",
            1,
            "career",
            "specialized_service_career",
            "CONTEXTUAL",
            "10th lord in 6/8/12 points toward specialized service, research, or overseas work.",
            "त्रिक भाव में दशमेश होने से विशिष्ट सेवा, शोध या दूरस्थ कार्यक्षेत्र में प्रगति होती है।",
        ),
    ),
    "BPHS-W2-CH22-001": (
        _out(
            "BPHS-W2-CH22-001",
            1,
            "finance",
            "fulfilment_of_long_range_gains",
            "SUPPORT",
            "Well-placed 11th lord supports steady fulfilment of goals and constructive gains.",
            "बली एकादशेश दीर्घकालीन लक्ष्यों की पूर्ति और निरंतर लाभ देता है।",
        ),
    ),
    "BPHS-W2-CH22-006": (
        _out(
            "BPHS-W2-CH22-006",
            1,
            "finance",
            "ambitious_persistence_in_gains",
            "SUPPORT",
            "Natural malefics in the 11th house lend grit and determination toward ambitious gains.",
            "एकादश भाव में पाप ग्रह महत्वाकांक्षी लक्ष्यों की प्राप्ति में दृढ़ता देते हैं।",
        ),
    ),
    "BPHS-W2-CH23-002": (
        _out(
            "BPHS-W2-CH23-002",
            1,
            "finance",
            "purposeful_charitable_spending",
            "SUPPORT",
            "Dignified 12th lord supports purposeful expenditure on learning, well-being, or charity.",
            "बली द्वादशेश शिक्षा, स्वास्थ्य और परोपकार में सार्थक व्यय का संकेत देता है।",
        ),
    ),
    "BPHS-W2-CH23-004": (
        _out(
            "BPHS-W2-CH23-004",
            1,
            "spiritual_growth",
            "contemplation_and_detachment",
            "SUPPORT",
            "Jupiter or Ketu influencing the 12th house deepens contemplation, compassion, and detachment.",
            "द्वादश भाव में गुरु या केतु का प्रभाव आध्यात्मिक चिंतन, करुणा और वैराग्य को गहरा करता है।",
        ),
    ),
    "BPHS-W2-CH23-005": (
        _out(
            "BPHS-W2-CH23-005",
            1,
            "spiritual_growth",
            "peaceful_rest_and_closure",
            "SUPPORT",
            "Benefics in the 12th house encourage serene rest and gentle emotional closure.",
            "द्वादश भाव में शुभ ग्रह शांत विश्राम और मानसिक संतोष प्रदान करते हैं।",
        ),
        _out(
            "BPHS-W2-CH23-005",
            2,
            "foreign_travel",
            "harmonious_distant_sojourn",
            "CONTEXTUAL",
            "Benefics in the 12th house support peaceful travel or distant stays.",
            "द्वादश भाव में शुभ ग्रह दूरस्थ यात्रा या प्रवास में सहजता देते हैं।",
        ),
    ),
    "BPHS-W2-CH23-006": (
        _out(
            "BPHS-W2-CH23-006",
            1,
            "finance",
            "unplanned_financial_outflows",
            "CAUTION",
            "Heavy malefic pressure on the 12th house can heighten unplanned outflows; budget carefully.",
            "द्वादश भाव पर पाप प्रभाव अनियोजित व्यय बढ़ा सकता है, अतः बजट अनुशासन आवश्यक है।",
        ),
    ),
}

from parashar.knowledge.bphs_outcomes_v5 import BPHS_V5_OUTCOMES as _V5  # noqa: E402

BPHS_EXPLICIT_OUTCOMES.update(_V5)
