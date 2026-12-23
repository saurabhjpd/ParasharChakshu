"""Tajika Varshaphal (Annual Solar Return) and Prashna Sphutas (FR-1007, FR-1013)."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from parashar.astrocore.forecast import jd_to_utc
from parashar.astrocore.source2_tables import SAHAM_CATALOG
from parashar.contracts.panchang import SIGN_LORD
from parashar.contracts.ports import EphemerisConfig, EphemerisPort
from parashar.contracts.zodiac import DASHA_ORDER, DASHA_YEARS

_TAJIKA_ORBS = {"SU": 15.0, "MO": 12.0, "MA": 8.0, "ME": 7.0, "JU": 9.0, "VE": 7.0, "SA": 9.0}

_EXALT_DEG: dict[str, float] = {
    "SU": 10.0,
    "MO": 33.0,
    "MA": 298.0,
    "ME": 165.0,
    "JU": 95.0,
    "VE": 357.0,
    "SA": 200.0,
}

# Classical Tajika Egyptian/Hadda bounds (end_deg, lord) per sign parity/group; simplified 5-planet Hadda
_HADDA_LORDS: tuple[tuple[float, str], ...] = (
    (6.0, "JU"),
    (12.0, "VE"),
    (20.0, "ME"),
    (25.0, "MA"),
    (30.0, "SA"),
)


def compute_panchavargiya_bala(lons: dict[str, float]) -> dict[str, dict[str, float]]:
    """Compute Tajika Panchavargiya Bala (Kshetra, Uchcha, Hadda, Drekkana, Navamsha) in virupas/rupas."""
    out: dict[str, dict[str, float]] = {}
    for pid in ("SU", "MO", "MA", "ME", "JU", "VE", "SA"):
        lon = lons[pid] % 360.0
        sign = int(lon // 30.0) + 1
        deg = lon % 30.0
        own = SIGN_LORD[sign - 1]
        # 1. Kshetra Bala (max 30)
        kshetra = 30.0 if own == pid else 15.0
        # 2. Uchcha Bala (max 20)
        debil = (_EXALT_DEG[pid] + 180.0) % 360.0
        diff = abs(lon - debil)
        if diff > 180.0:
            diff = 360.0 - diff
        uchcha = round((diff / 180.0) * 20.0, 2)
        # 3. Hadda Bala (max 15)
        h_lord = next(ld for lim, ld in _HADDA_LORDS if deg <= lim)
        hadda = 15.0 if h_lord == pid else 7.5
        # 4. Drekkana Bala (max 10)
        drek_sign = ((sign - 1 + (int(deg // 10.0) * 4)) % 12) + 1
        drekkana = 10.0 if SIGN_LORD[drek_sign - 1] == pid else 5.0
        # 5. Navamsha Bala (max 5)
        nav_sign = ((sign - 1) * 9 + int(deg // (30.0 / 9.0))) % 12 + 1
        navamsha = 5.0 if SIGN_LORD[nav_sign - 1] == pid else 2.5
        total_v = round(kshetra + uchcha + hadda + drekkana + navamsha, 2)
        out[pid] = {
            "kshetra": kshetra,
            "uchcha": uchcha,
            "hadda": hadda,
            "drekkana": drekkana,
            "navamsha": navamsha,
            "total_virupas": total_v,
            "rupas": round(total_v / 4.0, 2),
        }
    return out


# Classical Tajika Neelakanthi Saham formulas: (day_A, day_B, base_or_None_for_ASC, flip_at_night)
# House cusp offsets use whole-sign cusp (varsha_lagna + h - 1) * 30 or planet longitudes.
_SAHAM_FORMULAS: dict[str, tuple[str, str, str, bool]] = {
    "Punya": ("MO", "SU", "ASC", True),
    "Vidya": ("SU", "MO", "ASC", True),
    "Yashas": ("JU", "Punya", "ASC", True),
    "Mitra": ("JU", "Punya", "VE", True),
    "Mahatmya": ("Punya", "MA", "ASC", True),
    "Asha": ("SA", "MA", "ASC", True),
    "Samarthya": ("MA", "H1_LORD", "ASC", False),
    "Bhratri": ("JU", "SA", "ASC", False),
    "Gaurava": ("JU", "MO", "SU", True),
    "Pitri": ("SA", "SU", "ASC", True),
    "Raja": ("SA", "SU", "ASC", True),
    "Matri": ("MO", "VE", "ASC", True),
    "Apatya": ("JU", "MO", "ASC", True),
    "Jeeva": ("SA", "JU", "ASC", True),
    "Karma": ("MA", "ME", "ASC", True),
    "Roga": ("ASC", "MO", "ASC", False),
    "Kali": ("MA", "SA", "ASC", False),
    "Shastra": ("JU", "SA", "ME", True),
    "Bandhu": ("ME", "MO", "ASC", True),
    "Mrityu": ("H8", "MO", "ASC", False),
    "Paradesha": ("H9_LORD", "H9", "ASC", False),
    "Artha": ("H2_LORD", "H2", "ASC", False),
    "Paradara": ("VE", "SU", "ASC", True),
    "Vanik": ("MO", "ME", "ASC", False),
    "Karyasiddhi": ("SA", "SU", "H1_LORD", True),
    "Vivaha": ("VE", "SA", "ASC", False),
    "Santapa": ("SA", "MO", "H6", True),
    "Shraddha": ("VE", "MA", "ASC", True),
    "Preeti": ("Shastra", "Punya", "ASC", True),
    "Jadya": ("MA", "SA", "ME", True),
    "Vyapara": ("MA", "SA", "ASC", False),
    "Shatru": ("MA", "SA", "ASC", True),
    "Jalapatana": ("SA", "MO", "ASC", True),
    "Bandhana": ("Punya", "SA", "ASC", True),
    "Apamrithyu": ("H8", "MA", "ASC", False),
    "Labha": ("H11", "H11_LORD", "ASC", True),
}


def compute_sahams(
    asc_lon: float,
    lons: dict[str, float],
    is_daytime: bool,
) -> list[dict[str, Any]]:
    """Compute all 36 classical Tajika Sahams from Source 2 catalog."""
    lagna_sign = int(asc_lon // 30) + 1
    pts: dict[str, float] = dict(lons)
    pts["ASC"] = asc_lon
    for h in range(1, 13):
        h_sign = (lagna_sign + h - 2) % 12 + 1
        pts[f"H{h}"] = ((h_sign - 1) * 30.0 + (asc_lon % 30.0)) % 360.0
        pts[f"H{h}_LORD"] = lons.get(SIGN_LORD[h_sign - 1], asc_lon)

    results: list[dict[str, Any]] = []
    # Compute Punya and Shastra first so dependent Sahams resolve cleanly
    ordered = sorted(
        SAHAM_CATALOG,
        key=lambda x: (0 if x["name"] in ("Punya", "Shastra") else 1, x["id"]),
    )
    computed_by_name: dict[str, float] = {}
    for entry in ordered:
        name = str(entry["name"])
        a_key, b_key, c_key, flip = _SAHAM_FORMULAS.get(name, ("MO", "SU", "ASC", True))
        if flip and not is_daytime:
            a_key, b_key = b_key, a_key
        a_val = computed_by_name.get(a_key, pts.get(a_key, asc_lon))
        b_val = computed_by_name.get(b_key, pts.get(b_key, asc_lon))
        c_val = computed_by_name.get(c_key, pts.get(c_key, asc_lon))
        lon = (a_val - b_val + c_val) % 360.0
        computed_by_name[name] = lon
        results.append(
            {
                "id": entry["id"],
                "name": name,
                "meaning": entry["meaning"],
                "longitude": round(lon, 4),
                "sign": int(lon // 30) + 1,
                "deg_in_sign": round(lon % 30.0, 2),
            }
        )
    results.sort(key=lambda r: int(r["id"]))
    return results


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


def active_mudda_lord(periods: list[dict[str, Any]], instant: datetime) -> str | None:
    """Never extend a scaled Mudda period across a gap between solar returns."""
    for period in periods:
        if (
            datetime.fromisoformat(period["start_utc"])
            <= instant
            < datetime.fromisoformat(period["end_utc"])
        ):
            return str(period["lord"])
    return None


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
    vp_jd = birth_jd if age == 0 else varsha_pravesh_jd(eph, config, natal_sun_lon, birth_jd, age)
    vp_utc = jd_to_utc(vp_jd)
    asc_lon = eph.ascendant(vp_jd, lat, lon_east, config)
    varsha_lagna = int(asc_lon // 30) + 1
    pos = {p.body: p for p in eph.positions(vp_jd, config)}

    muntha_sign = (natal_lagna_sign + age - 1) % 12 + 1
    muntha_lord = SIGN_LORD[muntha_sign - 1]
    varsha_lagna_lord = SIGN_LORD[varsha_lagna - 1]
    natal_lagna_lord = SIGN_LORD[natal_lagna_sign - 1]
    pb = compute_panchavargiya_bala({k: v.longitude for k, v in pos.items()})
    candidates = {muntha_lord, varsha_lagna_lord, natal_lagna_lord}
    varshesh = max(candidates, key=lambda ld: pb[ld]["total_virupas"])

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

    is_daytime = ((pos["SU"].longitude - asc_lon) % 360.0) >= 180.0
    sahams = compute_sahams(
        asc_lon,
        {k: v.longitude for k, v in pos.items()},
        is_daytime=is_daytime,
    )

    return {
        "year": target_year,
        "age": age,
        "varsha_pravesh_utc": vp_utc.isoformat(),
        "varsha_lagna_sign": varsha_lagna,
        "varsha_lagna_lord": varsha_lagna_lord,
        "muntha_sign": muntha_sign,
        "muntha_lord": muntha_lord,
        "varshesh": varshesh,
        "panchavargiya_bala": pb,
        "mudda_dasha": mudda,
        "tajika_yogas": tajika_yogas[:12],
        "sahams": sahams,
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
