"""V42.2 Expanded classical Hindi Jyotish prediction vocabulary glossary."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class GlossaryTerm:
    sanskrit: str
    hindi: str
    english: str
    plain_hindi: str
    domain: str
    severity: str
    guidance: str


HINDI_PREDICTION_GLOSSARY: tuple[GlossaryTerm, ...] = (
    GlossaryTerm("पदवृद्धिः", "पदवृद्धि", "Elevation in position / promotion", "कार्यस्थल पर पद या जिम्मेदारी बढ़ने के संकेत", "career", "SUPPORT", "योग्यता और अवसर के संदर्भ में प्रस्तुत करें।"),
    GlossaryTerm("पदप्रतिष्ठा", "पदप्रतिष्ठा", "Institutional standing and respect", "पद से जुड़ा मान और विश्वसनीयता", "status", "SUPPORT", "सशर्त भाषा में लिखें।"),
    GlossaryTerm("शासनाधिकारः", "शासनाधिकार", "Administrative authority", "प्रशासनिक या नेतृत्वकारी दायित्व के योग", "career", "SUPPORT", "सरकारी/प्रबंधन संदर्भ के अनुसार संयम से लिखें।"),
    GlossaryTerm("आर्थिक उन्नतिः", "आर्थिक उन्नति", "Financial progress", "आय और आर्थिक स्थिति में क्रमशः सुधार के संकेत", "finance", "SUPPORT", "निश्चित लाभ का दावा न करें।"),
    GlossaryTerm("धनसंचयः", "धनसंचय", "Wealth accumulation", "बचत और स्थायी संसाधन बढ़ाने के अवसर", "finance", "SUPPORT", "खर्च संतुलन से जोड़ें।"),
    GlossaryTerm("धनागमनम्", "धनागमन", "Inflow of income", "धन प्राप्ति या नए आय-स्रोत के संकेत", "finance", "SUPPORT", "सशर्त रूप में व्यक्त करें।"),
    GlossaryTerm("व्यवसायवृद्धिः", "व्यवसाय वृद्धि", "Expansion of business / trade", "व्यापार या स्वकार्य में विस्तार के अवसर", "career", "SUPPORT", "जोखिम प्रबंधन साथ रखें।"),
    GlossaryTerm("कार्यसिद्धिः", "कार्यसिद्धि", "Accomplishment of undertakings", "प्रयास किए गए कार्यों में सफलता के संकेत", "career", "SUPPORT", "निरंतर प्रयास पर बल दें।"),
    GlossaryTerm("यशप्राप्तिः", "यशप्राप्ति", "Attainment of recognition / reputation", "सकारात्मक कार्यों के कारण प्रशंसा और पहचान", "status", "SUPPORT", "संतुलित भाषा रखें।"),
    GlossaryTerm("भाग्योदयः", "भाग्योदय", "Rise of fortune", "अनुकूल समय और नए अवसरों की शुरुआत", "spirituality", "SUPPORT", "भाग्य के साथ कर्म को जोड़ें।"),
    GlossaryTerm("पराक्रमवृद्धिः", "पराक्रम वृद्धि", "Increase in initiative and courage", "नए निर्णय और साहसिक प्रयास की क्षमता बढ़ना", "siblings", "SUPPORT", "संयमित साहस की सलाह दें।"),
    GlossaryTerm("भूमिलाभः", "भूमि लाभ", "Gain related to land / property", "संपत्ति या भूमि से जुड़े अनुकूल संकेत", "property", "SUPPORT", "कानूनी जाँच की व्यावहारिक सलाह दें।"),
    GlossaryTerm("वाहनसुखम्", "वाहन सुख", "Comfort / acquisition of vehicle", "वाहन या यात्रा-सुविधा से जुड़ा सुख", "property", "SUPPORT", "सशर्त रूप में लिखें।"),
    GlossaryTerm("गृहसुखम्", "गृह सुख", "Domestic comfort and peace", "घर-परिवार में शांति और सुविधा का अनुभव", "family", "SUPPORT", "पारिवारिक संवाद से जोड़ें।"),
    GlossaryTerm("विद्याप्राप्तिः", "विद्या प्राप्ति", "Acquisition of learning / education", "अध्ययन, प्रशिक्षण या कौशल विकास में प्रगति", "education", "SUPPORT", "ध्यान और नियमितता पर बल दें।"),
    GlossaryTerm("मानसम्मानम्", "मानसम्मान", "Honour and social esteem", "समाज या कार्यक्षेत्र में आदर मिलना", "status", "SUPPORT", "विनम्रता और मर्यादा का संदर्भ दें।"),
    GlossaryTerm("बन्धुवियोगः", "बन्धु वियोग", "Distance or strain with kin", "परिजनों या सहयोगियों से दूरी या संवाद की कमी", "family", "CAUTION", "अनिष्ट की निश्चित भविष्यवाणी न करें; संवाद बनाए रखने की सलाह दें।"),
    GlossaryTerm("व्ययवृद्धिः", "व्यय वृद्धि", "Rise in expenses", "खर्चों में बढ़ोतरी के संकेत", "finance", "CAUTION", "बजट और बचत की व्यावहारिक सलाह दें।"),
    GlossaryTerm("कार्यविघ्नः", "कार्यविघ्न", "Obstruction in undertakings", "काम में देरी या अतिरिक्त बाधाओं की संभावना", "career", "CAUTION", "धैर्य और वैकल्पिक योजना सुझाएँ।"),
    GlossaryTerm("ऋणभारः", "ऋणभार", "Debt / liability pressure", "कर्ज या वित्तीय देनदारी का दबाव बढ़ने के संकेत", "finance", "CAUTION", "सतर्क वित्तीय नियोजन सुझाएँ।"),
    GlossaryTerm("स्थानपरिवर्तनम्", "स्थान परिवर्तन", "Change of place / relocation", "निवास या कार्यस्थल बदलने की संभावना", "travel", "MIXED", "परिस्थिति के अनुसार शुभ या चुनौतीपूर्ण दोनों हो सकता है।"),
    GlossaryTerm("शत्रुबाधा", "शत्रु बाधा", "Opposition / competitive friction", "प्रतिद्वंद्विता या विरोध की स्थिति", "legal", "CAUTION", "कानूनी और संयमित मार्ग की सलाह दें।"),
    GlossaryTerm("पारिवारिक मतभेदः", "पारिवारिक मतभेद", "Differences within family", "घर में विचार-विमर्श या विचारों का अंतर", "family", "CAUTION", "शांतिपूर्ण संवाद की व्यावहारिक सलाह दें।"),
)
