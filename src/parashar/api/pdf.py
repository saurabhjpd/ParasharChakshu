"""Publication-grade Vedic Janam Patrika PDF generator via WeasyPrint + HarfBuzz (FR-707, FR-708)."""

from __future__ import annotations

from datetime import datetime
from html import escape
from typing import Any, Literal
from zoneinfo import ZoneInfo

from parashar.api.render import centroid
from parashar.astrocore.charts import Chart
from parashar.contracts.geometry import HOUSE_POLYGONS, VIEWBOX
from parashar.contracts.zodiac import LAGNA_ABBR, NAKSHATRAS, PLANETS, SIGNS

_ROLE_HI = {"YOGAKARAKA": "योगकारक", "BENEFIC": "शुभ", "NEUTRAL": "सम", "MALEFIC": "अशुभ"}

_DEV_TRANS = str.maketrans("0123456789", "०१२३४५६७८९")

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


def _d(val: Any, dev: bool) -> str:
    s = str(val)
    return s.translate(_DEV_TRANS) if dev else s


def _sign_name(sign_num: int, lang: Literal["en", "hi"]) -> str:
    return SIGNS[sign_num - 1][1 if lang == "hi" else 0]


def _planet_full(pid: str, lang: Literal["en", "hi"]) -> str:
    return PLANETS[pid][1 if lang == "hi" else 0]


def _planet_abbr(pid: str, lang: Literal["en", "hi"]) -> str:
    if pid == "AS":
        return LAGNA_ABBR[lang]
    return PLANETS[pid][3 if lang == "hi" else 2]


def _render_html_chart(chart: Chart, lang: Literal["en", "hi"], dev: bool) -> str:
    """Render a North Indian chart using SVG geometry + HTML/Pango text overlays.

    Keeping text in HTML (rather than SVG <text>) ensures WeasyPrint shapes every
    Devanagari conjunct and vowel matra through Pango + HarfBuzz without clipping.
    """
    lines: list[str] = [
        f'<svg viewBox="0 0 {VIEWBOX} {VIEWBOX}" xmlns="http://www.w3.org/2000/svg">'
    ]
    overlays: list[str] = []
    cells = {c.house: c for c in chart.cells}

    for house, poly in HOUSE_POLYGONS.items():
        pts = " ".join(f"{x},{y}" for x, y in poly)
        lines.append(f'<polygon points="{pts}" fill="none" stroke="#7c2d12" stroke-width="2"/>')
        cell = cells[house]
        vx, vy = min(poly, key=lambda p: (p[0] - 200) ** 2 + (p[1] - 200) ** 2)
        cx, cy = centroid(poly)
        nx, ny = vx + (cx - vx) * 0.28, vy + (cy - vy) * 0.28
        overlays.append(
            f'<span class="ch-rashi" style="left:{nx / VIEWBOX * 100:.2f}%;top:{ny / VIEWBOX * 100:.2f}%;">'
            f"{escape(_d(cell.rashi, dev))}</span>"
        )
        if cell.planets:
            labels = [_planet_abbr(pid, lang) for pid in cell.planets]
            is_triangle = len(poly) == 3
            if len(labels) <= 2 and not (is_triangle and len(labels) == 2):
                txt = "<br/>".join(escape(lb) for lb in labels)
            elif len(labels) <= 3:
                txt = ", ".join(escape(lb) for lb in labels)
            else:
                pairs = [", ".join(labels[i : i + 2]) for i in range(0, len(labels), 2)]
                txt = "<br/>".join(escape(p) for p in pairs)
            # Nudge planet block slightly away from the inner vertex in triangles
            py = cy + (cy - vy) * 0.08 if is_triangle else cy
            overlays.append(
                f'<span class="ch-planets" style="left:{cx / VIEWBOX * 100:.2f}%;top:{py / VIEWBOX * 100:.2f}%;">'
                f"{txt}</span>"
            )

    lines.append("</svg>")
    return f'<div class="chart-stage">{"".join(lines)}{"".join(overlays)}</div>'


def _fmt_date(iso_utc: str, tz: ZoneInfo, dev: bool) -> str:
    dt = datetime.fromisoformat(iso_utc).astimezone(tz)
    return _d(dt.strftime("%Y-%m-%d"), dev)


def _tz_label(tz_name: str) -> str:
    if tz_name == "Asia/Kolkata":
        return "IST"
    return tz_name.rsplit("/", 1)[-1].replace("_", " ")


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
    m = data["manifest"]
    inp = m["input"]
    cfg = m["config"]
    lagna = data["lagna"]
    av = data["avakhada"]
    pan = data["panchang"]

    d1_html = _render_html_chart(charts["D1"], lang, dev)
    d9_html = _render_html_chart(charts["D9"], lang, dev)
    chandra_html = _render_html_chart(charts["CHANDRA"], lang, dev)

    lagna_lbl = _sign_name(int(lagna["sign"]), lang)
    lagna_nak = NAKSHATRAS[int(lagna["nakshatra"]) - 1][1 if hi else 0]
    naam_lbl = data["naam_akshar"][lang]
    birth_lord = _planet_full(data["dasha"]["birth_lord"], lang)
    ay_lbl = _AYANAMSA_HI.get(cfg["ayanamsa"], cfg["ayanamsa"]) if hi else cfg["ayanamsa"]
    bhava_key = cfg.get("bhava_system", "SRIPATI")
    bhava_lbl = _BHAVA_HI.get(bhava_key, bhava_key) if hi else bhava_key
    paksha_raw = str(pan["tithi"]["paksha"]).upper()
    paksha_lbl = (
        _PAKSHA_HI.get(paksha_raw, pan["tithi"]["paksha"]) if hi else pan["tithi"]["paksha"]
    )

    # Planet table rows (Lagna + 9 Grahas)
    p_rows: list[str] = [
        f"<tr class='lagna-row'><td><b>{'लग्न' if hi else 'Lagna'}</b></td>"
        f"<td>{escape(lagna_lbl)}</td>"
        f"<td>{_d(lagna['degree'], dev)}</td>"
        f"<td>{escape(lagna_nak)} ({_d(lagna['pada'], dev)})</td>"
        f"<td>{_d('1', dev)} / {_d('1', dev)}</td>"
        f"<td>—</td></tr>"
    ]
    for p in data["planets"]:
        pname = _planet_full(p["id"], lang)
        sname = _sign_name(int(p["sign"]), lang)
        nname = NAKSHATRAS[int(p["nakshatra"]) - 1][1 if hi else 0]
        flags: list[str] = []
        if p["retrograde"]:
            flags.append("वक्री" if hi else "R")
        if p["combust"]:
            flags.append("अस्त" if hi else "C")
        if p["vargottama"]:
            flags.append("वर्गोत्तम" if hi else "V")
        dig_raw = p["dignity"]
        dig = (_DIGNITY_HI.get(dig_raw, dig_raw) if hi else dig_raw) if dig_raw else "—"
        if flags:
            flag_str = ", ".join(flags)
            dig = flag_str if dig == "—" else f"{dig} ({flag_str})"
        p_rows.append(
            f"<tr><td><b>{escape(pname)}</b></td>"
            f"<td>{escape(sname)}</td>"
            f"<td>{escape(_d(p['degree'], dev))}</td>"
            f"<td>{escape(nname)} ({_d(p['pada'], dev)})</td>"
            f"<td>{_d(p['house_whole'], dev)} / {_d(p['house_chalit'], dev)}</td>"
            f"<td>{escape(dig)}</td></tr>"
        )

    # 9 Mahadasha cards (3x3 compact grid)
    maha_cards: list[str] = []
    for row in [r for r in data["dasha"]["periods"] if r["level"] == 1]:
        lord = _planet_full(row["lords"][0], lang)
        maha_cards.append(
            f'<div class="dasha-cell">'
            f'<div class="d-lord">{escape(lord)}</div>'
            f'<div class="d-dates">{_fmt_date(row["start"], tz, dev)} → {_fmt_date(row["end"], tz, dev)}</div>'
            f"</div>"
        )

    # First 9 Antardashas under birth Mahadasha
    maha_lord_0 = data["dasha"]["birth_lord"]
    antar_rows = [
        r for r in data["dasha"]["periods"] if r["level"] == 2 and r["lords"][0] == maha_lord_0
    ]
    antar_html = "".join(
        f"<tr><td><b>{escape(_planet_full(r['lords'][0], lang))} – {escape(_planet_full(r['lords'][1], lang))}</b></td>"
        f"<td>{_fmt_date(r['start'], tz, dev)}</td><td>{_fmt_date(r['end'], tz, dev)}</td></tr>"
        for r in antar_rows
    )

    kb_cards = "".join(
        f'<div class="kb-card">{escape(s["text"][lang])}</div>' for s in (statements or [])[:12]
    )

    fp_short = m["fingerprint"][:20]
    zone_lbl = str(inp.get("zone") or inp.get("offset_source", ""))
    date_part, time_part = inp["local"].split("T")
    samvat_line = ""
    if extended_data and extended_data.get("samvat_masa"):
        sm = extended_data["samvat_masa"]
        samvat_lbl = "संवत् / मास" if hi else "Samvat / Masa"
        samvat_line = (
            f'<div class="kv-line"><span class="kv-k">{samvat_lbl}:</span> '
            f"<b>{_d(sm['vikram_samvat'], dev)} · {escape(sm['masa'][lang])}</b></div>"
        )
    domain_rows_html = ""
    planet_strength_html = ""
    active_dasha_html = ""
    upaya_html = ""
    patrika_profile_html = ""
    if extended_data and extended_data.get("domains"):
        domain_rows_html = "".join(
            f"<tr><td><b>{escape(d['title'][lang])}</b></td>"
            f"<td>{_d(d['score'], dev)}/{_d(100, dev)}</td>"
            f"<td>{escape(d['outlook'][lang])}</td>"
            f"<td>{escape(d['summary'][lang])}</td></tr>"
            for d in extended_data["domains"]
        )
    if extended_data and extended_data.get("eff_scores"):
        eff = extended_data["eff_scores"]
        fn = extended_data.get("func_nature", {})
        avayogi = extended_data.get("avayogi")
        ps_rows: list[str] = []
        for pid in ("SU", "MO", "MA", "ME", "JU", "VE", "SA"):
            sc = eff[pid]
            role_raw = fn.get(pid, {}).get("role", "NEUTRAL")
            role_lbl = _ROLE_HI.get(role_raw, role_raw) if hi else role_raw
            note = (
                "अत्यंत निर्बल"
                if (hi and sc < 30)
                else (
                    "Weak"
                    if sc < 30
                    else (
                        "प्रबल"
                        if (hi and sc >= 65)
                        else ("Strong" if sc >= 65 else "मध्यम" if hi else "Moderate")
                    )
                )
            )
            ps_rows.append(
                f"<tr><td><b>{escape(_planet_full(pid, lang))}</b></td>"
                f"<td>{_d(sc, dev)} / {_d(100, dev)}</td>"
                f"<td>{escape(role_lbl)}</td>"
                f"<td>{escape(note)}</td></tr>"
            )
        planet_strength_html = "".join(ps_rows)
        dc = extended_data.get("dasha_conv", {})
        vim_str = " → ".join(_planet_full(x, lang) for x in dc.get("vimshottari", []))
        yog_obj = dc.get("yogini", {})
        yog_str = (
            f"{yog_obj.get('yogini', '')} ({_planet_full(yog_obj['lord'], lang)})"
            if yog_obj.get("lord")
            else "—"
        )
        av_lbl = _planet_full(avayogi, lang) if avayogi else "—"
        active_dasha_html = (
            f'<div class="kb-card"><b>{"वर्तमान सक्रिय दशा (आज की स्थिति)" if hi else "Currently Active Dasha"}:</b> '
            f"{'विंशोत्तरी' if hi else 'Vimshottari'}: <b>{escape(vim_str)}</b> · "
            f"{'योगिनी' if hi else 'Yogini'}: <b>{escape(yog_str)}</b> · "
            f"{'अवयोगी ग्रह' if hi else 'Avayogi'}: <b>{escape(av_lbl)}</b></div>"
        )
        up = extended_data.get("upaya", {})
        ip = up.get("ishta_practice", {})
        upaya_html = (
            f'<div class="kb-card"><b>{"आध्यात्मिक एवं वैदिक उपाय (सात्विक)" if hi else "Spiritual Discipline (Upaya)"}:</b> '
            f"{escape(ip.get('mantra', ''))} · {escape(ip.get('daan', ''))} · {escape(ip.get('seva', ''))}</div>"
        )
        prof_sections = extended_data.get("patrika_profile", [])
        if prof_sections:
            sec_blocks: list[str] = []
            for sec in prof_sections:
                items_html = "".join(
                    f'<div class="kb-card"><b>{escape(it["label"][lang])}:</b> {escape(it["text"][lang])}</div>'
                    for it in sec.get("items", [])
                )
                sec_blocks.append(
                    f'<h3 style="margin-top:8px;">{escape(sec["title"][lang])}</h3>{items_html}'
                )
            patrika_profile_html = (
                '<div class="page-break"></div>'
                f"<h2>{'व्यक्तित्व, रंग-रूप, माता-पिता, भाई-बहन एवं जीवन विवरण' if hi else 'Appearance, Family, Education, Career & Life Profile'}</h2>"
                + "".join(sec_blocks)
            )
            if not extended_data.get("hide_provenance"):
                prov_rows: list[str] = []
                for s in statements or []:
                    pr = s.get("provenance", {})
                    prov_rows.append(
                        f"<tr><td>{escape(str(s.get('rule_id', '')))}</td>"
                        f"<td>{escape(str(s.get('tier', '')))}</td>"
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
                if prov_rows:
                    patrika_profile_html += (
                        '<div class="page-break"></div>'
                        f"<h2>{'परिशिष्ट: नियम एवं शास्त्र संदर्भ (Provenance)' if hi else 'Appendix: Rule & Classical Provenance'}</h2>"
                        "<table><thead><tr>"
                        f"<th>{'नियम' if hi else 'Rule ID'}</th>"
                        f"<th>{'स्तर' if hi else 'Tier'}</th>"
                        f"<th>{'ग्रंथ एवं अध्याय' if hi else 'Source & Reference'}</th>"
                        f"</tr></thead><tbody>{''.join(prov_rows)}</tbody></table>"
                    )
            ranked = extended_data.get("ranked_insights") or []
            if ranked:
                buckets: list[tuple[str, str, str]] = [
                    ("MAIN_INDICATION", "मुख्य संकेत", "Main indications"),
                    ("QUALIFICATION", "ध्यान देने योग्य बातें", "Important considerations"),
                    ("TIMING_INFLUENCE", "वर्तमान समय का प्रभाव", "Current period influences"),
                ]
                b_html = []
                for b_key, b_hi, b_en in buckets:
                    b_items = [x for x in ranked if x.get("presentation_category") == b_key]
                    if not b_items:
                        continue
                    rows = "".join(
                        f'<p style="margin:3px 0;">• {escape(it["text"][lang])} '
                        f'<span style="color:#666;font-size:8.5pt;">[{escape(it["rule_id"])} · {escape(it["tier"])}]</span></p>'
                        for it in b_items
                    )
                    b_html.append(f'<h3 style="margin-top:8px;">{b_hi if hi else b_en}</h3>{rows}')
                if b_html:
                    patrika_profile_html = (
                        '<div class="page-break"></div>'
                        f"<h2>{'प्रमुख निष्कर्ष एवं समय संकेत' if hi else 'Key Insights & Period Influences'}</h2>"
                        + "".join(b_html)
                        + patrika_profile_html
                    )
            patrika_profile_html += (
                '<p style="margin-top:12px;color:#666;font-size:8pt;">'
                "Engine: Skyfield DE440s · Ayanamsa: Lahiri · Bhava: Sripati · Knowledge Bank: v2.0 (462 rules)"
                "</p>"
            )

    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8" />
<style>
  @font-face {{
    font-family: "NotoDev";
    src: url("file:///usr/share/fonts/truetype/noto/NotoSansDevanagari-Regular.ttf");
    font-weight: 400;
  }}
  @font-face {{
    font-family: "NotoDev";
    src: url("file:///usr/share/fonts/truetype/noto/NotoSansDevanagari-Bold.ttf");
    font-weight: 700;
  }}
  @page {{
    size: A4;
    margin: 13mm 11mm 13mm 11mm;
    @top-left {{
      content: "{"पराशर चक्षु · वैदिक जन्म पत्रिका" if hi else "Parashar Chakshu · Vedic Birth Chart"}";
      font-family: "NotoDev", "DejaVu Sans", sans-serif;
      font-size: 7.5pt;
      color: #78716c;
      border-bottom: 0.5pt solid #e7e5e4;
      padding-bottom: 2mm;
      margin-bottom: 2mm;
    }}
    @top-right {{
      content: "{escape(_d(date_part, dev))} · {escape(_d(time_part[:5], dev))} ({escape(tz_lbl)})";
      font-family: "NotoDev", "DejaVu Sans", sans-serif;
      font-size: 7.5pt;
      color: #78716c;
      border-bottom: 0.5pt solid #e7e5e4;
      padding-bottom: 2mm;
      margin-bottom: 2mm;
    }}
    @bottom-left {{
      content: "SHA-256: {fp_short}… · {"पराशरी मानक" if hi else "Parashari Standard"}";
      font-family: "NotoDev", "DejaVu Sans", sans-serif;
      font-size: 7pt;
      color: #78716c;
      border-top: 0.5pt solid #e7e5e4;
      padding-top: 2mm;
    }}
    @bottom-right {{
      content: "{"पृष्ठ " if hi else "Page "}" counter(page) " / " counter(pages);
      font-family: "NotoDev", "DejaVu Sans", sans-serif;
      font-size: 7pt;
      color: #78716c;
      border-top: 0.5pt solid #e7e5e4;
      padding-top: 2mm;
    }}
  }}
  @page :first {{
    margin-top: 9mm;
    @top-left {{ content: none; border: none; }}
    @top-right {{ content: none; border: none; }}
  }}
  * {{ box-sizing: border-box; }}
  body {{
    font-family: "NotoDev", "DejaVu Sans", sans-serif;
    font-size: 8.3pt;
    color: #1c1917;
    margin: 0;
    line-height: 1.38;
  }}
  .masthead {{
    text-align: center;
    background: #fffbeb;
    border: 1pt solid #d97706;
    border-top: 3pt solid #7c2d12;
    border-radius: 4px;
    padding: 6px 12px 7px;
    margin-bottom: 8px;
  }}
  .invocation {{ font-size: 7.5pt; color: #9a3412; font-weight: 700; letter-spacing: 0.3px; }}
  .masthead h1 {{ margin: 1px 0; font-size: 13.5pt; color: #7c2d12; font-weight: 700; }}
  .masthead .sub {{ font-size: 7.8pt; color: #57534e; }}

  .meta-grid {{
    display: table;
    width: 100%;
    border-collapse: collapse;
    background: #fafaf9;
    border: 0.6pt solid #d6d3d1;
    margin-bottom: 8px;
    font-size: 7.9pt;
  }}
  .meta-row {{ display: table-row; }}
  .meta-cell {{
    display: table-cell;
    width: 33.33%;
    padding: 4px 7px;
    border-bottom: 0.4pt solid #e7e5e4;
    border-right: 0.4pt solid #e7e5e4;
  }}
  .meta-cell:last-child {{ border-right: none; }}
  .meta-lbl {{ color: #78716c; font-size: 7.2pt; display: block; }}
  .meta-val {{ color: #1c1917; font-weight: 700; }}

  .charts-row {{
    display: table;
    width: 100%;
    table-layout: fixed;
    border-spacing: 6px 0;
    margin: 0 -6px 8px -6px;
  }}
  .chart-card {{
    display: table-cell;
    width: 33.33%;
    border: 0.6pt solid #d6d3d1;
    background: #ffffff;
    border-radius: 4px;
    padding: 5px 6px 6px;
    text-align: center;
    vertical-align: top;
  }}
  .chart-title {{ font-size: 8.5pt; font-weight: 700; color: #7c2d12; margin: 0 0 4px; }}
  .chart-stage {{
    position: relative;
    width: 162px;
    height: 162px;
    margin: 0 auto;
    background: #fffdf9;
  }}
  .chart-stage svg {{ width: 162px; height: 162px; display: block; }}
  .ch-rashi {{
    position: absolute;
    transform: translate(-50%, -50%);
    font-size: 6.8pt;
    font-weight: 700;
    color: #9a3412;
    line-height: 1;
  }}
  .ch-planets {{
    position: absolute;
    transform: translate(-50%, -50%);
    font-size: 7.2pt;
    font-weight: 700;
    color: #1c1917;
    line-height: 1.12;
    text-align: center;
    white-space: nowrap;
  }}

  h2 {{
    font-size: 9.2pt;
    color: #7c2d12;
    margin: 6px 0 4px;
    padding-left: 6px;
    border-left: 2.5pt solid #d97706;
    font-weight: 700;
  }}
  table {{ width: 100%; border-collapse: collapse; font-size: 7.8pt; margin-bottom: 7px; }}
  th {{
    background: #7c2d12;
    color: #fffbeb;
    text-align: left;
    padding: 3.5px 6px;
    font-weight: 700;
  }}
  td {{ padding: 3px 6px; border-bottom: 0.4pt solid #e7e5e4; }}
  tr:nth-child(even) td {{ background: #fafaf9; }}
  tr.lagna-row td {{ background: #fef3c7; }}

  .two-col {{ display: table; width: 100%; table-layout: fixed; border-spacing: 8px 0; margin: 0 -8px; }}
  .col-box {{
    display: table-cell;
    width: 50%;
    background: #fafaf9;
    border: 0.6pt solid #d6d3d1;
    border-radius: 4px;
    padding: 6px 8px;
    vertical-align: top;
    font-size: 7.9pt;
  }}
  .col-box h3 {{ margin: 0 0 4px; font-size: 8.8pt; color: #7c2d12; border-bottom: 0.5pt solid #e7e5e4; padding-bottom: 2px; }}
  .kv-line {{ margin: 1.5px 0; }}
  .kv-k {{ color: #57534e; }}

  .page-break {{ page-break-before: always; }}
  .dasha-grid {{ display: table; width: 100%; border-spacing: 5px; margin: 0 -5px 6px -5px; }}
  .dasha-row {{ display: table-row; }}
  .dasha-cell {{
    display: table-cell;
    width: 33.33%;
    background: #fafaf9;
    border: 0.5pt solid #d6d3d1;
    border-left: 2.5pt solid #7c2d12;
    border-radius: 3px;
    padding: 4px 7px;
  }}
  .d-lord {{ font-weight: 700; font-size: 8.4pt; color: #7c2d12; }}
  .d-dates {{ font-size: 7.4pt; color: #44403c; }}

  .kb-card {{
    background: #fafaf9;
    border: 0.5pt solid #e7e5e4;
    border-left: 2.5pt solid #d97706;
    border-radius: 3px;
    padding: 5px 8px;
    margin-bottom: 5px;
    font-size: 8.1pt;
  }}
  .badge {{
    display: inline-block;
    background: #fef3c7;
    color: #92400e;
    border: 0.5pt solid #d97706;
    border-radius: 2px;
    padding: 0 4px;
    font-size: 7pt;
    font-weight: 700;
    margin-right: 4px;
  }}
</style>
</head>
<body>
  <div class="masthead">
    <div class="invocation">{"॥ श्री गणेशाय नमः ॥" if hi else "PARASHAR CHAKSHU"}</div>
    <h1>{"वैदिक जन्म पत्रिका (पराशरी)" if hi else "Vedic Birth Chart (Parashari)"}</h1>
    <div class="sub">{
        "निरयण ग्रह गणित · पंचांग · अवकहड़ा · विंशोत्तरी दशा · पराशरी विश्लेषण"
        if hi
        else "Sidereal Ephemeris · Panchang · Avakhada · Vimshottari Dasha · BPHS Readings"
    }</div>
  </div>

  <div class="meta-grid">
    <div class="meta-row">
      <div class="meta-cell"><span class="meta-lbl">{
        "जन्म तिथि व समय" if hi else "Birth Date & Time"
    }</span><span class="meta-val">{_d(date_part, dev)} · {_d(time_part[:5], dev)} ({
        escape(zone_lbl)
    })</span></div>
      <div class="meta-cell"><span class="meta-lbl">{
        "स्थान निर्देशांक" if hi else "Coordinates"
    }</span><span class="meta-val">{_d(inp["latitude"], dev)}° N, {
        _d(inp["longitude"], dev)
    }° E</span></div>
      <div class="meta-cell"><span class="meta-lbl">{
        "लग्न / नामाक्षर" if hi else "Lagna / Naam Akshar"
    }</span><span class="meta-val">{escape(lagna_lbl)} {_d(lagna["degree"], dev)} · {
        escape(naam_lbl)
    }</span></div>
    </div>
    <div class="meta-row">
      <div class="meta-cell"><span class="meta-lbl">{
        "राशि / नक्षत्र-चरण" if hi else "Rashi / Nakshatra-Pada"
    }</span><span class="meta-val">{escape(av["rashi"][lang])} · {
        escape(pan["nakshatra"]["name"][lang])
    }</span></div>
      <div class="meta-cell"><span class="meta-lbl">{
        "अयनांश / भाव प्रणाली" if hi else "Ayanamsa / Bhava"
    }</span><span class="meta-val">{escape(ay_lbl)} ({_d(cfg["ayanamsa_value"], dev)}°) · {
        escape(bhava_lbl)
    }</span></div>
      <div class="meta-cell"><span class="meta-lbl">{
        "जन्म दशा शेष" if hi else "Birth Dasha Balance"
    }</span><span class="meta-val">{escape(birth_lord)} ({_d(data["dasha"]["balance_years"], dev)} {
        "वर्ष" if hi else "yr"
    })</span></div>
      <div class="meta-cell"><span class="meta-lbl">{
        "लिंग (कारक आधार)" if hi else "Gender (Karaka Basis)"
    }</span><span class="meta-val">{
        escape(
            {"M": "पुरुष" if hi else "Male", "F": "महिला" if hi else "Female"}.get(
                (extended_data or {}).get("gender", "O"), "तटस्थ" if hi else "Unspecified"
            )
        )
    }</span></div>
    </div>
  </div>

  <div class="charts-row">
    <div class="chart-card"><div class="chart-title">{
        "लग्न कुंडली (D1)" if hi else "Lagna Chart (D1)"
    }</div>{d1_html}</div>
    <div class="chart-card"><div class="chart-title">{
        "नवमांश कुंडली (D9)" if hi else "Navamsa Chart (D9)"
    }</div>{d9_html}</div>
    <div class="chart-card"><div class="chart-title">{"चन्द्र कुंडली" if hi else "Chandra Chart"}</div>{
        chandra_html
    }</div>
  </div>

  <h2>{"ग्रह स्पष्ट (निरयण)" if hi else "Planetary Positions (Sidereal)"}</h2>
  <table>
    <thead>
      <tr>
        <th>{"ग्रह" if hi else "Body"}</th>
        <th>{"राशि" if hi else "Sign"}</th>
        <th>{"अंश-कला-विकला" if hi else "Degree"}</th>
        <th>{"नक्षत्र (चरण)" if hi else "Nakshatra (Pada)"}</th>
        <th>{"भाव / चलित" if hi else "House / Chalit"}</th>
        <th>{"अवस्था" if hi else "Dignity / Flags"}</th>
      </tr>
    </thead>
    <tbody>{"".join(p_rows)}</tbody>
  </table>

  <div class="two-col">
    <div class="col-box">
      <h3>{"जन्मकालीन पंचांग" if hi else "Birth Panchang"}</h3>
      {samvat_line}
      <div class="kv-line"><span class="kv-k">{"वार" if hi else "Vara"}:</span> <b>{
        escape(pan["vara"]["name"][lang])
    }</b></div>
      <div class="kv-line"><span class="kv-k">{
        "पक्ष / तिथि" if hi else "Paksha / Tithi"
    }:</span> <b>{escape(paksha_lbl)} · {escape(pan["tithi"]["name"][lang])}</b></div>
      <div class="kv-line"><span class="kv-k">{"नक्षत्र" if hi else "Nakshatra"}:</span> <b>{
        escape(pan["nakshatra"]["name"][lang])
    }</b></div>
      <div class="kv-line"><span class="kv-k">{"योग / करण" if hi else "Yoga / Karana"}:</span> <b>{
        escape(pan["yoga"]["name"][lang])
    } · {escape(pan["karana"]["name"][lang])}</b></div>
    </div>
    <div class="col-box">
      <h3>{"अवकहड़ा चक्र" if hi else "Avakhada Chakra"}</h3>
      <div class="kv-line"><span class="kv-k">{
        "राशि / स्वामी" if hi else "Rashi / Lord"
    }:</span> <b>{escape(av["rashi"][lang])} / {escape(av["rashi_lord"][lang])}</b></div>
      <div class="kv-line"><span class="kv-k">{
        "वर्ण / वश्य / योनि" if hi else "Varna / Vashya / Yoni"
    }:</span> <b>{escape(av["varna"][lang])} · {escape(av["vashya"][lang])} · {
        escape(av["yoni"][lang])
    }</b></div>
      <div class="kv-line"><span class="kv-k">{
        "गण / नाड़ी / तत्त्व" if hi else "Gana / Nadi / Tatva"
    }:</span> <b>{escape(av["gana"][lang])} · {escape(av["nadi"][lang])} · {
        escape(av["tatva"][lang])
    }</b></div>
      <div class="kv-line"><span class="kv-k">{"पाया / युञ्जा" if hi else "Paya / Yunja"}:</span> <b>{
        escape(av["paya"][lang])
    } · {escape(av["yunja"][lang])}</b></div>
    </div>
  </div>

  <div class="page-break"></div>

  <h2>{"विंशोत्तरी महादशा चक्र (१२० वर्ष)" if hi else "Vimshottari Mahadasha Cycle (120 Years)"}</h2>
  <div class="dasha-grid">
    <div class="dasha-row">{"".join(maha_cards[0:3])}</div>
    <div class="dasha-row">{"".join(maha_cards[3:6])}</div>
    <div class="dasha-row">{"".join(maha_cards[6:9])}</div>
  </div>

  <h2>{"प्रथम महादशा — अन्तर्दशा विवरण" if hi else "Birth Mahadasha — Antardasha Breakdown"} ({
        escape(tz_lbl)
    })</h2>
  <table>
    <thead>
      <tr>
        <th>{"महादशा – अन्तर्दशा" if hi else "Mahadasha – Antardasha"}</th>
        <th>{"प्रारंभ" if hi else "Start"} ({escape(tz_lbl)})</th>
        <th>{"समाप्ति" if hi else "End"} ({escape(tz_lbl)})</th>
      </tr>
    </thead>
    <tbody>{antar_html}</tbody>
  </table>

  <h2>{
        "पराशरी ज्ञान कोश फलादेश (बृहत् पराशर होरा शास्त्र आधारित)"
        if hi
        else "BPHS-Primary Interpretive Readings"
    }</h2>
  {kb_cards if kb_cards else f"<p>{'कोई नियम सक्रिय नहीं' if hi else 'No matching rules.'}</p>"}
  {
        ""
        if not extended_data
        else f'''
  <div class="page-break"></div>
  <h2>{"दशमांश (D10), सर्वाष्टकवर्ग (SAV) एवं योग-जैमिनी" if hi else "Dasamsa (D10), Ashtakavarga SAV, Yogas & Jaimini"}</h2>
  {active_dasha_html}
  <div class="two-col">
    <div class="col-box" style="text-align:center;">
      <h3>{"दशमांश कुंडली (D10 — कर्म)" if hi else "Dasamsa Chart (D10)"}</h3>
      {_render_html_chart(extended_data["d10"], lang, dev)}
    </div>
    <div class="col-box">
      <h3>{"सर्वाष्टकवर्ग (SAV — कुल " + _d(extended_data["sav_total"], dev) + " बिंदु)" if hi else "Sarvashtakavarga (SAV)"}</h3>
      <div class="kv-line">{", ".join(_d(b, dev) for b in extended_data["sav"])}</div>
      <h3 style="margin-top:6px;">{"योग, दोष एवं जैमिनी" if hi else "Yogas, Doshas & Jaimini"}</h3>
      <div class="kv-line"><b>{"योग" if hi else "Yogas"}:</b> {escape(", ".join(extended_data["yogas"]) or "—")}</div>
      <div class="kv-line"><b>{"मांगलिक / कालसर्प" if hi else "Manglik / Kaal Sarpa"}:</b> {escape(extended_data.get("doshas_summary", "—"))}</div>
      <div class="kv-line"><b>{"इष्ट देव" if hi else "Ishta Devata"}:</b> {escape(extended_data["ishta"])}</div>
      <div class="kv-line"><b>{"कर्म संश्लेषण" if hi else "Karma Synthesis"}:</b> {escape(extended_data["karma"])}</div>
    </div>
  </div>
  <h2 style="margin-top:6px;">{"ग्रह प्रभावी बल एवं फलित क्षमता (षड्बल + अवस्था + कारकत्व)" if hi else "Effective Planet Strength & Functional Role"}</h2>
  <table>
    <thead>
      <tr>
        <th>{"ग्रह" if hi else "Planet"}</th>
        <th>{"प्रभावी बल" if hi else "Effective Score"}</th>
        <th>{"कारकत्व" if hi else "Functional Role"}</th>
        <th>{"क्षमता स्तर" if hi else "Capacity"}</th>
      </tr>
    </thead>
    <tbody>{planet_strength_html}</tbody>
  </table>
  <h2 style="margin-top:6px;">{"बहु-आयामी फलादेश (षड्बल + अष्टकवर्ग + त्रि-दशा + गोचर)" if hi else "Multi-Pillar Domain Predictions"}</h2>
  <table>
    <thead>
      <tr>
        <th>{"क्षेत्र" if hi else "Domain"}</th>
        <th>{"अंक" if hi else "Score"}</th>
        <th>{"दृष्टिकोण" if hi else "Outlook"}</th>
        <th>{"विश्लेषण" if hi else "Summary"}</th>
      </tr>
    </thead>
    <tbody>{domain_rows_html}</tbody>
  </table>
  {upaya_html}
  {patrika_profile_html}
  '''
    }
</body>
</html>"""


def render_kundali_pdf(
    data: dict[str, Any],
    charts: dict[str, Chart],
    statements: list[dict[str, Any]] | None = None,
    lang: Literal["en", "hi"] = "hi",
    display_zone: str = "Asia/Kolkata",
    devanagari_digits: bool | None = None,
    extended_data: dict[str, Any] | None = None,
) -> bytes:
    """Render a full Hindi/English Kundali PDF with Noto Sans Devanagari via WeasyPrint."""
    import weasyprint  # type: ignore[import-not-found]

    html = _build_html(
        data,
        charts,
        statements,
        lang=lang,
        display_zone=display_zone,
        devanagari_digits=devanagari_digits,
        extended_data=extended_data,
    )
    pdf_bytes: bytes = weasyprint.HTML(string=html).write_pdf()
    return pdf_bytes
