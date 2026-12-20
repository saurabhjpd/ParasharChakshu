"""Professional astrologer-style year-on-year bilingual narrative generator (~450–550 words/year).

Produces grounded, non-fatalistic English and Hindi annual readings for every year in the
rolling -3y..+7y outlook (e.g. 2023–2033), directly driven by:
  - Active Vimshottari Mahadasha / Antardasha / Pratyantardasha lords
  - Mid-year Jupiter (Guru) and Saturn (Shani) transits (sign, house, BAV/SAV bindus)
  - Activated life domains
  - Ethical, optional Vedic & practical lifestyle remedies (Upaya) tailored to each year.

Strictly excludes medical diagnoses, death/lifespan predictions, and guaranteed financial claims.
"""

from __future__ import annotations

from typing import Any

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

_PLANET_INFO: dict[str, dict[str, str]] = {
    "SU": {
        "en": "Sun",
        "hi": "सूर्य",
        "theme_en": "identity, authority, leadership, self-respect, visibility, and vitality",
        "theme_hi": "आत्मविश्वास, नेतृत्व, मान-सम्मान, प्रशासनिक भूमिका, पिता से जुड़े विषय और ऊर्जा",
        "caution_en": "avoid rigidity, ego clashes with seniors, or overexerting your energy reserves",
        "caution_hi": "अहंकार, वरिष्ठों से टकराव और अत्यधिक भागदौड़ से बचना आवश्यक रहेगा",
        "remedy_en": "Offer water (Arghya) to the rising Sun in a copper vessel, practice consistent sleep-wake discipline, and keep promises to elders and mentors.",
        "remedy_hi": "प्रातः तांबे के लोटे से उगते सूर्य को अर्घ्य दें, नियमित दिनचर्या अपनाएँ और बड़ों व मार्गदर्शकों के प्रति सम्मान बनाए रखें।",
        "mantra_en": "Chant the Gayatri Mantra or 'Om Suryaya Namah' 11 times each morning for clarity.",
        "mantra_hi": "मानसिक स्पष्टता के लिए प्रतिदिन प्रातः ११ बार गायत्री मंत्र अथवा 'ॐ सूर्याय नमः' का शांत जाप करें।",
    },
    "MO": {
        "en": "Moon",
        "hi": "चन्द्र",
        "theme_en": "emotional balance, home, mother, inner peace, public rapport, and intuition",
        "theme_hi": "मन की स्थिरता, पारिवारिक सुख, माता से संबंध, संवेदनशीलता, अंतर्ज्ञान और जनसंपर्क",
        "caution_en": "guard against mood swings, overthinking, and making major commitments solely on momentary feelings",
        "caution_hi": "अधिक भावुकता, अनावश्यक चिंता और केवल क्षणिक भावना के आधार पर बड़े निर्णय लेने से बचें",
        "remedy_en": "Stay well hydrated, spend quiet time near water or nature, practice gentle pranayama in the evening, and support food or milk donation on Mondays.",
        "remedy_hi": "पर्याप्त जल पिएँ, संध्या समय प्राणायाम व ध्यान का अभ्यास करें, प्रकृति के सानिध्य में समय बिताएँ और सोमवार को अन्न या दूध का स्वैच्छिक दान करें।",
        "mantra_en": "Repeat 'Om Som Somaya Namah' 11 times calmly before sleep to steady the mind.",
        "mantra_hi": "मन की शांति के लिए रात्रि में विश्राम से पूर्व ११ बार 'ॐ सों सोमाय नमः' का स्मरण करें।",
    },
    "MA": {
        "en": "Mars",
        "hi": "मंगल",
        "theme_en": "courage, initiative, technical skill, physical drive, property, and decisive execution",
        "theme_hi": "साहस, पहल शक्ति, तकनीकी कौशल, कार्यक्षमता, भूमि-भवन से जुड़े प्रयास और निर्णायक क्रियान्वयन",
        "caution_en": "temper impatience, sharp speech, and rushed decisions in partnerships or financial commitments",
        "caution_hi": "जल्दबाजी, कठोर वाणी, क्रोध और बिना सोचे-समझे किए गए आर्थिक या साझेदारी निर्णयों पर नियंत्रण रखें",
        "remedy_en": "Channel energy into structured physical exercise, practice a 24-hour pause before replying to disputes, and offer voluntary seva or red lentil charity on Tuesdays.",
        "remedy_hi": "नियमित व्यायाम द्वारा ऊर्जा को सकारात्मक दिशा दें, विवादित संवाद में तुरंत प्रतिक्रिया देने से बचें और मंगलवार को मसूर की दाल अथवा सेवा कार्य का संकल्प लें।",
        "mantra_en": "Recite Hanuman Chalisa or 'Om Angarakaya Namah' on Tuesdays for grounded focus.",
        "mantra_hi": "स्थिर साहस और संयम के लिए मंगलवार को हनुमान चालीसा का पाठ या 'ॐ अङ्गारकाय नमः' का जाप करें।",
    },
    "ME": {
        "en": "Mercury",
        "hi": "बुध",
        "theme_en": "communication, writing, learning, analytics, trade, negotiations, and adaptability",
        "theme_hi": "संवाद कौशल, लेखन, अध्ययन, विश्लेषण, व्यापार, समझौते, तकनीकी दक्षता और अनुकूलनशीलता",
        "caution_en": "avoid scattered focus, verbal misunderstandings, and skipping fine-print review in contracts",
        "caution_hi": "ध्यान भटकने, संवाद की गलतफहमी और महत्वपूर्ण दस्तावेजों को बिना जांचे स्वीकार करने से बचें",
        "remedy_en": "Maintain a written weekly priority journal, double-check legal or business wording calmly, and support students with books or stationery on Wednesdays.",
        "remedy_hi": "सप्ताह की प्राथमिकताओं की लिखित सूची रखें, महत्वपूर्ण दस्तावेजों की शांत समीक्षा करें और बुधवार को विद्यार्थियों को पुस्तक या लेखन सामग्री भेंट करें।",
        "mantra_en": "Chant 'Om Budhaya Namah' 11 times on Wednesdays while focusing on clear, truthful speech.",
        "mantra_hi": "स्पष्ट बुद्धि व संवाद के लिए बुधवार को ११ बार 'ॐ बुधाय नमः' का जाप करें।",
    },
    "JU": {
        "en": "Jupiter",
        "hi": "गुरु",
        "theme_en": "wisdom, dharma, mentorship, higher learning, expansion, ethics, and long-term prosperity",
        "theme_hi": "ज्ञान, धर्म, मार्गदर्शन, उच्च शिक्षा, सकारात्मक विस्तार, नैतिक निर्णय और दीर्घकालिक समृद्धि",
        "caution_en": "avoid complacency, over-promising beyond realistic capacity, or neglecting practical details",
        "caution_hi": "अति-आत्मविश्वास, क्षमता से अधिक वादे करने और व्यावहारिक विवरणों की अनदेखी से बचें",
        "remedy_en": "Respect teachers and elders, read uplifting philosophical or skill-building texts weekly, and share knowledge or yellow food/dal charity on Thursdays.",
        "remedy_hi": "गुरुजनों व अनुभवी लोगों का मार्गदर्शन लें, प्रति सप्ताह ज्ञानवर्धक स्वाध्याय करें और गुरुवार को चना दाल या ज्ञान-दान का अभ्यास करें।",
        "mantra_en": "Chant 'Om Gurave Namah' 11 times on Thursdays to cultivate discernment and grace.",
        "mantra_hi": "विवेक और शुभ दृष्टि के लिए गुरुवार को ११ बार 'ॐ गुरवे नमः' का जाप करें।",
    },
    "VE": {
        "en": "Venus",
        "hi": "शुक्र",
        "theme_en": "relationships, harmony, aesthetics, creativity, comfort, diplomacy, and value creation",
        "theme_hi": "दांपत्य व संबंध सामंजस्य, कला, रचनात्मकता, सुख-सुविधा, कूटनीति और जीवन की गुणवत्ता",
        "caution_en": "steer clear of impulsive luxury spending, people-pleasing at your own cost, or avoidance of honest dialogue",
        "caution_hi": "अनावश्यक विलासितापूर्ण व्यय, दिखावे और संबंधों में स्पष्ट संवाद टालने की प्रवृत्ति से बचें",
        "remedy_en": "Keep living and working spaces clean and harmonious, budget discretionary spending thoughtfully, and cultivate gratitude and fairness toward loved ones on Fridays.",
        "remedy_hi": "अपने निवास व कार्यस्थल को स्वच्छ व सुंदर रखें, खर्चों का संतुलित बजट बनाएँ और शुक्रवार को संबंधों में कृतज्ञता व सौहार्द को प्राथमिकता दें।",
        "mantra_en": "Repeat 'Om Shukraya Namah' 11 times on Fridays for balanced refinement.",
        "mantra_hi": "संतुलित सौहार्द के लिए शुक्रवार को ११ बार 'ॐ शुक्राय नमः' का शांत जाप करें।",
    },
    "SA": {
        "en": "Saturn",
        "hi": "शनि",
        "theme_en": "discipline, patience, responsibility, structural foundations, karma, and enduring achievement",
        "theme_hi": "अनुशासन, धैर्य, उत्तरदायित्व, स्थायी आधार, कर्मनिष्ठा, परिश्रम और दीर्घकालिक सफलता",
        "caution_en": "resist pessimism, isolation, or shortcuts; steady incremental effort outperforms haste here",
        "caution_hi": "निराशा, एकाकीपन और शॉर्टकट की प्रवृत्ति से बचें; इस समय निरंतर व धैर्यपूर्ण प्रयास ही सर्वोत्तम फल देता है",
        "remedy_en": "Build predictable routines, honor every commitment on time, show kindness to workers and elders, and contribute voluntary service or sesame/blanket charity on Saturdays.",
        "remedy_hi": "समय की पाबंदी और नियमित कार्यशैली अपनाएँ, परिश्रमी लोगों व वृद्धों के प्रति सहानुभूति रखें और शनिवार को सेवा अथवा तिल-कंबल आदि का स्वैच्छिक दान करें।",
        "mantra_en": "Chant 'Om Sham Shanicharaya Namah' 11 times on Saturdays to build calm endurance.",
        "mantra_hi": "धैर्य और मानसिक दृढ़ता के लिए शनिवार को ११ बार 'ॐ शं शनैश्चराय नमः' का जाप करें।",
    },
    "RA": {
        "en": "Rahu",
        "hi": "राहु",
        "theme_en": "ambition, innovation, foreign connections, unconventional paths, and rapid reinvention",
        "theme_hi": "महत्वाकांक्षा, नवाचार, विदेश संपर्क, तकनीक, अपरंपरागत अवसर और जीवन में तेज़ बदलाव",
        "caution_en": "guard against restless illusions, speculative overreach, and chasing hype over verifiable substance",
        "caution_hi": "भ्रम, जल्दबाजी में अत्यधिक जोखिम, अफवाहों और केवल बाहरी चमक के पीछे भागने से बचें",
        "remedy_en": "Verify every major fact with a trusted advisor before committing, reduce screen/information overload, and practice grounding service or cleanliness habits.",
        "remedy_hi": "किसी भी बड़े निर्णय से पहले विश्वसनीय सलाहकार से तथ्यों की पुष्टि करें, अनावश्यक सूचना-प्रवाह कम करें और स्वच्छता व सेवा भाव को अपनाएँ।",
        "mantra_en": "Meditate with slow breathing and repeat 'Om Rahave Namah' 11 times at dusk for discernment.",
        "mantra_hi": "विवेक और मानसिक स्थिरता के लिए संध्या समय शांत श्वास के साथ ११ बार 'ॐ राहवे नमः' का जाप करें।",
    },
    "KE": {
        "en": "Ketu",
        "hi": "केतु",
        "theme_en": "introspection, research, spiritual depth, simplification, detachment, and quiet mastery",
        "theme_hi": "आत्मचिंतन, गहन शोध, आध्यात्मिक परिपक्वता, सरलता, वैराग्य और शांत विशेषज्ञता",
        "caution_en": "avoid unnecessary withdrawal, vagueness in practical duties, or neglecting clear communication",
        "caution_hi": "अत्यधिक अलगाव, व्यावहारिक दायित्वों की उपेक्षा और संवाद में अस्पष्टता से बचें",
        "remedy_en": "Pair quiet reflection or journaling with concrete daily checklists, stay connected with caring mentors, and offer silent acts of compassion or animal care.",
        "remedy_hi": "ध्यान व चिंतन के साथ दैनिक व्यावहारिक कार्यों की स्पष्ट सूची बनाएँ, शुभचिंतकों से जुड़े रहें और मूक जीवों की सेवा व करुणा का अभ्यास करें।",
        "mantra_en": "Chant 'Om Ketave Namah' 11 times quietly on Tuesdays or Saturdays for inner clarity.",
        "mantra_hi": "आंतरिक स्पष्टता के लिए मंगलवार या शनिवार को शांत मन से ११ बार 'ॐ केतवे नमः' का जाप करें।",
    },
}

_HOUSE_THEME_EN: dict[int, str] = {
    1: "personal direction, vitality, self-presentation, and new beginnings",
    2: "family values, accumulated savings, voice, and material stability",
    3: "initiative, short journeys, siblings, writing, and skillful effort",
    4: "home environment, emotional peace, property, and foundational security",
    5: "creative expression, education, strategic judgment, and children",
    6: "daily routines, problem-solving, service, resilience, and workplace discipline",
    7: "marriage, committed partnerships, public dealings, and mutual balance",
    8: "deep transformation, research, shared finances, and inner resilience",
    9: "higher wisdom, mentors, dharma, long journeys, and fortunate guidance",
    10: "career stature, professional visibility, leadership, and civic duty",
    11: "gains, long-term aspirations, networks, friendships, and collective growth",
    12: "reflection, retreats, foreign links, letting go, and spiritual renewal",
}

_HOUSE_THEME_HI: dict[int, str] = {
    1: "व्यक्तिगत दिशा, ऊर्जा, आत्म-छवि और नई शुरुआत",
    2: "पारिवारिक मूल्य, संचित धन, वाणी और आर्थिक स्थिरता",
    3: "साहसिक पहल, छोटी यात्राएँ, भाई-बहन, लेखन और कौशल विकास",
    4: "गृह-सुख, मानसिक शांति, संपत्ति और जीवन की मूलभूत सुरक्षा",
    5: "रचनात्मकता, शिक्षा, विवेकपूर्ण निर्णय और संतान से जुड़े विषय",
    6: "दैनिक दिनचर्या, समाधान-कौशल, सेवा, प्रतिरोधक क्षमता और कार्यस्थल अनुशासन",
    7: "दांपत्य, साझेदारी, सार्वजनिक व्यवहार और पारस्परिक संतुलन",
    8: "गहन रूपांतरण, शोध, साझा संसाधन और आंतरिक धैर्य",
    9: "उच्च ज्ञान, गुरुजन, धर्म, लंबी यात्राएँ और शुभ मार्गदर्शन",
    10: "करियर की प्रतिष्ठा, कार्यक्षेत्र में दृश्यता, नेतृत्व और उत्तरदायित्व",
    11: "लाभ, दीर्घकालिक लक्ष्य, संपर्क सूत्र, मित्रता और सामूहिक प्रगति",
    12: "आत्ममंथन, विश्राम, विदेश संपर्क, अनावश्यक भार त्यागना और आध्यात्मिक नवजागरण",
}

_DOM_EN = {
    "career": "career and public responsibility",
    "wealth": "financial stewardship and wealth",
    "relationships": "relationships and family harmony",
    "education": "learning, research, and mental growth",
    "health": "energy balance and lifestyle care",
}
_DOM_HI = {
    "career": "करियर और सार्वजनिक उत्तरदायित्व",
    "wealth": "आर्थिक प्रबंधन और धन-संपदा",
    "relationships": "संबंध और पारिवारिक सामंजस्य",
    "education": "शिक्षा, शोध और बौद्धिक विकास",
    "health": "ऊर्जा संतुलन और दिनचर्या देखभाल",
}


def _bav_tone_en(bav: int) -> str:
    if bav >= 5:
        return f"strong Ashtakavarga support ({bav} bindus), enabling smoother results"
    if bav == 4:
        return f"balanced Ashtakavarga support ({bav} bindus), rewarding consistent effort"
    return f"modest Ashtakavarga support ({bav} bindus), asking for patience and careful pacing"


def _bav_tone_hi(bav: int) -> str:
    if bav >= 5:
        return f"उत्तम अष्टकवर्ग बल ({bav} बिंदु), जिससे सकारात्मक परिणाम सहजता से मिलते हैं"
    if bav == 4:
        return f"संतुलित अष्टकवर्ग बल ({bav} बिंदु), जो निरंतर प्रयास से शुभ फल देता है"
    return f"सामान्य से कम अष्टकवर्ग बल ({bav} बिंदु), जहाँ धैर्य और योजनाबद्ध गति आवश्यक है"


def build_yearly_narrative(
    entry: dict[str, Any],
    *,
    current_year: int,
) -> dict[str, Any]:
    """Build ~450–550 word professional EN & HI annual reading + actionable Upaya solutions."""
    yr = int(entry["year"])
    md = str(entry.get("md", "JU"))
    ad = str(entry.get("ad", "ME"))
    pd = str(entry.get("pd", "JU"))
    ju_s = int(entry.get("ju_sign", 1))
    ju_h = int(entry.get("ju_house", 1))
    ju_bav = int(entry.get("ju_bav", 4))
    ju_sav = int(entry.get("ju_sav", 28))
    sa_s = int(entry.get("sa_sign", 1))
    sa_h = int(entry.get("sa_house", 1))
    sa_bav = int(entry.get("sa_bav", 4))
    sa_sav = int(entry.get("sa_sav", 28))
    doms = [str(d) for d in (entry.get("activated_domains") or ["career"])]

    pi_md = _PLANET_INFO.get(md, _PLANET_INFO["JU"])
    pi_ad = _PLANET_INFO.get(ad, _PLANET_INFO["ME"])
    pi_pd = _PLANET_INFO.get(pd, _PLANET_INFO["SU"])

    if yr == current_year:
        phase_en, phase_hi = "Current Focus Year", "वर्तमान मुख्य वर्ष"
    elif yr < current_year:
        phase_en, phase_hi = "Retrospective Year (Review)", "गत वर्ष (समीक्षा)"
    else:
        phase_en, phase_hi = "Upcoming Year (Planning)", "आगामी वर्ष (योजना)"

    dom_list_en = ", ".join(_DOM_EN.get(d, d) for d in doms)
    dom_list_hi = ", ".join(_DOM_HI.get(d, d) for d in doms)

    en_text = (
        f"Overview for {yr} ({phase_en}): From a classical Parashari viewpoint, {yr} is shaped by the "
        f"combined unfolding of the {pi_md['en']} Mahadasha, {pi_ad['en']} Antardasha, and {pi_pd['en']} "
        f"Pratyantardasha, framed by Jupiter transiting {_SIGN_EN[ju_s - 1]} (House {ju_h}) and Saturn "
        f"transiting {_SIGN_EN[sa_s - 1]} (House {sa_h}). Taken together, these influences form a clear "
        f"directional theme rather than fixed destiny, highlighting {dom_list_en}. Read past years as "
        f"reflective milestones showing how your chart responded to these lords, and future years as "
        f"practical planning windows where conscious choices amplify strengths and cushion challenges.\n\n"
        f"Dasha Influence ({pi_md['en']} / {pi_ad['en']} / {pi_pd['en']}): The Mahadasha lord {pi_md['en']} "
        f"sets the broader multi-year backdrop around {pi_md['theme_en']}. Within that canvas, the "
        f"Antardasha lord {pi_ad['en']} directly activates {pi_ad['theme_en']}, giving {yr} its distinct "
        f"flavour and day-to-day priorities. Around the midpoint of the year, the finer Pratyantardasha "
        f"of {pi_pd['en']} colours decision timing through {pi_pd['theme_en']}. When you align your "
        f"schedules, skill investments, and key conversations with these three planetary themes, progress "
        f"tends to feel natural and well supported. Conversely, pushing against the grain by neglecting "
        f"balance can trigger friction: specifically, {pi_md['caution_en']}, and {pi_ad['caution_en']}.\n\n"
        f"Jupiter Transit — Opportunity & Growth ({_SIGN_EN[ju_s - 1]}, House {ju_h}): Mid-year Jupiter "
        f"moves through your House {ju_h}, shedding protective light upon {_HOUSE_THEME_EN[ju_h]}. With "
        f"{_bav_tone_en(ju_bav)} and a Sarvashtakavarga total of {ju_sav} bindus in that sign, this "
        f"transit acts as your primary window for constructive expansion, wise counsel, and timely "
        f"encouragement. Focus your proactive initiatives—learning, mentorship, long-term commitments, or "
        f"strategic collaborations—on the themes of House {ju_h}. Keep expectations realistic and grounded "
        f"in documented preparation so opportunities translate into durable value rather than temporary "
        f"enthusiasm.\n\n"
        f"Saturn Transit — Structure & Discipline ({_SIGN_EN[sa_s - 1]}, House {sa_h}): Simultaneously, "
        f"Saturn travels through your House {sa_h}, asking for maturity, patience, and solid foundations "
        f"in {_HOUSE_THEME_EN[sa_h]}. It carries {_bav_tone_en(sa_bav)} (sign SAV {sa_sav} bindus). "
        f"Saturn never denies honest, sustained effort; it simply trims away shortcuts and encourages "
        f"cleaner systems. Review your obligations in House {sa_h} quarterly, pace your workload carefully, "
        f"and treat any temporary delay as an invitation to strengthen quality and reliability.\n\n"
        f"Recommended Solutions & Practical Upaya for {yr}: (1) Primary {pi_md['en']} alignment: "
        f"{pi_md['remedy_en']} {pi_md['mantra_en']} (2) Supporting {pi_ad['en']} balance: "
        f"{pi_ad['remedy_en']} (3) Saturn discipline habit: {pi_ad['mantra_en']} Keep all traditional "
        f"remedies optional, calm, and service-oriented. Paired with clear planning, ethical conduct, and "
        f"steady self-care, {yr} offers meaningful room for grounded growth and lasting composure. "
        f"(Interpretive guidance based on Parashari principles; not a medical, legal, or financial guarantee.)"
    )

    hi_text = (
        f"वर्ष {yr} का समग्र दृष्टिकोण ({phase_hi}): पारंपरिक पाराशरी ज्योतिष के अनुसार यह वर्ष "
        f"{pi_md['hi']} की महादशा, {pi_ad['hi']} की अंतर्दशा तथा {pi_pd['hi']} की प्रत्यंतर्दशा के "
        f"संयुक्त प्रभाव में गतिमान रहेगा। इसके साथ ही गुरु का {_SIGN_HI[ju_s - 1]} राशि (भाव {ju_h}) में "
        f"तथा शनि का {_SIGN_HI[sa_s - 1]} राशि (भाव {sa_h}) में गोचर इस वर्ष की प्रमुख दिशा तय करता है। "
        f"ये योग किसी अटल भाग्य का नहीं, बल्कि संभावित प्रवृत्तियों का संकेत देते हैं, जिनमें विशेष रूप से "
        f"{dom_list_hi} सक्रिय रहेंगे। गत वर्षों को आत्मनिरीक्षण और अनुभव की समीक्षा के रूप में देखें, तथा "
        f"आगामी वर्षों को सुनियोजित कर्म और समझदारी भरे निर्णयों के अवसर के रूप में अपनाएँ।\n\n"
        f"दशा प्रभाव ({pi_md['hi']} / {pi_ad['hi']} / {pi_pd['hi']}): महादशा स्वामी {pi_md['hi']} "
        f"दीर्घकालिक पृष्ठभूमि के रूप में {pi_md['theme_hi']} को प्रमुखता देते हैं। इसके भीतर अंतर्दशा स्वामी "
        f"{pi_ad['hi']} सीधे तौर पर {pi_ad['theme_hi']} को सक्रिय करते हुए इस वर्ष की वास्तविक प्राथमिकताएँ "
        f"तय करते हैं। वर्ष के मध्य भाग में प्रत्यंतर्दशा स्वामी {pi_pd['hi']} आपके निर्णयों व संवाद में "
        f"{pi_pd['theme_hi']} का रंग जोड़ते हैं। जब आप अपनी ऊर्जा और समय को इन विषयों के अनुरूप ढालते हैं, "
        f"तो कार्य सहजता से आगे बढ़ते हैं। इसके विपरीत सावधानी के रूप में {pi_md['caution_hi']}, और साथ ही "
        f"{pi_ad['caution_hi']}।\n\n"
        f"गुरु गोचर — अवसर व विस्तार ({_SIGN_HI[ju_s - 1]} राशि, भाव {ju_h}): वर्ष के मध्य में देवगुरु "
        f"बृहस्पति आपके भाव {ju_h} से गोचर कर {_HOUSE_THEME_HI[ju_h]} पर शुभ दृष्टि व संरक्षण प्रदान करते हैं। "
        f"यहाँ {_bav_tone_hi(ju_bav)} तथा इस राशि का सर्वाष्टकवर्ग बल {ju_sav} बिंदु है। यह भाव शिक्षा, "
        f"सकारात्मक विस्तार, वरिष्ठों के मार्गदर्शन और नई संभावनाओं के लिए वर्ष की मुख्य खिड़की बनता है। "
        f"अपनी रचनात्मक पहल, अध्ययन व दीर्घकालिक योजनाओं को इन्हीं विषयों पर केंद्रित रखें ताकि अवसर स्थायी "
        f"उपलब्धि में परिवर्तित हो सकें।\n\n"
        f"शनि गोचर — अनुशासन व स्थायित्व ({_SIGN_HI[sa_s - 1]} राशि, भाव {sa_h}): इसी समय शनिदेव आपके "
        f"भाव {sa_h} में संचरण करते हुए {_HOUSE_THEME_HI[sa_h]} में परिपक्वता, धैर्य और मजबूत आधार बनाने "
        f"की अपेक्षा रखते हैं। यहाँ {_bav_tone_hi(sa_bav)} (सर्वाष्टकवर्ग {sa_sav} बिंदु) है। शनि ईमानदार "
        f"परिश्रम का फल कभी नहीं रोकते; वे केवल शॉर्टकट हटाकर कार्यप्रणाली को सुदृढ़ बनाते हैं। प्रत्येक तिमाही "
        f"में इस भाव से जुड़े दायित्वों की शांति से समीक्षा करें और किसी भी विलंब को अपनी गुणवत्ता सुधारने के "
        f"अवसर के रूप में लें।\n\n"
        f"वर्ष {yr} के लिए व्यावहारिक समाधान एवं उपाय (उपाय पूर्णतः स्वैच्छिक व सेवा-भाव आधारित हैं): "
        f"(१) प्रमुख {pi_md['hi']} संतुलन: {pi_md['remedy_hi']} {pi_md['mantra_hi']} "
        f"(२) सहायक {pi_ad['hi']} सामंजस्य: {pi_ad['remedy_hi']} "
        f"(३) संयम व स्पष्टता अभ्यास: {pi_ad['mantra_hi']} भय या महंगे रत्नों के दबाव के बिना, नियमित "
        f"दिनचर्या, नैतिक आचरण और शांत सेवा के साथ यह वर्ष सार्थक प्रगति और आंतरिक संतुलन दे सकता है। "
        f"(यह पाराशरी सिद्धांतों पर आधारित व्याख्यात्मक मार्गदर्शन है; चिकित्सा, कानूनी या वित्तीय गारंटी नहीं।)"
    )

    return {
        "phase": "current" if yr == current_year else ("past" if yr < current_year else "upcoming"),
        "narrative": {"en": en_text, "hi": hi_text},
        "solutions": {
            "en": [pi_md["remedy_en"], pi_md["mantra_en"], pi_ad["remedy_en"]],
            "hi": [pi_md["remedy_hi"], pi_md["mantra_hi"], pi_ad["remedy_hi"]],
        },
        "word_count_en": len(en_text.split()),
        "word_count_hi": len(hi_text.split()),
    }


def enrich_yearly_outlook_with_narratives(
    yearly_outlook: list[dict[str, Any]],
    *,
    current_year: int,
) -> list[dict[str, Any]]:
    """Attach ~500-word EN/HI narrative and tailored Upaya solutions to every annual entry."""
    enriched: list[dict[str, Any]] = []
    for entry in yearly_outlook:
        copy = dict(entry)
        copy.update(build_yearly_narrative(entry, current_year=current_year))
        enriched.append(copy)
    return enriched
