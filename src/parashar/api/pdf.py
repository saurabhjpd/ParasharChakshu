"""High-density Vedic Jyotish Research Dossier PDF generator via WeasyPrint + HarfBuzz."""

from __future__ import annotations

from datetime import UTC, datetime
from html import escape
from typing import Any, Literal
from zoneinfo import ZoneInfo

from parashar.api.pdf_components import (
    fmt_digits,
    planet_abbr,
    planet_full,
    render_dasha_timeline,
    render_kundali_svg,
    render_sav_chart,
    section_header,
    sign_name,
)
from parashar.api.pdf_theme import build_css
from parashar.api.render import (
    render_east_indian_svg,
    render_south_indian_svg,
    render_sudarshan_chakra_svg,
)
from parashar.astrocore.charts import Chart
from parashar.astrocore.narrative_lexicon import DOMAINS as ANNUAL_DOMAINS
from parashar.astrocore.narrative_lexicon import PLANETS as ANNUAL_PLANETS
from parashar.astrocore.narrative_lexicon import SIGNS as ANNUAL_SIGNS
from parashar.contracts.panchang import SIGN_LORD
from parashar.contracts.zodiac import NAKSHATRAS

_DIGNITY_HI = {
    "EXALTED": "उच्च",
    "DEBILITATED": "नीच",
    "OWN": "स्वग्रही",
    "MOOLATRIKONA": "मूलत्रिकोण",
    "FRIEND": "मित्र",
    "ENEMY": "शत्रु",
    "NEUTRAL": "सम",
}
_PAKSHA_HI = {"SHUKLA": "शुक्ल", "KRISHNA": "कृष्ण"}
_MAITRI_HI = {
    "ADHI_MITRA": "अधिमित्र",
    "MITRA": "मित्र",
    "SAMA": "सम",
    "SHATRU": "शत्रु",
    "ADHI_SHATRU": "अधिशत्रु",
}
_MAITRI_EN = {
    "ADHI_MITRA": "A-Fr",
    "MITRA": "Fr",
    "SAMA": "Neu",
    "SHATRU": "En",
    "ADHI_SHATRU": "A-En",
}
_NODE_HI = {"MEAN": "माध्य राहु", "TRUE": "स्पष्ट राहु"}
_AVASTHA_HI = {
    # Baladi
    "BALA": "बाल",
    "KUMARA": "कुमार",
    "YUVA": "युवा",
    "VRIDDHA": "वृद्ध",
    "MRITA": "मृत",
    # Jagradadi
    "JAGRATA": "जाग्रत",
    "SWAPNA": "स्वप्न",
    "SUSHUPTI": "सुषुप्ति",
    # Deeptadi
    "DEEPTA": "दीप्त",
    "SWASTHA": "स्वस्थ",
    "MUDITA": "मुदित",
    "PRAMUDITA": "प्रमुदित",
    "SHANTA": "शान्त",
    "SHAKTA": "शक्त",
    "VIKALA": "विकल",
    "KHALA": "खल",
    "KOPA": "कोप",
    "KOPITA": "कोपित",
    "BHITA": "भीत",
    "DINA": "दीन",
    "DUKHA": "दुःख",
    "DUKHITA": "दुःखित",
    # Lajjitadi / General
    "SAMA": "सम",
    "ADHI": "अधि",
    "LAJJITA": "लज्जित",
    "GARVITA": "गर्वित",
    "KSHUDHITA": "क्षुधित",
    "TRISHITA": "तृषित",
    "KSHOBHITA": "क्षोभित",
    # Shayanadi
    "SHAYANA": "शयन",
    "UPAVESANA": "उपवेशन",
    "UPAVESHANA": "उपवेशन",
    "NETRAPANI": "नेत्रपाणि",
    "PRAKASHANA": "प्रकाशन",
    "GAMANA": "गमन",
    "AGAMANA": "आगमन",
    "SABHA": "सभा",
    "AGAMA": "आगम",
    "BHOJANA": "भोजन",
    "NRITYALIPSA": "नृत्यलिप्सा",
    "KAUTUKA": "कौतुक",
    "NIDRA": "निद्रा",
}


def _avastha_lbl(val: Any, hi: bool) -> str:
    raw = str(val or "").strip()
    if not hi:
        return raw
    return _AVASTHA_HI.get(raw.upper(), raw)


_BHAVA_HI = {"SRIPATI": "श्रीपति", "EQUAL": "समान", "PLACIDUS": "प्लैसिडस"}
_AYANAMSA_HI = {
    "LAHIRI": "लाहिड़ी (चित्रापक्ष)",
    "RAMAN": "रमण",
    "KP": "कृष्णमूर्ति (KP)",
    "KRISHNAMURTI": "कृष्णमूर्ति (KP)",
    "FAGAN_BRADLEY": "फ़ैगन-ब्रैडली",
    "TRUE_CHITRAPAKSHA": "सत्य चित्रापक्ष",
}
_ROLE_HI = {"YOGAKARAKA": "योगकारक", "BENEFIC": "शुभ", "NEUTRAL": "सम", "MALEFIC": "अशुभ"}
_YOGINI_HI = {
    "Mangala": "मंगला",
    "Pingala": "पिंगला",
    "Dhanya": "धान्या",
    "Bhramari": "भ्रामरी",
    "Bhadrika": "भद्रिका",
    "Ulka": "उल्का",
    "Siddha": "सिद्धा",
    "Sankata": "संकटा",
}
_KARAKA_HI = {
    "AK": "आत्मकारक",
    "AMK": "अमात्यकारक",
    "BK": "भ्रातृकारक",
    "MK": "मातृकारक",
    "PK": "पुत्रकारक",
    "GK": "ज्ञाति कारक",
    "DK": "दारकारक",
}
_DOM_HI = {
    "career": "कर्म / करियर",
    "wealth": "धन व संपत्ति",
    "relationships": "दांपत्य व संबंध",
    "education": "शिक्षा व विवेक",
    "health": "स्वास्थ्य व ऊर्जा",
    "siblings": "भाई-बहन / पराक्रम",
    "timing": "दशा व समय",
    "general": "सामान्य",
}


def _fmt_date(iso_utc: str, tz: ZoneInfo, dev: bool) -> str:
    dt = datetime.fromisoformat(iso_utc).astimezone(tz)
    return fmt_digits(dt.strftime("%Y-%m-%d"), dev)


def _fmt_dt(iso_utc: str, tz: ZoneInfo, dev: bool) -> str:
    dt = datetime.fromisoformat(iso_utc).astimezone(tz)
    return fmt_digits(dt.strftime("%Y-%m-%d %H:%M"), dev)


def _varga_companion_table(
    chart: Chart,
    lang: Literal["en", "hi"],
    dev: bool,
) -> str:
    hi = lang == "hi"
    cells = sorted(chart.cells, key=lambda c: c.house)
    lagna_sign = cells[0].rashi
    occ_rows = []
    for c in cells:
        if c.planets:
            pls = ", ".join(planet_abbr(p, lang) for p in c.planets)
            occ_rows.append(
                f"<tr><td>{fmt_digits(c.house, dev)}</td>"
                f"<td>{escape(sign_name(c.rashi, lang))}</td>"
                f"<td><strong>{escape(pls)}</strong></td></tr>"
            )
    return (
        f'<div style="font-size:7.6pt;margin:3px 0;"><strong>{"लग्न:" if hi else "Varga Lagna:"}</strong> '
        f"{escape(sign_name(lagna_sign, lang))}</div>"
        f'<table style="font-size:7.2pt;margin-bottom:2px;"><thead><tr>'
        f"<th>{'भाव' if hi else 'H'}</th><th>{'राशि' if hi else 'Sign'}</th><th>{'ग्रह' if hi else 'Planets'}</th>"
        f"</tr></thead><tbody>{''.join(occ_rows)}</tbody></table>"
    )


def _period_reading_html(
    reading: dict[str, Any], lang: Literal["en", "hi"], tz: ZoneInfo, dev: bool
) -> str:
    if not reading:
        return ""
    hi = lang == "hi"
    heading = "दशा फल" if hi else "Dasha reading"
    periods = " · ".join(
        f"{escape(planet_full(p['lord'], lang))} ({_fmt_date(p['start_utc'], tz, dev)} – {_fmt_date(p['end_utc_exclusive'], tz, dev)})"
        for p in reading["periods"]
    )
    lines = [
        f'<h3 class="sub-head">{heading}</h3>',
        f"<p>{periods}</p>",
        f"<p>{escape(reading['summary'][lang])}</p>",
    ]
    scenario = reading.get("scenario")
    if scenario:
        title = "लग्न · भाव स्वामित्व" if hi else "Lagna · House ownership"
        sign = sign_name(scenario["lagna"], lang)
        lords = []
        for pid in dict.fromkeys(scenario[level] for level in ("md", "ad", "pd")):
            houses = ", ".join(fmt_digits(h, dev) for h in scenario["lordships"].get(pid, []))
            owned = houses or ("अज्ञात" if hi else "Unknown")
            lords.append(f"{planet_full(pid, lang)} · {owned}")
        lines.append(
            f"<p><strong>{escape(sign)} {title}</strong><br>{escape(' | '.join(lords))}</p>"
        )

    def append_matches(groups: list[dict[str, Any]]) -> None:
        for group in groups:
            if group["status"] != "MATCH":
                continue
            label = (
                ("अनुकूल" if hi else "Favourable")
                if group["direction"] == "SUPPORT"
                else ("सावधानी" if hi else "Caution")
            )
            triggers = ", ".join(c[lang] for c in group["conditions"] if c["matched"])
            lines.append(
                f"<p><strong>{label} · {escape(triggers)}</strong> — {escape(group['reading'][lang])}</p>"
            )

    append_matches(reading["groups"])
    if reading["source"]:
        lines.append(
            "<p>"
            + (
                "ज्योतिष दशा-फल का असत्यापित अंश। केवल महादशा और अन्तर्दशा के लिए।"
                if hi
                else "Unverified excerpt from Jyotish Dasha-Phal. Applies to MD and AD only."
            )
            + "</p>"
        )
    elif reading.get("status") == "DERIVED_CLASSICAL":
        lines.append(
            "<p>"
            + (
                "सामान्य सिद्धान्तों से निकली व्याख्या।"
                if hi
                else "Interpretation derived from general principles."
            )
            + "</p>"
        )
    elif reading["general_rules"]:
        lines.append("<p>" + escape(reading["general_rules"][0]["text"][lang]) + "</p>")
    pd_groups = (reading.get("pratyantar") or {}).get("groups", [])
    if any(g["status"] == "MATCH" for g in pd_groups):
        context = (
            "प्रत्यन्तर्दशा का फल सामान्य सिद्धान्तों से निकाला गया है। इस तीन-स्तरीय क्रम का प्रत्यक्ष ग्रन्थांश उपलब्ध नहीं है। अंकों में कोई बदलाव नहीं होता।"
            if hi
            else "Pratyantardasha follows general principles. No direct passage covers this three-level combination. Scores are unchanged."
        )
        lines.append(f"<p><strong>{context}</strong></p>")
        append_matches(pd_groups)
    return "".join(lines)


def _render_v27_pdf_section(annual_v27: dict[str, Any] | None, *, lang: Literal["en", "hi"]) -> str:
    """Render V22 rule-driven monthly Phaladesh and V27 24-section annual summary for PDF."""
    if not annual_v27:
        return ""
    hi = lang == "hi"
    hdr = (
        "<h2>खण्ड १४ · समेकित मासिक एवं २४-खण्डीय वार्षिक फलादेश (V22–V27)</h2>"
        if hi
        else "<h2>SECTION 14 · UNIFIED MONTHLY &amp; 24-SECTION ANNUAL PHALADESH (V22–V27)</h2>"
    )
    monthly = annual_v27.get("monthly_predictions") or []
    m_cards = "".join(
        f"<div class='box' style='margin-bottom:6px;'>"
        f"<strong>{escape(str((m.get('title') or {}).get(lang) or (m.get('title') or {}).get('hi') or ''))}</strong> "
        f"<span class='muted'>({escape(str((m.get('basis') or {}).get(lang) or (m.get('basis') or {}).get('hi') or ''))})</span>"
        f"<p style='margin:4px 0 0 0;'>{escape(str((m.get('text') or {}).get(lang) or (m.get('text') or {}).get('hi') or ''))}</p>"
        f"</div>"
        for m in monthly
    )
    secs = annual_v27.get("sections_24") or {}
    s_rows = "".join(
        f"<tr><td><strong>{escape(str(code))}</strong></td>"
        f"<td>{escape(str(sec.get('title_' + lang) or ''))}</td>"
        f"<td>{escape(str(sec.get('content_' + lang) or ''))}</td></tr>"
        for code, sec in secs.items()
        if code != "19"
    )
    tbl = (
        f"<table><thead><tr><th>#</th><th>{'विषय' if hi else 'Section'}</th><th>{'विवरण' if hi else 'Summary'}</th></tr></thead><tbody>{s_rows}</tbody></table>"
        if s_rows
        else ""
    )
    return f"<div class='page-break'></div>{hdr}{m_cards}{tbl}"


def _build_html(
    data: dict[str, Any],
    charts: dict[str, Chart],
    statements: list[dict[str, Any]] | None,
    lang: Literal["en", "hi"],
    display_zone: str = "Asia/Kolkata",
    devanagari_digits: bool | None = None,
    extended_data: dict[str, Any] | None = None,
) -> str:
    hi = lang == "hi"
    dev = hi if devanagari_digits is None else devanagari_digits
    tz = ZoneInfo(display_zone)
    tz_lbl = (
        ("भारतीय समय" if hi else "IST")
        if display_zone == "Asia/Kolkata"
        else display_zone.rsplit("/", 1)[-1].replace("_", " ")
    )
    ext = extended_data or {}
    research_html = ""
    if research := ext.get("candidate_research"):
        label = "केवल शोध हेतु • अप्रमाणित • अंकों पर प्रभाव नहीं" if hi else "Research only • Unverified • Excluded from scores"
        matches = "मेल खाते नियम" if hi else "Matching rules"
        research_html = f"<p>{label}<br>{matches} {int(research['matched_count'])} / {int(research['total_rules_loaded'])}</p>"

    m = data["manifest"]
    inp = m["input"]
    cfg = m["config"]
    local_str = str(inp["local"])
    date_part, _, time_part = local_str.partition("T")
    fp_short = str(m.get("fingerprint", ""))[:12]
    lagna = data["lagna"]
    moon = next(p for p in data["planets"] if p["id"] == "MO")
    asc_sign = int(lagna["sign"])
    birth_dt = datetime.fromisoformat(local_str)

    subj = ext.get("subject_meta") or {}
    subject_name = str(subj.get("name") or inp.get("name") or "—").strip()
    father_name = str(subj.get("father_name") or "—").strip()
    mother_name = str(subj.get("mother_name") or "—").strip()
    place_name = str(subj.get("place_name") or "—").strip()
    gotra_name = str(subj.get("gotra") or "—").strip()

    gender_code = str(ext.get("gender") or inp.get("gender") or "O")
    gender_lbl = (
        {"M": "पुरुष (शुक्र कारक)", "F": "स्त्री (गुरु कारक)", "O": "सामान्य"}.get(gender_code, "सामान्य")
        if hi
        else {"M": "Male (VE)", "F": "Female (JU)", "O": "Neutral"}.get(gender_code, "Neutral")
    )
    ay_key = str(cfg.get("ayanamsa", "LAHIRI"))
    bh_key = str(cfg.get("bhava_system", "SRIPATI"))
    node_key = str(cfg.get("node", "MEAN")).upper()
    year_days_str = str(cfg.get("dasha_year_days", "365.25"))
    vers = m.get("versions") or {}
    eng_ver = str(vers.get("engine", "0.1.0"))
    ports_ver = str(vers.get("ports", "0.5.0"))
    ay_lbl = _AYANAMSA_HI.get(ay_key, ay_key) if hi else ay_key
    bh_lbl = _BHAVA_HI.get(bh_key, bh_key) if hi else bh_key
    node_lbl = _NODE_HI.get(node_key, node_key) if hi else f"{node_key.title()} Node"
    # Read actual computed ayanamsa_value from manifest config (never hardcoded fallback 23.72).
    ay_raw = cfg.get("ayanamsa_value", cfg.get("ayanamsa_deg", lagna.get("ayanamsa_deg", 0.0)))
    ay_deg = float(ay_raw)

    css = build_css(
        hi=hi,
        header_left="पराशर चक्षु · वैदिक कुंडली शोध प्रतिवेदन"
        if hi
        else "PARASHARCHAKSHU · Vedic Horoscope Dossier",
        header_right=f"{subject_name} · {fmt_digits(date_part, dev)} {fmt_digits(time_part[:5], dev)} ({tz_lbl})",
        footer_left=(
            f"Skyfield DE440s · इंजन v{eng_ver} (पोर्ट {ports_ver}) · {ay_lbl} {ay_deg:.4f}° · {node_lbl} · {bh_lbl} · वर्ष={year_days_str} · प्रमाणांक: {fp_short}"
            if hi
            else f"Skyfield DE440s · Engine v{eng_ver} (Ports {ports_ver}) · {ay_lbl} {ay_deg:.4f}° · {node_lbl} · {bh_lbl} · Yr={year_days_str}d · SHA-256: {fp_short}"
        ),
        page_word="पृष्ठ " if hi else "Page ",
    )

    pan = data["panchang"]
    ava = data["avakhada"]
    sm = ext.get("samvat_masa") or {}
    pak_raw = str(pan["tithi"]["paksha"]).upper()
    pak = _PAKSHA_HI.get(pak_raw, pan["tithi"]["paksha"]) if hi else pan["tithi"]["paksha"].title()
    conf = ext.get("confidence") or {}
    ik_obj = pan.get("ishta_kala") or {}
    ik_str = ik_obj.get("formatted", "—") if ik_obj.get("status") == "OK" else "—"
    bhayat_str = (pan.get("bhayat") or {}).get("formatted", "—")
    bhabhog_str = (pan.get("bhabhog") or {}).get("formatted", "—")
    bhogya_str = (pan.get("bhogya") or {}).get("formatted", "—")
    nak_el_pct = (pan.get("nakshatra") or {}).get("elapsed_pct", "—")
    tit_el_pct = (pan.get("tithi") or {}).get("elapsed_pct", "—")
    d_mode = data["dasha"].get("balance_mode", "ANGULAR")

    # ── SECTION 1: BIRTH INFORMATION, PANCHANGA & CALCULATION SUMMARY ──
    s1_html = f"""
    <div class="dossier-head">
      <div>
        <div class="dossier-title">{"पराशर चक्षु — संपूर्ण वैदिक कुंडली प्रतिवेदन" if hi else "PARASHARCHAKSHU — Comprehensive Vedic Horoscope Dossier"}</div>
        <div class="dossier-sub">{"निरयण ग्रह गणित · षोडश वर्ग · षड्बल · अष्टकवर्ग · पूर्ण विंशोत्तरी (१२० वर्ष) · जैमिनी · वार्षिक फल-विचार" if hi else "Sidereal Ephemeris · Shodashavarga · Shadbala · Ashtakavarga · Full 120-Yr Vimshottari · Jaimini · Annual Readings"}</div>
      </div>
      <div style="text-align:right;font-size:7.6pt;color:#525866;">
        {"जारी तिथि:" if hi else "Generated:"} {fmt_digits(datetime.now(tz).strftime("%Y-%m-%d %H:%M"), dev)} ({escape(tz_lbl)})
      </div>
    </div>

    {section_header("खण्ड १ · जन्म एवं गणना" if hi else "SECTION 1 · BIRTH & METHODOLOGY", "जन्म विवरण, पंचांग एवं गणना आधार" if hi else "Birth Information, Panchanga & Calculation Summary")}
    <div class="kv-grid">
      <div class="kv-cell"><span class="kv-lbl">{"जातक का नाम" if hi else "Name"}</span><span class="kv-val">{escape(subject_name)}</span></div>
      <div class="kv-cell"><span class="kv-lbl">{"पिता / माता" if hi else "Father / Mother"}</span><span class="kv-val">{escape(father_name)} / {escape(mother_name)}</span></div>
      <div class="kv-cell"><span class="kv-lbl">{"गोत्र / लिंग आधार" if hi else "Gotra / Profile"}</span><span class="kv-val">{escape(gotra_name)} · {escape(gender_lbl)}</span></div>
      <div class="kv-cell"><span class="kv-lbl">{"जन्म तिथि व समय" if hi else "Birth Date & Time"}</span><span class="kv-val">{fmt_digits(date_part, dev)} {fmt_digits(time_part[:8], dev)} ({tz_lbl})</span></div>
      <div class="kv-cell"><span class="kv-lbl">{"जन्म स्थान" if hi else "Birth Place"}</span><span class="kv-val">{escape(place_name)}</span></div>
      <div class="kv-cell"><span class="kv-lbl">{"अक्षांश / देशांतर" if hi else "Lat / Lon"}</span><span class="kv-val">{fmt_digits(f"{float(inp['latitude']):.4f}° उ., {float(inp['longitude']):.4f}° पू." if hi else f"{float(inp['latitude']):.4f}°N, {float(inp['longitude']):.4f}°E", dev)}</span></div>
      <div class="kv-cell"><span class="kv-lbl">{"लग्न एवं अंश" if hi else "Lagna & Degree"}</span><span class="kv-val">{escape(sign_name(asc_sign, lang))} · {fmt_digits(lagna["degree"], dev)}</span></div>
      <div class="kv-cell"><span class="kv-lbl">{"चन्द्र राशि / नक्षत्र" if hi else "Moon & Nakshatra"}</span><span class="kv-val">{escape(sign_name(int(moon["sign"]), lang))} · {escape(NAKSHATRAS[int(moon["nakshatra"]) - 1][1 if hi else 0])} ({fmt_digits(moon["pada"], dev)})</span></div>
      <div class="kv-cell"><span class="kv-lbl">{"संवत् / मास / पक्ष" if hi else "Samvat / Masa / Paksha"}</span><span class="kv-val">{fmt_digits(sm.get("vikram_samvat", "—"), dev)} · {escape(sm.get("masa", {}).get(lang, "—"))} · {escape(pak)}</span></div>
      <div class="kv-cell"><span class="kv-lbl">{"वार / तिथि" if hi else "Vara / Tithi"}</span><span class="kv-val">{escape(pan["vara"]["name"][lang])} · {escape(pan["tithi"]["name"][lang])}</span></div>
      <div class="kv-cell"><span class="kv-lbl">{"योग / करण" if hi else "Yoga / Karana"}</span><span class="kv-val">{escape(pan["yoga"]["name"][lang])} · {escape(pan["karana"]["name"][lang])}</span></div>
      <div class="kv-cell"><span class="kv-lbl">{"अवकहड़ा (गण/नाड़ी/पाया)" if hi else "Avakhada (Gana/Nadi/Paya)"}</span><span class="kv-val">{escape(ava["gana"][lang])} · {escape(ava["nadi"][lang])} · {escape(ava["paya"][lang])}</span></div>
      <div class="kv-cell"><span class="kv-lbl">{"अयनांश" if hi else "Ayanamsa"}</span><span class="kv-val">{escape(ay_lbl)} ({fmt_digits(f"{ay_deg:.4f}°", dev)})</span></div>
      <div class="kv-cell"><span class="kv-lbl">{"भाव प्रणाली / गणना / राहु-केतु" if hi else "Bhava / Engine / Node"}</span><span class="kv-val">{escape(bh_lbl)} · {"DE440s" if hi else "Skyfield DE440s"} · {escape(node_lbl)}</span></div>
      <div class="kv-cell"><span class="kv-lbl">{"जन्म दशा शेष / वर्ष मान" if hi else "Birth Dasha Balance / Yr"}</span><span class="kv-val">{escape(planet_full(data["dasha"]["birth_lord"], lang))} ({fmt_digits(round(float(data["dasha"]["balance_years"]), 2), dev)} {"वर्ष" if hi else "y"} · {escape(d_mode)} · {fmt_digits(year_days_str, dev)}{"दि" if hi else "d"})</span></div>
      <div class="kv-cell"><span class="kv-lbl">{"इष्टकाल (घटी:पल:विघटी)" if hi else "Ishta Kala (G:P:V)"}</span><span class="kv-val">{fmt_digits(ik_str, dev)}</span></div>
      <div class="kv-cell"><span class="kv-lbl">{"भयात् / भभोग / भोग्य" if hi else "Bhayat / Bhabhog / Bhogya"}</span><span class="kv-val">{fmt_digits(bhayat_str, dev)} / {fmt_digits(bhabhog_str, dev)} / {fmt_digits(bhogya_str, dev)}</span></div>
      <div class="kv-cell"><span class="kv-lbl">{"नक्षत्र / तिथि भुक्त %" if hi else "Nakshatra / Tithi Elapsed"}</span><span class="kv-val">{fmt_digits(nak_el_pct, dev)}% / {fmt_digits(tit_el_pct, dev)}%</span></div>
      <div class="kv-cell"><span class="kv-lbl">{"समय स्थिरता (लग्न/नवांश/षष्ट्यांश)" if hi else "Stability (D1/D9/D60)"}</span><span class="kv-val">{fmt_digits(round(float(conf.get("lagna", 1.0)) * 100), dev)}% / {fmt_digits(round(float(conf.get("d9", 1.0)) * 100), dev)}% / {fmt_digits(round(float(conf.get("d60", 1.0)) * 100), dev)}%</span></div>
    </div>
    """

    # ── SECTION 2: MAIN KUNDALI CHARTS (LARGE 2-UP) + ALL VARGAS ──
    legend_parts = [
        f"{planet_abbr(pid, lang)}={planet_full(pid, lang)}"
        for pid in ("SU", "MO", "MA", "ME", "JU", "VE", "SA", "RA", "KE")
    ]
    d10_chart = ext.get("d10")
    vargas_map: dict[str, Chart] = ext.get("vargas") or {}

    c_style = str(
        (ext.get("report_meta") or {}).get("chart_style") or ext.get("chart_style") or "NORTH"
    ).upper()

    def _chart_svg(ch: Chart, large: bool = False) -> str:
        if c_style == "SOUTH":
            return render_south_indian_svg(ch, lang, dev)
        if c_style == "EAST":
            return render_east_indian_svg(ch, lang, dev)
        return render_kundali_svg(ch, lang, dev, large=large)

    primary_pair_1 = f"""
    <div class="charts-2up">
      <div class="chart-panel"><div class="chart-title">{"लग्न कुंडली (राशि चक्र)" if hi else "D1 Rashi Kundali"}</div>{_chart_svg(charts["D1"], large=True)}</div>
      <div class="chart-panel"><div class="chart-title">{"नवांश कुंडली" if hi else "D9 Navamsha Kundali"}</div>{_chart_svg(charts["D9"], large=True)}</div>
    </div>
    """
    primary_pair_2 = f"""
    <div class="charts-2up">
      <div class="chart-panel"><div class="chart-title">{"चन्द्र कुंडली" if hi else "Chandra Kundali"}</div>{_chart_svg(charts["CHANDRA"], large=True)}</div>
      {f'<div class="chart-panel"><div class="chart-title">{"दशमांश कुंडली (कर्म)" if hi else "D10 Dashamsha (Career)"}</div>{_chart_svg(d10_chart, large=True)}</div>' if d10_chart else ""}
    </div>
    """

    varga_titles = {
        "D2": ("होरा चक्र (धन)", "D2 Hora (Wealth)"),
        "D3": ("द्रेष्काण चक्र (सहोदर)", "D3 Drekkana (Siblings)"),
        "D4": ("चतुर्थांश चक्र (संपत्ति)", "D4 Chaturthamsha (Property)"),
        "D7": ("सप्तांश चक्र (परिवार/संतति)", "D7 Saptamsha (Family)"),
        "D12": ("द्वादशांश चक्र (माता-पिता)", "D12 Dwadashamsha (Parents)"),
        "D24": ("चतुर्विंशांश चक्र (शिक्षा)", "D24 Chaturvimshamsha (Education)"),
        "D30": ("त्रिशांश चक्र (चुनौतियाँ)", "D30 Trishamsa (Challenges)"),
        "D60": ("षष्ट्यांश चक्र (सूक्ष्म)", "D60 Shashtiamsha (Subtle)"),
    }
    varga_pairs: list[str] = []
    v_keys = [k for k in ("D2", "D3", "D4", "D7", "D12", "D24", "D30", "D60") if k in vargas_map]
    for i in range(0, len(v_keys), 2):
        pair_html = []
        for vk in v_keys[i : i + 2]:
            ch = vargas_map[vk]
            vt = varga_titles[vk][0 if hi else 1]
            pair_html.append(
                f'<div class="chart-panel">'
                f'<div class="chart-title">{escape(vt)}</div>'
                f'<div class="two-col" style="margin-bottom:0;">'
                f'<div style="flex:1.05;">{_chart_svg(ch)}</div>'
                f'<div style="flex:0.95;">{_varga_companion_table(ch, lang, dev)}</div>'
                f"</div></div>"
            )
        varga_pairs.append(f'<div class="charts-2up">{"".join(pair_html)}</div>')

    p_list = data["planets"]
    moon_sign_num = next((int(p["sign"]) for p in p_list if p["id"] == "MO"), asc_sign)
    sun_sign_num = next((int(p["sign"]) for p in p_list if p["id"] == "SU"), asc_sign)
    sudarshan_svg = render_sudarshan_chakra_svg(
        p_list, asc_sign, moon_sign_num, sun_sign_num, lang=lang, devanagari_digits=dev
    )
    s2_html = f"""
    {section_header("खण्ड २ · कुंडली संग्रह" if hi else "SECTION 2 · KUNDALI ATLAS", "मुख्य एवं विभागीय कुंडली संग्रह" if hi else "Main Kundali Charts & Divisional Atlas")}
    <div class="legend-strip"><strong>{"संकेत:" if hi else "Abbreviations:"}</strong> {escape(" · ".join(legend_parts))} · {("व = वक्री, अ = अस्त, वर्गो = वर्गोत्तम" if hi else "R = Retrograde, C = Combust, V = Vargottama")}</div>
    {primary_pair_1}
    {primary_pair_2}
    <div class="chart-panel" style="margin-top:8px;">
      <div class="chart-title">{"सुदर्शन चक्र (लग्न · चंद्र · सूर्य)" if hi else "Sudarshan Chakra (Lagna · Chandra · Surya)"}</div>
      <div style="text-align:center;">{sudarshan_svg}</div>
    </div>
    <h3 class="sub-head">{"अन्य विभागीय कुंडलियाँ (होरा से षष्ट्यांश)" if hi else "Supporting Divisional Charts (D2–D60)"}</h3>
    {"".join(varga_pairs)}
    <div class="note">{"सूचना: षष्ट्यांश चक्र जन्म-समय के प्रति अत्यधिक संवेदनशील है; सटीक समय के बिना इसके निष्कर्ष निर्णायक न मानें।" if hi else "Note: D60 Shashtiamsha is highly sensitive to exact birth-minute accuracy; treat as contextual unless birth time is verified."}</div>
    """

    # ── SECTION 3: COMPLETE PLANETARY POSITION, CONDITION & OWNERSHIP TABLES ──
    sb = ext.get("shadbala") or {}
    fn = ext.get("func_nature") or {}
    nf = ext.get("normalized_facts") or {}
    eff = ext.get("eff_scores") or {}

    t_pos_rows = [
        (
            f"<tr><td><strong>{'लग्न' if hi else 'Lagna'}</strong></td>"
            f"<td>{fmt_digits(f'{float(lagna["longitude"]):.3f}°', dev)}</td>"
            f"<td>{escape(sign_name(asc_sign, lang))}</td>"
            f"<td>{fmt_digits(lagna['degree'], dev)}</td>"
            f"<td>{escape(NAKSHATRAS[int(lagna['nakshatra']) - 1][1 if hi else 0])} ({fmt_digits(lagna['pada'], dev)})</td>"
            f"<td>{fmt_digits('1 / 1', dev)}</td><td>—</td></tr>"
        )
    ]
    t_cond_rows: list[str] = []
    t_own_rows: list[str] = []

    by_house: dict[int, list[str]] = {h: [] for h in range(1, 13)}
    for p in data["planets"]:
        by_house[int(p["house_whole"])].append(p["id"])

    for p in data["planets"]:
        pid = p["id"]
        pk = pid.lower()
        nak = NAKSHATRAS[int(p["nakshatra"]) - 1][1 if hi else 0]
        ret = ("वक्री" if hi else "Retro") if p["retrograde"] else ("मार्गी" if hi else "Direct")
        t_pos_rows.append(
            f"<tr><td><strong>{escape(planet_full(pid, lang))}</strong></td>"
            f"<td>{fmt_digits(f'{float(p["longitude"]):.3f}°', dev)}</td>"
            f"<td>{escape(sign_name(int(p['sign']), lang))}</td>"
            f"<td>{fmt_digits(p['degree'], dev)}</td>"
            f"<td>{escape(nak)} ({fmt_digits(p['pada'], dev)})</td>"
            f"<td>{fmt_digits(f'{p["house_whole"]} / {p["house_chalit"]}', dev)}</td>"
            f"<td>{escape(ret)}</td></tr>"
        )

        dig_raw = str(p["dignity"] or "NEUTRAL")
        dig = _DIGNITY_HI.get(dig_raw, dig_raw) if hi else dig_raw.title()
        role_raw = str(fn.get(pid, {}).get("role", "NEUTRAL"))
        role = _ROLE_HI.get(role_raw, role_raw) if hi else role_raw.title()
        sb_p = sb.get(pid, {})
        vir = fmt_digits(round(float(sb_p.get("total_virupas", 0)), 1), dev) if sb_p else "—"
        req_v = (
            fmt_digits(round(float(sb_p.get("required_rupas", 0)) * 60, 1), dev) if sb_p else "—"
        )
        rat = (
            fmt_digits(round(float(nf.get(f"graha.{pk}.shadbala.ratio", 1.0)), 2), dev)
            if sb_p
            else "—"
        )
        comb_sev = float(nf.get(f"graha.{pk}.combust.severity", 0.0))
        comb_str = (
            f"{'हाँ' if hi else 'Yes'} ({fmt_digits(comb_sev, dev)})"
            if p["combust"]
            else ("नहीं" if hi else "No")
        )
        disp = SIGN_LORD[int(p["sign"]) - 1]
        eff_v = fmt_digits(round(float(eff.get(pid, 55.0)), 1), dev)
        t_cond_rows.append(
            f"<tr><td><strong>{escape(planet_full(pid, lang))}</strong></td>"
            f"<td>{escape(dig)}</td><td>{escape(role)}</td>"
            f"<td>{vir} / {req_v} ({rat})</td>"
            f"<td>{eff_v}</td><td>{escape(comb_str)}</td>"
            f"<td>{escape(planet_abbr(disp, lang))}</td></tr>"
        )

        owned = [str(h) for h in range(1, 13) if SIGN_LORD[(asc_sign + h - 2) % 12] == pid]
        conj = [planet_abbr(x, lang) for x in by_house[int(p["house_whole"])] if x != pid]
        nb_f = nf.get(f"neecha_bhanga.{pk}.formed", False)
        nb_r = nf.get(f"neecha_bhanga.{pk}.raja_yoga", False)
        nb_str = (
            ("नीचभंग राजयोग" if hi else "NBRY")
            if nb_r
            else (("नीचभंग" if hi else "NB") if nb_f else "—")
        )
        t_own_rows.append(
            f"<tr><td><strong>{escape(planet_full(pid, lang))}</strong></td>"
            f"<td>{fmt_digits(', '.join(owned) or '—', dev)}</td>"
            f"<td>{'हाँ' if role == 'YOGAKARAKA' else ('नहीं' if hi else 'No')}</td>"
            f"<td>{escape(', '.join(conj) or '—')}</td>"
            f"<td>{escape(nb_str)}</td></tr>"
        )

    s3_html = f"""
    {section_header("खण्ड ३ · ग्रह सारणी" if hi else "SECTION 3 · PLANETARY TABLES", "संपूर्ण ग्रह स्पष्ट, षड्बल एवं स्वामित्व सारणी" if hi else "Complete Planetary Positions, Conditions & Relationships")}
    <h3 class="sub-head">{"सारणी A: खगोलीय ग्रह स्थिति" if hi else "Table A: Sidereal Astronomical Positions"}</h3>
    <table><thead><tr>
      <th>{"ग्रह" if hi else "Body"}</th><th>{"निरयण अंश" if hi else "Longitude"}</th>
      <th>{"राशि" if hi else "Sign"}</th><th>{"अंश-कला" if hi else "DMS"}</th>
      <th>{"नक्षत्र (चरण)" if hi else "Nakshatra (Pada)"}</th>
      <th>{"राशि / चलित" if hi else "Rashi / Chalit"}</th><th>{"गति" if hi else "Motion"}</th>
    </tr></thead><tbody>{"".join(t_pos_rows)}</tbody></table>

    <div class="two-col">
      <div class="col" style="flex:1.25;">
        <h3 class="sub-head">{"सारणी B: ग्रह बल, अवस्था व अस्त" if hi else "Table B: Shadbala, Dignity & Combustion"}</h3>
        <table><thead><tr>
          <th>{"ग्रह" if hi else "Body"}</th><th>{"स्थिति" if hi else "Dignity"}</th><th>{"प्रकृति" if hi else "Role"}</th>
          <th>{"षड्बल / अपेक्षित (अनुपात)" if hi else "Shadbala / Req (Ratio)"}</th><th>{"प्रभावी" if hi else "Eff"}</th>
          <th>{"अस्त" if hi else "Combust"}</th><th>{"भावेश" if hi else "Disp"}</th>
        </tr></thead><tbody>{"".join(t_cond_rows)}</tbody></table>
      </div>
      <div class="col" style="flex:0.75;">
        <h3 class="sub-head">{"सारणी C: स्वामित्व व योग" if hi else "Table C: Ownership & NB"}</h3>
        <table><thead><tr>
          <th>{"ग्रह" if hi else "Body"}</th><th>{"स्वामित्व भाव" if hi else "Houses"}</th>
          <th>{"योगकारक" if hi else "YK"}</th><th>{"युति" if hi else "Conj"}</th><th>{"नीचभंग" if hi else "NB"}</th>
        </tr></thead><tbody>{"".join(t_own_rows)}</tbody></table>
      </div>
    </div>
    """
    pm_map = ext.get("panchadha_maitri") or {}
    if pm_map:
        g7 = ("SU", "MO", "MA", "ME", "JU", "VE", "SA")
        pm_hdr = "".join(f"<th>{escape(planet_abbr(g, lang))}</th>" for g in g7)
        pm_rows = "".join(
            f"<tr><td><strong>{escape(planet_abbr(g1, lang))}</strong></td>"
            + "".join(
                f"<td>{escape('—' if g1 == g2 else (_MAITRI_HI if hi else _MAITRI_EN).get(str(pm_map.get(g1, {}).get(g2, '—')).upper(), str(pm_map.get(g1, {}).get(g2, '—'))))}</td>"
                for g2 in g7
            )
            + "</tr>"
            for g1 in g7
        )
        s3_html += f'<h3 class="sub-head">{"पंचधा मैत्री चक्र (7×7)" if hi else "Panchadha Maitri (7×7 Friendship Grid)"}</h3><table><thead><tr><th></th>{pm_hdr}</tr></thead><tbody>{pm_rows}</tbody></table>'

    av5 = ext.get("avasthas") or {}
    if av5:
        av5_rows = "".join(
            f"<tr><td><strong>{escape(planet_abbr(pid, lang))}</strong></td><td>{escape(_avastha_lbl(v.get('baladi'), hi))}</td><td>{escape(_avastha_lbl(v.get('jagradadi'), hi))}</td><td>{escape(_avastha_lbl(v.get('deeptadi'), hi))}</td><td>{escape(_avastha_lbl(v.get('lajjitadi'), hi))}</td><td>{escape(_avastha_lbl(v.get('shayanadi'), hi))}</td></tr>"
            for pid, v in av5.items()
        )
        av5_hdr = (
            "<th>ग्रह</th><th>बालादि</th><th>जाग्रदादि</th><th>दीप्तादि</th><th>लज्जितादि</th><th>शयनादि</th>"
            if hi
            else "<th>Body</th><th>Baladi</th><th>Jagradadi</th><th>Deeptadi</th><th>Lajjitadi</th><th>Shayanadi</th>"
        )
        s3_html += f'<h3 class="sub-head">{"पंचविध ग्रह अवस्था (बालादि से शयनादि)" if hi else "5-Fold Planetary Avasthas (incl. Lajjitadi & Shayanadi)"}</h3><table><thead><tr>{av5_hdr}</tr></thead><tbody>{av5_rows}</tbody></table>'

    up17 = ext.get("upagrahas_17") or {}
    if up17:
        up17_items = " · ".join(
            f"<strong>{escape(k)}</strong>: {escape(sign_name(int(v['sign']), lang))} ({fmt_digits(str(round(float(v['longitude']), 1)) + '°', dev)})"
            for k, v in up17.items()
        )
        s3_html += f'<div class="box" style="margin-top:6px;"><h3 class="sub-head">{"सप्तदश उपग्रह (17 Upagrahas)" if hi else "17 Classical Upagrahas"}</h3><p style="font-size:8pt;margin:2px 0;">{up17_items}</p></div>'

    # ── SECTION 4: 12-HOUSE BHAVA ANALYSIS ──
    kartari = ext.get("kartari") or {}
    sav = ext.get("sav") or [28] * 12
    bhava_rows = []
    for h in range(1, 13):
        hs = (asc_sign + h - 2) % 12 + 1
        lord = SIGN_LORD[hs - 1]
        lr = nf.get(f"lord_in_house.{h}.rashi", "—")
        lc = nf.get(f"lord_in_house.{h}.chalit", "—")
        occ = [planet_abbr(x, lang) for x in by_house[h]]
        kt = kartari.get(h, {})
        kt_lbl = (
            ("पाप कर्तरी" if hi else "Paap")
            if kt.get("papakartari")
            else (("शुभ कर्तरी" if hi else "Shubha") if kt.get("shubhakartari") else "—")
        )
        sav_b = sav[hs - 1]
        strength_lbl = (
            ("उत्तम" if hi else "Strong")
            if sav_b >= 30
            else (("मध्यम" if hi else "Avg") if sav_b >= 25 else ("कमजोर" if hi else "Low"))
        )
        bhava_rows.append(
            f"<tr><td><strong>{fmt_digits(h, dev)}</strong></td>"
            f"<td>{escape(sign_name(hs, lang))}</td>"
            f"<td>{escape(planet_full(lord, lang))}</td>"
            f"<td>{fmt_digits(f'{lr} / {lc}', dev)}</td>"
            f"<td>{escape(', '.join(occ) or '—')}</td>"
            f"<td>{escape(kt_lbl)}</td>"
            f"<td>{fmt_digits(sav_b, dev)}</td>"
            f"<td>{escape(strength_lbl)}</td></tr>"
        )
    s4_html = f"""
    {section_header("खण्ड ४ · द्वादश भाव" if hi else "SECTION 4 · BHAVA ANALYSIS", "द्वादश भाव विश्लेषण सारणी" if hi else "Complete Twelve-House (Bhava) Analysis")}
    <table><thead><tr>
      <th>{"भाव" if hi else "House"}</th><th>{"राशि" if hi else "Sign"}</th><th>{"भावेश" if hi else "Lord"}</th>
      <th>{"भावेष स्थिति (राशि/चलित)" if hi else "Lord Pos (R/C)"}</th><th>{"स्थित ग्रह" if hi else "Occupants"}</th>
      <th>{"कर्तरी" if hi else "Kartari"}</th><th>{"SAV बिंदु" if hi else "SAV"}</th><th>{"भाव बल" if hi else "Status"}</th>
    </tr></thead><tbody>{"".join(bhava_rows)}</tbody></table>
    """

    # ── SECTION 5: COMPARATIVE DIVISIONAL ANALYSIS ──
    domains = ext.get("domains") or []
    dom_by_key = {d["domain"]: d for d in domains}
    comp_subjects = [
        ("Marriage & Relationships", "दांपत्य व संबंध", "D1, D9", "D30", "relationships"),
        ("Career & Profession", "कर्म व करियर", "D1, D10", "D9", "career"),
        ("Wealth & Assets", "धन व संपत्ति", "D1, D2", "D9", "wealth"),
        ("Education & Learning", "शिक्षा व विवेक", "D1, D24", "D9", "education"),
        ("Health & Resilience", "स्वास्थ्य व ऊर्जा", "D1, D30", "D9", "health"),
    ]
    comp_rows = []
    for en_s, hi_s, prim, supp, dk in comp_subjects:
        d = dom_by_key.get(dk, {})
        sum_txt = d.get("summary", {}).get(lang, "—")
        out_txt = d.get("outlook", {}).get(lang, "—")
        comp_rows.append(
            f"<tr><td><strong>{escape(hi_s if hi else en_s)}</strong></td>"
            f"<td>{escape(prim)} ({escape(supp)})</td>"
            f"<td>{escape(out_txt)}</td>"
            f"<td>{escape(sum_txt)}</td></tr>"
        )
    s5_html = f"""
    {section_header("खण्ड ५ · वर्ग समन्वय" if hi else "SECTION 5 · DIVISIONAL SYNTHESIS", "तुलनात्मक वर्ग विश्लेषण" if hi else "Comparative Divisional (Varga) Analysis")}
    <table><thead><tr>
      <th>{"जीवन क्षेत्र" if hi else "Subject"}</th><th>{"मुख्य व सहायक वर्ग" if hi else "Primary (Supporting)"}</th>
      <th>{"निष्कर्ष" if hi else "Outlook"}</th><th>{"D1 व वर्ग समन्वय विवरण" if hi else "D1 & Varga Confirmation Summary"}</th>
    </tr></thead><tbody>{"".join(comp_rows)}</tbody></table>
    """

    # ── SECTION 6: YOGAS & DOSHAS ──
    yogas_full = ext.get("yogas_full") or []
    doshas_full = ext.get("doshas_full") or {}
    gk = ext.get("gajakesari") or {}
    y_rows = []
    for y in yogas_full:
        yid = str(y.get("id", ""))
        pls = ", ".join(planet_abbr(p, lang) for p in y.get("planets", []))
        src_lbl = "बृहत् पाराशर होरा शास्त्र" if hi else "BPHS"
        qual = (
            (
                ("योग सिद्ध" if gk.get("qualified") else "सामान्य")
                if hi
                else ("Qualified" if gk.get("qualified") else "Formed")
            )
            if yid == "GAJAKESARI"
            else ("सिद्ध" if hi else "Formed")
        )
        y_rows.append(
            f"<tr><td><strong>{escape(y['name'][lang])}</strong></td>"
            f"<td>{escape(pls or '—')}</td><td>{escape(qual)}</td><td>{escape(src_lbl)}</td></tr>"
        )
    m_present = doshas_full.get("manglik", {}).get("present")
    ks_present = doshas_full.get("kaal_sarpa")
    y_rows.append(
        f"<tr><td><strong>{'मांगलिक स्थिति' if hi else 'Manglik Check'}</strong></td><td>{escape(planet_abbr('MA', lang))}</td>"
        f"<td>{escape(('उपस्थित' if m_present else 'रहित') if hi else ('Present' if m_present else 'Absent'))}</td><td>{'बृहत् पाराशर होरा शास्त्र' if hi else 'BPHS'}</td></tr>"
    )
    y_rows.append(
        f"<tr><td><strong>{'कालसर्प स्थिति' if hi else 'Kaal Sarpa Check'}</strong></td><td>{escape(planet_abbr('RA', lang))}, {escape(planet_abbr('KE', lang))}</td>"
        f"<td>{escape(('उपस्थित' if ks_present else 'रहित') if hi else ('Present' if ks_present else 'Absent'))}</td><td>{'शास्त्रीय' if hi else 'Classical'}</td></tr>"
    )
    s6_html = f"""
    {section_header("खण्ड ६ · योग एवं दोष" if hi else "SECTION 6 · YOGAS & DOSHAS", "प्रमुख योग एवं दोष विश्लेषण" if hi else "Structured Yogas & Doshas")}
    <table><thead><tr>
      <th>{"योग / दोष" if hi else "Yoga / Dosha"}</th><th>{"ग्रह" if hi else "Planets"}</th>
      <th>{"स्थिति / योग्यता" if hi else "Qualification"}</th><th>{"स्रोत" if hi else "Source"}</th>
    </tr></thead><tbody>{"".join(y_rows)}</tbody></table>
    """

    # ── SECTION 7: ASHTAKAVARGA (SAV + 7-PLANET BAV + SHODHANA PINDA) ──
    bav = ext.get("bav") or {}
    shodhana = ext.get("shodhana") or {}
    sign_hdrs = "".join(f"<th>{escape(sign_name(s, lang)[:3])}</th>" for s in range(1, 13))
    bav_rows = []
    for pid in ("SU", "MO", "MA", "ME", "JU", "VE", "SA"):
        pts = bav.get(pid, [0] * 12)
        sp_p = shodhana.get(pid, {})
        cells = "".join(f"<td>{fmt_digits(x, dev)}</td>" for x in pts)
        bav_rows.append(
            f"<tr><td><strong>{escape(planet_abbr(pid, lang))}</strong></td>{cells}"
            f"<td><strong>{fmt_digits(sum(pts), dev)}</strong></td>"
            f"<td>{fmt_digits(sp_p.get('sodhya_pinda', '—'), dev)}</td></tr>"
        )
    sav_cells = "".join(f"<td><strong>{fmt_digits(x, dev)}</strong></td>" for x in sav)
    bav_rows.append(
        f"<tr style='background:#ECEAE4;'><td><strong>{'सर्वाष्टक' if hi else 'SAV'}</strong></td>{sav_cells}"
        f"<td><strong>{fmt_digits(ext.get('sav_total', sum(sav)), dev)}</strong></td><td>—</td></tr>"
    )
    s7_html = f"""
    {section_header("खण्ड ७ · अष्टकवर्ग" if hi else "SECTION 7 · ASHTAKAVARGA", "सर्वाष्टकवर्ग, भिन्नाष्टकवर्ग व शोध्य पिंड" if hi else "Ashtakavarga: SAV, BAV Matrix & Sodhya Pinda")}
    <table><thead><tr><th>{"ग्रह" if hi else "Body"}</th>{sign_hdrs}<th>{"कुल" if hi else "Tot"}</th><th>{"पिंड" if hi else "Pinda"}</th></tr></thead>
    <tbody>{"".join(bav_rows)}</tbody></table>
    {render_sav_chart(sav, asc_sign, lang, dev)}
    """

    # ── SECTION 8: COMPLETE 120-YEAR VIMSHOTTARI DASHA (9 MD + ALL 81 AD + CURRENT PD) ──
    now_utc = datetime.now(UTC)
    periods = data["dasha"]["periods"]
    mahas = [r for r in periods if r["level"] == 1]
    antars = [r for r in periods if r["level"] == 2]
    pratyantars = [r for r in periods if r["level"] == 3]

    md_rows = []
    for m_r in mahas:
        s_dt = datetime.fromisoformat(m_r["start"])
        e_dt = datetime.fromisoformat(m_r["end"])
        dur_y = round((e_dt - s_dt).days / 365.25, 1)
        age_s = max(0.0, round((s_dt.replace(tzinfo=None) - birth_dt).days / 365.25, 1))
        age_e = round((e_dt.replace(tzinfo=None) - birth_dt).days / 365.25, 1)
        is_cur = s_dt <= now_utc < e_dt
        tag = f' <span class="badge gold">{"वर्तमान" if hi else "NOW"}</span>' if is_cur else ""
        role_md_raw = str(fn.get(m_r["lords"][0], {}).get("role", "NEUTRAL"))
        role_md = _ROLE_HI.get(role_md_raw, role_md_raw) if hi else role_md_raw.title()
        md_rows.append(
            f"<tr><td><strong>{escape(planet_full(m_r['lords'][0], lang))}</strong>{tag}</td>"
            f"<td>{_fmt_date(m_r['start'], tz, dev)}</td><td>{_fmt_date(m_r['end'], tz, dev)}</td>"
            f"<td>{fmt_digits(dur_y, dev)} {'व.' if hi else 'y'}</td><td>{fmt_digits(age_s, dev)}–{fmt_digits(age_e, dev)}</td>"
            f"<td>{escape(role_md)}</td></tr>"
        )

    class _M:
        def __init__(self, d: dict[str, Any]) -> None:
            self.lords = tuple(d["lords"])
            self.start_utc = d["start"]
            self.end_utc = d["end"]
            self.start = datetime.fromisoformat(d["start"]).timestamp()
            self.end = datetime.fromisoformat(d["end"]).timestamp()

    timeline_html = render_dasha_timeline([_M(m_r) for m_r in mahas], now_utc, tz, lang, dev)

    # All 81 Antardashas grouped cleanly in 3-column mini-tables
    ad_boxes: list[str] = []
    for m_r in mahas:
        md_lord = m_r["lords"][0]
        sub_ads = [
            a
            for a in antars
            if a["lords"][0] == md_lord and a["start"] >= m_r["start"] and a["end"] <= m_r["end"]
        ]
        if not sub_ads:
            sub_ads = [a for a in antars if a["lords"][0] == md_lord][:9]
        ad_trs = "".join(
            f"<tr><td>{escape(planet_abbr(a['lords'][1], lang))}</td>"
            f"<td>{_fmt_date(a['start'], tz, dev)}</td>"
            f"<td>{_fmt_date(a['end'], tz, dev)}</td></tr>"
            for a in sub_ads
        )
        ad_boxes.append(
            f'<div class="col-3 box" style="padding:3px 4px;">'
            f'<div style="font-weight:700;font-size:7.6pt;color:#1B365D;margin-bottom:2px;">{escape(planet_full(md_lord, lang))} {"महादशा" if hi else "MD"}</div>'
            f'<table style="font-size:6.8pt;margin-bottom:0;"><tbody>{ad_trs}</tbody></table>'
            f"</div>"
        )

    # Current MD/AD Pratyantar Dasha
    cur_ad = next(
        (
            a
            for a in antars
            if datetime.fromisoformat(a["start"]) <= now_utc < datetime.fromisoformat(a["end"])
        ),
        antars[0],
    )
    cur_pds = [
        p
        for p in pratyantars
        if p["lords"][0] == cur_ad["lords"][0]
        and p["lords"][1] == cur_ad["lords"][1]
        and p["start"] >= cur_ad["start"]
        and p["end"] <= cur_ad["end"]
    ][:9]
    pd_rows = "".join(
        f"<tr><td>{' → '.join(planet_abbr(x, lang) for x in p['lords'])}</td>"
        f"<td>{_fmt_dt(p['start'], tz, dev)}</td><td>{_fmt_dt(p['end'], tz, dev)}</td></tr>"
        for p in cur_pds
    )

    s8_html = f"""
    {section_header("खण्ड ८ · विंशोत्तरी दशा (१२० वर्ष)" if hi else "SECTION 8 · VIMSHOTTARI DASHA (120 YRS)", "पूर्ण विंशोत्तरी महादशा, ८१ अंतर्दशा एवं प्रत्यंतर विवरण" if hi else "Complete 120-Year Vimshottari Mahadasha, 81 Antardashas & Pratyantar")}
    <div class="box">{timeline_html}</div>
    <table><thead><tr>
      <th>{"महादशा" if hi else "MD Lord"}</th><th>{"आरम्भ" if hi else "Start"} ({tz_lbl})</th>
      <th>{"समाप्ति" if hi else "End"}</th><th>{"अवधि" if hi else "Dur"}</th>
      <th>{"आयु" if hi else "Age"}</th><th>{"प्रकृति" if hi else "Role"}</th>
    </tr></thead><tbody>{"".join(md_rows)}</tbody></table>

    <h3 class="sub-head">{"सारणी ख: संपूर्ण ८१ अंतर्दशा चक्र" if hi else "Table B: Complete 81 Antardasha Sequence"}</h3>
    <div class="three-col">{"".join(ad_boxes)}</div>

    <h3 class="sub-head">{"सारणी ग: वर्तमान प्रत्यंतर दशा" if hi else "Table C: Current Running Pratyantar Dasha"} ({escape(planet_full(cur_ad["lords"][0], lang))}–{escape(planet_full(cur_ad["lords"][1], lang))})</h3>
    <table><thead><tr><th>{"क्रम (महा→अंत→प्रत्य)" if hi else "Sequence (MD→AD→PD)"}</th><th>{"आरम्भ" if hi else "Start"} ({tz_lbl})</th><th>{"समाप्ति" if hi else "End"}</th></tr></thead>
    <tbody>{pd_rows}</tbody></table>
    """

    # ── SECTION 9 & 10: OTHER DASHAS (YOGINI + CHARA) & JAIMINI ANALYSIS ──
    yog_all = ext.get("yogini_all") or []
    ch_all = ext.get("chara_all") or []
    yog_rows = "".join(
        f"<tr><td>{escape(_YOGINI_HI.get(str(y['yogini']), str(y['yogini'])) if hi else str(y['yogini']))} ({escape(planet_abbr(y['lord'], lang))})</td>"
        f"<td>{_fmt_date(str(y['start']), tz, dev)}</td><td>{_fmt_date(str(y['end']), tz, dev)}</td></tr>"
        for y in yog_all[:8]
    )
    ch_rows = "".join(
        f"<tr><td>{escape(sign_name(int(c['sign']), lang))} ({escape(planet_abbr(c['lord'], lang))})</td>"
        f"<td>{_fmt_date(str(c['start']), tz, dev)}</td><td>{_fmt_date(str(c['end']), tz, dev)}</td></tr>"
        for c in ch_all[:12]
    )
    j_prof = ext.get("jaimini_profile") or {}
    ck_rows = "".join(
        f"<tr><td><strong>{escape(_KARAKA_HI.get(c['karaka'], c['karaka']) if hi else c['karaka'])}</strong></td><td>{escape(planet_full(c['planet'], lang))}</td>"
        f"<td>{fmt_digits(round(float(c['deg_in_sign']), 2), dev)}°</td></tr>"
        for c in j_prof.get("chara_karakas", [])
    )

    s9_10_html = f"""
    {section_header("खण्ड ९ व १० · योगिनी, चर एवं जैमिनी" if hi else "SECTIONS 9 & 10 · YOGINI, CHARA & JAIMINI", "योगिनी, चर दशा एवं जैमिनी विश्लेषण" if hi else "Other Dasha Systems (Yogini & Chara) & Jaimini Analysis")}
    <div class="two-col">
      <div class="col">
        <h3 class="sub-head">{"योगिनी दशा" if hi else "Yogini Dasha"}</h3>
        <table><thead><tr><th>{"योगिनी (स्वामी)" if hi else "Yogini"}</th><th>{"आरम्भ" if hi else "Start"}</th><th>{"समाप्ति" if hi else "End"}</th></tr></thead><tbody>{yog_rows}</tbody></table>
      </div>
      <div class="col">
        <h3 class="sub-head">{"जैमिनी चर दशा" if hi else "Jaimini Chara Dasha"}</h3>
        <table><thead><tr><th>{"राशि (स्वामी)" if hi else "Sign (Lord)"}</th><th>{"आरम्भ" if hi else "Start"}</th><th>{"समाप्ति" if hi else "End"}</th></tr></thead><tbody>{ch_rows}</tbody></table>
      </div>
    </div>
    <div class="two-col">
      <div class="col">
        <h3 class="sub-head">{"जैमिनी चर कारक (सप्त-कारक)" if hi else "Jaimini Chara Karakas (7-Karaka)"}</h3>
        <table><thead><tr><th>{"कारक" if hi else "Karaka"}</th><th>{"ग्रह" if hi else "Planet"}</th><th>{"अंश" if hi else "Deg"}</th></tr></thead><tbody>{ck_rows}</tbody></table>
      </div>
      <div class="col box">
        <h3 class="sub-head">{"कारकांश, आरूढ़ व उपपद" if hi else "Karakamsha, Arudha & Upapada"}</h3>
        <p style="margin:3px 0;"><strong>{"कारकांश:" if hi else "Karakamsha:"}</strong> {escape(sign_name(int(j_prof.get("karakamsha_sign", 1)), lang))}</p>
        <p style="margin:3px 0;"><strong>{"आरूढ़ लग्न:" if hi else "Arudha Lagna (AL):"}</strong> {escape(sign_name(int(j_prof.get("arudha_lagna_sign", 1)), lang))}</p>
        <p style="margin:3px 0;"><strong>{"उपपद लग्न:" if hi else "Upapada Lagna (UL):"}</strong> {escape(sign_name(int(j_prof.get("upapada_lagna_sign", 1)), lang))}</p>
        <p style="margin:3px 0;"><strong>{"आत्म-अमात्य / दार-उपपद संबंध:" if hi else "AK–AmK / DK–UL:"}</strong> {("सक्रिय" if j_prof.get("ak_amk_connected") else "स्वतंत्र") if hi else ("Connected" if j_prof.get("ak_amk_connected") else "Independent")} / {("सहयोगी" if j_prof.get("dk_ul_connected") else "स्वतंत्र") if hi else ("Connected" if j_prof.get("dk_ul_connected") else "Independent")}</p>
      </div>
    </div>
    """
    ex_sl = ext.get("extended_special_lagnas") or {}
    ar_padas = ext.get("arudha_padas") or {}
    if ex_sl or ar_padas:
        sl_txt = (
            f"Indu: {escape(sign_name(int(ex_sl.get('indu_lagna_sign', 1)), lang))} · "
            f"Bhava: {escape(sign_name(int(ex_sl.get('bhava_lagna_sign', 1)), lang))} · "
            f"Sree: {escape(sign_name(int(ex_sl.get('sree_lagna_sign', 1)), lang))} · "
            f"Hora: {escape(sign_name(int(ex_sl.get('hora_lagna_sign', 1)), lang))} · "
            f"Ghatika: {escape(sign_name(int(ex_sl.get('ghatika_lagna_sign', 1)), lang))} · "
            f"Varnada: {escape(sign_name(int(ex_sl.get('varnada_lagna_sign', 1)), lang))}"
            if ex_sl
            else ""
        )
        ap_txt = " · ".join(f"{k}: {escape(sign_name(int(v), lang))}" for k, v in ar_padas.items())
        s9_10_html += f'<div class="box" style="margin-top:6px;"><p style="margin:2px 0;"><strong>{"जैमिनी विशेष लग्न:" if hi else "Special Lagnas:"}</strong> {sl_txt}</p><p style="margin:2px 0;font-size:8pt;"><strong>{"आरूढ़ पद (A1–A12):" if hi else "Arudha Padas (A1–A12):"}</strong> {ap_txt}</p></div>'

    trib_rows = ext.get("tribhagi_dasha") or []
    if trib_rows:
        t_trs = "".join(
            f"<tr><td><strong>{escape(planet_abbr(str(r['lord']), lang))}</strong></td><td>{fmt_digits(r['years'], dev)}y</td><td>{fmt_digits(str(r['start'])[:10], dev)}</td><td>{fmt_digits(str(r['end'])[:10], dev)}</td></tr>"
            for r in trib_rows[:9]
        )
        s9_10_html += f'<h3 class="sub-head">{"त्रिभागी दशा (80 वर्ष)" if hi else "Tribhagi Dasha (80-Year Cycle)"}</h3><table><thead><tr><th>{"स्वामी" if hi else "Lord"}</th><th>{"वर्ष" if hi else "Years"}</th><th>{"आरंभ" if hi else "Start"}</th><th>{"समाप्ति" if hi else "End"}</th></tr></thead><tbody>{t_trs}</tbody></table>'

    # ── SECTION 11: YEAR-ON-YEAR DASHA & GOCHARA OUTLOOK (-3y .. +7y) ──
    yr_rows = ext.get("yearly_outlook") or []
    cur_yr_pdf = next(
        (int(y["year"]) for y in yr_rows if y.get("phase") == "PRESENT"),
        datetime.now(UTC).year,
    )
    yr_span = f"{yr_rows[0]['year']}–{yr_rows[-1]['year']}" if yr_rows else "—"
    y10_trs = []
    label_index = 1 if hi else 0

    def annual_planet(value: Any) -> str:
        return escape(ANNUAL_PLANETS.get(str(value), ("—", "—"))[label_index])

    def annual_sign(value: Any) -> str:
        if not isinstance(value, int) or isinstance(value, bool) or not 1 <= value <= 12:
            return "—"
        return escape(ANNUAL_SIGNS[value - 1][label_index])

    def annual_value(value: Any) -> str:
        return escape(fmt_digits(value, dev)) if value is not None else "—"

    for y in yr_rows:
        act = (
            ", ".join(
                ANNUAL_DOMAINS.get(str(d), ("Other", "अन्य"))[label_index]
                for d in (y.get("activated_domains") or [])
            )
            or "—"
        )
        h_lbl = "भाव " if hi else "H"
        bav_lbl = "बिंदु " if hi else "BAV "
        y_num = int(y["year"])
        if y_num == cur_yr_pdf:
            phase = " (संदर्भ)" if hi else " (Reference)"
            tr_style = ' style="background:#fef3c7;"'
        elif y_num < cur_yr_pdf:
            phase = " (गत)" if hi else " (Past)"
            tr_style = ""
        else:
            phase = " (आगामी)" if hi else " (Upcoming)"
            tr_style = ""
        basis_meta = y.get("narrative_basis") or {}
        if basis_meta.get("prebirth"):
            no_birth = "जन्म से पूर्व — लागू नहीं" if hi else "Before birth — not applicable"
            y10_trs.append(
                f"<tr><td>{fmt_digits(y_num, dev)}</td><td colspan='5'>{no_birth}</td></tr>"
            )
            continue
        house_available = basis_meta.get("house_interpretations_available") is not False
        if not house_available:
            act = "—"
        ju_detail = (
            f" ({h_lbl}{annual_value(y.get('ju_house'))}, {bav_lbl}{annual_value(y.get('ju_bav'))})"
            if house_available
            else ""
        )
        sa_detail = (
            f" ({h_lbl}{annual_value(y.get('sa_house'))}, {bav_lbl}{annual_value(y.get('sa_bav'))})"
            if house_available
            else ""
        )
        sav_detail = (
            f"{annual_value(y.get('ju_sav'))} / {annual_value(y.get('sa_sav'))}"
            if house_available
            else "—"
        )
        y10_trs.append(
            f"<tr{tr_style}><td><strong>{fmt_digits(y_num, dev)}</strong><span style='font-size:6.8pt;color:#64748b;'>{phase}</span></td>"
            f"<td>{annual_planet(y.get('md'))} / {annual_planet(y.get('ad'))} / {annual_planet(y.get('pd'))}</td>"
            f"<td>{annual_sign(y.get('ju_sign'))}{ju_detail}</td>"
            f"<td>{annual_sign(y.get('sa_sign'))}{sa_detail}</td>"
            f"<td>{sav_detail}</td>"
            f"<td>{escape(act)}</td></tr>"
        )
    y10_blocks: list[str] = []
    for y in yr_rows:
        y_num = int(y["year"])
        narr = ((y.get("narrative") or {}).get(lang) or "").strip()
        guidance = (y.get("practical_guidance") or {}).get(lang)
        if guidance is None:
            guidance = (y.get("solutions") or {}).get(lang) or []
        upaya = (y.get("traditional_upaya") or {}).get(lang) or []
        if not narr:
            continue
        if y_num == cur_yr_pdf:
            phase_b = "संदर्भ वर्ष" if hi else "Reference Year"
            border_c = "#8F5D0A"
        elif y_num < cur_yr_pdf:
            phase_b = "गत वर्ष की स्थिति" if hi else "Past Snapshot"
            border_c = "#64748B"
        else:
            phase_b = "आगामी वर्ष की स्थिति" if hi else "Future Snapshot"
            border_c = "#1D4ED8"
        paras = "".join(
            f"<p style='margin:3px 0;font-size:8.4pt;line-height:1.48;text-align:justify;'>{escape(fmt_digits(p, dev))}</p>"
            for p in narr.split("\n\n")
            if p.strip()
        )
        sol_groups = (
            (
                "दशा खंडों की आरंभ तिथियाँ (UTC) · महादशा / अंतर्दशा / प्रत्यंतरदशा"
                if hi
                else "Period coverage from (UTC) · MD / AD / PD",
                (y.get("period_starts") or {}).get(lang, []),
            ),
            ("व्यावहारिक विचार" if hi else "Practical considerations", guidance),
            (
                "वैकल्पिक पारंपरिक आचरण (फल की गारंटी नहीं)"
                if hi
                else "Optional traditional observances (no promised effect)",
                upaya,
            ),
        )
        sol_html = ""
        for sol_hdr, items in sol_groups:
            if not items:
                continue
            sol_lis = "".join(
                f"<li style='margin:2px 0;font-size:8.2pt;'>{escape(fmt_digits(item, dev))}</li>"
                for item in items
            )
            sol_html += (
                "<div style='margin-top:4px;padding:5px 8px;background:#f8fafc;'>"
                f"<strong style='font-size:8.2pt;'>{sol_hdr}</strong>"
                f"<ul style='margin:2px 0 0 16px;padding:0;'>{sol_lis}</ul></div>"
            )
        dasha_title = ""
        if not (y.get("narrative_basis") or {}).get("prebirth"):
            dasha_title = " · " + " / ".join(
                annual_planet(y.get(key)) for key in ("md", "ad", "pd")
            )
        y10_blocks.append(
            f"<div style='margin:8px 0;padding:8px 10px;border-left:3px solid {border_c};"
            f"background:#fff;border-top:1px solid #e2e8f0;border-right:1px solid #e2e8f0;"
            f"border-bottom:1px solid #e2e8f0;page-break-inside:auto;'>"
            f"<div style='font-size:9.8pt;font-weight:700;color:#172033;margin-bottom:4px;'>"
            f"{'वर्ष ' if hi else 'Year '}{fmt_digits(y_num, dev)} · {phase_b}{dasha_title}"
            f"</div>{paras}{sol_html}</div>"
        )
    s11_html = f"""
    {section_header(f"खण्ड ११ · वार्षिक फल ({fmt_digits(yr_span, dev)})" if hi else f"SECTION 11 · YEAR-ON-YEAR ({yr_span})", f"वर्षवार दशा एवं गोचर विश्लेषण ({fmt_digits(yr_span, dev)})" if hi else f"Year-on-Year Dasha & Gochara Outlook ({yr_span})")}
    <div class="note">{"प्रत्येक पंक्ति १ जुलाई की विंशोत्तरी दशा, गुरु-शनि गोचर एवं अष्टकवर्ग स्थिति दर्शाती है। ये अंक घटना की प्रमाणित संभावना नहीं हैं।" if hi else "Each row represents July 1 Vimshottari Dasha, Jupiter/Saturn transits and Ashtakavarga values, not a full-year forecast or validated event probability."}</div>
    <table><thead><tr>
      <th>{"वर्ष" if hi else "Year"}</th><th>{"महा / अंत / प्रत्य" if hi else "MD / AD / PD"}</th>
      <th>{"गुरु गोचर" if hi else "Jupiter Transit"}</th><th>{"शनि गोचर" if hi else "Saturn Transit"}</th>
      <th>{"अष्टकवर्ग (गु/श)" if hi else "SAV (JU/SA)"}</th><th>{"सक्रिय क्षेत्र" if hi else "Activated Domains"}</th>
    </tr></thead><tbody>{"".join(y10_trs)}</tbody></table>
    <h3 class="sub-head" style="margin-top:10px;">{"वर्षवार फल-विचार एवं व्यावहारिक मार्गदर्शन" if hi else "Year-by-Year Interpretation & Practical Considerations"}</h3>
    {"".join(y10_blocks)}
    """

    # ── SECTION 12: P/C/A/T DOMAINS, RANKED INSIGHTS & LIFE PROFILE ──
    dom_trs = "".join(
        f"<tr><td><strong>{escape(d['title'][lang])}</strong></td>"
        f"<td>{fmt_digits(round(float(d.get('natal_promise_score', 0.5)) * 100), dev)}%</td>"
        f"<td>{fmt_digits(round(float(d.get('delivery_capacity_score', 0.5)) * 100), dev)}%</td>"
        f"<td>{fmt_digits(round(float(d.get('affliction_load', 0.0)) * 100), dev)}%</td>"
        f"<td>{fmt_digits(round(float(d.get('activation_score', 0.5)) * 100), dev)}%</td>"
        f"<td><strong>{fmt_digits(d['score'], dev)}</strong> ({escape(d['outlook'][lang])})</td></tr>"
        for d in domains
    )
    ranked = ext.get("ranked_insights") or []
    ins_trs = "".join(
        f"<tr><td><strong>{escape(it.get('bucket_title', {}).get(lang, ''))}</strong></td>"
        f"<td>{escape(it['text'][lang])}</td></tr>"
        for it in ranked
    )
    prof_sections = ext.get("patrika_profile") or []
    prof_trs = "".join(
        f"<tr><td><strong>{escape(it['label'][lang])}</strong></td><td>{escape(it['text'][lang])}</td></tr>"
        for sec in prof_sections
        for it in sec.get("items", [])
    )

    _conf_hi = {
        "SUPPORTIVE_EVIDENCE": "सकारात्मक प्रमाण",
        "SUPPORTIVE_EVIDENCE_LOW_CAPACITY": "सकारात्मक प्रमाण (अल्प क्षमता)",
        "CAUTIONARY_EVIDENCE": "सतर्कता प्रमाण",
        "CAUTIONARY_EVIDENCE_LOW_CAPACITY": "सतर्कता प्रमाण (अल्प क्षमता)",
        "MIXED_EVIDENCE": "मिश्रित प्रमाण",
        "MIXED_EVIDENCE_LOW_CAPACITY": "मिश्रित प्रमाण (अल्प क्षमता)",
        "INSUFFICIENT": "पर्याप्त प्रमाण नहीं",
    }
    dj15 = (ext.get("domain_judgements_15") or {}).get("domains") or {}
    dj15_trs = "".join(
        f"<tr><td><strong>{escape((d.get('label') or {}).get(lang, d['domain']))}</strong><br>"
        f"<span class='muted' style='font-size:8pt;'>{escape(_conf_hi.get(str(d.get('effective_confidence') or d.get('confidence', '')), str(d.get('effective_confidence') or d.get('confidence', ''))) if hi else str(d.get('effective_confidence') or d.get('confidence', '')).replace('_', ' '))} (+{len(d.get('supporting_evidence') or [])}/-{len(d.get('opposing_evidence') or [])})</span></td>"
        f"<td>{escape((d.get('reading') or {}).get(lang, ''))}<br>"
        f"<span class='muted' style='font-size:8pt;'>{escape(((d.get('remedy_advisory') or {}).get('practical') or {}).get(lang, ''))}</span></td></tr>"
        for d in dj15.values()
    )
    v20_cards = ((ext.get("v20_pipeline") or {}).get("bilingual_cards") or {})
    v20_ev_trs = "".join(
        f"<tr><td><strong>{escape((c.get('title') or {}).get(lang, c.get('event', '')))}</strong></td>"
        f"<td>{escape((c.get('summary') or {}).get(lang, ''))}</td></tr>"
        for c in v20_cards.values()
    )

    s12_html = f"""
    {section_header("खण्ड १२ · जीवन क्षेत्र व विवरण" if hi else "SECTION 12 · DOMAINS, INSIGHTS & LIFE PROFILE", "जीवन क्षेत्र सूचकांक, प्रमुख निष्कर्ष व जीवन विवरण" if hi else "Domain P/C/A/T Scores, Ranked Insights & Life Profile")}
    {_period_reading_html(ext.get("dasha_reading") or {}, lang, tz, dev)}
    {f'<h3 class="sub-head">{"१५ जीवन विषयों का सप्रमाण फलादेश" if hi else "15-Domain Evidence-Grounded Judgement"}</h3><table><thead><tr><th style="width:28%;">{"विषय" if hi else "Domain"}</th><th>{"फलादेश एवं व्यावहारिक मार्गदर्शन" if hi else "Judgement & Practical Guidance"}</th></tr></thead><tbody>{dj15_trs}</tbody></table>' if dj15_trs else ""}
    {f'<h3 class="sub-head">{"२० प्रमुख घटनाओं का समन्वित विश्लेषण" if hi else "20-Event Unified Predictive Synthesis"}</h3><table><thead><tr><th style="width:28%;">{"घटना" if hi else "Event"}</th><th>{"समन्वित फल" if hi else "Synthesized Reading"}</th></tr></thead><tbody>{v20_ev_trs}</tbody></table>' if v20_ev_trs else ""}
    <table><thead><tr>
      <th>{"क्षेत्र" if hi else "Domain"}</th><th>{"मूल योग" if hi else "Promise (P)"}</th><th>{"क्षमता" if hi else "Capacity (C)"}</th>
      <th>{"पीड़ा भार" if hi else "Affliction (A)"}</th><th>{"सक्रियता" if hi else "Activation (T)"}</th><th>{"सूचकांक" if hi else "Index & Outlook"}</th>
    </tr></thead><tbody>{dom_trs}</tbody></table>
    {f'<h3 class="sub-head">{"प्रमुख समन्वित निष्कर्ष" if hi else "Key Synthesized Insights"}</h3><table><thead><tr><th style="width:22%;">{"श्रेणी" if hi else "Category"}</th><th>{"विश्लेषण" if hi else "Interpretation"}</th></tr></thead><tbody>{ins_trs}</tbody></table>' if ins_trs else ""}
    {f'<h3 class="sub-head">{"जीवन विवरण" if hi else "Life Profile Details"}</h3><table><thead><tr><th style="width:26%;">{"विषय" if hi else "Topic"}</th><th>{"विवरण" if hi else "Details"}</th></tr></thead><tbody>{prof_trs}</tbody></table>' if prof_trs else ""}
    """

    s_kp_sade_vp_html = ""
    kp_data = ext.get("kp") or {}
    ss_wins = ext.get("sadesati_windows") or []
    vp_data = ext.get("varshaphal") or {}
    if kp_data or ss_wins or vp_data:
        parts_ext: list[str] = [
            section_header(
                "खण्ड १३ · के.पी., साढ़ेसाती व ताजिक वर्षफल"
                if hi
                else "SECTION 13 · KP SYSTEM, SADE SATI & TAJIKA VARSHAPHALA",
                "कृष्णमूर्ति उप-स्वामी, शनि साढ़ेसाती एवं वार्षिक सहम"
                if hi
                else "KP Star/Sub-Lord, Saturn Sade Sati Windows & Tajika Sahams",
            )
        ]
        if kp_data:
            kp_p_trs = "".join(
                f"<tr><td><strong>{escape(planet_abbr(str(r['id']), lang))}</strong></td>"
                f"<td>{fmt_digits(str(round(float(r['longitude']), 2)) + '°', dev)}</td>"
                f"<td>{escape(planet_abbr(str(r['sign_lord']), lang))}</td>"
                f"<td>{escape(planet_abbr(str(r['star_lord']), lang))}</td>"
                f"<td>{escape(planet_abbr(str(r['sub_lord']), lang))}</td>"
                f"<td>{escape(planet_abbr(str(r['sub_sub_lord']), lang))}</td></tr>"
                for r in kp_data.get("planets", [])
            )
            kp_c_trs = "".join(
                f"<tr><td><strong>H{fmt_digits(r['house'], dev)}</strong></td>"
                f"<td>{escape(planet_abbr(str(r['sign_lord']), lang))} / {escape(planet_abbr(str(r['star_lord']), lang))} / {escape(planet_abbr(str(r['sub_lord']), lang))}</td>"
                f"<td>{escape(', '.join(planet_abbr(s, lang) for s in kp_data.get('significators', {}).get(r['house'], [])))}</td></tr>"
                for r in kp_data.get("cusps", [])
            )
            parts_ext.append(
                f'<div class="two-col">'
                f'<div class="col"><h3 class="sub-head">{"के.पी. ग्रह उप-स्वामी (KPLONG)" if hi else "KP Planetary Star/Sub/Sub-Sub Lords"}</h3>'
                f"<table><thead><tr><th>{'ग्रह' if hi else 'Body'}</th><th>{'अंश' if hi else 'Lon'}</th><th>SL</th><th>NL</th><th>Sub</th><th>SS</th></tr></thead><tbody>{kp_p_trs}</tbody></table></div>"
                f'<div class="col"><h3 class="sub-head">{"के.पी. भाव संधि व कार्येश (KPSIGN)" if hi else "KP Cuspal Sub-Lords & Significators"}</h3>'
                f"<table><thead><tr><th>{'भाव' if hi else 'Cusp'}</th><th>SL / NL / Sub</th><th>{'कार्येश' if hi else 'Significators'}</th></tr></thead><tbody>{kp_c_trs}</tbody></table></div>"
                f"</div>"
            )
        if ss_wins:
            ss_trs = "".join(
                f"<tr><td><strong>{escape(str(w['phase']))}</strong></td><td>{escape(sign_name(int(w['saturn_sign']), lang))}</td><td>{fmt_digits(str(w['entry_utc'])[:10], dev)}</td><td>{fmt_digits(str(w['exit_utc'])[:10], dev)}</td></tr>"
                for w in ss_wins[:12]
            )
            parts_ext.append(
                f'<h3 class="sub-head">{"शनि साढ़ेसाती एवं ढैय्या अवधि (30 वर्ष)" if hi else "Saturn Sade Sati & Dhaiyya Windows (30-Yr Horizon)"}</h3>'
                f"<table><thead><tr><th>{'चरण' if hi else 'Phase'}</th><th>{'शनि राशि' if hi else 'Saturn Sign'}</th><th>{'प्रवेश' if hi else 'Entry'}</th><th>{'निर्गम' if hi else 'Exit'}</th></tr></thead><tbody>{ss_trs}</tbody></table>"
            )
        if vp_data:
            pb_vp = vp_data.get("panchavargiya_bala") or {}
            pb_str = " · ".join(
                f"{escape(planet_abbr(k, lang))}: {fmt_digits(v['rupas'], dev)}R"
                for k, v in pb_vp.items()
            )
            sah_str = " · ".join(
                f"{escape(str(s['name']))}: {escape(sign_name(int(s['sign']), lang))}"
                for s in (vp_data.get("sahams") or [])[:12]
            )
            parts_ext.append(
                f'<div class="box" style="margin-top:6px;">'
                f'<h3 class="sub-head">{"ताजिक वर्षफल (" + str(vp_data.get("year", "")) + ")" if hi else "Tajika Varshaphala (" + str(vp_data.get("year", "")) + ")"}</h3>'
                f'<p style="margin:2px 0;"><strong>Varshesha:</strong> {escape(planet_full(str(vp_data.get("varshesh", "SU")), lang))} · '
                f"<strong>{'मुंथा (वर्ष लग्न से):' if hi else 'Muntha (from Varsha Lagna):'}</strong> H{fmt_digits(vp_data.get('muntha_house', 1), dev)} · "
                f"<strong>Panchavargiya Bala:</strong> {pb_str}</p>"
                f'<p style="margin:2px 0;font-size:8pt;"><strong>{"प्रमुख ताजिक सहम:" if hi else "Key Tajika Sahams:"}</strong> {sah_str}</p>'
                f"</div>"
            )
        s_kp_sade_vp_html = "".join(parts_ext)

    # Opt-in Provenance Appendix only when hide_provenance=False
    s13_html = ""
    if not ext.get("hide_provenance"):
        prov_rows = [
            f"<tr><td>{escape(str(it.get('rule_id', '')))}</td><td>{escape(str(it.get('tier', '')))}</td>"
            f"<td>{escape(str(it.get('provenance', {}).get('source_text', '')))} ({escape(str(it.get('provenance', {}).get('reference', '')))})</td></tr>"
            for it in [
                *(statements or []),
                *ranked,
                *(x for sec in prof_sections for x in sec.get("items", [])),
            ]
        ]
        if prov_rows:
            prov_hdr = (
                "<th>नियम आईडी</th><th>स्तर</th><th>स्रोत</th>"
                if hi
                else "<th>Rule ID</th><th>Tier</th><th>Source</th>"
            )
            s13_html = (
                section_header(
                    "परिशिष्ट · संदर्भ" if hi else "APPENDIX · PROVENANCE",
                    "शास्त्र संदर्भ" if hi else "Scholarly Provenance",
                )
                + f"<table><thead><tr>{prov_hdr}</tr></thead><tbody>{''.join(prov_rows)}</tbody></table>"
            )

    rmeta = ext.get("report_meta") or {}
    sel_sec = set(rmeta.get("sections") or [])
    use_filter = bool(sel_sec)

    attr_html = ""
    if rmeta:
        cb = rmeta.get("created_by") or {}
        rb = rmeta.get("reviewed_by") or {}
        org = rmeta.get("organization") or {}
        rep_id = escape(str(rmeta.get("report_id", "")))
        rep_ver = escape(str(rmeta.get("version", "1.0")))
        rep_title = escape(str(rmeta.get("title", "")))
        prep_by = escape(
            str(cb.get("name") or ("पराशर चक्षु इंजन" if hi else "ParasharChakshu Engine"))
        )
        rev_by = escape(str(rb.get("name") or "—"))
        org_name = escape(str(org.get("name") or "ParasharChakshu"))
        attr_html = (
            f'<div class="box" style="margin-bottom:8px; font-size:8.5pt; display:flex; justify-content:space-between; flex-wrap:wrap; gap:6px;">'
            f"<div><strong>{rep_title}</strong> · <code>{rep_id}</code> (v{rep_ver})</div>"
            f"<div><strong>{'तैयारकर्ता:' if hi else 'Prepared by:'}</strong> {prep_by} | "
            f"<strong>{'समीक्षक:' if hi else 'Reviewed by:'}</strong> {rev_by} | "
            f"<strong>{'संस्थान:' if hi else 'Org:'}</strong> {org_name}</div></div>"
        )

    ed = rmeta.get("editorial") or {}
    ed_parts = []
    for k_ed, lbl_hi, lbl_en in (
        ("executive_summary", "कार्यकारी सारांश", "Executive Summary"),
        ("introduction", "परिचय", "Introduction"),
        ("observations", "ज्योतिषी अवलोकन", "Astrologer Observations"),
        ("consultation_notes", "परामर्श नोट्स", "Consultation Notes"),
    ):
        val = str(ed.get(k_ed, "")).strip()
        if val:
            ed_parts.append(
                f"<p style='margin:3px 0;'><strong>{lbl_hi if hi else lbl_en}:</strong> {escape(val)}</p>"
            )
    ed_html = (
        f'<div class="box" style="margin-top:8px;">{"".join(ed_parts)}</div>' if ed_parts else ""
    )

    sec_blocks = [
        (not use_filter or "birth_panchang" in sel_sec, s1_html),
        (not use_filter or "core_charts" in sel_sec, s2_html),
        (not use_filter or "varga_charts" in sel_sec, s3_html),
        (not use_filter or "planets_shadbala" in sel_sec, s4_html),
        (not use_filter or "bhava_analysis" in sel_sec, s5_html),
        (not use_filter or "yogas_doshas" in sel_sec, s6_html),
        (not use_filter or "ashtakavarga" in sel_sec, s7_html),
        (not use_filter or "dasha_md_ad" in sel_sec, s8_html),
        (not use_filter or "dasha_yogini_chara" in sel_sec or "jaimini" in sel_sec, s9_10_html),
        (not use_filter or "yearly_outlook" in sel_sec, s11_html),
        (not use_filter or "life_profile" in sel_sec, s12_html),
        (
            not use_filter or "yearly_outlook" in sel_sec,
            _render_v27_pdf_section(ext.get("annual_v27"), lang=lang),
        ),
        (not use_filter or "kp_varshaphal" in sel_sec or len(sel_sec) >= 10, s_kp_sade_vp_html),
        (not use_filter or "provenance" in sel_sec, s13_html),
    ]
    body_html = "".join(blk for keep, blk in sec_blocks if keep)
    extra_css = (
        "body { background: #fff !important; color: #000 !important; }"
        if rmeta.get("print_friendly")
        else ""
    )
    wm = str(rmeta.get("watermark", "")).strip()
    wm_html = (
        f'<div style="position:fixed; top:45%; left:20%; font-size:42pt; color:rgba(150,150,150,0.12); transform:rotate(-30deg); pointer-events:none;">{escape(wm)}</div>'
        if wm
        else ""
    )

    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8" />
<title>{"पराशर चक्षु — वैदिक कुंडली प्रतिवेदन" if hi else "ParasharChakshu — Vedic Horoscope Dossier"}</title>
<style>{css}{extra_css}</style>
</head>
<body>
  {wm_html}
  {attr_html}
  {ed_html}
  {body_html}
  {research_html}
</body>
</html>"""


def render_kundali_pdf(
    data: dict[str, Any],
    charts: dict[str, Chart],
    statements: list[dict[str, Any]] | None = None,
    lang: Literal["en", "hi"] = "en",
    display_zone: str = "Asia/Kolkata",
    devanagari_digits: bool | None = None,
    extended_data: dict[str, Any] | None = None,
) -> bytes:
    """Render an information-dense research-dossier PDF via WeasyPrint."""
    from weasyprint import HTML

    html = _build_html(
        data,
        charts,
        statements,
        lang=lang,
        display_zone=display_zone,
        devanagari_digits=devanagari_digits,
        extended_data=extended_data,
    )
    return bytes(HTML(string=html).write_pdf(full_fonts=True, pdf_tags=True))
