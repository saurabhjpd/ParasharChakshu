"""Panchang and Avakhada reference data (en, hi). Data only. Tables are ASSUMED pending Astro SME review."""

from __future__ import annotations

PANCHANG_TABLES_VERSION = "0.1.0-assumed"

TITHI_NAMES: tuple[tuple[str, str], ...] = (
    ("Pratipada", "प्रतिपदा"),
    ("Dwitiya", "द्वितीया"),
    ("Tritiya", "तृतीया"),
    ("Chaturthi", "चतुर्थी"),
    ("Panchami", "पंचमी"),
    ("Shashthi", "षष्ठी"),
    ("Saptami", "सप्तमी"),
    ("Ashtami", "अष्टमी"),
    ("Navami", "नवमी"),
    ("Dashami", "दशमी"),
    ("Ekadashi", "एकादशी"),
    ("Dwadashi", "द्वादशी"),
    ("Trayodashi", "त्रयोदशी"),
    ("Chaturdashi", "चतुर्दशी"),
    ("Purnima", "पूर्णिमा"),
)
AMAVASYA = ("Amavasya", "अमावस्या")
PAKSHA = {"SHUKLA": ("Shukla", "शुक्ल"), "KRISHNA": ("Krishna", "कृष्ण")}

YOGA_NAMES: tuple[tuple[str, str], ...] = (
    ("Vishkambha", "विष्कम्भ"),
    ("Priti", "प्रीति"),
    ("Ayushman", "आयुष्मान"),
    ("Saubhagya", "सौभाग्य"),
    ("Shobhana", "शोभन"),
    ("Atiganda", "अतिगण्ड"),
    ("Sukarma", "सुकर्मा"),
    ("Dhriti", "धृति"),
    ("Shula", "शूल"),
    ("Ganda", "गण्ड"),
    ("Vriddhi", "वृद्धि"),
    ("Dhruva", "ध्रुव"),
    ("Vyaghata", "व्याघात"),
    ("Harshana", "हर्षण"),
    ("Vajra", "वज्र"),
    ("Siddhi", "सिद्धि"),
    ("Vyatipata", "व्यतीपात"),
    ("Variyana", "वरीयान"),
    ("Parigha", "परिघ"),
    ("Shiva", "शिव"),
    ("Siddha", "सिद्ध"),
    ("Sadhya", "साध्य"),
    ("Shubha", "शुभ"),
    ("Shukla", "शुक्ल"),
    ("Brahma", "ब्रह्म"),
    ("Indra", "इन्द्र"),
    ("Vaidhriti", "वैधृति"),
)

# Movable karanas repeat 8 times (7 each); fixed karanas occupy half-tithis 1, 58, 59, 60.
KARANA_MOVABLE: tuple[tuple[str, str], ...] = (
    ("Bava", "बव"),
    ("Balava", "बालव"),
    ("Kaulava", "कौलव"),
    ("Taitila", "तैतिल"),
    ("Gara", "गर"),
    ("Vanija", "वणिज"),
    ("Vishti (Bhadra)", "विष्टि (भद्रा)"),
)
KARANA_FIXED = {
    0: ("Kimstughna", "किंस्तुघ्न"),  # first half of Shukla Pratipada
    57: ("Shakuni", "शकुनि"),
    58: ("Chatushpada", "चतुष्पद"),
    59: ("Naga", "नाग"),
}

# Vara by Python weekday (Monday=0) with ruling planet id.
VARA: tuple[tuple[str, str, str], ...] = (
    ("Somavara", "सोमवार", "MO"),
    ("Mangalavara", "मंगलवार", "MA"),
    ("Budhavara", "बुधवार", "ME"),
    ("Guruvara", "गुरुवार", "JU"),
    ("Shukravara", "शुक्रवार", "VE"),
    ("Shanivara", "शनिवार", "SA"),
    ("Ravivara", "रविवार", "SU"),
)

# --- Avakhada ---------------------------------------------------------------------------
SIGN_LORD = ("MA", "VE", "ME", "MO", "SU", "ME", "VE", "MA", "JU", "SA", "SA", "JU")
VARNA = {
    "Brahmin": ("ब्राह्मण", (4, 8, 12)),
    "Kshatriya": ("क्षत्रिय", (1, 5, 9)),
    "Vaishya": ("वैश्य", (2, 6, 10)),
    "Shudra": ("शूद्र", (3, 7, 11)),
}
TATVA = {
    "Agni": ("अग्नि", (1, 5, 9)),
    "Prithvi": ("पृथ्वी", (2, 6, 10)),
    "Vayu": ("वायु", (3, 7, 11)),
    "Jala": ("जल", (4, 8, 12)),
}
VASHYA_HI = {
    "Chatushpada": "चतुष्पद",
    "Manava": "मानव",
    "Jalachara": "जलचर",
    "Vanachara": "वनचर",
    "Keeta": "कीट",
}
GANA_HI = {"Deva": "देव", "Manushya": "मनुष्य", "Rakshasa": "राक्षस"}
NADI_HI = {"Adi": "आदि", "Madhya": "मध्य", "Antya": "अन्त्य"}
YONI_HI = {
    "Ashwa": "अश्व",
    "Gaja": "गज",
    "Mesha": "मेष",
    "Sarpa": "सर्प",
    "Shwana": "श्वान",
    "Marjara": "मार्जार",
    "Mushaka": "मूषक",
    "Gau": "गौ",
    "Mahisha": "महिष",
    "Vyaghra": "व्याघ्र",
    "Mriga": "मृग",
    "Vanara": "वानर",
    "Nakula": "नकुल",
    "Simha": "सिंह",
}
# Index by nakshatra number 1..27 (tuple index = number - 1).
GANA = (
    "Deva",
    "Manushya",
    "Rakshasa",
    "Manushya",
    "Deva",
    "Manushya",
    "Deva",
    "Deva",
    "Rakshasa",
    "Rakshasa",
    "Manushya",
    "Manushya",
    "Deva",
    "Rakshasa",
    "Deva",
    "Rakshasa",
    "Deva",
    "Rakshasa",
    "Rakshasa",
    "Manushya",
    "Manushya",
    "Deva",
    "Rakshasa",
    "Rakshasa",
    "Manushya",
    "Manushya",
    "Deva",
)
NADI = (
    "Adi",
    "Madhya",
    "Antya",
    "Antya",
    "Madhya",
    "Adi",
    "Adi",
    "Madhya",
    "Antya",
    "Antya",
    "Madhya",
    "Adi",
    "Adi",
    "Madhya",
    "Antya",
    "Antya",
    "Madhya",
    "Adi",
    "Adi",
    "Madhya",
    "Antya",
    "Antya",
    "Madhya",
    "Adi",
    "Adi",
    "Madhya",
    "Antya",
)
YONI = (
    "Ashwa",
    "Gaja",
    "Mesha",
    "Sarpa",
    "Sarpa",
    "Shwana",
    "Marjara",
    "Mesha",
    "Marjara",
    "Mushaka",
    "Mushaka",
    "Gau",
    "Mahisha",
    "Vyaghra",
    "Mahisha",
    "Vyaghra",
    "Mriga",
    "Mriga",
    "Shwana",
    "Vanara",
    "Nakula",
    "Vanara",
    "Simha",
    "Ashwa",
    "Simha",
    "Gau",
    "Gaja",
)
PAYA_HI = {
    "Swarna": "स्वर्ण",
    "Rajata": "रजत",
    "Tamra": "ताम्र",
    "Loha": "लोह",
}
# Nakshatra Paya (1..27, ASSUMED pending Astro SME review)
PAYA = (
    "Swarna",
    "Swarna",
    "Rajata",
    "Rajata",
    "Rajata",
    "Tamra",
    "Tamra",
    "Tamra",
    "Loha",
    "Loha",
    "Swarna",
    "Swarna",
    "Rajata",
    "Rajata",
    "Rajata",
    "Tamra",
    "Tamra",
    "Tamra",
    "Loha",
    "Loha",
    "Swarna",
    "Swarna",
    "Rajata",
    "Rajata",
    "Rajata",
    "Tamra",
    "Tamra",
)
YUNJA_HI = {"Adi": "आदि", "Madhya": "मध्य", "Antya": "अन्त्य"}
YUNJA = (*(("Adi",) * 9), *(("Madhya",) * 9), *(("Antya",) * 9))


def whole_sign_lordships(lagna: int) -> dict[str, list[int]]:
    """Whole-sign ownership, numbered from Lagna. No node co-lordship."""
    if not 1 <= lagna <= 12:
        raise ValueError("Lagna must be a sign from 1 through 12")
    houses: dict[str, list[int]] = {}
    for house in range(1, 13):
        houses.setdefault(SIGN_LORD[(lagna + house - 2) % 12], []).append(house)
    return houses
