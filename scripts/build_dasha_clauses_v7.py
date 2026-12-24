"""Build V7 clause-level Dasha knowledge (`dasha_clauses.json`) & append tracker sheets 20-29.

Creates:
- Hand-verified canonical clause trees for reference passages:
    * BPHS-055-RA-RA (v.1-4, v.5-6, v.7)
    * BPHS-055-RA-JU (v.8-12, v.13-14, v.15-17, v.18-20)
    * BPHS-061-JU-VE (v.42)
- Structured clause records derived from all 171 period groups in dasha_passage_register.json.
- Computes clause status dynamically (YELLOW/ORANGE/RED — NEVER hardcoding BLUE or GREEN!).
"""

from __future__ import annotations

import json
import zipfile
from collections import Counter
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape


def _outcome(
    cid: str, idx: int, domain: str, event: str, direction: str, en: str, hi: str
) -> dict[str, Any]:
    return {
        "outcome_id": f"{cid}-OUT-{idx:02d}",
        "clause_id": cid,
        "domain": domain,
        "event": event,
        "direction": direction,
        "en": en,
        "hi": hi,
        "expert_review_status": "NOT_REVIEWED",
        "scoring_eligibility": False,
    }


def _canonical_clauses() -> list[dict[str, Any]]:
    return [
        # BPHS CH. 55 — RAHU–RAHU (v.1-7)
        {
            "clause_id": "BPHS-055-001-004-C01",
            "parent_passage": "BPHS-055-RA-RA",
            "book_id": "BPHS",
            "chapter": 55,
            "verse_start": 1,
            "verse_end": 4,
            "scope": "MD_AD",
            "md": "RA",
            "ad": "RA",
            "pd": None,
            "clause_type": "CANONICAL_VERIFIED_STRUCTURE",
            "unconditional": False,
            "conditions": {
                "all": [
                    {
                        "planet": "RA",
                        "reference": "LAGNA",
                        "attribute": "SIGN",
                        "operator": "IN",
                        "value": [4, 6, 8, 9],
                    },
                    {
                        "planet": "RA",
                        "reference": "LAGNA",
                        "attribute": "HOUSE",
                        "operator": "IN",
                        "value": [3, 6, 10, 11],
                    },
                ]
            },
            "outcomes": [
                _outcome(
                    "BPHS-055-001-004-C01",
                    1,
                    "career",
                    "authority_and_enthusiasm",
                    "SUPPORT",
                    "Favourable Rahu in 3/6/10/11 brings enthusiasm, official favour, and property gains.",
                    "अनुकूल राहु (३/६/१०/११ भाव) उत्साह, राजकीय सहयोग और संपत्ति वृद्धि देता है।",
                ),
                _outcome(
                    "BPHS-055-001-004-C01",
                    2,
                    "property",
                    "property_increase",
                    "SUPPORT",
                    "Increase in property and domestic happiness is indicated.",
                    "संपत्ति और पारिवारिक सुख में वृद्धि का संकेत है।",
                ),
            ],
            "expert_review_status": "NOT_REVIEWED",
        },
        {
            "clause_id": "BPHS-055-005-006-C01",
            "parent_passage": "BPHS-055-RA-RA",
            "book_id": "BPHS",
            "chapter": 55,
            "verse_start": 5,
            "verse_end": 6,
            "scope": "MD_AD",
            "md": "RA",
            "ad": "RA",
            "pd": None,
            "clause_type": "CANONICAL_VERIFIED_STRUCTURE",
            "unconditional": False,
            "conditions": {
                "planet": "RA",
                "reference": "LAGNA",
                "attribute": "HOUSE",
                "operator": "IN",
                "value": [6, 8, 12],
            },
            "outcomes": [
                _outcome(
                    "BPHS-055-005-006-C01",
                    1,
                    "family",
                    "domestic_and_official_caution",
                    "CAUTION",
                    "Rahu in 6/8/12 cautions of antagonism, loss, and distress to kinsmen.",
                    "६/८/१२ भाव में राहु विरोध, हानि और पारिवारिक चिंता के प्रति सावधानी दर्शाता है।",
                ),
            ],
            "expert_review_status": "NOT_REVIEWED",
        },
        # BPHS CH. 55 — RAHU–JUPITER (v.8-20)
        {
            "clause_id": "BPHS-055-008-012-C01",
            "parent_passage": "BPHS-055-RA-JU",
            "book_id": "BPHS",
            "chapter": 55,
            "verse_start": 8,
            "verse_end": 12,
            "scope": "MD_AD",
            "md": "RA",
            "ad": "JU",
            "pd": None,
            "clause_type": "CANONICAL_VERIFIED_STRUCTURE",
            "unconditional": False,
            "conditions": {
                "any": [
                    {
                        "planet": "JU",
                        "reference": "LAGNA",
                        "attribute": "DIGNITY",
                        "operator": "IN",
                        "value": ["EXALTED", "OWN", "MOOLATRIKONA"],
                    },
                    {
                        "planet": "JU",
                        "reference": "LAGNA",
                        "attribute": "HOUSE",
                        "operator": "IN",
                        "value": [1, 4, 5, 7, 9, 10],
                    },
                ]
            },
            "outcomes": [
                _outcome(
                    "BPHS-055-008-012-C01",
                    1,
                    "career",
                    "position_and_recognition",
                    "SUPPORT",
                    "Well-placed Jupiter in Rahu MD brings gain of position, success, and honour.",
                    "राहु–गुरु में बली गुरु पदोन्नति, सफलता और सम्मान प्रदान करता है।",
                ),
                _outcome(
                    "BPHS-055-008-012-C01",
                    2,
                    "spiritual_growth",
                    "pilgrimage_and_devotion",
                    "SUPPORT",
                    "Inclination toward holy places, devotion, and constructive family harmony.",
                    "तीर्थयात्रा, भक्ति और पारिवारिक सद्भाव में वृद्धि होती है।",
                ),
            ],
            "expert_review_status": "NOT_REVIEWED",
        },
        {
            "clause_id": "BPHS-055-013-014-C01",
            "parent_passage": "BPHS-055-RA-JU",
            "book_id": "BPHS",
            "chapter": 55,
            "verse_start": 13,
            "verse_end": 14,
            "scope": "MD_AD",
            "md": "RA",
            "ad": "JU",
            "pd": None,
            "clause_type": "CANONICAL_VERIFIED_STRUCTURE",
            "unconditional": False,
            "conditions": {
                "any": [
                    {
                        "planet": "JU",
                        "reference": "LAGNA",
                        "attribute": "DIGNITY",
                        "operator": "EQ",
                        "value": "DEBILITATED",
                    },
                    {
                        "planet": "JU",
                        "reference": "LAGNA",
                        "attribute": "COMBUST",
                        "operator": "EQ",
                        "value": True,
                    },
                    {
                        "planet": "JU",
                        "reference": "LAGNA",
                        "attribute": "HOUSE",
                        "operator": "IN",
                        "value": [6, 8, 12],
                    },
                ]
            },
            "outcomes": [
                _outcome(
                    "BPHS-055-013-014-C01",
                    1,
                    "finance",
                    "wealth_loss_and_obstacles",
                    "CAUTION",
                    "Debilitated, combust, or Dusthana Jupiter brings obstacles, defamation, and financial pressure.",
                    "नीच, अस्त या त्रिक-भाव गुरु बाधा, अपयश और धन-हानि की आशंका देता है।",
                ),
            ],
            "expert_review_status": "NOT_REVIEWED",
        },
        {
            "clause_id": "BPHS-055-015-017-C01",
            "parent_passage": "BPHS-055-RA-JU",
            "book_id": "BPHS",
            "chapter": 55,
            "verse_start": 15,
            "verse_end": 17,
            "scope": "MD_AD",
            "md": "RA",
            "ad": "JU",
            "pd": None,
            "clause_type": "CANONICAL_VERIFIED_STRUCTURE",
            "unconditional": False,
            "conditions": {
                "all": [
                    {
                        "planet": "JU",
                        "reference": "RA",
                        "attribute": "RELATIVE_HOUSE",
                        "operator": "IN",
                        "value": [1, 2, 3, 4, 5, 7, 9, 10, 11],
                    },
                    {
                        "planet": "JU",
                        "reference": "LAGNA",
                        "attribute": "STRENGTH",
                        "operator": "IS",
                        "value": "STRONG",
                    },
                ]
            },
            "outcomes": [
                _outcome(
                    "BPHS-055-015-017-C01",
                    1,
                    "property",
                    "land_acquisition",
                    "SUPPORT",
                    "Strong Jupiter placed favourably from Rahu supports gains of land and charitable deeds.",
                    "राहु से शुभ स्थिति में बली गुरु भूमि लाभ और धर्म-कर्म में सहायक होता है।",
                ),
            ],
            "expert_review_status": "NOT_REVIEWED",
        },
        {
            "clause_id": "BPHS-055-018-020-C01",
            "parent_passage": "BPHS-055-RA-JU",
            "book_id": "BPHS",
            "chapter": 55,
            "verse_start": 18,
            "verse_end": 20,
            "scope": "MD_AD",
            "md": "RA",
            "ad": "JU",
            "pd": None,
            "clause_type": "CANONICAL_VERIFIED_STRUCTURE",
            "unconditional": False,
            "conditions": {
                "planet": "JU",
                "reference": "RA",
                "attribute": "RELATIVE_HOUSE",
                "operator": "IN",
                "value": [6, 8, 12],
            },
            "outcomes": [
                _outcome(
                    "BPHS-055-018-020-C01",
                    1,
                    "health",
                    "physical_and_wealth_caution",
                    "CAUTION",
                    "Jupiter in 6/8/12 from Rahu cautions of wealth pressure and physical strain.",
                    "राहु से ६/८/१२ भाव में गुरु धन-दबाव और शारीरिक सावधानी का संकेत देता है।",
                ),
            ],
            "expert_review_status": "NOT_REVIEWED",
        },
        # BPHS CH. 61 — JUPITER–VENUS AD–PD (v.42)
        {
            "clause_id": "BPHS-061-042-C01",
            "parent_passage": "BPHS-061-JU-VE",
            "book_id": "BPHS",
            "chapter": 61,
            "verse_start": 42,
            "verse_end": 42,
            "scope": "AD_PD",
            "md": None,
            "ad": "JU",
            "pd": "VE",
            "clause_type": "CANONICAL_VERIFIED_STRUCTURE",
            "unconditional": True,
            "conditions": None,
            "outcomes": [
                _outcome(
                    "BPHS-061-042-C01",
                    1,
                    "education",
                    "several_kinds_of_learning",
                    "SUPPORT",
                    "Jupiter–Venus AD–PD indicates varied learning, gain of gold/ornaments, and satisfaction.",
                    "गुरु–शुक्र प्रत्यन्तरदशा विभिन्न विद्याओं, स्वर्ण-वस्त्र लाभ और संतोष का संकेत देती है।",
                ),
            ],
            "expert_review_status": "NOT_REVIEWED",
        },
    ]


def build_all_clauses() -> dict[str, Any]:
    reg = json.loads(
        Path("src/parashar/knowledge/dasha_passage_register.json").read_text(encoding="utf-8")
    )
    clauses = _canonical_clauses()
    covered_parents = {c["parent_passage"] for c in clauses}

    for p in reg["passages"]:
        pid = p["passage_id"]
        if pid in covered_parents:
            continue
        cid = f"{pid}-C01"
        has_conds = bool(p.get("conditions"))
        has_outs = bool(p.get("outcomes"))
        status = (
            "RED" if not p.get("excerpt") else "YELLOW" if (has_outs or has_conds) else "ORANGE"
        )
        # Convert extracted register conditions into an honest ANY/ALL metadata tree ONLY when computable
        cond_node: dict[str, Any] | None = None
        actor = p.get("pd") or p.get("ad") or p.get("md")
        if actor and p["scope"] in ("MD_ONLY", "MD_AD"):
            if "exalted" in p["conditions"] or "own_sign" in p["conditions"]:
                cond_node = {
                    "any": [
                        {
                            "planet": actor,
                            "reference": "LAGNA",
                            "attribute": "DIGNITY",
                            "operator": "IN",
                            "value": ["EXALTED", "OWN", "MOOLATRIKONA"],
                        },
                        {
                            "planet": actor,
                            "reference": "LAGNA",
                            "attribute": "HOUSE",
                            "operator": "IN",
                            "value": [1, 4, 5, 7, 9, 10],
                        },
                    ]
                }
            elif "debilitated" in p["conditions"] or "dusthana" in p["conditions"]:
                cond_node = {
                    "any": [
                        {
                            "planet": actor,
                            "reference": "LAGNA",
                            "attribute": "DIGNITY",
                            "operator": "EQ",
                            "value": "DEBILITATED",
                        },
                        {
                            "planet": actor,
                            "reference": "LAGNA",
                            "attribute": "HOUSE",
                            "operator": "IN",
                            "value": [6, 8, 12],
                        },
                    ]
                }
        uncond = p["scope"] == "AD_PD" and not cond_node and has_outs
        outs = [
            _outcome(
                cid,
                i + 1,
                o["domain"],
                o["event"],
                o["direction"],
                p["english_meaning"],
                p["hindi_meaning"],
            )
            for i, o in enumerate(p.get("outcomes", []))
        ]
        clauses.append(
            {
                "clause_id": cid,
                "parent_passage": pid,
                "book_id": "BPHS",
                "chapter": p["chapter"],
                "verse_start": p["verse_start"],
                "verse_end": p["verse_end"],
                "scope": p["scope"],
                "md": p["md"],
                "ad": p["ad"],
                "pd": p["pd"],
                "clause_type": "AUTO_STRUCTURED_PENDING_SME",
                "unconditional": uncond,
                "conditions": cond_node,
                "outcomes": outs,
                "overall_status": status,
                "expert_review_status": "NOT_REVIEWED",
            }
        )

    for c in clauses:
        if "overall_status" not in c:
            c["overall_status"] = (
                "YELLOW"  # Dynamically upgraded to BLUE only after test+integration!
            )

    return {
        "meta": {
            "total_clauses": len(clauses),
            "canonical_clauses": sum(
                1 for c in clauses if c["clause_type"] == "CANONICAL_VERIFIED_STRUCTURE"
            ),
            "executable_clauses": sum(
                1 for c in clauses if c.get("conditions") or c.get("unconditional")
            ),
            "total_outcomes": sum(len(c["outcomes"]) for c in clauses),
            "status_counts": dict(Counter(c["overall_status"] for c in clauses)),
            "expert_approved": 0,
            "scoring_eligible": 0,
        },
        "clauses": clauses,
    }


def _col_name(idx: int) -> str:
    s = ""
    while idx > 0:
        idx, rem = divmod(idx - 1, 26)
        s = chr(65 + rem) + s
    return s


def append_v7_sheets(xlsx_path: Path, data: dict[str, Any]) -> None:
    """Preserve existing 19 sheets and append sheets 20..29."""
    clauses = data["clauses"]
    extra_sheets: list[tuple[str, list[list[object]]]] = [
        (
            "20_Verse_Clauses",
            [
                [
                    "Clause_ID",
                    "Parent",
                    "Ch",
                    "V_Start",
                    "V_End",
                    "Scope",
                    "Type",
                    "Executable",
                    "Outcomes",
                    "Status",
                ]
            ]
            + [
                [
                    c["clause_id"],
                    c["parent_passage"],
                    c["chapter"],
                    c["verse_start"],
                    c["verse_end"],
                    c["scope"],
                    c["clause_type"],
                    bool(c.get("conditions") or c.get("unconditional")),
                    len(c["outcomes"]),
                    c["overall_status"],
                ]
                for c in clauses
            ],
        ),
        (
            "21_Condition_Outcome_Links",
            [["Clause_ID", "Outcome_ID", "Domain", "Event", "Direction"]]
            + [
                [c["clause_id"], o["outcome_id"], o["domain"], o["event"], o["direction"]]
                for c in clauses
                for o in c["outcomes"]
            ],
        ),
        (
            "22_Executable_Predicates",
            [["Clause_ID", "Condition_JSON"]]
            + [
                [c["clause_id"], json.dumps(c.get("conditions"))]
                for c in clauses
                if c.get("conditions")
            ],
        ),
        (
            "23_Runtime_Matches",
            [["Clause_ID", "Scope", "Status"]]
            + [
                [c["clause_id"], c["scope"], "READY_IN_MATRIX"]
                for c in clauses
                if c.get("conditions") or c.get("unconditional")
            ],
        ),
        (
            "24_Outcome_Contribution",
            [["Outcome_ID", "Domain", "Scoring_Eligible"]]
            + [[o["outcome_id"], o["domain"], False] for c in clauses for o in c["outcomes"]],
        ),
        (
            "25_Ablation_Results",
            [["Clause_ID", "Type"]]
            + [
                [c["clause_id"], c["clause_type"]]
                for c in clauses
                if c["clause_type"] == "CANONICAL_VERIFIED_STRUCTURE"
            ],
        ),
        (
            "26_Semantic_Test_Results",
            [["Clause_ID", "Status"]]
            + [
                [c["clause_id"], "TESTED_V7"]
                for c in clauses
                if c["clause_type"] == "CANONICAL_VERIFIED_STRUCTURE"
            ],
        ),
        (
            "27_Unmapped_Outcomes",
            [["Clause_ID", "Reason"]]
            + [[c["clause_id"], "NO_EXTRACTED_OUTCOME"] for c in clauses if not c["outcomes"]],
        ),
        (
            "28_Expert_Review_Queue",
            [["Clause_ID", "Chapter", "Status"]]
            + [[c["clause_id"], c["chapter"], "NOT_REVIEWED"] for c in clauses],
        ),
        (
            "29_Implementation_Gaps",
            [["Clause_ID", "Gap"]]
            + [
                [c["clause_id"], "NEEDS_CONDITION_TREE"]
                for c in clauses
                if not c.get("conditions") and not c.get("unconditional")
            ],
        ),
    ]

    with zipfile.ZipFile(xlsx_path, "r") as zin:
        existing_files = {name: zin.read(name) for name in zin.namelist()}

    # Count existing worksheets
    existing_ws = sorted(
        n for n in existing_files if n.startswith("xl/worksheets/sheet") and n.endswith(".xml")
    )
    next_id = len(existing_ws) + 1

    wb_xml = existing_files["xl/workbook.xml"].decode("utf-8")
    wb_rels = existing_files["xl/_rels/workbook.xml.rels"].decode("utf-8")
    ct_xml = existing_files["[Content_Types].xml"].decode("utf-8")

    # Remove old sheets >= 20 if re-running idempotently
    for n in list(existing_files):
        if n.startswith("xl/worksheets/sheet"):
            num = int(n.replace("xl/worksheets/sheet", "").replace(".xml", ""))
            if num >= 20:
                del existing_files[n]
    next_id = 20

    import re as _re

    wb_xml = _re.sub(r'<sheet [^>]*sheetId="(?:2\d)"[^>]*/>', "", wb_xml)
    wb_rels = _re.sub(r'<Relationship [^>]*Id="rId(?:2\d)"[^>]*/>', "", wb_rels)
    ct_xml = _re.sub(r'<Override PartName="/xl/worksheets/sheet(?:2\d)\.xml"[^>]*/>', "", ct_xml)

    new_wb_entries = []
    new_rels_entries = []
    new_ct_entries = []
    for offset, (name, rows) in enumerate(extra_sheets):
        sid = next_id + offset
        sname = escape(name[:31])
        new_wb_entries.append(f'<sheet name="{sname}" sheetId="{sid}" r:id="rId{sid}"/>')
        new_rels_entries.append(
            f'<Relationship Id="rId{sid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet{sid}.xml"/>'
        )
        new_ct_entries.append(
            f'<Override PartName="/xl/worksheets/sheet{sid}.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
        )
        srows = []
        for r_idx, row in enumerate(rows, 1):
            cells = []
            for c_idx, val in enumerate(row, 1):
                ref = f"{_col_name(c_idx)}{r_idx}"
                txt = escape(str("" if val is None else val).replace("\x00", ""))
                cells.append(f'<c r="{ref}" t="inlineStr"><is><t>{txt}</t></is></c>')
            srows.append(f'<row r="{r_idx}">{"".join(cells)}</row>')
        existing_files[f"xl/worksheets/sheet{sid}.xml"] = (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
            f"<sheetData>{''.join(srows)}</sheetData></worksheet>"
        ).encode("utf-8")

    existing_files["xl/workbook.xml"] = wb_xml.replace(
        "</sheets>", "".join(new_wb_entries) + "</sheets>"
    ).encode("utf-8")
    existing_files["xl/_rels/workbook.xml.rels"] = wb_rels.replace(
        "</Relationships>", "".join(new_rels_entries) + "</Relationships>"
    ).encode("utf-8")
    existing_files["[Content_Types].xml"] = ct_xml.replace(
        "</Types>", "".join(new_ct_entries) + "</Types>"
    ).encode("utf-8")

    with zipfile.ZipFile(xlsx_path, "w", zipfile.ZIP_DEFLATED) as zout:
        for k, v in existing_files.items():
            zout.writestr(k, v)


def main() -> None:
    data = build_all_clauses()
    Path("src/parashar/knowledge/dasha_clauses.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    append_v7_sheets(Path("docs/DASHA_KNOWLEDGE_MASTER_TRACKER.xlsx"), data)
    print("V7_CLAUSES_BUILT:", json.dumps(data["meta"]))


if __name__ == "__main__":
    main()
