"""V26A: Professional Hindi & English Jyotish Phaladesh Dictionary.

Provides:
- Canonical Hindi Jyotish vocabulary across all required semantic families.
- Contextual plain-Hindi vs professional-Jyotish equivalents.
- Zero-leak enum humanization so internal technical tokens (SUPPORTIVE_EVIDENCE,
  QUARTER, UNAVAILABLE, MD_AD, V8_CLAUSE, etc.) never appear in customer prose.
"""

from __future__ import annotations

from dataclasses import dataclass

DICT_VERSION = "V26A.1"


@dataclass(frozen=True)
class VocabEntry:
    vocab_id: str
    hi_term: str
    hi_plain: str
    hi_professional: str
    en_term: str
    polarity: str  # POSITIVE | ADVERSE | MIXED | NEUTRAL
    domain: str
    example_hi: str


# Required V26A.2 Hindi Jyotish vocabulary families
JYOTISH_VOCAB: tuple[VocabEntry, ...] = (
    VocabEntry("VOC-01", "पदोन्नति", "नौकरी में तरक्की", "कार्यक्षेत्र में पदोन्नति के योग", "Promotion", "POSITIVE", "career", "मेहनत के बल पर नौकरी में तरक्की और नया पद मिलने के योग हैं।"),
    VocabEntry("VOC-02", "पद-प्रतिष्ठा", "कामकाज में सम्मान", "पद-प्रतिष्ठा एवं उत्तरदायित्व में वृद्धि", "Professional standing", "POSITIVE", "public_status", "समाज और कार्यक्षेत्र में आपकी प्रतिष्ठा व जिम्मेदारी बढ़ेगी।"),
    VocabEntry("VOC-03", "मान-सम्मान", "इज्ज़त और पहचान", "मान-सम्मान की प्राप्ति", "Social honour", "POSITIVE", "public_status", "आपके काम की सराहना होगी और सम्मान बढ़ेगा।"),
    VocabEntry("VOC-04", "यश-कीर्ति", "अच्छी प्रसिद्धि", "यश-कीर्ति का विस्तार", "Fame and goodwill", "POSITIVE", "public_status", "अच्छे कार्यों से दूर-दूर तक आपकी साख मजबूत होगी।"),
    VocabEntry("VOC-05", "अधिकार प्राप्ति", "नए अधिकार और जिम्मेदारी", "अधिकार प्राप्ति एवं नेतृत्व अवसर", "Authority gain", "POSITIVE", "career", "टीम या विभाग से जुड़े नए अधिकार प्राप्त हो सकते हैं।"),
    VocabEntry("VOC-06", "राज्य से लाभ", "सरकारी या उच्च पद से लाभ", "राजकीय अनुकूलता एवं राज्य से लाभ", "Government favour", "POSITIVE", "public_status", "प्रशासनिक या सरकारी कार्यों में अड़चनें दूर होकर लाभ मिलेगा।"),
    VocabEntry("VOC-07", "राजकीय सम्मान", "सरकारी या बड़े संस्थान से सम्मान", "राजकीय सम्मान एवं प्रतिष्ठा", "State recognition", "POSITIVE", "public_status", "किसी वरिष्ठ अधिकारी या संस्था से सम्मान प्राप्त हो सकता है।"),
    VocabEntry("VOC-08", "शासनाधिकार", "प्रशासनिक दायित्व", "शासनाधिकार एवं नीतिगत नेतृत्व", "Administrative authority", "POSITIVE", "career", "प्रबंधन और निर्णय लेने में आपकी भूमिका प्रमुख रहेगी।"),
    VocabEntry("VOC-09", "उच्च पद की प्राप्ति", "बड़ा पद मिलना", "उच्च पद की प्राप्ति का प्रबल योग", "High office attainment", "POSITIVE", "career", "दीर्घकालीन प्रयासों से उच्च पद पर नियुक्ति संभव है।"),
    VocabEntry("VOC-10", "आशातीत उन्नति", "उम्मीद से बढ़कर प्रगति", "आशातीत उन्नति के संकेत", "Exceptional progress", "POSITIVE", "career", "कुछ क्षेत्रों में अपेक्षा से अधिक तेज़ प्रगति देखने को मिलेगी।"),
    VocabEntry("VOC-11", "कार्यसिद्धि", "सोचे हुए काम बनना", "प्रमुख प्रयासों में कार्यसिद्धि", "Accomplishment of tasks", "POSITIVE", "career", "लंबित कार्य सही योजना और धैर्य से पूरे होंगे।"),
    VocabEntry("VOC-12", "अभीष्ट कार्य की सिद्धि", "मनचाहा काम पूरा होना", "अभीष्ट कार्य की सिद्धि", "Fulfillment of desired aim", "POSITIVE", "career", "मुख्य लक्ष्य की प्राप्ति से संतोष मिलेगा।"),
    VocabEntry("VOC-13", "भाग्योदय", "किस्मत का साथ", "नवमेश-प्रभाव से भाग्योदय", "Rise of fortune", "POSITIVE", "public_status", "सही समय पर मिलने वाले अवसरों से प्रगति की गति बढ़ेगी।"),
    VocabEntry("VOC-14", "धनागम", "पैसे की आवक", "सुचारु धनागम के योग", "Inflow of wealth", "POSITIVE", "finance", "नियमित आय और परिश्रम से धन की आवक बनी रहेगी।"),
    VocabEntry("VOC-15", "धनवृद्धि", "आमदनी बढ़ना", "आय एवं धनवृद्धि के संकेत", "Growth of wealth", "POSITIVE", "finance", "कामकाज के विस्तार से आय में बढ़ोतरी के संकेत हैं।"),
    VocabEntry("VOC-16", "धन संचय", "पैसे की बचत", "धन संचय एवं कोष सुदृढ़ीकरण", "Savings accumulation", "POSITIVE", "finance", "खर्चों पर संयम रखने से बचत मजबूत होगी।"),
    VocabEntry("VOC-17", "आय के नवीन स्रोत", "कमाई के नए रास्ते", "आय के नवीन स्रोत खुलने के योग", "New income sources", "POSITIVE", "finance", "नए काम या परामर्श से अतिरिक्त आय जुड़ सकती है।"),
    VocabEntry("VOC-18", "आकस्मिक धन लाभ", "अचानक आर्थिक लाभ", "आकस्मिक धन लाभ के संकेत", "Unexpected financial gain", "POSITIVE", "finance", "रुका हुआ धन या अप्रत्याशित लाभ मिल सकता है।"),
    VocabEntry("VOC-19", "व्यापार में विस्तार", "कारोबार बढ़ना", "व्यापार में विस्तार एवं नवीन अनुबंध", "Business expansion", "POSITIVE", "business", "नए ग्राहकों और साझेदारों से कारोबार आगे बढ़ेगा।"),
    VocabEntry("VOC-20", "व्यावसायिक उन्नति", "काम-धंधे में तरक्की", "व्यावसायिक उन्नति के शुभ योग", "Commercial growth", "POSITIVE", "business", "व्यापार की साख और लाभ दोनों में सुधार होगा।"),
    VocabEntry("VOC-21", "व्यवसाय में लाभ", "कारोबार से मुनाफा", "व्यवसाय में लाभ की स्थिति", "Business profit", "POSITIVE", "business", "सही निर्णय से व्यापार में मुनाफा बेहतर रहेगा।"),
    VocabEntry("VOC-22", "ऋण मुक्ति", "कर्ज़ से राहत", "ऋण मुक्ति एवं आर्थिक बोझ में कमी", "Debt relief", "POSITIVE", "finance", "योजनाबद्ध भुगतान से पुराने कर्ज़ का दबाव घटेगा।"),
    VocabEntry("VOC-23", "भूमि लाभ", "ज़मीन-जायदाद से लाभ", "भूमि लाभ एवं अचल संपत्ति योग", "Land gain", "POSITIVE", "property", "जमीन या भूखंड से जुड़े मामले अनुकूल दिशा में बढ़ेंगे।"),
    VocabEntry("VOC-24", "भवन सुख", "घर-मकान का सुख", "भवन सुख एवं गृह-निर्माण योग", "Residential comfort", "POSITIVE", "property", "नए आवास, मरम्मत या गृह-सुविधा में सुधार संभव है।"),
    VocabEntry("VOC-25", "वाहन सुख", "गाड़ी/वाहन का लाभ", "वाहन सुख की प्राप्ति", "Vehicle comfort", "POSITIVE", "property", "नए वाहन की खरीद या यातायात सुविधा में बढ़ोतरी के योग हैं।"),
    VocabEntry("VOC-26", "पारिवारिक सौहार्द", "घर में मेलजोल", "पारिवारिक सौहार्द एवं कुटुम्ब सुख", "Family harmony", "POSITIVE", "family", "परिवार के सदस्यों के बीच आपसी समझ और सहयोग बढ़ेगा।"),
    VocabEntry("VOC-27", "दाम्पत्य सुख", "पति-पत्नी में तालमेल", "दाम्पत्य सुख एवं सहजीवन में मधुरता", "Marital harmony", "POSITIVE", "marriage", "जीवनसाथी के साथ संवाद और विश्वास मजबूत होगा।"),
    VocabEntry("VOC-28", "सन्तान सुख", "बच्चों से जुड़ी खुशी", "सन्तान सुख एवं प्रगति", "Happiness through children", "POSITIVE", "children", "संतान की पढ़ाई या प्रगति से मन प्रसन्न रहेगा।"),
    VocabEntry("VOC-29", "बन्धु सहयोग", "भाई-बहनों व मित्रों की मदद", "बन्धु सहयोग एवं पराक्रम लाभ", "Support of siblings/peers", "POSITIVE", "relationships", "भाई-बहनों या करीबी मित्रों से समय पर मदद मिलेगी।"),
    VocabEntry("VOC-30", "शत्रु पर विजय", "विरोधियों पर बढ़त", "शत्रु पर विजय एवं प्रतिस्पर्धा में सफलता", "Victory over rivals", "POSITIVE", "legal_disputes", "प्रतियोगिता या विवाद में आपका पक्ष मजबूत रहेगा।"),
    VocabEntry("VOC-31", "विरोधियों पर प्रभाव", "विरोधी शांत रहना", "विरोधियों पर प्रभाव एवं नियंत्रण", "Control over opposition", "POSITIVE", "legal_disputes", "संयम और तथ्यों के बल पर विरोधियों का दबाव कम होगा।"),
    VocabEntry("VOC-32", "पराक्रम वृद्धि", "हिम्मत और मेहनत बढ़ना", "पराक्रम वृद्धि एवं साहसिक निर्णय", "Rise in initiative", "POSITIVE", "career", "कठिन काम को भी आत्मविश्वास के साथ हाथ में लेंगे।"),
    VocabEntry("VOC-33", "विद्या लाभ", "पढ़ाई और सीखने में लाभ", "विद्या लाभ एवं शैक्षणिक प्रगति", "Educational gain", "POSITIVE", "education", "पढ़ाई, शोध या नए कौशल सीखने में अच्छा परिणाम मिलेगा।"),
    VocabEntry("VOC-34", "विदेश गमन", "विदेश यात्रा या बाहरी संपर्क", "विदेश गमन एवं दूरस्थ संपर्क योग", "Foreign travel", "POSITIVE", "foreign_travel", "काम या अध्ययन के सिलसिले में लंबी दूरी या विदेश यात्रा संभव है।"),
    VocabEntry("VOC-35", "स्थान परिवर्तन", "जगह या शहर बदलना", "स्थान परिवर्तन एवं नवीन परिवेश", "Change of place", "MIXED", "property", "नौकरी या पारिवारिक कारणों से आवास या कार्यस्थल बदल सकता है।"),
    VocabEntry("VOC-36", "धार्मिक प्रवृत्ति", "पूजा-पाठ और अच्छे काम में मन", "धार्मिक प्रवृत्ति एवं सत्कर्म", "Religious inclination", "POSITIVE", "spiritual_growth", "मन धर्म, नीति और सकारात्मक विचारों की ओर झुकेगा।"),
    VocabEntry("VOC-37", "देव आराधना", "ईश्वर भक्ति और शांति", "देव आराधना एवं आध्यात्मिक साधना", "Devotional practice", "POSITIVE", "spiritual_growth", "नियमित ध्यान और उपासना से मानसिक स्थिरता मिलेगी।"),
    VocabEntry("VOC-38", "परोपकार", "दूसरों की मदद करना", "परोपकार एवं सेवा भाव", "Charitable service", "POSITIVE", "spiritual_growth", "जरूरतमंदों की सहायता करने से आत्मिक संतोष प्राप्त होगा।"),
    VocabEntry("VOC-39", "मानसिक शान्ति", "मन शांत रहना", "मानसिक शान्ति एवं स्थिरता", "Mental peace", "POSITIVE", "health", "चिंताओं के बीच भी विवेक और धैर्य से मन शांत रख पाएंगे।"),
    VocabEntry("VOC-40", "कार्य में विलम्ब", "काम में देरी होना", "कार्य में विलम्ब एवं श्रम की अधिकता", "Delay in tasks", "ADVERSE", "career", "बनते कामों में थोड़ी देरी या अतिरिक्त कागजी कार्यवाही हो सकती है।"),
    VocabEntry("VOC-41", "कार्य में बाधा", "काम में अड़चनें", "कार्य में बाधा एवं परिश्रम परीक्षा", "Obstacles in work", "ADVERSE", "career", "योजना पूरी करने के लिए वैकल्पिक रास्ता अपनाना पड़ सकता है।"),
    VocabEntry("VOC-42", "व्यर्थ व्यय", "फालतू या अचानक खर्च", "व्यर्थ व्यय एवं व्ययभाव सक्रियता", "Unnecessary expenditure", "ADVERSE", "finance", "अनावश्यक खर्च या किसी भूल से अतिरिक्त पैसा लग सकता है।"),
    VocabEntry("VOC-43", "धन क्षय", "बचत में कमी", "धन क्षय की आशंका — संयम आवश्यक", "Erosion of savings", "ADVERSE", "finance", "बिना सोचे निवेश या उधार देने से जमा धन घट सकता है।"),
    VocabEntry("VOC-44", "आर्थिक दबाव", "पैसे की तंगी या बोझ", "आर्थिक दबाव एवं देनदारी का भार", "Financial pressure", "ADVERSE", "finance", "आय की तुलना में दायित्व बढ़ने से बजट कसकर रखना होगा।"),
    VocabEntry("VOC-45", "पदावनति", "पद या जिम्मेदारी में कमी का जोखिम", "पदावनति अथवा अधिकार संकुचन की सावधानी", "Risk of demotion", "ADVERSE", "career", "कार्यस्थल पर अनुशासन व नियमों का पूरा पालन करें।"),
    VocabEntry("VOC-46", "अपयश", "गलतफ़हमी से बदनामी का भय", "अपयश एवं छवि-क्षति से बचाव आवश्यक", "Reputational strain", "ADVERSE", "public_status", "अफवाहों और तीखी प्रतिक्रियाओं से दूरी बनाए रखें।"),
    VocabEntry("VOC-47", "मानहानि", "सम्मान को ठेस लगने का जोखिम", "मानहानि अथवा प्रतिष्ठा पर दबाव", "Loss of face", "ADVERSE", "public_status", "सार्वजनिक संवाद और लिखित बातों में सतर्क रहें।"),
    VocabEntry("VOC-48", "स्थानान्तरण", "तबादला या बदलाव", "स्थानान्तरण एवं अनपेक्षित बदलाव", "Transfer", "MIXED", "career", "कार्यक्षेत्र या भूमिका में तबादला या बदलाव आ सकता है।"),
    VocabEntry("VOC-49", "पारिवारिक मतभेद", "घर में कहासुनी", "पारिवारिक मतभेद एवं संवाद-असंतुलन", "Family disagreements", "ADVERSE", "family", "छोटी बातों पर जिद करने से घर का माहौल भारी हो सकता है।"),
    VocabEntry("VOC-50", "स्वाभिमान को ठेस", "मन आहत होना", "स्वाभिमान को ठेस एवं संवेदनशीलता", "Hurt self-respect", "ADVERSE", "relationships", "आलोचना को व्यक्तिगत रूप से लेने के बजाय शांत रहें।"),
    VocabEntry("VOC-51", "अकारण चिन्ता", "बेवजह की टेंशन", "अकारण चिन्ता एवं मानसिक अस्थिरता", "Unfounded anxiety", "ADVERSE", "health", "अनिश्चित आशंकाओं से मन भटक सकता है; दिनचर्या नियमित रखें।"),
    VocabEntry("VOC-52", "भटकाव", "ध्यान भटकना", "भटकाव एवं निर्णय-अस्पष्टता", "Lack of focus", "ADVERSE", "education", "एक समय में कई काम पकड़ने से ऊर्जा बिखर सकती है।"),
    VocabEntry("VOC-53", "शुभाशुभ मिश्रित फल", "अच्छे और सावधानी वाले दोनों फल", "शुभाशुभ मिश्रित फल", "Mixed results", "MIXED", "general", "प्रगति के अवसरों के साथ जिम्मेदारियाँ और सावधानियाँ भी साथ चलेंगी।"),
)

# V26A.3 Strict Internal-Enum -> Human Language Mapping
INTERNAL_STATUS_HI: dict[str, str] = {
    "SUPPORTIVE_EVIDENCE": "शुभ फल के संकेत",
    "SUPPORTIVE_EVIDENCE_LOW_CAPACITY": "शुभ संकेत, किन्तु ग्रहबल की कमी से फल सीमित रह सकते हैं",
    "CAUTIONARY_EVIDENCE": "प्रतिकूल परिस्थितियों के संकेत",
    "CAUTIONARY_EVIDENCE_LOW_CAPACITY": "सावधानी के संकेत (ग्रहबल अल्प होने से प्रभाव धीमा रह सकता है)",
    "MIXED_EVIDENCE": "शुभाशुभ मिश्रित फल",
    "MIXED_EVIDENCE_LOW_CAPACITY": "शुभाशुभ मिश्रित फल (सीमित ग्रहबल के साथ)",
    "INSUFFICIENT_EVIDENCE": "इस विषय में अभी स्पष्ट संकेत उपलब्ध नहीं हैं",
    "INSUFFICIENT": "इस विषय में अभी स्पष्ट संकेत उपलब्ध नहीं हैं",
    "ACTIVE_PERIOD_EVIDENCE": "वर्तमान दशा में यह विषय विशेष रूप से सक्रिय है",
    "DOUBLE_TRANSIT_ACTIVE": "गुरु एवं शनि के संयुक्त गोचर का प्रभाव पड़ रहा है",
    "LOW_CAPACITY": "ग्रहबल की कमी से अपेक्षित फल सीमित रह सकते हैं",
    "TIMING_UNCONFIRMED": "योग विद्यमान है, किन्तु फल प्राप्ति का समय स्पष्ट नहीं है",
    "CONFLICT": "अनुकूल एवं प्रतिकूल दोनों प्रकार के योग बन रहे हैं",
    "FULL": "पूर्ण बल",
    "MODERATE": "मध्यम बल",
    "QUARTER": "सीमित ग्रहबल",
    "MINIMAL": "अल्प बल",
    "DORMANT": "अत्यंत अल्प बल",
    "UNAVAILABLE": "अनुपलब्ध",
}

GRAHA_NAMES_HI: dict[str, str] = {
    "SU": "सूर्य", "MO": "चन्द्र", "MA": "मंगल", "ME": "बुध",
    "JU": "गुरु", "VE": "शुक्र", "SA": "शनि", "RA": "राहु", "KE": "केतु",
}

GRAHA_NAMES_EN: dict[str, str] = {
    "SU": "Sun", "MO": "Moon", "MA": "Mars", "ME": "Mercury",
    "JU": "Jupiter", "VE": "Venus", "SA": "Saturn", "RA": "Rahu", "KE": "Ketu",
}

_FORBIDDEN_CUSTOMER_TOKENS: tuple[str, ...] = (
    "SUPPORTIVE_EVIDENCE",
    "CAUTIONARY_EVIDENCE",
    "MIXED_EVIDENCE",
    "INSUFFICIENT_EVIDENCE",
    "ACTIVE_PERIOD_EVIDENCE",
    "DOUBLE_TRANSIT_ACTIVE",
    "TIMING_UNCONFIRMED",
    "NATAL_POTENTIAL",
    "QUARTER",
    "MINIMAL",
    "DORMANT",
    "UNAVAILABLE",
    "MD_AD",
    "V8_CLAUSE",
)


def humanize_status_hi(code: str) -> str:
    return INTERNAL_STATUS_HI.get(str(code).upper(), "इस विषय में संतुलित दृष्टिकोण रखें")


def contains_forbidden_customer_token(text: str) -> list[str]:
    """Return any internal technical enum leaked into customer prose."""
    return [tok for tok in _FORBIDDEN_CUSTOMER_TOKENS if tok in text]
