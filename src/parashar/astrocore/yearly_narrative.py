"""Evidence-grounded, bilingual Jyotish yearly narrative composition engine.

Composes professional English and Hindi interpretations from already-computed natal,
dasha, July-1 Gochara, and Ashtakavarga inputs using the centralized Jyotish
vocabulary library (`jyotish_vocab.py`). Does not alter calculations or scores.
"""

from __future__ import annotations

from datetime import date
from typing import Any

from parashar.astrocore.jyotish_vocab import PLANETARY_VOCAB, VOCAB_VERSION

_SIGN_EN = (
    "Aries",
    "Taurus",
    "Gemini",
    "Cancer",
    "Leo",
    "Virgo",
    "Libra",
    "Scorpio",
    "Sagittarius",
    "Capricorn",
    "Aquarius",
    "Pisces",
)
_SIGN_HI = (
    "मेष",
    "वृषभ",
    "मिथुन",
    "कर्क",
    "सिंह",
    "कन्या",
    "तुला",
    "वृश्चिक",
    "धनु",
    "मकर",
    "कुंभ",
    "मीन",
)
_SIGN_LORD = ("MA", "VE", "ME", "MO", "SU", "ME", "VE", "MA", "JU", "SA", "SA", "JU")
_P_EN = {
    "SU": "Sun",
    "MO": "Moon",
    "MA": "Mars",
    "ME": "Mercury",
    "JU": "Jupiter",
    "VE": "Venus",
    "SA": "Saturn",
    "RA": "Rahu",
    "KE": "Ketu",
}
_P_HI = {
    "SU": "सूर्य",
    "MO": "चन्द्र",
    "MA": "मंगल",
    "ME": "बुध",
    "JU": "गुरु",
    "VE": "शुक्र",
    "SA": "शनि",
    "RA": "राहु",
    "KE": "केतु",
}

_HOUSE_TOPICS: dict[int, dict[str, tuple[str, str]]] = {
    1: {
        "default": (
            "personal direction, vitality, and approach to transition",
            "व्यक्तिगत दिशा, ऊर्जा और परिवर्तनों के प्रति दृष्टिकोण",
        ),
        "childhood": (
            "confidence, daily routine, and foundational habits",
            "आत्मविश्वास, दैनिक दिनचर्या और आधारभूत आदतें",
        ),
    },
    2: {
        "default": (
            "accumulated resources, family obligations, and financial stewardship",
            "संचित संसाधन, पारिवारिक दायित्व और आर्थिक अनुशासन",
        ),
        "childhood": (
            "family environment, speech development, and early learning",
            "पारिवारिक वातावरण, वाणी और प्रारम्भिक संस्कार",
        ),
    },
    3: {
        "default": (
            "initiative, communication, applied skill, and short journeys",
            "पहल, संवाद, व्यावहारिक कौशल और छोटी यात्राएँ",
        ),
    },
    4: {
        "default": (
            "domestic stability, residence, property, and emotional composure",
            "गृह-सुख, निवास, संपत्ति और मानसिक स्थिरता",
        ),
    },
    5: {
        "default": (
            "considered judgement, creativity, children, and advisory planning",
            "विवेक, रचनात्मकता, संतान और दीर्घकालीन योजना",
        ),
        "childhood": (
            "scholastic concentration, memory, and creative development",
            "शैक्षणिक एकाग्रता, स्मरण-शक्ति और रचनात्मक विकास",
        ),
        "youth": (
            "higher study, examinations, specialised skill, and intellectual output",
            "उच्च अध्ययन, परीक्षाएँ, विशेष कौशल और बौद्धिक प्रगति",
        ),
        "senior": (
            "children's stability, mentoring, and reflective counsel",
            "संतान का स्थायित्व, मार्गदर्शन और अनुभव का आदान-प्रदान",
        ),
    },
    6: {
        "default": (
            "service obligations, workload management, competition, and routine discipline",
            "सेवा दायित्व, कार्यभार प्रबंधन, प्रतिस्पर्धा और नियमित अनुशासन",
        ),
    },
    7: {
        "default": (
            "marriage, committed partnerships, clients, and mutual agreements",
            "विवाह, प्रतिबद्ध साझेदारी, ग्राहक और पारस्परिक समझौते",
        ),
        "childhood": (
            "peer cooperation and social adaptability",
            "सहपाठियों से सहयोग और सामाजिक तालमेल",
        ),
        "youth": (
            "interpersonal maturity and collaborative relationships",
            "पारस्परिक समझ और सहयोगात्मक संबंध",
        ),
        "senior": (
            "companionship, spouse's wellbeing, and mutual support",
            "जीवनसाथी का स्वास्थ्य, साथ और पारस्परिक सहयोग",
        ),
    },
    8: {
        "default": (
            "shared resources, structural transitions, research, and risk management",
            "साझा संसाधन, बड़े परिवर्तन, शोध और जोखिम प्रबंधन",
        ),
    },
    9: {
        "default": (
            "higher principles, mentors, long-distance travel, and ethical counsel",
            "उच्च सिद्धांत, गुरुजन, लंबी यात्राएँ और अनुभवी मार्गदर्शन",
        ),
    },
    10: {
        "default": (
            "profession, public authority, reputation, and executive responsibility",
            "कर्मक्षेत्र, अधिकार, व्यावसायिक प्रतिष्ठा और प्रमुख दायित्व",
        ),
        "childhood": (
            "academic discipline and guidance from parents and teachers",
            "शैक्षणिक अनुशासन तथा माता-पिता व शिक्षकों का मार्गदर्शन",
        ),
        "youth": (
            "career direction, practical training, and entry into professional work",
            "करियर की दिशा, व्यावहारिक प्रशिक्षण और कार्यक्षेत्र में प्रवेश",
        ),
        "senior": (
            "professional legacy, advisory roles, and retirement transition",
            "व्यावसायिक विरासत, परामर्श भूमिकाएँ और सेवानिवृत्ति योजना",
        ),
    },
    11: {
        "default": (
            "income, fulfilment of objectives, and institutional networks",
            "आय, लक्ष्यों की पूर्ति और व्यावसायिक संपर्क-तंत्र",
        ),
    },
    12: {
        "default": (
            "expenditure control, foreign or distant associations, and deliberate retreat",
            "व्यय नियंत्रण, दूरस्थ या विदेश संपर्क और संतुलित विश्राम",
        ),
    },
}

_AXIS_VARIANTS: dict[str, tuple[tuple[str, str], ...]] = {
    "1/1": (
        (
            "The Antardasha reinforces the Mahadasha's primary houses, favouring concentrated effort over divided attention.",
            "अंतर्दशा महादशा के मुख्य भावों को ही बल देती है; अतः बिखरे प्रयासों के स्थान पर एक स्पष्ट प्राथमिकता उपयोगी रहेगी।",
        ),
        (
            "Both active period lords operate from the same natal house, concentrating results around one central agenda.",
            "दोनों सक्रिय दशा स्वामी एक ही भाव में स्थित हैं, जिससे परिणाम एक प्रमुख विषय के इर्द-गिर्द केंद्रित रहेंगे।",
        ),
    ),
    "5/9": (
        (
            "The 5/9 trinal relationship between period lords aligns preparation, judgement, and timely support.",
            "दशा स्वामियों का ५/९ त्रिकोण संबंध तैयारी, विवेक और समयोचित सहयोग को परस्पर जोड़ता है।",
        ),
        (
            "A harmonious trinal axis connects the Mahadasha and Antardasha rulers, supporting measured progress through counsel and foresight.",
            "महादशा और अंतर्दशा स्वामियों का त्रिकोण संबंध उचित परामर्श और दूरदर्शिता से क्रमिक प्रगति का संकेत देता है।",
        ),
    ),
    "3/11": (
        (
            "The 3/11 axis links deliberate initiative with measurable gains through sustained follow-through.",
            "३/११ का संबंध निरंतर प्रयास और व्यावहारिक पहल को क्रमशः लाभ से जोड़ता है।",
        ),
        (
            "Period lords stand in an upachaya 3/11 relationship, where steady execution gradually strengthens outcomes.",
            "दशा स्वामी उपचय ३/११ स्थिति में हैं, जहाँ नियमित कार्यप्रणाली समय के साथ परिणामों को सुदृढ़ करती है।",
        ),
    ),
    "4/10": (
        (
            "The 4/10 angular axis places domestic foundations and professional duties in simultaneous focus.",
            "४/१० का केंद्र संबंध पारिवारिक आधार और व्यावसायिक दायित्वों—दोनों पर एक साथ ध्यान आकर्षित करता है।",
        ),
        (
            "With period lords in mutual kendra (4/10), practical scheduling helps balance private obligations with public responsibilities.",
            "दशा स्वामियों की परस्पर केंद्र (४/१०) स्थिति निजी दायित्वों और सार्वजनिक या कार्यक्षेत्र के कर्तव्यों में संतुलन माँगती है।",
        ),
    ),
    "7/7": (
        (
            "The 7/7 opposition axis brings partnerships and external expectations to the forefront, requiring transparent communication.",
            "७/७ का आमने-सामने का संबंध साझेदारी और बाहरी अपेक्षाओं को प्रमुख बनाता है, जहाँ स्पष्ट संवाद आवश्यक है।",
        ),
        (
            "Operating across the 7th axis, the Mahadasha and Antardasha call for calibration between personal aims and counterpart needs.",
            "सप्तम अक्ष पर सक्रिय यह दशा-युग्म व्यक्तिगत उद्देश्यों और सहयोगियों की अपेक्षाओं के बीच संतुलन की माँग करता है।",
        ),
    ),
    "6/8": (
        (
            "The 6/8 shadashtaka relationship calls for methodical handling of obligations, patience, and avoidance of avoidable risk.",
            "६/८ का षडाष्टक संबंध दायित्वों के क्रमबद्ध निपटान, धैर्य और अनावश्यक जोखिम से बचाव की अपेक्षा करता है।",
        ),
        (
            "Because the active period lords stand 6/8 from each other, transitions may feel demanding unless pending matters are sequenced calmly.",
            "सक्रिय दशा स्वामियों की ६/८ स्थिति में लंबित कार्यों को शांत और व्यवस्थित क्रम से पूरा करना आवश्यक रहेगा।",
        ),
    ),
    "2/12": (
        (
            "The 2/12 axis highlights resource allocation: income potential and expenditure commitments must be evaluated together.",
            "२/१२ का संबंध संसाधन-प्रबंधन पर बल देता है—आय की संभावनाओं के साथ व्यय के दायित्वों की भी समीक्षा आवश्यक है।",
        ),
        (
            "Standing in a 2/12 relationship, the period lords link accumulated reserves with outflows, favouring disciplined budgeting.",
            "२/१२ स्थिति में दशा स्वामी संचित कोष और व्यय को जोड़ते हैं, जिससे सुव्यवस्थित बजट और तरलता पर ध्यान देना उचित रहेगा।",
        ),
    ),
    "UNKNOWN": (
        (
            "Natal house data for the active period lords is incomplete; accordingly, no specific MD–AD house axis is asserted.",
            "सक्रिय दशा स्वामियों का भाव विवरण अपूर्ण है; अतः विशिष्ट महादशा–अंतर्दशा अक्ष का दावा नहीं किया जा रहा।",
        ),
    ),
}

_PRACTICAL_GUIDANCE = {
    "SU": (
        "Establish clear priorities, keep a consistent daily schedule, and take direct ownership of key decisions.",
        "स्पष्ट प्राथमिकताएँ तय करें, नियमित दिनचर्या बनाए रखें और प्रमुख निर्णयों का उत्तरदायित्व स्वयं संभालें।",
    ),
    "MO": (
        "Protect rest and recovery intervals; address sensitive family discussions calmly and without haste.",
        "विश्राम और नींद का संतुलन बनाए रखें; पारिवारिक विषयों पर शांत और संयत संवाद रखें।",
    ),
    "MA": (
        "Channel physical energy into structured exercise and defer consequential disagreements until tempers settle.",
        "ऊर्जा को नियमित शारीरिक अभ्यास में लगाएँ और मतभेदों पर आवेश शांत होने के बाद ही निर्णय लें।",
    ),
    "ME": (
        "Document material agreements in writing, verify figures carefully, and dedicate focused hours to study or correspondence.",
        "महत्वपूर्ण समझौतों को लिखित रूप में रखें, विवरणों की पुष्टि करें और अध्ययन व संवाद के लिए एकाग्र समय दें।",
    ),
    "JU": (
        "Consult experienced domain mentors before long-term commitments and verify legal or financial terms thoroughly.",
        "दीर्घकालीन प्रतिबद्धताओं से पहले अनुभवी मार्गदर्शकों की सलाह लें और नियम-शर्तों की भली-भाँति समीक्षा करें।",
    ),
    "VE": (
        "Audit discretionary expenditure periodically and invest steady attention in close relationships.",
        "ऐच्छिक व्यय की समय-समय पर समीक्षा करें और निकट संबंधों में सौहार्द बनाए रखें।",
    ),
    "SA": (
        "Divide demanding obligations into sequential milestones and execute essential responsibilities without postponement.",
        "कठिन दायित्वों को क्रमबद्ध चरणों में बाँटें और आवश्यक कार्यों को टाले बिना नियमित रूप से पूरा करें।",
    ),
    "RA": (
        "Independently verify unfamiliar proposals and avoid commitments driven by urgency or speculation.",
        "अपरिचित प्रस्तावों की स्वतंत्र रूप से जाँच करें और तात्कालिक दबाव या अटकलों के आधार पर निर्णय न लें।",
    ),
    "KE": (
        "Limit distractions, keep active commitments streamlined, and reserve quiet reflection before major transitions.",
        "अनावश्यक भटकाव कम करें, दायित्वों को सरल रखें और बड़े बदलाव से पहले शांत चिंतन के लिए समय निकालें।",
    ),
}

_TRADITIONAL_UPAYA = {
    "SU": (
        "Optional traditional practice: offer morning water to the rising Sun with focused gratitude.",
        "वैकल्पिक पारंपरिक उपाय: प्रातः उगते सूर्य को शांत भाव से जल अर्पित करें।",
    ),
    "MO": (
        "Optional traditional practice: donate food or milk on Mondays according to your means.",
        "वैकल्पिक पारंपरिक उपाय: सामर्थ्य अनुसार सोमवार को अन्न या दूध का दान करें।",
    ),
    "MA": (
        "Optional traditional practice: contribute to community meals or offer red lentils on Tuesdays.",
        "वैकल्पिक पारंपरिक उपाय: मंगलवार को सामुदायिक भोजन में सहयोग करें या मसूर दाल का दान करें।",
    ),
    "ME": (
        "Optional traditional practice: donate notebooks or educational supplies to students on Wednesdays.",
        "वैकल्पिक पारंपरिक उपाय: बुधवार को विद्यार्थियों को अभ्यास-पुस्तिकाएँ या अध्ययन सामग्री भेंट करें।",
    ),
    "JU": (
        "Optional traditional practice: donate chana dal or study materials on Thursdays.",
        "वैकल्पिक पारंपरिक उपाय: गुरुवार को चना दाल या शैक्षणिक सामग्री का दान करें।",
    ),
    "VE": (
        "Optional traditional practice: support women's education or community welfare initiatives on Fridays.",
        "वैकल्पिक पारंपरिक उपाय: शुक्रवार को कन्या-शिक्षा या जनकल्याण के कार्य में सहयोग करें।",
    ),
    "SA": (
        "Optional traditional practice: assist elders or manual workers through practical service on Saturdays.",
        "वैकल्पिक पारंपरिक उपाय: शनिवार को वृद्धजनों या श्रमिकों की व्यावहारिक सहायता करें।",
    ),
    "RA": (
        "Optional traditional practice: assist persons facing material hardship; avoid fear-driven rituals.",
        "वैकल्पिक पारंपरिक उपाय: आर्थिक कठिनाई से जूझ रहे लोगों की सहायता करें; भय-आधारित अनुष्ठानों से दूर रहें।",
    ),
    "KE": (
        "Optional traditional practice: support quiet charitable or animal-welfare service according to your means.",
        "वैकल्पिक पारंपरिक उपाय: सामर्थ्य अनुसार निःस्वार्थ सेवा या पशु-कल्याण के कार्य में सहयोग करें।",
    ),
}


def _life_stage(age: int | None) -> str:
    if age is None:
        return "unknown"
    if age <= 12:
        return "childhood"
    if age <= 22:
        return "youth"
    if age <= 34:
        return "early_adult"
    if age <= 54:
        return "midlife"
    return "senior"


def _age_on_july1(yr: int, birth_date: date | None, birth_year: int | None) -> int | None:
    if birth_date is not None:
        if yr < birth_date.year:
            return None
        return max(
            0, yr - birth_date.year - (1 if (7, 1) < (birth_date.month, birth_date.day) else 0)
        )
    if birth_year is not None:
        return max(0, yr - birth_year) if yr >= birth_year else None
    return None


def _house_topic(h: int, stage: str) -> tuple[str, str]:
    eff_stage = "default" if stage == "unknown" else stage
    options = _HOUSE_TOPICS.get(h)
    if not options:
        return (
            "personal priorities and steady execution",
            "व्यक्तिगत प्राथमिकताएँ और सुव्यवस्थित कार्यप्रणाली",
        )
    return options.get(eff_stage, options["default"])


def _owned_houses(planet: str, asc_sign: int) -> list[int]:
    return [
        ((s_idx - (asc_sign - 1)) % 12) + 1
        for s_idx, lord in enumerate(_SIGN_LORD)
        if lord == planet
    ]


def _planet_state_en(pid: str, pdata: dict[str, Any] | None) -> str:
    if not pdata:
        return ""
    tags: list[str] = []
    house = int(pdata.get("house_whole", 0))
    dig = str(pdata.get("dignity") or "").upper()
    if house:
        tags.append(f"H{house}")
    if dig == "EXALTED":
        tags.append("exalted / uccha")
    elif dig == "DEBILITATED":
        tags.append("debilitated / neecha")
    elif dig == "OWN":
        tags.append("own sign / svakshetra")
    elif dig == "MOOLATRIKONA":
        tags.append("moolatrikona")
    if pdata.get("retrograde") and pid not in ("RA", "KE"):
        tags.append("retrograde / vakri")
    if pdata.get("combust"):
        tags.append("combust / asta")
    _ = PLANETARY_VOCAB["PL_EXALTED"]
    return f" ({', '.join(tags)})" if tags else ""


def _planet_state_hi(pid: str, pdata: dict[str, Any] | None) -> str:
    if not pdata:
        return ""
    tags: list[str] = []
    house = int(pdata.get("house_whole", 0))
    dig = str(pdata.get("dignity") or "").upper()
    if house:
        tags.append(f"भाव {house}")
    if dig == "EXALTED":
        tags.append("उच्च")
    elif dig == "DEBILITATED":
        tags.append("नीच")
    elif dig == "OWN":
        tags.append("स्वराशि")
    elif dig == "MOOLATRIKONA":
        tags.append("मूलत्रिकोण")
    if pdata.get("retrograde") and pid not in ("RA", "KE"):
        tags.append("वक्री")
    if pdata.get("combust"):
        tags.append("अस्त")
    return f" ({', '.join(tags)})" if tags else ""


def _axis_summary(h_md: int, h_ad: int, seed: int) -> tuple[int, str, str, str]:
    if not h_md or not h_ad:
        en, hi = _AXIS_VARIANTS["UNKNOWN"][0]
        return 0, "UNKNOWN", en, hi
    diff = ((h_ad - h_md) % 12) + 1
    cat = (
        "1/1"
        if diff == 1
        else "5/9"
        if diff in (5, 9)
        else "3/11"
        if diff in (3, 11)
        else "4/10"
        if diff in (4, 10)
        else "7/7"
        if diff == 7
        else "6/8"
        if diff in (6, 8)
        else "2/12"
    )
    variants = _AXIS_VARIANTS[cat]
    en, hi = variants[seed % len(variants)]
    return diff, cat, en, hi


def _health_line_from_domain(health_ev: dict[str, Any] | None) -> tuple[str, str]:
    if not health_ev:
        return "", ""
    pol = str(health_ev.get("timing_polarity") or "").upper()
    sup = float(health_ev.get("support_evidence", 0.0))
    cau = float(health_ev.get("caution_evidence", 0.0))
    affs = health_ev.get("afflictions") or []
    if pol == "CAUTIOUS" or cau > sup + 0.15:
        return (
            f"Health-domain timing (cautious, {cau:.2f} vs {sup:.2f}): constitutional indicators call for disciplined rest, regular routine, and avoidance of avoidable strain. This is a Jyotish tendency, not a medical diagnosis.",
            f"स्वास्थ्य-भाव समय संकेत (सावधानी, {cau:.2f} बनाम {sup:.2f}): नियमित विश्राम, संतुलित दिनचर्या और अनावश्यक शारीरिक दबाव से बचाव अपेक्षित है। यह ज्योतिषीय संकेत है, चिकित्सकीय आकलन नहीं।",
        )
    if pol == "SUPPORTIVE" and not affs:
        return (
            f"Health-domain timing (supportive, {sup:.2f} vs {cau:.2f}): available indicators favour steady vitality when paired with consistent daily habits.",
            f"स्वास्थ्य-भाव समय संकेत (सहयोगी, {sup:.2f} बनाम {cau:.2f}): उपलब्ध संकेत नियमित दिनचर्या के साथ संतोषजनक जीवनशक्ति का समर्थन करते हैं।",
        )
    return (
        "Health-domain timing (mixed): available indicators show balanced support and caution; maintain measured workload and consult qualified medical professionals for any clinical concern.",
        "स्वास्थ्य-भाव समय संकेत (मिला-जुला): सहयोग और सावधानी दोनों उपस्थित हैं; कार्यभार संतुलित रखें और स्वास्थ्य समस्या में योग्य चिकित्सक से परामर्श लें।",
    )


def _tone_assessment(
    md_data: dict[str, Any] | None,
    ad_data: dict[str, Any] | None,
    ju_bav: int | None,
    sa_bav: int | None,
    axis_cat: str,
    seed: int,
) -> tuple[str, str]:
    md_dig = str((md_data or {}).get("dignity") or "").upper()
    ad_dig = str((ad_data or {}).get("dignity") or "").upper()
    md_strong = md_dig in ("EXALTED", "OWN", "MOOLATRIKONA")
    ad_strong = ad_dig in ("EXALTED", "OWN", "MOOLATRIKONA")
    md_deb = md_dig == "DEBILITATED"
    ad_deb = ad_dig == "DEBILITATED"
    combust = bool((md_data or {}).get("combust") or (ad_data or {}).get("combust"))

    supportive = (
        int(md_strong)
        + int(ad_strong)
        + int(ju_bav is not None and ju_bav >= 5)
        + int(sa_bav is not None and sa_bav >= 4)
        + int(axis_cat in ("1/1", "3/11", "5/9"))
    )
    caution = (
        int(md_deb)
        + int(ad_deb)
        + int(combust)
        + int(axis_cat in ("6/8", "7/7", "2/12"))
        + int(sa_bav is not None and sa_bav <= 2)
    )
    if supportive >= 2 and caution == 0:
        opts = (
            (
                "Period assessment: comparatively supportive alignment; well-prepared initiatives find constructive traction.",
                "अवधि का आकलन: तुलनात्मक रूप से सहयोगी समय; पूर्व-नियोजित प्रयासों को अनुकूल गति मिल सकती है।",
            ),
            (
                "Period assessment: favourable planetary strength and house alignment support steady advancement on core priorities.",
                "अवधि का आकलन: अनुकूल ग्रह-बल और भाव-संबंध मुख्य लक्ष्यों पर क्रमिक प्रगति का समर्थन करते हैं।",
            ),
        )
    elif caution >= 2:
        opts = (
            (
                "Period assessment: measured effort with caution; disciplined sequencing and careful review of obligations are advisable.",
                "अवधि का आकलन: संयमित प्रयास और सावधानी अपेक्षित; दायित्वों का क्रमबद्ध निर्वहन और सुविचारित निर्णय उचित रहेंगे।",
            ),
            (
                "Period assessment: mixed-to-cautious indications suggest moderating risk and verifying commitments before execution.",
                "अवधि का आकलन: सचेत संकेत जोखिम को सीमित रखने और महत्वपूर्ण प्रतिबद्धताओं की पुनः समीक्षा करने की सलाह देते हैं।",
            ),
        )
    else:
        opts = (
            (
                "Period assessment: balanced, workable indications where outcomes depend on preparation and consistent execution.",
                "अवधि का आकलन: संतुलित और व्यावहारिक अवधि, जहाँ परिणाम तैयारी और नियमित कार्यप्रणाली पर निर्भर करेंगे।",
            ),
            (
                "Period assessment: moderate activation across active houses favours steady consolidation rather than abrupt shifts.",
                "अवधि का आकलन: सक्रिय भावों का मध्यम प्रभाव आकस्मिक बदलाव के बजाय क्रमिक सुदृढ़ीकरण के पक्ष में है।",
            ),
        )
    return opts[seed % len(opts)]


def build_yearly_narrative(
    entry: dict[str, Any],
    *,
    current_year: int,
    prev_entry: dict[str, Any] | None = None,
    asc_sign: int = 1,
    planet_map: dict[str, dict[str, Any]] | None = None,
    evidence_summary: dict[str, Any] | None = None,
    birth_year: int | None = None,
    birth_date: date | None = None,
    health_domain_evidence: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Compose an evidence-grounded, age-aware bilingual yearly reading."""
    yr = int(entry["year"])
    age_at_year = _age_on_july1(yr, birth_date, birth_year)
    stage = _life_stage(age_at_year)

    md = str(entry["md"])
    ad = str(entry["ad"])
    pd = str(entry["pd"])
    ju_sign = int(entry["ju_sign"])
    sa_sign = int(entry["sa_sign"])
    ju_h = ((ju_sign - asc_sign) % 12) + 1
    sa_h = ((sa_sign - asc_sign) % 12) + 1

    ju_bav: int | None = int(entry["ju_bav"]) if entry.get("ju_bav") is not None else None
    sa_bav: int | None = int(entry["sa_bav"]) if entry.get("sa_bav") is not None else None
    raw_sav_ju = entry.get("ju_sav", entry.get("sav_ju"))
    raw_sav_sa = entry.get("sa_sav", entry.get("sav_sa"))
    sav_ju: int | None = int(raw_sav_ju) if raw_sav_ju is not None else None
    sav_sa: int | None = int(raw_sav_sa) if raw_sav_sa is not None else None

    ju_hits = {(ju_h + off - 1) % 12 + 1 for off in (1, 5, 7, 9)}
    sa_hits = {(sa_h + off - 1) % 12 + 1 for off in (1, 3, 7, 10)}
    dt_houses = sorted(ju_hits & sa_hits)
    dt_ranked = sorted(
        dt_houses,
        key=lambda h: (0 if h in (1, 4, 5, 7, 9, 10, 11) else 1, h),
    )
    top_dt = dt_ranked[:2]

    pmap = planet_map or {}
    md_data = pmap.get(md)
    ad_data = pmap.get(ad)
    md_h = int(md_data.get("house_whole", 0)) if md_data else 0
    ad_h = int(ad_data.get("house_whole", 0)) if ad_data else 0
    md_own = _owned_houses(md, asc_sign)
    ad_own = _owned_houses(ad, asc_sign)
    md_st_en = _planet_state_en(md, md_data)
    ad_st_en = _planet_state_en(ad, ad_data)
    md_st_hi = _planet_state_hi(md, md_data)
    ad_st_hi = _planet_state_hi(ad, ad_data)

    seed = yr + asc_sign
    axis_num, axis_cat, axis_en, axis_hi = _axis_summary(md_h, ad_h, seed)
    tone_en, tone_hi = _tone_assessment(md_data, ad_data, ju_bav, sa_bav, axis_cat, seed)

    phase = "PAST" if yr < current_year else ("PRESENT" if yr == current_year else "FUTURE")

    active_houses: list[int] = []
    for h in (*top_dt, *md_own, *ad_own, md_h, ad_h):
        if h and h not in active_houses:
            active_houses.append(h)

    seen_topics: set[str] = set()
    life_en_pts: list[str] = []
    life_hi_pts: list[str] = []
    for h in active_houses:
        t_en, t_hi = _house_topic(h, stage)
        if t_en in seen_topics:
            continue
        seen_topics.add(t_en)
        life_en_pts.append(t_en)
        life_hi_pts.append(t_hi)
        if len(life_en_pts) == 3:
            break

    health_en, health_hi = _health_line_from_domain(health_domain_evidence)

    shift_en: list[str] = []
    shift_hi: list[str] = []
    if prev_entry is not None:
        if prev_entry.get("md") != md:
            shift_en.append(f"a new {_P_EN[md]} Mahadasha commences")
            shift_hi.append(f"{_P_HI[md]} की नई महादशा आरम्भ होती है")
        elif prev_entry.get("ad") != ad:
            shift_en.append(f"the Antardasha transitions to {_P_EN[ad]}")
            shift_hi.append(f"अंतर्दशा {_P_HI[ad]} में परिवर्तित होती है")
        if int(prev_entry.get("ju_sign", ju_sign)) != ju_sign:
            shift_en.append(f"Jupiter transits into {_SIGN_EN[ju_sign - 1]}")
            shift_hi.append(f"गुरु {_SIGN_HI[ju_sign - 1]} राशि में प्रवेश करते हैं")
        if int(prev_entry.get("sa_sign", sa_sign)) != sa_sign:
            shift_en.append(f"Saturn transits into {_SIGN_EN[sa_sign - 1]}")
            shift_hi.append(f"शनि {_SIGN_HI[sa_sign - 1]} राशि में प्रवेश करते हैं")

    # Separate practical guidance from optional traditional upayas
    practical_en_list = [_PRACTICAL_GUIDANCE[md][0]]
    practical_hi_list = [_PRACTICAL_GUIDANCE[md][1]]
    if life_en_pts:
        practical_en_list.append(
            f"Focus structured planning on {life_en_pts[0]}; review milestones periodically."
        )
        practical_hi_list.append(
            f"{life_hi_pts[0]} के विषय में सुव्यवस्थित योजना बनाएँ और समय-समय पर प्रगति की समीक्षा करें।"
        )

    md_deb = bool(md_data and str(md_data.get("dignity") or "").upper() == "DEBILITATED")
    md_cautious = (
        md_deb or axis_cat in ("6/8", "7/7", "2/12") or (sa_bav is not None and sa_bav <= 2)
    )
    upaya_en: list[str] = []
    upaya_hi: list[str] = []
    if md_cautious:
        upaya_en.append(_TRADITIONAL_UPAYA[md][0])
        upaya_hi.append(_TRADITIONAL_UPAYA[md][1])
    if sa_bav is not None and sa_bav <= 2 and md != "SA":
        upaya_en.append(_TRADITIONAL_UPAYA["SA"][0])
        upaya_hi.append(_TRADITIONAL_UPAYA["SA"][1])
    if not upaya_en:
        upaya_en.append(_TRADITIONAL_UPAYA[pd][0])
        upaya_hi.append(_TRADITIONAL_UPAYA[pd][1])

    ju_av_en = (
        f" (BAV {ju_bav}, SAV {sav_ju})" if (ju_bav is not None and sav_ju is not None) else ""
    )
    sa_av_en = (
        f" (BAV {sa_bav}, SAV {sav_sa})" if (sa_bav is not None and sav_sa is not None) else ""
    )
    ju_av_hi = (
        f" (भिन्नाष्टक {ju_bav}, सर्वाष्टक {sav_ju})"
        if (ju_bav is not None and sav_ju is not None)
        else ""
    )
    sa_av_hi = (
        f" (भिन्नाष्टक {sa_bav}, सर्वाष्टक {sav_sa})"
        if (sa_bav is not None and sav_sa is not None)
        else ""
    )

    basis_en = (
        f"Astrological basis: {_SIGN_EN[asc_sign - 1]} Lagna · {_P_EN[md]} MD{md_st_en} / "
        f"{_P_EN[ad]} AD{ad_st_en} / {_P_EN[pd]} PD · Jupiter H{ju_h}{ju_av_en} & Saturn H{sa_h}{sa_av_en}"
        + (f" · Double Transit H{'/H'.join(str(x) for x in top_dt)}" if top_dt else "")
        + "."
    )
    basis_hi = (
        f"ज्योतिष आधार: {_SIGN_HI[asc_sign - 1]} लग्न · {_P_HI[md]} महादशा{md_st_hi} / "
        f"{_P_HI[ad]} अंतर्दशा{ad_st_hi} / {_P_HI[pd]} प्रत्यंतर · गुरु भाव {ju_h}{ju_av_hi} व शनि भाव {sa_h}{sa_av_hi}"
        + (f" · भाव {'/'.join(str(x) for x in top_dt)} पर दोहरा गोचर" if top_dt else "")
        + "।"
    )

    en_paras = [tone_en]
    hi_paras = [tone_hi]
    if shift_en:
        en_paras.append(f"Notable transition: {'; '.join(shift_en)}. {axis_en}")
        hi_paras.append(f"मुख्य परिवर्तन: {' तथा '.join(shift_hi)}। {axis_hi}")
    else:
        en_paras.append(axis_en)
        hi_paras.append(axis_hi)

    if life_en_pts:
        en_paras.append(f"Primary themes activated: {'; '.join(life_en_pts)}.")
        hi_paras.append(f"सक्रिय मुख्य जीवन विषय: {'; '.join(life_hi_pts)}।")
    if health_en:
        en_paras.append(health_en)
        hi_paras.append(health_hi)
    en_paras.append(basis_en)
    hi_paras.append(basis_hi)

    en_text = "\n\n".join(p for p in en_paras if p).strip()
    hi_text = "\n\n".join(p for p in hi_paras if p).strip()

    if evidence_summary:
        sup_list = [str(x) for x in evidence_summary.get("supporting_domains", ())]
        cau_list = [str(x) for x in evidence_summary.get("caution_domains", ())]
        if sup_list or cau_list:
            ev_en_parts: list[str] = []
            ev_hi_parts: list[str] = []
            if sup_list:
                ev_en_parts.append(f"strongest timing support in {', '.join(sup_list)}")
                ev_hi_parts.append(f"सबसे प्रबल समय समर्थन: {', '.join(sup_list)}")
            if cau_list:
                ev_en_parts.append(f"additional caution advised for {', '.join(cau_list)}")
                ev_hi_parts.append(f"अतिरिक्त सावधानी अपेक्षित: {', '.join(cau_list)}")
            en_text = f"{en_text}\n\nEvidence balance: {'; '.join(ev_en_parts)}."
            hi_text = f"{hi_text}\n\nसाक्ष्य संतुलन: {'; '.join(ev_hi_parts)}।"

    result: dict[str, Any] = {
        "phase": phase,
        "life_stage": stage,
        "age_at_year": age_at_year,
        "vocab_version": VOCAB_VERSION,
        "double_transit_houses": top_dt,
        "md_ad_axis": axis_num,
        "md_ad_axis_category": axis_cat,
        "snapshot_type": "MIDPOINT_JULY_1",
        "narrative": {"en": en_text, "hi": hi_text},
        "solutions": {"en": practical_en_list + upaya_en, "hi": practical_hi_list + upaya_hi},
        "practical_guidance": {"en": practical_en_list, "hi": practical_hi_list},
        "traditional_upaya": {"en": upaya_en, "hi": upaya_hi, "optional": True},
        "interpretation_disclaimer": {
            "en": "Interpretations are deterministic summaries of computed Jyotish indicators, not guarantees or medical, legal, or financial advice.",
            "hi": "ये व्याख्याएँ उपलब्ध ज्योतिषीय संकेतों का नियम-आधारित सार हैं; इन्हें निश्चित परिणाम या चिकित्सकीय, कानूनी अथवा वित्तीय सलाह न मानें।",
        },
        "word_count_en": len(en_text.split()),
        "word_count_hi": len(hi_text.split()),
    }
    if evidence_summary:
        result["evidence_trace"] = evidence_summary
    return result


def enrich_yearly_outlook_with_narratives(
    yearly_outlook: list[dict[str, Any]],
    *,
    current_year: int,
    asc_sign: int = 1,
    planets: list[dict[str, Any]] | None = None,
    current_year_evidence: dict[str, Any] | None = None,
    birth_year: int | None = None,
    birth_date: date | None = None,
    health_domain_evidence: dict[str, Any] | None = None,
) -> list[dict[str, Any]]:
    """Attach evidence-grounded, age-aware EN/HI readings & separated guidance/upayas."""
    pmap = {str(p["id"]): p for p in (planets or []) if isinstance(p, dict) and "id" in p}
    enriched: list[dict[str, Any]] = []
    prev: dict[str, Any] | None = None
    for entry in yearly_outlook:
        copy = dict(entry)
        is_cur = int(entry.get("year", 0)) == current_year
        yr_ev = current_year_evidence if (is_cur and current_year_evidence) else None
        yr_health = health_domain_evidence if (is_cur and health_domain_evidence) else None
        copy.update(
            build_yearly_narrative(
                entry,
                current_year=current_year,
                prev_entry=prev,
                asc_sign=asc_sign,
                planet_map=pmap,
                evidence_summary=yr_ev,
                birth_year=birth_year,
                birth_date=birth_date,
                health_domain_evidence=yr_health,
            )
        )
        enriched.append(copy)
        prev = entry
    return enriched
