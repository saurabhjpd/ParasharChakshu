"""Deep Vedic Janam Patrika life, appearance, family, and remedy profile."""

from __future__ import annotations

from typing import Any

from parashar.astrocore.kundali import Kundali
from parashar.astrocore.vargas import varga_sign, whole_sign_house
from parashar.contracts.zodiac import PLANETS, SIGNS

SIGN_LORD: tuple[str, ...] = (
    "MA", "VE", "ME", "MO", "SU", "ME", "VE", "MA", "JU", "SA", "SA", "JU",
)

_SIGN_TATVA: tuple[str, ...] = (
    "fire", "earth", "air", "water",
    "fire", "earth", "air", "water",
    "fire", "earth", "air", "water",
)

_LUCKY_BY_LORD: dict[str, dict[str, Any]] = {
    "SU": {
        "day_hi": "रविवार",
        "day_en": "Sunday",
        "color_hi": "सुनहरा, नारंगी, हल्का लाल",
        "color_en": "Gold, Saffron, Light Red",
        "num": "1, 10, 19",
        "dir_hi": "पूर्व",
        "dir_en": "East",
        "friends_hi": "चंद्र, मंगल, गुरु",
        "friends_en": "Moon, Mars, Jupiter",
    },
    "MO": {
        "day_hi": "सोमवार",
        "day_en": "Monday",
        "color_hi": "सफेद, क्रीम, हल्का नीला",
        "color_en": "White, Cream, Pale Blue",
        "num": "2, 7, 11",
        "dir_hi": "उत्तर-पश्चिम",
        "dir_en": "North-West",
        "friends_hi": "सूर्य, बुध",
        "friends_en": "Sun, Mercury",
    },
    "MA": {
        "day_hi": "मंगलवार",
        "day_en": "Tuesday",
        "color_hi": "लाल, केसरिया, मूंगा रंग",
        "color_en": "Red, Coral, Saffron",
        "num": "9, 18, 27",
        "dir_hi": "दक्षिण",
        "dir_en": "South",
        "friends_hi": "सूर्य, चंद्र, गुरु",
        "friends_en": "Sun, Moon, Jupiter",
    },
    "ME": {
        "day_hi": "बुधवार",
        "day_en": "Wednesday",
        "color_hi": "हरा, हल्का पीला, सफेद",
        "color_en": "Green, Light Yellow, White",
        "num": "5, 14, 23",
        "dir_hi": "उत्तर",
        "dir_en": "North",
        "friends_hi": "सूर्य, शुक्र",
        "friends_en": "Sun, Venus",
    },
    "JU": {
        "day_hi": "गुरुवार",
        "day_en": "Thursday",
        "color_hi": "पीला, सुनहरा, केसरिया",
        "color_en": "Yellow, Gold, Saffron",
        "num": "3, 12, 21",
        "dir_hi": "उत्तर-पूर्व",
        "dir_en": "North-East",
        "friends_hi": "सूर्य, चंद्र, मंगल",
        "friends_en": "Sun, Moon, Mars",
    },
    "VE": {
        "day_hi": "शुक्रवार",
        "day_en": "Friday",
        "color_hi": "सफेद, हल्का गुलाबी, फिरोज़ी",
        "color_en": "White, Soft Pink, Turquoise",
        "num": "6, 15, 24",
        "dir_hi": "दक्षिण-पूर्व",
        "dir_en": "South-East",
        "friends_hi": "बुध, शनि",
        "friends_en": "Mercury, Saturn",
    },
    "SA": {
        "day_hi": "शनिवार",
        "day_en": "Saturday",
        "color_hi": "नीला, स्लेटी, हल्का बैंगनी",
        "color_en": "Blue, Slate Grey, Violet",
        "num": "8, 17, 26",
        "dir_hi": "पश्चिम",
        "dir_en": "West",
        "friends_hi": "बुध, शुक्र",
        "friends_en": "Mercury, Venus",
    },
}

_TASTE_BY_PLANET: dict[str, tuple[str, str]] = {
    "SU": ("तीखा व गर्म भोजन, सादा और ताज़ा खाना", "Warm, mildly spicy, fresh simple food"),
    "MO": ("दूध-दही, खीर, ठंडा व तरल भोजन", "Dairy, cooling, hydrating and sweet dishes"),
    "MA": ("चटपटा, मसालेदार और ऊर्जावान भोजन", "Spicy, tangy and high-energy food"),
    "ME": ("मिला-जुला स्वाद, हरी सब्ज़ियाँ व हल्का नाश्ता", "Mixed flavors, greens and light snacks"),
    "JU": ("मीठा, घी-युक्त, सात्विक व पौष्टिक भोजन", "Sweet, wholesome, sattvic nutritious food"),
    "VE": ("मीठा, सुगंधित, स्वादिष्ट और सजावट वाला भोजन", "Sweet, aromatic, rich and aesthetic food"),
    "SA": ("रूखा, कसैला, सादा व देर से पचने वाला भोजन", "Astringent, simple, earthy traditional food"),
}

_GANA_MEANING: dict[str, tuple[str, str]] = {
    "Deva": (
        "देव गण होने से स्वभाव में कोमलता, दयालुता, सच्चाई और शांतिप्रियता रहती है।",
        "Deva Gana gives a gentle, kind, truthful, and peace-loving temperament.",
    ),
    "Manushya": (
        "मनुष्य गण होने से व्यावहारिक सोच, मिलनसार स्वभाव और मेहनत से आगे बढ़ने की क्षमता रहती है।",
        "Manushya Gana brings practicality, sociability, and steady effort-driven growth.",
    ),
    "Rakshasa": (
        "राक्षस गण होने से इरादा पक्का, निडरता, आत्मनिर्भरता और अन्याय के खिलाफ खड़े होने का गुण रहता है।",
        "Rakshasa Gana confers strong willpower, fearlessness, independence, and sharp intuition.",
    ),
}

_PAYA_MEANING: dict[str, tuple[str, str]] = {
    "Gold": (
        "स्वर्ण पाया होने से जीवन में मान-सम्मान और कर्म के बल पर ऊँचा पद मिलने के संकेत रहते हैं।",
        "Gold Paya indicates dignity, respect, and steady rise through dedicated work.",
    ),
    "Silver": (
        "रजत (चाँदी) पाया शुभ माना जाता है — यह घर-परिवार का सहयोग, सुख और तरक्की देता है।",
        "Silver Paya is auspicious — supporting family comfort, harmony, and steady progress.",
    ),
    "Copper": (
        "ताम्र पाया मेहनत के बाद स्थिर सफलता और व्यावहारिक सूझ-बूझ देता है।",
        "Copper Paya brings practical wisdom and durable success after sincere effort.",
    ),
    "Iron": (
        "लौह पाया शुरुआती जीवन में थोड़ा संघर्ष और मेहनत माँगता है, पर आदमी को भीतर से बहुत मजबूत बनाता है।",
        "Iron Paya demands early effort and patience, building deep inner resilience.",
    ),
}


def _bilingual(hi: str, en: str) -> dict[str, str]:
    return {"hi": hi, "en": en}


def _item(label_hi: str, label_en: str, text_hi: str, text_en: str) -> dict[str, Any]:
    return {
        "label": _bilingual(label_hi, label_en),
        "text": _bilingual(text_hi, text_en),
    }


def _p_name(pid: str, lang: str) -> str:
    idx = 1 if lang == "hi" else 0
    return str(PLANETS.get(pid, (pid, pid))[idx])


def _s_name(sign: int, lang: str) -> str:
    idx = 1 if lang == "hi" else 0
    return str(SIGNS[(sign - 1) % 12][idx])


def build_patrika_profile(
    k: Kundali,
    eff_scores: dict[str, float],
    fn: dict[str, dict[str, Any]],
    ak: dict[str, Any],
    doshas: dict[str, Any],
    dev_ch: dict[str, Any],
) -> list[dict[str, Any]]:
    """Build a comprehensive, simple-Hindi/English Vedic Patrika life profile."""
    asc_sign = int(k.lagna["sign"])
    asc_lon = float(k.lagna["longitude"])
    pmap: dict[str, dict[str, Any]] = {p["id"]: p for p in k.planets}
    plons = {p["id"]: float(p["longitude"]) for p in k.planets}

    by_house: dict[int, list[str]] = {h: [] for h in range(1, 13)}
    for p in k.planets:
        by_house[int(p["house_whole"])].append(p["id"])

    def h_lord(h: int) -> str:
        return SIGN_LORD[(asc_sign + h - 2) % 12]

    def h_sign(h: int) -> int:
        return ((asc_sign + h - 2) % 12) + 1

    def h_sav(h: int) -> int:
        return int(ak["sav"][(asc_sign + h - 2) % 12])

    lagnesh = h_lord(1)
    lagna_tatva = _SIGN_TATVA[asc_sign - 1]
    d3_lagna = varga_sign(asc_lon, 3)
    d9_lagna = varga_sign(asc_lon, 9)
    d12_lagna = varga_sign(asc_lon, 12)
    d24_lagna = varga_sign(asc_lon, 24)

    # ------------------------------------------------------------------
    # 1. शारीरिक बनावट, रूप-रंग और वाणी (Appearance, Build & Voice)
    # ------------------------------------------------------------------
    h1_planets = by_house[1]
    if asc_sign in (1, 5, 9, 11):
        stature_hi = "मध्यम से लंबा कद, फुर्तीला शरीर और चलते समय आत्मविश्वास भरी चाल"
        stature_en = "Medium-to-tall stature, agile frame, and an upright, confident gait"
    elif asc_sign in (2, 4, 12):
        stature_hi = "सुडौल और भरा हुआ शरीर, सौम्य चाल तथा उम्र बढ़ने पर हल्का भारीपन"
        stature_en = "Well-proportioned, slightly fuller frame with a calm, gentle gait"
    else:
        stature_hi = "संतुलित और छरहरा कद-काठी, तेज हलचल और चुस्त शरीर"
        stature_en = "Balanced, lean-to-medium build with quick, nimble movements"

    if "SA" in h1_planets or "RA" in h1_planets:
        stature_hi += " (लग्न में शनि/राहु होने से शरीर दुबला-पतला या लंबा और चेहरा गंभीर दिख सकता है)"
        stature_en += " (Saturn/Rahu in Lagna leans toward a leaner, taller, or serious look)"
    elif "JU" in h1_planets or "VE" in h1_planets:
        stature_hi += " (गुरु/शुक्र के प्रभाव से शरीर स्वस्थ, सुडौल और आकर्षक रहता है)"
        stature_en += " (Jupiter/Venus influence adds fullness and natural grace)"

    if lagna_tatva in ("fire", "air") and ("SU" in h1_planets or "VE" in h1_planets or "JU" in h1_planets):
        comp_hi = "चेहरे पर प्राकृतिक चमक, साफ़ या गेहुँआ-गौर रंग और प्रभावशाली आँखें"
        comp_en = "Bright facial aura, fair-to-wheatish complexion, and expressive eyes"
    elif "SA" in h1_planets or "RA" in h1_planets or lagnesh == "SA":
        comp_hi = "गेहुँआ या हल्का साँवला आकर्षक रंग, गहरी आँखें और चेहरे पर शांत-गंभीर भाव"
        comp_en = "Wheatish to dusky attractive complexion, deep eyes, and a composed expression"
    else:
        comp_hi = "साफ़ गेहुँआ रंग, सौम्य मुस्कान और मिलनसार चेहरा जो लोगों को अपना बना ले"
        comp_en = "Clear wheatish complexion, pleasant smile, and an approachable face"

    me = pmap["ME"]
    h2_planets = by_house[2]
    me_weak = bool(me["combust"]) or bool(me["retrograde"]) or me["dignity"] == "DEBILITATED"
    if me_weak or "SA" in h2_planets or "RA" in h2_planets or "KE" in h2_planets:
        voice_hi = (
            "बोलते समय कभी-कभी शब्द अटकना, झिझक महसूस होना या मन की बात तुरंत न कह पाना हो सकता है। "
            "जल्दबाज़ी की जगह शांत होकर और छोटे वाक्यों में बोलने से वाणी बहुत साफ और असरदार बनती है।"
        )
        voice_en = (
            "Speech may show occasional hesitation, rushing, or difficulty expressing thoughts smoothly "
            "under pressure. Speaking calmly in short sentences steadily improves clarity."
        )
    elif "JU" in h2_planets or "VE" in h2_planets or eff_scores["ME"] >= 65:
        voice_hi = (
            "आवाज़ मधुर, साफ और समझाने वाली रहती है। बातचीत से लोगों का दिल जीतने की अच्छी क्षमता है।"
        )
        voice_en = (
            "Voice is clear, pleasant, and persuasive, with a natural gift for explaining ideas."
        )
    else:
        voice_hi = (
            "आवाज़ सामान्य और स्पष्ट है; मूड अच्छा हो तो बहुत बढ़िया बातचीत करते हैं, "
            "वरना कम बोलना पसंद करते हैं।"
        )
        voice_en = (
            "Voice is steady and clear; expressive when comfortable, otherwise prefers measured speech."
        )

    marks_hi = (
        f"द्रेष्काण (D3) लग्न {_s_name(d3_lagna, 'hi')} होने से चेहरे, सिर, गले या दाएँ कंधे/हाथ के पास "
        "कोई तिल या निशान होने की संभावना रहती है। गले, आँख और पाचन का नियमित ध्यान रखना लाभदायक रहेगा।"
    )
    marks_en = (
        f"With D3 Lagna in {_s_name(d3_lagna, 'en')}, a natural mole or mark near the face, neck, "
        "or upper shoulder/arm is common; regular care of throat, eyes, and digestion helps."
    )

    sec_appearance = {
        "key": "appearance",
        "title": _bilingual("शारीरिक बनावट, रंग-रूप और वाणी", "Physical Build, Appearance & Voice"),
        "items": [
            _item("शारीरिक बनावट और कद", "Build & Stature", stature_hi, stature_en),
            _item("रंग-रूप और चेहरा", "Complexion & Face", comp_hi, comp_en),
            _item("आवाज़ और बोलने का ढंग", "Voice & Speech", voice_hi, voice_en),
            _item("विशेष चिह्न व संवेदनशील अंग", "Body Marks & Care", marks_hi, marks_en),
        ],
    }

    # ------------------------------------------------------------------
    # 2. माता-पिता का सुख और संबंध (Mother & Father)
    # ------------------------------------------------------------------
    l4 = h_lord(4)
    l4_score = eff_scores.get(l4, 50.0)
    mo_score = eff_scores.get("MO", 50.0)
    h4_sav = h_sav(4)
    h4_malefics = [p for p in by_house[4] if p in ("SA", "MA", "RA", "KE")]
    if (l4_score >= 55 or mo_score >= 60) and not h4_malefics:
        mother_hi = (
            "माता का स्वभाव स्नेही, देखभाल करने वाला और धर्म-कर्म से जुड़ा रहेगा। "
            "माता से अच्छा सहयोग और भावनात्मक सहारा मिलेगा; जातक माता के लिए सौभाग्यशाली रहता है।"
        )
        mother_en = (
            "Mother is affectionate, caring, and supportive. Emotional bonding is strong and the "
            "native brings comfort and support to the mother."
        )
    elif h4_malefics or mo_score < 40:
        mother_hi = (
            "माता बहुत मेहनती और चिंता करने वाली स्वभाव की हो सकती हैं, या उनके स्वास्थ्य (जोड़ों, बीपी, नींद) "
            "का बीच-बीच में ध्यान रखना पड़ सकता है। जातक का शांत व्यवहार माता के मन को बड़ा सुकून देता है।"
        )
        mother_en = (
            "Mother is hardworking yet prone to worry or minor health fluctuations. Calm affection and "
            "regular health checkups bring her great peace."
        )
    else:
        mother_hi = (
            f"माता व्यावहारिक और परिवार को संभालने वाली हैं (चतुर्थ भाव बल {h4_sav} बिंदु)। "
            "रिश्ते में प्रेम रहेगा, बस कभी-कभी विचारों में छोटा-मोटा अंतर आ सकता है।"
        )
        mother_en = (
            f"Mother is practical and grounded (4th house SAV {h4_sav}). Warm bond with occasional "
            "differences in viewpoint."
        )

    l9 = h_lord(9)
    l9_score = eff_scores.get(l9, 50.0)
    su_score = eff_scores.get("SU", 50.0)
    h9_malefics = [p for p in by_house[9] if p in ("SA", "RA", "KE")]
    d12_su_house = whole_sign_house(varga_sign(plons["SU"], 12), d12_lagna)
    if (l9_score >= 55 or su_score >= 60) and not h9_malefics:
        father_hi = (
            "पिता अनुशासित, मेहनती और समाज में सम्मान पाने वाले होंगे। "
            "पिता का मार्गदर्शन जातक के करियर और जीवन की दिशा तय करने में बहुत काम आएगा।"
        )
        father_en = (
            "Father is disciplined, respected, and principled. His guidance strongly supports the "
            "native's long-term direction and stability."
        )
    elif h9_malefics or d12_su_house in (6, 8, 12):
        father_hi = (
            "पिता अपने काम में व्यस्त, गंभीर या सख्त अनुशासन वाले हो सकते हैं, जिससे शुरुआती उम्र में "
            "विचारों की दूरी या कम बातचीत महसूस हो सकती है। पिता के स्वास्थ्य का ध्यान रखना शुभ रहेगा।"
        )
        father_en = (
            "Father may be busy, strict, or reserved, creating occasional ideological distance early on. "
            "Respectful communication and care for his health are beneficial."
        )
    else:
        father_hi = (
            "पिता अपने दम पर आगे बढ़ने वाले और परिवार की जिम्मेदारी निभाने वाले हैं। "
            "उम्र बढ़ने के साथ पिता से आपसी समझ और सहयोग बढ़ता जाता है।"
        )
        father_en = (
            "Father is self-made and responsible; mutual understanding deepens steadily with age."
        )

    parents_good_hi = (
        "संतान के जन्म से घर में जिम्मेदारी और अनुशासन बढ़ता है। माता-पिता के लिए जातक "
        + ("अधिक सहायक और नाम रोशन करने वाला रहेगा।" if (l4_score + l9_score) >= 105 else "सेवा-भाव से जुड़ा रहेगा, बस माता-पिता के स्वास्थ्य व आपसी संवाद पर ध्यान देना अच्छा रहेगा।")
    )
    parents_good_en = (
        "The native brings a sense of responsibility to the household and "
        + ("strong support and pride to parents." if (l4_score + l9_score) >= 105 else "benefits from attentive care toward parents' health and open communication.")
    )

    sec_parents = {
        "key": "parents",
        "title": _bilingual("माता-पिता का सुख और संबंध", "Mother, Father & Parental Bond"),
        "items": [
            _item("माता का स्वभाव और सुख", "Mother's Nature & Bond", mother_hi, mother_en),
            _item("पिता का स्वभाव और सहयोग", "Father's Nature & Support", father_hi, father_en),
            _item("माता-पिता के लिए प्रभाव", "Overall Impact for Parents", parents_good_hi, parents_good_en),
        ],
    }

    # ------------------------------------------------------------------
    # 3. भाई-बहन और परिवार (Siblings & Family)
    # ------------------------------------------------------------------
    l3 = h_lord(3)
    l3_score = eff_scores.get(l3, 50.0)
    ma_score = eff_scores.get("MA", 50.0)
    h3_benefics = [p for p in by_house[3] if p in ("JU", "VE", "ME", "MO")]
    h3_malefics = [p for p in by_house[3] if p in ("SA", "RA", "KE")]
    if (l3_score >= 55 or h3_benefics) and not h3_malefics:
        younger_sib_hi = (
            "छोटे भाई-बहन से स्नेह और अच्छा तालमेल रहेगा। जातक उनके लिए मददगार और मार्गदर्शक साबित होगा।"
        )
        younger_sib_en = (
            "Warmth and mutual support with younger siblings; the native acts as a helpful guide."
        )
    elif h3_malefics or ma_score < 40:
        younger_sib_hi = (
            "छोटे भाई-बहन के साथ कभी-कभी ज़िद, नोकझोंक या विचारों का टकराव हो सकता है, "
            "या वे पढ़ाई/काम से दूर रह सकते हैं। आपसी बातचीत नरम रखने से रिश्ता मजबूत रहता है।"
        )
        younger_sib_en = (
            "Occasional rivalry, stubbornness, or physical distance with younger siblings is possible; "
            "patient communication keeps the bond healthy."
        )
    else:
        younger_sib_hi = (
            "छोटे भाई-बहन के साथ सामान्य और सहयोगी रिश्ता रहेगा; ज़रूरत पड़ने पर दोनों एक-दूसरे के काम आएँगे।"
        )
        younger_sib_en = (
            "Balanced relationship with younger siblings with reliable mutual support when needed."
        )

    l11 = h_lord(11)
    l11_score = eff_scores.get(l11, 50.0)
    if l11_score >= 55 or "JU" in by_house[11] or "VE" in by_house[11]:
        elder_sib_hi = (
            "बड़े भाई-बहन और अच्छे मित्र जीवन में बड़ा सहारा बनेंगे; उनसे सही सलाह और लाभ मिलेगा।"
        )
        elder_sib_en = (
            "Elder siblings and close friends provide reliable guidance, warmth, and practical help."
        )
    else:
        elder_sib_hi = (
            "बड़े भाई-बहन या मित्रों से अपेक्षा कम रखकर अपने दम पर आगे बढ़ना अधिक फलदायी रहेगा।"
        )
        elder_sib_en = (
            "Self-reliance brings better results than depending heavily on elder siblings or peers."
        )

    family_hi = (
        f"द्वितीयेष ({_p_name(h_lord(2), 'hi')}) और अष्टमेश ({_p_name(h_lord(8), 'hi')}) के अनुसार "
        "घर में पारंपरिक संस्कार और अनुशासन रहेगा। ससुराल पक्ष से व्यावहारिक और मर्यादित संबंध बनेंगे।"
    )
    family_en = (
        f"Guided by 2nd lord ({_p_name(h_lord(2), 'en')}) and 8th lord ({_p_name(h_lord(8), 'en')}), "
        "family life values tradition and steady boundaries, with practical in-law relations."
    )

    sec_siblings = {
        "key": "siblings",
        "title": _bilingual("भाई-बहन, मित्र और परिवार", "Siblings, Friends & Family"),
        "items": [
            _item("छोटे भाई-बहन (शुभ/तनाव)", "Younger Siblings", younger_sib_hi, younger_sib_en),
            _item("बड़े भाई-बहन और मित्र", "Elder Siblings & Friends", elder_sib_hi, elder_sib_en),
            _item("पारिवारिक माहौल व ससुराल", "Family & In-Laws", family_hi, family_en),
        ],
    }

    # ------------------------------------------------------------------
    # 4. बचपन, आदतें, खान-पान और पढ़ाई (Childhood, Habits, Taste & Study)
    # ------------------------------------------------------------------
    strongest_7 = max(("SU", "MO", "MA", "ME", "JU", "VE", "SA"), key=lambda x: eff_scores.get(x, 0.0))
    taste_hi, taste_en = _TASTE_BY_PLANET[strongest_7]

    if "RA" in h1_planets or "KE" in h1_planets or pmap["MO"]["house_whole"] in (6, 8, 12):
        habits_hi = (
            "बचपन में मन बहुत तेज़ दौड़ता है — कभी बहुत उत्सुक, तो कभी चुपचाप अपने खयालों में खो जाना। "
            "तय समय पर सोने-जागने और मोबाइल/स्क्रीन कम रखने से आदतें बहुत अच्छी सँवरती हैं।"
        )
        habits_en = (
            "Childhood mind runs fast — alternating between curiosity and quiet daydreaming. "
            "Fixed sleep routines and limited screen time greatly steady daily habits."
        )
    else:
        habits_hi = (
            "बचपन से जिज्ञासु, संवेदनशील और अपनी पसंद-नापसंद के पक्के रहते हैं। "
            "प्यार और प्रोत्साहन से कोई भी अच्छी आदत जल्दी सीख लेते हैं।"
        )
        habits_en = (
            "Naturally curious, sensitive, and clear about likes and dislikes; learns good habits "
            "quickly through encouragement."
        )

    ju_with_ke = pmap["JU"]["house_whole"] == pmap["KE"]["house_whole"]
    if me_weak or ju_with_ke or "RA" in h1_planets:
        study_hi = (
            "रटकर याद करने में परेशानी और पढ़ाई के बीच ध्यान भटकना स्वाभाविक हो सकता है। "
            "एक साथ लंबा पढ़ने की बजाय 20–25 मिनट के छोटे हिस्से बनाकर, बोलकर और लिखकर या चित्र/प्रैक्टिकल से "
            "सीखने पर समझ बहुत तेज़ बढ़ती है।"
        )
        study_en = (
            "Rote memorization and long sitting can cause distraction. Short 20–25 minute study blocks, "
            "reading aloud, writing notes, and visual/hands-on learning work far better."
        )
    else:
        study_hi = (
            "समझने की शक्ति और तर्क बुद्धि अच्छी है। नियमित अभ्यास से कठिन विषय भी आसानी से पकड़ में आ जाते हैं।"
        )
        study_en = (
            "Grasping power and analytical thinking are sound; regular practice masters tough subjects."
        )

    l5 = h_lord(5)
    d24_l5 = whole_sign_house(varga_sign(plons[l5], 24), d24_lagna)
    if l5 in ("ME", "SA", "RA") or d24_l5 in (1, 5, 10, 11):
        stream_hi = "कंप्यूटर/तकनीक, व्यावहारिक कौशल, वाणिज्य (Commerce), डिज़ाइन या डेटा/प्रबंधन के क्षेत्र उपयुक्त हैं।"
        stream_en = "Technology, practical skills, commerce, design, or operations/management fit well."
    else:
        stream_hi = "शिक्षा, कानून, चिकित्सा/सेवा, कला, संचार या प्रशासन से जुड़े विषय अच्छा फल देते हैं।"
        stream_en = "Teaching, law, healthcare, arts, communication, or administration fit well."

    sec_childhood = {
        "key": "childhood_study",
        "title": _bilingual("बचपन, आदतें, खान-पान और पढ़ाई", "Childhood, Habits, Taste & Study"),
        "items": [
            _item("बचपन का स्वभाव और आदतें", "Childhood & Habits", habits_hi, habits_en),
            _item("खान-पान और स्वाद की पसंद", "Food & Taste Preference", taste_hi, taste_en),
            _item("पढ़ाई की शैली और स्मरण शक्ति", "Learning & Memory", study_hi, study_en),
            _item("उपयुक्त विषय और क्षेत्र", "Suitable Study Streams", stream_hi, stream_en),
        ],
    }

    # ------------------------------------------------------------------
    # 5. स्वास्थ्य और आयुर्वेदिक प्रकृति (Health & Prakriti)
    # ------------------------------------------------------------------
    if lagna_tatva == "fire":
        prakriti_hi = "पित्त प्रधान प्रकृति — शरीर में गर्मी, तेज़ पाचन और फुर्ती अधिक रहती है। मसालेदार भोजन कम और पानी अधिक पिएँ।"
        prakriti_en = "Pitta-dominant constitution — high internal heat and energy; favor cooling foods and hydration."
    elif lagna_tatva == "air":
        prakriti_hi = "वात प्रधान प्रकृति — दिमाग तेज़ चलता है, पर अनियमित दिनचर्या से थकान, गैस या नींद में कमी हो सकती है। गरम व ताज़ा भोजन श्रेष्ठ है।"
        prakriti_en = "Vata-dominant constitution — active mind, sensitive to irregular meals/sleep; warm fresh meals help."
    elif lagna_tatva == "water":
        prakriti_hi = "कफ-जल प्रधान प्रकृति — संवेदनशील शरीर, मौसम बदलने पर जुकाम-गला या एलर्जी का ध्यान रखना चाहिए।"
        prakriti_en = "Kapha-water constitution — sensitive to seasonal colds, throat, or allergies."
    else:
        prakriti_hi = "पृथ्वी-कफ मिश्रित स्थिर प्रकृति — सहनशक्ति अच्छी है, बस आलस्य से बचने के लिए रोज़ व्यायाम ज़रूरी है।"
        prakriti_en = "Earth-Kapha steady constitution — good endurance; daily movement prevents sluggishness."

    mental_hi = (
        "मन थोड़ा भावुक और गहराई से सोचने वाला है; छोटी बातें दिल पर लग सकती हैं।"
        if mo_score < 55
        else "मन संतुलित और आशावादी है; मुश्किल समय में भी संभलने की अच्छी क्षमता है।"
    )
    mental_en = (
        "Emotionally sensitive and reflective; small remarks can linger, so calming routines help."
        if mo_score < 55
        else "Emotionally balanced and resilient, able to steady oneself under pressure."
    )

    sec_health = {
        "key": "health",
        "title": _bilingual("स्वास्थ्य और आयुर्वेदिक प्रकृति", "Health & Ayurvedic Prakriti"),
        "items": [
            _item("वात-पित्त-कफ प्रकृति", "Body Constitution", prakriti_hi, prakriti_en),
            _item("मन और भावनात्मक शांति", "Mental & Emotional Peace", mental_hi, mental_en),
        ],
    }

    # ------------------------------------------------------------------
    # 6. करियर, धन, घर-वाहन और विदेश योग (Career, Wealth & Property)
    # ------------------------------------------------------------------
    l10_score = eff_scores.get(h_lord(10), 50.0)
    l7_score = eff_scores.get(h_lord(7), 50.0)
    if l10_score >= l7_score:
        job_biz_hi = "नौकरी, विशेषज्ञ पद या संस्थागत काम में अधिक स्थिरता और सम्मान मिलेगा; अनुभव के बाद स्वतंत्र काम भी कर सकते हैं।"
        job_biz_en = "Structured career, specialist role, or institutional work offers steadier rise; independent work suits later."
    else:
        job_biz_hi = "व्यापार, साझेदारी, सलाहकार या स्वतंत्र काम में अधिक रुचि और लाभ के योग बनते हैं।"
        job_biz_en = "Business, consulting, partnerships, or independent enterprise offers strong scope."

    h4_good = l4_score >= 50 or eff_scores.get("VE", 50.0) >= 55
    prop_hi = (
        "अपने घर और वाहन का अच्छा सुख मिलेगा; जीवन के मध्य भाग तक अचल संपत्ति बनने के प्रबल योग हैं।"
        if h4_good
        else "घर व वाहन सुख मेहनत और धीरे-धीरे बचत से प्राप्त होगा; प्रॉपर्टी के कागज़ात हमेशा जाँचकर लें।"
    )
    prop_en = (
        "Good prospects for home and vehicle comfort, especially as career stabilizes."
        if h4_good
        else "Property and vehicles come through steady savings; always verify documents carefully."
    )

    h12_active = len(by_house[12]) > 0 or len(by_house[9]) > 0
    travel_hi = (
        "जन्मस्थान से दूर, दूसरे शहर या विदेश से जुड़े काम में अच्छी उन्नति के योग हैं।"
        if h12_active
        else "अपने ही क्षेत्र या देश में रहकर काम करना अधिक सुखद और लाभकारी रहेगा।"
    )
    travel_en = (
        "Strong potential for growth away from birthplace, in another city or abroad."
        if h12_active
        else "Working close to one's home region brings steady comfort and success."
    )

    sec_career = {
        "key": "career_wealth",
        "title": _bilingual("करियर, धन, घर-वाहन और यात्रा", "Career, Wealth, Property & Travel"),
        "items": [
            _item("नौकरी बनाम व्यापार", "Job vs Business", job_biz_hi, job_biz_en),
            _item("घर, ज़मीन और वाहन सुख", "Property & Vehicles", prop_hi, prop_en),
            _item("विदेश या बाहर सफलता", "Travel & Distant Growth", travel_hi, travel_en),
        ],
    }

    # ------------------------------------------------------------------
    # 7. विवाह, जीवनसाथी और संतान (Marriage, Spouse & Children)
    # ------------------------------------------------------------------
    d9_l7 = whole_sign_house(varga_sign(plons[h_lord(7)], 9), d9_lagna)
    manglik = bool(doshas.get("manglik", {}).get("present"))
    spouse_hi = (
        f"जीवनसाथी समझदार, व्यावहारिक और अपने परिवार का ध्यान रखने वाला होगा (नवांश सप्तमेश भाव {d9_l7})। "
        + ("कुंडली में मांगलिक योग है, इसलिए विवाह से पहले गुण व भाव मिलान कराना अच्छा रहेगा।" if manglik else "विवाह के बाद जीवन में स्थिरता और भाग्योदय के अच्छे संकेत हैं।")
    )
    spouse_en = (
        f"Spouse tends to be practical, thoughtful, and family-oriented (D9 7th lord in H{d9_l7}). "
        + ("Manglik placement suggests careful compatibility matching before marriage." if manglik else "Marriage brings steady grounding and shared progress.")
    )

    l5_score = eff_scores.get(l5, 50.0)
    ju_score = eff_scores.get("JU", 50.0)
    children_hi = (
        "संतान बुद्धिमान और अपने पैरों पर खड़े होने वाली होगी; संतान से स्नेह और सम्मान मिलेगा।"
        if (l5_score + ju_score) >= 100
        else "संतान के साथ धैर्य और मित्रवत व्यवहार रखने से रिश्ता बहुत सुंदर व सुखद बना रहेगा।"
    )
    children_en = (
        "Children tend to be intelligent and independent, bringing warmth and respect."
        if (l5_score + ju_score) >= 100
        else "Patient, friendly parenting nurtures a deeply supportive bond with children."
    )

    sec_marriage = {
        "key": "marriage_children",
        "title": _bilingual("विवाह, जीवनसाथी और संतान", "Marriage, Spouse & Children"),
        "items": [
            _item("जीवनसाथी और वैवाहिक सुख", "Spouse & Marriage", spouse_hi, spouse_en),
            _item("संतान योग और संबंध", "Children & Parenting", children_hi, children_en),
        ],
    }

    # ------------------------------------------------------------------
    # 8. नक्षत्र स्वभाव, शुभ बातें और सरल उपाय (Nakshatra, Lucky & Remedies)
    # ------------------------------------------------------------------
    gana_en = str(k.avakhada["gana"]["en"])
    paya_en = str(k.avakhada["paya"]["en"])
    gana_hi, gana_en_txt = _GANA_MEANING.get(gana_en, ("", ""))
    paya_hi, paya_en_txt = _PAYA_MEANING.get(paya_en, ("", ""))
    nak_name_hi = str(k.panchang["nakshatra"]["name"]["hi"])
    nak_name_en = str(k.panchang["nakshatra"]["name"]["en"])
    nak_hi = f"जन्म नक्षत्र {nak_name_hi} है। {gana_hi} {paya_hi}".strip()
    nak_en = f"Birth Nakshatra is {nak_name_en}. {gana_en_txt} {paya_en_txt}".strip()

    lk = _LUCKY_BY_LORD[lagnesh]
    lucky_hi = (
        f"शुभ दिन: {lk['day_hi']} · शुभ रंग: {lk['color_hi']} · "
        f"शुभ अंक: {lk['num']} · शुभ दिशा: {lk['dir_hi']} · मित्र ग्रह: {lk['friends_hi']}"
    )
    lucky_en = (
        f"Lucky Day: {lk['day_en']} · Colors: {lk['color_en']} · "
        f"Numbers: {lk['num']} · Direction: {lk['dir_en']} · Friendly Planets: {lk['friends_en']}"
    )

    ishta_hi = str(dev_ch["ishta_devata"]["deity"]["hi"])
    ishta_en = str(dev_ch["ishta_devata"]["deity"]["en"])
    remedy_parts_hi = [f"इष्ट देव: {ishta_hi} का नियमित स्मरण करें।"]
    remedy_parts_en = [f"Ishta Devata: Remember {ishta_en} with gratitude daily."]
    if me_weak:
        remedy_parts_hi.append("बुधवार को हरी मूंग/हरी सब्ज़ी दान करें, तुलसी का पत्ता लें और रोज़ 10 मिनट जोर से पढ़कर लिखने का अभ्यास करें।")
        remedy_parts_en.append("On Wednesdays, donate green moong/greens and practice 10 minutes of reading aloud plus writing.")
    if "RA" in h1_planets or mo_score < 50:
        remedy_parts_hi.append("सुबह उठते ही हल्का प्राणायाम करें, समय पर सोएँ और सोमवार को शिवजी को जल चढ़ाएँ।")
        remedy_parts_en.append("Practice light morning breathing (Pranayama), keep fixed sleep hours, and offer water on Mondays.")
    remedy_parts_hi.append("बड़ों का सम्मान और शांत दिनचर्या कुंडली के हर शुभ फल को कई गुना बढ़ाती है।")
    remedy_parts_en.append("Respecting elders and a calm daily routine multiplies every positive yoga in the chart.")

    sec_nak_lucky = {
        "key": "nakshatra_remedies",
        "title": _bilingual("नक्षत्र स्वभाव, शुभ बातें और सरल उपाय", "Nakshatra, Lucky Factors & Simple Remedies"),
        "items": [
            _item("नक्षत्र, गण और पाया का फल", "Nakshatra, Gana & Paya", nak_hi, nak_en),
            _item("शुभ दिन, रंग, अंक और दिशा", "Lucky Day, Color, Number & Direction", lucky_hi, lucky_en),
            _item("सरल दैनिक उपाय (बिना डर के)", "Simple Everyday Remedies", " ".join(remedy_parts_hi), " ".join(remedy_parts_en)),
        ],
    }

    return [
        sec_appearance,
        sec_parents,
        sec_siblings,
        sec_childhood,
        sec_health,
        sec_career,
        sec_marriage,
        sec_nak_lucky,
    ]
