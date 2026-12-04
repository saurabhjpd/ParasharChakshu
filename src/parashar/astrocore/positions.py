"""Sign, nakshatra and pada classification (FR-309, FR-310).

Classification uses the exact binary value of the float (via Fraction), half-open
intervals [start, end), and never the rounded display value. Display truncates.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

from parashar.contracts.zodiac import NAKSHATRA_SPAN, PADA_SPAN, SIGN_SPAN


def normalize(longitude: float) -> Fraction:
    lon = Fraction(longitude) % 360
    return lon


@dataclass(frozen=True)
class Placement:
    sign: int  # 1..12
    deg_in_sign: Fraction
    nakshatra: int  # 1..27
    pada: int  # 1..4


def classify(longitude: float) -> Placement:
    lon = normalize(longitude)
    sign_idx = int(lon // SIGN_SPAN)
    nak_idx = int(lon // NAKSHATRA_SPAN)
    within_nak = lon - nak_idx * NAKSHATRA_SPAN
    pada = int(within_nak // PADA_SPAN) + 1
    return Placement(sign_idx + 1, lon - sign_idx * SIGN_SPAN, nak_idx + 1, pada)


def dms_truncated(deg_in_sign: Fraction) -> tuple[int, int, int]:
    """Degrees, minutes, seconds, truncated (never rounded up across a boundary)."""
    total_seconds = int(deg_in_sign * 3600)
    d, rem = divmod(total_seconds, 3600)
    m, s = divmod(rem, 60)
    return d, m, s


def format_dms(deg_in_sign: Fraction) -> str:
    d, m, s = dms_truncated(deg_in_sign)
    return f"{d}\u00b0{m:02d}'{s:02d}\""
