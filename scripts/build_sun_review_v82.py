"""Recreate Sun review workbooks from the checked PDF, JSON and chart fixtures."""

import argparse
import json
from collections import Counter
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from parashar.knowledge.dasha_clause_evaluator import load_sun_classical_clauses
from scripts.sun_ablation_v82 import ROOT, audit
from scripts.sun_source_v82 import GROUPS, SHA, check

DEST = ROOT / "docs/v8"
FIELDS = {
    "HOUSE": "house_whole or distance from Lagna",
    "RELATIVE_HOUSE": "subject sign and Sun sign, inclusive distance",
    "DIGNITY": "dignity, sign and natural planetary relationships",
    "SIGN": "natal sign",
    "WANING": "Moon and Sun longitudes, directed elongation",
    "NAVAMSHA_SIGN": "d9_sign from navamsa_sign(longitude)",
    "AD_PHASE": "running_at and as_of_utc, equal AD thirds or first 2/12 of configured year",
    "CONJUNCTION": "same sign as any named candidate",
    "CONJUNCT_HOUSE_LORD": "Lagna, SIGN_LORD and same sign",
    "CONJUNCT_WITH_FUNCTIONAL_YOGAKARAKA": "functional_nature and same sign",
    "ASPECTED_BY_BENEFIC": "natural benefic full aspect",
    "ASPECTED_BY_MALEFIC": "natural malefic full aspect",
    "OWNS_HOUSE": "Lagna and whole-sign ownership",
    "STRENGTH": "shadbala_rupas and REQUIRED_SHADBALA_RUPAS",
}


def save(name, headers, rows):
    book = Workbook()
    sheet = book.active
    sheet.title = name.replace("_", " ").title()
    sheet.append(headers)
    for row in rows:
        sheet.append(row)
    sheet.freeze_panes = "C2"
    sheet.auto_filter.ref = sheet.dimensions
    for i, col in enumerate(sheet.columns, 1):
        width = min(68, max(14, max(len(str(cell.value)) for cell in col) + 3))
        sheet.column_dimensions[get_column_letter(i)].width = width
        for cell in col:
            header = cell.row == 1
            cell.font = Font(
                name="Calibri", size=11, bold=header, color="FFFFFF" if header else "12344A"
            )
            cell.fill = PatternFill(
                "solid", fgColor="164658" if header else "ECF6F4" if cell.row % 2 == 0 else "FFFFFF"
            )
            cell.alignment = Alignment(vertical="center", wrap_text=True)
            dim = sheet.row_dimensions[cell.row]
            dim.height = max(
                dim.height or 32, min(408, 18 * (2 + len(str(cell.value)) // int(width * 0.82)))
            )
    book.save(DEST / f"SUN_{name}.xlsx")


def leaves(node):
    if not node:
        return
    if "attribute" in node:
        yield node
    for key in ("all", "any"):
        for child in node.get(key, []):
            yield from leaves(child)


def source_rows(clauses):
    for ch, lo, hi, ad, page in GROUPS:
        group = [
            c for c in clauses if (c["chapter"], c["verse_start"], c["verse_end"]) == (ch, lo, hi)
        ]
        notes = sorted({a for c in group for a in c["ambiguities"]})
        if (ch, lo) == (52, 21):
            notes.append(
                "Ritual performance and any subsequent benefit cannot be inferred from a birth chart."
            )
        state = "BLOCKED" if not group else "PARTIAL" if notes else "IMPLEMENTED"
        for verse in range(lo, hi + 1):
            yield [
                ch,
                verse,
                "SU-" + ad,
                page,
                f"{lo}–{hi}",
                state,
                ", ".join(c["clause_id"] for c in group),
                " ".join(notes),
                "NOT_REVIEWED",
            ]


def generate():
    clauses = sorted(
        load_sun_classical_clauses(), key=lambda c: (c["chapter"], c["verse_start"], c["clause_id"])
    )
    measurements = audit()
    verses = list(source_rows(clauses))
    mapping, wiring, outcomes = [], [], []
    issues = {}
    for c in clauses:
        s = c["source"]
        cid = c["clause_id"]
        if c["ambiguities"]:
            issues.setdefault(" ".join(c["ambiguities"]), []).append(cid)
        mapping.append(
            [
                cid,
                c["parent_passage"],
                s["chapter"],
                s["verse_start"],
                s["verse_end"],
                c["source_notes"],
                json.dumps(c["conditions"], ensure_ascii=False),
                c["timing_notes"],
                ", ".join(o["outcome_id"] for o in c["outcomes"]),
                " ".join(c["ambiguities"]),
                (c.get("remedy") or {}).get("en", ""),
                s["url"],
            ]
        )
        for leaf in leaves(c["conditions"]):
            a = leaf["attribute"]
            wiring.append(
                [
                    cid,
                    leaf["condition_id"],
                    leaf["planet"],
                    a,
                    leaf.get("reference"),
                    leaf.get("house"),
                    leaf["operator"],
                    str(leaf["value"]),
                    FIELDS[a],
                    "UNKNOWN when decisive inputs absent",
                ]
            )
        for o in c["outcomes"]:
            outcomes.append(
                [
                    cid,
                    o["outcome_id"],
                    o["event"],
                    o["direction"],
                    o["domain"],
                    ", ".join(o["event_keys"]),
                    o["en"],
                    o["hi"],
                    o["expert_review_status"],
                    o["scoring_eligibility"],
                ]
            )
    save(
        "VERSE_MAPPING",
        [
            "Clause",
            "Passage",
            "Chapter",
            "First",
            "Last",
            "Interpretation",
            "Condition tree",
            "Timing",
            "Outcomes",
            "Review",
            "Traditional remedy metadata",
            "Edition URL",
        ],
        mapping,
    )
    save(
        "VERSE_DISPOSITION",
        [
            "Chapter",
            "Verse",
            "Period",
            "PDF start page",
            "Printed group",
            "Group status",
            "Linked clauses",
            "Open interpretation",
            "Expert review",
        ],
        verses,
    )
    save(
        "PREDICATE_WIRING",
        [
            "Clause",
            "Leaf",
            "Planet",
            "Predicate",
            "Reference",
            "Lord of house",
            "Operator",
            "Expected",
            "Runtime calculation",
            "Missing data",
        ],
        wiring,
    )
    save(
        "ATOMIC_OUTCOMES",
        [
            "Clause",
            "Outcome",
            "Meaning",
            "Direction",
            "Domain",
            "Events",
            "English",
            "Hindi",
            "Review",
            "Scoring",
        ],
        outcomes,
    )
    save(
        "RULE_ABLATION",
        [
            "Disabled clause",
            "Fixture Lagna",
            "Before",
            "After",
            "Removed outcomes",
            "Domain evidence removed",
            "Event evidence removed",
        ],
        [
            [
                m["id"],
                m["lagna"],
                m["before"],
                m["after"],
                ", ".join(m["removed"]),
                *[", ".join(f"{a} ({b})" for a, b in m[k]) for k in ("domains", "events")],
            ]
            for m in measurements
        ],
    )
    counts = Counter(v[5] for v in verses)
    for k in ("domains", "events"):
        counts[k] = len({oid for m in measurements for _, oid in m[k]})
    counts["contributing"] = len(
        {oid for m in measurements for k in ("domains", "events") for _, oid in m[k]}
    )
    counts["clauses"] = len(clauses)
    counts["outcomes"] = len(outcomes)
    counts["conditional"] = sum(not c["unconditional"] for c in clauses)
    counts["issues"] = len(issues)
    print(dict(counts))
    gaps = [
        "# Sun interpretation review",
        "",
        "The edition groups verses. Each number inherits its group’s disposition until a reviewer verifies individual boundaries. Equal thirds and two twelfths of a configured year are timing conventions. Traditional remedies are recorded as text. Their performance and efficacy cannot be inferred from chart facts, including Chapter 52 verses 21–22.",
        "",
    ]
    gaps.extend(f"- **{', '.join(ids)}** — {note}" for note, ids in issues.items())
    (DEST / "SUN_REMAINING_AMBIGUITIES.md").write_text("\n".join(gaps) + "\n")
    report = f"""# Sun Mahadasha engineering review

**PARTIALLY_COMPLETE** · [Santhanam BPHS edition]({clauses[0]["source"]["url"]}) · Chapter 47 verses 7–15 and Chapter 52 verses 1–73

The 28 numbered passages cover 82 verse numbers. Page 97 splits 4–6 across two lines. The printed groups determine the most precise available boundaries. Each verse number inherits its group's implementation status.

| Measurement | Count |
|---|---:|
| Verse numbers in implemented groups | {counts["IMPLEMENTED"]} |
| Verse numbers in partially implemented groups | {counts["PARTIAL"]} |
| Verse numbers without any implementation | {counts["BLOCKED"]} |
| Executable clauses | {len(clauses)} |
| Conditional clauses with positive, negative and missing fixtures | {counts["conditional"]} |
| Clauses individually disabled in tests | {len(measurements)} |
| Bilingual outcome records | {len(outcomes)} |
| Unique outcomes contributing domain or event evidence | {counts["contributing"]} |
| Of these, outcomes contributing event evidence | {counts["events"]} |
| Distinct clause review notes | {len(issues)} |
| Expert approved | 0 |
| Scoring eligible | 0 |

The ablation workbook compares active outcome counts in synthetic charts before and after removing one clause. Evidence changes do not establish predictive accuracy. General observations remain in the matrix. See [review notes](SUN_REMAINING_AMBIGUITIES.md) for unresolved scope, timing and strength issues.

Rebuild from the repository root with the project development dependencies, openpyxl, Poppler and the reviewed PDF (SHA-256 `{SHA}`).

```sh
PYTHONPATH=.:src python3 scripts/build_sun_classical_v82.py
PYTHONPATH=.:src python3 -m scripts.build_sun_review_v82 /path/to/bphs.pdf
pytest -q tests/test_sun*.py tests/test_classical_integration.py
```
"""
    (DEST / "V8_2_CEO_REPORT.md").write_text(report)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("pdf", type=Path)
    check(parser.parse_args().pdf)
    generate()
