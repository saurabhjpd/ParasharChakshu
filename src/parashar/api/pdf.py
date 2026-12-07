"""Minimal dependency-free PDF 1.4 report generator for Kundali exports (FR-707, FR-708)."""

from __future__ import annotations

from typing import Any


def _pdf_escape(text: str) -> str:
    ascii_text = text.encode("ascii", "replace").decode("ascii")
    return ascii_text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def _build_pdf(pages_lines: list[list[str]]) -> bytes:
    objects: list[bytes] = []

    def add_obj(body: bytes) -> int:
        objects.append(body)
        return len(objects)

    font_id = add_obj(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")
    bold_id = add_obj(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>")

    page_ids: list[int] = []
    pages_placeholder_id = add_obj(b"")  # filled after pages are created

    for lines in pages_lines:
        stream_parts = ["BT", "/F2 13 Tf", "50 760 Td"]
        for idx, line in enumerate(lines):
            if idx == 1:
                stream_parts.append("/F1 9.5 Tf")
                stream_parts.append("0 -18 Td")
            elif idx > 1:
                stream_parts.append("0 -13 Td")
            stream_parts.append(f"({_pdf_escape(line)}) Tj")
        stream_parts.append("ET")
        stream_bytes = "\n".join(stream_parts).encode("latin-1")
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


def render_kundali_pdf(
    data: dict[str, Any], statements: list[dict[str, Any]] | None = None
) -> bytes:
    """Render Kundali summary, planets, Dasha, Panchang, and readings to PDF bytes."""
    m = data["manifest"]
    inp = m["input"]
    cfg = m["config"]
    lagna = data["lagna"]
    av = data["avakhada"]
    pan = data["panchang"]

    page1: list[str] = [
        "Parashar Chakshu - Kundali Report",
        f"Local: {inp['local']}  Lat/Lon: {inp['latitude']}, {inp['longitude']}  Zone: {inp.get('zone') or inp.get('offset_source', '')}",
        f"Ayanamsa: {cfg['ayanamsa']} ({cfg['ayanamsa_value']} deg) | Node: {cfg['node']} | Bhava: {cfg.get('bhava_system', 'SRIPATI')}",
        f"Fingerprint: {m['fingerprint']}",
        "",
        f"Lagna: {lagna['sign_name']} {lagna['degree']} (Nakshatra {lagna['nakshatra']}, Pada {lagna['pada']})",
        f"Naam Akshar: {data['naam_akshar']['en']} | Birth Dasha Lord: {data['dasha']['birth_lord']} (Bal: {data['dasha']['balance_years']} yr)",
        "",
        "Planetary Positions (Sidereal):",
        "Body | Sign         | Degree      | Nakshatra          | Pada | House | Chalit | Dignity",
    ]
    for p in data["planets"]:
        flags = ("R" if p["retrograde"] else "-") + ("C" if p["combust"] else "-")
        page1.append(
            f"{p['id']:<4} | {p['sign_name']:<12} | {p['degree']:<11} | "
            f"{p['nakshatra_name']:<18} | {p['pada']:<4} | {p['house_whole']:<5} | "
            f"{p['house_chalit']:<6} | {p['dignity']} ({flags})"
        )

    page1.extend(
        [
            "",
            "Panchang & Avakhada:",
            f"Vara: {pan['vara']['name']['en']} | Tithi: {pan['tithi']['name']['en']} | Yoga: {pan['yoga']['name']['en']} | Karana: {pan['karana']['name']['en']}",
            f"Rashi: {av['rashi']['en']} | Varna: {av['varna']['en']} | Vashya: {av['vashya']['en']} | Yoni: {av['yoni']['en']}",
            f"Gana: {av['gana']['en']} | Nadi: {av['nadi']['en']} | Paya: {av['paya']['en']} | Yunja: {av['yunja']['en']}",
            "",
            "Vimshottari Mahadasha Periods:",
        ]
    )
    for row in [r for r in data["dasha"]["periods"] if r["level"] == 1]:
        page1.append(f"  {row['lords'][0]}: {row['start'][:10]} -> {row['end'][:10]}")

    pages = [page1]
    if statements:
        page2: list[str] = [
            "Parashar Chakshu - Knowledge Bank Readings (BPHS-Primary)",
            "Grounded statements (tendency/directional; non-deterministic):",
            "",
        ]
        for s in statements[:28]:
            text = s["text"]["en"]
            # Wrap long lines at ~92 chars
            line = f"[{s['rule_id']}] {text}"
            while len(line) > 92:
                cut = line.rfind(" ", 0, 92)
                if cut <= 0:
                    cut = 92
                page2.append(line[:cut])
                line = "  " + line[cut:].lstrip()
            page2.append(line)
        pages.append(page2)

    return _build_pdf(pages)
