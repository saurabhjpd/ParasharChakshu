"""High-density research-dossier design tokens and CSS for ParasharChakshu PDF."""

from __future__ import annotations

PALETTE: dict[str, str] = {
    "navy": "#1B365D",
    "indigo": "#2C4A70",
    "gold": "#8C6D3F",
    "ivory": "#F9F8F5",
    "sand": "#ECEAE4",
    "teal": "#2F6B66",
    "terracotta": "#9B4D3A",
    "charcoal": "#1A1D23",
    "muted": "#525866",
    "border": "#D1D5DB",
    "white": "#FFFFFF",
}


def build_css(
    *,
    header_left: str,
    header_right: str,
    footer_left: str,
    page_word: str,
    hi: bool = False,
) -> str:
    """Return high-density A4 research-dossier CSS with embedded Noto Latin + Devanagari fonts."""
    c = PALETTE
    sans_stack = (
        '"NotoDev", "NotoLatin", sans-serif' if hi else '"NotoLatin", "NotoDev", sans-serif'
    )
    serif_stack = (
        '"NotoDevSerif", "NotoSerif", serif' if hi else '"NotoSerif", "NotoDevSerif", serif'
    )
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
    margin: 12mm 9mm 11mm 9mm;
    @top-left {{
      content: "{header_left}";
      font-family: {sans_stack};
      font-size: 7.2pt;
      color: {c["muted"]};
      border-bottom: 0.5pt solid {c["border"]};
      padding-bottom: 1.5mm;
      margin-bottom: 1.5mm;
    }}
    @top-right {{
      content: "{header_right}";
      font-family: {sans_stack};
      font-size: 7.2pt;
      color: {c["muted"]};
      border-bottom: 0.5pt solid {c["border"]};
      padding-bottom: 1.5mm;
      margin-bottom: 1.5mm;
    }}
    @bottom-left {{
      content: "{footer_left}";
      font-family: {sans_stack};
      font-size: 7pt;
      color: {c["muted"]};
      border-top: 0.5pt solid {c["border"]};
      padding-top: 1.5mm;
    }}
    @bottom-right {{
      content: "{page_word}" counter(page) " / " counter(pages);
      font-family: {sans_stack};
      font-size: 7pt;
      color: {c["navy"]};
      font-weight: 700;
      border-top: 0.5pt solid {c["border"]};
      padding-top: 1.5mm;
    }}
  }}
  @page :first {{
    margin: 9mm 9mm 11mm 9mm;
    @top-left {{ content: none; border: none; }}
    @top-right {{ content: none; border: none; }}
  }}

  * {{ box-sizing: border-box; }}
  body {{
    font-family: {sans_stack};
    font-size: 8.8pt;
    line-height: 1.42;
    color: {c["charcoal"]};
    margin: 0;
  }}
  h1, h2, h3 {{
    font-family: {serif_stack};
    color: {c["navy"]};
    margin: 0;
  }}
  .avoid-break {{ break-inside: avoid; }}

  /* Dossier title bar */
  .dossier-head {{
    border-bottom: 1.8pt solid {c["navy"]};
    padding-bottom: 5px;
    margin-bottom: 8px;
    display: flex;
    justify-content: space-between;
    align-items: flex-end;
  }}
  .dossier-title {{
    font-size: 15.5pt;
    font-weight: 700;
    color: {c["navy"]};
  }}
  .dossier-sub {{
    font-size: 8pt;
    color: {c["muted"]};
  }}

  /* Section headings */
  .sec-head {{
    border-bottom: 1.2pt solid {c["navy"]};
    padding-bottom: 2px;
    margin: 10px 0 5px 0;
    page-break-after: avoid;
    display: flex;
    justify-content: space-between;
    align-items: baseline;
  }}
  .sec-title {{
    font-size: 11.2pt;
    font-weight: 700;
    color: {c["navy"]};
  }}
  .sec-kicker {{
    font-size: 7pt;
    letter-spacing: 0.7px;
    text-transform: uppercase;
    color: {c["gold"]};
    font-weight: 700;
  }}
  h3.sub-head {{
    font-size: 9.2pt;
    color: {c["indigo"]};
    margin: 6px 0 3px 0;
    border-left: 2pt solid {c["gold"]};
    padding-left: 5px;
    page-break-after: avoid;
  }}

  /* Compact tables */
  table {{
    width: 100%;
    border-collapse: collapse;
    margin-bottom: 6px;
    font-size: 8pt;
  }}
  thead {{ display: table-header-group; }}
  tr {{ break-inside: avoid; }}
  th {{
    background: {c["navy"]};
    color: {c["white"]};
    text-align: left;
    padding: 3.5px 5px;
    font-weight: 700;
    font-size: 7.6pt;
    border: 0.4pt solid {c["navy"]};
  }}
  td {{
    padding: 3px 5px;
    border: 0.4pt solid {c["border"]};
    vertical-align: top;
  }}
  tr:nth-child(even) td {{ background: {c["ivory"]}; }}

  /* Two & three column grids */
  .two-col {{ display: flex; gap: 8px; margin-bottom: 6px; }}
  .three-col {{ display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 6px; }}
  .col {{ flex: 1; min-width: 0; }}
  .col-3 {{ width: calc(33.33% - 4px); min-width: 0; }}
  .box {{
    border: 0.5pt solid {c["border"]};
    padding: 5px 7px;
    margin-bottom: 6px;
    background: {c["white"]};
    break-inside: avoid;
  }}
  .kv-grid {{
    display: flex;
    flex-wrap: wrap;
    border: 0.6pt solid {c["border"]};
    background: {c["ivory"]};
    margin-bottom: 7px;
  }}
  .kv-cell {{
    width: 25%;
    padding: 4px 6px;
    border-right: 0.4pt solid {c["border"]};
    border-bottom: 0.4pt solid {c["border"]};
  }}
  .kv-lbl {{
    font-size: 6.8pt;
    color: {c["muted"]};
    text-transform: uppercase;
    display: block;
  }}
  .kv-val {{
    font-size: 8.3pt;
    font-weight: 700;
    color: {c["charcoal"]};
  }}

  /* Large 2-up Kundali Charts (11-12pt planet labels) */
  .charts-2up {{
    display: flex;
    gap: 10px;
    margin-bottom: 7px;
    break-inside: avoid;
  }}
  .chart-panel {{
    flex: 1;
    border: 0.6pt solid {c["border"]};
    padding: 6px;
    background: {c["white"]};
  }}
  .chart-title {{
    font-family: "NotoSerif", "NotoDevSerif", serif;
    font-size: 9.2pt;
    font-weight: 700;
    color: {c["navy"]};
    text-align: center;
    margin-bottom: 4px;
  }}
  .chart-stage {{
    position: relative;
    width: 100%;
    max-width: 185px;
    aspect-ratio: 1 / 1;
    margin: 0 auto;
    background: {c["white"]};
  }}
  .chart-stage.large {{ max-width: 255px; }}
  .chart-stage svg {{ width: 100%; height: 100%; display: block; }}
  .ch-rashi {{
    position: absolute;
    transform: translate(-50%, -50%);
    font-size: 7.5pt;
    font-weight: 700;
    color: {c["terracotta"]};
    line-height: 1;
    white-space: nowrap;
  }}
  .ch-planets {{
    position: absolute;
    transform: translate(-50%, -50%);
    font-size: 8.5pt;
    font-weight: 700;
    color: {c["navy"]};
    line-height: 1.15;
    text-align: center;
  }}
  .chart-stage.large .ch-rashi {{ font-size: 8.5pt; }}
  .chart-stage.large .ch-planets {{ font-size: 11pt; }}

  .legend-strip {{
    font-size: 7.6pt;
    color: {c["muted"]};
    background: {c["ivory"]};
    border: 0.4pt solid {c["border"]};
    padding: 3.5px 6px;
    margin-bottom: 6px;
  }}
  .badge {{
    display: inline-block;
    padding: 0.5px 4px;
    border-radius: 2px;
    font-size: 7pt;
    font-weight: 700;
    background: {c["sand"]};
    color: {c["navy"]};
  }}
  .badge.gold {{ background: {c["gold"]}; color: {c["white"]}; }}
  .note {{
    font-size: 7.4pt;
    color: {c["muted"]};
    border-left: 2pt solid {c["gold"]};
    padding-left: 6px;
    margin: 4px 0 6px 0;
  }}
"""
