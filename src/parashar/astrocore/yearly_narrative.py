"""Dynamic, calculation-driven bilingual year-on-year astrologer readings (~160–220 words/year).

Composes every sentence directly from actual natal and transit calculations—NOT a single
static template paragraph:
  1. Lagna-specific functional lordships of active MD & AD planets (e.g. Leo Lagna: ME = H2, H11)
  2. Natal placement, dignity, retrograde, and combustion state of MD & AD lords
  3. Actual MD ↔ AD angular relationship (1/1, 2/12, 3/11, 4/10, 5/9, 6/8, 7/7)
  4. Year-over-year delta vs the previous year (new MD, new AD, Jupiter/Saturn sign shift)
  5. Real Double Transit house convergence (Jupiter 1/5/7/9 ∩ Saturn 1/3/7/10)
  6. Ashtakavarga contrast (strong ≥5 vs modest ≤3 BAV; SAV ≥30 vs <25)
  7. Targeted, optional solutions tied to the actual friction/weakness of that specific year.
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

_HOUSE_AREA_EN = {
    1: "self & health",
    2: "savings & family",
    3: "effort & skills",
    4: "home & peace",
    5: "children & planning",
    6: "job routine & debts",
    7: "marriage & partners",
    8: "sudden change & shared money",
    9: "luck, travel & mentors",
    10: "career & status",
    11: "gains & networks",
    12: "expenses & foreign links",
}
_HOUSE_AREA_HI = {
    1: "स्वयं व स्वास्थ्य",
    2: "बचत व परिवार",
    3: "मेहनत व कौशल",
    4: "घर व मानसिक शांति",
    5: "संतान व योजना",
    6: "नौकरी व कर्ज",
    7: "शादी व साझेदारी",
    8: "बदलाव व साझा धन",
    9: "भाग्य, यात्रा व गुरुजन",
    10: "करियर व पद",
    11: "लाभ व संपर्क",
    12: "खर्च व विदेश संपर्क",
}

_FIX_EN = {
    "SU": "Offer morning water to the Sun and keep your sleep timing steady.",
    "MO": "Walk calmly in the evening and share food or milk on Mondays.",
    "MA": "Use daily exercise for stress and wait a day before answering heated arguments.",
    "ME": "Put agreements in writing and donate books or notebooks on Wednesdays.",
    "JU": "Check big plans with a trusted elder and share yellow dal on Thursdays.",
    "VE": "Cap impulse spending and keep home/desk uncluttered on Fridays.",
    "SA": "Finish one hard task early daily and help elders or workers on Saturdays.",
    "RA": "Verify big offers with two trusted people and cut late-night screen time.",
    "KE": "Keep a 3-item daily checklist and sit quietly for 10 minutes each morning.",
}
_FIX_HI = {
    "SU": "सुबह सूर्य को जल अर्पित करें और सोने-जागने का समय स्थिर रखें।",
    "MO": "शाम को शांत टहलें और सोमवार को भोजन या दूध का दान करें।",
    "MA": "तनाव के लिए रोज व्यायाम करें और बहस का जवाब अगले दिन दें।",
    "ME": "जरूरी समझौते लिखित रखें और बुधवार को विद्यार्थियों को किताब-कॉपी दें।",
    "JU": "बड़ी योजना पर किसी अनुभवी बड़े की राय लें और गुरुवार को चना दाल दान करें।",
    "VE": "बिना सोचे खर्च पर रोक लगाएँ और शुक्रवार को घर-कार्यस्थल साफ रखें।",
    "SA": "रोज सुबह एक कठिन काम पहले निपटाएँ और शनिवार को बुजुर्गों या कामगारों की मदद करें।",
    "RA": "हर बड़े प्रस्ताव की दो भरोसेमंद लोगों से जांच करें और देर रात मोबाइल कम करें।",
    "KE": "रोज ३ जरूरी कामों की छोटी सूची बनाएँ और सुबह १० मिनट शांत ध्यान करें।",
}


def _houses_owned(planet_id: str, asc_sign: int) -> list[int]:
    if planet_id in ("RA", "KE"):
        return []
    return [((s - asc_sign) % 12) + 1 for s in range(1, 13) if _SIGN_LORD[s - 1] == planet_id]


def _planet_state_clauses(p: dict[str, Any] | None, pid: str, lang: str) -> str:
    if not p:
        return ""
    h = int(p.get("house_whole", 0) or 0)
    dig = str(p.get("dignity") or "").upper()
    retro = bool(p.get("retrograde"))
    combust = bool(p.get("combust"))
    if lang == "hi":
        dig_map = {
            "EXALTED": "उच्च",
            "OWN": "स्वग्रही",
            "MOOLATRIKONA": "मूलत्रिकोण",
            "DEBILITATED": "नीच",
        }
        tags = []
        if dig in dig_map:
            tags.append(dig_map[dig])
        if retro and pid not in ("RA", "KE"):
            tags.append("वक्री")
        if combust:
            tags.append("अस्त")
        state = f" ({', '.join(tags)})" if tags else ""
        return f"भाव {h} में{state}"
    dig_map_en = {
        "EXALTED": "exalted",
        "OWN": "in own sign",
        "MOOLATRIKONA": "in Moolatrikona",
        "DEBILITATED": "debilitated",
    }
    tags = []
    if dig in dig_map_en:
        tags.append(dig_map_en[dig])
    if retro and pid not in ("RA", "KE"):
        tags.append("retrograde")
    if combust:
        tags.append("combust")
    state = f" ({', '.join(tags)})" if tags else ""
    return f"in House {h}{state}"


def _md_ad_axis(md_p: dict[str, Any] | None, ad_p: dict[str, Any] | None) -> tuple[int, str, str]:
    if not md_p or not ad_p:
        return 0, "", ""
    s1, s2 = int(md_p.get("sign", 1)), int(ad_p.get("sign", 1))
    dist = ((s2 - s1) % 12) + 1
    pair = min(dist, 14 - dist) if dist > 1 else 1
    if pair == 1:
        return (
            1,
            "Both lords sit together, so results hit directly and strongly.",
            "दोनों दशा स्वामी एक ही भाव में हैं, इसलिए नतीजे सीधे और साफ दिखते हैं।",
        )
    if pair == 2:
        return (
            2,
            "Their 2/12 link signals transition, expenses, or adjusting old habits.",
            "इनका २/१२ संबंध बदलाव, खर्च और पुरानी आदतें बदलने का संकेत देता है।",
        )
    if pair == 3:
        return (
            3,
            "Their 3/11 angle helps teamwork, communication, and steady gains.",
            "इनका ३/११ संबंध सहयोग, बातचीत और धीरे-धीरे लाभ बढ़ाने में मदद करता है।",
        )
    if pair == 4:
        return (
            4,
            "Their 4/10 angle brings visible action and heavy work responsibility.",
            "इनका ४/१० संबंध सक्रिय मेहनत और काम की बड़ी जिम्मेदारी लाता है।",
        )
    if pair == 5:
        return (
            5,
            "Their 5/9 trine creates smooth flow, learning, and timely support.",
            "इनका ५/९ संबंध शुभ प्रवाह, सीखने के अवसर और सही समय पर मदद देता है।",
        )
    if pair == 6:
        return (
            6,
            "Their 6/8 angle brings sudden friction—slow down before big changes.",
            "इनका ६/८ संबंध अचानक अड़चन या उलटफेर ला सकता है; बड़े बदलाव में जल्दबाजी न करें।",
        )
    return (
        7,
        "Their 7/7 opposition creates a push–pull between personal goals and others.",
        "इनका ७/७ आमने-सामने का संबंध निजी इच्छाओं और दूसरों की अपेक्षाओं में खींचतान दिखाता है।",
    )


def _double_transit_houses(ju_h: int, sa_h: int) -> list[int]:
    ju_hits = {((ju_h - 1 + off) % 12) + 1 for off in (0, 4, 6, 8)}
    sa_hits = {((sa_h - 1 + off) % 12) + 1 for off in (0, 2, 6, 9)}
    return sorted(ju_hits & sa_hits)


def _lord_role_en(pid: str, owned: list[int]) -> str:
    if not owned:
        return "a karmic amplifier"
    if len(owned) == 1:
        return f"lord of House {owned[0]} ({_HOUSE_AREA_EN[owned[0]]})"
    return f"lord of Houses {owned[0]} & {owned[1]} ({_HOUSE_AREA_EN[owned[0]]}, {_HOUSE_AREA_EN[owned[1]]})"


def _lord_role_hi(pid: str, owned: list[int]) -> str:
    if not owned:
        return "कर्मिक प्रभाव देने वाले ग्रह"
    if len(owned) == 1:
        return f"भाव {owned[0]} ({_HOUSE_AREA_HI[owned[0]]}) के स्वामी"
    return f"भाव {owned[0]} व {owned[1]} ({_HOUSE_AREA_HI[owned[0]]}, {_HOUSE_AREA_HI[owned[1]]}) के स्वामी"


def build_yearly_narrative(
    entry: dict[str, Any],
    *,
    current_year: int,
    prev_entry: dict[str, Any] | None = None,
    asc_sign: int = 1,
    planet_map: dict[str, dict[str, Any]] | None = None,
    evidence_summary: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Compose a dynamic, chart-specific ~150–210 word reading & targeted remedies."""
    yr = int(entry["year"])
    md, ad, pd = (
        str(entry.get("md", "JU")),
        str(entry.get("ad", "ME")),
        str(entry.get("pd", "SU")),
    )
    ju_s, ju_h = int(entry.get("ju_sign", 1)), int(entry.get("ju_house", 1))
    ju_bav, ju_sav = int(entry.get("ju_bav", 4)), int(entry.get("ju_sav", 28))
    sa_s, sa_h = int(entry.get("sa_sign", 1)), int(entry.get("sa_house", 1))
    sa_bav, sa_sav = int(entry.get("sa_bav", 4)), int(entry.get("sa_sav", 28))
    pmap = planet_map or {}
    md_p, ad_p = pmap.get(md), pmap.get(ad)

    phase = "current" if yr == current_year else ("past" if yr < current_year else "upcoming")
    hdr_en = (
        f"{yr} (Now)" if phase == "current" else (f"{yr} (Past)" if phase == "past" else f"{yr}")
    )
    hdr_hi = (
        f"{yr} (वर्तमान)"
        if phase == "current"
        else (f"{yr} (गत वर्ष)" if phase == "past" else f"{yr}")
    )

    # 1. Dynamic shift vs previous year
    shifts_en: list[str] = []
    shifts_hi: list[str] = []
    if prev_entry:
        if prev_entry.get("md") != md:
            shifts_en.append(f"New {_P_EN[md]} Mahadasha starts.")
            shifts_hi.append(f"नई {_P_HI[md]} महादशा शुरू होती है।")
        elif prev_entry.get("ad") != ad:
            shifts_en.append(
                f"{_P_EN[ad]} replaces {_P_EN.get(str(prev_entry.get('ad')), '')} as sub-lord."
            )
            shifts_hi.append(
                f"अंतर्दशा बदलकर {_P_HI.get(str(prev_entry.get('ad')), '')} से {_P_HI[ad]} पर आती है।"
            )
        if int(prev_entry.get("ju_sign", 0)) != ju_s:
            shifts_en.append(f"Jupiter enters {_SIGN_EN[ju_s - 1]} (H{ju_h}).")
            shifts_hi.append(f"गुरु {_SIGN_HI[ju_s - 1]} (भाव {ju_h}) में आते हैं।")
        if int(prev_entry.get("sa_sign", 0)) != sa_s:
            shifts_en.append(f"Saturn enters {_SIGN_EN[sa_s - 1]} (H{sa_h}).")
            shifts_hi.append(f"शनि {_SIGN_HI[sa_s - 1]} (भाव {sa_h}) में आते हैं।")
    shift_str_en = (
        " ".join(shifts_en)
        if shifts_en
        else "Same core dasha continues; timing refines through sub-transits."
    )
    shift_str_hi = (
        " ".join(shifts_hi) if shifts_hi else "वही मुख्य दशा आगे बढ़ रही है; बदलाव गोचर के जरिए दिखेगा।"
    )

    # 2. Lagna-specific functional lordships & natal condition
    md_own, ad_own = _houses_owned(md, asc_sign), _houses_owned(ad, asc_sign)
    md_st_en, ad_st_en = (
        _planet_state_clauses(md_p, md, "en"),
        _planet_state_clauses(ad_p, ad, "en"),
    )
    md_st_hi, ad_st_hi = (
        _planet_state_clauses(md_p, md, "hi"),
        _planet_state_clauses(ad_p, ad, "hi"),
    )
    axis_num, axis_en, axis_hi = _md_ad_axis(md_p, ad_p)

    # 3. Double Transit convergence
    dt_houses = _double_transit_houses(ju_h, sa_h)
    top_dt = dt_houses[:2]
    dt_en = (
        f"Double transit activates {', '.join(f'H{h} ({_HOUSE_AREA_EN[h]})' for h in top_dt)}—expect real events there."
        if top_dt
        else ""
    )
    dt_hi = (
        f"गुरु-शनि का दोहरा गोचर {', '.join(f'भाव {h} ({_HOUSE_AREA_HI[h]})' for h in top_dt)} को सक्रिय करता है—मुख्य घटनाएँ यहीं से जुड़ेंगी।"
        if top_dt
        else ""
    )

    # 4. Strength-aware Ashtakavarga assessment (conditional, never boilerplate!)
    if ju_bav >= 5 and ju_sav >= 30:
        ju_line_en = f"Jupiter in H{ju_h} is strong (BAV {ju_bav}, SAV {ju_sav}), favouring growth in {_HOUSE_AREA_EN[ju_h]}."
        ju_line_hi = f"भाव {ju_h} में गुरु मजबूत हैं (BAV {ju_bav}, SAV {ju_sav}), जिससे {_HOUSE_AREA_HI[ju_h]} में लाभ आसान रहेगा।"
    elif ju_bav <= 3 or ju_sav < 25:
        ju_line_en = f"Jupiter in H{ju_h} has modest support (BAV {ju_bav}, SAV {ju_sav}); keep {_HOUSE_AREA_EN[ju_h]} plans realistic."
        ju_line_hi = f"भाव {ju_h} में गुरु का बल कम है (BAV {ju_bav}, SAV {ju_sav}); {_HOUSE_AREA_HI[ju_h]} के फैसले सोच-समझकर लें।"
    else:
        ju_line_en = f"Jupiter in H{ju_h} gives balanced help (BAV {ju_bav}, SAV {ju_sav}) for {_HOUSE_AREA_EN[ju_h]}."
        ju_line_hi = f"भाव {ju_h} में गुरु संतुलित मदद दे रहे हैं (BAV {ju_bav}, SAV {ju_sav}), {_HOUSE_AREA_HI[ju_h]} में मेहनत काम आएगी।"

    if sa_bav <= 3 or sa_sav < 25:
        sa_line_en = f"Saturn in H{sa_h} feels heavier (BAV {sa_bav}, SAV {sa_sav}), testing patience around {_HOUSE_AREA_EN[sa_h]}."
        sa_line_hi = f"भाव {sa_h} में शनि दबाव दे रहे हैं (BAV {sa_bav}, SAV {sa_sav}), {_HOUSE_AREA_HI[sa_h]} में धैर्य रखें।"
    else:
        sa_line_en = f"Saturn in H{sa_h} stays constructive (BAV {sa_bav}, SAV {sa_sav}), rewarding steady effort in {_HOUSE_AREA_EN[sa_h]}."
        sa_line_hi = f"भाव {sa_h} में शनि स्थिर हैं (BAV {sa_bav}, SAV {sa_sav}), {_HOUSE_AREA_HI[sa_h]} में लगातार मेहनत से फल मिलेगा।"

    # 5. Dynamic targeted solutions based on ACTUAL weakest active factor
    sols_en: list[str] = []
    sols_hi: list[str] = []
    ad_weak = bool(
        ad_p
        and (
            str(ad_p.get("dignity") or "").upper() == "DEBILITATED"
            or bool(ad_p.get("combust"))
            or bool(ad_p.get("retrograde"))
        )
    )
    if ad_weak or axis_num in (2, 6):
        sols_en.append(_FIX_EN[ad])
        sols_hi.append(_FIX_HI[ad])
    else:
        sols_en.append(_FIX_EN[md])
        sols_hi.append(_FIX_HI[md])
    if sa_bav <= 3:
        sols_en.append(_FIX_EN["SA"])
        sols_hi.append(_FIX_HI["SA"])
    elif top_dt:
        sols_en.append(
            f"Prioritise {_HOUSE_AREA_EN[top_dt[0]]} this year; keep written checkpoints."
        )
        sols_hi.append(f"इस साल {_HOUSE_AREA_HI[top_dt[0]]} को प्राथमिकता दें और मुख्य लक्ष्य लिखकर रखें।")
    sols_en.append(f"PD focus ({_P_EN[pd]}): {_FIX_EN[pd]}")
    sols_hi.append(f"प्रत्यंतर ({_P_HI[pd]}): {_FIX_HI[pd]}")

    en_text = (
        f"{hdr_en} — {_P_EN[md]}/{_P_EN[ad]}/{_P_EN[pd]}: {shift_str_en}\n\n"
        f"For your {_SIGN_EN[asc_sign - 1]} rising chart, {_P_EN[md]} is {_lord_role_en(md, md_own)} {md_st_en}, "
        f"while {_P_EN[ad]} is {_lord_role_en(ad, ad_own)} {ad_st_en}. {axis_en}\n\n"
        f"{ju_line_en} {sa_line_en} {dt_en}\n\n"
        f"Practical step: {sols_en[0]} {sols_en[1]}"
    ).strip()

    hi_text = (
        f"{hdr_hi} — {_P_HI[md]}/{_P_HI[ad]}/{_P_HI[pd]}: {shift_str_hi}\n\n"
        f"आपकी {_SIGN_HI[asc_sign - 1]} लग्न कुंडली में {_P_HI[md]} {_lord_role_hi(md, md_own)} ({md_st_hi}) हैं, "
        f"और {_P_HI[ad]} {_lord_role_hi(ad, ad_own)} ({ad_st_hi}) हैं। {axis_hi}\n\n"
        f"{ju_line_hi} {sa_line_hi} {dt_hi}\n\n"
        f"क्या करें: {sols_hi[0]} {sols_hi[1]}"
    ).strip()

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
        "double_transit_houses": top_dt,
        "md_ad_axis": axis_num,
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
) -> list[dict[str, Any]]:
    """Attach dynamic, calculation-specific EN/HI readings & targeted solutions to every year.

    ``current_year_evidence`` is attached only to ``current_year`` so current-date domain
    polarity and ranked rule IDs never leak onto historical or future annual snapshots.
    """
    pmap = {str(p["id"]): p for p in (planets or []) if isinstance(p, dict) and "id" in p}
    enriched: list[dict[str, Any]] = []
    prev: dict[str, Any] | None = None
    for entry in yearly_outlook:
        copy = dict(entry)
        yr_ev = (
            current_year_evidence
            if int(entry.get("year", 0)) == current_year and current_year_evidence
            else None
        )
        copy.update(
            build_yearly_narrative(
                entry,
                current_year=current_year,
                prev_entry=prev,
                asc_sign=asc_sign,
                planet_map=pmap,
                evidence_summary=yr_ev,
            )
        )
        enriched.append(copy)
        prev = entry
    return enriched
