"""V5 Expansion of Explicit Atomic Outcomes for Executable BPHS Wave Rules.

Converts previously orphaned NEUTRAL executable predictive rules (W2 Ch. 11-24,
W3 Ch. 26, W6 Ch. 9) into explicit, passage-aligned atomic outcomes without
keyword-fragment polarity inference.
"""

from __future__ import annotations

from typing import Any


def _o(
    rid: str, idx: int, domain: str, event: str, direction: str, en: str, hi: str
) -> dict[str, Any]:
    return {
        "outcome_id": f"{rid}-OUT-{idx:02d}",
        "source_rule_id": rid,
        "domain": domain,
        "event": event,
        "direction": direction,
        "en": en,
        "hi": hi,
        "source_verified": False,
    }


BPHS_V5_OUTCOMES: dict[str, tuple[dict[str, Any], ...]] = {
    "BPHS-W2-CH11-005": (
        _o(
            "BPHS-W2-CH11-005",
            1,
            "health",
            "shubhakartari_protection",
            "SUPPORT",
            "Shubhakartari around Lagna shields vitality and supports constructive beginnings.",
            "लग्न के दोनों ओर शुभ ग्रह (शुभकर्तरी योग) स्वास्थ्य, आत्मबल और शुभ प्रगति में सहायक होते हैं।",
        ),
    ),
    "BPHS-W2-CH11-006": (
        _o(
            "BPHS-W2-CH11-006",
            1,
            "health",
            "papakartari_pressure",
            "CAUTION",
            "Papakartari hemming Lagna brings pressure that rewards patience and steady routines.",
            "लग्न के दोनों ओर पाप ग्रह (पापकर्तरी योग) दबाव बढ़ा सकते हैं; धैर्य और नियमित दिनचर्या रखें।",
        ),
    ),
    "BPHS-W2-CH12-009": (
        _o(
            "BPHS-W2-CH12-009",
            1,
            "public_status",
            "concentrated_self_focus",
            "SUPPORT",
            "Multiple planets in Lagna intensify personal drive, visibility, and initiative.",
            "लग्न में अनेक ग्रहों की युति व्यक्तित्व में प्रभाव, सक्रियता और पहल बढ़ाती है।",
        ),
    ),
    "BPHS-W2-CH13-004": (
        _o(
            "BPHS-W2-CH13-004",
            1,
            "finance",
            "jupiter_wealth_support",
            "SUPPORT",
            "Jupiter influencing the 2nd house supports sound financial judgement and savings.",
            "द्वितीय भाव पर गुरु का प्रभाव धन-संचय और विवेकपूर्ण आर्थिक निर्णय में सहायक होता है।",
        ),
    ),
    "BPHS-W2-CH13-005": (
        _o(
            "BPHS-W2-CH13-005",
            1,
            "finance",
            "dhana_yoga_linkage",
            "SUPPORT",
            "2nd lord linked with 9th or 11th lord builds classical Dhana Yoga support.",
            "द्वितीयेश का नवमेश या एकादशेश से संबंध धन-योग और आर्थिक उन्नति को बल देता है।",
        ),
    ),
    "BPHS-W2-CH13-007": (
        _o(
            "BPHS-W2-CH13-007",
            1,
            "education",
            "eloquent_learning_2nd",
            "SUPPORT",
            "Mercury or Jupiter influencing the 2nd house sharpens speech and learning retention.",
            "द्वितीय भाव पर बुध या गुरु की दृष्टि वाणी-कौशल और शिक्षा में स्पष्टता लाती है।",
        ),
    ),
    "BPHS-W2-CH14-005": (
        _o(
            "BPHS-W2-CH14-005",
            1,
            "career",
            "comm_media_initiative",
            "SUPPORT",
            "Mercury or Rahu influencing the 3rd house favors communication, media, and digital initiative.",
            "तृतीय भाव पर बुध या राहु का प्रभाव संवाद, तकनीकी कौशल और उद्यमशीलता बढ़ाता है।",
        ),
    ),
    "BPHS-W2-CH15-006": (
        _o(
            "BPHS-W2-CH15-006",
            1,
            "property",
            "property_income_link",
            "SUPPORT",
            "4th lord linked with 2nd or 11th supports asset building and property-linked gains.",
            "चतुर्थेश का द्वितीयेश या एकादशेश से संबंध संपत्ति-निर्माण और आर्थिक लाभ का संकेत देता है।",
        ),
        _o(
            "BPHS-W2-CH15-006",
            2,
            "finance",
            "asset_backed_savings",
            "SUPPORT",
            "4th-2nd/11th linkage strengthens tangible savings and domestic security.",
            "चतुर्थेश का धन-भावों से जुड़ाव स्थायी बचत और पारिवारिक सुरक्षा को पुष्ट करता है।",
        ),
    ),
    "BPHS-W2-CH18-009": (
        _o(
            "BPHS-W2-CH18-009",
            1,
            "business",
            "partnership_driven_career",
            "SUPPORT",
            "7th lord linked with 10th or 11th favors business partnerships and client growth.",
            "सप्तमेश का दशमेश या एकादशेश से संबंध व्यापारिक साझेदारी और लाभ बढ़ाता है।",
        ),
        _o(
            "BPHS-W2-CH18-009",
            2,
            "marriage",
            "status_through_alliance",
            "SUPPORT",
            "7th-10th/11th linkage brings mutual growth through marriage or committed partnership.",
            "सप्तमेश का कर्म/लाभ भाव से जुड़ाव दांपत्य और साझेदारी में उन्नति देता है।",
        ),
    ),
    "BPHS-W2-CH20-002": (
        _o(
            "BPHS-W2-CH20-002",
            1,
            "spiritual_growth",
            "jupiter_dharma_grace",
            "SUPPORT",
            "Jupiter influencing the 9th house deepens mentorship, ethical clarity, and fortune.",
            "नवम भाव पर गुरु का प्रभाव भाग्य, धर्म और गुरुजनों का मार्गदर्शन पुष्ट करता है।",
        ),
    ),
    "BPHS-W2-CH20-006": (
        _o(
            "BPHS-W2-CH20-006",
            1,
            "career",
            "dharma_karma_raja_yoga",
            "SUPPORT",
            "9th lord linked with 10th lord forms Dharma-Karmadhipati Yoga supporting authority and career rise.",
            "नवमेश और दशमेश का संबंध धर्म-कर्माधिपति योग बनाकर करियर और अधिकार में उन्नति देता है।",
        ),
        _o(
            "BPHS-W2-CH20-006",
            2,
            "public_status",
            "principled_recognition",
            "SUPPORT",
            "9th-10th lordship tie promotes lasting professional recognition and ethical standing.",
            "नवम-दशम संबंध से समाज और कार्यक्षेत्र में स्थायी प्रतिष्ठा बढ़ती है।",
        ),
    ),
    "BPHS-W2-CH21-002": (
        _o(
            "BPHS-W2-CH21-002",
            1,
            "career",
            "digbala_authority_10th",
            "SUPPORT",
            "Sun or Mars in the 10th house carries Digbala favoring decisive authority and leadership.",
            "दशम भाव में सूर्य या मंगल दिगबली होकर नेतृत्व और प्रशासनिक शक्ति देते हैं।",
        ),
    ),
    "BPHS-W2-CH21-004": (
        _o(
            "BPHS-W2-CH21-004",
            1,
            "career",
            "disciplined_craft_saturn",
            "SUPPORT",
            "Well-placed Saturn as Karma karaka rewards sustained craft, patience, and structured work.",
            "बलवान शनि कर्म-कारक के रूप में धैर्यपूर्ण परिश्रम और दीर्घकालीन करियर स्थिरता देता है।",
        ),
    ),
    "BPHS-W2-CH21-005": (
        _o(
            "BPHS-W2-CH21-005",
            1,
            "career",
            "advisory_intellect_career",
            "SUPPORT",
            "Mercury or Jupiter in the 10th house supports advisory, analytical, or teaching careers.",
            "दशम भाव में बुध या गुरु परामर्श, शिक्षण और बौद्धिक कार्यक्षेत्र में सफलता देते हैं।",
        ),
        _o(
            "BPHS-W2-CH21-005",
            2,
            "education",
            "applied_knowledge_reputation",
            "SUPPORT",
            "Mercury/Jupiter in the 10th converts learning into respected professional work.",
            "दशम भाव के बुध/गुरु ज्ञान को प्रतिष्ठित व्यावसायिक उपलब्धियों में बदलते हैं।",
        ),
    ),
    "BPHS-W2-CH21-006": (
        _o(
            "BPHS-W2-CH21-006",
            1,
            "career",
            "kendra_trikona_career_anchor",
            "SUPPORT",
            "10th lord placed in Kendra or Trikona anchors career momentum and public visibility.",
            "केन्द्र या त्रिकोण में दशमेश करियर दिशा और कार्यक्षेत्र की प्रतिष्ठा को सुदृढ़ करता है।",
        ),
    ),
    "BPHS-W2-CH22-002": (
        _o(
            "BPHS-W2-CH22-002",
            1,
            "finance",
            "upachaya_gains_11th",
            "SUPPORT",
            "Planets in the 11th house activate Upachaya growth in income, networks, and goals.",
            "एकादश भाव में ग्रह उपचय वृद्धि के कारण आय, संपर्क और लक्ष्य-पूर्ति में सहायक होते हैं।",
        ),
    ),
    "BPHS-W2-CH22-004": (
        _o(
            "BPHS-W2-CH22-004",
            1,
            "finance",
            "income_savings_synergy",
            "SUPPORT",
            "11th lord linked with 2nd or 10th converts professional effort into accumulated wealth.",
            "एकादशेश का द्वितीय या दशम भाव से संबंध आय और बचत को मजबूत करता है।",
        ),
    ),
    "BPHS-W2-CH22-005": (
        _o(
            "BPHS-W2-CH22-005",
            1,
            "finance",
            "jupiter_gain_expansion",
            "SUPPORT",
            "Jupiter influencing the 11th house expands principled gains and supportive alliances.",
            "एकादश भाव पर गुरु का प्रभाव लाभ के अवसर और सहयोगी मित्र-समूह बढ़ाता है।",
        ),
    ),
    "BPHS-W2-CH22-007": (
        _o(
            "BPHS-W2-CH22-007",
            1,
            "finance",
            "gains_redirected_to_outflow",
            "CAUTION",
            "11th lord in the 12th directs gains toward expenses, travel, or reinvestment; track cashflow.",
            "द्वादश भाव में एकादशेश होने से आय यात्रा, निवेश या व्यय में लग सकती है; बजट नियंत्रण रखें।",
        ),
    ),
    "BPHS-W2-CH24-001": (
        _o(
            "BPHS-W2-CH24-001",
            1,
            "health",
            "self_rooted_vitality",
            "SUPPORT",
            "Lagna lord in the 1st house strengthens self-reliance, resilience, and personal clarity.",
            "लग्न में लग्नेश आत्मविश्वास, स्वास्थ्य और स्वतंत्र निर्णय क्षमता को बल देता है।",
        ),
    ),
    "BPHS-W2-CH24-002": (
        _o(
            "BPHS-W2-CH24-002",
            1,
            "career",
            "self_in_profession",
            "SUPPORT",
            "Lagna lord in the 10th house aligns personal identity with career leadership and status.",
            "दशम भाव में लग्नेश व्यक्ति को कार्यक्षेत्र में नेतृत्व और उच्च प्रतिष्ठा की ओर ले जाता है।",
        ),
    ),
    "BPHS-W2-CH24-003": (
        _o(
            "BPHS-W2-CH24-003",
            1,
            "spiritual_growth",
            "fortune_aligned_self",
            "SUPPORT",
            "Lagna lord in the 9th house supports good fortune, mentorship, and principled growth.",
            "नवम भाव में लग्नेश भाग्य वृद्धि, धर्म और गुरुजनों का सहयोग प्रदान करता है।",
        ),
    ),
    "BPHS-W2-CH24-004": (
        _o(
            "BPHS-W2-CH24-004",
            1,
            "finance",
            "wealth_to_gains_flow",
            "SUPPORT",
            "2nd lord in the 11th house forms a strong Dhana combination for steady wealth accumulation.",
            "एकादश भाव में द्वितीयेश धन-वृद्धि और निरंतर आर्थिक लाभ का शुभ योग बनाता है।",
        ),
    ),
    "BPHS-W2-CH24-005": (
        _o(
            "BPHS-W2-CH24-005",
            1,
            "career",
            "effort_drives_success",
            "SUPPORT",
            "3rd lord in 6th or 10th turns disciplined initiative into competitive career progress.",
            "षष्ठ या दशम भाव में तृतीयेश परिश्रम और साहस को व्यावसायिक सफलता में बदलता है।",
        ),
    ),
    "BPHS-W2-CH24-006": (
        _o(
            "BPHS-W2-CH24-006",
            1,
            "property",
            "home_career_synergy",
            "SUPPORT",
            "4th lord in the 10th links domestic stability and property with professional standing.",
            "दशम भाव में चतुर्थेश संपत्ति, सुख और करियर प्रतिष्ठा के बीच सुदृढ़ संतुलन बनाता है।",
        ),
    ),
    "BPHS-W2-CH24-007": (
        _o(
            "BPHS-W2-CH24-007",
            1,
            "education",
            "merit_intellect_alignment",
            "SUPPORT",
            "5th lord in 1st or 9th amplifies discernment, education, and creative merit.",
            "लग्न या नवम भाव में पंचमेश उच्च शिक्षा, विवेक और पूर्वपुण्य का सहयोग देता है।",
        ),
    ),
    "BPHS-W2-CH24-008": (
        _o(
            "BPHS-W2-CH24-008",
            1,
            "legal_disputes",
            "viparita_obstacle_reversal",
            "SUPPORT",
            "6th lord in 8th or 12th (Viparita Raja Yoga) helps resolve persistent opposition over time.",
            "अष्टम या द्वादश में षष्ठेश (विपरीत राजयोग) विरोधियों और बाधाओं को दूर करने में सहायक होता है।",
        ),
    ),
    "BPHS-W2-CH24-009": (
        _o(
            "BPHS-W2-CH24-009",
            1,
            "marriage",
            "prominent_partnership",
            "SUPPORT",
            "7th lord in 1st or 10th highlights committed partnership and client-facing visibility.",
            "लग्न या दशम भाव में सप्तमेश दांपत्य व व्यावसायिक साझेदारी को प्रमुखता देता है।",
        ),
    ),
    "BPHS-W2-CH24-010": (
        _o(
            "BPHS-W2-CH24-010",
            1,
            "longevity_risk",
            "viparita_resilience_8th",
            "SUPPORT",
            "8th lord in 6th or 12th (Viparita Raja Yoga) supports resilience through sudden shifts.",
            "षष्ठ या द्वादश में अष्टमेश आकस्मिक चुनौतियों से उबरने की शक्ति देता है।",
        ),
    ),
    "BPHS-W2-CH24-011": (
        _o(
            "BPHS-W2-CH24-011",
            1,
            "career",
            "dharma_into_karma",
            "SUPPORT",
            "9th lord in the 10th house channels fortune and ethics directly into career elevation.",
            "दशम भाव में नवमेश भाग्य और धर्म को कार्यक्षेत्र की उन्नति से जोड़ता है।",
        ),
    ),
    "BPHS-W2-CH24-012": (
        _o(
            "BPHS-W2-CH24-012",
            1,
            "career",
            "karma_supported_by_fortune",
            "SUPPORT",
            "10th lord in the 9th house anchors career growth in mentorship, principles, and fortune.",
            "नवम भाव में दशमेश करियर को भाग्य, उच्च शिक्षा और मार्गदर्शन से जोड़ता है।",
        ),
    ),
    "BPHS-W2-CH24-013": (
        _o(
            "BPHS-W2-CH24-013",
            1,
            "finance",
            "career_yields_gains",
            "SUPPORT",
            "10th lord in the 11th house converts professional effort directly into rising income and gains.",
            "एकादश भाव में दशमेश व्यावसायिक कर्म को निरंतर लाभ और पदोन्नति में बदलता है।",
        ),
    ),
    "BPHS-W2-CH24-014": (
        _o(
            "BPHS-W2-CH24-014",
            1,
            "finance",
            "gains_build_savings",
            "SUPPORT",
            "11th lord in the 2nd house stores incoming gains directly into family wealth and savings.",
            "द्वितीय भाव में एकादशेश आय को स्थायी धन-संचय और पारिवारिक समृद्धि में बदलता है।",
        ),
    ),
    "BPHS-W2-CH24-015": (
        _o(
            "BPHS-W2-CH24-015",
            1,
            "foreign_travel",
            "distant_fortune_12th",
            "SUPPORT",
            "12th lord in 9th or 12th favors purposeful foreign travel, research, or spiritual retreat.",
            "नवम या द्वादश में द्वादशेश विदेश यात्रा, शोध और आध्यात्मिक एकांत में लाभ देता है।",
        ),
    ),
    "BPHS-W2-CH24-016": (
        _o(
            "BPHS-W2-CH24-016",
            1,
            "public_status",
            "raja_yoga_parivartana",
            "SUPPORT",
            "Kendra–Trikona lord exchange (Parivartana Raja Yoga) strengthens authority and career rise.",
            "केन्द्र-त्रिकोण भावेशों का राशि परिवर्तन राजयोग बनाकर प्रतिष्ठा और अधिकार बढ़ाता है।",
        ),
    ),
    "BPHS-W2-CH24-017": (
        _o(
            "BPHS-W2-CH24-017",
            1,
            "health",
            "dusthana_lord_friction",
            "CAUTION",
            "Dusthana lord in Kendra/Trikona can introduce recurring effort or periodic friction.",
            "केन्द्र या त्रिकोण में त्रिक भावेश होने से प्रयास के साथ उतार-चढ़ाव और सतर्कता अपेक्षित है।",
        ),
    ),
    "BPHS-W3-CH26-012": (
        _o(
            "BPHS-W3-CH26-012",
            1,
            "relationships",
            "mutual_aspect_sambandha",
            "SUPPORT",
            "Mutual aspect (Paraspara Drishti) creates active planetary exchange and collaboration.",
            "दो ग्रहों की परस्पर दृष्टि सक्रिय संबंध और परस्पर प्रभाव उत्पन्न करती है।",
        ),
    ),
    "BPHS-W3-CH26-013": (
        _o(
            "BPHS-W3-CH26-013",
            1,
            "public_status",
            "lord_aspects_own_house",
            "SUPPORT",
            "A house lord aspecting its own house protects and stabilizes that house's significations.",
            "अपने भाव पर स्वयं भावेश की दृष्टि उस भाव के शुभ फलों की रक्षा करती है।",
        ),
    ),
    "BPHS-W3-CH26-016": (
        _o(
            "BPHS-W3-CH26-016",
            1,
            "health",
            "benefic_aspect_on_lagna",
            "SUPPORT",
            "Full benefic aspect onto Lagna strengthens resilience, poise, and constructive outlook.",
            "लग्न पर शुभ ग्रह की पूर्ण दृष्टि स्वास्थ्य, सौम्यता और आत्मबल की रक्षा करती है।",
        ),
    ),
    "BPHS-W6-CH09-004": (
        _o(
            "BPHS-W6-CH09-004",
            1,
            "health",
            "nodal_axis_sensitivity",
            "CAUTION",
            "Rahu/Ketu contacting Lagna or Moon heightens restlessness; keep grounding routines.",
            "लग्न या चन्द्र पर राहु-केतु का प्रभाव मानसिक चंचलता बढ़ा सकता है; नियमित साधना उपयोगी है।",
        ),
    ),
    "BPHS-W6-CH09-005": (
        _o(
            "BPHS-W6-CH09-005",
            1,
            "public_status",
            "kendra_malefic_intensity",
            "CAUTION",
            "Multiple malefics in Kendras intensify responsibility and call for balanced pacing.",
            "केन्द्र भावों में अनेक पाप ग्रह कार्यभार और तनाव बढ़ा सकते हैं; संतुलित निर्णय लें।",
        ),
    ),
}
