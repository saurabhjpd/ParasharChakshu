"""Local-year Vimshottari windows and research-only event activation heuristics."""

from datetime import UTC, datetime, timedelta
from fractions import Fraction
from math import ceil
from typing import Any
from zoneinfo import ZoneInfo

from parashar.astrocore.annual_timing import offset
from parashar.astrocore.dasha import sookshma_periods
from parashar.astrocore.kundali import Kundali
from parashar.astrocore.vargas import whole_sign_house
from parashar.contracts.panchang import whole_sign_lordships

EVENT_HOUSES = {
    "FIRST_MARRIAGE": (2, 7, 11),
    "FIRST_LIVE_CHILD": (2, 5, 11),
    "EMPLOYMENT": (2, 6, 10, 11),
    "JOB_CHANGE": (3, 10, 12),
}


def period_windows(chart: Kundali, year: int, zone: str) -> list[dict[str, Any]]:
    """Clip to life and the supplied tree; never extrapolate missing periods."""
    tz = ZoneInfo(zone)
    birth = chart.birth_utc.astimezone(UTC)
    lo = max(Fraction(0), offset(datetime(year, 1, 1, tzinfo=tz), birth))
    hi = offset(datetime(year + 1, 1, 1, tzinfo=tz), birth)
    if hi <= lo:
        return []

    def instant(t: Fraction) -> datetime:
        return birth + timedelta(microseconds=ceil(t * 1_000_000))

    out = []
    for md in chart.dasha.maha:
        if md.end <= lo or md.start >= hi:
            continue
        for ad in md.children:
            if ad.end <= lo or ad.start >= hi:
                continue
            for pd in ad.children:
                if pd.end <= lo or pd.start >= hi:
                    continue
                for sd in sookshma_periods(pd):
                    left, right = max(lo, sd.start), min(hi, sd.end)
                    if left >= right:
                        continue
                    m, a, p, s = sd.lords
                    out.append(
                        {
                            "start": instant(left),
                            "end": instant(right),
                            "md": m,
                            "ad": a,
                            "pd": p,
                            "sd": s,
                        }
                    )
    return out


def period_evidence(chart: Kundali, window: dict[str, Any], event: str) -> dict[str, list[str]]:
    """One signal per level. Capacity warnings qualify only an activated lord."""
    targets = EVENT_HOUSES[event]
    result: dict[str, list[str]] = {"support": [], "caution": [], "unknown": []}
    lagna = chart.lagna.get("sign")
    if not isinstance(lagna, int) or lagna not in range(1, 13):
        result["unknown"].append("D1:LAGNA")
        return result
    owners = whole_sign_lordships(lagna)
    planets = {p["id"]: p for p in chart.planets}
    for level in ("md", "ad", "pd", "sd"):
        lord = window.get(level)
        planet = planets.get(lord)
        prefix = f"{level.upper()}:{lord}"
        if not isinstance(lord, str) or not planet or planet.get("sign") not in range(1, 13):
            result["unknown"].append(prefix + ":D1")
            continue
        house = whole_sign_house(planet["sign"], lagna)
        links = [f"L{h}" for h in owners.get(lord, []) if h in targets]
        if house in targets:
            links.append(f"H{house}")
        if not links:
            continue
        result["support"].append(prefix + ":" + ("+".join(links)))
        if planet.get("combust") is True:
            result["caution"].append(prefix + ":COMBUST")
        if planet.get("dignity") == "DEBILITATED" and planet.get("neecha_bhanga") is not True:
            result["caution"].append(prefix + ":DEBILITATED")
    return result
