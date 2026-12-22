"""Deterministic, calculation-driven, age-aware bilingual year-on-year narrative composer.

Composes concise, human-readable EN/HI summaries from computed natal, dasha, and
July-1 Gochara snapshot inputs, adapted to the native's chronological life stage at
each July-1 snapshot (Desha-Kala-Patra):
  1. Lagna-specific functional lordships of active MD & AD planets
  2. Natal placement, dignity, retrograde, and combustion state of MD & AD lords
  3. Exact MD -> AD angular relationship (1..12 preserved; grouped into narrative axes)
  4. Year-over-year delta vs the previous year (new MD, new AD, Jupiter/Saturn sign shift)
  5. Real Double Transit house convergence (Jupiter 1/5/7/9 intersect Saturn 1/3/7/10)
  6. Genuine Ashtakavarga BAV/SAV values when present (omitted—never defaulted—if missing)
  7. Grounded health summary only when explicit health-domain evidence is supplied.
"""

from __future__ import annotations

from datetime import date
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
_SIGN_LORD = ("MA", "VE", "ME", "MO", "SU", "ME", "VE", "MA", "JU", "SA", "SA", "JU")
_P_EN = {
    "SU": "Sun",
    "MO": "Moon",
    "MA": "Mars",
    "ME": "Mercury",
    "JU": "Jupiter",
    "VE": "Venus",
    "SA": "Saturn",
    "RA": "Rahu",
    "KE": "Ketu",
}
_P_HI = {
    "SU": "सूर्य",
    "MO": "चन्द्र",
    "MA": "मंगल",
    "ME": "बुध",
    "JU": "गुरु",
    "VE": "शुक्र",
    "SA": "शनि",
    "RA": "राहु",
    "KE": "केतु",
}


def _life_stage(age: int | None) -> str:
    """Map exact chronological age at July 1 to a life stage (returns 'unknown' if None)."""
    if age is None:
        return "unknown"
    if age <= 12:
        return "childhood"
    if age <= 22:
        return "youth"
    if age <= 34:
        return "early_adult"
    if age <= 54:
        return "midlife"
    return "senior"


def _age_on_july1(yr: int, birth_date: date | None, birth_year: int | None) -> int | None:
    """Compute exact age on July 1 of ``yr`` when full ``birth_date`` is available."""
    if birth_date is not None:
        return max(
            0, yr - birth_date.year - (1 if (7, 1) < (birth_date.month, birth_date.day) else 0)
        )
    if birth_year is not None:
        return max(0, yr - birth_year)
    return None


def _house_topic(h: int, stage: str) -> tuple[str, str]:
    """Return (en_topic, hi_topic) in simple everyday language for house ``h`` & life stage."""
    eff_stage = "early_adult" if stage == "unknown" else stage
    if h == 5:
        return {
            "childhood": ("schooling, memory, and play", "स्कूल की पढ़ाई, याददाश्त और खेलकूद"),
            "youth": ("your own studies, exams, and skills", "आपकी अपनी पढ़ाई, परीक्षा और नए कौशल"),
            "early_adult": (
                "upskilling, exams, and early family planning",
                "नए कौशल, प्रतियोगी परीक्षा और परिवार की योजना",
            ),
            "midlife": ("children's education and future planning", "बच्चों की पढ़ाई और आगे की योजना"),
            "senior": (
                "children's settlement and mentoring younger ones",
                "बच्चों का स्थायित्व और छोटों का मार्गदर्शन",
            ),
        }[eff_stage]
    if h == 7:
        return {
            "childhood": ("friendships and family bonding", "दोस्तों और परिवार के साथ तालमेल"),
            "youth": ("friendships and emotional maturity", "मित्रता और आपसी समझ"),
            "early_adult": ("marriage and committed partnerships", "विवाह और जीवनसाथी से जुड़े फैसले"),
            "midlife": ("marriage harmony and business partners", "दांपत्य जीवन और व्यापारिक साझेदारी"),
            "senior": ("spouse's health and companionship", "जीवनसाथी के स्वास्थ्य और साथ का ध्यान"),
        }[eff_stage]
    if h == 10:
        return {
            "childhood": (
                "school discipline and parents' support",
                "स्कूल का अनुशासन और माता-पिता का सहयोग",
            ),
            "youth": (
                "career direction, internships, and first job",
                "करियर की दिशा, इंटर्नशिप और पहली नौकरी",
            ),
            "early_adult": (
                "job growth, promotions, and career building",
                "नौकरी में तरक्की, बदलाव और करियर निर्माण",
            ),
            "midlife": ("senior career, business, and leadership", "करियर में बड़ी जिम्मेदारी और नेतृत्व"),
            "senior": (
                "respect, advisory work, and retirement planning",
                "सम्मान, सलाहकारी कार्य और विश्राम योजना",
            ),
        }[eff_stage]
    if h in (2, 11):
        if eff_stage in ("childhood", "youth"):
            return ("family support and learning to budget", "परिवार का सहयोग और बचत की आदत")
        if eff_stage == "senior":
            return ("savings safety, pension, and steady income", "बचत की सुरक्षा, पेंशन और स्थिर आमदनी")
        return (
            "income growth, savings, and family finances",
            "धन लाभ, बचत और पारिवारिक आर्थिक स्थिति",
        )
    if h == 12:
        if eff_stage in ("childhood", "youth"):
            return ("sleep discipline and study focus", "नींद का समय और पढ़ाई पर एकाग्रता")
        return (
            "unplanned expenses and foreign/remote links",
            "अचानक खर्च और दूर स्थान या विदेश से जुड़ा काम",
        )
    if h in (1, 6, 8):
        if eff_stage == "childhood":
            return ("daily routine and seasonal care", "दैनिक दिनचर्या और मौसमी देखभाल")
        if eff_stage == "youth":
            return ("stamina, sleep, and study/work balance", "ऊर्जा, नींद और पढ़ाई-काम का संतुलन")
        if eff_stage == "senior":
            return ("routine care and calm daily habits", "नियमित दिनचर्या और संतुलित जीवनशैली")
        return (
            "daily routine, work pressure, and steady self-care",
            "दैनिक दिनचर्या, कामकाज का दबाव और संतुलन",
        )
    if h == 9:
        if eff_stage in ("childhood", "youth"):
            return (
                "teachers' guidance, higher study, and travel",
                "गुरुजनों का मार्गदर्शन, उच्च शिक्षा और यात्रा",
            )
        return ("luck, long travel, and elders' advice", "भाग्य, लंबी यात्रा और अनुभवी बड़ों का मार्गदर्शन")
    if h == 4:
        return (
            "home peace, comfort, and vehicle/property care",
            "घर की शांति, सुख-सुविधा और वाहन/प्रॉपर्टी की देखभाल",
        )
    if h == 3:
        return (
            "personal effort, communication, and short trips",
            "स्वयं की मेहनत, संवाद और छोटी यात्राएँ",
        )
    return ("personal growth and steady routine", "व्यक्तिगत प्रगति और संतुलित दिनचर्या")


_FIX_EN = {
    "SU": "Keep a steady wake-up time and spend 10 minutes in morning sunlight.",
    "MO": "Take a calm evening walk and share food or milk on Mondays.",
    "MA": "Burn stress through daily exercise and wait a day before reacting to arguments.",
    "ME": "Keep important agreements in writing and donate notebooks on Wednesdays.",
    "JU": "Consult a trusted elder before big decisions and donate chana dal on Thursdays.",
    "VE": "Avoid impulse spending and keep your living or work space tidy on Fridays.",
    "SA": "Finish one tough task early each morning and help elders or workers on Saturdays.",
    "RA": "Double-check big offers with two trusted people and cut late-night screen time.",
    "KE": "Keep a simple 3-item daily checklist and sit quietly for 10 minutes each morning.",
}
_FIX_HI = {
    "SU": "सुबह उठने का समय स्थिर रखें और १० मिनट धूप में बैठें।",
    "MO": "शाम को शांत टहलें और सोमवार को भोजन या दूध का दान करें।",
    "MA": "रोज व्यायाम से तनाव कम करें और बहस में तुरंत प्रतिक्रिया न दें।",
    "ME": "ज़रूरी समझौते लिखकर रखें और बुधवार को विद्यार्थियों को कॉपी-किताब दें।",
    "JU": "बड़े फैसले से पहले किसी अनुभवी बड़े की राय लें और गुरुवार को चना दाल दान करें।",
    "VE": "बिना सोचे खर्च पर रोक लगाएँ और शुक्रवार को घर-कार्यस्थल साफ रखें।",
    "SA": "सुबह का सबसे कठिन काम पहले निपटाएँ और शनिवार को बुजुर्गों या कामगारों की मदद करें।",
    "RA": "बड़े प्रस्ताव की दो भरोसेमंद लोगों से जांच करें और देर रात मोबाइल कम करें।",
    "KE": "रोज ३ ज़रूरी कामों की छोटी सूची बनाएँ और सुबह १० मिनट शांत बैठें।",
}


def _owned_houses(planet: str, asc_sign: int) -> list[int]:
    return [
        ((s_idx - (asc_sign - 1)) % 12) + 1
        for s_idx, lord in enumerate(_SIGN_LORD)
        if lord == planet
    ]


def _planet_state_en(pid: str, pdata: dict[str, Any] | None) -> str:
    if not pdata:
        return ""
    h = int(pdata.get("house_whole", 0))
    dig = str(pdata.get("dignity") or "").upper()
    tags: list[str] = [f"H{h}"] if h else []
    if dig == "EXALTED":
        tags.append("exalted")
    elif dig == "DEBILITATED":
        tags.append("debilitated")
    elif dig in ("OWN", "MOOLATRIKONA"):
        tags.append("own sign")
    if pdata.get("retrograde") and pid not in ("RA", "KE"):
        tags.append("retrograde")
    if pdata.get("combust"):
        tags.append("combust")
    return f" ({', '.join(tags)})" if tags else ""


def _planet_state_hi(pid: str, pdata: dict[str, Any] | None) -> str:
    if not pdata:
        return ""
    h = int(pdata.get("house_whole", 0))
    dig = str(pdata.get("dignity") or "").upper()
    tags: list[str] = [f"भाव {h}"] if h else []
    if dig == "EXALTED":
        tags.append("उच्च")
    elif dig == "DEBILITATED":
        tags.append("नीच")
    elif dig in ("OWN", "MOOLATRIKONA"):
        tags.append("स्वराशि")
    if pdata.get("retrograde") and pid not in ("RA", "KE"):
        tags.append("वक्री")
    if pdata.get("combust"):
        tags.append("अस्त")
    return f" ({', '.join(tags)})" if tags else ""


def _axis_summary(h_md: int, h_ad: int) -> tuple[int, str, str, str]:
    """Return (exact_diff_1_to_12, axis_category, en_summary, hi_summary)."""
    if not h_md or not h_ad:
        return (
            0,
            "UNKNOWN",
            "Plans move forward best when kept simple and realistic.",
            "कामकाज को सरल और व्यावहारिक रखने से अच्छे नतीजे मिलेंगे।",
        )
    diff = ((h_ad - h_md) % 12) + 1
    if diff == 1:
        return (
            1,
            "1/1",
            "Your energy and focus stay aligned on one clear direction.",
            "आपकी ऊर्जा और ध्यान एक ही स्पष्ट दिशा में जुड़े रहेंगे।",
        )
    if diff in (5, 9):
        return (
            diff,
            "5/9",
            "Effort and timely support flow together smoothly.",
            "मेहनत के साथ सही समय पर सहयोग भी आसानी से मिलेगा।",
        )
    if diff in (3, 11):
        return (
            diff,
            "3/11",
            "Active effort and personal contacts bring steady gains.",
            "लगातार प्रयास और जान-पहचान से धीरे-धीरे लाभ बनेगा।",
        )
    if diff in (4, 10):
        return (
            diff,
            "4/10",
            "Real-world work and responsibilities stay in focus—practical steps win.",
            "कामकाज और जिम्मेदारियाँ प्रमुख रहेंगी—व्यावहारिक कदम ही सफलता देंगे।",
        )
    if diff == 7:
        return (
            7,
            "7/7",
            "Personal wishes and family/outside expectations pull against each other—stay balanced.",
            "अपनी इच्छाओं और परिवार या बाहर की अपेक्षाओं के बीच संतुलन बनाकर चलना होगा।",
        )
    if diff in (6, 8):
        return (
            diff,
            "6/8",
            "Sudden changes or extra workload can test patience; avoid rushed decisions.",
            "अचानक बदलाव या बढ़ा हुआ काम धैर्य की परीक्षा ले सकता है; जल्दबाजी में बड़े फैसले न लें।",
        )
    return (
        diff,
        "2/12",
        "Gains arrive alongside higher expenses; keep cash flow and budgets clear.",
        "आमदनी के साथ खर्च भी बढ़ सकता है; पैसे का हिसाब साफ रखें।",
    )


def _health_line_from_domain(
    health_ev: dict[str, Any] | None,
) -> tuple[str, str]:
    """Derive a non-diagnostic health tendency ONLY from explicit health-domain evidence."""
    if not health_ev:
        return ("", "")
    pol = str(health_ev.get("timing_polarity") or "").upper()
    sup = float(health_ev.get("support_evidence", 0.0))
    cau = float(health_ev.get("caution_evidence", 0.0))
    affs = health_ev.get("afflictions") or []
    if pol == "CAUTIOUS" or cau > sup + 0.15:
        return (
            f"Health tendency (cautious, {cau:.2f} vs {sup:.2f}): extra discipline with rest, routine, and travel safety is advised.",
            f"स्वास्थ्य संकेत (सावधानी, {cau:.2f} बनाम {sup:.2f}): आराम, दिनचर्या और यात्रा में अतिरिक्त सावधानी रखें।",
        )
    if pol == "SUPPORTIVE" and not affs:
        return (
            f"Health tendency (supportive, {sup:.2f} vs {cau:.2f}): steady routine supports stamina and recovery.",
            f"स्वास्थ्य संकेत (सहयोगी, {sup:.2f} बनाम {cau:.2f}): नियमित दिनचर्या से ऊर्जा और स्वास्थ्य में सहयोग मिलेगा।",
        )
    return (
        "Health tendency (mixed): keep sleep, workload, and routine steady without overexertion.",
        "स्वास्थ्य संकेत (मिला-जुला): नींद, काम का बोझ और दिनचर्या संतुलित रखें।",
    )


def build_yearly_narrative(
    entry: dict[str, Any],
    *,
    current_year: int,
    prev_entry: dict[str, Any] | None = None,
    asc_sign: int = 1,
    planet_map: dict[str, dict[str, Any]] | None = None,
    evidence_summary: dict[str, Any] | None = None,
    birth_year: int | None = None,
    birth_date: date | None = None,
    health_domain_evidence: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Compose an age-aware, plain-language EN/HI narrative without fabricating missing inputs."""
    yr = int(entry["year"])
    age_at_year = _age_on_july1(yr, birth_date, birth_year)
    stage = _life_stage(age_at_year)

    md = str(entry["md"])
    ad = str(entry["ad"])
    pd = str(entry["pd"])
    ju_sign = int(entry["ju_sign"])
    sa_sign = int(entry["sa_sign"])
    ju_h = ((ju_sign - asc_sign) % 12) + 1
    sa_h = ((sa_sign - asc_sign) % 12) + 1

    # Preserve None when BAV/SAV are absent — never substitute fabricated defaults.
    ju_bav: int | None = int(entry["ju_bav"]) if entry.get("ju_bav") is not None else None
    sa_bav: int | None = int(entry["sa_bav"]) if entry.get("sa_bav") is not None else None
    raw_sav_ju = entry.get("ju_sav", entry.get("sav_ju"))
    raw_sav_sa = entry.get("sa_sav", entry.get("sav_sa"))
    sav_ju: int | None = int(raw_sav_ju) if raw_sav_ju is not None else None
    sav_sa: int | None = int(raw_sav_sa) if raw_sav_sa is not None else None

    ju_hits = {(ju_h + off - 1) % 12 + 1 for off in (1, 5, 7, 9)}
    sa_hits = {(sa_h + off - 1) % 12 + 1 for off in (1, 3, 7, 10)}
    dt_houses = sorted(ju_hits & sa_hits)
    dt_ranked = sorted(
        dt_houses,
        key=lambda h: (0 if h in (1, 4, 5, 7, 9, 10, 11) else 1, h),
    )
    top_dt = dt_ranked[:2]

    pmap = planet_map or {}
    md_data = pmap.get(md)
    ad_data = pmap.get(ad)
    md_h = int(md_data.get("house_whole", 0)) if md_data else 0
    ad_h = int(ad_data.get("house_whole", 0)) if ad_data else 0
    md_own = _owned_houses(md, asc_sign)
    ad_own = _owned_houses(ad, asc_sign)
    md_st_en = _planet_state_en(md, md_data)
    ad_st_en = _planet_state_en(ad, ad_data)
    md_st_hi = _planet_state_hi(md, md_data)
    ad_st_hi = _planet_state_hi(ad, ad_data)

    axis_num, axis_cat, axis_en, axis_hi = _axis_summary(md_h, ad_h)

    if yr < current_year:
        phase = "PAST"
    elif yr == current_year:
        phase = "PRESENT"
    else:
        phase = "FUTURE"

    # Tone incorporates MD + AD dignity/combust, axis category, and BAV only when present.
    md_deb = bool(md_data and md_data.get("dignity") == "DEBILITATED")
    ad_deb = bool(ad_data and ad_data.get("dignity") == "DEBILITATED")
    md_comb = bool(md_data and md_data.get("combust"))
    ad_comb = bool(ad_data and ad_data.get("combust"))
    md_strong = bool(md_data and md_data.get("dignity") in ("EXALTED", "OWN", "MOOLATRIKONA"))
    ad_strong = bool(ad_data and ad_data.get("dignity") in ("EXALTED", "OWN", "MOOLATRIKONA"))

    supportive_signals = (
        int(md_strong)
        + int(ad_strong)
        + int(ju_bav is not None and ju_bav >= 5)
        + int(sa_bav is not None and sa_bav >= 4)
        + int(axis_cat in ("1/1", "3/11", "5/9"))
    )
    caution_signals = (
        int(md_deb)
        + int(ad_deb)
        + int(md_comb or ad_comb)
        + int(axis_cat in ("6/8", "7/7", "2/12"))
        + int(sa_bav is not None and sa_bav <= 2)
    )
    if supportive_signals >= 2 and caution_signals == 0:
        tone_en = "Supportive momentum; steady action brings visible progress."
        tone_hi = "सहयोगी समय; सही प्रयास से साफ प्रगति दिखेगी।"
    elif caution_signals >= 2:
        tone_en = "Steady effort with caution; keep finances, workload, and decisions disciplined."
        tone_hi = "मेहनत से स्थिर प्रगति, पर खर्च, कामकाज और बड़े फैसलों में अनुशासन ज़रूरी।"
    else:
        tone_en = "Balanced year; consistent habits turn opportunities into real results."
        tone_hi = "संतुलित साल; नियमित मेहनत से अवसर अच्छे परिणाम में बदलेंगे।"

    # Plain-life topic bullets derived from activated houses
    active_houses: list[int] = []
    for h in (*top_dt, *md_own, *ad_own, md_h, ad_h):
        if h and h not in active_houses:
            active_houses.append(h)

    seen_topics: set[str] = set()
    life_en_pts: list[str] = []
    life_hi_pts: list[str] = []
    for h in active_houses:
        t_en, t_hi = _house_topic(h, stage)
        if t_en in seen_topics:
            continue
        seen_topics.add(t_en)
        life_en_pts.append(t_en)
        life_hi_pts.append(t_hi)
        if len(life_en_pts) == 3:
            break

    health_en, health_hi = _health_line_from_domain(health_domain_evidence)

    # Year-over-year shift note
    shift_en: list[str] = []
    shift_hi: list[str] = []
    if prev_entry is not None:
        if prev_entry.get("md") != md:
            shift_en.append(f"New {_P_EN[md]} main period begins")
            shift_hi.append(f"{_P_HI[md]} की नई महादशा शुरू")
        elif prev_entry.get("ad") != ad:
            shift_en.append(f"Sub-period shifts to {_P_EN[ad]}")
            shift_hi.append(f"अंतर्दशा {_P_HI[ad]} में बदली")
        if int(prev_entry.get("ju_sign", ju_sign)) != ju_sign:
            shift_en.append(f"Jupiter enters {_SIGN_EN[ju_sign - 1]}")
            shift_hi.append(f"गुरु {_SIGN_HI[ju_sign - 1]} में प्रवेश")
        if int(prev_entry.get("sa_sign", sa_sign)) != sa_sign:
            shift_en.append(f"Saturn enters {_SIGN_EN[sa_sign - 1]}")
            shift_hi.append(f"शनि {_SIGN_HI[sa_sign - 1]} में प्रवेश")

    # Age-aware remedies (returned ONLY in `solutions`)
    sols_en: list[str] = []
    sols_hi: list[str] = []
    if stage in ("childhood", "youth"):
        sols_en.append("Keep a fixed daily study timetable and revise core notes weekly.")
        sols_hi.append("रोज़ पढ़ाई का समय तय रखें और हर हफ्ते मुख्य विषय दोहराएँ।")
    elif md_deb:
        sols_en.append(_FIX_EN[md])
        sols_hi.append(_FIX_HI[md])
    else:
        sols_en.append(
            f"Prioritise {life_en_pts[0]}; review your progress monthly."
            if life_en_pts
            else _FIX_EN[md]
        )
        sols_hi.append(
            f"इस साल {life_hi_pts[0]} को प्राथमिकता दें और हर महीने समीक्षा करें।"
            if life_hi_pts
            else _FIX_HI[md]
        )

    if top_dt:
        dt_t_en, dt_t_hi = _house_topic(top_dt[0], stage)
        sols_en.append(f"Stay consistent in {dt_t_en}; write down 3 clear goals.")
        sols_hi.append(f"{dt_t_hi} में धैर्य और नियमितता रखें; ३ मुख्य लक्ष्य लिखकर रखें।")
    elif sa_bav is not None and sa_bav <= 3:
        sols_en.append(_FIX_EN["SA"])
        sols_hi.append(_FIX_HI["SA"])
    else:
        sols_en.append(_FIX_EN[ad])
        sols_hi.append(_FIX_HI[ad])

    sols_en.append(f"Sub-period habit ({_P_EN[pd]}): {_FIX_EN[pd]}")
    sols_hi.append(f"प्रत्यंतर नियम ({_P_HI[pd]}): {_FIX_HI[pd]}")

    # 1-line Jyotish basis footer (omits BAV/SAV if missing—never fabricates defaults)
    ju_av_en = (
        f" (BAV {ju_bav}/SAV {sav_ju})" if (ju_bav is not None and sav_ju is not None) else ""
    )
    sa_av_en = (
        f" (BAV {sa_bav}/SAV {sav_sa})" if (sa_bav is not None and sav_sa is not None) else ""
    )
    ju_av_hi = (
        f" (BAV {ju_bav}/SAV {sav_ju})" if (ju_bav is not None and sav_ju is not None) else ""
    )
    sa_av_hi = (
        f" (BAV {sa_bav}/SAV {sav_sa})" if (sa_bav is not None and sav_sa is not None) else ""
    )

    basis_en = (
        f"Astrological basis: {_SIGN_EN[asc_sign - 1]} Lagna · {_P_EN[md]}{md_st_en} / "
        f"{_P_EN[ad]}{ad_st_en} / {_P_EN[pd]} · Ju H{ju_h}{ju_av_en} & Sa H{sa_h}{sa_av_en}"
        + (f" · Double Transit H{'/H'.join(str(x) for x in top_dt)}" if top_dt else "")
        + "."
    )
    basis_hi = (
        f"ज्योतिष आधार: {_SIGN_HI[asc_sign - 1]} लग्न · {_P_HI[md]}{md_st_hi} / "
        f"{_P_HI[ad]}{ad_st_hi} / {_P_HI[pd]} · गुरु भाव {ju_h}{ju_av_hi} व शनि भाव {sa_h}{sa_av_hi}"
        + (f" · भाव {'/'.join(str(x) for x in top_dt)} पर दोहरा गोचर" if top_dt else "")
        + "।"
    )

    shift_line_en = f"Key shift: {', '.join(shift_en)}. " if shift_en else ""
    shift_line_hi = f"मुख्य बदलाव: {', '.join(shift_hi)}। " if shift_hi else ""
    focus_line_en = f"Key life areas: {'; '.join(life_en_pts)}." if life_en_pts else ""
    focus_line_hi = f"मुख्य जीवन क्षेत्र: {'; '.join(life_hi_pts)}।" if life_hi_pts else ""

    en_paras = [f"Tone: {tone_en}", f"{shift_line_en}{axis_en} {focus_line_en}".strip()]
    hi_paras = [f"साल का मिज़ाज: {tone_hi}", f"{shift_line_hi}{axis_hi} {focus_line_hi}".strip()]
    if health_en:
        en_paras.append(health_en)
        hi_paras.append(health_hi)
    en_paras.append(basis_en)
    hi_paras.append(basis_hi)

    en_text = "\n\n".join(p for p in en_paras if p).strip()
    hi_text = "\n\n".join(p for p in hi_paras if p).strip()

    if evidence_summary:
        sup_list = [str(x) for x in evidence_summary.get("supporting_domains", ())]
        cau_list = [str(x) for x in evidence_summary.get("caution_domains", ())]
        if sup_list or cau_list:
            ev_en_parts: list[str] = []
            ev_hi_parts: list[str] = []
            if sup_list:
                ev_en_parts.append(f"strongest timing support in {', '.join(sup_list)}")
                ev_hi_parts.append(f"सबसे प्रबल समय समर्थन: {', '.join(sup_list)}")
            if cau_list:
                ev_en_parts.append(f"extra patience advised for {', '.join(cau_list)}")
                ev_hi_parts.append(f"अतिरिक्त धैर्य अपेक्षित: {', '.join(cau_list)}")
            en_text = f"{en_text}\n\nEvidence balance: {'; '.join(ev_en_parts)}."
            hi_text = f"{hi_text}\n\nसाक्ष्य संतुलन: {'; '.join(ev_hi_parts)}।"

    result: dict[str, Any] = {
        "phase": phase,
        "life_stage": stage,
        "age_at_year": age_at_year,
        "double_transit_houses": top_dt,
        "md_ad_axis": axis_num,
        "md_ad_axis_category": axis_cat,
        "snapshot_type": "MIDPOINT_JULY_1",
        "narrative": {"en": en_text, "hi": hi_text},
        "solutions": {"en": sols_en, "hi": sols_hi},
        "word_count_en": len(en_text.split()),
        "word_count_hi": len(hi_text.split()),
    }
    if evidence_summary:
        result["evidence_trace"] = evidence_summary
    return result


def enrich_yearly_outlook_with_narratives(
    yearly_outlook: list[dict[str, Any]],
    *,
    current_year: int,
    asc_sign: int = 1,
    planets: list[dict[str, Any]] | None = None,
    current_year_evidence: dict[str, Any] | None = None,
    birth_year: int | None = None,
    birth_date: date | None = None,
    health_domain_evidence: dict[str, Any] | None = None,
) -> list[dict[str, Any]]:
    """Attach age-aware, plain-language EN/HI readings & non-duplicated solutions to every year."""
    pmap = {str(p["id"]): p for p in (planets or []) if isinstance(p, dict) and "id" in p}
    enriched: list[dict[str, Any]] = []
    prev: dict[str, Any] | None = None
    for entry in yearly_outlook:
        copy = dict(entry)
        is_cur = int(entry.get("year", 0)) == current_year
        yr_ev = current_year_evidence if (is_cur and current_year_evidence) else None
        yr_health = health_domain_evidence if (is_cur and health_domain_evidence) else None
        copy.update(
            build_yearly_narrative(
                entry,
                current_year=current_year,
                prev_entry=prev,
                asc_sign=asc_sign,
                planet_map=pmap,
                evidence_summary=yr_ev,
                birth_year=birth_year,
                birth_date=birth_date,
                health_domain_evidence=yr_health,
            )
        )
        enriched.append(copy)
        prev = entry
    return enriched
