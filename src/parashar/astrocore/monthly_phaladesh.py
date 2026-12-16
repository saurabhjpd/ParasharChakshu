"""Human-astrologer style monthly Phaladesh (< 100 words) from MD/AD/PD + Gochara."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from fractions import Fraction
from typing import Any

from parashar.astrocore.dasha import DashaResult, running_at
from parashar.astrocore.vargas import whole_sign_house
from parashar.contracts.ports import EphemerisConfig, EphemerisPort
from parashar.timeephem.timeconv import julian_day_ut

_HI_PLANETS: dict[str, str] = {
    "SU": "सूर्य",
    "MO": "चंद्र",
    "MA": "मंगल",
    "ME": "बुध",
    "JU": "गुरु",
    "VE": "शुक्र",
    "SA": "शनि",
    "RA": "राहु",
    "KE": "केतु",
}

_EN_PLANETS: dict[str, str] = {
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

_HI_MONTHS = (
    "",
    "जनवरी",
    "फरवरी",
    "मार्च",
    "अप्रैल",
    "मई",
    "जून",
    "जुलाई",
    "अगस्त",
    "सितंबर",
    "अक्टूबर",
    "नवंबर",
    "दिसंबर",
)

_EN_MONTHS = (
    "",
    "January",
    "February",
    "March",
    "April",
    "May",
    "June",
    "July",
    "August",
    "September",
    "October",
    "November",
    "December",
)

_HI_HOUSE_ORD = {
    1: "प्रथम",
    2: "द्वितीय",
    3: "तृतीय",
    4: "चतुर्थ",
    5: "पंचम",
    6: "षष्ठ",
    7: "सप्तम",
    8: "अष्टम",
    9: "नवम",
    10: "दशम",
    11: "एकादश",
    12: "द्वादश",
}

_HI_POSITIVE: dict[str, str] = {
    "SU": "कार्यक्षेत्र में मान-सम्मान, अधिकारी-सहयोग और आत्मविश्वास बढ़ेगा",
    "MO": "मन प्रसन्न रहेगा, घर-परिवार का सुख और मित्रों का सहयोग मिलेगा",
    "MA": "साहस और पराक्रम से रुके हुए काम तेजी से पूरे होंगे",
    "ME": "बुद्धि-विवेक, संवाद और व्यापारिक निर्णयों से अच्छा लाभ मिलेगा",
    "JU": "भाग्य का साथ, शुभ कार्यों में प्रगति और बड़ों का मार्गदर्शन मिलेगा",
    "VE": "सुख-सुविधा, धन लाभ और पारिवारिक जीवन में मधुरता बढ़ेगी",
    "SA": "निरंतर परिश्रम से कार्यक्षेत्र में मजबूती और स्थायी लाभ मिलेगा",
    "RA": "नए अवसर, अचानक प्रगति और विदेश या तकनीक से जुड़े काम बनेंगे",
    "KE": "आध्यात्मिक शांति, गहन चिंतन और पुराने विवादों से राहत मिलेगी",
}

_EN_POSITIVE: dict[str, str] = {
    "SU": "professional recognition, leadership support, and confidence will rise",
    "MO": "emotional peace, domestic harmony, and support from well-wishers are favoured",
    "MA": "courage and decisive effort will help clear pending tasks quickly",
    "ME": "clear communication, analytical skill, and business judgment bring gains",
    "JU": "fortune, steady progress, and guidance from elders support your efforts",
    "VE": "comforts, financial flow, and warmth in relationships will improve",
    "SA": "disciplined hard work brings steady career stability and lasting results",
    "RA": "new avenues, unconventional breakthroughs, and external opportunities open up",
    "KE": "inner clarity, quiet focus, and relief from lingering complications are seen",
}

_HI_CAUTION_BY_SA_HOUSE: dict[int, str] = {
    1: "प्रथम शनि के कारण थकान व आलस्य से बचें",
    4: "चतुर्थ शनि के कारण घरेलू चिंता और भागदौड़ रह सकती है",
    8: "अष्टम शनि के कारण अनावश्यक खर्च और मानसिक तनाव से बचें",
    12: "द्वादश शनि के कारण व्यय पर नियंत्रण और नींद का ध्यान रखें",
}

_EN_CAUTION_BY_SA_HOUSE: dict[int, str] = {
    1: "avoid fatigue and overexertion under 1st-house Saturn",
    4: "manage domestic restlessness and extra workload under 4th-house Saturn",
    8: "guard against unexpected expenses and mental stress under 8th-house Saturn",
    12: "keep expenses in check and protect rest under 12th-house Saturn",
}

_HI_UPAYA: dict[str, str] = {
    "SU": "प्रातः सूर्य को अर्घ्य दें",
    "MO": "सोमवार को शिवलिंग पर जल अर्पित करें",
    "MA": "मंगलवार को हनुमान चालीसा का पाठ करें",
    "ME": "बुधवार को हरी मूंग या गौ सेवा करें",
    "JU": "गुरुवार को चने की दाल या पीले फल का दान करें",
    "VE": "शुक्रवार को सफेद मिष्ठान्न या चावल का दान करें",
    "SA": "शनिवार को तिल के तेल का दीपक जलाएं",
    "RA": "पक्षियों को दाना डालें और वाणी शांत रखें",
    "KE": "कुत्ते को रोटी दें और ध्यान-प्रार्थना करें",
}

_EN_UPAYA: dict[str, str] = {
    "SU": "Offer water to the rising Sun",
    "MO": "Offer water to Lord Shiva on Mondays",
    "MA": "Recite Hanuman Chalisa on Tuesdays",
    "ME": "Feed green fodder or donate green gram on Wednesdays",
    "JU": "Donate chana dal or yellow fruits on Thursdays",
    "VE": "Donate white sweets or rice on Fridays",
    "SA": "Light a sesame-oil lamp on Saturdays",
    "RA": "Feed birds and keep speech calm",
    "KE": "Offer food to stray dogs and practice quiet prayer",
}


def _to_devanagari_digits(text: str) -> str:
    return text.translate(str.maketrans("0123456789", "०१२३४५६७८९"))


def generate_monthly_phaladesh(
    eph: EphemerisPort,
    cfg: EphemerisConfig,
    dasha: DashaResult,
    birth_utc: datetime,
    start_utc: datetime,
    natal_lagna_sign: int,
    natal_moon_sign: int,
    months: int = 12,
) -> list[dict[str, Any]]:
    """Generate human-astrologer style monthly predictions (<100 words) from MD/AD/PD & Gochara."""
    rows: list[dict[str, Any]] = []
    yr = start_utc.year
    mo = start_utc.month
    for idx in range(months):
        cur_mo = ((mo - 1 + idx) % 12) + 1
        cur_yr = yr + ((mo - 1 + idx) // 12)
        mid_dt = datetime(cur_yr, cur_mo, 15, 12, 0, tzinfo=UTC)
        if mid_dt < birth_utc:
            mid_dt = birth_utc + timedelta(days=15 * (idx + 1))

        sec = Fraction(max(0, int((mid_dt - birth_utc).total_seconds())))
        vpath = running_at(dasha, sec)
        lords = [p.lords[0 if i == 0 else i] for i, p in enumerate(vpath)]
        md = lords[0] if len(lords) > 0 else dasha.birth_lord
        ad = lords[1] if len(lords) > 1 else md
        pd = lords[2] if len(lords) > 2 else ad

        jd = float(julian_day_ut(mid_dt))
        t_pos = {p.body: p for p in eph.positions(jd, cfg)}
        ju_s = int(t_pos["JU"].longitude // 30.0) + 1
        sa_s = int(t_pos["SA"].longitude // 30.0) + 1
        ju_h = whole_sign_house(ju_s, natal_lagna_sign)
        sa_h = whole_sign_house(sa_s, natal_lagna_sign)
        sa_from_moon = whole_sign_house(sa_s, natal_moon_sign)

        md_hi, ad_hi, pd_hi = _HI_PLANETS[md], _HI_PLANETS[ad], _HI_PLANETS[pd]
        md_en, ad_en, pd_en = _EN_PLANETS[md], _EN_PLANETS[ad], _EN_PLANETS[pd]
        sa_ord_hi = _HI_HOUSE_ORD[sa_h]

        hi_pos = _HI_POSITIVE[ad]
        en_pos = _EN_POSITIVE[ad]

        if sa_h in _HI_CAUTION_BY_SA_HOUSE:
            hi_caution = _HI_CAUTION_BY_SA_HOUSE[sa_h]
            en_caution = _EN_CAUTION_BY_SA_HOUSE[sa_h]
        elif sa_from_moon in (12, 1, 2):
            hi_caution = "साढ़ेसाती के प्रभाव से जल्दबाजी और अनावश्यक विवाद से बचें"
            en_caution = "avoid haste and avoidable disputes during Sade Sati transit"
        else:
            hi_caution = "परिवार में वाणी पर संयम रखें और बड़ा निर्णय सोच-समझकर लें"
            en_caution = "keep speech measured at home and weigh major decisions calmly"

        upaya_planet = "SA" if sa_h in (1, 4, 8, 12) else ad
        hi_upaya = _HI_UPAYA[upaya_planet]
        en_upaya = _EN_UPAYA[upaya_planet]

        hi_title = f"{_HI_MONTHS[cur_mo]} {_to_devanagari_digits(str(cur_yr))} — मासिक फलादेश"
        hi_basis = f"{md_hi} महादशा · {ad_hi} अंतर · {pd_hi} प्रत्यंतर · शनि {sa_ord_hi} गोचर"
        text_hi = (
            f"इस माह {md_hi} की महादशा में {ad_hi} का अंतर और {pd_hi} का प्रत्यंतर चल रहा है। "
            f"इसके प्रभाव से {hi_pos}। {hi_caution}। "
            f"उपाय: {hi_upaya}।"
        )

        en_title = f"{_EN_MONTHS[cur_mo]} {cur_yr} — Monthly Phaladesh"
        en_basis = f"{md_en} MD · {ad_en} AD · {pd_en} PD · Saturn {sa_h}H Transit"
        text_en = (
            f"This month runs under {md_en} Mahadasha, {ad_en} Antardasha, and {pd_en} Pratyantar. "
            f"Accordingly, {en_pos}. Also, {en_caution}. "
            f"Upaya: {en_upaya}."
        )

        rows.append(
            {
                "month": f"{cur_yr:04d}-{cur_mo:02d}",
                "md": md,
                "ad": ad,
                "pd": pd,
                "ju_house": ju_h,
                "sa_house": sa_h,
                "sa_from_moon": sa_from_moon,
                "title": {"hi": hi_title, "en": en_title},
                "basis": {"hi": hi_basis, "en": en_basis},
                "text": {"hi": text_hi, "en": text_en},
                "word_count": {
                    "hi": len(text_hi.split()),
                    "en": len(text_en.split()),
                },
            }
        )
    return rows
