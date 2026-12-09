"""Server-side SVG renderer for the North Indian chart (FR-701..FR-703, FR-705).

Reference renderer used for PDF export. Geometry comes only from contracts (CR-3).
"""

from __future__ import annotations

import math
from typing import Literal
from xml.sax.saxutils import escape

from parashar.astrocore.charts import Chart
from parashar.contracts.geometry import CENTER, HOUSE_POLYGONS, VIEWBOX, Point
from parashar.contracts.zodiac import LAGNA_ABBR, PLANETS

Lang = Literal["en", "hi"]
NUMBER_OFFSET = 0.22  # 22 percent toward the cell centroid so numbers clear vertices/lines


def centroid(poly: tuple[Point, ...]) -> tuple[float, float]:
    """Area centroid of a simple polygon."""
    area2 = 0.0
    cx = cy = 0.0
    n = len(poly)
    for i in range(n):
        x0, y0 = poly[i]
        x1, y1 = poly[(i + 1) % n]
        cross = x0 * y1 - x1 * y0
        area2 += cross
        cx += (x0 + x1) * cross
        cy += (y0 + y1) * cross
    return cx / (3 * area2), cy / (3 * area2)


def number_anchor(poly: tuple[Point, ...]) -> tuple[float, float]:
    """CR-4: vertex nearest the chart centre, offset toward the centroid."""
    vx, vy = min(poly, key=lambda p: (p[0] - CENTER[0]) ** 2 + (p[1] - CENTER[1]) ** 2)
    cx, cy = centroid(poly)
    return vx + (cx - vx) * NUMBER_OFFSET, vy + (cy - vy) * NUMBER_OFFSET


def _label(pid: str, lang: Lang) -> str:
    if pid == "AS":
        return LAGNA_ABBR[lang]
    _, _, en, hi = PLANETS[pid]
    return en if lang == "en" else hi


def _digits(n: int, devanagari: bool) -> str:
    s = str(n)
    return s.translate(str.maketrans("0123456789", "०१२३४५६७८९")) if devanagari else s


def render_svg(chart: Chart, lang: Lang = "hi", devanagari_digits: bool = True) -> str:
    """Return an SVG string. Colour is never the only carrier of meaning (FR-703)."""
    title = f"{chart.kind} chart"
    parts = [
        (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {VIEWBOX} {VIEWBOX}" '
            f'font-family="Noto Sans Devanagari, Nirmala UI, Mangal, sans-serif" '
            f'role="img" lang="{lang}" aria-labelledby="t d">'
        ),
        f'<title id="t">{escape(title)}</title>',
        (
            '<desc id="d">North Indian diamond chart; house 1 at top centre, '
            "houses proceed counter-clockwise.</desc>"
        ),
    ]
    cells = {c.house: c for c in chart.cells}
    for house, poly in HOUSE_POLYGONS.items():
        pts = " ".join(f"{x},{y}" for x, y in poly)
        parts.append(
            f'<polygon data-house="{house}" points="{pts}" fill="none" '
            'stroke="currentColor" stroke-width="2"/>'
        )
        cell = cells[house]
        nx, ny = number_anchor(poly)
        parts.append(
            f'<text data-rashi="{house}" x="{nx:.2f}" y="{ny:.2f}" font-size="13" '
            f'font-weight="700" text-anchor="middle" dominant-baseline="central">'
            f"{_digits(cell.rashi, devanagari_digits)}</text>"
        )
        cx, cy = centroid(poly)
        for i, pid in enumerate(cell.planets):
            y = cy + (i - (len(cell.planets) - 1) / 2) * 18
            parts.append(
                f'<text data-planet="{pid}" x="{cx:.2f}" y="{y:.2f}" font-size="16" '
                f'font-weight="600" text-anchor="middle" dominant-baseline="central">{escape(_label(pid, lang))}</text>'
            )
    parts.append("</svg>")
    return "\n".join(parts)


def render_sudarshan_chakra_svg(
    planets: list[dict[str, object]],
    lagna_sign: int,
    moon_sign: int,
    sun_sign: int,
    lang: Literal["en", "hi"] = "hi",
    devanagari_digits: bool = False,
) -> str:
    """Render concentric 3-ring Sudarshan Chakra (Inner=Lagna, Middle=Chandra, Outer=Surya)."""
    cx, cy = 180.0, 180.0
    radii = (165.0, 125.0, 85.0, 40.0)
    parts: list[str] = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 360 360" '
        'width="260" height="260" role="img" aria-label="Sudarshan Chakra">',
    ]
    for r in radii:
        parts.append(
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="currentColor" stroke-width="1.4"/>'
        )
    # 12 radial dividers starting at top (-90 deg) counter-clockwise
    for h in range(12):
        ang = math.radians(-90.0 - 15.0 - h * 30.0)
        x1 = cx + radii[-1] * math.cos(ang)
        y1 = cy + radii[-1] * math.sin(ang)
        x2 = cx + radii[0] * math.cos(ang)
        y2 = cy + radii[0] * math.sin(ang)
        parts.append(
            f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
            'stroke="currentColor" stroke-width="1"/>'
        )

    by_sign: dict[int, list[str]] = {s: [] for s in range(1, 13)}
    for p in planets:
        by_sign[int(str(p["sign"]))].append(str(p["id"]))

    ring_refs = (
        (lagna_sign, 62.5, "L"),
        (moon_sign, 105.0, "M"),
        (sun_sign, 145.0, "S"),
    )
    for ref_sign, r_mid, _tag in ring_refs:
        for h in range(12):
            s = ((ref_sign - 1 + h) % 12) + 1
            ang = math.radians(-90.0 - h * 30.0)
            tx = cx + r_mid * math.cos(ang)
            ty = cy + r_mid * math.sin(ang)
            pl_str = " ".join(_label(pid, lang) for pid in by_sign[s])
            txt = f"{_digits(s, devanagari_digits)}" + (f" {pl_str}" if pl_str else "")
            parts.append(
                f'<text x="{tx:.1f}" y="{ty:.1f}" font-size="8.5" font-weight="600" '
                f'text-anchor="middle" dominant-baseline="central">{escape(txt)}</text>'
            )
    center_lbl = "सुदर्शन" if lang == "hi" else "Sudarshan"
    parts.append(
        f'<text x="{cx}" y="{cy}" font-size="10" font-weight="700" '
        f'text-anchor="middle" dominant-baseline="central">{center_lbl}</text>'
    )
    parts.append("</svg>")
    return "\n".join(parts)


_SOUTH_SIGN_POS: dict[int, tuple[int, int]] = {
    12: (0, 0),
    1: (1, 0),
    2: (2, 0),
    3: (3, 0),
    4: (3, 1),
    5: (3, 2),
    6: (3, 3),
    7: (2, 3),
    8: (1, 3),
    9: (0, 3),
    10: (0, 2),
    11: (0, 1),
}


def render_south_indian_svg(
    chart: Chart,
    lang: Literal["en", "hi"] = "hi",
    devanagari_digits: bool = False,
) -> str:
    """Render fixed-sign South Indian square Kundali chart."""
    size = 360
    cell_sz = size / 4.0
    by_sign: dict[int, list[str]] = {c.rashi: list(c.planets) for c in chart.cells}
    asc_sign = next(c.rashi for c in chart.cells if c.house == 1)

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" '
        f'width="360" height="360" role="img" lang="{lang}" aria-label="South Indian Kundali">',
        f'<rect x="1" y="1" width="{size - 2}" height="{size - 2}" fill="none" stroke="currentColor" stroke-width="2"/>',
        f'<rect x="{cell_sz}" y="{cell_sz}" width="{cell_sz * 2}" height="{cell_sz * 2}" fill="none" stroke="currentColor" stroke-width="1.5"/>',
    ]
    for sign, (col, row) in _SOUTH_SIGN_POS.items():
        x = col * cell_sz
        y = row * cell_sz
        parts.append(
            f'<rect data-rashi="{sign}" x="{x:.1f}" y="{y:.1f}" width="{cell_sz:.1f}" height="{cell_sz:.1f}" '
            'fill="none" stroke="currentColor" stroke-width="1.2"/>'
        )
        lbl = f"{_digits(sign, devanagari_digits)}" + (
            (" · लग्न" if lang == "hi" else " · Asc") if sign == asc_sign else ""
        )
        parts.append(
            f'<text x="{x + 6:.1f}" y="{y + 13:.1f}" font-size="10" font-weight="700">{escape(lbl)}</text>'
        )
        pl = by_sign.get(sign, [])
        for idx, pid in enumerate(pl[:4]):
            py = y + 32 + idx * 14
            parts.append(
                f'<text data-planet="{pid}" x="{x + cell_sz / 2:.1f}" y="{py:.1f}" font-size="12" '
                f'font-weight="600" text-anchor="middle">{escape(_label(pid, lang))}</text>'
            )
    title_lbl = f"{chart.kind} (दक्षिण)" if lang == "hi" else f"{chart.kind} (South)"
    parts.append(
        f'<text x="{size / 2}" y="{size / 2}" font-size="14" font-weight="700" '
        f'text-anchor="middle" dominant-baseline="central">{escape(title_lbl)}</text>'
    )
    parts.append("</svg>")
    return "\n".join(parts)


_EAST_SIGN_ANCHORS: dict[int, tuple[float, float]] = {
    1: (180.0, 55.0),
    2: (85.0, 32.0),
    3: (35.0, 82.0),
    4: (55.0, 180.0),
    5: (35.0, 278.0),
    6: (85.0, 328.0),
    7: (180.0, 305.0),
    8: (275.0, 328.0),
    9: (325.0, 278.0),
    10: (305.0, 180.0),
    11: (325.0, 82.0),
    12: (275.0, 32.0),
}


def render_east_indian_svg(
    chart: Chart,
    lang: Literal["en", "hi"] = "hi",
    devanagari_digits: bool = False,
) -> str:
    """Render fixed-sign East Indian (Bengali/Odia/Assamese) Kundali chart."""
    s = 360.0
    t = 120.0
    by_sign: dict[int, list[str]] = {c.rashi: list(c.planets) for c in chart.cells}
    asc_sign = next(c.rashi for c in chart.cells if c.house == 1)

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {s} {s}" '
        f'width="360" height="360" role="img" lang="{lang}" aria-label="East Indian Kundali">',
        f'<rect x="1" y="1" width="{s - 2}" height="{s - 2}" fill="none" stroke="currentColor" stroke-width="2"/>',
        f'<line x1="{t}" y1="0" x2="{t}" y2="{s}" stroke="currentColor" stroke-width="1.3"/>',
        f'<line x1="{2 * t}" y1="0" x2="{2 * t}" y2="{s}" stroke="currentColor" stroke-width="1.3"/>',
        f'<line x1="0" y1="{t}" x2="{s}" y2="{t}" stroke="currentColor" stroke-width="1.3"/>',
        f'<line x1="0" y1="{2 * t}" x2="{s}" y2="{2 * t}" stroke="currentColor" stroke-width="1.3"/>',
        f'<line x1="0" y1="0" x2="{t}" y2="{t}" stroke="currentColor" stroke-width="1.1"/>',
        f'<line x1="{s}" y1="0" x2="{2 * t}" y2="{t}" stroke="currentColor" stroke-width="1.1"/>',
        f'<line x1="0" y1="{s}" x2="{t}" y2="{2 * t}" stroke="currentColor" stroke-width="1.1"/>',
        f'<line x1="{s}" y1="{s}" x2="{2 * t}" y2="{2 * t}" stroke="currentColor" stroke-width="1.1"/>',
    ]
    for sign, (ax, ay) in _EAST_SIGN_ANCHORS.items():
        pl = by_sign.get(sign, [])
        tag = ("लग्न" if lang == "hi" else "Asc") if sign == asc_sign else ""
        pl_str = " ".join(_label(p, lang) for p in pl)
        hdr = f"{_digits(sign, devanagari_digits)}" + (f" {tag}" if tag else "")
        parts.append(
            f'<text data-rashi="{sign}" x="{ax:.1f}" y="{ay - 8:.1f}" font-size="10" font-weight="700" '
            f'text-anchor="middle">{escape(hdr)}</text>'
        )
        if pl_str:
            parts.append(
                f'<text x="{ax:.1f}" y="{ay + 8:.1f}" font-size="11" font-weight="600" '
                f'text-anchor="middle">{escape(pl_str)}</text>'
            )
    title_lbl = f"{chart.kind} (पूर्व)" if lang == "hi" else f"{chart.kind} (East)"
    parts.append(
        f'<text x="{s / 2}" y="{s / 2}" font-size="14" font-weight="700" '
        f'text-anchor="middle" dominant-baseline="central">{escape(title_lbl)}</text>'
    )
    parts.append("</svg>")
    return "\n".join(parts)
