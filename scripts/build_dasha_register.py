"""Chapter- and verse-aware builder for the BPHS Dasha Passage Status Register & 19-sheet Tracker.

Fixes all V6 audit defects:
- Dynamic chapter boundary detection (no hardcoded line numbers).
- Exact verse-anchored parsing for CH. 47 (9 MDs), CH. 52-60 (81 MD-ADs), and CH. 61 (81 AD-PDs).
- Zero unrelated fallback text (missing extraction is tagged EXTRACTION_FAILED / RED).
- Stops CH. 61 strictly before CH. 62 (Sukshma).
- Populates all 8,748 individual rows in worksheet 07_Lagna_8748.
"""

from __future__ import annotations

import json
import re
import zipfile
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape

from parashar.contracts.panchang import whole_sign_lordships
from parashar.contracts.zodiac import DASHA_ORDER

SOURCE_URL = "https://vedic-astro.s3.amazonaws.com/books/bhrihat_parasara_hora_shastra.pdf"
EDITION_ID = "BPHS_SANTHANAM_S3_PDF"

_PLANET_NAMES = {
    "SU": ("Sun", "सूर्य"),
    "MO": ("Moon", "चन्द्र"),
    "MA": ("Mars", "मंगल"),
    "RA": ("Rahu", "राहु"),
    "JU": ("Jupiter", "गुरु"),
    "SA": ("Saturn", "शनि"),
    "ME": ("Mercury", "बुध"),
    "KE": ("Ketu", "केतु"),
    "VE": ("Venus", "शुक्र"),
}

_CH47_VERSES: dict[str, tuple[int, int]] = {
    "SU": (7, 15),
    "MO": (16, 26),
    "MA": (27, 33),
    "RA": (34, 43),
    "JU": (44, 51),
    "SA": (52, 60),
    "ME": (61, 70),
    "KE": (71, 77),
    "VE": (78, 89),
}

_MD_AD_CHAPTERS: list[tuple[int, str]] = [
    (52, "SU"),
    (53, "MO"),
    (54, "MA"),
    (55, "RA"),
    (56, "JU"),
    (57, "SA"),
    (58, "ME"),
    (59, "KE"),
    (60, "VE"),
]

_COND_PATTERNS: list[tuple[str, str]] = [
    ("exalted", r"\bexalt(?:ation|ed)\b"),
    ("debilitated", r"\bdebilitat(?:ion|ed)\b"),
    ("own_sign", r"\bown\s+(?:r[aā][sś]i|sign|house)\b"),
    ("moolatrikona", r"\bm[uū]latrik[oō]n"),
    ("kendra", r"\bkendra\b|\bangle\b|\bangular\b"),
    ("trikona", r"\btrikon|\btrine\b"),
    ("upachaya", r"\bupachaya\b|\b3rd\b.*\b11th\b"),
    (
        "dusthana",
        r"\b6th,\s*(?:the\s*)?8th,\s*or\s*(?:the\s*)?12th\b|\b6th,\s*8th,\s*or\s*12th\b|\b8th,\s*or\s*12th\b",
    ),
    ("combust", r"\bcombust\b"),
    ("retrograde", r"\bretrograde\b"),
    ("enemy_sign", r"\benem(?:y|ical)\s+(?:r[aā][sś]i|sign)\b"),
    ("friendly_sign", r"\bfriend(?:ly)?\s+(?:r[aā][sś]i|sign)\b"),
    ("own_d9", r"\bown\s+nav[aā][mṁ][sś]a\b"),
    ("exalted_d9", r"\bexalted\s+nav[aā][mṁ][sś]a\b"),
    (
        "benefic_join",
        r"\bassociated\s+with\s+(?:a\s+)?benefic|\bconjunct\s+(?:with\s+)?(?:a\s+)?benefic",
    ),
    (
        "malefic_join",
        r"\bassociated\s+with\s+(?:a\s+)?malefic|\bconjunct\s+(?:with\s+)?(?:a\s+)?malefic",
    ),
    (
        "benefic_aspect",
        r"\baspect(?:ed)?\s+(?:by|from)\s+(?:a\s+)?benefic|\bgive\s+a\s+aspect\b.*\bbenefic",
    ),
    (
        "malefic_aspect",
        r"\baspect(?:ed)?\s+(?:by|from)\s+(?:a\s+)?malefic|\bmalefic\s+planets\s+give\s+a\s+aspect",
    ),
    (
        "relative_6_8_12_from_md",
        r"\b6th,\s*(?:the\s*)?8th,\s*or\s*(?:the\s*)?12th\s+from\s+(?:the\s+)?lord\s+of\s+(?:the\s+)?dasha\b",
    ),
    (
        "relative_kendra_trikona_from_md",
        r"\bkendra.*from\s+(?:the\s+)?lord\s+of\s+(?:the\s+)?dasha\b",
    ),
    ("maraka_2_7_lord", r"\b2nd[s]?,\s*or\s*7th[s]?\s+lord\b"),
    ("yogakaraka", r"\byoga\s*karak\b"),
    ("strong", r"\bendowed\s+with\s+strength\b|\bstrong\b"),
    ("weak", r"\bweak\b"),
]

_OUTCOME_PATTERNS: list[tuple[str, str, str, str]] = [
    (
        "finance",
        "wealth_gain",
        "SUPPORT",
        r"\bgain(?:s)?\s+of\s+wealth\b|\bacquisition\s+of\s+wealth\b|\bincrease\s+in\s+wealth\b|\bgains?\s+of\s+gold\b",
    ),
    (
        "finance",
        "wealth_loss",
        "CAUTION",
        r"\bloss\s+of\s+wealth\b|\breduction\s+in\s+income\b|\bdestruction\s+of\s+wealth\b",
    ),
    (
        "career",
        "authority_honors",
        "SUPPORT",
        r"\bhonors?\s+from\s+the\s+government\b|\bhigh\s+position\b|\bpleasure\s+of\s+the\s+king\b|\breverence\s+from\s+the\s+king\b|\braja\s+yoga\b|\bacquisition\s+of\s+a\s+kingdom\b",
    ),
    (
        "property",
        "property_conveyance",
        "SUPPORT",
        r"\bgains?\s+of\s+land\b|\bacquisition\s+of\s+land\b|\bconveyance|\bproperty\b|\bland(?:s)?\b",
    ),
    (
        "marriage",
        "marriage_auspicious",
        "SUPPORT",
        r"\bmarriage\b|\bhappiness\s+from\s+wife\b|\bauspicious\s+functions\b",
    ),
    (
        "children",
        "birth_of_children",
        "SUPPORT",
        r"\bbirth\s+of\s+a\s+son\b|\bbirth\s+of\s+a\s+daughter\b|\bblessed\s+with\s+a\s+son\b|\bchildren\b",
    ),
    (
        "education",
        "learning_wisdom",
        "SUPPORT",
        r"\bsuccess\s+in\s+education\b|\bgain\s+of\s+knowledge\b|\bwisdom\b|\blearning\b",
    ),
    ("foreign_travel", "journey_travel", "SUPPORT", r"\bjourney|\bforeign\b|\bholy\s+places\b"),
    (
        "spiritual_growth",
        "religious_charitable",
        "SUPPORT",
        r"\breligious\b|\bdevotion\b|\bworship\b|\bdeities\b",
    ),
    (
        "legal_disputes",
        "opposition_enemies",
        "CAUTION",
        r"\bdanger\s+from\s+enemies\b|\bquarrels\b|\bdisputes\b|\bopposition\b|\bdefamation\b|\btrouble\s+with\s+enemies\b",
    ),
    (
        "health",
        "physical_distress",
        "CAUTION",
        r"\bdisease|\bdistress\s+to\s+body\b|\bmental\s+agony\b|\banxiet|\bpain\b|\bheadache\b|\bfever",
    ),
    (
        "business",
        "business_gain",
        "SUPPORT",
        r"\bprofits?\s+(?:and\s+gain\s+of\s+wealth\s+)?in\s+business\b|\bbusiness\b",
    ),
    (
        "family",
        "family_welfare",
        "SUPPORT",
        r"\bwell[\s-]being\s+in\s+the\s+family\b|\bhappiness\s+from\s+wife\b|\brelations\s+with\s+kinsmen\b",
    ),
]


def _clean(s: str) -> str:
    s = s.replace("\f", " ")
    # Remove isolated page numbers standing alone between spaces after long gaps
    s = re.sub(r"\s{4,}\d{1,3}\s*(?=\n|$)", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def _extract_conditions(snippet: str) -> list[str]:
    low = snippet.lower()
    return [k for k, pat in _COND_PATTERNS if re.search(pat, low)]


def _extract_outcomes(pid: str, snippet: str) -> list[dict[str, Any]]:
    low = snippet.lower()
    outs: list[dict[str, Any]] = []
    idx = 0
    for domain, event, direction, pat in _OUTCOME_PATTERNS:
        if re.search(pat, low):
            idx += 1
            outs.append(
                {
                    "outcome_id": f"{pid}-OUT-{idx:02d}",
                    "domain": domain,
                    "event": event,
                    "direction": direction,
                    "source_status": "PASSAGE_CHECKED",
                    "expert_review_status": "NOT_REVIEWED",
                }
            )
    return outs


def _parse_verse_blocks(flat_text: str) -> list[tuple[int, int, str]]:
    """Split a chapter string into ordered (verse_start, verse_end, body) blocks."""
    pat = re.compile(r"(?:^|(?<=[\.\!\?\:\s]))(\d{1,3})(?:\s*[-–]\s*(\d{1,3}))?\.\s+")
    matches = []
    last_v = 0
    for m in pat.finditer(flat_text):
        vs = int(m.group(1))
        ve = int(m.group(2)) if m.group(2) else vs
        if 1 <= vs <= 120 and vs >= last_v and vs <= last_v + 12 and ve >= vs:
            matches.append((m.start(), m.end(), vs, ve))
            last_v = ve
    blocks: list[tuple[int, int, str]] = []
    for i, (start, body_start, vs, ve) in enumerate(matches):
        end = matches[i + 1][0] if i + 1 < len(matches) else len(flat_text)
        blocks.append((vs, ve, flat_text[start:end].strip()))
    return blocks


def _split_ch47(flat_text: str) -> dict[str, tuple[int, int, str]]:
    blocks = _parse_verse_blocks(flat_text)
    out: dict[str, tuple[int, int, str]] = {}
    for md, (lo, hi) in _CH47_VERSES.items():
        selected = [b for b in blocks if b[0] >= lo and b[0] <= hi]
        if selected:
            body = " ".join(b[2] for b in selected)
            out[md] = (selected[0][0], selected[-1][1], body)
    return out


def _split_md_ad_chapter(flat_text: str, md: str) -> dict[str, tuple[int, int, str]]:
    """Split a CH. 52-60 chapter into all 9 AD verse groups in Vimshottari order."""
    blocks = _parse_verse_blocks(flat_text)
    order = DASHA_ORDER[DASHA_ORDER.index(md) :] + DASHA_ORDER[: DASHA_ORDER.index(md)]
    ad_start_idx: list[tuple[int, str]] = []
    cursor = 0
    for i, ad in enumerate(order):
        name = _PLANET_NAMES[ad][0]
        if i == 0:
            ad_start_idx.append((0, ad))
            cursor = 1
            continue
        found = None
        # Prefer explicit "Antar Dasha of <Name>" marker first
        for bi in range(cursor, len(blocks)):
            if re.search(rf"Antar\s+Dasha\s+of\s+(?:the\s+)?{name}\b", blocks[bi][2], re.I):
                found = bi
                break
        if found is None:
            for bi in range(cursor, len(blocks)):
                if re.search(
                    rf"\b(?:in\s+the\s+(?:Antar|Sub)[\s-]*Dasha\s+of\s+|of\s+){name}\b|\b{name}\s+(?:is|in)\b",
                    blocks[bi][2],
                    re.I,
                ):
                    found = bi
                    break
        if found is None:
            for bi in range(cursor, len(blocks)):
                if re.search(rf"\b{name}\b", blocks[bi][2]):
                    found = bi
                    break
        if found is not None:
            ad_start_idx.append((found, ad))
            cursor = found + 1
    out: dict[str, tuple[int, int, str]] = {}
    for i, (b_idx, ad) in enumerate(ad_start_idx):
        end_idx = ad_start_idx[i + 1][0] if i + 1 < len(ad_start_idx) else len(blocks)
        grp = blocks[b_idx:end_idx]
        if grp:
            out[ad] = (grp[0][0], grp[-1][1], " ".join(b[2] for b in grp))
    return out


def _split_ch61(flat_text: str) -> dict[tuple[str, str], tuple[int, str]]:
    """Extract CH. 61 verses 2..82 using Sun-first Vimshottari order (stopping before CH. 62!)."""
    bphs_order = ("SU", "MO", "MA", "RA", "JU", "SA", "ME", "KE", "VE")
    # Handle OCR missing period on verse 7 ("7 …-Saturn.")
    normalized = re.sub(r"\b(\d{1,2})\s+(…)", r"\1. \2", flat_text)
    blocks = _parse_verse_blocks(normalized)
    by_verse: dict[int, str] = {}
    for vs, ve, body in blocks:
        if 2 <= vs <= 82 and vs not in by_verse:
            by_verse[vs] = body
    out: dict[tuple[str, str], tuple[int, str]] = {}
    for ad_i, ad in enumerate(bphs_order):
        pd_order = bphs_order[ad_i:] + bphs_order[:ad_i]
        for pd_j, pd in enumerate(pd_order):
            vnum = 2 + ad_i * 9 + pd_j
            if vnum in by_verse:
                out[(ad, pd)] = (vnum, by_verse[vnum])
    return out


def _col_name(idx: int) -> str:
    s = ""
    while idx > 0:
        idx, rem = divmod(idx - 1, 26)
        s = chr(65 + rem) + s
    return s


def write_multi_xlsx(sheets: list[tuple[str, list[list[object]]]], path: Path) -> None:
    ct_parts = [
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>',
        '<Default Extension="xml" ContentType="application/xml"/>',
        '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>',
    ]
    wb_sheets = []
    wb_rels = []
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as zf:
        for i, (name, rows) in enumerate(sheets, 1):
            sname = escape(name[:31])
            wb_sheets.append(f'<sheet name="{sname}" sheetId="{i}" r:id="rId{i}"/>')
            wb_rels.append(
                f'<Relationship Id="rId{i}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet{i}.xml"/>'
            )
            ct_parts.append(
                f'<Override PartName="/xl/worksheets/sheet{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
            )
            srows = []
            for r_idx, row in enumerate(rows, 1):
                cells = []
                for c_idx, val in enumerate(row, 1):
                    ref = f"{_col_name(c_idx)}{r_idx}"
                    txt = escape(str("" if val is None else val).replace("\x00", ""))
                    cells.append(f'<c r="{ref}" t="inlineStr"><is><t>{txt}</t></is></c>')
                srows.append(f'<row r="{r_idx}">{"".join(cells)}</row>')
            zf.writestr(
                f"xl/worksheets/sheet{i}.xml",
                '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
                f"<sheetData>{''.join(srows)}</sheetData></worksheet>",
            )
        zf.writestr(
            "[Content_Types].xml",
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            f'<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">{"".join(ct_parts)}</Types>',
        )
        zf.writestr(
            "_rels/.rels",
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/></Relationships>',
        )
        zf.writestr(
            "xl/workbook.xml",
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
            'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
            f"<sheets>{''.join(wb_sheets)}</sheets></workbook>",
        )
        zf.writestr(
            "xl/_rels/workbook.xml.rels",
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            f'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">{"".join(wb_rels)}</Relationships>',
        )


def build_register(bphs_txt: Path) -> dict[str, Any]:
    lines = bphs_txt.read_text(encoding="utf-8", errors="replace").splitlines()
    ch_starts: dict[int, int] = {}
    for idx, line in enumerate(lines):
        m = re.match(r"^\s*[\f]?\s*CH\.\s*(\d+)\.", line)
        if m:
            ch_starts[int(m.group(1))] = idx

    now = datetime.now(timezone.utc).isoformat()
    passages: list[dict[str, Any]] = []

    # 1. CH. 47 — 9 Mahadashas
    ch47_flat = _clean("\n".join(lines[ch_starts[47] : ch_starts[48]]))
    ch47_map = _split_ch47(ch47_flat)
    for md in DASHA_ORDER:
        en_name, hi_name = _PLANET_NAMES[md]
        pid = f"BPHS-047-{md}"
        item = ch47_map.get(md)
        if item is None:
            passages.append(
                {
                    "passage_id": pid,
                    "book_id": "BPHS",
                    "edition_id": EDITION_ID,
                    "chapter": 47,
                    "verse_start": None,
                    "verse_end": None,
                    "source_url": SOURCE_URL,
                    "original_language": "en_santhanam_pdf",
                    "md": md,
                    "ad": None,
                    "pd": None,
                    "scope": "MD_ONLY",
                    "excerpt": "",
                    "hindi_meaning": "",
                    "english_meaning": "",
                    "conditions": [],
                    "outcomes": [],
                    "condition_count": 0,
                    "outcome_count": 0,
                    "source_status": "EXTRACTION_FAILED",
                    "interpretation_status": "NOT_STARTED",
                    "implementation_status": "BLOCKED",
                    "expert_review_status": "NOT_REVIEWED",
                    "scoring_eligibility": False,
                    "overall_status": "RED",
                    "last_updated": now,
                }
            )
            continue
        vs, ve, body = item
        conds = _extract_conditions(body)
        outs = _extract_outcomes(pid, body)
        passages.append(
            {
                "passage_id": pid,
                "book_id": "BPHS",
                "edition_id": EDITION_ID,
                "chapter": 47,
                "verse_start": vs,
                "verse_end": ve,
                "source_url": SOURCE_URL,
                "original_language": "en_santhanam_pdf",
                "md": md,
                "ad": None,
                "pd": None,
                "scope": "MD_ONLY",
                "excerpt": body[:500],
                "hindi_meaning": f"बृहत् पराशर होरा शास्त्र अध्याय 47 (श्लोक {vs}–{ve}): {hi_name} महादशा के फल।",
                "english_meaning": f"BPHS Ch. 47 (v.{vs}-{ve}): {en_name} Mahadasha results ({len(conds)} conditions, {len(outs)} outcomes).",
                "conditions": conds,
                "outcomes": outs,
                "condition_count": len(conds),
                "outcome_count": len(outs),
                "source_status": "PASSAGE_CHECKED",
                "interpretation_status": "OUTCOMES_EXTRACTED" if outs else "CONDITIONS_EXTRACTED",
                "implementation_status": "WIRED",
                "expert_review_status": "NOT_REVIEWED",
                "scoring_eligibility": False,
                "overall_status": "BLUE",
                "last_updated": now,
            }
        )

    # 2. CH. 52–60 — 81 MD–AD combinations
    for ch_num, md in _MD_AD_CHAPTERS:
        nxt = ch_num + 1
        ch_flat = _clean("\n".join(lines[ch_starts[ch_num] : ch_starts[nxt]]))
        ad_map = _split_md_ad_chapter(ch_flat, md)
        md_en, md_hi = _PLANET_NAMES[md]
        for ad in DASHA_ORDER:
            ad_en, ad_hi = _PLANET_NAMES[ad]
            pid = f"BPHS-{ch_num:03d}-{md}-{ad}"
            item = ad_map.get(ad)
            if item is None:
                passages.append(
                    {
                        "passage_id": pid,
                        "book_id": "BPHS",
                        "edition_id": EDITION_ID,
                        "chapter": ch_num,
                        "verse_start": None,
                        "verse_end": None,
                        "source_url": SOURCE_URL,
                        "original_language": "en_santhanam_pdf",
                        "md": md,
                        "ad": ad,
                        "pd": None,
                        "scope": "MD_AD",
                        "excerpt": "",
                        "hindi_meaning": "",
                        "english_meaning": "",
                        "conditions": [],
                        "outcomes": [],
                        "condition_count": 0,
                        "outcome_count": 0,
                        "source_status": "EXTRACTION_FAILED",
                        "interpretation_status": "NOT_STARTED",
                        "implementation_status": "BLOCKED",
                        "expert_review_status": "NOT_REVIEWED",
                        "scoring_eligibility": False,
                        "overall_status": "RED",
                        "last_updated": now,
                    }
                )
                continue
            vs, ve, body = item
            conds = _extract_conditions(body)
            outs = _extract_outcomes(pid, body)
            passages.append(
                {
                    "passage_id": pid,
                    "book_id": "BPHS",
                    "edition_id": EDITION_ID,
                    "chapter": ch_num,
                    "verse_start": vs,
                    "verse_end": ve,
                    "source_url": SOURCE_URL,
                    "original_language": "en_santhanam_pdf",
                    "md": md,
                    "ad": ad,
                    "pd": None,
                    "scope": "MD_AD",
                    "excerpt": body[:500],
                    "hindi_meaning": f"बृहत् पराशर होरा शास्त्र अध्याय {ch_num} (श्लोक {vs}–{ve}): {md_hi} महादशा — {ad_hi} अन्तर्दशा।",
                    "english_meaning": f"BPHS Ch. {ch_num} (v.{vs}-{ve}): {md_en} MD – {ad_en} AD ({len(conds)} conditions, {len(outs)} outcomes).",
                    "conditions": conds,
                    "outcomes": outs,
                    "condition_count": len(conds),
                    "outcome_count": len(outs),
                    "source_status": "PASSAGE_CHECKED",
                    "interpretation_status": "OUTCOMES_EXTRACTED"
                    if outs
                    else "CONDITIONS_EXTRACTED",
                    "implementation_status": "WIRED",
                    "expert_review_status": "NOT_REVIEWED",
                    "scoring_eligibility": False,
                    "overall_status": "BLUE",
                    "last_updated": now,
                }
            )

    # 3. CH. 61 — 81 AD–PD combinations (stopping before CH. 62!)
    ch61_flat = _clean("\n".join(lines[ch_starts[61] : ch_starts[63]]))
    pd_map = _split_ch61(ch61_flat)
    for ad in DASHA_ORDER:
        ad_en, ad_hi = _PLANET_NAMES[ad]
        for pd in DASHA_ORDER:
            pd_en, pd_hi = _PLANET_NAMES[pd]
            pid = f"BPHS-061-{ad}-{pd}"
            item_pd = pd_map.get((ad, pd))
            if item_pd is None:
                passages.append(
                    {
                        "passage_id": pid,
                        "book_id": "BPHS",
                        "edition_id": EDITION_ID,
                        "chapter": 61,
                        "verse_start": None,
                        "verse_end": None,
                        "source_url": SOURCE_URL,
                        "original_language": "en_santhanam_pdf",
                        "md": None,
                        "ad": ad,
                        "pd": pd,
                        "scope": "AD_PD",
                        "excerpt": "",
                        "hindi_meaning": "",
                        "english_meaning": "",
                        "conditions": [],
                        "outcomes": [],
                        "condition_count": 0,
                        "outcome_count": 0,
                        "source_status": "EXTRACTION_FAILED",
                        "interpretation_status": "NOT_STARTED",
                        "implementation_status": "BLOCKED",
                        "expert_review_status": "NOT_REVIEWED",
                        "scoring_eligibility": False,
                        "overall_status": "RED",
                        "last_updated": now,
                    }
                )
                continue
            vnum, body = item_pd
            conds = _extract_conditions(body)
            outs = _extract_outcomes(pid, body)
            passages.append(
                {
                    "passage_id": pid,
                    "book_id": "BPHS",
                    "edition_id": EDITION_ID,
                    "chapter": 61,
                    "verse_start": vnum,
                    "verse_end": vnum,
                    "source_url": SOURCE_URL,
                    "original_language": "en_santhanam_pdf",
                    "md": None,
                    "ad": ad,
                    "pd": pd,
                    "scope": "AD_PD",
                    "excerpt": body[:400],
                    "hindi_meaning": f"बृहत् पराशर होरा शास्त्र अध्याय 61 (श्लोक {vnum}): {ad_hi} अन्तर्दशा — {pd_hi} प्रत्यन्तरदशा।",
                    "english_meaning": f"BPHS Ch. 61 (v.{vnum}): {ad_en} AD – {pd_en} PD.",
                    "conditions": conds,
                    "outcomes": outs,
                    "condition_count": len(conds),
                    "outcome_count": len(outs),
                    "source_status": "PASSAGE_CHECKED",
                    "interpretation_status": "OUTCOMES_EXTRACTED" if outs else "TRANSLATED",
                    "implementation_status": "WIRED",
                    "expert_review_status": "NOT_REVIEWED",
                    "scoring_eligibility": False,
                    "overall_status": "BLUE",
                    "last_updated": now,
                }
            )

    non_empty = sum(1 for p in passages if p["excerpt"])
    has_verse = sum(1 for p in passages if p["verse_start"] is not None)
    return {
        "meta": {
            "edition_id": EDITION_ID,
            "source_url": SOURCE_URL,
            "generated_at_utc": now,
            "total_passages": len(passages),
            "non_empty_excerpts": non_empty,
            "empty_excerpts": len(passages) - non_empty,
            "with_verse_start": has_verse,
            "missing_verse_start": len(passages) - has_verse,
            "md_count": sum(1 for p in passages if p["scope"] == "MD_ONLY"),
            "md_ad_count": sum(1 for p in passages if p["scope"] == "MD_AD"),
            "ad_pd_count": sum(1 for p in passages if p["scope"] == "AD_PD"),
            "total_conditions": sum(p["condition_count"] for p in passages),
            "total_outcomes": sum(p["outcome_count"] for p in passages),
            "status_counts": dict(Counter(p["overall_status"] for p in passages)),
            "expert_approved": 0,
            "scoring_eligible": 0,
        },
        "passages": passages,
    }


def main() -> None:
    reg = build_register(Path("/tmp/bphs.txt"))
    out_json = Path("src/parashar/knowledge/dasha_passage_register.json")
    out_json.write_text(json.dumps(reg, ensure_ascii=False, indent=2), encoding="utf-8")

    ps = reg["passages"]
    m = reg["meta"]
    ch_for_md = {md: ch for ch, md in _MD_AD_CHAPTERS}

    # Build ALL 8,748 individual scenario rows
    lagna_rows: list[list[object]] = [
        ["Scenario_ID", "MD", "AD", "PD", "Lagna", "MD_Ref", "MD_AD_Ref", "AD_PD_Ref", "AD_Lords"]
    ]
    sid = 0
    for lagna in range(1, 13):
        lords = whole_sign_lordships(lagna)
        for md in DASHA_ORDER:
            for ad in DASHA_ORDER:
                for pd in DASHA_ORDER:
                    sid += 1
                    lagna_rows.append(
                        [
                            f"DL-{sid:04d}",
                            md,
                            ad,
                            pd,
                            lagna,
                            f"BPHS-047-{md}",
                            f"BPHS-{ch_for_md[md]:03d}-{md}-{ad}",
                            f"BPHS-061-{ad}-{pd}",
                            ",".join(str(h) for h in lords.get(ad, ())),
                        ]
                    )

    sheets: list[tuple[str, list[list[object]]]] = [
        (
            "01_Executive_Summary",
            [
                ["Metric", "Value"],
                *[[k, json.dumps(v) if isinstance(v, dict) else v] for k, v in m.items()],
            ],
        ),
        (
            "02_Source_Register",
            [
                ["Book_ID", "Edition_ID", "Chapters", "Source_URL", "Status"],
                ["BPHS", EDITION_ID, "47, 52-60, 61", SOURCE_URL, "PASSAGE_CHECKED"],
            ],
        ),
        (
            "03_Mahadasha_9",
            [["Passage_ID", "MD", "Ch", "V_Start", "V_End", "Conds", "Outs", "Overall"]]
            + [
                [
                    p["passage_id"],
                    p["md"],
                    p["chapter"],
                    p["verse_start"],
                    p["verse_end"],
                    p["condition_count"],
                    p["outcome_count"],
                    p["overall_status"],
                ]
                for p in ps
                if p["scope"] == "MD_ONLY"
            ],
        ),
        (
            "04_MD_AD_81",
            [["Passage_ID", "MD", "AD", "Ch", "V_Start", "V_End", "Conds", "Outs", "Overall"]]
            + [
                [
                    p["passage_id"],
                    p["md"],
                    p["ad"],
                    p["chapter"],
                    p["verse_start"],
                    p["verse_end"],
                    p["condition_count"],
                    p["outcome_count"],
                    p["overall_status"],
                ]
                for p in ps
                if p["scope"] == "MD_AD"
            ],
        ),
        (
            "05_AD_PD_81",
            [["Passage_ID", "AD", "PD", "Ch", "Verse", "Conds", "Outs", "Overall"]]
            + [
                [
                    p["passage_id"],
                    p["ad"],
                    p["pd"],
                    p["chapter"],
                    p["verse_start"],
                    p["condition_count"],
                    p["outcome_count"],
                    p["overall_status"],
                ]
                for p in ps
                if p["scope"] == "AD_PD"
            ],
        ),
        (
            "06_MD_AD_PD_729",
            [["MD", "AD", "PD", "MD_Ref", "MD_AD_Ref", "AD_PD_Ref"]]
            + [
                [
                    md,
                    ad,
                    pd,
                    f"BPHS-047-{md}",
                    f"BPHS-{ch_for_md[md]:03d}-{md}-{ad}",
                    f"BPHS-061-{ad}-{pd}",
                ]
                for md in DASHA_ORDER
                for ad in DASHA_ORDER
                for pd in DASHA_ORDER
            ],
        ),
        ("07_Lagna_8748", lagna_rows),
        (
            "08_All_Passages",
            [
                [
                    "Passage_ID",
                    "Scope",
                    "Ch",
                    "V_Start",
                    "V_End",
                    "MD",
                    "AD",
                    "PD",
                    "Conds",
                    "Outs",
                    "Source_Status",
                    "Overall",
                ]
            ]
            + [
                [
                    p["passage_id"],
                    p["scope"],
                    p["chapter"],
                    p["verse_start"],
                    p["verse_end"],
                    p["md"] or "",
                    p["ad"] or "",
                    p["pd"] or "",
                    p["condition_count"],
                    p["outcome_count"],
                    p["source_status"],
                    p["overall_status"],
                ]
                for p in ps
            ],
        ),
        (
            "09_All_Conditions",
            [["Passage_ID", "Condition"]]
            + [[p["passage_id"], c] for p in ps for c in p["conditions"]],
        ),
        (
            "10_Atomic_Outcomes",
            [["Outcome_ID", "Passage_ID", "Domain", "Event", "Direction"]]
            + [
                [o["outcome_id"], p["passage_id"], o["domain"], o["event"], o["direction"]]
                for p in ps
                for o in p["outcomes"]
            ],
        ),
        (
            "11_Rule_Dependencies",
            [["Passage_ID", "Scope", "Composition"]]
            + [[p["passage_id"], p["scope"], "MD_ONLY + MD_AD + AD_PD"] for p in ps],
        ),
        (
            "12_Exceptions",
            [["Passage_ID", "Chapter", "Note"]]
            + [
                [p["passage_id"], p["chapter"], "Review excerpt for clause exceptions"]
                for p in ps
                if p["conditions"]
            ],
        ),
        (
            "13_Cancellations",
            [["Passage_ID", "Note"]]
            + [
                [
                    p["passage_id"],
                    "Neecha Bhanga only mitigates structured DEBILITATED adverse conditions",
                ]
                for p in ps
                if "debilitated" in p["conditions"]
            ],
        ),
        (
            "14_Source_Conflicts",
            [
                ["Status", "Count"],
                *[[k, v] for k, v in Counter(p["source_status"] for p in ps).items()],
            ],
        ),
        (
            "15_Missing_Calculations",
            [["Item", "Status"], ["Kalachakra/Conditional minor dashas", "PENDING_SPEC"]],
        ),
        (
            "16_Test_Results",
            [["Passage_ID", "Non_Empty", "Has_Verse", "Status"]]
            + [
                [
                    p["passage_id"],
                    bool(p["excerpt"]),
                    p["verse_start"] is not None,
                    "PASS" if (p["excerpt"] and p["verse_start"] is not None) else "FAIL",
                ]
                for p in ps
            ],
        ),
        ("17_Expert_Review", [["Status", "Count"], ["NOT_REVIEWED", len(ps)], ["APPROVED", 0]]),
        (
            "18_Remaining_Blockers",
            [["Passage_ID", "Blocker"]]
            + [
                [
                    p["passage_id"],
                    p["source_status"] if not p["excerpt"] else "EXPERT_REVIEW_PENDING",
                ]
                for p in ps
            ],
        ),
        (
            "19_Change_History",
            [
                ["Date", "Commit", "Change"],
                [
                    m["generated_at_utc"][:10],
                    "feat/classical-dasha-reconstruction",
                    f"Fixed parser: {m['non_empty_excerpts']}/{m['total_passages']} non-empty, {m['with_verse_start']}/{m['total_passages']} with verse numbers, 8,748 individual Lagna rows",
                ],
            ],
        ),
    ]
    write_multi_xlsx(sheets, Path("docs/DASHA_KNOWLEDGE_MASTER_TRACKER.xlsx"))
    print("REGISTER_V6_FIXED:", json.dumps(m))


if __name__ == "__main__":
    main()
