"""Panchang: Vara, Tithi, Nakshatra, Yoga, Karana with start/end instants (FR-356..FR-358)."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime
from fractions import Fraction
from typing import Any

from parashar.astrocore.forecast import jd_to_utc
from parashar.contracts.panchang import (
    AMAVASYA,
    KARANA_FIXED,
    KARANA_MOVABLE,
    PAKSHA,
    TITHI_NAMES,
    VARA,
    YOGA_NAMES,
)
from parashar.contracts.ports import EphemerisConfig, EphemerisPort
from parashar.contracts.zodiac import NAKSHATRA_SPAN, NAKSHATRAS

TITHI_SPAN = Fraction(12)
KARANA_SPAN = Fraction(6)
_STEP = 1.0 / 24.0  # 1 hour: shortest running element (Karana about 9.5 h) is far longer
_TOL = 0.01 / 86400.0


def seconds_to_gpv(seconds: float, ahoratra_seconds: float = 86400.0) -> dict[str, Any]:
    """Convert elapsed/remaining seconds to traditional Ghati-Pala-Vighati (60 Ghatis/day).

    Standard convention: 1 solar day (86400 s) = 60 Ghatis, 1 Ghati = 60 Palas (24 s),
    1 Pala = 60 Vighatis/Vipalas (0.4 s). Rounds to nearest Vighati with carry.
    """
    sec = max(0.0, float(seconds))
    day_sec = ahoratra_seconds if ahoratra_seconds > 0 else 86400.0
    total_ghatis = (sec / day_sec) * 60.0
    total_vighatis = round(total_ghatis * 3600.0)
    total_palas, vighati = divmod(total_vighatis, 60)
    ghati, pala = divmod(total_palas, 60)
    return {
        "ghati": int(ghati),
        "pala": int(pala),
        "vighati": int(vighati),
        "total_ghatis": round(total_ghatis, 4),
        "formatted": f"{int(ghati):02d}:{int(pala):02d}:{int(vighati):02d}",
        "seconds": round(sec, 2),
    }


def tithi_number(moon: float, sun: float) -> int:
    return int(((Fraction(moon) - Fraction(sun)) % 360) // TITHI_SPAN) + 1


def tithi_name(n: int) -> tuple[str, str, str]:
    """(en, hi, paksha key) for tithi 1..30."""
    if n == 30:
        return (*AMAVASYA, "KRISHNA")
    idx = (n - 1) % 15
    paksha = "SHUKLA" if n <= 15 else "KRISHNA"
    return (*TITHI_NAMES[idx], paksha)


def yoga_number(moon: float, sun: float) -> int:
    return int(((Fraction(moon) + Fraction(sun)) % 360) // NAKSHATRA_SPAN) + 1


def karana_index(moon: float, sun: float) -> int:
    """Half-tithi index 0..59."""
    return int(((Fraction(moon) - Fraction(sun)) % 360) // KARANA_SPAN)


def karana_name(k: int) -> tuple[str, str]:
    if k in KARANA_FIXED:
        return KARANA_FIXED[k]
    return KARANA_MOVABLE[(k - 1) % 7]


def nakshatra_number(moon: float) -> int:
    return int((Fraction(moon) % 360) // NAKSHATRA_SPAN) + 1


@dataclass(frozen=True)
class Element:
    number: int
    name_en: str
    name_hi: str
    start_jd: float
    end_jd: float
    birth_jd: float | None = None

    def as_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {
            "number": self.number,
            "name": {"en": self.name_en, "hi": self.name_hi},
            "start_utc": jd_to_utc(self.start_jd).isoformat(timespec="seconds"),
            "end_utc": jd_to_utc(self.end_jd).isoformat(timespec="seconds"),
        }
        if self.birth_jd is not None:
            total_s = max(0.0, (self.end_jd - self.start_jd) * 86400.0)
            elapsed_s = max(0.0, min(total_s, (self.birth_jd - self.start_jd) * 86400.0))
            remaining_s = max(0.0, total_s - elapsed_s)
            el_pct = round((elapsed_s / total_s) * 100.0, 2) if total_s > 0 else 0.0
            rem_pct = round(100.0 - el_pct, 2)
            out.update(
                {
                    "total_seconds": round(total_s, 2),
                    "elapsed_seconds": round(elapsed_s, 2),
                    "remaining_seconds": round(remaining_s, 2),
                    "elapsed_pct": el_pct,
                    "remaining_pct": rem_pct,
                    "total_gpv": seconds_to_gpv(total_s),
                    "elapsed_gpv": seconds_to_gpv(elapsed_s),
                    "remaining_gpv": seconds_to_gpv(remaining_s),
                }
            )
        return out


def _wrap(x: float) -> float:
    return (x + 180.0) % 360.0 - 180.0


def _edges(
    angle: Callable[[float], float], span: float, jd: float, backward_cap: float = 4.0
) -> tuple[float, float]:
    """Start and end instants of the running segment of a monotonically increasing angle."""
    idx = int((angle(jd) % 360.0) // span)

    def solve(lo: float, hi: float, boundary: float) -> float:
        flo = _wrap(angle(lo) - boundary)
        while hi - lo > _TOL:
            mid = (lo + hi) / 2
            fm = _wrap(angle(mid) - boundary)
            if (fm < 0) == (flo < 0):
                lo, flo = mid, fm
            else:
                hi = mid
        return (lo + hi) / 2

    end_b = ((idx + 1) * span) % 360.0
    lo = jd
    while True:
        hi = lo + _STEP
        if int((angle(hi) % 360.0) // span) != idx:
            end = solve(lo, hi, end_b)
            break
        lo = hi
        if lo - jd > backward_cap:
            raise RuntimeError("no segment end found")
    start_b = (idx * span) % 360.0
    hi = jd
    while True:
        lo = hi - _STEP
        if int((angle(lo) % 360.0) // span) != idx:
            start = solve(lo, hi, start_b)
            break
        hi = lo
        if jd - hi > backward_cap:
            raise RuntimeError("no segment start found")
    return start, end


def compute_panchang(
    eph: EphemerisPort,
    config: EphemerisConfig,
    jd_ut: float,
    lat: float,
    lon_east: float,
    utc_offset_seconds: int,
) -> dict[str, Any]:
    def pair(jd: float) -> tuple[float, float]:
        d = eph.longitudes([jd], config, ["SU", "MO"])
        return d["SU"][0], d["MO"][0]

    def a_tithi(jd: float) -> float:
        sun, moon = pair(jd)
        return (moon - sun) % 360.0

    def a_yoga(jd: float) -> float:
        sun, moon = pair(jd)
        return (moon + sun) % 360.0

    def a_moon(jd: float) -> float:
        return pair(jd)[1]

    sun, moon = pair(jd_ut)
    t_n = tithi_number(moon, sun)
    t_en, t_hi, paksha = tithi_name(t_n)
    t_s, t_e = _edges(a_tithi, 12.0, jd_ut)
    n_n = nakshatra_number(moon)
    n_s, n_e = _edges(a_moon, 40.0 / 3.0, jd_ut)
    y_n = yoga_number(moon, sun)
    y_s, y_e = _edges(a_yoga, 40.0 / 3.0, jd_ut)
    k_i = karana_index(moon, sun)
    k_en, k_hi = karana_name(k_i)
    k_s, k_e = _edges(a_tithi, 6.0, jd_ut)

    # Vara: the civil day begins at local sunrise (FR-358, decision D-14).
    offset_days = utc_offset_seconds / 86400.0
    rises = [
        jd
        for jd, kind in eph.sun_rise_set(jd_ut - 2.0, jd_ut + 1.0, lat, lon_east)
        if kind == "rise"
    ]
    prior = [r for r in rises if r <= jd_ut]
    vara: dict[str, Any]
    if not prior:
        vara = {"status": "NOT_DEFINED", "reason": "SUNRISE_UNDEFINED"}
    else:
        sunrise = max(prior)
        local_day = jd_to_utc(sunrise + offset_days).date()
        en, hi, lord = VARA[local_day.weekday()]
        vara = {
            "name": {"en": en, "hi": hi},
            "lord": lord,
            "sunrise_utc": jd_to_utc(sunrise).isoformat(timespec="seconds"),
        }
    sunset = None
    if prior:
        later = [
            jd
            for jd, kind in eph.sun_rise_set(max(prior), max(prior) + 1.5, lat, lon_east)
            if kind == "set"
        ]
        sunset = jd_to_utc(min(later)).isoformat(timespec="seconds") if later else None

    bhabhog_s = max(0.0, (n_e - n_s) * 86400.0)
    bhayat_s = max(0.0, min(bhabhog_s, (jd_ut - n_s) * 86400.0))
    bhogya_s = max(0.0, bhabhog_s - bhayat_s)
    ishta_kala: dict[str, Any]
    if prior:
        ishta_s = max(0.0, (jd_ut - max(prior)) * 86400.0)
        ishta_kala = {
            **seconds_to_gpv(ishta_s),
            "status": "OK",
            "sunrise_utc": vara["sunrise_utc"],
        }
    else:
        ishta_kala = {"status": "NOT_DEFINED", "reason": "SUNRISE_UNDEFINED"}

    return {
        "vara": vara,
        "sunset_utc": sunset,
        "ishta_kala": ishta_kala,
        "bhayat": seconds_to_gpv(bhayat_s),
        "bhabhog": seconds_to_gpv(bhabhog_s),
        "bhogya": seconds_to_gpv(bhogya_s),
        "tithi": {
            **Element(t_n, t_en, t_hi, t_s, t_e, jd_ut).as_dict(),
            "paksha": PAKSHA[paksha][0],
        },
        "nakshatra": Element(
            n_n, NAKSHATRAS[n_n - 1][0], NAKSHATRAS[n_n - 1][1], n_s, n_e, jd_ut
        ).as_dict(),
        "yoga": Element(y_n, *YOGA_NAMES[y_n - 1], y_s, y_e, jd_ut).as_dict(),
        "karana": Element(k_i + 1, k_en, k_hi, k_s, k_e, jd_ut).as_dict(),
    }


_MASAS: tuple[tuple[str, str], ...] = (
    ("Chaitra", "चैत्र"),
    ("Vaishakha", "वैशाख"),
    ("Jyeshtha", "ज्येष्ठ"),
    ("Ashadha", "आषाढ़"),
    ("Shravana", "श्रावण"),
    ("Bhadrapada", "भाद्रपद"),
    ("Ashwin", "आश्विन"),
    ("Kartika", "कार्तिक"),
    ("Margashirsha", "मार्गशीर्ष"),
    ("Pausha", "पौष"),
    ("Magha", "माघ"),
    ("Phalguna", "फाल्गुन"),
)
_RAHUKAAL_SLOT_SUN0 = {0: 8, 1: 2, 2: 7, 3: 5, 4: 6, 5: 4, 6: 3}


def samvat_and_masa(
    sun_sidereal_lon: float, tithi_num: int, greg_year: int, greg_month: int
) -> dict[str, Any]:
    """Approximate Vikram Samvat, Shaka Samvat, and Purnimanta Lunar Masa (FR-912)."""
    sun_sign = int((sun_sidereal_lon % 360.0) // 30.0) + 1  # 1=Mesha .. 12=Meena
    # Purnimanta month: Sun in Meena (12) Shukla -> Chaitra; Mesha (1) -> Vaishakha, etc.
    masa_idx = sun_sign % 12 if tithi_num <= 15 else (sun_sign - 1) % 12
    # Shift by +1 for Purnimanta Krishna Paksha alignment
    if sun_sign == 5 and tithi_num > 15:
        masa_idx = 5  # Bhadrapada in Simha Krishna Paksha
    shaka = (
        greg_year - 79
        if (greg_month < 3 or (sun_sign == 12 and greg_month == 3))
        else greg_year - 78
    )
    vikram = shaka + 135
    return {
        "vikram_samvat": vikram,
        "shaka_samvat": shaka,
        "masa": {"en": _MASAS[masa_idx][0], "hi": _MASAS[masa_idx][1]},
    }


_VARA_LORDS_MON0 = tuple(v[2] for v in VARA)  # MO, MA, ME, JU, VE, SA, SU


def vara_index_at(
    eph: EphemerisPort,
    jd_ut: float,
    lat: float,
    lon_east: float,
    utc_offset_seconds: int | None = None,
) -> int:
    """Sunrise-based weekday (Vara) of an instant: 0 = Sunday .. 6 = Saturday (D-14).

    The Vara runs from one local sunrise to the next, so a birth before sunrise belongs to
    the previous civil weekday. The local date of the sunrise uses ``utc_offset_seconds`` when
    given, else local mean time from ``lon_east``. With no sunrise in the previous two days
    (polar night) the civil date of the instant is used.
    """
    offset_days = (
        utc_offset_seconds / 86400.0 if utc_offset_seconds is not None else lon_east / 360.0
    )
    rises = [
        jd for jd, kind in eph.sun_rise_set(jd_ut - 2.0, jd_ut, lat, lon_east) if kind == "rise"
    ]
    anchor = max(rises) if rises else jd_ut
    return (jd_to_utc(anchor + offset_days).date().weekday() + 1) % 7


def vara_weekday_mon0(panchang: dict[str, Any], fallback_mon0: int) -> int:
    """Monday=0 weekday of the sunrise-based Vara already in ``compute_panchang`` output.

    Use this instead of the civil ``datetime.weekday()`` for Rahukaal, upagrahas and horas:
    a birth before local sunrise belongs to the previous weekday. Falls back to
    ``fallback_mon0`` when the Vara is NOT_DEFINED (no sunrise, polar regions).
    """
    lord = (panchang.get("vara") or {}).get("lord")
    if lord in _VARA_LORDS_MON0:
        return _VARA_LORDS_MON0.index(lord)
    return fallback_mon0


def daily_muhurta(
    sunrise_utc: str | None, sunset_utc: str | None, weekday_mon0: int
) -> dict[str, Any]:
    """Compute Rahukaal and Abhijit Muhurta intervals from sunrise/sunset (FR-912)."""
    if not sunrise_utc or not sunset_utc:
        return {"rahukaal": None, "abhijit": None}
    sr = datetime.fromisoformat(sunrise_utc)
    ss = datetime.fromisoformat(sunset_utc)
    day_len = ss - sr
    slot_len = day_len / 8
    sun0 = (weekday_mon0 + 1) % 7
    slot = _RAHUKAAL_SLOT_SUN0[sun0]
    rahu_start = sr + slot_len * (slot - 1)
    rahu_end = sr + slot_len * slot

    noon = sr + day_len / 2
    half_abhijit = day_len / 30
    return {
        "rahukaal": {"start_utc": rahu_start.isoformat(), "end_utc": rahu_end.isoformat()},
        "abhijit": {
            "start_utc": (noon - half_abhijit).isoformat(),
            "end_utc": (noon + half_abhijit).isoformat(),
        },
    }
