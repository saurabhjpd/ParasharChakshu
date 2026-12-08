"""Tajika Varshaphal (Annual Solar Return) and Prashna Sphutas (FR-1007, FR-1013)."""

from __future__ import annotations

from typing import Any

from parashar.astrocore.forecast import jd_to_utc
from parashar.contracts.panchang import SIGN_LORD
from parashar.contracts.ports import EphemerisConfig, EphemerisPort
from parashar.contracts.zodiac import DASHA_ORDER, DASHA_YEARS

_TAJIKA_ORBS = {"SU": 15.0, "MO": 12.0, "MA": 8.0, "ME": 7.0, "JU": 9.0, "VE": 7.0, "SA": 9.0}


def _wrap(d: float) -> float:
    return (d + 180.0) % 360.0 - 180.0


def varsha_pravesh_jd(
    eph: EphemerisPort,
    config: EphemerisConfig,
    natal_sun_lon: float,
    birth_jd: float,
    age_years: int,
) -> float:
    """Find exact JD(UT) of the Solar Return (Sun == natal_sun_lon) for age_years (FR-1007)."""
    approx_jd = birth_jd + age_years * 365.2422
    lo, hi = approx_jd - 3.0, approx_jd + 3.0

    def diff(jd: float) -> float:
        return _wrap(eph.longitudes([jd], config, ["SU"])["SU"][0] - natal_sun_lon)

    flo = diff(lo)
    for _ in range(32):
        mid = 0.5 * (lo + hi)
        fm = diff(mid)
        if (fm < 0) == (flo < 0):
            lo, flo = mid, fm
        else:
            hi = mid
    return 0.5 * (lo + hi)


def compute_varshaphal(
    eph: EphemerisPort,
    config: EphemerisConfig,
    natal_sun_lon: float,
    natal_lagna_sign: int,
    birth_jd: float,
    lat: float,
    lon_east: float,
    target_year: int,
    birth_year: int,
) -> dict[str, Any]:
    """Compute annual Tajika Varshaphal: Varsha Pravesh, Muntha, Varshesh, Mudda Dasha, Tajika Yogas (FR-1007)."""
    age = max(0, target_year - birth_year)
    vp_jd = varsha_pravesh_jd(eph, config, natal_sun_lon, birth_jd, age)
    vp_utc = jd_to_utc(vp_jd)
    asc_lon = eph.ascendant(vp_jd, lat, lon_east, config)
    varsha_lagna = int(asc_lon // 30) + 1
    pos = {p.body: p for p in eph.positions(vp_jd, config)}

    muntha_sign = (natal_lagna_sign + age - 1) % 12 + 1
    muntha_lord = SIGN_LORD[muntha_sign - 1]
    varshesh = SIGN_LORD[varsha_lagna - 1]

    # Mudda Dasha (365.25 days scaled from Vimshottari proportions, starting from Moon nakshatra)
    mo_lon = pos["MO"].longitude
    nak_idx = int(mo_lon // (360.0 / 27.0))
    start_lord = DASHA_ORDER[nak_idx % 9]
    start_i = DASHA_ORDER.index(start_lord)
    mudda: list[dict[str, Any]] = []
    cur_jd = vp_jd
    for k in range(9):
        ld = DASHA_ORDER[(start_i + k) % 9]
        days = 365.25 * (DASHA_YEARS[ld] / 120.0)
        mudda.append(
            {
                "lord": ld,
                "days": round(days, 2),
                "start_utc": jd_to_utc(cur_jd).isoformat(),
                "end_utc": jd_to_utc(cur_jd + days).isoformat(),
            }
        )
        cur_jd += days

    # Tajika Yogas (Ithasala / Easrafa) between pairs
    tajika_yogas: list[dict[str, Any]] = []
    g7 = ("SU", "MO", "MA", "ME", "JU", "VE", "SA")
    for i, a in enumerate(g7):
        for b in g7[i + 1 :]:
            da = pos[a].longitude % 30.0
            db = pos[b].longitude % 30.0
            orb = (_TAJIKA_ORBS[a] + _TAJIKA_ORBS[b]) / 2.0
            if abs(da - db) <= orb:
                # Faster planet behind slower -> Ithasala; ahead -> Easrafa
                faster, slower = (a, b) if abs(pos[a].speed) > abs(pos[b].speed) else (b, a)
                df, ds = pos[faster].longitude % 30.0, pos[slower].longitude % 30.0
                kind = "ITHASALA" if df < ds else "EASRAFA"
                tajika_yogas.append(
                    {
                        "type": kind,
                        "faster": faster,
                        "slower": slower,
                        "orb_deg": round(abs(da - db), 2),
                    }
                )

    return {
        "year": target_year,
        "age": age,
        "varsha_pravesh_utc": vp_utc.isoformat(),
        "varsha_lagna_sign": varsha_lagna,
        "muntha_sign": muntha_sign,
        "muntha_lord": muntha_lord,
        "varshesh": varshesh,
        "mudda_dasha": mudda,
        "tajika_yogas": tajika_yogas[:12],
    }


def prashna_sphutas(
    asc_lon: float,
    moon_lon: float,
    sun_lon: float,
    rahu_lon: float,
    gulika_lon: float,
) -> dict[str, Any]:
    """Compute Prashna Trisphuta, Chatusphuta, Panchasphuta, and Arudha (FR-1013)."""
    trisphuta = (asc_lon + moon_lon + gulika_lon) % 360.0
    chatusphuta = (trisphuta + sun_lon) % 360.0
    panchasphuta = (chatusphuta + rahu_lon) % 360.0
    return {
        "trisphuta": {"longitude": round(trisphuta, 4), "sign": int(trisphuta // 30) + 1},
        "chatusphuta": {"longitude": round(chatusphuta, 4), "sign": int(chatusphuta // 30) + 1},
        "panchasphuta": {"longitude": round(panchasphuta, 4), "sign": int(panchasphuta // 30) + 1},
    }


def evaluate_tajika_varshaphal(
    eph: EphemerisPort,
    config: EphemerisConfig,
    natal_sun_lon: float,
    natal_lagna_sign: int,
    birth_jd: float,
    lat: float,
    lon: float,
    target_year: int,
    birth_year: int,
) -> dict[str, Any]:
    """Evaluate Varshaphal with Tajika Muntha/Varshesha/Ithasala interpretation (decoupled from natal)."""
    vp = compute_varshaphal(
        eph, config, natal_sun_lon, natal_lagna_sign, birth_jd, lat, lon, target_year, birth_year
    )
    ithasala_count = sum(1 for y in vp.get("tajika_yogas", []) if y.get("type") == "Ithasala")
    muntha_house = ((int(vp["muntha_sign"]) - int(vp["varsha_lagna_sign"])) % 12) + 1
    muntha_favorable = muntha_house not in (6, 8, 12)
    tier = (
        "FAVORABLE"
        if (muntha_favorable and ithasala_count >= 1)
        else ("MODERATE" if muntha_favorable else "CAUTIONARY")
    )
    return {
        "system": "TAJIKA",
        **vp,
        "muntha_house": muntha_house,
        "muntha_favorable": muntha_favorable,
        "ithasala_count": ithasala_count,
        "tier": tier,
        "summary": {
            "en": (
                f"Varshaphal {target_year}: Muntha in H{muntha_house} (Lord {vp['muntha_lord']}), "
                f"Varshesha={vp['varshesh']}, Tajika Ithasala yogas={ithasala_count}. Annual outlook: {tier}."
            ),
            "hi": (
                f"वर्षफल {target_year}: मुंथा भाव {muntha_house} में (स्वामी {vp['muntha_lord']}), "
                f"वर्षेश={vp['varshesh']}, ताजिक इत्थसाल योग={ithasala_count}। वार्षिक संकेत: {tier}।"
            ),
        },
    }
