"""D1, Chandra and D9 chart structures (FR-351..FR-353). Language-neutral facts only."""

from __future__ import annotations

from dataclasses import dataclass, field

from parashar.astrocore.positions import classify
from parashar.astrocore.vargas import navamsa_sign, varga_sign, whole_sign_house


@dataclass(frozen=True)
class HouseCell:
    house: int
    rashi: int  # 1..12 printed in the cell
    planets: tuple[str, ...] = ()  # planet ids (e.g. "JU"); "AS" denotes the Lagna


@dataclass(frozen=True)
class Chart:
    kind: str
    cells: tuple[HouseCell, ...] = field(default_factory=tuple)


def _build(kind: str, ref_sign: int, signs: dict[str, int]) -> Chart:
    cells = []
    for house in range(1, 13):
        rashi = (ref_sign + house - 2) % 12 + 1
        planets = tuple(
            sorted(p for p, s in signs.items() if whole_sign_house(s, ref_sign) == house)
        )
        cells.append(HouseCell(house, rashi, planets))
    return Chart(kind, tuple(cells))


def build_d1(asc_lon: float, planet_lons: dict[str, float]) -> Chart:
    lagna = classify(asc_lon).sign
    signs = {p: classify(lon).sign for p, lon in planet_lons.items()}
    signs["AS"] = lagna
    return _build("D1", lagna, signs)


def build_chandra(planet_lons: dict[str, float]) -> Chart:
    moon = classify(planet_lons["MO"]).sign
    signs = {p: classify(lon).sign for p, lon in planet_lons.items()}
    return _build("CHANDRA", moon, signs)


def build_d9(asc_lon: float, planet_lons: dict[str, float]) -> Chart:
    lagna = navamsa_sign(asc_lon)
    signs = {p: navamsa_sign(lon) for p, lon in planet_lons.items()}
    signs["AS"] = lagna
    return _build("D9", lagna, signs)


def build_varga(division: int, asc_lon: float, planet_lons: dict[str, float]) -> Chart:
    """Build any Shodashvarga chart (D2, D3, D4, D7, D9, D10, D12, D24, D60)."""
    lagna = varga_sign(asc_lon, division)
    signs = {p: varga_sign(lon, division) for p, lon in planet_lons.items()}
    signs["AS"] = lagna
    return _build(f"D{division}", lagna, signs)
