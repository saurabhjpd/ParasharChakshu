"""Concise, plain-spoken, astrologer-style year-on-year readings (~170–220 words/year, EN & HI).

Directly tied to each year's active Vimshottari MD/AD/PD, Jupiter/Saturn transits
(sign, house, BAV/SAV), and activated domains. Short, concrete, human language —
no filler, no fatalism, no medical/death/financial guarantees.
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

_PLANET: dict[str, dict[str, str]] = {
    "SU": {
        "en": "Sun",
        "hi": "सूर्य",
        "focus_en": "career authority, seniors, father, and confidence",
        "focus_hi": "नौकरी-प्रतिष्ठा, वरिष्ठों से संबंध, पिता और आत्मविश्वास",
        "watch_en": "ego clashes with bosses or taking on too much alone",
        "watch_hi": "वरिष्ठों से अहंकार का टकराव और हर काम अकेले करने का दबाव",
        "fix_en": "Offer water to the rising Sun and keep a fixed sleep schedule.",
        "fix_hi": "सुबह उगते सूर्य को जल चढ़ाएँ और सोने-जागने का समय तय रखें।",
    },
    "MO": {
        "en": "Moon",
        "hi": "चन्द्र",
        "focus_en": "peace of mind, home, mother, and close relationships",
        "focus_hi": "मन की शांति, घर-परिवार, माता और करीबी रिश्ते",
        "watch_en": "overthinking and deciding big matters while stressed or upset",
        "watch_hi": "ज्यादा सोचना और तनाव या भावुकता में बड़े फैसले लेना",
        "fix_en": "Walk quietly every evening, drink enough water, and donate food or milk on Mondays.",
        "fix_hi": "शाम को शांत टहलें, पर्याप्त पानी पिएँ और सोमवार को भोजन या दूध का दान करें।",
    },
    "MA": {
        "en": "Mars",
        "hi": "मंगल",
        "focus_en": "action, courage, property, technical work, and bold moves",
        "focus_hi": "साहस, नई पहल, प्रॉपर्टी, तकनीकी काम और ठोस फैसले",
        "watch_en": "hasty reactions, sharp words, and rushing into risky deals",
        "watch_hi": "जल्दबाजी, तीखे शब्द और जोखिम भरे सौदों में हड़बड़ी",
        "fix_en": "Exercise daily to burn excess stress; wait 24 hours before answering arguments.",
        "fix_hi": "तनाव घटाने के लिए रोज व्यायाम करें और बहस का जवाब २४ घंटे रुककर दें।",
    },
    "ME": {
        "en": "Mercury",
        "hi": "बुध",
        "focus_en": "work communication, learning, writing, business, and agreements",
        "focus_hi": "कामकाज की बातचीत, पढ़ाई, लेखन, व्यापार और समझौते",
        "watch_en": "misunderstandings, scattered focus, and signing without reading fine print",
        "watch_hi": "गलतफहमी, ध्यान भटकना और बिना पढ़े कागजों पर हस्ताक्षर करना",
        "fix_en": "Put key commitments in writing and help a student with books on Wednesdays.",
        "fix_hi": "जरूरी बातें लिखकर तय करें और बुधवार को किसी विद्यार्थी को किताब या कॉपी दें।",
    },
    "JU": {
        "en": "Jupiter",
        "hi": "गुरु",
        "focus_en": "growth, learning, mentors, children, and long-term plans",
        "focus_hi": "तरक्की, पढ़ाई, बड़ों की सलाह, संतान और लंबी योजनाएँ",
        "watch_en": "overconfidence, promising more than you can deliver, or ignoring details",
        "watch_hi": "अति-आत्मविश्वास, क्षमता से ज्यादा वादे और छोटे विवरण छोड़ देना",
        "fix_en": "Take advice from a trusted elder and share yellow dal or help a teacher on Thursdays.",
        "fix_hi": "अनुभवी बड़े की सलाह लें और गुरुवार को चना दाल का दान या किसी शिक्षक की मदद करें।",
    },
    "VE": {
        "en": "Venus",
        "hi": "शुक्र",
        "focus_en": "marriage, partnerships, comfort, creativity, and money flow",
        "focus_hi": "शादी-संबंध, साझेदारी, सुख-सुविधा, रचनात्मक काम और धन का प्रवाह",
        "watch_en": "impulse spending and avoiding honest talks with loved ones",
        "watch_hi": "बिना सोचे खर्च करना और अपनों से जरूरी बातचीत टालना",
        "fix_en": "Set a monthly spending limit and keep home/desk neat; speak kindly on Fridays.",
        "fix_hi": "मासिक खर्च की सीमा तय करें, घर-टेबल साफ रखें और शुक्रवार को मधुर व्यवहार रखें।",
    },
    "SA": {
        "en": "Saturn",
        "hi": "शनि",
        "focus_en": "hard work, patience, responsibility, and stable foundations",
        "focus_hi": "मेहनत, धैर्य, जिम्मेदारी और मजबूत भविष्य की नींव",
        "watch_en": "slow progress feeling discouraging, burnout, or cutting corners",
        "watch_hi": "धीमी प्रगति से निराश होना, थकान और काम में शॉर्टकट लेना",
        "fix_en": "Finish one priority task early each day and help elders or workers on Saturdays.",
        "fix_hi": "रोज सुबह सबसे जरूरी काम पहले पूरा करें और शनिवार को बुजुर्गों या कामगारों की मदद करें।",
    },
    "RA": {
        "en": "Rahu",
        "hi": "राहु",
        "focus_en": "big ambition, new technology, foreign links, and sudden changes",
        "focus_hi": "बड़ी महत्वाकांक्षा, नई तकनीक, विदेश से जुड़े काम और अचानक बदलाव",
        "watch_en": "chasing hype, confusion, or trusting unverified offers",
        "watch_hi": "देखा-देखी में फैसला, भ्रम और बिना जांच के प्रस्तावों पर भरोसा",
        "fix_en": "Fact-check every big offer with two people you trust; cut late-night screen time.",
        "fix_hi": "हर बड़े प्रस्ताव की दो भरोसेमंद लोगों से जांच करें और देर रात मोबाइल कम चलाएँ।",
    },
    "KE": {
        "en": "Ketu",
        "hi": "केतु",
        "focus_en": "quiet focus, research, inner clarity, and letting go of clutter",
        "focus_hi": "शांत एकाग्रता, शोध, मन की स्पष्टता और फालतू उलझन छोड़ना",
        "watch_en": "pulling away too much or leaving routine tasks unfinished",
        "watch_hi": "लोगों से जरूरत से ज्यादा कटना और रोज के काम अधूरे छोड़ देना",
        "fix_en": "Use a simple daily checklist and spend 10 quiet minutes breathing or praying.",
        "fix_hi": "रोज ३ जरूरी कामों की छोटी सूची बनाएँ और १० मिनट शांत बैठकर ध्यान करें।",
    },
}

_HOUSE_EN: dict[int, str] = {
    1: "your energy, image, and personal decisions",
    2: "family, savings, and income",
    3: "effort, siblings, short trips, and skills",
    4: "home, mother, property, and peace of mind",
    5: "children, studies, creativity, and smart planning",
    6: "job routine, debts, and daily health habits",
    7: "marriage, spouse, and business partnerships",
    8: "sudden changes, joint finances, and research",
    9: "luck, travel, mentors, and higher learning",
    10: "career status, promotions, and public work",
    11: "gains, friends, networks, and goals",
    12: "expenses, rest, foreign links, and letting go",
}
_HOUSE_HI: dict[int, str] = {
    1: "आपकी ऊर्जा, छवि और निजी फैसले",
    2: "परिवार, बचत और आमदनी",
    3: "मेहनत, भाई-बहन, छोटी यात्राएँ और कौशल",
    4: "घर, माता, प्रॉपर्टी और मन की शांति",
    5: "संतान, पढ़ाई, रचनात्मकता और सही योजना",
    6: "नौकरी की दिनचर्या, कर्ज और स्वास्थ्य की आदतें",
    7: "शादी, जीवनसाथी और साझेदारी",
    8: "अचानक बदलाव, साझा पैसा और शोध",
    9: "भाग्य, यात्रा, बड़ों का साथ और उच्च शिक्षा",
    10: "करियर की तरक्की, पद और नाम",
    11: "लाभ, दोस्त, संपर्क और बड़े लक्ष्य",
    12: "खर्च, आराम, विदेश से जुड़े काम और अनावश्यक बोझ छोड़ना",
}


def build_yearly_narrative(
    entry: dict[str, Any],
    *,
    current_year: int,
) -> dict[str, Any]:
    """Build a crisp, concrete ~170–220 word EN & HI reading + 2–3 practical solutions."""
    yr = int(entry["year"])
    md = str(entry.get("md", "JU"))
    ad = str(entry.get("ad", "ME"))
    pd = str(entry.get("pd", "JU"))
    ju_s = int(entry.get("ju_sign", 1))
    ju_h = int(entry.get("ju_house", 1))
    ju_bav = int(entry.get("ju_bav", 4))
    sa_s = int(entry.get("sa_sign", 1))
    sa_h = int(entry.get("sa_house", 1))
    sa_bav = int(entry.get("sa_bav", 4))

    p_md = _PLANET.get(md, _PLANET["JU"])
    p_ad = _PLANET.get(ad, _PLANET["ME"])
    p_pd = _PLANET.get(pd, _PLANET["SU"])

    if yr == current_year:
        tag_en, tag_hi = "this year", "इस साल"
        phase = "current"
    elif yr < current_year:
        tag_en, tag_hi = f"in {yr} (past review)", f"{yr} (बीता हुआ साल)"
        phase = "past"
    else:
        tag_en, tag_hi = f"in {yr}", f"{yr} में"
        phase = "upcoming"

    ju_tone_en = (
        "strong support" if ju_bav >= 5 else ("steady help" if ju_bav == 4 else "slow results")
    )
    ju_tone_hi = "अच्छा सहयोग" if ju_bav >= 5 else ("सामान्य सहयोग" if ju_bav == 4 else "धीमा परिणाम")
    sa_tone_en = (
        "rewarding steady work"
        if sa_bav >= 5
        else ("asking for patience" if sa_bav == 4 else "testing your discipline")
    )
    sa_tone_hi = (
        "लगातार मेहनत का अच्छा फल"
        if sa_bav >= 5
        else ("धैर्य की जरूरत" if sa_bav == 4 else "कड़े अनुशासन की परीक्षा")
    )

    if pd == md:
        pd_line_en = f"Because {p_pd['en']} repeats as your sub-period, those same {p_md['en']} priorities feel doubly clear."
        pd_line_hi = f"चूंकि {p_pd['hi']} ही प्रत्यंतर में भी है, इसलिए {p_md['hi']} से जुड़े विषय और स्पष्ट होकर सामने आएंगे।"
    elif pd == ad:
        pd_line_en = f"Because {p_pd['en']} repeats in the sub-period, {p_ad['en']} themes dominate day-to-day choices."
        pd_line_hi = f"चूंकि {p_pd['hi']} ही प्रत्यंतर में भी है, इसलिए रोजमर्रा के निर्णयों में {p_ad['hi']} का प्रभाव सबसे ज्यादा रहेगा।"
    else:
        pd_line_en = f"Expect the clearest movement around decisions tied to {p_pd['focus_en']}."
        pd_line_hi = f"साल के बीच के फैसलों में {p_pd['focus_hi']} की झलक साफ दिखेगी।"

    en_text = (
        f"Main theme for {tag_en} ({p_md['en']}–{p_ad['en']}–{p_pd['en']}): "
        f"Your energy centres on {p_ad['focus_en']}, inside a bigger {p_md['en']} phase about {p_md['focus_en']}. "
        f"{pd_line_en}\n\n"
        f"What helps: Jupiter in {_SIGN_EN[ju_s - 1]} (House {ju_h}, BAV {ju_bav}) brings {ju_tone_en} to "
        f"{_HOUSE_EN[ju_h]}. Use this window for practical steps—learning, good advice, and planned moves "
        f"in that area will pay off better than chasing quick wins.\n\n"
        f"What to watch: Saturn in {_SIGN_EN[sa_s - 1]} (House {sa_h}, BAV {sa_bav}) is {sa_tone_en} in "
        f"{_HOUSE_EN[sa_h]}. Stay alert for {p_ad['watch_en']}. Do not rush commitments or let pressure build silently.\n\n"
        f"What to do: {p_md['fix_en']} {p_ad['fix_en']} Review your main goal every three months and drop "
        f"one distraction that drains time or money."
    )

    hi_text = (
        f"{tag_hi} का मुख्य हाल ({p_md['hi']}–{p_ad['hi']}–{p_pd['hi']}): "
        f"इस समय आपका पूरा ध्यान {p_ad['focus_hi']} पर रहेगा, जबकि बड़ी पृष्ठभूमि {p_md['hi']} की "
        f"({p_md['focus_hi']}) है। {pd_line_hi}\n\n"
        f"कहाँ से मदद मिलेगी: {_SIGN_HI[ju_s - 1]} राशि (भाव {ju_h}, BAV {ju_bav}) में गुरु "
        f"{_HOUSE_HI[ju_h]} में {ju_tone_hi} दे रहे हैं। इस विषय में पढ़ाई, सही सलाह और सोच-समझकर "
        f"उठाए गए कदम जल्दबाजी के मुकाबले बेहतर नतीजे देंगे।\n\n"
        f"किस बात से सावधान रहें: {_SIGN_HI[sa_s - 1]} राशि (भाव {sa_h}, BAV {sa_bav}) में शनि "
        f"{_HOUSE_HI[sa_h]} में {sa_tone_hi} दे रहे हैं। खासतौर पर {p_ad['watch_hi']} से बचें। "
        f"किसी दबाव या गुस्से में बड़ा फैसला न लें।\n\n"
        f"क्या करें: {p_md['fix_hi']} {p_ad['fix_hi']} हर तीन महीने में अपने एक मुख्य लक्ष्य की जांच "
        f"करें और एक ऐसा खर्च या आदत बंद करें जो समय बर्बाद कर रही है।"
    )

    sol_en = [
        p_md["fix_en"],
        p_ad["fix_en"],
        f"Pause before big choices in {_HOUSE_EN[sa_h]}; review progress quarterly.",
    ]
    sol_hi = [
        p_md["fix_hi"],
        p_ad["fix_hi"],
        f"{_HOUSE_HI[sa_h]} से जुड़े बड़े फैसले जल्दबाजी में न लें; हर ३ महीने में काम की समीक्षा करें।",
    ]
    return {
        "phase": phase,
        "narrative": {"en": en_text, "hi": hi_text},
        "solutions": {"en": sol_en, "hi": sol_hi},
        "word_count_en": len(en_text.split()),
        "word_count_hi": len(hi_text.split()),
    }


def enrich_yearly_outlook_with_narratives(
    yearly_outlook: list[dict[str, Any]],
    *,
    current_year: int,
) -> list[dict[str, Any]]:
    """Attach concise ~200-word EN/HI narrative and 3 practical solutions to every annual entry."""
    enriched: list[dict[str, Any]] = []
    for entry in yearly_outlook:
        copy = dict(entry)
        copy.update(build_yearly_narrative(entry, current_year=current_year))
        enriched.append(copy)
    return enriched
