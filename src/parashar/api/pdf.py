"""Polished pure-Python PDF 1.4 Kundali report with vector North Indian charts (FR-707, FR-708)."""

from __future__ import annotations

from typing import Any

from parashar.api.render import centroid, number_anchor
from parashar.contracts.geometry import HOUSE_POLYGONS, VIEWBOX


def _pdf_escape(text: str) -> str:
    ascii_text = text.encode("ascii", "replace").decode("ascii")
    return ascii_text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def _text(
    x: float,
    y: float,
    text: str,
    font: str = "F1",
    size: float = 9.0,
    rgb: tuple[float, float, float] = (0.06, 0.09, 0.16),
) -> str:
    r, g, b = rgb
    return f"BT /{font} {size:.1f} Tf {r:.3f} {g:.3f} {b:.3f} rg 1 0 0 1 {x:.2f} {y:.2f} Tm ({_pdf_escape(text)}) Tj ET"


def _text_center(
    x: float,
    y: float,
    text: str,
    font: str = "F1",
    size: float = 8.0,
    rgb: tuple[float, float, float] = (0.06, 0.09, 0.16),
) -> str:
    # Approximate Helvetica average glyph width ~0.52 * size
    approx_w = len(text) * size * 0.52
    return _text(x - approx_w / 2.0, y - size * 0.35, text, font=font, size=size, rgb=rgb)


def _rect(
    x: float,
    y: float,
    w: float,
    h: float,
    fill: tuple[float, float, float] | None = None,
    stroke: tuple[float, float, float] | None = None,
    lw: float = 0.8,
) -> str:
    cmds: list[str] = []
    if fill is not None:
        cmds.append(f"{fill[0]:.3f} {fill[1]:.3f} {fill[2]:.3f} rg")
    if stroke is not None:
        cmds.append(f"{lw:.2f} w {stroke[0]:.3f} {stroke[1]:.3f} {stroke[2]:.3f} RG")
    cmds.append(f"{x:.2f} {y:.2f} {w:.2f} {h:.2f} re")
    if fill is not None and stroke is not None:
        cmds.append("B")
    elif fill is not None:
        cmds.append("f")
    else:
        cmds.append("S")
    return " ".join(cmds)


def _draw_chart(
    cmds: list[str],
    cells: list[dict[str, Any]],
    ox: float,
    oy: float,
    size: float,
    title: str,
) -> None:
    """Draw a North Indian diamond chart at bottom-left (ox, oy) with given size."""
    cmds.append(_text(ox, oy + size + 6, title, font="F2", size=9.5, rgb=(0.06, 0.09, 0.16)))
    cmds.append(_rect(ox, oy, size, size, fill=(1.0, 1.0, 1.0), stroke=(0.20, 0.25, 0.33), lw=1.0))
    scale = size / VIEWBOX
    by_house = {c["house"]: c for c in cells}

    cmds.append("0.65 w 0.200 0.250 0.330 RG")
    for house, poly in HOUSE_POLYGONS.items():
        pts = [(ox + px * scale, oy + size - py * scale) for px, py in poly]
        path = [f"{pts[0][0]:.2f} {pts[0][1]:.2f} m"]
        for px, py in pts[1:]:
            path.append(f"{px:.2f} {py:.2f} l")
        path.append("h S")
        cmds.append(" ".join(path))

        cell = by_house[house]
        nx, ny = number_anchor(poly)
        cmds.append(
            _text_center(
                ox + nx * scale,
                oy + size - ny * scale,
                str(cell["rashi"]),
                font="F2",
                size=7.0,
                rgb=(0.39, 0.45, 0.55),
            )
        )
        cx, cy = centroid(poly)
        planets = cell["planets"]
        for i, pid in enumerate(planets):
            py_svg = cy + (i - (len(planets) - 1) / 2.0) * 16.0
            cmds.append(
                _text_center(
                    ox + cx * scale,
                    oy + size - py_svg * scale,
                    str(pid),
                    font="F2",
                    size=7.5,
                    rgb=(0.06, 0.09, 0.16),
                )
            )


def _build_pdf(pages_streams: list[str]) -> bytes:
    objects: list[bytes] = []

    def add_obj(body: bytes) -> int:
        objects.append(body)
        return len(objects)

    font_id = add_obj(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")
    bold_id = add_obj(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>")

    page_ids: list[int] = []
    pages_placeholder_id = add_obj(b"")

    for stream_str in pages_streams:
        stream_bytes = stream_str.encode("latin-1")
        content_id = add_obj(
            f"<< /Length {len(stream_bytes)} >>\nstream\n".encode("latin-1")
            + stream_bytes
            + b"\nendstream"
        )
        page_id = add_obj(
            (
                f"<< /Type /Page /Parent {pages_placeholder_id} 0 R "
                f"/MediaBox [0 0 612 792] "
                f"/Resources << /Font << /F1 {font_id} 0 R /F2 {bold_id} 0 R >> >> "
                f"/Contents {content_id} 0 R >>"
            ).encode("latin-1")
        )
        page_ids.append(page_id)

    kids = " ".join(f"{pid} 0 R" for pid in page_ids)
    objects[pages_placeholder_id - 1] = (
        f"<< /Type /Pages /Kids [{kids}] /Count {len(page_ids)} >>".encode("latin-1")
    )
    catalog_id = add_obj(
        f"<< /Type /Catalog /Pages {pages_placeholder_id} 0 R >>".encode("latin-1")
    )

    out = bytearray(b"%PDF-1.4\n")
    offsets: list[int] = [0]
    for idx, obj in enumerate(objects, start=1):
        offsets.append(len(out))
        out.extend(f"{idx} 0 obj\n".encode("latin-1"))
        out.extend(obj)
        out.extend(b"\nendobj\n")

    xref_pos = len(out)
    out.extend(f"xref\n0 {len(objects) + 1}\n".encode("latin-1"))
    out.extend(b"0000000000 65535 f \n")
    for off in offsets[1:]:
        out.extend(f"{off:010d} 00000 n \n".encode("latin-1"))
    out.extend(
        (
            f"trailer\n<< /Size {len(objects) + 1} /Root {catalog_id} 0 R >>\n"
            f"startxref\n{xref_pos}\n%%EOF\n"
        ).encode("latin-1")
    )
    return bytes(out)


def _header(cmds: list[str], subtitle: str, page_num: int) -> None:
    cmds.append(_rect(0, 738, 612, 54, fill=(0.06, 0.09, 0.16)))
    cmds.append(_rect(0, 735, 612, 3, fill=(0.96, 0.62, 0.04)))
    cmds.append(_text(40, 762, "PARASHAR CHAKSHU", font="F2", size=14.0, rgb=(0.96, 0.62, 0.04)))
    cmds.append(_text(40, 747, subtitle, font="F1", size=9.0, rgb=(0.80, 0.84, 0.90)))
    cmds.append(_text(535, 756, f"Page {page_num}", font="F1", size=8.5, rgb=(0.80, 0.84, 0.90)))


def render_kundali_pdf(
    data: dict[str, Any], statements: list[dict[str, Any]] | None = None
) -> bytes:
    """Render a styled multi-page Kundali PDF report with D1/D9 vector charts."""
    m = data["manifest"]
    inp = m["input"]
    cfg = m["config"]
    lagna = data["lagna"]
    av = data["avakhada"]
    pan = data["panchang"]

    # --- Page 1: Metadata, D1 & D9 Charts, Planetary Table, Panchang & Avakhada ---
    p1: list[str] = []
    _header(p1, "Vedic Birth Chart, Panchang, Avakhada & Planetary Report", 1)

    # Birth summary card
    p1.append(_rect(40, 666, 532, 58, fill=(0.97, 0.98, 0.99), stroke=(0.80, 0.84, 0.90), lw=0.7))
    zone_lbl = inp.get("zone") or inp.get("offset_source", "")
    p1.append(
        _text(50, 709, f"Local Time: {inp['local']}   |   Zone: {zone_lbl}", font="F2", size=9.0)
    )
    p1.append(
        _text(
            50,
            695,
            f"Coordinates: {inp['latitude']} N, {inp['longitude']} E   |   Lagna: {lagna['sign_name']} {lagna['degree']}",
            font="F1",
            size=8.5,
        )
    )
    p1.append(
        _text(
            50,
            681,
            f"Ayanamsa: {cfg['ayanamsa']} ({cfg['ayanamsa_value']} deg)   |   Node: {cfg['node']}   |   Bhava: {cfg.get('bhava_system', 'SRIPATI')}",
            font="F1",
            size=8.5,
        )
    )
    p1.append(
        _text(
            360,
            709,
            f"Naam Akshar: {data['naam_akshar']['en']}",
            font="F2",
            size=9.0,
            rgb=(0.72, 0.43, 0.0),
        )
    )
    p1.append(
        _text(
            360,
            695,
            f"Birth Dasha: {data['dasha']['birth_lord']} ({data['dasha']['balance_years']} yr)",
            font="F1",
            size=8.5,
        )
    )

    # D1 and D9 vector charts side by side
    _draw_chart(p1, data["charts"]["D1"], 55, 435, 200, "D1 — Lagna Chart (Rashi)")
    _draw_chart(p1, data["charts"]["D9"], 357, 435, 200, "D9 — Navamsa Chart")

    # Planetary Positions table
    p1.append(_text(40, 412, "Planetary Positions (Sidereal)", font="F2", size=10.0))
    p1.append(_rect(40, 392, 532, 16, fill=(0.12, 0.16, 0.23)))
    cols = [
        (46, "Body"),
        (86, "Sign"),
        (158, "Degree"),
        (230, "Nakshatra"),
        (332, "Pada"),
        (370, "House"),
        (415, "Chalit"),
        (465, "Dignity / Flags"),
    ]
    for cx, label in cols:
        p1.append(_text(cx, 397, label, font="F2", size=8.0, rgb=(1.0, 1.0, 1.0)))

    y = 378.0
    for idx, p in enumerate(data["planets"]):
        if idx % 2 == 1:
            p1.append(_rect(40, y - 4, 532, 15, fill=(0.96, 0.97, 0.99)))
        flags = []
        if p["retrograde"]:
            flags.append("R")
        if p["combust"]:
            flags.append("C")
        if p["vargottama"]:
            flags.append("V")
        dig = p["dignity"] or "-"
        dig_str = f"{dig} ({','.join(flags)})" if flags else dig
        row_vals = [
            (46, p["id"]),
            (86, p["sign_name"]),
            (158, p["degree"]),
            (230, p["nakshatra_name"]),
            (338, str(p["pada"])),
            (378, f"H{p['house_whole']}"),
            (422, f"C{p['house_chalit']}"),
            (465, dig_str),
        ]
        for rx, val in row_vals:
            p1.append(_text(rx, y, val, font="F2" if rx == 46 else "F1", size=8.2))
        y -= 15.0

    # Panchang & Avakhada boxes
    p1.append(_rect(40, 118, 258, 112, fill=(0.97, 0.98, 0.99), stroke=(0.80, 0.84, 0.90), lw=0.7))
    p1.append(_text(50, 215, "Panchang", font="F2", size=9.5))
    p1.append(_text(50, 198, f"Vara: {pan['vara']['name']['en']}", font="F1", size=8.3))
    p1.append(
        _text(
            50,
            183,
            f"Tithi: {pan['tithi']['name']['en']} ({pan['tithi']['paksha']})",
            font="F1",
            size=8.3,
        )
    )
    p1.append(_text(50, 168, f"Nakshatra: {pan['nakshatra']['name']['en']}", font="F1", size=8.3))
    p1.append(_text(50, 153, f"Yoga: {pan['yoga']['name']['en']}", font="F1", size=8.3))
    p1.append(_text(50, 138, f"Karana: {pan['karana']['name']['en']}", font="F1", size=8.3))

    p1.append(_rect(314, 118, 258, 112, fill=(0.97, 0.98, 0.99), stroke=(0.80, 0.84, 0.90), lw=0.7))
    p1.append(_text(324, 215, "Avakhada Chakra", font="F2", size=9.5))
    p1.append(
        _text(
            324,
            198,
            f"Rashi: {av['rashi']['en']} (Lord: {av['rashi_lord']['en']})",
            font="F1",
            size=8.3,
        )
    )
    p1.append(
        _text(
            324,
            183,
            f"Varna: {av['varna']['en']}   |   Vashya: {av['vashya']['en']}",
            font="F1",
            size=8.3,
        )
    )
    p1.append(
        _text(
            324,
            168,
            f"Yoni: {av['yoni']['en']}   |   Gana: {av['gana']['en']}",
            font="F1",
            size=8.3,
        )
    )
    p1.append(
        _text(
            324,
            153,
            f"Nadi: {av['nadi']['en']}   |   Tatva: {av['tatva']['en']}",
            font="F1",
            size=8.3,
        )
    )
    p1.append(
        _text(
            324,
            138,
            f"Paya: {av['paya']['en']}   |   Yunja: {av['yunja']['en']}",
            font="F1",
            size=8.3,
        )
    )

    p1.append(
        _text(
            40,
            36,
            f"Reproducibility SHA-256: {m['fingerprint']}",
            font="F1",
            size=7.2,
            rgb=(0.39, 0.45, 0.55),
        )
    )

    # --- Page 2: Vimshottari Mahadasha & Knowledge Bank Readings ---
    p2: list[str] = []
    _header(p2, "Vimshottari Mahadasha & BPHS-Primary Readings", 2)

    p2.append(_text(40, 706, "Vimshottari Mahadasha Timeline", font="F2", size=10.5))
    p2.append(_rect(40, 686, 532, 16, fill=(0.12, 0.16, 0.23)))
    p2.append(_text(50, 691, "Mahadasha Lord", font="F2", size=8.0, rgb=(1.0, 1.0, 1.0)))
    p2.append(_text(200, 691, "Start Date (UTC)", font="F2", size=8.0, rgb=(1.0, 1.0, 1.0)))
    p2.append(_text(380, 691, "End Date (UTC)", font="F2", size=8.0, rgb=(1.0, 1.0, 1.0)))

    y2 = 672.0
    maha_rows = [r for r in data["dasha"]["periods"] if r["level"] == 1]
    for idx, row in enumerate(maha_rows):
        if idx % 2 == 1:
            p2.append(_rect(40, y2 - 4, 532, 15, fill=(0.96, 0.97, 0.99)))
        p2.append(_text(50, y2, row["lords"][0], font="F2", size=8.5))
        p2.append(_text(200, y2, row["start"][:10], font="F1", size=8.5))
        p2.append(_text(380, y2, row["end"][:10], font="F1", size=8.5))
        y2 -= 15.0

    y2 -= 18.0
    p2.append(
        _text(
            40,
            y2,
            "Knowledge Bank Readings (BPHS-Primary, Non-Deterministic)",
            font="F2",
            size=10.5,
        )
    )
    y2 -= 18.0

    for s in (statements or [])[:12]:
        lines: list[str] = []
        line = s["text"]["en"]
        while len(line) > 84:
            cut = line.rfind(" ", 0, 84)
            if cut <= 0:
                cut = 84
            lines.append(line[:cut])
            line = line[cut:].lstrip()
        lines.append(line)
        box_h = 18.0 + len(lines) * 12.0
        if y2 - box_h < 50:
            break
        p2.append(
            _rect(
                40,
                y2 - box_h + 10,
                532,
                box_h,
                fill=(0.97, 0.98, 0.99),
                stroke=(0.80, 0.84, 0.90),
                lw=0.6,
            )
        )
        p2.append(
            _text(
                50,
                y2 - 3,
                f"[{s['rule_id']}]  Tier {s['tier']}",
                font="F2",
                size=8.2,
                rgb=(0.72, 0.43, 0.0),
            )
        )
        ly = y2 - 16.0
        for ln in lines:
            p2.append(_text(50, ly, ln, font="F1", size=8.4))
            ly -= 12.0
        y2 -= box_h + 8.0

    p2.append(
        _text(
            40,
            36,
            f"Reproducibility SHA-256: {m['fingerprint']}",
            font="F1",
            size=7.2,
            rgb=(0.39, 0.45, 0.55),
        )
    )

    return _build_pdf(["\n".join(p1), "\n".join(p2)])
