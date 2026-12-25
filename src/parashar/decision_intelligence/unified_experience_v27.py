"""V27: Unified Daily, Monthly, Annual (24-Section Calendar Year) & Lifetime Predictions."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import Any
from zoneinfo import ZoneInfo

from parashar.astrocore.annual_timing import PredictionDateError, offset
from parashar.astrocore.dasha import running_at, to_datetime
from parashar.astrocore.kundali import Kundali
from parashar.contracts.ports import EphemerisConfig, EphemerisPort
from parashar.decision_intelligence.monthly_engine import generate_rule_driven_monthly
from parashar.knowledge.hindi_jyotish_dict import GRAHA_NAMES_EN, GRAHA_NAMES_HI

_SIGN_NAMES_HI: tuple[str, ...] = (
    "",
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

_ANNUAL_24_SECTIONS: tuple[tuple[str, str], ...] = (
    ("01", "वर्ष का संक्षिप्त फलादेश"),
    ("02", "जन्मकुंडली का मूल आधार"),
    ("03", "ग्रहबल एवं विशेष योग"),
    ("04", "वर्ष की महादशा"),
    ("05", "वर्ष की अन्तर्दशा"),
    ("06", "प्रत्यन्तरदशा परिवर्तन"),
    ("07", "प्रमुख गोचर"),
    ("08", "व्यवसाय एवं नौकरी"),
    ("09", "पदोन्नति एवं प्रतिष्ठा"),
    ("10", "धन एवं आय"),
    ("11", "व्यय एवं आर्थिक दायित्व"),
    ("12", "भूमि, भवन एवं वाहन"),
    ("13", "विवाह एवं दाम्पत्य"),
    ("14", "परिवार एवं सन्तान"),
    ("15", "शिक्षा एवं ज्ञान"),
    ("16", "यात्रा एवं विदेश"),
    ("17", "स्वास्थ्य एवं दिनचर्या संबंधी सावधानियाँ"),
    ("18", "आध्यात्मिक एवं धार्मिक प्रवृत्ति"),
    ("19", "जनवरी से दिसम्बर तक मासिक फलादेश"),
    ("20", "विशेष अनुकूल समय"),
    ("21", "सावधानी के समय"),
    ("22", "व्यावहारिक मार्गदर्शन"),
    ("23", "पारम्परिक उपाय, जहां उचित हों"),
    ("24", "गणना एवं स्रोत संबंधी विवरण"),
)


_TITLES_EN = (
    "Year in brief",
    "Birth chart",
    "Planetary dignity",
    "Mahadashas",
    "Antardashas",
    "Pratyantardasha transitions",
    "Major transits",
    "Career and business",
    "Recognition",
    "Income",
    "Expenses and debt",
    "Property and vehicles",
    "Marriage and relationships",
    "Family",
    "Education",
    "Travel and relocation",
    "Health and routine",
    "Spiritual practice",
    "Monthly readings",
    "Supportive periods",
    "Periods requiring care",
    "Practical guidance",
    "Optional traditional practices",
    "Calculation notes",
)

_SECTION_EVENTS = {
    "08": (
        "employment",
        "job_change",
        "career_setbacks",
        "business_establishment",
        "business_expansion",
    ),
    "09": ("promotion", "professional_recognition"),
    "10": ("financial_gain",),
    "11": ("financial_pressure", "debt_repayment"),
    "12": ("property_acquisition", "vehicle_acquisition"),
    "13": ("marriage_opportunity", "relationship_difficulties"),
    "14": ("family_responsibilities",),
    "15": ("higher_education",),
    "16": ("foreign_travel", "foreign_settlement", "relocation"),
    "17": (),
    "18": ("spiritual_development",),
}


def _event_summary(monthly: list[dict[str, Any]], keys: tuple[str, ...]) -> tuple[str, str]:
    if not keys:
        return (
            "इस विषय के लिए अलग समय निर्धारण उपलब्ध नहीं है।",
            "No dedicated timing model is available for this topic.",
        )
    parts_hi, parts_en = [], []
    for prefix, hi, en in (
        ("SUPPORTED_ACTIVE_PERIOD", "अनुकूल संकेत", "Support"),
        ("CAUTIONARY_ACTIVE_PERIOD", "सावधानी", "Caution"),
        ("MIXED_PERIOD_EVIDENCE", "मिश्रित संकेत", "Mixed evidence"),
    ):
        months = []
        for month in monthly:
            intervals = month.get("interval_events") or [month["event_predictions"]]
            if any(
                events.get(key, {}).get("state", "").startswith(prefix)
                for events in intervals
                for key in keys
            ):
                months.append(month["month"])
        if months:
            parts_hi.append(hi + " — " + ", ".join(months))
            parts_en.append(en + " — " + ", ".join(months))
    return (
        ("। ".join(parts_hi) + "।", " · ".join(parts_en))
        if parts_hi
        else ("किसी विशेष महीने की पुष्टि नहीं हुई।", "No specific month is confirmed.")
    )


def build_unified_annual_v27(
    k: Kundali,
    eph: EphemerisPort,
    cfg: EphemerisConfig,
    *,
    year: int,
    latitude: float,
    longitude: float,
    zone: str,
    gender: str = "U",
    varga_stability: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Aggregate all 12 V22 rule-driven months into the 24 mandatory calendar-year sections."""
    monthly = generate_rule_driven_monthly(
        k,
        eph,
        cfg,
        latitude=latitude,
        longitude=longitude,
        zone=zone,
        start_year=year,
        start_month=1,
        months=12,
        gender=gender,
        varga_stability=varga_stability,
    )
    mds = list(dict.fromkeys(a["md"] for m in monthly for a in m["active_periods"]))
    ads = list(dict.fromkeys(a["ad"] for m in monthly for a in m["active_periods"]))
    pds = list(dict.fromkeys(ap["pd"] for m in monthly for ap in m["active_periods"]))
    fav_months = [
        m["month"] for m in monthly if len(m["supporting_evidence"]) > len(m["opposing_evidence"])
    ]
    cau_months = [
        m["month"] for m in monthly if len(m["opposing_evidence"]) >= len(m["supporting_evidence"])
    ]
    unique_hi_bodies = len({m["text"]["hi"] for m in monthly})

    lagna_s = int(k.lagna["sign"])
    lagna_hi = _SIGN_NAMES_HI[lagna_s] if 1 <= lagna_s <= 12 else str(lagna_s)
    moon_p = next((p for p in k.planets if p["id"] == "MO"), None)
    moon_s = int(moon_p["sign"]) if moon_p else lagna_s
    moon_hi = _SIGN_NAMES_HI[moon_s] if 1 <= moon_s <= 12 else str(moon_s)
    raw_nak = (k.panchang.get("nakshatra") or {}).get("name")
    if isinstance(raw_nak, dict):
        nak_name = str(raw_nak.get("hi") or raw_nak.get("en") or "")
    else:
        nak_name = str(raw_nak or "")
    exalted_ps = [
        GRAHA_NAMES_HI.get(p["id"], p["id"]) for p in k.planets if p.get("dignity") == "EXALTED"
    ]
    debilitated_ps = [
        GRAHA_NAMES_HI.get(p["id"], p["id"]) for p in k.planets if p.get("dignity") == "DEBILITATED"
    ]
    ju_houses = list(dict.fromkeys(f"भाव {m['ju_house']}" for m in monthly))
    sa_houses = list(dict.fromkeys(f"भाव {m['sa_house']}" for m in monthly))

    def english(lords: list[str]) -> str:
        return ", ".join(GRAHA_NAMES_EN.get(pid, pid) for pid in lords)

    def local_date(t: dict[str, Any]) -> str:
        return datetime.fromisoformat(t["at_utc"]).astimezone(ZoneInfo(zone)).date().isoformat()

    pd_trans_dates = [local_date(t) for m in monthly for t in m["intra_month_transitions"]]
    transits = [t for m in monthly for t in m["transit_changes"]]
    tr_trans_desc = [f"{GRAHA_NAMES_HI[t['planet']]} ({local_date(t)})" for t in transits]
    english_sections = {
        "01": f"{year} · Mahadasha {english(mds)} · Antardasha {english(ads)}",
        "02": f"Ascendant sign {lagna_s}, Moon sign {moon_s}",
        "03": " · ".join(
            label
            + " — "
            + (
                ", ".join(GRAHA_NAMES_EN[p["id"]] for p in k.planets if p.get("dignity") == value)
                or "none"
            )
            for label, value in (("Exalted", "EXALTED"), ("Debilitated", "DEBILITATED"))
        ),
        "04": english(mds),
        "05": english(ads),
        "06": ", ".join(pd_trans_dates) or "No transitions",
        "07": ", ".join(f"{GRAHA_NAMES_EN[t['planet']]} ({local_date(t)})" for t in transits)
        or "No Jupiter or Saturn sign changes.",
        "19": " | ".join(m["title"]["en"] + " — " + m["text"]["en"] for m in monthly),
        "20": ", ".join(fav_months) or "No clear supportive period",
        "21": ", ".join(cau_months) or "No clear caution period",
        "22": " ".join(dict.fromkeys(m["practical_guidance"]["en"] for m in monthly)),
        "23": " ".join(dict.fromkeys(m["traditional_upaya"]["en"] for m in monthly)),
        "24": f"Ayanamsa {cfg.ayanamsa}. Interpretations are unverified and do not affect scores.",
    }
    sections: dict[str, dict[str, Any]] = {}
    for code, title in _ANNUAL_24_SECTIONS:
        if code == "01":
            body = f"वर्ष {year} में {', '.join(GRAHA_NAMES_HI.get(x, x) for x in mds)} महादशा व {', '.join(GRAHA_NAMES_HI.get(x, x) for x in ads)} अन्तर्दशा के अंतर्गत कुल {len(pds)} प्रत्यन्तर दशाएँ सक्रिय रहेंगी।"
        elif code == "02":
            body = f"लग्न राशि {lagna_hi}, चन्द्र राशि {moon_hi}" + (
                f" तथा जन्म नक्षत्र {nak_name}।" if nak_name else "।"
            )
        elif code == "03":
            body = f"उच्च ग्रह: {', '.join(exalted_ps) if exalted_ps else 'कोई नहीं'}; नीच ग्रह: {', '.join(debilitated_ps) if debilitated_ps else 'कोई नहीं'}। वर्ग तालमेल व बल की गणना सक्रिय है।"
        elif code == "04":
            body = f"सक्रिय महादशा: {', '.join(GRAHA_NAMES_HI.get(x, x) for x in mds)}।"
        elif code == "05":
            body = f"सक्रिय अन्तर्दशा: {', '.join(GRAHA_NAMES_HI.get(x, x) for x in ads)}।"
        elif code == "06":
            body = f"प्रत्यन्तर क्रम: {' → '.join(GRAHA_NAMES_HI.get(x, x) for x in pds)} (प्रमुख परिवर्तन: {', '.join(pd_trans_dates) if pd_trans_dates else 'स्थिर'})।"
        elif code == "07":
            body = f"गुरु गोचर: {' → '.join(ju_houses)}; शनि गोचर: {' → '.join(sa_houses)}; राशि परिवर्तन: {', '.join(tr_trans_desc) if tr_trans_desc else 'वर्ष भर स्थिर'}।"
        elif code in _SECTION_EVENTS:
            body, english_sections[code] = _event_summary(monthly, _SECTION_EVENTS[code])
        elif code == "19":
            body = " | ".join(f"{m['title']['hi']}: {m['text']['hi']}" for m in monthly)
        elif code == "20":
            body = f"अनुकूल सापेक्ष माह: {', '.join(fav_months) if fav_months else 'मिश्रित वर्ष'}।"
        elif code == "21":
            body = f"अतिरिक्त सतर्कता वाले माह: {', '.join(cau_months) if cau_months else 'कोई विशेष एकतरफा बाधा नहीं'}।"
        elif code == "22":
            prac_unique = list(dict.fromkeys(m["practical_guidance"]["hi"] for m in monthly))
            body = " ".join(prac_unique[:4])
        elif code == "23":
            up_unique = list(dict.fromkeys(m["traditional_upaya"]["hi"] for m in monthly))
            body = " ".join(up_unique[:4])
        else:
            body = f"गणना: {cfg.ayanamsa} अयनांश · SME स्वीकृत नियम: 0 · स्रोत: {', '.join(sorted({s for m in monthly for s in m['source_references']})[:8])}।"
        sections[code] = {
            "title_hi": title,
            "content_hi": body,
            "title_en": _TITLES_EN[int(code) - 1],
            "content_en": english_sections[code],
        }

    return {
        "year": year,
        "timezone": zone,
        "monthly_count": len(monthly),
        "unique_monthly_bodies_hi": unique_hi_bodies,
        "monthly_predictions": monthly,
        "sections_24": sections,
    }


def build_daily_reading_v27(
    k: Kundali,
    eph: EphemerisPort,
    cfg: EphemerisConfig,
    *,
    day_utc: datetime,
    latitude: float,
    longitude: float,
    zone: str,
) -> dict[str, Any]:
    """Scoped daily reading that does not invent major life events from minor lunar shifts."""
    instant = day_utc.astimezone(UTC)
    path = running_at(k.dasha, offset(instant, k.birth_utc))
    if instant < k.birth_utc or len(path) < 3:
        raise PredictionDateError("Requested date is outside the available Dasha period")
    md, ad, pd = path[2].lords
    return {
        "date_utc": instant.date().isoformat(),
        "date_local": instant.astimezone(ZoneInfo(zone)).date().isoformat(),
        "md": md,
        "ad": ad,
        "pd": pd,
        "summary": {
            "hi": f"इस समय {GRAHA_NAMES_HI[md]} महादशा, {GRAHA_NAMES_HI[ad]} अन्तर्दशा और {GRAHA_NAMES_HI[pd]} प्रत्यन्तरदशा चल रही है।",
            "en": f"At the requested time, the active periods are {GRAHA_NAMES_EN[md]} Mahadasha, {GRAHA_NAMES_EN[ad]} Antardasha and {GRAHA_NAMES_EN[pd]} Pratyantardasha.",
        },
        "limitations": {
            "hi": "दैनिक संकेत सामान्य मानसिक व कार्य-लय दर्शाते हैं; बड़े जीवन-निर्णय केवल दैनिक गोचर से तय नहीं होते।",
            "en": "Daily notes reflect routine pace only; major life events are not inferred from single-day transits.",
        },
    }


def build_lifetime_overview_v27(k: Kundali, eph: EphemerisPort) -> dict[str, Any]:
    """Ephemeris-bounded lifetime Mahadasha overview; explicitly flags post-horizon limits."""
    jd_max = float(getattr(eph, "jd_max", 2471184.5))
    max_dt = datetime(1899, 12, 31, tzinfo=UTC) + timedelta(days=jd_max - 2415020.5)
    mds = [
        {
            "lord": p.lords[0],
            "start": to_datetime(k.birth_utc, p.start).isoformat(),
            "end": to_datetime(k.birth_utc, p.end).isoformat(),
        }
        for p in k.dasha.maha
    ]
    return {
        "lagna_sign": int(k.lagna["sign"]),
        "mahadashas": mds,
        "ephemeris_horizon_utc": max_dt.isoformat(),
        "unavailable_note": {
            "hi": f"{max_dt.year} के बाद का सटीक गोचर वर्तमान एफेमेरिस सीमा से बाहर है।",
            "en": f"Exact transit calculations beyond {max_dt.year} lie outside current ephemeris horizon.",
        },
    }
