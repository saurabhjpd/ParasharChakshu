"""Server-side SVG renderer for the North Indian chart (FR-701..FR-703, FR-705).

Reference renderer used for PDF export. Geometry comes only from contracts (CR-3).
"""

from __future__ import annotations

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
