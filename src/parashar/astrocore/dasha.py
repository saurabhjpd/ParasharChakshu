"""Vimshottari Dasha engine (FR-401..FR-409). Exact rational arithmetic (FR-405).

Times are seconds relative to the birth instant, held as Fractions. Conversion to
datetimes happens only at output, truncated to 1 second (FR-406).
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta
from fractions import Fraction
from typing import Literal

from parashar.astrocore.positions import normalize
from parashar.contracts.zodiac import (
    DASHA_ORDER,
    DASHA_TOTAL_YEARS,
    DASHA_YEARS,
    NAKSHATRA_SPAN,
)

YEAR_DAYS_365_25 = Fraction(36525, 100)
YEAR_DAYS_365_2425 = Fraction(3652425, 10000)
YEAR_DAYS_360 = Fraction(360)
SECONDS_PER_DAY = 86400
LEVEL_NAMES = ("maha", "antar", "pratyantar")


@dataclass(frozen=True)
class Period:
    level: int  # 1 maha, 2 antar, 3 pratyantar
    lords: tuple[str, ...]  # (maha,), (maha, antar), (maha, antar, pratyantar)
    start: Fraction  # seconds from birth (negative = before birth)
    end: Fraction
    children: tuple[Period, ...] = ()

    @property
    def length(self) -> Fraction:
        return self.end - self.start


@dataclass(frozen=True)
class DashaResult:
    birth_lord: str
    balance_years: Fraction
    year_days: Fraction
    maha: tuple[Period, ...]
    balance_mode: str = "ANGULAR"


def _years_to_seconds(years: Fraction, year_days: Fraction) -> Fraction:
    return years * year_days * SECONDS_PER_DAY


def _children(parent: Period, level: int, max_level: int) -> tuple[Period, ...]:
    lords_order = DASHA_ORDER
    parent_lord = parent.lords[-1]
    start_idx = lords_order.index(parent_lord)
    out: list[Period] = []
    cursor = parent.start
    for k in range(9):
        lord = lords_order[(start_idx + k) % 9]
        length = parent.length * DASHA_YEARS[lord] / DASHA_TOTAL_YEARS
        p = Period(level, (*parent.lords, lord), cursor, cursor + length)
        if level < max_level:
            p = Period(p.level, p.lords, p.start, p.end, _children(p, level + 1, max_level))
        out.append(p)
        cursor += length
    return tuple(out)


DashaBalanceMode = Literal["ANGULAR", "BHAYAT_BHABHOG"]


def build_dasha(
    moon_longitude: float,
    year_days: Fraction = YEAR_DAYS_365_25,
    levels: int = 3,
    *,
    balance_mode: DashaBalanceMode = "ANGULAR",
    bhayat_seconds: float | None = None,
    bhabhog_seconds: float | None = None,
) -> DashaResult:
    """One 120-year cycle starting with the Mahadasha running at birth (full length)."""
    if not 1 <= levels <= 3:
        raise ValueError("levels must be 1..3 (levels 4-5 are phase 2, FR-410)")
    lon = normalize(moon_longitude)
    nak_idx = int(lon // NAKSHATRA_SPAN)
    if (
        balance_mode == "BHAYAT_BHABHOG"
        and bhayat_seconds is not None
        and bhabhog_seconds is not None
        and bhabhog_seconds > 0
    ):
        clamped = max(0.0, min(float(bhayat_seconds), float(bhabhog_seconds)))
        elapsed_fraction = Fraction(round(clamped * 100), round(float(bhabhog_seconds) * 100))
        used_mode = "BHAYAT_BHABHOG"
    else:
        elapsed_fraction = (lon - nak_idx * NAKSHATRA_SPAN) / NAKSHATRA_SPAN
        used_mode = "ANGULAR"
    birth_lord = DASHA_ORDER[nak_idx % 9]
    first_years = Fraction(DASHA_YEARS[birth_lord])
    balance_years = first_years * (1 - elapsed_fraction)
    cursor = -_years_to_seconds(first_years * elapsed_fraction, year_days)

    start_idx = DASHA_ORDER.index(birth_lord)
    mahas: list[Period] = []
    for k in range(9):
        lord = DASHA_ORDER[(start_idx + k) % 9]
        length = _years_to_seconds(Fraction(DASHA_YEARS[lord]), year_days)
        p = Period(1, (lord,), cursor, cursor + length)
        if levels > 1:
            p = Period(1, (lord,), p.start, p.end, _children(p, 2, levels))
        mahas.append(p)
        cursor += length
    return DashaResult(birth_lord, balance_years, year_days, tuple(mahas), used_mode)


def to_datetime(birth_utc: datetime, seconds: Fraction) -> datetime:
    """Instant for a seconds offset, truncated (floored) to 1 second (FR-406)."""
    whole = seconds.numerator // seconds.denominator
    return birth_utc + timedelta(seconds=whole)


def running_at(result: DashaResult, as_of_seconds: Fraction) -> tuple[Period, ...]:
    """Running Maha/Antar/Pratyantar at an offset; half-open [start, end) (FR-408)."""
    path: list[Period] = []
    candidates: tuple[Period, ...] = result.maha
    while candidates:
        for p in candidates:
            if p.start <= as_of_seconds < p.end:
                path.append(p)
                candidates = p.children
                break
        else:
            return tuple(path)
    return tuple(path)


def format_years(seconds: Fraction, year_days: Fraction) -> str:
    """Decimal years to 4 places, truncated; no calendar-month arithmetic (FR-407)."""
    years = seconds / (year_days * SECONDS_PER_DAY)
    scaled = (years * 10000).numerator // (years * 10000).denominator
    return f"{scaled // 10000}.{scaled % 10000:04d}"


def sookshma_periods(pratyantar: Period) -> tuple[Period, ...]:
    """4th-level Sookshma Dasha periods inside a Pratyantar Period (FR-909)."""
    return _children(pratyantar, 4, 4)


YOGINI_ORDER: tuple[tuple[str, str, int], ...] = (
    ("Mangala", "MO", 1),
    ("Pingala", "SU", 2),
    ("Dhanya", "JU", 3),
    ("Bhramari", "MA", 4),
    ("Bhadrika", "ME", 5),
    ("Ulka", "SA", 6),
    ("Siddha", "VE", 7),
    ("Sankata", "RA", 8),
)


def build_yogini_dasha(
    moon_longitude: float,
    birth_utc: datetime,
    year_days: Fraction = YEAR_DAYS_365_25,
) -> list[dict[str, object]]:
    """Compute one 36-year Yogini Dasha cycle from birth Moon longitude (FR-909)."""
    lon = normalize(moon_longitude)
    nak_idx = int(lon // NAKSHATRA_SPAN)
    elapsed_fraction = (lon - nak_idx * NAKSHATRA_SPAN) / NAKSHATRA_SPAN
    start_pos = (nak_idx + 1 + 3 - 1) % 8
    first_years = Fraction(YOGINI_ORDER[start_pos][2])
    cursor = -_years_to_seconds(first_years * elapsed_fraction, year_days)
    out: list[dict[str, object]] = []
    for k in range(8):
        name, lord, yrs = YOGINI_ORDER[(start_pos + k) % 8]
        length = _years_to_seconds(Fraction(yrs), year_days)
        out.append(
            {
                "yogini": name,
                "lord": lord,
                "years": yrs,
                "start": to_datetime(birth_utc, cursor).isoformat(),
                "end": to_datetime(birth_utc, cursor + length).isoformat(),
            }
        )
        cursor += length
    return out


ASHTOTTARI_ORDER: tuple[tuple[str, int], ...] = (
    ("SU", 6),
    ("MO", 15),
    ("MA", 8),
    ("ME", 17),
    ("SA", 10),
    ("JU", 19),
    ("RA", 12),
    ("VE", 21),
)
# Mapping 27 nakshatras (0-indexed) to Ashtottari lord index (0..7)
_ASHTOTTARI_NAK_MAP = (
    0,
    0,
    0,
    0,  # Ashwini..Rohini -> SU(6) wait: Ardra(5)..Ashlesha(8)=SU, Magha..Hasta=MO, etc.
)
_ASHTOTTARI_LORDS_27 = (
    "RA",
    "VE",
    "VE",
    "VE",  # 1-4: Ashwini..Rohini
    "SU",
    "SU",
    "SU",
    "SU",  # 5-8: Mrigashira..Ashlesha (starts Ardra=SU)
    "MO",
    "MO",
    "MO",  # 9-11: Magha..P.Phalguni
    "MA",
    "MA",
    "MA",
    "MA",  # 12-15: U.Phalguni..Swati
    "ME",
    "ME",
    "ME",  # 16-18: Vishakha..Jyeshtha
    "SA",
    "SA",
    "SA",
    "SA",  # 19-22: Mula..Shravana (incl Abhijit)
    "JU",
    "JU",
    "JU",  # 23-25: Dhanishta..P.Bhadrapada
    "RA",
    "RA",  # 26-27: U.Bhadrapada..Revati
)


def build_ashtottari_dasha(
    moon_longitude: float,
    birth_utc: datetime,
    year_days: Fraction = YEAR_DAYS_365_25,
) -> list[dict[str, object]]:
    """Compute one 108-year Ashtottari Dasha cycle (FR-1002)."""
    lon = normalize(moon_longitude)
    nak_idx = int(lon // NAKSHATRA_SPAN)
    lord0 = _ASHTOTTARI_LORDS_27[nak_idx]
    start_pos = next(i for i, (ld, _) in enumerate(ASHTOTTARI_ORDER) if ld == lord0)
    elapsed_frac = (lon - nak_idx * NAKSHATRA_SPAN) / NAKSHATRA_SPAN
    first_yrs = Fraction(ASHTOTTARI_ORDER[start_pos][1])
    cursor = -_years_to_seconds(first_yrs * elapsed_frac, year_days)
    out: list[dict[str, object]] = []
    for k in range(8):
        lord, yrs = ASHTOTTARI_ORDER[(start_pos + k) % 8]
        length = _years_to_seconds(Fraction(yrs), year_days)
        out.append(
            {
                "lord": lord,
                "years": yrs,
                "start": to_datetime(birth_utc, cursor).isoformat(),
                "end": to_datetime(birth_utc, cursor + length).isoformat(),
            }
        )
        cursor += length
    return out


_KCD_SIGN_YEARS = {
    1: 7,
    2: 16,
    3: 9,
    4: 21,
    5: 5,
    6: 9,
    7: 16,
    8: 7,
    9: 10,
    10: 4,
    11: 4,
    12: 10,
}
_KCD_SAVYA = (1, 2, 3, 4, 5, 6, 7, 8, 9)
_KCD_APASAVYA = (9, 8, 7, 6, 5, 4, 3, 2, 1)


def build_kalachakra_dasha(
    moon_longitude: float,
    birth_utc: datetime,
    year_days: Fraction = YEAR_DAYS_365_25,
) -> dict[str, object]:
    """Compute Kalachakra Dasha (Savya/Apasavya, Deha, Jeeva, 9-sign cycle) (FR-1002)."""
    lon = normalize(moon_longitude)
    nak_idx = int(lon // NAKSHATRA_SPAN)
    pada = int((lon - nak_idx * NAKSHATRA_SPAN) // (NAKSHATRA_SPAN / 4))
    # Savya nakshatras: groups of 3 alternating (1-3, 7-9, 13-15, 19-21, 25-27)
    savya = (nak_idx // 3) % 2 == 0
    seq = _KCD_SAVYA if savya else _KCD_APASAVYA
    offset = (nak_idx % 3) * 4 + pada
    rotated = [((seq[(offset + k) % 9] + (0 if savya else 3) - 1) % 12) + 1 for k in range(9)]
    deha = rotated[0]
    jeeva = rotated[-1]
    pada_span = NAKSHATRA_SPAN / 4
    elapsed_in_pada = ((lon - nak_idx * NAKSHATRA_SPAN) - pada * pada_span) / pada_span
    first_yrs = Fraction(_KCD_SIGN_YEARS[rotated[0]])
    cursor = -_years_to_seconds(first_yrs * elapsed_in_pada, year_days)
    periods: list[dict[str, object]] = []
    for s in rotated:
        yrs = _KCD_SIGN_YEARS[s]
        length = _years_to_seconds(Fraction(yrs), year_days)
        periods.append(
            {
                "sign": s,
                "years": yrs,
                "start": to_datetime(birth_utc, cursor).isoformat(),
                "end": to_datetime(birth_utc, cursor + length).isoformat(),
            }
        )
        cursor += length
    return {"savya": savya, "deha_sign": deha, "jeeva_sign": jeeva, "periods": periods}


def build_tribhagi_dasha(
    moon_longitude: float,
    birth_utc: datetime,
    year_days: Fraction = YEAR_DAYS_365_25,
) -> list[dict[str, object]]:
    """Compute 80-year Tribhagi Dasha (2/3 of Vimshottari Mahadasha durations)."""
    lon = normalize(moon_longitude)
    nak_idx = int(lon // NAKSHATRA_SPAN)
    lord0 = DASHA_ORDER[nak_idx % 9]
    start_i = DASHA_ORDER.index(lord0)
    elapsed_frac = (lon - nak_idx * NAKSHATRA_SPAN) / NAKSHATRA_SPAN
    first_yrs = Fraction(DASHA_YEARS[lord0]) * Fraction(2, 3)
    cursor = -_years_to_seconds(first_yrs * elapsed_frac, year_days)
    out: list[dict[str, object]] = []
    for k in range(9):
        lord = DASHA_ORDER[(start_i + k) % 9]
        yrs = Fraction(DASHA_YEARS[lord]) * Fraction(2, 3)
        length = _years_to_seconds(yrs, year_days)
        out.append(
            {
                "lord": lord,
                "years": round(float(yrs), 2),
                "start": to_datetime(birth_utc, cursor).isoformat(),
                "end": to_datetime(birth_utc, cursor + length).isoformat(),
            }
        )
        cursor += length
    return out


def prana_periods(sookshma: Period) -> tuple[Period, ...]:
    """Level-5 Prana Dasha periods under a Sookshma period."""
    return _children(sookshma, 5, 5)
