"""Run with PYTHONPATH=src and openpyxl installed to rebuild the review workbook."""

from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from parashar.astrocore.strength import functional_nature
from parashar.contracts.zodiac import PLANETS, SIGNS
from parashar.knowledge.dasha_phala import BPHS_EDITION, iter_dasha_lagna_matrix

OUT = Path(__file__).resolve().parents[1] / "docs" / "Dasha-Lagna-8748.xlsx"


def main() -> None:
    book = Workbook()
    ws = book.active
    ws.title = "Dasha × Lagna"
    ws.append(
        [
            "Scenario",
            "MD",
            "AD",
            "PD",
            "Lagna",
            "MD houses",
            "AD houses",
            "PD houses",
            "MD role",
            "AD role",
            "PD role",
            "MD–AD rules",
            "PD rules",
            "Direct triple",
            "BPHS MD–AD",
            "BPHS AD–PD",
        ]
    )
    pairs = book.create_sheet("Period references")
    pairs.append(
        [
            "First lord",
            "Second lord",
            "As MD–AD",
            "As AD–PD",
            "MD–AD rule source",
            "Read before use",
        ]
    )
    roles = {s: functional_nature(s) for s in range(1, 13)}

    def label(pid):
        return " · ".join(PLANETS[pid][:2])

    for r in iter_dasha_lagna_matrix():
        lords = [r[level] for level in ("md", "ad", "pd")]
        asc = r["lagna"]
        houses = [", ".join(map(str, r["lordships"].get(pid, ()))) or "Unassigned" for pid in lords]
        nature = [roles[asc].get(pid, {}).get("role", "Unassigned").title() for pid in lords]
        md_ref = f"Ch {r['md_ad_chapter']} · v {r['md_ad_verse']}"
        pd_ref = f"Ch {r['ad_pd_chapter']} · v {r['ad_pd_verse']}"
        source = "Unverified text" if r["md_ad_source"] == "BOOK_PASSAGE_UNVERIFIED" else "Derived"
        ws.append(
            [
                r["scenario_id"],
                *map(label, lords),
                " · ".join(SIGNS[asc - 1]),
                *houses,
                *nature,
                source,
                "Derived",
                "No",
                md_ref,
                pd_ref,
            ]
        )
        if asc == 1 and r["md"] == "SU":
            a, b = lords[1:]
            pair = next(iter_dasha_lagna_matrix(md=a, ad=b, pd=b, lagna=1))
            pairs.append(
                [
                    label(a),
                    label(b),
                    f"Ch {pair['md_ad_chapter']} · v {pair['md_ad_verse']}",
                    pd_ref,
                    "Unverified text"
                    if pair["md_ad_source"] == "BOOK_PASSAGE_UNVERIFIED"
                    else "Derived",
                    "Reference only",
                ]
            )
    guide = book.create_sheet("Guide")
    guide.append(["ParasharChakshu", "Vimshottari Dasha • Research matrix"])
    for key, value in [
        (
            "Scope",
            "729 MD–AD–PD paths × 12 Lagnas. Each row describes a possible configuration. No event scores are assigned.",
        ),
        (
            "How to read",
            "Filter by Mahadasha, Antardasha, Pratyantardasha and Lagna. Read the houses and roles for each period lord.",
        ),
        (
            "House ownership",
            "Whole-sign houses from Lagna. Rahu and Ketu have no assigned house ownership in this convention.",
        ),
        (
            "Functional role",
            "Uses the app’s existing Lagna-based classification. Chart-specific dignity, strengths and aspects require a calculated Kundali.",
        ),
        (
            "MD–AD",
            "Rahu–Rahu and Rahu–Jupiter use an unverified Hindi excerpt. The remaining 79 pairs use derived principles.",
        ),
        (
            "AD–PD",
            "All PD readings use derived rules. An AD–PD verse does not establish an explicit MD–AD–PD prediction.",
        ),
        (
            "BPHS references",
            "Representative chapter and verse in the linked edition. Review surrounding conditions and exceptions before use. No expert sign-off.",
        ),
        ("Reference edition", BPHS_EDITION),
    ]:
        guide.append([key, value])
    guide["B9"].hyperlink = BPHS_EDITION
    guide["B9"].style = "Hyperlink"
    for sheet, widths in [
        (ws, [22, 21, 21, 21, 23, 15, 15, 15, 18, 18, 18, 22, 15, 17, 18, 18]),
        (pairs, [23, 23, 20, 20, 26, 24]),
        (guide, [26, 88]),
    ]:
        sheet.freeze_panes = "B2"
        sheet.sheet_view.showGridLines = False
        sheet.sheet_view.zoomScale = 85
        if sheet != guide:
            sheet.auto_filter.ref = sheet.dimensions
        for i, w in enumerate(widths, 1):
            sheet.column_dimensions[get_column_letter(i)].width = w
        for i, row in enumerate(sheet.rows, 1):
            sheet.row_dimensions[i].height = 30 if i == 1 else 45 if sheet == guide else 21
            for cell in row:
                if i == 1:
                    cell.fill = PatternFill("solid", fgColor="173659")
                    cell.font = Font(bold=True, color="FFFFFF")
                elif cell.value == "Unverified text":
                    cell.fill = PatternFill("solid", fgColor="FFE6B8")
                elif not i % 2:
                    cell.fill = PatternFill("solid", fgColor="ECF6F6")
                cell.alignment = Alignment(vertical="center", wrap_text=sheet == guide)
    book.save(OUT)
    check = load_workbook(OUT, read_only=True)
    assert [sheet.max_row for sheet in check] == [8749, 82, 9]
    check.close()


if __name__ == "__main__":
    main()
