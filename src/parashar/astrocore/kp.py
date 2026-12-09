"""Krishnamurti Paddhati (KP) Star Lord, Sub-Lord, Sub-Sub-Lord, and 4-Step Significators."""

from __future__ import annotations

from typing import Any

from parashar.contracts.panchang import SIGN_LORD
from parashar.contracts.zodiac import DASHA_ORDER, DASHA_YEARS, NAKSHATRAS

_NAK_SPAN = 360.0 / 27.0  # 13°20' = 13.333333...°


def kp_lords_for_longitude(longitude: float) -> dict[str, Any]:
    """Compute KP Sign Lord, Star (Nakshatra) Lord, Sub-Lord, and Sub-Sub-Lord."""
    lon = longitude % 360.0
    sign = int(lon // 30.0) + 1
    sign_lord = SIGN_LORD[sign - 1]

    nak_idx = min(26, int(lon // _NAK_SPAN))
    nak_lord = DASHA_ORDER[nak_idx % 9]
    nak_rem = lon - nak_idx * _NAK_SPAN

    # Sub-Lord division inside the Nakshatra (proportional to Vimshottari years / 120)
    start_i = DASHA_ORDER.index(nak_lord)
    sub_lord = nak_lord
    sub_start = 0.0
    sub_span = _NAK_SPAN
    acc = 0.0
    for k in range(9):
        ld = DASHA_ORDER[(start_i + k) % 9]
        span = _NAK_SPAN * (DASHA_YEARS[ld] / 120.0)
        if nak_rem <= acc + span + 1e-9 or k == 8:
            sub_lord = ld
            sub_start = acc
            sub_span = span
            break
        acc += span

    # Sub-Sub-Lord (Pratyantar) inside the Sub-Lord span
    sub_rem = max(0.0, nak_rem - sub_start)
    ss_start_i = DASHA_ORDER.index(sub_lord)
    sub_sub_lord = sub_lord
    acc2 = 0.0
    for k in range(9):
        ld2 = DASHA_ORDER[(ss_start_i + k) % 9]
        span2 = sub_span * (DASHA_YEARS[ld2] / 120.0)
        if sub_rem <= acc2 + span2 + 1e-9 or k == 8:
            sub_sub_lord = ld2
            break
        acc2 += span2

    return {
        "longitude": round(lon, 4),
        "sign": sign,
        "nakshatra": nak_idx + 1,
        "nakshatra_name": NAKSHATRAS[nak_idx][0],
        "sign_lord": sign_lord,
        "star_lord": nak_lord,
        "sub_lord": sub_lord,
        "sub_sub_lord": sub_sub_lord,
    }


def kp_table(
    planets: list[dict[str, Any]],
    asc_lon: float,
    cusps_lon: list[float] | None = None,
) -> dict[str, Any]:
    """Compute KP planet sub-lord table, 12 cuspal sub-lords, and 4-step house significators."""
    planet_rows: list[dict[str, Any]] = []
    p_star_lord: dict[str, str] = {}
    occ_house: dict[int, list[str]] = {h: [] for h in range(1, 13)}
    asc_sign = int((asc_lon % 360.0) // 30.0) + 1

    for p in planets:
        pid = str(p["id"])
        info = kp_lords_for_longitude(float(p["longitude"]))
        h = int(p.get("house_whole") or ((int(p["sign"]) - asc_sign) % 12 + 1))
        occ_house[h].append(pid)
        p_star_lord[pid] = str(info["star_lord"])
        planet_rows.append({"id": pid, "house": h, **info})

    if cusps_lon and len(cusps_lon) == 12:
        cusp_lons = cusps_lon
    else:
        cusp_lons = [(asc_lon + i * 30.0) % 360.0 for i in range(12)]

    cusp_rows: list[dict[str, Any]] = []
    significators: dict[int, list[str]] = {}
    for h_idx, c_lon in enumerate(cusp_lons, start=1):
        c_info = kp_lords_for_longitude(c_lon)
        cusp_rows.append({"house": h_idx, **c_info})

        # 4-step KP Significators (Level 1..4)
        occ = occ_house[h_idx]
        lord = str(c_info["sign_lord"])
        l1 = [pid for pid, sl in p_star_lord.items() if sl in occ]
        l2 = list(occ)
        l3 = [pid for pid, sl in p_star_lord.items() if sl == lord]
        l4 = [lord]
        seen: list[str] = []
        for group in (l1, l2, l3, l4):
            for pid in group:
                if pid not in seen:
                    seen.append(pid)
        significators[h_idx] = seen

    return {
        "planets": planet_rows,
        "cusps": cusp_rows,
        "significators": significators,
    }
