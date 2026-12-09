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
