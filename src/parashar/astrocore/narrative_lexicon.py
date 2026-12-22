"""Bilingual editorial lexicon for Jyotish narratives, not a numerical rule bank."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Final

Pair = tuple[str, str]
LEXICON_VERSION: Final = "professional-en-hi-v1"

PLANETS: dict[str, Pair] = {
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
SIGNS: tuple[Pair, ...] = (
    ("Aries", "मेष"), ("Taurus", "वृषभ"), ("Gemini", "मिथुन"),
    ("Cancer", "कर्क"), ("Leo", "सिंह"), ("Virgo", "कन्या"),
    ("Libra", "तुला"), ("Scorpio", "वृश्चिक"), ("Sagittarius", "धनु"),
    ("Capricorn", "मकर"), ("Aquarius", "कुंभ"), ("Pisces", "मीन"),
)
HOUSE_NAMES: tuple[Pair, ...] = (
    ("first", "प्रथम"), ("second", "द्वितीय"), ("third", "तृतीय"),
    ("fourth", "चतुर्थ"), ("fifth", "पंचम"), ("sixth", "षष्ठ"),
    ("seventh", "सप्तम"), ("eighth", "अष्टम"), ("ninth", "नवम"),
    ("tenth", "दशम"), ("eleventh", "एकादश"), ("twelfth", "द्वादश"),
)
DIGNITY: dict[str, Pair] = {
    "EXALTED": ("exaltation (Uchcha)", "उच्च राशि"),
    "DEBILITATED": ("debilitation (Neecha)", "नीच राशि"),
    "OWN": ("own sign (Swakshetra)", "स्वराशि"),
    "OWN_SIGN": ("own sign (Swakshetra)", "स्वराशि"),
    "MOOLATRIKONA": ("Moolatrikona dignity", "मूलत्रिकोण"),
    "FRIEND": ("a friendly sign", "मित्र राशि"),
    "ENEMY": ("an inimical sign", "शत्रु राशि"),
    "NEUTRAL": ("a neutral sign", "सम राशि"),
}
DOMAINS: dict[str, Pair] = {
    "career": ("professional affairs and responsibility", "कार्यक्षेत्र एवं उत्तरदायित्व"),
    "wealth": ("financial affairs and accumulated resources", "आर्थिक स्थिति एवं संचित धन"),
    "relationships": ("relationships and partnerships", "संबंध एवं साझेदारी"),
    "education": ("education and intellectual development", "विद्या एवं बौद्धिक विकास"),
    "health": ("health-related indicators", "स्वास्थ्य संबंधी संकेत"),
    "siblings": ("siblings and personal initiative", "सहोदर संबंध एवं पुरुषार्थ"),
    "general": ("general affairs", "सामान्य जीवन-विषय"),
    "timing": ("period activation", "दशा सक्रियता"),
    "family": ("family affairs", "पारिवारिक विषय"),
    "marriage": ("marital affairs", "वैवाहिक विषय"),
    "progeny": ("children and family responsibilities", "संतान एवं पारिवारिक दायित्व"),
    "property": ("property and domestic affairs", "संपत्ति एवं गृह-संबंधी विषय"),
    "business": ("business affairs", "व्यापारिक विषय"),
    "travel": ("travel and distant associations", "यात्रा एवं दूरस्थ संबंध"),
    "spirituality": ("reflection and spiritual pursuits", "आत्मचिंतन एवं आध्यात्मिक साधना"),
}


@dataclass(frozen=True)
class HouseVocabulary:
    theme: Pair
    guidance: Pair


HOUSES: dict[int, HouseVocabulary] = {
    1: HouseVocabulary(
        ("self-direction, initiative and personal development", "आत्मविकास, व्यक्तिगत पहल एवं जीवन-दिशा"),
        ("Review personal priorities and give commitments a realistic scope.",
         "व्यक्तिगत प्राथमिकताओं की समीक्षा करें और अपनी प्रतिबद्धताओं की सीमा व्यावहारिक रखें।"),
    ),
    2: HouseVocabulary(
        ("family affairs, speech and accumulated resources", "कुटुम्ब, वाणी एवं संचित धन"),
        ("Keep a clear account of resources and communicate financial commitments transparently.",
         "संसाधनों का स्पष्ट लेखा रखें और आर्थिक प्रतिबद्धताओं पर पारदर्शी संवाद करें।"),
    ),
    3: HouseVocabulary(
        ("initiative, communication, siblings and practical skills", "पुरुषार्थ, संवाद, सहोदर संबंध एवं व्यावहारिक कौशल"),
        ("Consolidate skills and document important communications.",
         "अपने कौशल को सुदृढ़ करें और महत्वपूर्ण संवाद लिखित रूप में सुरक्षित रखें।"),
    ),
    4: HouseVocabulary(
        ("domestic stability, education, property and emotional security", "गृह-सुख, विद्या, संपत्ति एवं भावनात्मक स्थिरता"),
        ("Review domestic commitments and verify property-related documents where relevant.",
         "घरेलू दायित्वों की समीक्षा करें और जहाँ आवश्यक हो संपत्ति के दस्तावेजों की पुष्टि करें।"),
    ),
    5: HouseVocabulary(
        ("judgement, intellectual pursuits, creativity and family responsibilities", "विवेक, बौद्धिक रुचियाँ, सृजनशीलता एवं पारिवारिक दायित्व"),
        ("Give deliberation and preparation precedence over speculation.",
         "अटकलों की अपेक्षा विचार-विमर्श और समुचित तैयारी को प्राथमिकता दें।"),
    ),
    6: HouseVocabulary(
        ("service, competition, obligations and the resolution of difficulties", "सेवा, प्रतिस्पर्धा, दायित्व एवं बाधाओं का समाधान"),
        ("Organise outstanding obligations and address conflicts through constructive dialogue.",
         "लंबित दायित्वों को व्यवस्थित करें और विवादों का समाधान रचनात्मक संवाद से करें।"),
    ),
    7: HouseVocabulary(
        ("reciprocity, agreements and important personal or professional partnerships", "पारस्परिकता, समझौते एवं महत्वपूर्ण व्यक्तिगत या व्यावसायिक साझेदारियाँ"),
        ("Clarify expectations and the division of responsibilities in important agreements.",
         "महत्वपूर्ण समझौतों में अपेक्षाएँ और उत्तरदायित्व स्पष्ट करें।"),
    ),
    8: HouseVocabulary(
        ("shared resources, transition, research and confidential matters", "साझा संसाधन, परिवर्तन, शोध एवं गोपनीय विषय"),
        ("Review joint commitments carefully and seek qualified advice when needed.",
         "साझा दायित्वों की सावधानी से समीक्षा करें और आवश्यकता होने पर योग्य परामर्श लें।"),
    ),
    9: HouseVocabulary(
        ("higher learning, principles, mentorship and distant associations", "उच्च विद्या, जीवन-मूल्य, गुरु-मार्गदर्शन एवं दूरस्थ संबंध"),
        ("Evaluate long-term plans in the light of reliable information and informed guidance.",
         "विश्वसनीय जानकारी और सुविचारित मार्गदर्शन के आधार पर दीर्घकालीन योजनाओं का आकलन करें।"),
    ),
    10: HouseVocabulary(
        ("professional responsibilities, reputation and public contribution", "कर्मक्षेत्र, उत्तरदायित्व, प्रतिष्ठा एवं सार्वजनिक योगदान"),
        ("Clarify the scope of responsibilities and document significant work.",
         "उत्तरदायित्वों का दायरा स्पष्ट करें और महत्वपूर्ण कार्यों का अभिलेख रखें।"),
    ),
    11: HouseVocabulary(
        ("income, networks and the fulfilment of established objectives", "आय, संपर्क-विस्तार एवं निर्धारित लक्ष्यों की पूर्ति"),
        ("Evaluate opportunities against realistic objectives and available resources.",
         "व्यावहारिक लक्ष्यों और उपलब्ध संसाधनों के आधार पर अवसरों का मूल्यांकन करें।"),
    ),
    12: HouseVocabulary(
        ("expenditure, withdrawal, reflection and distant connections", "व्यय, एकांत, आत्मचिंतन एवं दूरस्थ संबंध"),
        ("Review recurring commitments and preserve sufficient time for rest and reflection.",
         "नियमित दायित्वों की समीक्षा करें और विश्राम तथा आत्मचिंतन के लिए पर्याप्त समय रखें।"),
    ),
}
STAGE_THEMES: dict[tuple[int, str], Pair] = {
    (2, "childhood"): ("family support and communication", "पारिवारिक सहयोग एवं संवाद"),
    (2, "youth"): ("family resources and financial literacy", "पारिवारिक संसाधन एवं आर्थिक समझ"),
    (4, "childhood"): ("learning environment and domestic stability", "अध्ययन का वातावरण एवं गृह-सुख"),
    (5, "childhood"): ("study, concentration and creativity", "अध्ययन, एकाग्रता एवं सृजनशीलता"),
    (5, "youth"): ("studies, examinations and intellectual development", "विद्या, परीक्षाएँ एवं बौद्धिक विकास"),
    (5, "senior"): ("mentorship, creativity and settlement of long-term family affairs where relevant", "मार्गदर्शन, सृजनशीलता एवं यथास्थिति दीर्घकालीन पारिवारिक विषयों का निस्तारण"),
    (7, "childhood"): ("friendships and cooperation", "मैत्री एवं सहयोग"),
    (7, "youth"): ("mutual understanding and cooperation", "पारस्परिक समझ एवं सहयोग"),
    (10, "childhood"): ("study habits, responsibility and recognition in learning", "अध्ययन की आदतें, उत्तरदायित्व एवं शैक्षणिक उपलब्धियाँ"),
    (10, "youth"): ("vocational direction, skills and educational responsibilities", "व्यावसायिक दिशा, कौशल एवं शैक्षणिक दायित्व"),
    (10, "senior"): ("experience, advisory contributions and established commitments", "अनुभव, परामर्शात्मक योगदान एवं स्थापित दायित्व"),
    (11, "childhood"): ("group activities and achievable goals", "सामूहिक गतिविधियाँ एवं साध्य लक्ष्य"),
    (11, "youth"): ("supportive networks and the development of achievable goals", "सहयोगी संपर्क एवं साध्य लक्ष्यों का विकास"),
}

AXES: dict[str, Pair] = {
    "1/1": ("The period lords occupy the same natal house; their significations should be read together.",
            "दोनों दशानाथ जन्मकुंडली के एक ही भाव में स्थित हैं; उनके कारकत्व का संयुक्त विचार अपेक्षित है।"),
    "5/9": ("Their 5/9 trinal relationship (Trikona) traditionally suggests scope for coordination; actual results depend on the condition of both lords.",
            "दशानाथों का ५/९ त्रिकोण संबंध परंपरागत रूप से समन्वय की संभावना दर्शाता है; फल दोनों ग्रहों की स्थिति पर निर्भर माना जाता है।"),
    "3/11": ("The 3/11 relationship is traditionally associated with effort and fulfilment; it does not by itself establish gains.",
             "३/११ संबंध का परंपरागत विचार पुरुषार्थ एवं लक्ष्य-पूर्ति से जुड़ता है; मात्र इससे लाभ सुनिश्चित नहीं होता।"),
    "4/10": ("The 4/10 angular relationship (Kendra) makes the interaction of the two lords relevant to responsibilities and their underlying foundations.",
             "४/१० केंद्र संबंध में दोनों दशानाथों के पारस्परिक प्रभाव का विचार उत्तरदायित्व और उनके आधार के संदर्भ में किया जाता है।"),
    "7/7": ("The lords occupy opposite houses. Their respective interests require joint assessment rather than an automatic adverse verdict.",
             "दशानाथ परस्पर सप्तम भाव में हैं। इसे स्वतः अशुभ न मानकर दोनों के कारकत्व का संयुक्त विचार करना उचित है।"),
    "6/8": ("Their 6/8 relationship (Shadashtaka) is traditionally treated with caution; other strengths or mitigating factors may qualify that reading.",
             "६/८ षडाष्टक संबंध का परंपरागत विचार सावधानी से किया जाता है; ग्रहबल या शमनकारी कारक इस व्याख्या को परिवर्तित कर सकते हैं।"),
    "2/12": ("The 2/12 relationship is traditionally assessed with attention to competing demands and resources, not as proof of financial loss.",
              "२/१२ संबंध में परंपरागत रूप से परस्पर दायित्वों और संसाधनों का विचार किया जाता है; यह आर्थिक हानि का प्रमाण नहीं है।"),
    "UNKNOWN": ("Natal house positions are unavailable, so no specific inter-period house relationship is inferred.",
                "जन्मकालीन भाव-स्थिति उपलब्ध नहीं है; अतः महादशा और अंतर्दशा के भाव-संबंध का विशिष्ट निष्कर्ष नहीं दिया गया है।"),
}

UPAYA: dict[str, Pair] = {
    "MO": ("Optional traditional observance: food donation on Monday, within personal means.", "वैकल्पिक पारंपरिक आचरण: सोमवार को अपनी सामर्थ्य के अनुसार अन्नदान।"),
    "ME": ("Optional traditional observance: donation of study materials on Wednesday.", "वैकल्पिक पारंपरिक आचरण: बुधवार को अध्ययन सामग्री का दान।"),
    "JU": ("Optional traditional observance: donation of food on Thursday.", "वैकल्पिक पारंपरिक आचरण: गुरुवार को अन्नदान।"),
    "SA": ("Optional traditional observance: voluntary service on Saturday.", "वैकल्पिक पारंपरिक आचरण: शनिवार को स्वैच्छिक सेवा।"),
}
