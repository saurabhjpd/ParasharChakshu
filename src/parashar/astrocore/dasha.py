"""Vimshottari Dasha engine (FR-401..FR-409). Exact rational arithmetic (FR-405).

Times are seconds relative to the birth instant, held as Fractions. Conversion to
datetimes happens only at output, truncated to 1 second (FR-406).
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta
from fractions import Fraction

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


def build_dasha(
    moon_longitude: float,
    year_days: Fraction = YEAR_DAYS_365_25,
    levels: int = 3,
) -> DashaResult:
    """One 120-year cycle starting with the Mahadasha running at birth (full length)."""
    if not 1 <= levels <= 3:
        raise ValueError("levels must be 1..3 (levels 4-5 are phase 2, FR-410)")
    lon = normalize(moon_longitude)
    nak_idx = int(lon // NAKSHATRA_SPAN)
    elapsed_fraction = (lon - nak_idx * NAKSHATRA_SPAN) / NAKSHATRA_SPAN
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
    return DashaResult(birth_lord, balance_years, year_days, tuple(mahas))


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
