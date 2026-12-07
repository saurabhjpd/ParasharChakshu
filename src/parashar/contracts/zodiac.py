"""Canonical zodiac data and glossary (spec section 1.5). Data only, no logic."""

from __future__ import annotations

from fractions import Fraction

SIGNS: tuple[tuple[str, str], ...] = (
    ("Mesha", "मेष"),
    ("Vrishabha", "वृषभ"),
    ("Mithuna", "मिथुन"),
    ("Karka", "कर्क"),
    ("Simha", "सिंह"),
    ("Kanya", "कन्या"),
    ("Tula", "तुला"),
    ("Vrischika", "वृश्चिक"),
    ("Dhanu", "धनु"),
    ("Makara", "मकर"),
    ("Kumbha", "कुम्भ"),
    ("Meena", "मीन"),
)

# Vimshottari lords in order, with years (FR-401). Keys are stable ids.
DASHA_ORDER: tuple[str, ...] = (
    "KE",
    "VE",
    "SU",
    "MO",
    "MA",
    "RA",
    "JU",
    "SA",
    "ME",
)
DASHA_YEARS: dict[str, int] = {
    "KE": 7,
    "VE": 20,
    "SU": 6,
    "MO": 10,
    "MA": 7,
    "RA": 18,
    "JU": 16,
    "SA": 19,
    "ME": 17,
}
DASHA_TOTAL_YEARS = 120

PLANETS: dict[str, tuple[str, str, str, str]] = {
    # id: (en name, hi name, en abbreviation, hi abbreviation)
    "SU": ("Surya", "सूर्य", "Su", "सू"),
    "MO": ("Chandra", "चन्द्र", "Mo", "चं"),
    "MA": ("Mangal", "मंगल", "Ma", "मं"),
    "ME": ("Budha", "बुध", "Me", "बु"),
    "JU": ("Guru", "गुरु", "Ju", "गु"),
    "VE": ("Shukra", "शुक्र", "Ve", "शु"),
    "SA": ("Shani", "शनि", "Sa", "श"),
    "RA": ("Rahu", "राहु", "Ra", "रा"),
    "KE": ("Ketu", "केतु", "Ke", "के"),
}
LAGNA_ABBR = {"en": "Asc", "hi": "ल"}

NAKSHATRAS: tuple[tuple[str, str], ...] = (
    ("Ashwini", "अश्विनी"),
    ("Bharani", "भरणी"),
    ("Krittika", "कृत्तिका"),
    ("Rohini", "रोहिणी"),
    ("Mrigashira", "मृगशिरा"),
    ("Ardra", "आर्द्रा"),
    ("Punarvasu", "पुनर्वसु"),
    ("Pushya", "पुष्य"),
    ("Ashlesha", "आश्लेषा"),
    ("Magha", "मघा"),
    ("Purva Phalguni", "पूर्वा फाल्गुनी"),
    ("Uttara Phalguni", "उत्तरा फाल्गुनी"),
    ("Hasta", "हस्त"),
    ("Chitra", "चित्रा"),
    ("Swati", "स्वाति"),
    ("Vishakha", "विशाखा"),
    ("Anuradha", "अनुराधा"),
    ("Jyeshtha", "ज्येष्ठा"),
    ("Mula", "मूल"),
    ("Purva Ashadha", "पूर्वाषाढ़ा"),
    ("Uttara Ashadha", "उत्तराषाढ़ा"),
    ("Shravana", "श्रवण"),
    ("Dhanishta", "धनिष्ठा"),
    ("Shatabhisha", "शतभिषा"),
    ("Purva Bhadrapada", "पूर्वभाद्रपद"),
    ("Uttara Bhadrapada", "उत्तरभाद्रपद"),
    ("Revati", "रेवती"),
)

NAKSHATRA_SPAN = Fraction(40, 3)  # degrees (13 deg 20')
PADA_SPAN = Fraction(10, 3)  # degrees (3 deg 20')
SIGN_SPAN = Fraction(30)
