"""KrutiDev 010 (legacy non-Unicode font encoding) to Unicode Devanagari converter.

Used to convert the 471 Kundli-Pro Hindi rows extracted from legacy .mdb files
into clean UTF-8 Devanagari so they render properly in modern UIs and PDFs.
The conversion is rule-based and deterministic; the caller should retain the
source flag ``hi_encoding: "UNICODE_CONVERTED_FROM_KRUTIDEV"`` so human editors
can spot-check edge-case conjuncts.
"""

from __future__ import annotations

import re

# Ordered multi-character sequences first, then single characters (KrutiDev 010).
_KD_TO_UNI: tuple[tuple[str, str], ...] = (
    ("Q+Z", "र्फ़"),
    ("sas", "ो"),
    ("aa", "ा"),
    ("iz", "प्र"),
    ("Iz", "प्र"),
    ("f+", "ि"),
    ("]Z", "र्द्ध"),
    ("=k", "त्र"),
    ("=K", "त्र"),
    ("ä", "क्त"),
    ("Ø", "क्र"),
    ("Ùk", "त्त्व"),
    ("Ù", "त्त"),
    ("ú", "रु"),
    ("û", "रू"),
    ("¼", "("),
    ("½", ")"),
    ("¾", "="),
    ("¿", "{"),
    ("À", "}"),
    ("Á", "×"),
    ("Â", "÷"),
    ("Ã", "°"),
    ("Ä", "़"),
    ("Å", "ँ"),
    ("Æ", "त्र"),
    ("Ç", "श्र"),
    ("È", "्य"),
    ("É", "्र"),
    ("Ê", "ङ्क"),
    ("Ë", "ङ्ग"),
    ("Ì", "द्ध"),
    ("Í", "ड्ड"),
    ("Î", "ट्ट"),
    ("Ï", "ठ्ठ"),
    ("Ð", "क्त"),
    ("Ñ", "कृ"),
    ("Ò", "भ"),
    ("Ó", "्य"),
    ("Ô", "द्ध"),
    ("Õ", "ष्ट"),
    ("Ö", "ष्ठ"),
    ("×", "द्र"),
    ("ks", "ो"),
    ("kS", "ौ"),
    ("vk", "आ"),
    ("vks", "ओ"),
    ("vkS", "औ"),
    ("bZ", "ई"),
    ("mQ", "ऊ"),
    (",s", "ऐ"),
    ("A", "।"),
    ("k", "ा"),
    ("h", "ी"),
    ("q", "ु"),
    ("w", "ू"),
    ("`", "ृ"),
    ("s", "े"),
    ("S", "ै"),
    ("a", "ं"),
    ("¡", "ँ"),
    ("~", "्"),
    ("+", "़"),
    ("Q", "फ"),
    ("R", "त्"),
    ("T", "ज्"),
    ("Y", "ल्"),
    ("U", "न्"),
    ("I", "प्"),
    ("O", "व्"),
    ("P", "च्"),
    ("D", "क्"),
    ("F", "थ्"),
    ("G", "ळ"),
    ("H", "भ्"),
    ("J", "श्र"),
    ("K", "ज्ञ"),
    ("L", "स्"),
    ("X", "ग्"),
    ("C", "ब्"),
    ("V", "ट्"),
    ("B", "ठ्"),
    ("N", "छ"),
    ("M", "ड"),
    ("v", "अ"),
    ("b", "इ"),
    ("m", "उ"),
    (",", "ए"),
    ("_", "ऋ"),
    ("d", "क"),
    ("[k", "ख"),
    ("[", "ख्"),
    ("x", "ग"),
    ("?k", "घ"),
    ("?", "घ्"),
    ("p", "च"),
    ("N", "छ"),
    ("t", "ज"),
    (">k", "झ"),
    (">", "झ्"),
    ("V", "ट"),
    ("B", "ठ"),
    ("M", "ड"),
    ("<", "ढ"),
    (".", "ण"),
    ("r", "त"),
    ("Fk", "थ"),
    ("n", "द"),
    ("/k", "ध"),
    ("/", "ध्"),
    ("u", "न"),
    ("i", "प"),
    ("c", "ब"),
    ("Hk", "भ"),
    ("e", "म"),
    (";", "य"),
    ("j", "र"),
    ("y", "ल"),
    ("o", "व"),
    ("'k", "श"),
    ("'", "श्"),
    ('"k', "ष"),
    ('"', "ष्"),
    ("l", "स"),
    ("g", "ह"),
    ("=", "त्र"),
    ("k", "ा"),
    ("e", "म"),
)

_DEV_CONS = r"[\u0915-\u0939\u0958-\u095f]"
_CHHOTI_I_RE = re.compile(rf"f({_DEV_CONS}(?:\u094d{_DEV_CONS})*)")
_REPHA_RE = re.compile(rf"({_DEV_CONS}(?:\u094d{_DEV_CONS})*[\u093e-\u094c\u0902]?)Z")


def krutidev_to_unicode(text: str) -> str:
    """Convert KrutiDev 010 encoded Hindi string to Unicode Devanagari."""
    if not text:
        return ""
    s = text.replace("\\'", "'")
    # Preserve 'f' marker while mapping consonants/matras
    for src, dst in _KD_TO_UNI:
        if src in s:
            s = s.replace(src, dst)
    # Move KrutiDev pre-base 'f' (chhoti i) after the consonant/conjunct cluster as U+093F
    s = _CHHOTI_I_RE.sub(r"\1ि", s)
    # Move KrutiDev post-base 'Z' (repha) before the syllable cluster as र्
    s = _REPHA_RE.sub(r"र्\1", s)
    # Cleanup any stray leftover matra combination duplicates
    s = s.replace("्ा", "").replace("ाे", "ो").replace("ाै", "ौ").replace("अा", "आ").replace("एै", "ऐ")
    s = re.sub(r"\s+", " ", s).strip()
    return s
