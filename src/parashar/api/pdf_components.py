"""Reusable editorial & SVG visualization components for ParasharChakshu PDF."""

from __future__ import annotations

from datetime import datetime
from html import escape
from typing import Any, Literal
from zoneinfo import ZoneInfo

from parashar.api.pdf_theme import PALETTE
from parashar.api.render import centroid
from parashar.astrocore.charts import Chart
from parashar.contracts.geometry import HOUSE_POLYGONS, VIEWBOX
from parashar.contracts.zodiac import LAGNA_ABBR, PLANETS, SIGNS

_DEV_TRANS = str.maketrans("0123456789", "०१२३४५६७८९")
_ROLE_HI = {"YOGAKARAKA": "योगकारक", "BENEFIC": "शुभ", "NEUTRAL": "सम", "MALEFIC": "अशुभ"}


def fmt_digits(val: Any, dev: bool) -> str:
    s = str(val)
    return s.translate(_DEV_TRANS) if dev else s


def planet_abbr(pid: str, lang: Literal["en", "hi"]) -> str:
    if pid == "AS":
        return LAGNA_ABBR[lang]
    return PLANETS[pid][3 if lang == "hi" else 2]


def planet_full(pid: str, lang: Literal["en", "hi"]) -> str:
    return PLANETS[pid][1 if lang == "hi" else 0]


def sign_name(sign_num: int, lang: Literal["en", "hi"]) -> str:
    return SIGNS[sign_num - 1][1 if lang == "hi" else 0]


def section_header(kicker: str, title: str) -> str:
    return (
        f'<div class="sec-head">'
        f'<span class="sec-kicker">{escape(kicker)}</span>'
        f'<h2 class="sec-title">{escape(title)}</h2>'
        f"</div>"
    )


def render_kundali_svg(
    chart: Chart,
    lang: Literal["en", "hi"],
    dev: bool,
    *,
    large: bool = False,
) -> str:
    """Render North Indian Kundali with collision-free rashi and Pango-shaped planet overlays."""
    navy = PALETTE["navy"]
    gold = PALETTE["gold"]
    lines: list[str] = [
        f'<svg viewBox="0 0 {VIEWBOX} {VIEWBOX}" xmlns="http://www.w3.org/2000/svg">',
        f'<rect x="2" y="2" width="{VIEWBOX - 4}" height="{VIEWBOX - 4}" fill="none" stroke="{gold}" stroke-width="2.5"/>',
    ]
    overlays: list[str] = []
    cells = {c.house: c for c in chart.cells}

    for house, poly in HOUSE_POLYGONS.items():
        pts = " ".join(f"{x},{y}" for x, y in poly)
        lines.append(f'<polygon points="{pts}" fill="none" stroke="{navy}" stroke-width="1.5"/>')
        cell = cells[house]
        vx, vy = min(poly, key=lambda p: (p[0] - 200) ** 2 + (p[1] - 200) ** 2)
        cx, cy = centroid(poly)
        is_triangle = len(poly) == 3

        # Place rashi number tightly near inner vertex; shift planets outward in triangles
        nx = vx + (cx - vx) * (0.20 if is_triangle else 0.24)
        ny = vy + (cy - vy) * (0.20 if is_triangle else 0.24)
        overlays.append(
            f'<span class="ch-rashi" style="left:{nx / VIEWBOX * 100:.2f}%;top:{ny / VIEWBOX * 100:.2f}%;">'
            f"{escape(fmt_digits(cell.rashi, dev))}</span>"
        )
        if cell.planets:
            labels = [planet_abbr(pid, lang) for pid in cell.planets]
            if len(labels) <= 2 and not is_triangle:
                txt = "<br/>".join(escape(lb) for lb in labels)
            elif len(labels) <= 3:
                txt = ", ".join(escape(lb) for lb in labels)
            else:
                pairs = [", ".join(labels[i : i + 2]) for i in range(0, len(labels), 2)]
                txt = "<br/>".join(escape(p) for p in pairs)
            px = cx + (cx - vx) * (0.14 if is_triangle else 0.0)
            py = cy + (cy - vy) * (0.18 if is_triangle else 0.0)
            overlays.append(
                f'<span class="ch-planets" style="left:{px / VIEWBOX * 100:.2f}%;top:{py / VIEWBOX * 100:.2f}%;">'
                f"{txt}</span>"
            )

    lines.append("</svg>")
    cls = "chart-stage large" if large else "chart-stage"
    return f'<div class="{cls}">{"".join(lines)}{"".join(overlays)}</div>'


def _hbar_svg(pct: float, color: str, width: int = 110, height: int = 8) -> str:
    clamped = max(0.0, min(100.0, pct))
    fill_w = round(width * clamped / 100.0, 1)
    bg = PALETTE["sand"]
    return (
        f'<svg width="{width}" height="{height}" viewBox="0 0 {width} {height}" style="vertical-align:middle;">'
        f'<rect x="0" y="0" width="{width}" height="{height}" rx="3" fill="{bg}"/>'
        f'<rect x="0" y="0" width="{fill_w}" height="{height}" rx="3" fill="{color}"/>'
        f"</svg>"
    )


def render_domain_dashboard(
    domains: list[dict[str, Any]],
    lang: Literal["en", "hi"],
    dev: bool,
) -> str:
    """Render separated P / C / A / T domain bars without treating scores as probabilities."""
    hi = lang == "hi"
    rows: list[str] = []
    for d in domains:
        p_val = round(float(d.get("natal_promise_score", 0.5)) * 100)
        c_val = round(float(d.get("delivery_capacity_score", 0.5)) * 100)
        a_val = round(float(d.get("affliction_load", 0.0)) * 100)
        t_val = round(float(d.get("activation_score", 0.5)) * 100)
        idx = int(d.get("score", 50))
        rows.append(
            f'<div class="card">'
            f'<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:5px;">'
            f'<strong style="color:{PALETTE["navy"]};font-size:10pt;">{escape(d["title"][lang])}</strong>'
            f'<span class="badge gold">{escape(d["outlook"][lang])} · {fmt_digits(idx, dev)}/{fmt_digits(100, dev)}</span>'
            f"</div>"
            f'<table style="margin-bottom:3px;font-size:8pt;">'
            f"<tr>"
            f'<td style="border:none;padding:2px 4px;width:24%;">{("मूल योग (P)" if hi else "Promise (P)")}: <strong>{fmt_digits(p_val, dev)}%</strong></td>'
            f'<td style="border:none;padding:2px 4px;width:26%;">{_hbar_svg(p_val, PALETTE["navy"], 95)}</td>'
            f'<td style="border:none;padding:2px 4px;width:24%;">{("क्षमता (C)" if hi else "Capacity (C)")}: <strong>{fmt_digits(c_val, dev)}%</strong></td>'
            f'<td style="border:none;padding:2px 4px;width:26%;">{_hbar_svg(c_val, PALETTE["teal"], 95)}</td>'
            f"</tr><tr>"
            f'<td style="border:none;padding:2px 4px;">{("पीड़ा भार (A)" if hi else "Affliction (A)")}: <strong>{fmt_digits(a_val, dev)}%</strong></td>'
            f'<td style="border:none;padding:2px 4px;">{_hbar_svg(a_val, PALETTE["terracotta"], 95)}</td>'
            f'<td style="border:none;padding:2px 4px;">{("सक्रियता (T)" if hi else "Activation (T)")}: <strong>{fmt_digits(t_val, dev)}%</strong></td>'
            f'<td style="border:none;padding:2px 4px;">{_hbar_svg(t_val, PALETTE["gold"], 95)}</td>'
            f"</tr></table>"
            f'<div style="font-size:8.2pt;color:{PALETTE["muted"]};">{escape(d["summary"][lang])}</div>'
            f"</div>"
        )
    return "".join(rows)


def render_planet_strength_bars(
    eff_scores: dict[str, float],
    func_nature: dict[str, dict[str, Any]],
    lang: Literal["en", "hi"],
    dev: bool,
) -> str:
    """Render visual horizontal comparison of effective planetary strengths."""
    hi = lang == "hi"
    rows: list[str] = []
    for pid in ("SU", "MO", "MA", "ME", "JU", "VE", "SA", "RA", "KE"):
        sc = float(eff_scores.get(pid, 55.0))
        role = func_nature.get(pid, {}).get("role", "NEUTRAL")
        role_lbl = _ROLE_HI.get(role, role) if hi else role.title()
        color = (
            PALETTE["teal"]
            if sc >= 65
            else (PALETTE["navy"] if sc >= 50 else PALETTE["terracotta"])
        )
        rows.append(
            f"<tr>"
            f"<td><strong>{escape(planet_full(pid, lang))}</strong></td>"
            f'<td><span class="badge">{escape(role_lbl)}</span></td>'
            f"<td>{_hbar_svg(sc, color, 145, 9)}</td>"
            f'<td style="text-align:right;font-weight:700;">{fmt_digits(round(sc, 1), dev)}</td>'
            f"</tr>"
        )
    return (
        f"<table><thead><tr>"
        f"<th>{'ग्रह' if hi else 'Planet'}</th>"
        f"<th>{'प्रकृति' if hi else 'Functional Nature'}</th>"
        f"<th>{'प्रभावी बल (०–१००)' if hi else 'Effective Strength (0–100)'}</th>"
        f"<th style='text-align:right;'>{'अंक' if hi else 'Score'}</th>"
        f"</tr></thead><tbody>{''.join(rows)}</tbody></table>"
    )


def render_sav_chart(
    sav: list[int],
    asc_sign: int,
    lang: Literal["en", "hi"],
    dev: bool,
) -> str:
    """Render 12-house Sarvashtakavarga SVG bar chart with 28-bindu reference line."""
    w, h = 460, 128
    pad_l, pad_b, chart_h = 24, 22, 86
    bar_w = 24
    gap = 11
    max_v = max(44, max(sav))
    ref_y = pad_b + chart_h - (28.0 / max_v) * chart_h
    ref_y_svg = 14 + chart_h - (28.0 / max_v) * chart_h

    bars: list[str] = [
        f'<svg viewBox="0 0 {w} {h}" width="100%" xmlns="http://www.w3.org/2000/svg">',
        (
            f'<line x1="{pad_l}" y1="{ref_y_svg:.1f}" x2="{w - 8}" y2="{ref_y_svg:.1f}" '
            f'stroke="{PALETTE["gold"]}" stroke-width="1.2" stroke-dasharray="4,3"/>'
        ),
        (
            f'<text x="4" y="{ref_y_svg + 3:.1f}" font-size="8" fill="{PALETTE["gold"]}" font-weight="bold">'
            f"{fmt_digits(28, dev)}</text>"
        ),
    ]
    _ = ref_y
    for idx in range(12):
        s_num = (asc_sign + idx - 1) % 12 + 1
        pts = int(sav[s_num - 1])
        bh = (pts / max_v) * chart_h
        x = pad_l + 8 + idx * (bar_w + gap)
        y = 14 + chart_h - bh
        fill = (
            PALETTE["teal"]
            if pts >= 30
            else (PALETTE["navy"] if pts >= 26 else PALETTE["terracotta"])
        )
        lbl = f"H{idx + 1}" if lang == "en" else fmt_digits(idx + 1, dev)
        bars.append(
            f'<rect x="{x}" y="{y:.1f}" width="{bar_w}" height="{bh:.1f}" rx="2" fill="{fill}"/>'
            f'<text x="{x + bar_w / 2:.1f}" y="{y - 3:.1f}" text-anchor="middle" font-size="8" '
            f'fill="{PALETTE["navy"]}" font-weight="bold">{fmt_digits(pts, dev)}</text>'
            f'<text x="{x + bar_w / 2:.1f}" y="{14 + chart_h + 13}" text-anchor="middle" font-size="8" '
            f'fill="{PALETTE["muted"]}">{escape(lbl)}</text>'
        )
    bars.append("</svg>")
    return "".join(bars)


def render_dasha_timeline(
    mahas: list[Any],
    now_utc: datetime,
    tz: ZoneInfo,
    lang: Literal["en", "hi"],
    dev: bool,
) -> str:
    """Render proportional 120-year horizontal Vimshottari Mahadasha timeline via HTML/Pango."""
    total_sec = sum(max(1.0, float(m.end - m.start)) for m in mahas)
    segs: list[str] = []
    for m in mahas:
        dur = max(1.0, float(m.end - m.start))
        pct = round((dur / total_sec) * 100.0, 2)
        start_dt = datetime.fromisoformat(m.start_utc)
        end_dt = datetime.fromisoformat(m.end_utc)
        is_cur = start_dt <= now_utc < end_dt
        is_past = end_dt <= now_utc
        fill = PALETTE["gold"] if is_cur else (PALETTE["muted"] if is_past else PALETTE["navy"])
        lbl = planet_abbr(m.lords[0], lang)
        yr = start_dt.astimezone(tz).strftime("%y")
        segs.append(
            f'<div style="width:{pct}%;padding-right:2px;box-sizing:border-box;">'
            f'<div style="background:{fill};color:#FFFFFF;font-size:8.2pt;font-weight:700;'
            f'text-align:center;padding:4px 0;border-radius:2px;line-height:1.2;">{escape(lbl)}</div>'
            f'<div style="font-size:7pt;color:{PALETTE["muted"]};margin-top:2px;">{escape(fmt_digits(yr, dev))}</div>'
            f"</div>"
        )
    return f'<div style="display:flex;width:100%;align-items:flex-start;">{"".join(segs)}</div>'


def render_confidence_strip(
    confidence: dict[str, Any] | None,
    lang: Literal["en", "hi"],
    dev: bool,
) -> str:
    """Render birth-time stability indicators for Lagna, Chalit, D9, D10, D60."""
    hi = lang == "hi"
    conf = confidence or {
        "lagna": 1.0,
        "bhava_chalit": 1.0,
        "d9": 1.0,
        "d10": 1.0,
        "d60": 1.0,
        "birth_time_interval_minutes": 0,
        "method": "EXACT",
    }
    labels = [
        ("lagna", "लग्न स्थिरता" if hi else "Lagna"),
        ("bhava_chalit", "भाव चलित" if hi else "Chalit"),
        ("d9", "नवांश (D9)" if hi else "D9"),
        ("d10", "दशमांश (D10)" if hi else "D10"),
        ("d60", "षष्ट्यांश (D60)" if hi else "D60"),
    ]
    cells = []
    for k, lbl in labels:
        pct = round(float(conf.get(k, 1.0)) * 100, 1)
        color = (
            PALETTE["teal"]
            if pct >= 98
            else (PALETTE["gold"] if pct >= 90 else PALETTE["terracotta"])
        )
        cells.append(
            f'<div class="hl-card" style="border-top-color:{color};">'
            f'<div class="hl-title">{escape(lbl)}</div>'
            f'<div class="hl-val">{fmt_digits(pct, dev)}%</div>'
            f"</div>"
        )
    return f'<div class="highlight-strip">{"".join(cells)}</div>'
