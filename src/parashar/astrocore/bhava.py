"""Bhava Chalit with the Sripati method (FR-308, FR-354). Pure longitude arithmetic."""

from __future__ import annotations

from parashar.astrocore.charts import Chart, HouseCell
from parashar.astrocore.positions import classify


def _arc(a: float, b: float) -> float:
    return (b - a) % 360.0


def sripati_madhyas(asc: float, mc: float) -> list[float]:
    """Bhava madhya (centre) longitudes for houses 1..12.

    H1 = Ascendant, H10 = MC, H4 = IC, H7 = descendant; the arcs between them are trisected.
    """
    ic = (mc + 180.0) % 360.0
    desc = (asc + 180.0) % 360.0
    m = [0.0] * 12
    m[0], m[9], m[3], m[6] = asc, mc, ic, desc
    for start, first in ((mc, 10), (asc, 1), (ic, 4), (desc, 7)):
        end = {10: asc, 1: ic, 4: desc, 7: mc}[first]
        third = _arc(start, end) / 3.0
        m[(first) % 12] = (start + third) % 360.0
        m[(first + 1) % 12] = (start + 2 * third) % 360.0
    return m


def bhava_starts(madhyas: list[float]) -> list[float]:
    """Start (sandhi) of each house: angular midpoint between previous and own madhya."""
    out = []
    for h in range(12):
        prev = madhyas[h - 1]
        out.append((prev + _arc(prev, madhyas[h]) / 2.0) % 360.0)
    return out


def chalit_house(longitude: float, madhyas: list[float]) -> int:
    starts = bhava_starts(madhyas)
    for h in range(12):
        nxt = starts[(h + 1) % 12]
        if _arc(starts[h], longitude % 360.0) < _arc(starts[h], nxt):
            return h + 1
    return 12  # numerical edge: unreachable for valid input


def build_chalit(madhyas: list[float], planet_lons: dict[str, float]) -> Chart:
    cells = []
    for h in range(1, 13):
        planets = tuple(
            sorted(p for p, lon in planet_lons.items() if chalit_house(lon, madhyas) == h)
        )
        cells.append(HouseCell(h, classify(madhyas[h - 1]).sign, planets))
    return Chart("CHALIT", tuple(cells))
