"""Prasna Marga / Horary Evaluation Engine (Decoupled from Natal Parashari)."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from parashar.astrocore.vargas import whole_sign_house
from parashar.contracts.panchang import SIGN_LORD
from parashar.contracts.ports import EphemerisConfig, EphemerisPort
from parashar.timeephem.timeconv import julian_day_ut

_SPEED_ORDER = {"MO": 1, "ME": 2, "VE": 3, "SU": 4, "MA": 5, "JU": 6, "SA": 7}


def evaluate_prasna(
    *,
    query_utc: datetime,
    latitude: float,
    longitude: float,
    eph: EphemerisPort,
    cfg: EphemerisConfig,
    target_house: int = 10,
    question: str = "",
) -> dict[str, Any]:
    """Evaluate a Prashna query-time chart using Prasna Marga conventions (separate from natal)."""
    dt = query_utc.astimezone(UTC)
    jd = float(julian_day_ut(dt))
    asc_lon = float(eph.ascendant(jd, latitude, longitude, cfg))
    asc_sign = int(asc_lon // 30.0) + 1
    pos = {p.body: p for p in eph.positions(jd, cfg)}

    lagnesh = SIGN_LORD[asc_sign - 1]
    karyesha_sign = ((asc_sign + target_house - 2) % 12) + 1
    karyesha = SIGN_LORD[karyesha_sign - 1]

    lagnesh_lon = float(pos[lagnesh].longitude)
    karyesha_lon = float(pos[karyesha].longitude)
    lagnesh_sign = int(lagnesh_lon // 30.0) + 1
    karyesha_sign_cur = int(karyesha_lon // 30.0) + 1
    lagnesh_house = whole_sign_house(lagnesh_sign, asc_sign)
    karyesha_house = whole_sign_house(karyesha_sign_cur, asc_sign)

    # Tajika/Prashna Ithasala check (within 12 deg and faster planet behind slower in sign degrees)
    deg_l = lagnesh_lon % 30.0
    deg_k = karyesha_lon % 30.0
    aspect_dist = ((karyesha_sign_cur - lagnesh_sign) % 12) + 1
    in_tajika_aspect = aspect_dist in (1, 3, 5, 7, 9, 11)
    orb_diff = abs(deg_l - deg_k)
    faster_is_l = _SPEED_ORDER.get(lagnesh, 9) < _SPEED_ORDER.get(karyesha, 9)
    ithasala = (
        in_tajika_aspect
        and orb_diff <= 12.0
        and ((faster_is_l and deg_l < deg_k) or (not faster_is_l and deg_k < deg_l))
    )

    kendra_trikona = lagnesh_house in (1, 4, 5, 7, 9, 10)
    mo_sign = int(float(pos["MO"].longitude) // 30.0) + 1
    mo_house = whole_sign_house(mo_sign, asc_sign)
    moon_supportive = mo_house not in (6, 8, 12)

    score = 40
    if kendra_trikona:
        score += 20
    if ithasala or lagnesh == karyesha:
        score += 25
    if moon_supportive:
        score += 15

    verdict = "FAVORABLE" if score >= 75 else ("MODERATE" if score >= 55 else "DELAY_OR_EFFORT")
    return {
        "system": "PRASNA",
        "question": question,
        "query_utc": dt.isoformat(),
        "prashna_lagna_sign": asc_sign,
        "lagnesh": lagnesh,
        "lagnesh_house": lagnesh_house,
        "target_house": target_house,
        "karyesha": karyesha,
        "karyesha_house": karyesha_house,
        "ithasala": ithasala,
        "moon_house": mo_house,
        "score": score,
        "verdict": verdict,
        "summary": {
            "en": (
                f"Prashna Lagna Sign {asc_sign} (Lagnesh {lagnesh} in H{lagnesh_house}), "
                f"Karyesha {karyesha} in H{karyesha_house}; Ithasala={'Yes' if ithasala else 'No'}. "
                f"Indications: {verdict} ({score}/100)."
            ),
            "hi": (
                f"प्रश्न लग्न राशि {asc_sign} (लग्नेश {lagnesh} भाव {lagnesh_house} में), "
                f"कार्येश {karyesha} भाव {karyesha_house} में; इत्थसाल={'हाँ' if ithasala else 'नहीं'}। "
                f"संकेत: {verdict} ({score}/100)।"
            ),
        },
    }
