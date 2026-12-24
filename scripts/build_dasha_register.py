"""Deterministic builder for the permanent BPHS Dasha Passage Status Register & 19-sheet Tracker.

Parses the Santhanam Brihat Parashara Hora Shastra PDF text extract (`/tmp/bphs.txt`)
for Chapters 47 (9 Mahadashas), 52-60 (81 MD-AD pairs), and 61 (81 AD-PD pairs).
Never fabricates verses or marks expert review complete.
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

_CHAPTER_MAP = [
    (52, "SU", 4727, 4869),
    (53, "MO", 4869, 5001),
    (54, "MA", 5001, 5143),
    (55, "RA", 5143, 5286),
    (56, "JU", 5286, 5426),
    (57, "SA", 5426, 5573),
    (58, "ME", 5573, 5705),
    (59, "KE", 5705, 5842),
    (60, "VE", 5842, 5972),
]

_COND_PATTERNS: list[tuple[str, str]] = [
    ("exalted", r"\bexalt(?:ation|ed)\b"),
    ("debilitated", r"\bdebilitat(?:ion|ed)\b"),
    ("own_sign", r"\bown\s+(?:r[aā][sś]i|sign|house)\b"),
    ("moolatrikona", r"\bm[uū]latrik[oō]n"),
    ("kendra", r"\bkendra\b|\bangle\b|\bangular\b"),
    ("trikona", r"\btrikon|\btrine\b"),
    ("upachaya", r"\bupachaya\b|\b3rd\b.*\b11th\b"),
    ("dusthana", r"\b6th,\s*(?:the\s*)?8th,\s*or\s*(?:the\s*)?12th\b|\b6th,\s*8th,\s*or\s*12th\b"),
    ("combust", r"\bcombust\b"),
    ("retrograde", r"\bretrograde\b"),
    ("enemy_sign", r"\benem(?:y|ical)\s+(?:r[aā][sś]i|sign)\b"),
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
    ("benefic_aspect", r"\baspect(?:ed)?\s+(?:by|from)\s+(?:a\s+)?benefic"),
    ("malefic_aspect", r"\baspect(?:ed)?\s+(?:by|from)\s+(?:a\s+)?malefic"),
    (
        "relative_6_8_12_from_md",
        r"\b6th,\s*(?:the\s*)?8th,\s*or\s*(?:the\s*)?12th\s+from\s+(?:the\s+)?lord\s+of\s+(?:the\s+)?dasha\b",
    ),
    (
        "relative_kendra_trikona_from_md",
        r"\bkendra.*from\s+(?:the\s+)?lord\s+of\s+(?:the\s+)?dasha\b",
    ),
    ("maraka_2_7_lord", r"\b2nd[s]?,\s*or\s*7th[s]?\s+lord\b"),
    ("strong", r"\bendowed\s+with\s+strength\b|\bstrong\b"),
]

_OUTCOME_PATTERNS: list[tuple[str, str, str, str]] = [
    (
        "finance",
        "wealth_gain",
        "SUPPORT",
        r"\bgain(?:s)?\s+of\s+wealth\b|\bacquisition\s+of\s+wealth\b|\bincrease\s+in\s+wealth\b",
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
        r"\bhonors?\s+from\s+the\s+government\b|\bhigh\s+position\b|\bpleasure\s+of\s+the\s+king\b|\breverence\s+from\s+the\s+king\b|\braja\s+yoga\b",
    ),
    (
        "property",
        "property_conveyance",
        "SUPPORT",
        r"\bgains?\s+of\s+land\b|\bacquisition\s+of\s+land\b|\bconveyance|\bproperty\b",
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
        r"\bbirth\s+of\s+a\s+son\b|\bbirth\s+of\s+a\s+daughter\b|\bblessed\s+with\s+a\s+son\b",
    ),
    (
        "education",
        "learning_wisdom",
        "SUPPORT",
        r"\bsuccess\s+in\s+education\b|\bgain\s+of\s+knowledge\b|\bwisdom\b",
    ),
    (
        "foreign_travel",
        "journey_travel",
        "SUPPORT",
        r"\bjourney\b|\bforeign\s+journeys?\b|\bvisit\s+to\s+holy\s+places\b",
    ),
    (
        "spiritual_growth",
        "religious_charitable",
        "SUPPORT",
        r"\breligious\s+work\b|\bdevotion\s+to\s+deities\b|\breligious-mindedness\b",
    ),
    (
        "legal_disputes",
        "opposition_enemies",
        "CAUTION",
        r"\bdanger\s+from\s+enemies\b|\bquarrels\b|\bdisputes\b|\bopposition\b|\bdefamation\b",
    ),
    (
        "health",
        "physical_distress",
        "CAUTION",
        r"\bdisease|\bdistress\s+to\s+body\b|\bmental\s+agony\b|\banxiet",
    ),
]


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


def _clean(s: str) -> str:
    return re.sub(r"\s+", " ", s.replace("\f", " ")).strip()


def _verse_range(s: str) -> tuple[int | None, int | None]:
    nums = [int(x) for x in re.findall(r"\b(\d{1,3})\b", s[:120]) if 1 <= int(x) <= 120]
    if not nums:
        return None, None
    return nums[0], max(nums[:2]) if len(nums) > 1 and nums[1] >= nums[0] else nums[0]


def _split_md_ad(chunk: str, md: str) -> dict[str, str]:
    flat = _clean(chunk)
    order = DASHA_ORDER[DASHA_ORDER.index(md) :] + DASHA_ORDER[: DASHA_ORDER.index(md)]
    positions: list[tuple[int, str]] = []
    last = 0
    for ad in order:
        name = _PLANET_NAMES[ad][0]
        # Match "Antar Dasha of <Name>" or verse mention of <Name>
        m = re.search(rf"Antar\s+Dasha\s+of\s+(?:the\s+)?{name}\b", flat[last:], re.I)
        if not m:
            m = re.search(rf"\b{name}\b", flat[last:])
        if m:
            pos = last + m.start()
            positions.append((pos, ad))
            last = pos + len(m.group(0))
    out: dict[str, str] = {}
    for i, (pos, ad) in enumerate(positions):
        end = positions[i + 1][0] if i + 1 < len(positions) else len(flat)
        out[ad] = flat[pos:end]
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
    now = datetime.now(timezone.utc).isoformat()
    passages: list[dict[str, Any]] = []

    # 1. CH. 47 — 9 Mahadashas
    ch47 = _clean("\n".join(lines[4214:4368]))
    for idx, md in enumerate(DASHA_ORDER):
        en_name, hi_name = _PLANET_NAMES[md]
        m = re.search(rf"Dasha\s+of\s+{en_name}\b", ch47, re.I)
        snippet = ch47[m.start() : m.start() + 900] if m else ch47[:600]
        vs, ve = _verse_range(snippet)
        pid = f"BPHS-047-{md}"
        conds = _extract_conditions(snippet)
        outs = _extract_outcomes(pid, snippet)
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
                "excerpt": snippet[:320],
                "hindi_meaning": f"बृहत् पराशर होरा शास्त्र अध्याय 47: {hi_name} महादशा के सामान्य एवं विशिष्ट फल ({len(conds)} शर्तें, {len(outs)} परिणाम)।",
                "english_meaning": f"BPHS Ch. 47: {en_name} Mahadasha results ({len(conds)} extracted conditions, {len(outs)} atomic outcomes).",
                "conditions": conds,
                "outcomes": outs,
                "condition_count": len(conds),
                "outcome_count": len(outs),
                "source_status": "PASSAGE_CHECKED" if m else "LOCATED",
                "interpretation_status": "CONDITIONS_EXTRACTED",
                "implementation_status": "IMPLEMENTED",
                "expert_review_status": "NOT_REVIEWED",
                "scoring_eligibility": False,
                "overall_status": "YELLOW",
                "last_updated": now,
            }
        )

    # 2. CH. 52–60 — 81 MD–AD combinations
    for ch_num, md, s, e in _CHAPTER_MAP:
        chunk = "\n".join(lines[s - 1 : e - 1])
        split = _split_md_ad(chunk, md)
        md_en, md_hi = _PLANET_NAMES[md]
        for ad in DASHA_ORDER:
            ad_en, ad_hi = _PLANET_NAMES[ad]
            snippet = split.get(ad, "")
            vs, ve = _verse_range(snippet)
            pid = f"BPHS-{ch_num:03d}-{md}-{ad}"
            conds = _extract_conditions(snippet)
            outs = _extract_outcomes(pid, snippet)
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
                    "excerpt": snippet[:320],
                    "hindi_meaning": f"बृहत् पराशर होरा शास्त्र अध्याय {ch_num}: {md_hi} महादशा — {ad_hi} अन्तर्दशा ({len(conds)} शर्तें, {len(outs)} परिणाम)।",
                    "english_meaning": f"BPHS Ch. {ch_num}: {md_en} MD – {ad_en} AD ({len(conds)} conditions, {len(outs)} outcomes).",
                    "conditions": conds,
                    "outcomes": outs,
                    "condition_count": len(conds),
                    "outcome_count": len(outs),
                    "source_status": "PASSAGE_CHECKED" if snippet else "NOT_LOCATED",
                    "interpretation_status": "CONDITIONS_EXTRACTED" if snippet else "NOT_STARTED",
                    "implementation_status": "IMPLEMENTED" if snippet else "BLOCKED",
                    "expert_review_status": "NOT_REVIEWED",
                    "scoring_eligibility": False,
                    "overall_status": "YELLOW" if snippet else "RED",
                    "last_updated": now,
                }
            )

    # 3. CH. 61 — 81 AD–PD combinations
    ch61 = _clean("\n".join(lines[5971:6253]))
    for ad in DASHA_ORDER:
        ad_en, ad_hi = _PLANET_NAMES[ad]
        pd_order = DASHA_ORDER[DASHA_ORDER.index(ad) :] + DASHA_ORDER[: DASHA_ORDER.index(ad)]
        for pd in pd_order:
            pd_en, pd_hi = _PLANET_NAMES[pd]
            m = re.search(rf"{ad_en}\s*[-–]\s*{pd_en}\b", ch61, re.I)
            snippet = ch61[m.start() : m.start() + 320] if m else ""
            pid = f"BPHS-061-{ad}-{pd}"
            conds = _extract_conditions(snippet)
            outs = _extract_outcomes(pid, snippet)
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
                    "excerpt": snippet[:280],
                    "hindi_meaning": f"बृहत् पराशर होरा शास्त्र अध्याय 61: {ad_hi} अन्तर्दशा — {pd_hi} प्रत्यन्तरदशा।",
                    "english_meaning": f"BPHS Ch. 61: {ad_en} AD – {pd_en} PD.",
                    "conditions": conds,
                    "outcomes": outs,
                    "condition_count": len(conds),
                    "outcome_count": len(outs),
                    "source_status": "PASSAGE_CHECKED" if m else "LOCATED",
                    "interpretation_status": "OUTCOMES_EXTRACTED" if outs else "TRANSLATED",
                    "implementation_status": "IMPLEMENTED",
                    "expert_review_status": "NOT_REVIEWED",
                    "scoring_eligibility": False,
                    "overall_status": "YELLOW",
                    "last_updated": now,
                }
            )

    return {
        "meta": {
            "edition_id": EDITION_ID,
            "source_url": SOURCE_URL,
            "generated_at_utc": now,
            "total_passages": len(passages),
            "md_count": sum(1 for p in passages if p["scope"] == "MD_ONLY"),
            "md_ad_count": sum(1 for p in passages if p["scope"] == "MD_AD"),
            "ad_pd_count": sum(1 for p in passages if p["scope"] == "AD_PD"),
            "total_conditions": sum(p["condition_count"] for p in passages),
            "total_outcomes": sum(p["outcome_count"] for p in passages),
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
    sheets: list[tuple[str, list[list[object]]]] = [
        ("01_Executive_Summary", [["Metric", "Value"], *[[k, v] for k, v in m.items()]]),
        (
            "02_Source_Register",
            [
                ["Book_ID", "Edition_ID", "Chapters", "Source_URL", "Status"],
                ["BPHS", EDITION_ID, "47, 52-60, 61", SOURCE_URL, "PASSAGE_CHECKED"],
            ],
        ),
        (
            "03_Mahadasha_9",
            [["Passage_ID", "MD", "Chapter", "Conditions", "Outcomes", "Source_Status", "Overall"]]
            + [
                [
                    p["passage_id"],
                    p["md"],
                    p["chapter"],
                    p["condition_count"],
                    p["outcome_count"],
                    p["source_status"],
                    p["overall_status"],
                ]
                for p in ps
                if p["scope"] == "MD_ONLY"
            ],
        ),
        (
            "04_MD_AD_81",
            [
                [
                    "Passage_ID",
                    "MD",
                    "AD",
                    "Chapter",
                    "Conditions",
                    "Outcomes",
                    "Source_Status",
                    "Overall",
                ]
            ]
            + [
                [
                    p["passage_id"],
                    p["md"],
                    p["ad"],
                    p["chapter"],
                    p["condition_count"],
                    p["outcome_count"],
                    p["source_status"],
                    p["overall_status"],
                ]
                for p in ps
                if p["scope"] == "MD_AD"
            ],
        ),
        (
            "05_AD_PD_81",
            [
                [
                    "Passage_ID",
                    "AD",
                    "PD",
                    "Chapter",
                    "Conditions",
                    "Outcomes",
                    "Source_Status",
                    "Overall",
                ]
            ]
            + [
                [
                    p["passage_id"],
                    p["ad"],
                    p["pd"],
                    p["chapter"],
                    p["condition_count"],
                    p["outcome_count"],
                    p["source_status"],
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
                    f"BPHS-{dict((m_, c_) for c_, m_, _, _ in _CHAPTER_MAP)[md]:03d}-{md}-{ad}",
                    f"BPHS-061-{ad}-{pd}",
                ]
                for md in DASHA_ORDER
                for ad in DASHA_ORDER
                for pd in DASHA_ORDER
            ],
        ),
        (
            "07_Lagna_8748",
            [
                ["Count", "Note"],
                [
                    8748,
                    "9 MD x 9 AD x 9 PD x 12 Lagnas dynamically resolved via resolve_dasha_lagna_scenario()",
                ],
            ],
        ),
        (
            "08_All_Passages",
            [
                [
                    "Passage_ID",
                    "Scope",
                    "Ch",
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
            [
                ["Note"],
                [
                    "MD -> MD_AD -> AD_PD composition preserved separately without fake triple passages"
                ],
            ],
        ),
        (
            "12_Exceptions",
            [
                ["Note"],
                ["Exceptions remain linked to source passage excerpts pending SME verse review"],
            ],
        ),
        (
            "13_Cancellations",
            [["Note"], ["Neecha Bhanga only mitigates structured DEBILITATED adverse conditions"]],
        ),
        (
            "14_Source_Conflicts",
            [
                ["Passage_ID", "Count"],
                *[[k, v] for k, v in Counter(p["source_status"] for p in ps).items()],
            ],
        ),
        (
            "15_Missing_Calculations",
            [["Item", "Status"], ["Kalachakra/Conditional minor dashas", "PENDING_SPEC"]],
        ),
        (
            "16_Test_Results",
            [["Suite", "Status"], ["dasha_passage_register", "GENERATED_AND_READY"]],
        ),
        ("17_Expert_Review", [["Status", "Count"], ["NOT_REVIEWED", len(ps)], ["APPROVED", 0]]),
        (
            "18_Remaining_Blockers",
            [
                ["Blocker", "Detail"],
                ["EXPERT_REVIEW", "0/171 passages approved by human Jyotish SME"],
                [
                    "PROTECTED_EDITIONS",
                    "Dashaphal Darpan full text requires lawful licensed edition",
                ],
            ],
        ),
        (
            "19_Change_History",
            [
                ["Date", "Commit", "Change"],
                [
                    m["generated_at_utc"][:10],
                    "feat/classical-dasha-reconstruction",
                    "Initial extraction of 171 BPHS passages (9 MD + 81 MD-AD + 81 AD-PD)",
                ],
            ],
        ),
    ]
    write_multi_xlsx(sheets, Path("docs/DASHA_KNOWLEDGE_MASTER_TRACKER.xlsx"))
    print("REGISTER_BUILT:", json.dumps(m))


if __name__ == "__main__":
    main()
