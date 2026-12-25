"""V27: Unified Daily, Monthly, Annual (24-Section Calendar Year) & Lifetime Predictions."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import Any

from parashar.astrocore.dasha import to_datetime
from parashar.astrocore.kundali import Kundali
from parashar.contracts.ports import EphemerisConfig, EphemerisPort
from parashar.decision_intelligence.monthly_engine import generate_rule_driven_monthly
from parashar.knowledge.hindi_jyotish_dict import GRAHA_NAMES_HI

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
        k, eph, cfg,
        latitude=latitude, longitude=longitude, zone=zone,
        start_year=year, start_month=1, months=12,
        gender=gender, varga_stability=varga_stability,
    )
    mds = sorted({m["md"] for m in monthly})
    ads = sorted({m["ad"] for m in monthly})
    pds = list(dict.fromkeys(ap["pd"] for m in monthly for ap in m["active_periods"]))
    fav_months = [m["month"] for m in monthly if len(m["supporting_evidence"]) > len(m["opposing_evidence"])]
    cau_months = [m["month"] for m in monthly if len(m["opposing_evidence"]) >= len(m["supporting_evidence"])]
    unique_hi_bodies = len({m["text"]["hi"] for m in monthly})

    sections: dict[str, dict[str, Any]] = {}
    for code, title in _ANNUAL_24_SECTIONS:
        if code == "01":
            body = f"वर्ष {year} में {', '.join(GRAHA_NAMES_HI.get(x, x) for x in mds)} महादशा व {', '.join(GRAHA_NAMES_HI.get(x, x) for x in ads)} अन्तर्दशा के अंतर्गत कुल {len(pds)} प्रत्यन्तर दशाएँ सक्रिय रहेंगी।"
        elif code == "04":
            body = f"सक्रिय महादशा: {', '.join(GRAHA_NAMES_HI.get(x, x) for x in mds)}।"
        elif code == "05":
            body = f"सक्रिय अन्तर्दशा: {', '.join(GRAHA_NAMES_HI.get(x, x) for x in ads)}।"
        elif code == "06":
            body = f"प्रत्यन्तर क्रम: {' → '.join(GRAHA_NAMES_HI.get(x, x) for x in pds)}।"
        elif code == "19":
            body = " | ".join(f"{m['title']['hi']}: {m['text']['hi']}" for m in monthly)
        elif code == "20":
            body = f"अनुकूल सापेक्ष माह: {', '.join(fav_months) if fav_months else 'मिश्रित वर्ष'}।"
        elif code == "21":
            body = f"अतिरिक्त सतर्कता वाले माह: {', '.join(cau_months) if cau_months else 'कोई विशेष एकतरफा बाधा नहीं'}।"
        elif code == "22":
            body = monthly[0]["practical_guidance"]["hi"]
        elif code == "23":
            body = monthly[0]["traditional_upaya"]["hi"]
        elif code == "24":
            body = f"गणना: Lahiri Ayanamsa · DE440s · स्रोत: {', '.join(sorted({s for m in monthly for s in m['source_references']})[:8])}।"
        else:
            body = monthly[0]["text"]["hi"]
        sections[code] = {"title_hi": title, "content_hi": body}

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
    m = generate_rule_driven_monthly(
        k, eph, cfg,
        latitude=latitude, longitude=longitude, zone=zone,
        start_year=day_utc.year, start_month=day_utc.month, months=1,
    )[0]
    return {
        "date_utc": day_utc.date().isoformat(),
        "md": m["md"],
        "ad": m["ad"],
        "pd": m["pd"],
        "summary": m["plain_narrative"],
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
