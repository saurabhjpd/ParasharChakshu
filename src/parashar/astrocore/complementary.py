"""Isolated Complementary Systems: Numerology, Lo Shu, Vastu, Bhrigu Nandi Nadi & Lal Kitab.

Kept strictly independent from classical Parashari calculations (Section 11).
"""

from __future__ import annotations

from datetime import date
from typing import Any

_CHALDEAN = {
    **dict.fromkeys("AIJQY", 1),
    **dict.fromkeys("BKR", 2),
    **dict.fromkeys("CGLS", 3),
    **dict.fromkeys("DMT", 4),
    **dict.fromkeys("EHNX", 5),
    **dict.fromkeys("UVW", 6),
    **dict.fromkeys("OZ", 7),
    **dict.fromkeys("FP", 8),
}


def _reduce_1_9(n: int) -> int:
    while n > 9:
        n = sum(int(d) for d in str(n))
    return n or 9


def evaluate_numerology(name: str, birth_date: str, gender: str = "M") -> dict[str, Any]:
    """Compute Driver, Conductor, Chaldean/Pythagorean Name Numbers, Lo Shu Grid & Kua."""
    d = date.fromisoformat(birth_date[:10])
    driver = _reduce_1_9(d.day)
    conductor = _reduce_1_9(sum(int(c) for c in f"{d.year}{d.month:02d}{d.day:02d}"))

    clean = "".join(ch for ch in name.upper() if ch.isalpha())
    chaldean_raw = sum(_CHALDEAN.get(ch, 0) for ch in clean)
    pythagorean_raw = sum(((ord(ch) - ord("A")) % 9) + 1 for ch in clean)

    digits = [int(c) for c in f"{d.day:02d}{d.month:02d}{d.year}" if c != "0"]
    loshu = {i: digits.count(i) for i in range(1, 10)}
    missing = [i for i, cnt in loshu.items() if cnt == 0]
    repeated = {i: cnt for i, cnt in loshu.items() if cnt > 1}

    yr_sum = _reduce_1_9(sum(int(c) for c in str(d.year)))
    kua = (11 - yr_sum) if gender.upper().startswith("M") else (yr_sum + 4)
    kua = _reduce_1_9(kua)
    if kua == 5:
        kua = 2 if gender.upper().startswith("M") else 8

    cur_year = date.today().year
    personal_year = _reduce_1_9(d.day + d.month + cur_year)
    return {
        "system": "COMPLEMENTARY_NUMEROLOGY",
        "driver_number": driver,
        "conductor_number": conductor,
        "chaldean_name_compound": chaldean_raw,
        "chaldean_name_root": _reduce_1_9(chaldean_raw) if chaldean_raw else 0,
        "pythagorean_name_root": _reduce_1_9(pythagorean_raw) if pythagorean_raw else 0,
        "loshu_grid": loshu,
        "missing_numbers": missing,
        "repeated_numbers": repeated,
        "kua_number": kua,
        "personal_year": personal_year,
    }


def evaluate_vastu(birth_year: int, gender: str = "M", facing: str = "North") -> dict[str, Any]:
    """Compute Kua-based Vastu direction compatibility (East vs West group)."""
    yr_sum = _reduce_1_9(sum(int(c) for c in str(birth_year)))
    kua = _reduce_1_9((11 - yr_sum) if gender.upper().startswith("M") else (yr_sum + 4))
    if kua == 5:
        kua = 2 if gender.upper().startswith("M") else 8
    east_group = kua in (1, 3, 4, 9)
    favorable = (
        ["North", "East", "South-East", "South"]
        if east_group
        else ["West", "North-West", "North-East", "South-West"]
    )
    return {
        "system": "COMPLEMENTARY_VASTU",
        "kua_number": kua,
        "group": "East Group" if east_group else "West Group",
        "favorable_directions": favorable,
        "facing": facing,
        "facing_compatible": facing in favorable,
    }


def bnn_planetary_chains(planets: list[dict[str, Any]]) -> dict[str, Any]:
    """Bhrigu Nandi Nadi (BNN) trine (1-5-9) and 2-12 directional planetary links."""
    by_sign: dict[int, list[str]] = {s: [] for s in range(1, 13)}
    for p in planets:
        by_sign[int(p["sign"])].append(str(p["id"]))
    chains: dict[str, dict[str, list[str]]] = {}
    for p in planets:
        pid = str(p["id"])
        s = int(p["sign"])
        trines = [((s + off - 1) % 12) + 1 for off in (0, 4, 8)]
        next_s = (s % 12) + 1
        prev_s = ((s - 2) % 12) + 1
        chains[pid] = {
            "trine_links": [x for ts in trines for x in by_sign[ts] if x != pid],
            "next_sign_2nd": [x for x in by_sign[next_s] if x != pid],
            "prev_sign_12th": [x for x in by_sign[prev_s] if x != pid],
        }
    return {"system": "BHRIGU_NANDI_NADI", "chains": chains}


def lal_kitab_summary(planets: list[dict[str, Any]]) -> dict[str, Any]:
    """Lal Kitab Kaal-Purush fixed-house mapping (Aries=1) independent of Lagna."""
    by_house: dict[int, list[str]] = {h: [] for h in range(1, 13)}
    for p in planets:
        by_house[int(p["house_whole"])].append(str(p["id"]))
    sleeping = [h for h in range(1, 13) if not by_house[h]]
    return {
        "system": "LAL_KITAB",
        "occupied_houses": {h: pls for h, pls in by_house.items() if pls},
        "sleeping_houses": sleeping,
    }
