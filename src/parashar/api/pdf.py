"""Hindi & English PDF report generator using WeasyPrint + Noto Sans Devanagari (FR-707, FR-708)."""

from __future__ import annotations

from html import escape
from typing import Any, Literal

from parashar.api.render import render_svg
from parashar.astrocore.charts import Chart
from parashar.contracts.zodiac import NAKSHATRAS, PLANETS, SIGNS

_DEV_TRANS = str.maketrans("0123456789", "०१२३४५६७८९")


def _d(val: Any, dev: bool) -> str:
    s = str(val)
    return s.translate(_DEV_TRANS) if dev else s


def _sign_name(sign_num: int, lang: Literal["en", "hi"]) -> str:
    return SIGNS[sign_num - 1][1 if lang == "hi" else 0]


def _planet_name(pid: str, lang: Literal["en", "hi"]) -> str:
    return PLANETS[pid][1 if lang == "hi" else 0]


def _build_html(
    data: dict[str, Any],
    charts: dict[str, Chart],
    statements: list[dict[str, Any]] | None,
    lang: Literal["en", "hi"],
) -> str:
    hi = lang == "hi"
    m = data["manifest"]
    inp = m["input"]
    cfg = m["config"]
    lagna = data["lagna"]
    av = data["avakhada"]
    pan = data["panchang"]

    d1_svg = render_svg(charts["D1"], lang=lang, devanagari_digits=hi)
    d9_svg = render_svg(charts["D9"], lang=lang, devanagari_digits=hi)

    title = "पराशर चक्षु — जन्म कुंडली प्रतिवेदन" if hi else "Parashar Chakshu — Kundali Report"
    sub = (
        "वैदिक जन्म कुंडली, पंचांग, अवकहड़ा एवं पराशरी विश्लेषण"
        if hi
        else "Vedic Birth Chart, Panchang, Avakhada & BPHS Readings"
    )
    lagna_lbl = _sign_name(int(lagna["sign"]), lang)
    naam_lbl = data["naam_akshar"][lang]
    birth_lord = _planet_name(data["dasha"]["birth_lord"], lang)

    p_rows = []
    for p in data["planets"]:
        pname = _planet_name(p["id"], lang)
        sname = _sign_name(int(p["sign"]), lang)
        nname = NAKSHATRAS[int(p["nakshatra"]) - 1][1 if hi else 0]
        flags = []
        if p["retrograde"]:
            flags.append("वक्री" if hi else "R")
        if p["combust"]:
            flags.append("अस्त" if hi else "C")
        if p["vargottama"]:
            flags.append("वर्गोत्तम" if hi else "V")
        dig = p["dignity"] or "-"
        if flags:
            dig = f"{dig} ({', '.join(flags)})"
        p_rows.append(
            f"<tr><td><b>{escape(pname)}</b></td>"
            f"<td>{escape(sname)}</td>"
            f"<td>{escape(_d(p['degree'], hi))}</td>"
            f"<td>{escape(nname)} ({_d(p['pada'], hi)})</td>"
            f"<td>{_d(p['house_whole'], hi)} / {_d(p['house_chalit'], hi)}</td>"
            f"<td>{escape(dig)}</td></tr>"
        )

    maha_rows = []
    for row in [r for r in data["dasha"]["periods"] if r["level"] == 1]:
        lord = _planet_name(row["lords"][0], lang)
        maha_rows.append(
            f"<tr><td><b>{escape(lord)}</b></td>"
            f"<td>{_d(row['start'][:10], hi)}</td>"
            f"<td>{_d(row['end'][:10], hi)}</td></tr>"
        )

    kb_cards = []
    for s in (statements or [])[:14]:
        kb_cards.append(
            f'<div class="kb-card">'
            f'<span class="badge">{escape(s["rule_id"])} · {escape(s["tier"])}</span> '
            f"{escape(s['text'][lang])}"
            f"</div>"
        )

    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8" />
<style>
  @page {{
    size: A4;
    margin: 12mm 14mm 14mm 14mm;
    @bottom-left {{
      content: "SHA-256: {m["fingerprint"][:24]}...";
      font-family: "Noto Sans Devanagari", sans-serif;
      font-size: 7.5pt;
      color: #64748b;
    }}
    @bottom-right {{
      content: "{"पृष्ठ " if hi else "Page "}" counter(page) " / " counter(pages);
      font-family: "Noto Sans Devanagari", sans-serif;
      font-size: 7.5pt;
      color: #64748b;
    }}
  }}
  body {{
    font-family: "Noto Sans Devanagari", "Noto Serif Devanagari", sans-serif;
    font-size: 9pt;
    color: #0f172a;
    margin: 0;
    line-height: 1.45;
  }}
  .banner {{
    background: #0f172a;
    color: #f8fafc;
    padding: 12px 16px;
    border-bottom: 3px solid #f59e0b;
    border-radius: 6px 6px 0 0;
    margin-bottom: 10px;
  }}
  .banner h1 {{ margin: 0; font-size: 14pt; color: #f59e0b; }}
  .banner p {{ margin: 2px 0 0; font-size: 8.5pt; color: #cbd5e1; }}
  .meta {{
    background: #f8fafc;
    border: 1px solid #cbd5e1;
    border-radius: 6px;
    padding: 8px 12px;
    margin-bottom: 12px;
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 4px 16px;
    font-size: 8.5pt;
  }}
  .charts {{
    display: table;
    width: 100%;
    table-layout: fixed;
    border-spacing: 10px 0;
    margin: 0 -10px 10px -10px;
  }}
  .chart-box {{
    display: table-cell;
    width: 50%;
    border: 1px solid #cbd5e1;
    border-radius: 6px;
    padding: 8px;
    text-align: center;
    vertical-align: top;
  }}
  .chart-box h3 {{ margin: 0 0 6px; font-size: 9.5pt; color: #0f172a; }}
  .chart-box svg {{ width: 215px; height: 215px; display: block; margin: 0 auto; color: #0f172a; }}
  h2 {{ font-size: 10.5pt; margin: 10px 0 5px; color: #0f172a; border-left: 3px solid #f59e0b; padding-left: 6px; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 8.3pt; margin-bottom: 10px; }}
  th {{ background: #1e293b; color: #fff; text-align: left; padding: 5px 7px; }}
  td {{ padding: 4px 7px; border-bottom: 1px solid #e2e8f0; }}
  tr:nth-child(even) td {{ background: #f8fafc; }}
  .two-col {{ display: flex; gap: 12px; margin-bottom: 8px; }}
  .card {{ flex: 1; background: #f8fafc; border: 1px solid #cbd5e1; border-radius: 6px; padding: 8px 10px; font-size: 8.4pt; }}
  .card h3 {{ margin: 0 0 5px; font-size: 9.5pt; }}
  .page-break {{ page-break-before: always; }}
  .kb-card {{ background: #f8fafc; border: 1px solid #cbd5e1; border-radius: 5px; padding: 6px 9px; margin-bottom: 6px; font-size: 8.5pt; }}
  .badge {{ display: inline-block; background: #fef3c7; color: #92400e; border: 1px solid #f59e0b; border-radius: 3px; padding: 0 5px; font-size: 7.5pt; font-weight: 700; margin-right: 4px; }}
</style>
</head>
<body>
  <div class="banner">
    <h1>{escape(title)}</h1>
    <p>{escape(sub)}</p>
  </div>

  <div class="meta">
    <div><b>{"जन्म समय" if hi else "Local Time"}:</b> {_d(inp["local"], hi)} ({escape(str(inp.get("zone") or inp.get("offset_source", "")))})</div>
    <div><b>{"नामाक्षर" if hi else "Naam Akshar"}:</b> {escape(naam_lbl)}</div>
    <div><b>{"स्थान निर्देशांक" if hi else "Coordinates"}:</b> {_d(inp["latitude"], hi)}° N, {_d(inp["longitude"], hi)}° E</div>
    <div><b>{"लग्न" if hi else "Lagna"}:</b> {escape(lagna_lbl)} {_d(lagna["degree"], hi)}</div>
    <div><b>{"अयनांश / भाव" if hi else "Ayanamsa / Bhava"}:</b> {escape(cfg["ayanamsa"])} ({_d(cfg["ayanamsa_value"], hi)}°) · {escape(cfg.get("bhava_system", "SRIPATI"))}</div>
    <div><b>{"जन्म दशा" if hi else "Birth Dasha"}:</b> {escape(birth_lord)} ({_d(data["dasha"]["balance_years"], hi)} {"वर्ष" if hi else "yr"})</div>
  </div>

  <div class="charts">
    <div class="chart-box">
      <h3>{"लग्न कुंडली (D1)" if hi else "D1 — Lagna Chart"}</h3>
      {d1_svg}
    </div>
    <div class="chart-box">
      <h3>{"नवमांश कुंडली (D9)" if hi else "D9 — Navamsa Chart"}</h3>
      {d9_svg}
    </div>
  </div>

  <h2>{"ग्रह स्थिति (निरयण)" if hi else "Planetary Positions (Sidereal)"}</h2>
  <table>
    <thead>
      <tr>
        <th>{"ग्रह" if hi else "Body"}</th>
        <th>{"राशि" if hi else "Sign"}</th>
        <th>{"अंश" if hi else "Degree"}</th>
        <th>{"नक्षत्र (चरण)" if hi else "Nakshatra (Pada)"}</th>
        <th>{"भाव / चलित" if hi else "House / Chalit"}</th>
        <th>{"स्थिति" if hi else "Dignity / Flags"}</th>
      </tr>
    </thead>
    <tbody>{"".join(p_rows)}</tbody>
  </table>

  <div class="two-col">
    <div class="card">
      <h3>{"पंचांग" if hi else "Panchang"}</h3>
      <div><b>{"वार" if hi else "Vara"}:</b> {escape(pan["vara"]["name"][lang])}</div>
      <div><b>{"तिथि" if hi else "Tithi"}:</b> {escape(pan["tithi"]["name"][lang])} ({escape(pan["tithi"]["paksha"])})</div>
      <div><b>{"नक्षत्र" if hi else "Nakshatra"}:</b> {escape(pan["nakshatra"]["name"][lang])}</div>
      <div><b>{"योग" if hi else "Yoga"}:</b> {escape(pan["yoga"]["name"][lang])}</div>
      <div><b>{"करण" if hi else "Karana"}:</b> {escape(pan["karana"]["name"][lang])}</div>
    </div>
    <div class="card">
      <h3>{"अवकहड़ा चक्र" if hi else "Avakhada Chakra"}</h3>
      <div><b>{"राशि / स्वामी" if hi else "Rashi / Lord"}:</b> {escape(av["rashi"][lang])} / {escape(av["rashi_lord"][lang])}</div>
      <div><b>{"वर्ण / वश्य" if hi else "Varna / Vashya"}:</b> {escape(av["varna"][lang])} / {escape(av["vashya"][lang])}</div>
      <div><b>{"योनि / गण" if hi else "Yoni / Gana"}:</b> {escape(av["yoni"][lang])} / {escape(av["gana"][lang])}</div>
      <div><b>{"नाड़ी / तत्त्व" if hi else "Nadi / Tatva"}:</b> {escape(av["nadi"][lang])} / {escape(av["tatva"][lang])}</div>
      <div><b>{"पाया / युञ्जा" if hi else "Paya / Yunja"}:</b> {escape(av["paya"][lang])} / {escape(av["yunja"][lang])}</div>
    </div>
  </div>

  <div class="page-break"></div>
  <div class="banner">
    <h1>{escape(title)}</h1>
    <p>{"विंशोत्तरी महादशा एवं पराशरी ज्ञान कोश" if hi else "Vimshottari Mahadasha & BPHS-Primary Readings"}</p>
  </div>

  <h2>{"विंशोत्तरी महादशा तालिका" if hi else "Vimshottari Mahadasha Timeline"}</h2>
  <table>
    <thead>
      <tr>
        <th>{"दशा स्वामी" if hi else "Mahadasha Lord"}</th>
        <th>{"प्रारंभ (UTC)" if hi else "Start (UTC)"}</th>
        <th>{"समाप्ति (UTC)" if hi else "End (UTC)"}</th>
      </tr>
    </thead>
    <tbody>{"".join(maha_rows)}</tbody>
  </table>

  <h2>{"ज्ञान कोश विश्लेषण (बृहत् पराशर होरा शास्त्र आधारित)" if hi else "Knowledge Bank Readings (BPHS-Primary)"}</h2>
  {"".join(kb_cards) if kb_cards else f"<p>{'कोई नियम सक्रिय नहीं' if hi else 'No matching rules.'}</p>"}
</body>
</html>"""


def render_kundali_pdf(
    data: dict[str, Any],
    charts: dict[str, Chart],
    statements: list[dict[str, Any]] | None = None,
    lang: Literal["en", "hi"] = "hi",
) -> bytes:
    """Render a full Hindi/English Kundali PDF with Noto Sans Devanagari via WeasyPrint."""
    import weasyprint  # type: ignore[import-not-found]

    html = _build_html(data, charts, statements, lang=lang)
    pdf_bytes: bytes = weasyprint.HTML(string=html).write_pdf()
    return pdf_bytes
