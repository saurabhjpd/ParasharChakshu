"""Local civil time to UTC and Julian Day (FR-105..FR-113).

Pure functions. No silent adjustment of gap/overlap times (FR-108, FR-109).
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from fractions import Fraction
from typing import Literal
from zoneinfo import ZoneInfo

Fold = Literal["first", "second"]

MIN_DATE = datetime(1900, 1, 1)  # accuracy-first range, ADR D-06 / spec FR-101
MAX_DATE = datetime(2100, 12, 31, 23, 59, 59, 999999)
_UNIX_EPOCH_JD = Fraction(4881175, 2)  # 2440587.5


class TimeInputError(ValueError):
    """Base class; `code` is a stable machine code for bilingual messages (FR-102)."""

    code = "TIME_INVALID"


class OutOfRange(TimeInputError):
    code = "TIME_OUT_OF_RANGE"


class NonexistentLocalTime(TimeInputError):
    """DST gap. Carries the two nearest valid instants (FR-108)."""

    code = "TIME_NONEXISTENT"

    def __init__(self, before: datetime, after: datetime) -> None:
        super().__init__("local time does not exist (DST gap)")
        self.before = before
        self.after = after


class AmbiguousLocalTime(TimeInputError):
    """DST overlap. Caller must choose a fold; there is no default (FR-109)."""

    code = "TIME_AMBIGUOUS"

    def __init__(self, first: datetime, second: datetime) -> None:
        super().__init__("local time is ambiguous (DST overlap); choose first or second")
        self.first = first
        self.second = second


@dataclass(frozen=True)
class ResolvedTime:
    utc: datetime  # timezone-aware, UTC
    offset_seconds: Fraction
    source: str  # "tzdb" | "manual" | "lmt"
    zone: str | None


def _check_range(local: datetime) -> None:
    if not (MIN_DATE <= local <= MAX_DATE):
        raise OutOfRange("date outside 1900-01-01..2100-12-31")


def resolve_tzdb(
    local: datetime, zone: str, fold: Fold | None = None, *, historical_research: bool = False
) -> ResolvedTime:
    """Resolve a naive local datetime in an IANA zone using pinned tzdata."""
    if local.tzinfo is not None:
        raise TimeInputError("local time must be naive")
    if not (historical_research and datetime(1850, 1, 1) <= local < MIN_DATE):
        _check_range(local)
    tz = ZoneInfo(zone)
    off0 = local.replace(tzinfo=tz, fold=0).utcoffset()
    off1 = local.replace(tzinfo=tz, fold=1).utcoffset()
    assert off0 is not None and off1 is not None

    utc0 = (local - off0).replace(tzinfo=UTC)
    exists0 = utc0.astimezone(tz).replace(tzinfo=None) == local
    if not exists0:
        # Gap: offsets before and after the transition give the two nearest valid instants.
        raise NonexistentLocalTime(
            before=(local - off0).replace(tzinfo=UTC),
            after=(local - off1).replace(tzinfo=UTC),
        )
    if off0 != off1:
        first = utc0
        second = (local - off1).replace(tzinfo=UTC)
        if fold is None:
            raise AmbiguousLocalTime(first, second)
        chosen, off = (first, off0) if fold == "first" else (second, off1)
        return ResolvedTime(chosen, Fraction(int(off.total_seconds())), "tzdb", zone)
    return ResolvedTime(utc0, Fraction(int(off0.total_seconds())), "tzdb", zone)


def resolve_manual(local: datetime, offset_seconds: int) -> ResolvedTime:
    """Manual UTC offset override (FR-110). Caller must surface the warning."""
    _check_range(local)
    if abs(offset_seconds) > 14 * 3600:
        raise TimeInputError("offset outside +/-14:00")
    utc = (local - timedelta(seconds=offset_seconds)).replace(tzinfo=UTC)
    return ResolvedTime(utc, Fraction(offset_seconds), "manual", None)


def resolve_lmt(local: datetime, longitude_deg: float) -> ResolvedTime:
    """Local Mean Time: offset = longitude / 15 hours (FR-111)."""
    _check_range(local)
    off = Fraction(longitude_deg) * 3600 / 15
    utc = (local.replace(tzinfo=UTC)) - timedelta(seconds=float(off))
    return ResolvedTime(utc, off, "lmt", None)


def julian_day_ut(utc: datetime) -> Fraction:
    """JD(UT) as an exact rational from an aware UTC datetime (FR-113).

    UTC is used as UT1 here; deltaT/TT belongs to the ephemeris adapter (decision D-06).
    """
    if utc.tzinfo is None or utc.utcoffset() != timedelta(0):
        raise TimeInputError("utc datetime required")
    delta = utc - datetime(1970, 1, 1, tzinfo=UTC)
    seconds = Fraction(delta.days * 86400 + delta.seconds) + Fraction(delta.microseconds, 10**6)
    return _UNIX_EPOCH_JD + seconds / 86400


def format_jd(jd: Fraction, places: int = 10) -> str:
    """Fixed-decimal JD string, truncated toward zero, for canonical output (NFR-201)."""
    scale = 10**places
    scaled = (jd * scale).numerator // (jd * scale).denominator
    whole, frac = divmod(scaled, scale)
    return f"{whole}.{frac:0{places}d}"
