"""UTC calendar coverage of the supplied Vimshottari tree. No inferred periods."""

from datetime import UTC, datetime, timedelta
from fractions import Fraction
from math import ceil

from parashar.astrocore.dasha import DashaResult


class PredictionDateError(ValueError):
    """The requested instant is outside the personal prediction interval."""


def offset(instant: datetime, birth: datetime) -> Fraction:
    delta = instant - birth
    return Fraction(delta // timedelta(microseconds=1), 1_000_000)


def annual_periods(tree: DashaResult, birth: datetime, year: int) -> list[dict[str, str | None]]:
    """Clip half-open periods to life and calendar year, rounding up to UTC microseconds."""
    start = max(Fraction(0), offset(datetime(year, 1, 1, tzinfo=UTC), birth))
    end = offset(datetime(year + 1, 1, 1, tzinfo=UTC), birth)
    if start >= end:
        return []

    def iso(seconds: Fraction) -> str:
        return (
            (birth + timedelta(microseconds=ceil(seconds * 1_000_000))).astimezone(UTC).isoformat()
        )

    windows: list[dict[str, str | None]] = []
    for maha in tree.maha:
        if maha.end <= start or maha.start >= end:
            continue
        for antar in maha.children or (maha,):
            if antar.end <= start or antar.start >= end:
                continue
            for period in antar.children or (antar,):
                left, right = max(start, period.start), min(end, period.end)
                if left >= right:
                    continue
                lords = period.lords
                windows.append(
                    {
                        "start_utc": iso(left),
                        "end_utc_exclusive": iso(right),
                        "md": lords[0],
                        "ad": lords[1] if len(lords) >= 2 else None,
                        "pd": lords[2] if len(lords) >= 3 else None,
                    }
                )
    return windows
