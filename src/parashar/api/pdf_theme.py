"""Editorial design tokens and WeasyPrint CSS for ParasharChakshu PDF reports."""

from __future__ import annotations

PALETTE: dict[str, str] = {
    "navy": "#14233B",
    "indigo": "#283B59",
    "gold": "#B08B4F",
    "ivory": "#F8F5ED",
    "sand": "#EDE6D8",
    "teal": "#497C7A",
    "terracotta": "#A65F46",
    "charcoal": "#30343B",
    "muted": "#5E6470",
    "border": "#DDD4C3",
    "white": "#FFFFFF",
}


def build_css(
    *,
    header_left: str,
    header_right: str,
    footer_left: str,
    page_word: str,
) -> str:
    """Return print-grade A4 editorial CSS with embedded Noto Latin + Devanagari fonts."""
    c = PALETTE
    return f"""
  @font-face {{
    font-family: "NotoLatin";
    src: url("file:///usr/share/fonts/truetype/noto/NotoSans-Regular.ttf");
    font-weight: 400;
    font-style: normal;
  }}
  @font-face {{
    font-family: "NotoLatin";
    src: url("file:///usr/share/fonts/truetype/noto/NotoSans-Bold.ttf");
    font-weight: 700;
    font-style: normal;
  }}
  @font-face {{
    font-family: "NotoLatin";
    src: url("file:///usr/share/fonts/truetype/noto/NotoSans-Italic.ttf");
    font-weight: 400;
    font-style: italic;
  }}
  @font-face {{
    font-family: "NotoSerif";
    src: url("file:///usr/share/fonts/truetype/noto/NotoSerif-Regular.ttf");
    font-weight: 400;
  }}
  @font-face {{
    font-family: "NotoSerif";
    src: url("file:///usr/share/fonts/truetype/noto/NotoSerif-Bold.ttf");
    font-weight: 700;
  }}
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
  @font-face {{
    font-family: "NotoDevSerif";
    src: url("file:///usr/share/fonts/truetype/noto/NotoSerifDevanagari-Regular.ttf");
    font-weight: 400;
  }}
  @font-face {{
    font-family: "NotoDevSerif";
    src: url("file:///usr/share/fonts/truetype/noto/NotoSerifDevanagari-Bold.ttf");
    font-weight: 700;
  }}

  @page {{
    size: A4 portrait;
    margin: 16mm 13mm 15mm 13mm;
    @top-left {{
      content: "{header_left}";
      font-family: "NotoLatin", "NotoDev", sans-serif;
      font-size: 7.5pt;
      color: {c["muted"]};
      border-bottom: 0.6pt solid {c["border"]};
      padding-bottom: 2.2mm;
      margin-bottom: 2.5mm;
    }}
    @top-right {{
      content: "{header_right}";
      font-family: "NotoLatin", "NotoDev", sans-serif;
      font-size: 7.5pt;
      color: {c["muted"]};
      border-bottom: 0.6pt solid {c["border"]};
      padding-bottom: 2.2mm;
      margin-bottom: 2.5mm;
    }}
    @bottom-left {{
      content: "{footer_left}";
      font-family: "NotoLatin", "NotoDev", sans-serif;
      font-size: 7.2pt;
      color: {c["muted"]};
      border-top: 0.6pt solid {c["border"]};
      padding-top: 2.2mm;
    }}
    @bottom-right {{
      content: "{page_word}" counter(page) " / " counter(pages);
      font-family: "NotoLatin", "NotoDev", sans-serif;
      font-size: 7.2pt;
      color: {c["navy"]};
      font-weight: 700;
      border-top: 0.6pt solid {c["border"]};
      padding-top: 2.2mm;
    }}
  }}
  @page :first {{
    margin: 11mm 13mm 14mm 13mm;
    @top-left {{ content: none; border: none; }}
    @top-right {{ content: none; border: none; }}
  }}

  * {{ box-sizing: border-box; }}
  body {{
    font-family: "NotoLatin", "NotoDev", sans-serif;
    font-size: 9.6pt;
    line-height: 1.48;
    color: {c["charcoal"]};
    margin: 0;
  }}
  h1, h2, h3, .serif {{
    font-family: "NotoSerif", "NotoDevSerif", serif;
    color: {c["navy"]};
  }}
  .page-break {{ page-break-before: always; }}
  .avoid-break {{ break-inside: avoid; }}

  /* Cover page */
  .cover-banner {{
    background: {c["navy"]};
    color: {c["ivory"]};
    padding: 16px 20px 14px 20px;
    border-bottom: 3pt solid {c["gold"]};
    border-radius: 4px;
    margin-bottom: 14px;
  }}
  .cover-kicker {{
    font-size: 7.8pt;
    letter-spacing: 1.6px;
    text-transform: uppercase;
    color: {c["gold"]};
    font-weight: 700;
    margin-bottom: 4px;
  }}
  .cover-title {{
    font-family: "NotoSerif", "NotoDevSerif", serif;
    font-size: 21pt;
    font-weight: 700;
    color: {c["ivory"]};
    margin: 0;
    line-height: 1.2;
  }}
  .cover-sub {{
    font-size: 9.8pt;
    color: {c["sand"]};
    margin-top: 4px;
  }}
  .cover-grid {{
    display: flex;
    gap: 14px;
    align-items: stretch;
    margin-bottom: 14px;
  }}
  .cover-meta {{
    flex: 1.15;
    background: {c["ivory"]};
    border: 0.75pt solid {c["border"]};
    border-left: 3pt solid {c["gold"]};
    border-radius: 4px;
    padding: 12px 14px;
  }}
  .cover-chart-box {{
    flex: 0.85;
    background: {c["white"]};
    border: 0.75pt solid {c["border"]};
    border-radius: 4px;
    padding: 10px;
    text-align: center;
  }}
  .meta-row {{
    margin-bottom: 7px;
    padding-bottom: 5px;
    border-bottom: 0.5pt solid {c["sand"]};
  }}
  .meta-row:last-child {{ border-bottom: none; margin-bottom: 0; padding-bottom: 0; }}
  .meta-label {{
    font-size: 7.6pt;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    color: {c["muted"]};
    display: block;
  }}
  .meta-val {{
    font-size: 10pt;
    font-weight: 700;
    color: {c["navy"]};
  }}
  .highlight-strip {{
    display: flex;
    gap: 10px;
    margin: 10px 0 14px 0;
  }}
  .hl-card {{
    flex: 1;
    background: {c["ivory"]};
    border-top: 2pt solid {c["gold"]};
    border-radius: 3px;
    padding: 8px 10px;
  }}
  .hl-title {{
    font-size: 7.5pt;
    color: {c["muted"]};
    text-transform: uppercase;
    letter-spacing: 0.4px;
  }}
  .hl-val {{
    font-size: 9.8pt;
    font-weight: 700;
    color: {c["navy"]};
    margin-top: 2px;
  }}
  .method-strip {{
    background: {c["sand"]};
    color: {c["indigo"]};
    font-size: 8.2pt;
    padding: 7px 11px;
    border-radius: 3px;
    margin-top: 8px;
  }}

  /* Section headings */
  .sec-head {{
    border-bottom: 1.4pt solid {c["navy"]};
    padding-bottom: 4px;
    margin: 14px 0 9px 0;
    page-break-after: avoid;
  }}
  .sec-kicker {{
    font-size: 7.4pt;
    letter-spacing: 1px;
    text-transform: uppercase;
    color: {c["gold"]};
    font-weight: 700;
    display: block;
  }}
  .sec-title {{
    font-family: "NotoSerif", "NotoDevSerif", serif;
    font-size: 14.5pt;
    font-weight: 700;
    color: {c["navy"]};
    margin: 1px 0 0 0;
  }}
  h3.sub-head {{
    font-size: 11pt;
    color: {c["indigo"]};
    margin: 10px 0 5px 0;
    border-left: 2.5pt solid {c["gold"]};
    padding-left: 7px;
    page-break-after: avoid;
  }}

  /* Charts & Atlas */
  .atlas-row {{
    display: flex;
    gap: 12px;
    margin-bottom: 10px;
    break-inside: avoid;
  }}
  .atlas-card {{
    flex: 1;
    background: {c["ivory"]};
    border: 0.75pt solid {c["border"]};
    border-radius: 4px;
    padding: 8px;
    text-align: center;
  }}
  .atlas-title {{
    font-family: "NotoSerif", "NotoDevSerif", serif;
    font-size: 9.6pt;
    font-weight: 700;
    color: {c["navy"]};
    margin-bottom: 5px;
  }}
  .chart-stage {{
    position: relative;
    width: 100%;
    max-width: 190px;
    aspect-ratio: 1 / 1;
    margin: 0 auto;
    background: {c["white"]};
  }}
  .chart-stage.large {{ max-width: 225px; }}
  .chart-stage svg {{ width: 100%; height: 100%; display: block; }}
  .ch-rashi {{
    position: absolute;
    transform: translate(-50%, -50%);
    font-size: 6.6pt;
    font-weight: 700;
    color: {c["terracotta"]};
    line-height: 1;
    white-space: nowrap;
  }}
  .ch-planets {{
    position: absolute;
    transform: translate(-50%, -50%);
    font-size: 7.4pt;
    font-weight: 700;
    color: {c["navy"]};
    line-height: 1.15;
    text-align: center;
  }}
  .legend-strip {{
    font-size: 8pt;
    color: {c["muted"]};
    background: {c["ivory"]};
    border: 0.5pt solid {c["border"]};
    padding: 5px 9px;
    border-radius: 3px;
    margin-bottom: 10px;
  }}

  /* Tables */
  table {{
    width: 100%;
    border-collapse: collapse;
    margin-bottom: 9px;
    font-size: 8.5pt;
  }}
  th {{
    background: {c["navy"]};
    color: {c["ivory"]};
    text-align: left;
    padding: 5px 7px;
    font-weight: 700;
    font-size: 8pt;
  }}
  td {{
    padding: 4.5px 7px;
    border-bottom: 0.5pt solid {c["border"]};
    vertical-align: top;
  }}
  tr:nth-child(even) td {{ background: {c["ivory"]}; }}

  /* Editorial cards & grids */
  .two-col {{
    display: flex;
    gap: 12px;
    margin-bottom: 9px;
  }}
  .col {{ flex: 1; }}
  .card {{
    background: {c["ivory"]};
    border: 0.6pt solid {c["border"]};
    border-radius: 4px;
    padding: 9px 11px;
    margin-bottom: 8px;
    break-inside: avoid;
  }}
  .insight-card {{
    background: {c["white"]};
    border: 0.6pt solid {c["border"]};
    border-left: 3pt solid {c["indigo"]};
    border-radius: 3px;
    padding: 5.5px 9px;
    margin-bottom: 5px;
    break-inside: avoid;
  }}
  .insight-card.qual {{ border-left-color: {c["terracotta"]}; }}
  .insight-card.timing {{ border-left-color: {c["teal"]}; }}
  .insight-title {{
    font-weight: 700;
    color: {c["navy"]};
    font-size: 8.8pt;
    margin-bottom: 1.5px;
  }}
  .insight-body {{
    font-size: 8.5pt;
    line-height: 1.38;
    color: {c["charcoal"]};
    margin: 0 0 2px 0;
  }}
  .insight-why {{
    font-size: 7.5pt;
    color: {c["muted"]};
    margin: 0;
  }}
  .profile-grid {{
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
  }}
  .profile-card {{
    width: calc(50% - 4px);
    background: {c["ivory"]};
    border: 0.6pt solid {c["border"]};
    border-top: 1.8pt solid {c["indigo"]};
    border-radius: 3px;
    padding: 7px 9px;
    break-inside: avoid;
  }}
  .profile-label {{
    font-weight: 700;
    font-size: 8.8pt;
    color: {c["navy"]};
    margin-bottom: 2px;
  }}
  .profile-text {{
    font-size: 8.8pt;
    color: {c["charcoal"]};
    margin: 0;
  }}
  .badge {{
    display: inline-block;
    padding: 1px 6px;
    border-radius: 3px;
    font-size: 7.4pt;
    font-weight: 700;
    background: {c["sand"]};
    color: {c["navy"]};
  }}
  .badge.gold {{ background: {c["gold"]}; color: {c["white"]}; }}
  .badge.teal {{ background: {c["teal"]}; color: {c["white"]}; }}
  .badge.terra {{ background: {c["terracotta"]}; color: {c["white"]}; }}
  .disclaimer {{
    font-size: 7.8pt;
    color: {c["muted"]};
    background: {c["ivory"]};
    border-left: 2.5pt solid {c["gold"]};
    padding: 6px 9px;
    margin-top: 8px;
  }}
"""
