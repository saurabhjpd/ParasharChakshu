"""Server-side SVG renderer for the North Indian chart (FR-701..FR-703, FR-705).

Reference renderer used for PDF export. Geometry comes only from contracts (CR-3).
"""

from __future__ import annotations

import math
import re
from collections.abc import Mapping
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


PlanetDetails = Mapping[str, Mapping[str, object]]

_FULL_NAME = {"en": 0, "hi": 1}
_RASHI_WORD = {"en": "sign", "hi": "राशि"}
_HOUSE_WORD = {"en": "House", "hi": "भाव"}
_EMPTY_WORD = {"en": "empty", "hi": "रिक्त"}
_RETRO_WORD = {"en": "retrograde", "hi": "वक्री"}
_COMBUST_WORD = {"en": "combust", "hi": "अस्त"}
_LAGNA_WORD = {"en": "Lagna", "hi": "लग्न"}
_DESC_HEAD = {
    "en": "North Indian diamond chart; house {one} at top centre, houses proceed counter-clockwise.",
    "hi": "उत्तर भारतीय कुंडली; भाव {one} ऊपर मध्य में, भाव वामावर्त क्रम में।",
}
_DEG_RE = re.compile(r"^\s*(\d+)\s*°\s*(\d+)")
MIN_FONT = 12.0  # smallest planet label size in viewBox units (about 10-16 CSS px on screen)
MAX_FONT = 15.0
_EDGE_PAD = 4.0


def short_degree(value: object, devanagari: bool = False) -> str:
    """'0°23\'20"' or 0.389 -> '0°23′' (degrees and minutes in sign, localized digits)."""
    if value is None or value == "":
        return ""
    m = _DEG_RE.match(str(value))
    if m:
        d, mi = int(m.group(1)), int(m.group(2))
    else:
        try:
            f = float(str(value)) % 30.0
        except ValueError:
            return ""
        d = int(f)
        mi = round((f - d) * 60)
        if mi == 60:
            d, mi = d + 1, 0
    return (
        f"{_digits(d, devanagari)}°{_digits(mi, devanagari).rjust(2, '०' if devanagari else '0')}′"
    )


def _planet_line(
    pid: str, lang: Lang, devanagari: bool, details: PlanetDetails | None, show_deg: bool
) -> tuple[str, str]:
    """Return (label, suffix) where suffix holds degree and (R)/(C) markers."""
    info = (details or {}).get(pid, {})
    bits: list[str] = []
    if show_deg and pid != "AS":
        deg = short_degree(info.get("degree"), devanagari)
        if deg:
            bits.append(deg)
    if info.get("retrograde"):
        bits.append("(R)")
    if info.get("combust"):
        bits.append("(C)")
    return _label(pid, lang), " ".join(bits)


def _text_width(text: str, size: float) -> float:
    """Conservative width estimate for the bold UI fonts used in the chart."""
    w = 0.0
    for ch in text:
        if ch == " ":
            w += 0.30
        elif ch in "()°′″.:":
            w += 0.36
        elif "\u0900" <= ch <= "\u097f":
            w += 0.62
        else:
            w += 0.60
    return w * size


def _span_at(poly: tuple[Point, ...], y: float) -> tuple[float, float] | None:
    """Horizontal extent of a convex polygon at height y."""
    xs: list[float] = []
    n = len(poly)
    for i in range(n):
        (x0, y0), (x1, y1) = poly[i], poly[(i + 1) % n]
        if y0 == y1:
            if abs(y - y0) < 1e-9:
                xs.extend((x0, x1))
            continue
        if min(y0, y1) - 1e-9 <= y <= max(y0, y1) + 1e-9:
            xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
    if not xs:
        return None
    return min(xs), max(xs)


def _line_slot(
    poly: tuple[Point, ...], y: float, size: float, number_box: tuple[float, float, float, float]
) -> tuple[float, float] | None:
    """Usable [left, right] for a text line centred at y, clear of edges and the rashi number."""
    top = _span_at(poly, y - size * 0.6)
    bot = _span_at(poly, y + size * 0.6)
    if top is None or bot is None:
        return None
    lo, hi = max(top[0], bot[0]) + _EDGE_PAD, min(top[1], bot[1]) - _EDGE_PAD
    if hi <= lo:
        return None
    nx0, ny0, nx1, ny1 = number_box
    if y + size * 0.6 > ny0 and y - size * 0.6 < ny1 and nx1 > lo and nx0 < hi:
        left, right = (lo, nx0), (nx1, hi)
        lo, hi = left if (left[1] - left[0]) >= (right[1] - right[0]) else right
        if hi <= lo:
            return None
    return lo, hi


SUFFIX_SCALE = 0.85  # degree and (R)/(C) markers are drawn slightly smaller than the label


def _line_width(item: tuple[str, str], size: float) -> float:
    label, suffix = item
    w = _text_width(label, size)
    return w + (_text_width(" " + suffix, size * SUFFIX_SCALE) if suffix else 0.0)


def _try_layout(
    poly: tuple[Point, ...], texts: list[tuple[str, str]], min_font: float
) -> tuple[float, list[tuple[float, float]]] | None:
    """Largest font (one column first, then two) at which every text fits its cell."""
    n = len(texts)
    cx, cy = centroid(poly)
    nx, ny = number_anchor(poly)
    nb = (nx - 11.0, ny - 9.0, nx + 11.0, ny + 9.0)
    size = MAX_FONT
    while size >= min_font - 1e-9:
        lh = size * 1.22
        for cols in (1, 2):
            rows = math.ceil(n / cols)
            for shift in (0.0, -0.5, 0.5, -1.0, 1.0, -1.5, 1.5, -2.0, 2.0):
                y0 = cy + shift * lh - (rows - 1) * lh / 2
                placed: list[tuple[float, float]] = []
                ok = True
                for r in range(rows):
                    y = y0 + r * lh
                    slot = _line_slot(poly, y, size, nb)
                    if slot is None:
                        ok = False
                        break
                    row_items = texts[r * cols : (r + 1) * cols]
                    cell_w = (slot[1] - slot[0]) / cols
                    gap = 4 if cols > 1 else 0
                    if any(_line_width(t, size) > cell_w - gap for t in row_items):
                        ok = False
                        break
                    if cols == 1:
                        # stay near the centroid when there is room
                        half = _line_width(row_items[0], size) / 2
                        placed.append((min(max(cx, slot[0] + half), slot[1] - half), y))
                    else:
                        for c in range(len(row_items)):
                            placed.append((slot[0] + cell_w * (c + 0.5), y))
                if ok:
                    return size, placed
        size -= 0.5
    return None


def layout_cell(
    poly: tuple[Point, ...], texts: list[tuple[str, str]], min_font: float = MIN_FONT
) -> tuple[float, list[tuple[float, float]]] | None:
    """Choose a font size and (x, y) centre per text so labels stay inside the cell.

    Returns None when the texts cannot fit at ``min_font``; callers then shorten them.
    """
    if not texts:
        return MAX_FONT, []
    return _try_layout(poly, texts, min_font)


def _fallback_layout(poly: tuple[Point, ...], n: int) -> tuple[float, list[tuple[float, float]]]:
    """Last resort: two columns at a small but readable size around the centroid."""
    size = 11.0
    lh = size * 1.22
    cx, cy = centroid(poly)
    rows = math.ceil(n / 2)
    y0 = cy - (rows - 1) * lh / 2
    return size, [
        (cx + ((i % 2) - 0.5) * 44.0 if n > 1 else cx, y0 + (i // 2) * lh) for i in range(n)
    ]


def _desc_text(
    chart: Chart, lang: Lang, devanagari: bool, details: PlanetDetails | None, show_deg: bool
) -> str:
    parts = [_DESC_HEAD[lang].format(one=_digits(1, devanagari))]
    for cell in sorted(chart.cells, key=lambda c: c.house):
        names: list[str] = []
        for pid in cell.planets:
            if pid == "AS":
                names.append(_LAGNA_WORD[lang])
                continue
            info = (details or {}).get(pid, {})
            nm = PLANETS[pid][_FULL_NAME[lang]]
            extra: list[str] = []
            if show_deg:
                deg = short_degree(info.get("degree"), devanagari)
                if deg:
                    extra.append(deg)
            if info.get("retrograde"):
                extra.append(_RETRO_WORD[lang])
            if info.get("combust"):
                extra.append(_COMBUST_WORD[lang])
            names.append(nm + (f" {' '.join(extra)}" if extra else ""))
        occupants = ", ".join(names) if names else _EMPTY_WORD[lang]
        parts.append(
            f"{_HOUSE_WORD[lang]} {_digits(cell.house, devanagari)} "
            f"({_RASHI_WORD[lang]} {_digits(cell.rashi, devanagari)}): {occupants}."
        )
    return " ".join(parts)


def render_svg(
    chart: Chart,
    lang: Lang = "hi",
    devanagari_digits: bool = True,
    details: PlanetDetails | None = None,
    show_degrees: bool | None = None,
) -> str:
    """Return an SVG string. Colour is never the only carrier of meaning (FR-703).

    ``details`` maps planet id to a row with ``retrograde``, ``combust`` and ``degree``
    (as produced by ``compute_kundali``). When given, each planet shows (R)/(C) markers
    and, for sign-based charts (D1, Chandra, Chalit), its short degree in sign.
    """
    if show_degrees is None:
        show_degrees = chart.kind in ("D1", "CHANDRA", "CHALIT")
    title = f"{chart.kind} chart" if lang == "en" else f"{chart.kind} कुंडली"
    desc = _desc_text(chart, lang, devanagari_digits, details, show_degrees)
    parts = [
        (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {VIEWBOX} {VIEWBOX}" '
            f'font-family="Noto Sans Devanagari, Nirmala UI, Mangal, sans-serif" '
            f'role="img" lang="{lang}" aria-labelledby="t d">'
        ),
        f'<title id="t">{escape(title)}</title>',
        f'<desc id="d">{escape(desc)}</desc>',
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
        lines = [
            _planet_line(pid, lang, devanagari_digits, details, show_degrees)
            for pid in cell.planets
        ]
        laid = layout_cell(poly, lines)
        if laid is None:
            # Crowded cell: drop the degree (kept in <desc> and the table), keep (R)/(C).
            lines = [
                (lbl, " ".join(t for t in suffix.split() if t in ("(R)", "(C)")))
                for lbl, suffix in lines
            ]
            laid = layout_cell(poly, lines)
        size, spots = laid if laid is not None else _fallback_layout(poly, len(lines))
        for pid, (lbl, suffix), (x, y) in zip(cell.planets, lines, spots, strict=True):
            tail = (
                f' <tspan class="pmark" font-weight="500" font-size="{size * SUFFIX_SCALE:.1f}">'
                f"{escape(suffix)}</tspan>"
                if suffix
                else ""
            )
            parts.append(
                f'<text data-planet="{pid}" x="{x:.2f}" y="{y:.2f}" font-size="{size:.1f}" '
                f'font-weight="600" text-anchor="middle" dominant-baseline="central">'
                f"{escape(lbl)}{tail}</text>"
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
        (
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 360 360" '
            'width="260" height="260" role="img" aria-label="Sudarshan Chakra">'
        ),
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
        (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" '
            f'width="360" height="360" role="img" lang="{lang}" aria-label="South Indian Kundali">'
        ),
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
        (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {s} {s}" '
            f'width="360" height="360" role="img" lang="{lang}" aria-label="East Indian Kundali">'
        ),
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
