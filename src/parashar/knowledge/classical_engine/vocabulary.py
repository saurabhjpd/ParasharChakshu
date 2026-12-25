"""V35 §18: Bilingual classical Jyotish vocabulary bank."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ClassicalVocabEntry:
    vocab_id: str
    classical_hi: str
    modern_hi: str
    english: str
    domain: str
    events: tuple[str, ...]
    direction: str
    intensity: str
    source_ref: str
    sensitive: bool = False


CLASSICAL_VOCAB_BANK: tuple[ClassicalVocabEntry, ...] = (
    ClassicalVocabEntry("CV01", "पदोन्नति", "नौकरी या पद में उन्नति", "Promotion in rank", "career", ("promotion",), "SUPPORT", "MODERATE", "PH/SC"),
    ClassicalVocabEntry("CV02", "अधिकार प्राप्ति", "नेतृत्व व निर्णय अधिकार मिलना", "Gain of authority", "career", ("leadership",), "SUPPORT", "STRONG", "SC/BPHS"),
    ClassicalVocabEntry("CV03", "प्रतिष्ठा में वृद्धि", "सामाजिक व व्यावसायिक मान-सम्मान", "Increase in reputation", "career", ("public_recognition",), "SUPPORT", "MODERATE", "PH/SC"),
    ClassicalVocabEntry("CV04", "व्यावसायिक उन्नति", "करियर या व्यापार में प्रगति", "Professional advancement", "career", ("career_growth",), "SUPPORT", "MODERATE", "SC/DD"),
    ClassicalVocabEntry("CV05", "आर्थिक स्थिरता", "आय और व्यय में संतुलन", "Financial stability", "finance", ("savings",), "SUPPORT", "MODERATE", "BR/SC"),
    ClassicalVocabEntry("CV06", "धनागम", "आय और धन लाभ के स्रोत", "Inflow of wealth", "finance", ("financial_gain",), "SUPPORT", "MODERATE", "BR/DD"),
    ClassicalVocabEntry("CV07", "धन संचय", "बचत और पूंजी में वृद्धि", "Accumulation of savings", "finance", ("savings",), "SUPPORT", "MODERATE", "BR/UK"),
    ClassicalVocabEntry("CV08", "ऋण मुक्ति", "कर्ज और आर्थिक दबाव में राहत", "Relief from debt", "finance", ("debt_repayment",), "SUPPORT", "MODERATE", "SC/DD"),
    ClassicalVocabEntry("CV09", "स्थान परिवर्तन", "नौकरी या आवास का बदलाव", "Change of residence or location", "travel", ("relocation",), "MIXED", "MODERATE", "DD/SC"),
    ClassicalVocabEntry("CV10", "कार्य सिद्धि", "प्रयास किए गए कार्यों की सफलता", "Accomplishment of endeavours", "career", ("career_growth",), "SUPPORT", "MODERATE", "DD/PH"),
    ClassicalVocabEntry("CV11", "पारिवारिक सौहार्द", "परिवार में आपसी मेल और सहयोग", "Harmony within family", "relationships", ("family_happiness",), "SUPPORT", "MODERATE", "SC/UK"),
    ClassicalVocabEntry("CV12", "मानसिक अशान्ति", "मानसिक तनाव और निर्णय में दुविधा", "Mental restlessness", "health", ("mental_stress",), "CAUTION", "MODERATE", "DD/SC"),
    ClassicalVocabEntry("CV13", "कार्य में बाधा", "कामकाज में विलंब या अवरोध", "Obstacles in work", "career", ("career_setbacks",), "CAUTION", "MODERATE", "SC/DD"),
    ClassicalVocabEntry("CV14", "राजकीय सहयोग", "प्रशासन या वरिष्ठ अधिकारियों का समर्थन", "Support from authorities/government", "career", ("government_service",), "SUPPORT", "MODERATE", "PH/SC"),
    ClassicalVocabEntry("CV15", "उत्तरदायित्व में वृद्धि", "नई और बड़ी जिम्मेदारियां मिलना", "Increase in responsibilities", "career", ("management_responsibility",), "MIXED", "MODERATE", "DD/SC"),
    ClassicalVocabEntry("CV16", "सम्पत्ति प्राप्ति", "भूमि, भवन या अचल संपत्ति लाभ", "Acquisition of property", "property", ("property_acquisition",), "SUPPORT", "MODERATE", "DD/SC"),
    ClassicalVocabEntry("CV17", "विदेश गमन", "विदेश यात्रा या बाहरी संपर्क", "Foreign travel or overseas link", "travel", ("foreign_travel",), "MIXED", "MODERATE", "DD/SC"),
    ClassicalVocabEntry("CV18", "आध्यात्मिक अभिरुचि", "ध्यान, दर्शन व धर्म में रुचि", "Inclination toward spirituality", "spiritual", ("spiritual_development",), "SUPPORT", "MODERATE", "UK/PH"),
)
