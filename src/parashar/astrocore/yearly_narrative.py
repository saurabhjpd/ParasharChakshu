"""Deterministic bilingual reading of supplied natal and annual snapshot facts.

Editorial layer only. No prediction weights, ephemeris or rule eligibility are changed.
Traditional house/axis meanings are interpretive vocabulary, not validated event forecasts.
"""

from __future__ import annotations

from datetime import date
from typing import Any

from parashar.astrocore.jyotish_vocab import VOCAB_VERSION
from parashar.astrocore.narrative_lexicon import (
    AXES,
    DIGNITY,
    DOMAINS,
    HOUSES,
    HOUSE_NAMES,
    LEXICON_VERSION,
    PLANETS,
    SIGNS,
    STAGE_THEMES,
    UPAYA,
    Pair,
)

_SIGN_LORD = ("MA", "VE", "ME", "MO", "SU", "ME", "VE", "MA", "JU", "SA", "SA", "JU")


def _life_stage(age: int | None) -> str:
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
    snapshot = date(yr, 7, 1)
    if birth_date is not None:
        if snapshot < birth_date:
            return None
        return yr - birth_date.year - int((7, 1) < (birth_date.month, birth_date.day))
    if birth_year is not None and yr > birth_year:
        return yr - birth_year
    return None


def _integer(value: Any, lo: int, hi: int) -> int | None:
    if isinstance(value, bool):
        return None
    if isinstance(value, int):
        return value if lo <= value <= hi else None
    if isinstance(value, str) and value.isascii() and value.isdigit():
        n = int(value)
        return n if lo <= n <= hi else None
    return None


def _planet(value: Any) -> str:
    code = str(value or "").upper()
    return code if code in PLANETS else ""


def _join(items: list[Pair]) -> Pair:
    return (", ".join(x[0] for x in items), ", ".join(x[1] for x in items))


def _planet_name(pid: str) -> Pair:
    return PLANETS.get(pid, ("unavailable", "अनुपलब्ध"))


def _house_name(h: int) -> Pair:
    en, hi = HOUSE_NAMES[h - 1]
    return f"{en} house", f"{hi} भाव"


def _house_topic(h: int, stage: str) -> Pair:
    return STAGE_THEMES.get((h, stage), HOUSES[h].theme)


def _owned_houses(planet: str, asc_sign: int) -> list[int]:
    return [
        ((idx - (asc_sign - 1)) % 12) + 1
        for idx, lord in enumerate(_SIGN_LORD)
        if lord == planet
    ]


def _axis_summary(h_md: int, h_ad: int) -> tuple[int, str, str, str]:
    if not (1 <= h_md <= 12 and 1 <= h_ad <= 12):
        return 0, "UNKNOWN", *AXES["UNKNOWN"]
    diff = ((h_ad - h_md) % 12) + 1
    categories = {
        1: "1/1", 2: "2/12", 3: "3/11", 4: "4/10", 5: "5/9", 6: "6/8",
        7: "7/7", 8: "6/8", 9: "5/9", 10: "4/10", 11: "3/11", 12: "2/12",
    }
    cat = categories[diff]
    return diff, cat, *AXES[cat]


def _double_transit(ju_house: int, sa_house: int) -> list[int]:
    if not (1 <= ju_house <= 12 and 1 <= sa_house <= 12):
        return []
    ju = {(ju_house + off - 2) % 12 + 1 for off in (1, 5, 7, 9)}
    sa = {(sa_house + off - 2) % 12 + 1 for off in (1, 3, 7, 10)}
    return sorted(ju & sa)


def _planet_description(
    pid: str, data: dict[str, Any], owned: list[int], stable: bool
) -> Pair:
    name_en, name_hi = _planet_name(pid)
    facts: list[Pair] = []
    house = _integer(data.get("house_whole"), 1, 12)
    if stable and house:
        h_en, h_hi = _house_name(house)
        facts.append((f"natal placement in the {h_en}", f"जन्मकुंडली के {h_hi} में स्थिति"))
    if stable and owned:
        names = [_house_name(h) for h in owned]
        en = " and ".join(x[0] for x in names)
        hi = " तथा ".join(x[1] for x in names)
        facts.append((f"lordship of the {en}", f"{hi} का स्वामित्व"))
    dignity = DIGNITY.get(str(data.get("dignity") or "").upper())
    if dignity:
        facts.append(dignity)
    if data.get("retrograde") is True and pid not in ("RA", "KE"):
        facts.append(("retrograde motion (Vakri)", "वक्री अवस्था"))
    if data.get("combust") is True:
        facts.append(("combustion (Asta)", "अस्त अवस्था"))
    if not facts:
        return "", ""
    en, hi = _join(facts)
    return f"{name_en}: {en}.", f"{name_hi} — {hi}।"


def _condition_reading(
    planets: list[tuple[str, dict[str, Any]]],
) -> Pair:
    strong: list[Pair] = []
    constrained: list[Pair] = []
    for pid, data in planets:
        dignity = str(data.get("dignity") or "").upper()
        if dignity in ("EXALTED", "OWN", "OWN_SIGN", "MOOLATRIKONA"):
            strong.append(PLANETS[pid])
        reasons: list[Pair] = []
        if dignity in ("DEBILITATED", "ENEMY"):
            reasons.append(DIGNITY[dignity])
        if data.get("combust") is True:
            reasons.append(("combustion", "अस्त अवस्था"))
        if reasons:
            en_reason, hi_reason = _join(reasons)
            en_name, hi_name = PLANETS[pid]
            constrained.append((f"{en_name} — {en_reason}", f"{hi_name} ({hi_reason})"))
    parts: list[Pair] = []
    if strong:
        en, hi = _join(strong)
        parts.append((
            f"The recorded sign dignity of {en} is favourable; "
            "dignity alone does not determine favourable results.",
            f"उपलब्ध ग्रह-स्थिति में {hi} की राशि-स्थिति अनुकूल है; "
            "मात्र राशि-बल से शुभ फल का निर्णय नहीं किया जा सकता।",
        ))
    if constrained:
        en, hi = _join(constrained)
        parts.append((
            f"Consider the following recorded limitations: {en}. "
            "Mitigating combinations have not been assessed here.",
            f"फल-विचार में इन उपलब्ध सीमाओं को ध्यान में रखें — {hi}। "
            "यहाँ शमनकारी योगों का स्वतंत्र परीक्षण नहीं किया गया है।",
        ))
    return " ".join(p[0] for p in parts), " ".join(p[1] for p in parts)


def _stable_lagna(confidence: dict[str, Any] | None) -> bool:
    if not confidence or "confidence.lagna" not in confidence:
        return True
    value = confidence["confidence.lagna"]
    return isinstance(value, (int, float)) and not isinstance(value, bool) and value == 1.0


def _domain_list(values: Any, stage: str) -> Pair:
    if not isinstance(values, (list, tuple)):
        return "", ""
    names: list[Pair] = []
    for v in dict.fromkeys(str(x).lower() for x in values):
        if v == "health":
            continue
        if stage in ("childhood", "youth") and v in ("marriage", "progeny"):
            continue
        label = DOMAINS.get(v)
        if v == "career" and stage in ("childhood", "youth"):
            label = ("learning and vocational direction", "विद्या एवं व्यावसायिक दिशा")
        if label:
            names.append(label)
    return _join(names)


def _health_line_from_domain(health_ev: dict[str, Any] | None) -> Pair:
    if not health_ev:
        return "", ""
    polarity = str(health_ev.get("timing_polarity") or "").upper()
    if polarity not in ("SUPPORTIVE", "CAUTIOUS", "MIXED", "NEUTRAL"):
        return "", ""
    labels: dict[str, Pair] = {
        "SUPPORTIVE": ("supportive", "सहायक"),
        "CAUTIOUS": ("cautious", "सावधानी-सूचक"),
        "MIXED": ("mixed", "मिश्रित"),
        "NEUTRAL": ("neutral", "सम"),
    }
    en, hi = labels[polarity]
    return (
        f"Health-domain timing (request-date model): {en}. This is an astrological "
        "classification, not an assessment of health, illness or recovery.",
        f"स्वास्थ्य संकेत (अनुरोध की तिथि का मॉडल): {hi}। यह ज्योतिषीय "
        "वर्गीकरण है, स्वास्थ्य, रोग अथवा रोगमुक्ति का चिकित्सकीय आकलन नहीं।",
    )


def _av_text(bav: int | None, sav: int | None) -> Pair:
    parts: list[Pair] = []
    if bav is not None:
        parts.append((f"BAV {bav}/8", f"भिन्नाष्टकवर्ग {bav}/8"))
    if sav is not None:
        parts.append((f"SAV {sav}", f"सर्वाष्टकवर्ग {sav}"))
    en, hi = _join(parts)
    return (f" ({en})", f" ({hi})") if parts else ("", "")


def _snapshot_shifts(entry: dict[str, Any], prev: dict[str, Any] | None) -> Pair:
    if prev is None:
        return "", ""
    changes: list[Pair] = []
    for key, en_label, hi_label in (
        ("md", "Mahadasha", "महादशा"),
        ("ad", "Antardasha", "अंतर्दशा"),
        ("pd", "Pratyantardasha", "प्रत्यंतरदशा"),
    ):
        old, new = _planet(prev.get(key)), _planet(entry.get(key))
        if old and new and old != new:
            en, hi = PLANETS[new]
            changes.append((f"{en_label} transitions to {en}", f"{hi_label}: {hi}"))
    for key, en_label, hi_label in (
        ("ju_sign", "Jupiter", "गुरु"),
        ("sa_sign", "Saturn", "शनि"),
    ):
        old_sign = _integer(prev.get(key), 1, 12)
        new_sign = _integer(entry.get(key), 1, 12)
        if old_sign and new_sign and old_sign != new_sign:
            en, hi = SIGNS[new_sign - 1]
            changes.append((f"{en_label} transits into {en}", f"{hi_label} {hi} राशि में"))
    if not changes:
        return "", ""
    en, hi = _join(changes)
    return (
        f"Compared with the preceding snapshot, the following factors have changed: {en}.",
        f"पूर्ववर्ती मध्यवर्षीय स्थिति की तुलना में परिवर्तन: {hi}।",
    )


def _focus(
    sources: dict[int, list[str]], stage: str
) -> tuple[list[int], list[dict[str, Any]]]:
    priority = {h: i for i, h in enumerate((10, 7, 2, 11, 5, 9, 4, 1, 3, 6, 8, 12))}
    ordered = sorted(
        sources,
        key=lambda h: (
            -len(sources[h]),
            -int("DASHA_LORDSHIP" in sources[h]),
            priority[h],
        ),
    )
    selected = ordered[:3]
    traces = [
        {
            "house": h,
            "families": list(sources[h]),
            "theme": {"en": _house_topic(h, stage)[0], "hi": _house_topic(h, stage)[1]},
        }
        for h in selected
    ]
    return selected, traces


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
    birth_time_confidence: dict[str, Any] | None = None,
) -> dict[str, Any]:
    yr = int(entry["year"])
    age = _age_on_july1(yr, birth_date, birth_year)
    stage = _life_stage(age)
    if birth_date is None and age is not None and _life_stage(age - 1) != stage:
        stage = "unknown"
    phase = "PAST" if yr < current_year else "PRESENT" if yr == current_year else "FUTURE"
    prebirth = (
        date(yr, 7, 1) < birth_date
        if birth_date is not None
        else birth_year is not None and yr < birth_year
    )
    if "snapshot_status" in entry:
        prebirth = entry["snapshot_status"] == "PREBIRTH"
    if prebirth:
        age, stage = None, "unknown"
    if yr != current_year:
        evidence_summary = None
        health_domain_evidence = None
    conf = birth_time_confidence
    if conf is None and evidence_summary:
        raw_conf = evidence_summary.get("birth_time_confidence")
        conf = raw_conf if isinstance(raw_conf, dict) else None
    stable = _stable_lagna(conf) and _integer(asc_sign, 1, 12) is not None
    md, ad, pd = (_planet(entry.get(key)) for key in ("md", "ad", "pd"))
    pmap = planet_map or {}
    md_data, ad_data = pmap.get(md, {}), pmap.get(ad, {})
    md_h = _integer(md_data.get("house_whole"), 1, 12) or 0
    ad_h = _integer(ad_data.get("house_whole"), 1, 12) or 0
    md_own = _owned_houses(md, asc_sign) if stable else []
    ad_own = _owned_houses(ad, asc_sign) if stable else []
    axis_num, axis_cat, axis_en, axis_hi = _axis_summary(
        md_h if stable else 0, ad_h if stable else 0
    )
    ju_sign = _integer(entry.get("ju_sign"), 1, 12)
    sa_sign = _integer(entry.get("sa_sign"), 1, 12)
    ju_house = (ju_sign - asc_sign) % 12 + 1 if ju_sign and stable else 0
    sa_house = (sa_sign - asc_sign) % 12 + 1 if sa_sign and stable else 0
    dt_houses = _double_transit(ju_house, sa_house)
    # Keep the legacy top-two display field, with the complete convergence in the trace.
    top_dt = sorted(dt_houses, key=lambda h: (h not in (1, 4, 5, 7, 9, 10, 11), h))[:2]
    ju_bav = _integer(entry.get("ju_bav"), 0, 8)
    sa_bav = _integer(entry.get("sa_bav"), 0, 8)
    ju_sav = _integer(entry.get("ju_sav", entry.get("sav_ju")), 0, 56)
    sa_sav = _integer(entry.get("sa_sav", entry.get("sav_sa")), 0, 56)

    paragraphs: list[Pair] = []
    focus_trace: list[dict[str, Any]] = []
    guidance: list[Pair] = []
    upaya: list[Pair] = []
    same_period = bool(
        prev_entry
        and md
        and ad
        and _planet(prev_entry.get("md")) == md
        and _planet(prev_entry.get("ad")) == ad
    )
    previous_snapshot = prev_entry
    if prev_entry:
        previous_year = _integer(prev_entry.get("year"), 1, 9999)
        if (
            previous_year is None
            or (birth_date is not None and date(previous_year, 7, 1) < birth_date)
            or (birth_date is None and birth_year is not None and previous_year < birth_year)
        ):
            previous_snapshot = None
            same_period = False
    if prebirth:
        paragraphs.append((
            "The July 1 snapshot precedes birth. No personal period interpretation is applicable.",
            "१ जुलाई की यह स्थिति जन्म से पूर्व की है। व्यक्तिगत दशा-फल की व्याख्या यहाँ लागू नहीं होती।",
        ))
        top_dt, dt_houses = [], []
        axis_num, axis_cat = 0, "UNKNOWN"
        evidence_summary = None
    else:
        if age is None:
            stage = "unknown"
        if md and ad:
            me, mh = PLANETS[md]
            ae, ah = PLANETS[ad]
            pe, ph = _planet_name(pd)
            pd_en = f", with {pe} Pratyantardasha" if pd else ""
            pd_hi = f" तथा {ph} की प्रत्यंतरदशा" if pd else ""
            if same_period:
                paragraphs.append((
                    f"The July 1 snapshot again shows {me} Mahadasha through {ae} "
                    f"Antardasha{pd_en}. Compare the transit contacts rather than treating "
                    "the repeated period as a new event.",
                    f"१ जुलाई को पुनः {mh} की महादशा में {ah} की अंतर्दशा"
                    f"{pd_hi} सक्रिय है। इस समान दशा-स्थिति में नए फल का दावा करने "
                    "के बजाय गोचर-संबंधों की तुलना करें।",
                ))
            else:
                paragraphs.append((
                    f"At the July 1 snapshot, {me} Mahadasha operates through {ae} Antardasha"
                    f"{pd_en}. The reading concerns the prevailing period, not the entire calendar year.",
                    f"१ जुलाई की गणितीय स्थिति में {mh} की महादशा में {ah} की अंतर्दशा"
                    f"{pd_hi} सक्रिय है। यह मध्यवर्षीय दशा-विचार है, पूरे वर्ष का निश्चित फलादेश नहीं।",
                ))
        else:
            paragraphs.append((
                "The active Dasha hierarchy is incomplete. A specific period reading is withheld.",
                "सक्रिय दशा-क्रम की जानकारी अपूर्ण है; अतः विशिष्ट दशा-फल नहीं दिया गया है।",
            ))
        if not stable:
            paragraphs.append((
                "Lagna-dependent house interpretations are withheld because the supplied "
                "birth-time stability does not establish a stable Ascendant.",
                "लग्न की स्थिरता उपलब्ध जन्म-समय के आधार पर स्थापित नहीं है; "
                "इसलिए लग्न-आश्रित भाव-फल स्थगित रखे गए हैं।",
            ))
        elif conf is None or "confidence.lagna" not in conf:
            paragraphs.append((
                "House interpretations are conditional on the supplied birth time.",
                "भाव-संबंधी व्याख्या दिए गए जन्म-समय की शुद्धता पर निर्भर है।",
            ))
        lord_states = [_planet_description(md, md_data, md_own, stable)] if md else []
        if ad and ad != md:
            lord_states.append(_planet_description(ad, ad_data, ad_own, stable))
        descriptions = [x for x in lord_states if x[0]]
        if descriptions:
            paragraphs.append((
                "Natal basis: " + " ".join(x[0] for x in descriptions),
                "जन्मकुंडली का आधार: " + " ".join(x[1] for x in descriptions),
            ))
        period_planets = [(md, md_data)] if md else []
        if ad and ad != md:
            period_planets.append((ad, ad_data))
        reading = _condition_reading(period_planets)
        if reading[0] and not same_period:
            paragraphs.append(reading)
        if md and ad:
            if same_period and axis_cat != "UNKNOWN":
                paragraphs.append((
                    f"The natal MD–AD house relationship remains {axis_cat}.",
                    f"जन्मकालीन महादशा–अंतर्दशा का भाव-संबंध {axis_cat} यथावत है।",
                ))
            else:
                paragraphs.append((axis_en, axis_hi))
        sources: dict[int, list[str]] = {}
        if stable:
            for family, houses in (
                ("DASHA_LORDSHIP", md_own + ad_own),
                ("DASHA_PLACEMENT", [md_h, ad_h]),
                ("DOUBLE_TRANSIT", dt_houses),
            ):
                for house in sorted(set(houses)):
                    if 1 <= house <= 12:
                        sources.setdefault(house, []).append(family)
        selected, focus_trace = _focus(sources, stage)
        if selected:
            en, hi = _join([_house_topic(h, stage) for h in selected])
            en_h, hi_h = _join([_house_name(h) for h in selected])
            paragraphs.append((
                f"The principal areas of attention are {en}. These themes follow from "
                f"the identified house links ({en_h}); emphasis is not a guarantee of outcomes.",
                f"विशेष विचारणीय विषय हैं — {hi}। इनका आधार {hi_h} से प्राप्त "
                "संबंध हैं; भाव-सक्रियता मात्र से किसी घटना की निश्चितता सिद्ध नहीं होती।",
            ))
            overlap = [
                h for h in selected
                if "DOUBLE_TRANSIT" in sources[h]
                and any(family.startswith("DASHA_") for family in sources[h])
            ]
            if overlap:
                oe, oh = _join([_house_name(h) for h in overlap])
                paragraphs.append((
                    f"The Dasha involvement and double transit converge on the {oe}, "
                    "making these themes more relevant to the snapshot, without establishing polarity.",
                    f"{oh} से दशा एवं दोहरे गोचर दोनों का संबंध है। इससे मध्यवर्षीय "
                    "विचार में इन विषयों की प्रासंगिकता बढ़ती है; शुभाशुभ फल निश्चित नहीं होता।",
                ))
            guidance.append(HOUSES[selected[0]].guidance)
            if stage in ("childhood", "youth"):
                guidance = [(
                    "Maintain a realistic study schedule and discuss significant choices "
                    "with a trusted adult or mentor.",
                    "अध्ययन की व्यावहारिक समय-सारणी बनाएँ और महत्वपूर्ण विकल्पों पर "
                    "विश्वसनीय अभिभावक या मार्गदर्शक से विचार-विमर्श करें।",
                )]
        transits: list[Pair] = []
        for name, sign, house, bav, sav in (
            ("JU", ju_sign, ju_house, ju_bav, ju_sav),
            ("SA", sa_sign, sa_house, sa_bav, sa_sav),
        ):
            if not sign:
                continue
            ne, nh = PLANETS[name]
            se, sh = SIGNS[sign - 1]
            house_en = f", {_house_name(house)[0]}" if house else ""
            house_hi = f", {_house_name(house)[1]}" if house else ""
            ve, vh = _av_text(bav, sav) if stable else ("", "")
            transits.append((f"{ne} in {se}{house_en}{ve}", f"{nh} {sh} राशि{house_hi}{vh}"))
        if transits:
            en, hi = _join(transits)
            if dt_houses:
                den, dhi = _join([_house_name(h) for h in dt_houses])
                detail_en = f" Their sign-based Double Transit contacts the {den}."
                detail_hi = f" गुरु-शनि के संयुक्त गोचर का संबंध {dhi} से है।"
            else:
                detail_en = detail_hi = ""
            paragraphs.append((f"Transit basis: {en}.{detail_en}", f"गोचर आधार: {hi}।{detail_hi}"))
        if stage == "senior":
            paragraphs.append((
                "Consider how these themes fit your current commitments and any retirement plans.",
                "इन विषयों को अपने वर्तमान दायित्वों और सेवानिवृत्ति की योजनाओं के संदर्भ में देखें।",
            ))
        if not pmap:
            paragraphs.append((
                "Natal planet data is incomplete. Natal conditions cannot be assessed.",
                "जन्मकालीन ग्रहों का विवरण अधूरा है। उनकी स्थिति का आकलन संभव नहीं है।",
            ))
        shift = _snapshot_shifts(entry, previous_snapshot)
        if shift[0]:
            paragraphs.append(shift)
        if evidence_summary and stable:
            se, sh = _domain_list(evidence_summary.get("supporting_domains"), stage)
            ce, ch = _domain_list(evidence_summary.get("caution_domains"), stage)
            ev_parts: list[Pair] = []
            if se:
                ev_parts.append((f"supportive classification: {se}", f"सहायक वर्गीकरण: {sh}"))
            if ce:
                ev_parts.append((f"cautious classification: {ce}", f"सावधानी-सूचक वर्गीकरण: {ch}"))
            if ev_parts:
                en, hi = _join(ev_parts)
                paragraphs.append((
                    f"Evidence balance: the request-date timing model reports {en}. "
                    "These are separate from the July 1 assessment.",
                    f"साक्ष्य संतुलन: अनुरोध की तिथि के समय-मॉडल में {hi}। "
                    "यह १ जुलाई के दशा-विचार से अलग है।",
                ))
            elif not health_domain_evidence:
                paragraphs.append((
                    "Evidence balance: no additional domain interpretation is asserted.",
                    "साक्ष्य संतुलन: किसी अतिरिक्त जीवन-क्षेत्र का निष्कर्ष नहीं दिया गया है।",
                ))
        health = _health_line_from_domain(health_domain_evidence) if stable else ("", "")
        if health[0]:
            paragraphs.append(health)
        if (
            stage in ("early_adult", "midlife", "senior")
            and md in UPAYA
            and str(md_data.get("dignity") or "").upper() == "DEBILITATED"
        ):
            upaya.append(UPAYA[md])
    en_text = "\n\n".join(p[0] for p in paragraphs if p[0])
    hi_text = "\n\n".join(p[1] for p in paragraphs if p[1])
    result: dict[str, Any] = {
        "phase": phase,
        "life_stage": stage,
        "age_at_year": age,
        "double_transit_houses": top_dt,
        "md_ad_axis": axis_num,
        "md_ad_axis_category": axis_cat,
        "snapshot_type": "MIDPOINT_JULY_1",
        "narrative": {"en": en_text, "hi": hi_text},
        "solutions": {
            "en": [p[0] for p in guidance + upaya],
            "hi": [p[1] for p in guidance + upaya],
        },
        "practical_guidance": {"en": [p[0] for p in guidance], "hi": [p[1] for p in guidance]},
        "traditional_upaya": {
            "en": [p[0] for p in upaya],
            "hi": [p[1] for p in upaya],
            "optional": True,
        },
        "vocab_version": VOCAB_VERSION,
        "narrative_basis": {
            "version": LEXICON_VERSION,
            "house_interpretations_available": stable and not prebirth,
            "lagna_stability_supplied": bool(conf and "confidence.lagna" in conf),
            "focus": focus_trace,
            "all_double_transit_houses": dt_houses,
            "same_period_as_previous_snapshot": same_period and not prebirth,
            "age_precision": "EXACT_DATE" if birth_date is not None else (
                "YEAR_ONLY_ESTIMATE" if birth_year is not None else "UNKNOWN"
            ),
            "prebirth": prebirth,
        },
        "interpretation_disclaimer": {
            "en": "Traditional Jyotish interpretation; not a validated event probability "
            "or a substitute for qualified medical, financial or legal advice.",
            "hi": "यह पारंपरिक ज्योतिषीय व्याख्या है, घटना की प्रमाणित संभावना या "
            "योग्य चिकित्सकीय, आर्थिक अथवा कानूनी परामर्श का विकल्प नहीं।",
        },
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
    birth_time_confidence: dict[str, Any] | None = None,
) -> list[dict[str, Any]]:
    pmap = {str(p["id"]): p for p in (planets or []) if isinstance(p, dict) and "id" in p}
    enriched: list[dict[str, Any]] = []
    prev: dict[str, Any] | None = None
    conf = birth_time_confidence
    if conf is None and current_year_evidence:
        raw_conf = current_year_evidence.get("birth_time_confidence")
        conf = raw_conf if isinstance(raw_conf, dict) else None
    for entry in yearly_outlook:
        item = dict(entry)
        item.pop("evidence_trace", None)
        periods = entry.get("vimshottari_periods") or []
        if periods:
            # UTC start dates keep the display compact. API windows retain exact boundaries.
            item["period_starts"] = {
                lang: [
                    str(period["start_utc"])[:10] + " · " + " / ".join(
                        PLANETS.get(str(period.get(key)), ("—", "—"))[i]
                        for key in ("md", "ad", "pd")
                    )
                    for period in periods
                ]
                for i, lang in enumerate(("en", "hi"))
            }
        is_current = int(entry["year"]) == current_year
        item.update(build_yearly_narrative(
            entry,
            current_year=current_year,
            prev_entry=prev,
            asc_sign=asc_sign,
            planet_map=pmap,
            evidence_summary=current_year_evidence if is_current else None,
            birth_year=birth_year,
            birth_date=birth_date,
            health_domain_evidence=health_domain_evidence if is_current else None,
            birth_time_confidence=conf,
        ))
        enriched.append(item)
        prev = entry
    return enriched
