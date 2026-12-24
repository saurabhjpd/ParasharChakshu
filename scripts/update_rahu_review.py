"""Refresh the Rahu review sheets from the classical rule files."""

import json
from pathlib import Path

from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs/v8"
RULES = ROOT / "src/parashar/knowledge/classical/rahu"


def refresh():
    mapping = load_workbook(DOCS / "RAHU_VERSE_MAPPING.xlsx")
    sheet = mapping.active
    rows = {r[3].value: r[0].row for r in sheet.iter_rows(min_row=2)}
    verses = {}
    for path in sorted(RULES.glob("rahu_*.json")):
        for c in json.loads(path.read_text())["clauses"]:
            cid = c["clause_id"]
            source = c["source"]
            start, end = source["verse_start"], source["verse_end"]
            for v in range(start, end + 1):
                verses.setdefault((source["chapter"], v), []).append(c)
            if not cid.startswith("RA-KE-") and cid != "RA-SU-C05":
                continue
            row = rows.get(cid, sheet.max_row + 1)
            values = [
                str(source["chapter"]),
                str(start) if start == end else f"{start}-{end}",
                cid[:5],
                cid,
                c["source_notes"],
                "LAGNA" if not c["unconditional"] else "Period",
                "Calculated planetary facts via judgement_planets()"
                if not c["unconditional"]
                else "Active MD/AD",
                json.dumps(c["conditions"]),
                ", ".join(o["outcome_id"] for o in c["outcomes"]),
                " ".join(o["en"] for o in c["outcomes"]),
                "",
                str(path.relative_to(ROOT)),
                "tests/test_rahu_classical_v81.py, tests/test_v811_defect_corrections.py",
                " ".join(c["ambiguities"]) if cid != "RA-KE-C04" else "Ketu strength unavailable",
            ]
            for col, value in enumerate(values, 1):
                sheet.cell(row, col).value = value
    mapping.save(DOCS / "RAHU_VERSE_MAPPING.xlsx")
    disposition = load_workbook(DOCS / "RAHU_VERSE_DISPOSITION.xlsx")
    for chapter, verse, ids, state, note in disposition.active.iter_rows(min_row=2):
        group = verses.get((int(chapter.value), int(verse.value)), [])
        if not group:
            continue
        ids.value = ", ".join(c["clause_id"] for c in group)
        issues = [a for c in group for a in c["ambiguities"]]
        if "RA-KE-C04" in ids.value:
            issues.append("No canonical Ketu strength threshold. Weakness remains UNKNOWN.")
        if issues:
            state.value = "PARTIALLY_IMPLEMENTED"
            note.value = " ".join(issues)
        elif "RA-SU-C05" in ids.value:
            state.value = "IMPLEMENTED"
            note.value = "Lord conjunction or aspect. Expert review pending."
        elif "RA-KE-" in ids.value:
            note.value = (
                "Includes eighth-lord conjunction in combined verses 40–41. Expert review pending."
            )
    disposition.save(DOCS / "RAHU_VERSE_DISPOSITION.xlsx")
    wiring = load_workbook(DOCS / "RAHU_PREDICATE_WIRING.xlsx")
    if "CONJUNCT_HOUSE_LORD" not in {r[0] for r in wiring.active.values}:
        wiring.active.append(
            [
                "CONJUNCT_HOUSE_LORD",
                "Whole-sign lord and conjunction",
                "SIGN_LORD",
                "lagna_sign, sign",
                "house, lagna_sign, sign",
                "YES",
                "YES",
                "UNKNOWN",
                "test_rahu_classical_v81.py",
            ]
        )
    if "ASPECTED_BY_HOUSE_LORD" not in {r[0] for r in wiring.active.values}:
        wiring.active.append(
            [
                "ASPECTED_BY_HOUSE_LORD",
                "Full aspect by lord",
                "SIGN_LORD, _parashari_full_aspect",
                "lagna_sign, sign",
                "house, sign",
                "YES",
                "YES",
                "UNKNOWN",
                "test_rahu_classical_v81.py",
            ]
        )
    for row in wiring.active.iter_rows(min_row=2):
        if row[0].value in {
            "CONJUNCTION",
            "BENEFIC_INFLUENCE",
            "CONJUNCT_WITH_FUNCTIONAL_YOGAKARAKA",
            "ASPECTED_BY_MALEFIC",
            "ASPECTED_BY_BENEFIC",
        }:
            row[7].value = "UNKNOWN if incomplete unless a known influence settles the result"
    wiring.save(DOCS / "RAHU_PREDICATE_WIRING.xlsx")


if __name__ == "__main__":
    refresh()
