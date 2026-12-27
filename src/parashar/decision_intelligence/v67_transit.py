"""V67 research-only transit confirmation. Event filters are experimental.

Use the predictor's seven-body Vedha and BAV/SAV criteria independently
so neither a favourable transit nor a bindu count guarantees an event.
"""

from datetime import datetime
from functools import lru_cache
from typing import Any

from parashar.astrocore.evidence import parashari_aspect_strength
from parashar.astrocore.gochara import gochara_house, vedha_check
from parashar.astrocore.kundali import Kundali
from parashar.astrocore.strength import GRAHAS_7, ashtakavarga
from parashar.contracts.ports import EphemerisConfig, EphemerisPort
from parashar.timeephem.timeconv import julian_day_ut

_TARGETS = {
    "FIRST_MARRIAGE": (("JU", "VE"), (2, 7, 11)),
    "FIRST_LIVE_CHILD": (("JU",), (2, 5, 11)),
    "EMPLOYMENT": (("SU", "SA"), (2, 6, 10, 11)),
    "JOB_CHANGE": (("SA", "MA"), (3, 10, 12)),
}


def transit_positions(
    eph: EphemerisPort, cfg: EphemerisConfig, instants: list[datetime]
) -> list[dict[str, float]]:
    if not instants:
        return []
    if any(t.utcoffset() is None for t in instants):
        raise ValueError("Transit times require an explicit zone")
    rows = eph.longitudes([float(julian_day_ut(t)) for t in instants], cfg, GRAHAS_7)
    if any(len(rows.get(p, [])) != len(instants) for p in GRAHAS_7):
        raise ValueError("Incomplete transit vector")
    return [{p: float(rows[p][i]) for p in GRAHAS_7} for i in range(len(instants))]


@lru_cache(maxsize=128)
def _bindus(asc: int, signs: tuple[int, ...]) -> dict[str, Any]:
    return ashtakavarga(asc, dict(zip(GRAHAS_7, signs, strict=True)))


def transit_evidence(
    chart: Kundali, pred: dict[str, Any], event: str, positions: dict[str, float]
) -> dict[str, Any]:
    """One directional entry per contacting planet per layer. Mixed bindus stay neutral."""
    grahas, targets = _TARGETS[event]
    av: dict[str, list[str]] = {"support": [], "caution": [], "unknown": []}
    out: dict[str, Any] = {"support": [], "caution": [], "unknown": [], "ashtakavarga": av}
    asc = chart.lagna.get("sign")
    natal = {p["id"]: p["sign"] for p in chart.planets if p.get("sign") in range(1, 13)}
    signs = {
        p: int(positions[p] // 30) + 1
        for p in GRAHAS_7
        if positions.get(p) is not None and 0 <= positions[p] < 360
    }
    if asc is None or asc not in range(1, 13) or len(signs) != len(GRAHAS_7):
        out["unknown"].append("MISSING_LAGNA_OR_TRANSITS")
        av["unknown"].append("MISSING_LAGNA_OR_TRANSITS")
        return out
    vedha = vedha_check(signs, natal["MO"]) if "MO" in natal else {}
    if not vedha:
        out["unknown"].append("MISSING_NATAL_MOON")
    ak = None
    if all(p in natal for p in GRAHAS_7):
        ak = _bindus(asc, tuple(natal[p] for p in GRAHAS_7))
    else:
        av["unknown"].append("INCOMPLETE_NATAL_SIGNS")
    for p in grahas:
        house = gochara_house(signs[p], asc)
        contacts = [
            str(h) for h in targets if house == h or parashari_aspect_strength(p, house, h) == 1
        ]
        if not contacts:
            continue
        tag = f"{p}_H{house}_CONTACT_{'_'.join(contacts)}"
        if vedha:
            v = vedha[p]
            if v["effective_benefic"]:
                out["support"].append(f"{tag}_MOON_H{v['house_from_moon']}")
            elif v["obstructed_by"]:
                out["caution"].append(f"{tag}_VEDHA_{'_'.join(v['obstructed_by'])}")
        if ak:
            idx = signs[p] - 1
            bav, sav = ak["bav"][p][idx], ak["sav"][idx]
            label = f"{p}_SIGN_{idx + 1}_BAV_{bav}_SAV_{sav}"
            if bav >= 4 and sav >= 28:
                av["support"].append(label)
            elif bav < 4 and sav < 28:
                av["caution"].append(label)
    return out
