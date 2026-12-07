"""Publication-grade Vedic Jyotish PDF report generator via WeasyPrint + HarfBuzz."""

from __future__ import annotations

from datetime import UTC, datetime
from html import escape
from typing import Any, Literal
from zoneinfo import ZoneInfo

from parashar.api.pdf_components import (
    fmt_digits,
    planet_abbr,
    planet_full,
    render_confidence_strip,
    render_dasha_timeline,
    render_domain_dashboard,
    render_kundali_svg,
    render_planet_strength_bars,
    render_sav_chart,
    section_header,
    sign_name,
)
from parashar.api.pdf_theme import PALETTE, build_css
from parashar.astrocore.charts import Chart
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
_BHAVA_HI = {"SRIPATI": "श्रीपति", "EQUAL": "समान", "PLACIDUS": "प्लैसिडस"}
_AYANAMSA_HI = {
    "LAHIRI": "लाहिड़ी (चित्रापक्ष)",
    "RAMAN": "रमण",
    "KP": "कृष्णमूर्ति (KP)",
    "KRISHNAMURTI": "कृष्णमूर्ति (KP)",
    "FAGAN_BRADLEY": "फ़ैगन-ब्रैडली",
    "TRUE_CHITRAPAKSHA": "सत्य चित्रापक्ष",
}


def _fmt_date(iso_utc: str, tz: ZoneInfo, dev: bool) -> str:
    dt = datetime.fromisoformat(iso_utc).astimezone(tz)
    return fmt_digits(dt.strftime("%Y-%m-%d"), dev)


def _tz_label(tz_name: str) -> str:
    return "IST" if tz_name == "Asia/Kolkata" else tz_name.rsplit("/", 1)[-1].replace("_", " ")


def _conditions(p: dict[str, Any], lang: Literal["en", "hi"]) -> str:
    hi = lang == "hi"
    parts: list[str] = []
    if p["retrograde"]:
        parts.append("वक्री" if hi else "Retro")
    if p["combust"]:
        parts.append("अस्त" if hi else "Combust")
    if p["vargottama"]:
        parts.append("वर्गोत्तम" if hi else "Vargottama")
    return ", ".join(parts) or "—"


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
    tz_lbl = _tz_label(display_zone)
    ext = extended_data or {}

    m = data["manifest"]
    inp = m["input"]
    cfg = m["config"]
    local_str = str(inp["local"])
    date_part, _, time_part = local_str.partition("T")
    fp_short = str(m.get("fingerprint", ""))[:12]
    lagna = data["lagna"]
    moon = next(p for p in data["planets"] if p["id"] == "MO")
    asc_sign = int(lagna["sign"])

    gender_code = str(ext.get("gender") or inp.get("gender") or "O")
    gender_lbl = (
        {"M": "पुरुष (शुक्र कारक)", "F": "स्त्री (गुरु कारक)", "O": "सामान्य"}.get(gender_code, "सामान्य")
        if hi
        else {"M": "Male (Venus karaka)", "F": "Female (Jupiter karaka)", "O": "Neutral"}.get(
            gender_code, "Neutral"
        )
    )
    ay_key = str(cfg.get("ayanamsa", "LAHIRI"))
    bh_key = str(cfg.get("bhava_system", "SRIPATI"))
    ay_lbl = _AYANAMSA_HI.get(ay_key, ay_key) if hi else ay_key
    bh_lbl = _BHAVA_HI.get(bh_key, bh_key) if hi else bh_key
    subj = ext.get("subject_meta") or {}
    subject_name = str(subj.get("name") or inp.get("name") or "").strip()
    father_name = str(subj.get("father_name") or "").strip()
    mother_name = str(subj.get("mother_name") or "").strip()
    place_name = str(subj.get("place_name") or "").strip()
    gotra_name = str(subj.get("gotra") or "").strip()

    css = build_css(
        header_left="पराशर चक्षु · वैदिक ज्योतिष प्रतिवेदन"
        if hi
        else "PARASHARCHAKSHU · Vedic Astrological Report",
        header_right=f"{fmt_digits(date_part, dev)} · {fmt_digits(time_part[:5], dev)} ({tz_lbl})",
        footer_left=f"SHA-256: {fp_short} · {'पराशरी मानक' if hi else 'Parashari Standard'}",
        page_word="पृष्ठ " if hi else "Page ",
    )

    # ── PAGE 1: COVER & BIRTH SNAPSHOT ──
    eff_scores = ext.get("eff_scores") or {}
    strongest_pid = (
        max(("SU", "MO", "MA", "ME", "JU", "VE", "SA"), key=lambda x: eff_scores.get(x, 0.0))
        if eff_scores
        else data["dasha"]["birth_lord"]
    )
    dasha_conv = ext.get("dasha_conv") or {}
    vim_lords = dasha_conv.get("vimshottari") or [data["dasha"]["birth_lord"]]
    vim_str = " → ".join(planet_full(p, lang) for p in vim_lords[:3])

    p1_html = f"""
    <div class="cover-banner">
      <div class="cover-kicker">{"॥ श्री गणेशाय नमः ॥ · वैदिक ज्योतिष एवं पराशरी विश्लेषण" if hi else "PARASHARCHAKSHU · VEDIC BIRTH CHART & ASTROLOGICAL INSIGHTS"}</div>
      <h1 class="cover-title">{"पराशर चक्षु — जन्म पत्रिका" if hi else "PARASHARCHAKSHU"}</h1>
      <div class="cover-sub">{"शास्त्रीय पराशरी, जैमिनी एवं विभागीय कुंडली प्रतिवेदन" if hi else "Classical Parashari, Jaimini & Divisional Horoscope Publication"}</div>
    </div>

    <div class="cover-grid">
      <div class="cover-meta">
        {f'<div class="meta-row"><span class="meta-label">{"जातक का नाम" if hi else "Name"}</span><span class="meta-val">{escape(subject_name)}</span></div>' if subject_name else ""}
        {f'<div class="meta-row"><span class="meta-label">{"पिता / माता" if hi else "Parents (Father / Mother)"}</span><span class="meta-val">{escape(" · ".join(x for x in (father_name, mother_name) if x))}</span></div>' if (father_name or mother_name) else ""}
        {f'<div class="meta-row"><span class="meta-label">{"गोत्र" if hi else "Gotra"}</span><span class="meta-val">{escape(gotra_name)}</span></div>' if gotra_name else ""}
        <div class="meta-row"><span class="meta-label">{"जन्म तिथि एवं समय" if hi else "Date & Time of Birth"}</span><span class="meta-val">{escape(fmt_digits(date_part, dev))} · {escape(fmt_digits(time_part[:5], dev))} ({escape(tz_lbl)})</span></div>
        <div class="meta-row"><span class="meta-label">{"जन्म स्थान एवं निर्देशांक" if hi else "Birth Place & Coordinates"}</span><span class="meta-val">{f"{escape(place_name)} · " if place_name else ""}{escape(fmt_digits(f"{float(inp['latitude']):.4f}° N, {float(inp['longitude']):.4f}° E", dev))}</span></div>
        <div class="meta-row"><span class="meta-label">{"लग्न एवं राशि" if hi else "Ascendant (Lagna)"}</span><span class="meta-val">{escape(sign_name(asc_sign, lang))} · {escape(fmt_digits(lagna["degree"], dev))}</span></div>
        <div class="meta-row"><span class="meta-label">{"चन्द्र राशि एवं नक्षत्र" if hi else "Moon Sign & Nakshatra"}</span><span class="meta-val">{escape(sign_name(int(moon["sign"]), lang))} · {escape(NAKSHATRAS[int(moon["nakshatra"]) - 1][1 if hi else 0])} ({escape(fmt_digits(moon["pada"], dev))})</span></div>
        <div class="meta-row"><span class="meta-label">{"लिंग (कारक आधार)" if hi else "Profile Basis"}</span><span class="meta-val">{escape(gender_lbl)}</span></div>
      </div>
      <div class="cover-chart-box">
        <div class="atlas-title">{"जन्म लग्न कुंडली (D1)" if hi else "Natal Chart (D1 Rashi)"}</div>
        {render_kundali_svg(charts["D1"], lang, dev, large=True)}
      </div>
    </div>

    <div class="highlight-strip">
      <div class="hl-card">
        <div class="hl-title">{"वर्तमान दशा क्रम" if hi else "Active Vimshottari"}</div>
        <div class="hl-val">{escape(vim_str)}</div>
      </div>
      <div class="hl-card">
        <div class="hl-title">{"प्रबलतम ग्रह" if hi else "Strongest Planet"}</div>
        <div class="hl-val">{escape(planet_full(strongest_pid, lang))}</div>
      </div>
      <div class="hl-card">
        <div class="hl-title">{"इष्ट देव संकेत" if hi else "Ishta Devata"}</div>
        <div class="hl-val">{escape(str(ext.get("ishta") or "—"))}</div>
      </div>
      <div class="hl-card">
        <div class="hl-title">{"जन्म दशा शेष" if hi else "Birth Dasha Balance"}</div>
        <div class="hl-val">{escape(planet_full(data["dasha"]["birth_lord"], lang))} ({escape(fmt_digits(round(float(data["dasha"]["balance_years"]), 2), dev))} {"वर्ष" if hi else "yrs"})</div>
      </div>
    </div>

    <div class="method-strip">
      <strong>{"गणना पद्धति:" if hi else "Calculation Methodology:"}</strong>
      {escape(ay_lbl)} ({escape(fmt_digits(f"{float(lagna.get('ayanamsa_deg', cfg.get('ayanamsa_deg', 23.72))):.4f}°", dev))}) ·
      {escape(bh_lbl)} · {"निरयण (Skyfield DE440s)" if hi else "Sidereal (Skyfield DE440s)"} ·
      {"ज्ञान कोष v2.0 (४६२ नियम)" if hi else "Knowledge Bank v2.0 (462 Rules)"}
    </div>
    """

    # ── PAGE 2: THE BIRTH CHART ATLAS ──
    legend_parts = [
        f"{planet_abbr(pid, lang)} = {planet_full(pid, lang)}"
        for pid in ("SU", "MO", "MA", "ME", "JU", "VE", "SA", "RA", "KE")
    ]
    p_rows = [
        f"<tr>"
        f"<td><strong>{'लग्न' if hi else 'Ascendant'}</strong></td>"
        f"<td>{escape(sign_name(asc_sign, lang))}</td>"
        f"<td>{escape(fmt_digits(lagna['degree'], dev))}</td>"
        f"<td>{escape(NAKSHATRAS[int(lagna['nakshatra']) - 1][1 if hi else 0])} ({escape(fmt_digits(lagna['pada'], dev))})</td>"
        f"<td>{fmt_digits('1 / 1', dev)}</td>"
        f"<td>—</td>"
        f"</tr>"
    ]
    for p in data["planets"]:
        nak = NAKSHATRAS[int(p["nakshatra"]) - 1][1 if hi else 0]
        dig_raw = str(p["dignity"] or "NEUTRAL")
        dig = _DIGNITY_HI.get(dig_raw, dig_raw) if hi else dig_raw.title()
        cond = _conditions(p, lang)
        cond_full = f"{dig} · {cond}" if cond != "—" else dig
        p_rows.append(
            f"<tr>"
            f"<td><strong>{escape(planet_full(p['id'], lang))}</strong></td>"
            f"<td>{escape(sign_name(int(p['sign']), lang))}</td>"
            f"<td>{escape(fmt_digits(p['degree'], dev))}</td>"
            f"<td>{escape(nak)} ({escape(fmt_digits(p['pada'], dev))})</td>"
            f"<td>{escape(fmt_digits(f'{p["house_whole"]} / {p["house_chalit"]}', dev))}</td>"
            f"<td>{escape(cond_full)}</td>"
            f"</tr>"
        )

    p2_html = f"""
    <div class="page-break"></div>
    {section_header("CHAPTER I · CHART ATLAS", "जन्म कुंडली एटलस एवं ग्रह स्पष्ट" if hi else "The Birth Chart Atlas & Planetary Positions")}
    <div class="atlas-row">
      <div class="atlas-card"><div class="atlas-title">{"लग्न कुंडली (D1)" if hi else "D1 Rashi Kundali"}</div>{render_kundali_svg(charts["D1"], lang, dev)}</div>
      <div class="atlas-card"><div class="atlas-title">{"नवांश कुंडली (D9)" if hi else "D9 Navamsha"}</div>{render_kundali_svg(charts["D9"], lang, dev)}</div>
      <div class="atlas-card"><div class="atlas-title">{"चन्द्र कुंडली" if hi else "Chandra Kundali"}</div>{render_kundali_svg(charts["CHANDRA"], lang, dev)}</div>
    </div>
    <div class="legend-strip"><strong>{"संकेत:" if hi else "Legend:"}</strong> {escape(" · ".join(legend_parts))}</div>
    <table>
      <thead><tr>
        <th>{"ग्रह" if hi else "Body"}</th>
        <th>{"राशि" if hi else "Sign"}</th>
        <th>{"अंश-कला-विकला" if hi else "Longitude (DMS)"}</th>
        <th>{"नक्षत्र (चरण)" if hi else "Nakshatra (Pada)"}</th>
        <th>{"राशि / चलित भाव" if hi else "Rashi / Chalit"}</th>
        <th>{"स्थिति एवं अवस्था" if hi else "Dignity & State"}</th>
      </tr></thead>
      <tbody>{"".join(p_rows)}</tbody>
    </table>
    """

    # ── PAGE 3: PANCHANGA, AVAKHADA & PLANETARY FOUNDATIONS ──
    pan = data["panchang"]
    ava = data["avakhada"]
    sm = ext.get("samvat_masa") or {}
    pak = (
        _PAKSHA_HI.get(pan["tithi"]["paksha"], pan["tithi"]["paksha"])
        if hi
        else pan["tithi"]["paksha"].title()
    )
    yogas_list = ext.get("yogas") or []

    p3_html = f"""
    <div class="page-break"></div>
    {section_header("CHAPTER II · FOUNDATIONS", "पंचांग, अवकहड़ा एवं ग्रह बल" if hi else "Panchanga, Avakhada & Planetary Foundations")}
    <div class="two-col">
      <div class="col card">
        <h3 class="sub-head">{"जन्मकालीन पंचांग" if hi else "Birth Panchanga"}</h3>
        <p style="margin:3px 0;"><strong>{"संवत् / मास:" if hi else "Samvat / Masa:"}</strong> {escape(fmt_digits(sm.get("vikram_samvat", "—"), dev))} · {escape(sm.get("masa", {}).get(lang, "—"))}</p>
        <p style="margin:3px 0;"><strong>{"वार / पक्ष:" if hi else "Vara / Paksha:"}</strong> {escape(pan["vara"]["name"][lang])} · {escape(pak)}</p>
        <p style="margin:3px 0;"><strong>{"तिथि:" if hi else "Tithi:"}</strong> {escape(pan["tithi"]["name"][lang])}</p>
        <p style="margin:3px 0;"><strong>{"नक्षत्र:" if hi else "Nakshatra:"}</strong> {escape(pan["nakshatra"]["name"][lang])}</p>
        <p style="margin:3px 0;"><strong>{"योग / करण:" if hi else "Yoga / Karana:"}</strong> {escape(pan["yoga"]["name"][lang])} · {escape(pan["karana"]["name"][lang])}</p>
      </div>
      <div class="col card">
        <h3 class="sub-head">{"अवकहड़ा चक्र" if hi else "Avakhada Chakra"}</h3>
        <p style="margin:3px 0;"><strong>{"राशि / स्वामी:" if hi else "Sign / Lord:"}</strong> {escape(ava["rashi"][lang])} · {escape(ava["rashi_lord"][lang])}</p>
        <p style="margin:3px 0;"><strong>{"वर्ण / वश्य / योनि:" if hi else "Varna / Vashya / Yoni:"}</strong> {escape(ava["varna"][lang])} · {escape(ava["vashya"][lang])} · {escape(ava["yoni"][lang])}</p>
        <p style="margin:3px 0;"><strong>{"गण / नाड़ी / तत्त्व:" if hi else "Gana / Nadi / Tatva:"}</strong> {escape(ava["gana"][lang])} · {escape(ava["nadi"][lang])} · {escape(ava["tatva"][lang])}</p>
        <p style="margin:3px 0;"><strong>{"पाया / नामाक्षर:" if hi else "Paya / Naam Akshar:"}</strong> {escape(ava["paya"][lang])} · {escape(data["naam_akshar"][lang])}</p>
        <p style="margin:3px 0;"><strong>{"दोष सार:" if hi else "Dosha Summary:"}</strong> {escape(str(ext.get("doshas_summary") or "—"))}</p>
      </div>
    </div>
    """
    if eff_scores:
        p3_html += f'<h3 class="sub-head">{"ग्रह प्रभावी बल तुलना" if hi else "Planetary Strength Comparison"}</h3>'
        p3_html += render_planet_strength_bars(eff_scores, ext.get("func_nature") or {}, lang, dev)
    if yogas_list:
        yoga_badges = " ".join(
            f'<span class="badge" style="margin:2px;">{escape(y)}</span>' for y in yogas_list
        )
        p3_html += f'<div class="card" style="margin-top:8px;"><h3 class="sub-head">{"प्रमुख योग" if hi else "Classical Yogas Detected"}</h3><div>{yoga_badges}</div></div>'

    # ── PAGE 4: P / C / A / T DOMAIN DASHBOARD ──
    domains = ext.get("domains") or []
    p4_html = ""
    if domains:
        p4_html = f"""
        <div class="page-break"></div>
        {
            section_header(
                "CHAPTER III · DOMAIN DASHBOARD",
                "जीवन-क्षेत्र शक्ति एवं P / C / A / T विश्लेषण"
                if hi
                else "Planetary Strength & Domain Dashboard",
            )
        }
        <div class="disclaimer">
          <strong>{"संकेतों का अर्थ:" if hi else "How to read these indicators:"}</strong>
          {
            "मूल योग (P) जन्म कुंडली की आधारभूत क्षमता दर्शाता है; क्षमता (C) ग्रहों के वितरण बल को; पीड़ा भार (A) चुनौतियों को; तथा सक्रियता (T) वर्तमान दशा व गोचर को। ये गणितीय सूचकांक हैं, किसी घटना की निश्चित भविष्यवाणी या प्रतिशत संभावना नहीं।"
            if hi
            else "P (Natal Promise) measures structural birth-chart potential; C (Capacity) measures planetary delivery strength; A (Affliction) tracks pressure factors; T (Activation) tracks current period timing. These are analytical indices, not event probabilities."
        }
        </div>
        <div style="margin-top:10px;">
          {render_domain_dashboard(domains, lang, dev)}
        </div>
        """

    # ── PAGE 5: KEY ASTROLOGICAL INSIGHTS (3 BUCKETS, NO INLINE RULE IDS) ──
    ranked = ext.get("ranked_insights") or []
    p5_html = ""
    if ranked:
        buckets = [
            ("MAIN_INDICATION", "मुख्य संकेत", "Main Indications", ""),
            ("QUALIFICATION", "ध्यान देने योग्य बातें", "Important Considerations", "qual"),
            ("TIMING_INFLUENCE", "वर्तमान समय का प्रभाव", "Current Period Influences", "timing"),
        ]
        b_blocks = []
        for b_key, b_hi, b_en, cls in buckets:
            b_items = [x for x in ranked if x.get("presentation_category") == b_key]
            if not b_items:
                continue
            cards = []
            dom_lbl_map = {
                "career": ("Career", "कर्म व कार्यक्षेत्र"),
                "wealth": ("Wealth", "धन व संपत्ति"),
                "relationships": ("Relationships", "दांपत्य व संबंध"),
                "education": ("Education", "शिक्षा व विवेक"),
                "health": ("Vitality", "स्वास्थ्य व ऊर्जा"),
                "timing": ("Period Timing", "दशा व समय"),
                "general": ("General", "सामान्य"),
            }
            for it in b_items:
                pr = it.get("provenance") or {}
                dom_k = str(it.get("domain", "general"))
                dom_lbl = dom_lbl_map.get(dom_k, (dom_k.title(), dom_k.title()))[1 if hi else 0]
                src_txt = str(pr.get("source_text", "BPHS"))
                ref_txt = str(pr.get("reference", ""))
                cards.append(
                    f'<div class="insight-card {cls}">'
                    f'<div class="insight-title">{escape(dom_lbl)}</div>'
                    f'<p class="insight-body">{escape(it["text"][lang])}</p>'
                    f'<p class="insight-why"><strong>{"आधार:" if hi else "Why this appears:"}</strong> '
                    f"{escape(src_txt)}"
                    f"{f' · {escape(ref_txt)}' if ref_txt else ''}</p>"
                    f"</div>"
                )
            b_blocks.append(f'<h3 class="sub-head">{b_hi if hi else b_en}</h3>{"".join(cards)}')
        if b_blocks:
            p5_html = f"""
            <div class="page-break"></div>
            {section_header("CHAPTER IV · SYNTHESIS", "प्रमुख ज्योतिषीय निष्कर्ष" if hi else "Key Astrological Insights")}
            {"".join(b_blocks)}
            """

    # ── PAGE 6: DASHA & TIMING INTELLIGENCE + D10 + SAV ──
    now_utc = datetime.now(UTC)
    mahas = [r for r in data["dasha"]["periods"] if r["level"] == 1]
    maha_rows = []
    for m_row in mahas:
        s_dt = datetime.fromisoformat(m_row["start"])
        e_dt = datetime.fromisoformat(m_row["end"])
        is_cur = s_dt <= now_utc < e_dt
        tag = f' <span class="badge gold">{"वर्तमान" if hi else "Current"}</span>' if is_cur else ""
        maha_rows.append(
            f"<tr>"
            f"<td><strong>{escape(planet_full(m_row['lords'][0], lang))}</strong>{tag}</td>"
            f"<td>{_fmt_date(m_row['start'], tz, dev)}</td>"
            f"<td>{_fmt_date(m_row['end'], tz, dev)}</td>"
            f"</tr>"
        )

    # Build minimal objects for timeline SVG
    class _M:
        def __init__(self, d: dict[str, Any]) -> None:
            self.lords = tuple(d["lords"])
            self.start_utc = d["start"]
            self.end_utc = d["end"]
            self.start = datetime.fromisoformat(d["start"]).timestamp()
            self.end = datetime.fromisoformat(d["end"]).timestamp()

    timeline_svg = render_dasha_timeline([_M(m_row) for m_row in mahas], now_utc, tz, lang, dev)
    yog_info = dasha_conv.get("yogini") or {}
    ch_info = dasha_conv.get("chara") or {}

    p6_html = f"""
    <div class="page-break"></div>
    {section_header("CHAPTER V · TIMING INTELLIGENCE", "दशा चक्र, गोचर एवं अष्टकवर्ग" if hi else "Dasha Timeline & Timing Intelligence")}
    <div class="card">
      <div style="font-size:8.5pt;color:{PALETTE["muted"]};margin-bottom:4px;">
        {"१२०-वर्षीय विंशोत्तरी महादशा क्रम (स्वर्ण पट्टी = वर्तमान महादशा)" if hi else "120-Year Vimshottari Mahadasha Timeline (Gold = Current Period)"} · {escape(tz_lbl)}
      </div>
      {timeline_svg}
    </div>
    <div class="two-col">
      <div class="col">
        <table>
          <thead><tr><th>{"महादशा" if hi else "Mahadasha"}</th><th>{"आरम्भ" if hi else "Start"} ({escape(tz_lbl)})</th><th>{"समाप्ति" if hi else "End"}</th></tr></thead>
          <tbody>{"".join(maha_rows)}</tbody>
        </table>
      </div>
      <div class="col">
        <div class="card">
          <h3 class="sub-head">{"दशा समन्वय" if hi else "Multi-Dasha Confirmation"}</h3>
          <p style="margin:4px 0;"><strong>{"विंशोत्तरी:" if hi else "Vimshottari:"}</strong> {escape(vim_str)}</p>
          <p style="margin:4px 0;"><strong>{"योगिनी:" if hi else "Yogini:"}</strong> {escape(str(yog_info.get("name", "—")))}</p>
          <p style="margin:4px 0;"><strong>{"चर दशा:" if hi else "Chara Dasha:"}</strong> {escape(sign_name(int(ch_info["sign"]), lang) if ch_info.get("sign") else "—")}</p>
        </div>
        {f'<div class="card"><h3 class="sub-head">{"दशमांश कुंडली (D10 — कर्म)" if hi else "Dashamsha Chart (D10)"}</h3>{render_kundali_svg(ext["d10"], lang, dev)}</div>' if ext.get("d10") else ""}
      </div>
    </div>
    {f'<div class="card"><h3 class="sub-head">{"सर्वाष्टकवर्ग (SAV — कुल " + fmt_digits(ext["sav_total"], dev) + " बिंदु)" if hi else "Sarvashtakavarga (SAV) — 12 Houses"}</h3>{render_sav_chart(ext["sav"], asc_sign, lang, dev)}</div>' if ext.get("sav") else ""}
    """

    # ── PAGE 7: LIFE PROFILE & PERSONALITY ──
    prof_sections = ext.get("patrika_profile") or []
    p7_html = ""
    if prof_sections:
        sec_blocks: list[str] = []
        for sec in prof_sections:
            prof_cards = "".join(
                f'<div class="profile-card">'
                f'<div class="profile-label">{escape(it["label"][lang])}</div>'
                f'<p class="profile-text">{escape(it["text"][lang])}</p>'
                f"</div>"
                for it in sec.get("items", [])
            )
            sec_blocks.append(
                f'<h3 class="sub-head">{escape(sec["title"][lang])}</h3><div class="profile-grid">{prof_cards}</div>'
            )
        p7_html = f"""
        <div class="page-break"></div>
        {section_header("CHAPTER VI · LIFE PROFILE", "जीवन विवरण एवं व्यक्तित्व" if hi else "Life Profile & Personality")}
        {"".join(sec_blocks)}
        """

    # ── PAGE 8: RELATIONSHIPS, FAMILY & JAIMINI INSIGHTS ──
    j_prof = ext.get("jaimini_profile") or {}
    p8_html = ""
    if j_prof:
        ck_rows = "".join(
            f"<tr><td><strong>{escape(c['karaka'])}</strong></td>"
            f"<td>{escape(planet_full(c['planet'], lang))}</td>"
            f"<td>{escape(fmt_digits(round(float(c['deg_in_sign']), 2), dev))}°</td></tr>"
            for c in j_prof.get("chara_karakas", [])
        )
        rel_dom: dict[str, Any] = next(
            (d for d in domains if d.get("domain") == "relationships"), {}
        )
        rel_sum = rel_dom.get("summary", {}).get(lang, "")
        p8_html = f"""
        <div class="page-break"></div>
        {
            section_header(
                "CHAPTER VII · JAIMINI & RELATIONSHIPS",
                "रिश्ते, परिवार एवं जैमिनी विश्लेषण"
                if hi
                else "Relationships, Family & Jaimini Insights",
            )
        }
        <div class="two-col">
          <div class="col">
            <table>
              <thead><tr><th>{"चर कारक" if hi else "Karaka"}</th><th>{
            "ग्रह" if hi else "Planet"
        }</th><th>{"अंश" if hi else "Deg"}</th></tr></thead>
              <tbody>{ck_rows}</tbody>
            </table>
          </div>
          <div class="col card">
            <h3 class="sub-head">{
            "आरूढ़, उपपद एवं कारकांश" if hi else "Arudha, Upapada & Karakamsha"
        }</h3>
            <p style="margin:4px 0;"><strong>{"कारकांश:" if hi else "Karakamsha:"}</strong> {
            escape(sign_name(int(j_prof.get("karakamsha_sign", 1)), lang))
        }</p>
            <p style="margin:4px 0;"><strong>{
            "आरूढ़ लग्न (AL):" if hi else "Arudha Lagna (AL):"
        }</strong> {escape(sign_name(int(j_prof.get("arudha_lagna_sign", 1)), lang))}</p>
            <p style="margin:4px 0;"><strong>{
            "उपपद लग्न (UL):" if hi else "Upapada Lagna (UL):"
        }</strong> {escape(sign_name(int(j_prof.get("upapada_lagna_sign", 1)), lang))}</p>
            <p style="margin:4px 0;"><strong>{
            "AK–AmK संबंध:" if hi else "AK–AmK Alignment:"
        }</strong> {
            escape(
                ("हाँ (सक्रिय)" if j_prof.get("ak_amk_connected") else "स्वतंत्र")
                if hi
                else ("Connected" if j_prof.get("ak_amk_connected") else "Independent")
            )
        }</p>
            <p style="margin:4px 0;"><strong>{"DK–UL संबंध:" if hi else "DK–UL Alignment:"}</strong> {
            escape(
                ("हाँ (सहयोगी)" if j_prof.get("dk_ul_connected") else "स्वतंत्र")
                if hi
                else ("Connected" if j_prof.get("dk_ul_connected") else "Independent")
            )
        }</p>
          </div>
        </div>
        <div class="card">
          <h3 class="sub-head">{
            "सप्तम भाव, कारक एवं नवांश समन्वय"
            if hi
            else "7th House, Spouse Significator & Navamsha Synthesis"
        }</h3>
          <p style="margin:4px 0;"><strong>{
            "कारक आधार:" if hi else "Significator Basis:"
        }</strong> {escape(gender_lbl)}</p>
          {f'<p style="margin:4px 0;">{escape(rel_sum)}</p>' if rel_sum else ""}
          <p style="margin:4px 0;">{
            (
                "जैमिनी प्रणाली राशि दृष्टि और चर कारकों पर आधारित है। उपपद लग्न और दारकारक आपसी समझ, सहयोग और पारिवारिक सामंजस्य की प्रवृत्ति दर्शाते हैं।"
                if hi
                else "Jaimini analysis uses sign-based Rashi Drishti and Chara Karakas independently of Parashari aspects. Relationship indications reflect tendencies for harmony and mutual understanding, never deterministic outcomes."
            )
        }</p>
        </div>
        """

    # ── FINAL PAGE(S): METHODOLOGY, CONFIDENCE & PROVENANCE APPENDIX (opt-in) ──
    p9_html = ""
    if not ext.get("hide_provenance"):
        prov_rows: list[str] = []
        for s in statements or []:
            pr = s.get("provenance", {})
            prov_rows.append(
                f"<tr><td>{escape(str(s.get('rule_id', '')))}</td>"
                f"<td>{escape(str(s.get('tier', '')))}</td>"
                f"<td>{escape(str(pr.get('source_text', '')))} ({escape(str(pr.get('reference', '')))})</td></tr>"
            )
        for it in ranked:
            pr = it.get("provenance", {})
            prov_rows.append(
                f"<tr><td>{escape(str(it.get('rule_id', '')))}</td>"
                f"<td>{escape(str(it.get('tier', '')))}</td>"
                f"<td>{escape(str(pr.get('source_text', '')))} ({escape(str(pr.get('reference', '')))})</td></tr>"
            )
        for sec in prof_sections:
            for it in sec.get("items", []):
                pr = it.get("provenance", {})
                prov_rows.append(
                    f"<tr><td>{escape(str(it.get('rule_id', '')))}</td>"
                    f"<td>{escape(str(it.get('tier', '')))}</td>"
                    f"<td>{escape(str(pr.get('source_text', '')))} ({escape(str(pr.get('reference', '')))})</td></tr>"
                )
        p9_html = f"""
        <div class="page-break"></div>
        {
            section_header(
                "APPENDIX · METHODOLOGY & PROVENANCE",
                "गणना पद्धति, स्थिरता एवं शास्त्र संदर्भ"
                if hi
                else "Methodology, Confidence & Scholarly Provenance",
            )
        }
        <h3 class="sub-head">{
            "जन्म-समय स्थिरता सूचकांक" if hi else "Birth-Time Stability & Confidence"
        }</h3>
        {render_confidence_strip(ext.get("confidence"), lang, dev)}
        <div class="card">
          <p style="margin:3px 0;"><strong>{
            "पंचांग व खगोल इंजन:" if hi else "Ephemeris & Ayanamsa:"
        }</strong> Skyfield DE440s · {escape(ay_lbl)} · {escape(bh_lbl)}</p>
          <p style="margin:3px 0;"><strong>{
            "प्रामाणिक संस्करण:" if hi else "Canonical Editions:"
        }</strong> BPHS (Ranjan V1/V2), Laghu Parashari, Phaladeepika (Sastri 1937), Saravali (Santhanam 1983), Jaimini Upadesha Sutras (Rath 1997)</p>
          <p style="margin:3px 0;"><strong>{"सीमाएँ:" if hi else "Interpretive Limits:"}</strong> {
            "यह प्रतिवेदन पारंपरिक ज्योतिषीय सिद्धांतों पर आधारित है; इसे चिकित्सीय, कानूनी या निश्चित भविष्यवाणी के रूप में न लें।"
            if hi
            else "This publication presents traditional Jyotish principles; analytical indices are not statistical event probabilities or medical/legal advice."
        }</p>
        </div>
        {
            f'<h3 class="sub-head">{"नियम एवं शास्त्र संदर्भ (Provenance)" if hi else "Rule & Classical Provenance"}</h3><table><thead><tr><th>{"नियम" if hi else "Rule ID"}</th><th>{"स्तर" if hi else "Tier"}</th><th>{"ग्रंथ एवं संदर्भ" if hi else "Source & Reference"}</th></tr></thead><tbody>{"".join(prov_rows)}</tbody></table>'
            if prov_rows
            else ""
        }
        """

    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8" />
<title>{"पराशर चक्षु — वैदिक जन्म पत्रिका" if hi else "ParasharChakshu — Vedic Birth Chart"}</title>
<style>{css}</style>
</head>
<body>
  {p1_html}
  {p2_html}
  {p3_html}
  {p4_html}
  {p5_html}
  {p6_html}
  {p7_html}
  {p8_html}
  {p9_html}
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
    """Render an editorial WeasyPrint PDF for the computed Kundali."""
    from weasyprint import HTML  # type: ignore[import-not-found]

    html = _build_html(
        data,
        charts,
        statements,
        lang=lang,
        display_zone=display_zone,
        devanagari_digits=devanagari_digits,
        extended_data=extended_data,
    )
    return bytes(HTML(string=html).write_pdf())
