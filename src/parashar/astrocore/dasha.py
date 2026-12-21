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
from parashar.contracts.panchang import SIGN_LORD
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
    *,
    cycles: int = 1,
) -> list[dict[str, object]]:
    """Compute one or more 36-year Yogini Dasha cycles from birth Moon longitude (FR-909)."""
    lon = normalize(moon_longitude)
    nak_idx = int(lon // NAKSHATRA_SPAN)
    elapsed_fraction = (lon - nak_idx * NAKSHATRA_SPAN) / NAKSHATRA_SPAN
    start_pos = (nak_idx + 1 + 3 - 1) % 8
    first_years = Fraction(YOGINI_ORDER[start_pos][2])
    cursor = -_years_to_seconds(first_years * elapsed_fraction, year_days)
    out: list[dict[str, object]] = []
    n_cycles = max(1, cycles)
    for k in range(8 * n_cycles):
        name, lord, yrs = YOGINI_ORDER[(start_pos + k) % 8]
        length = _years_to_seconds(Fraction(yrs), year_days)
        out.append(
            {
                "yogini": name,
                "lord": lord,
                "years": yrs,
                "cycle": (k // 8) + 1,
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
# Classical Ashtottari groups (BPHS): from Ardra, Sun 4 naks, Moon 3, Mars 4, Mercury 3, Saturn 4
# (P.Ashadha, U.Ashadha, Abhijit, Shravana), Jupiter 3, Rahu 4 (U.Bhadrapada..Bharani), Venus 3
# (Krittika..Mrigashira). Abhijit lies inside U.Ashadha/Shravana, so in the 27-star map Saturn
# keeps 3 stars and its degree span (253d20m-293d20m) is unchanged. Matches PyJHora seed_star=6.
_ASHTOTTARI_LORDS_27 = (
    "RA",  # 0: Ashwini
    "RA",  # 1: Bharani
    "VE",  # 2: Krittika
    "VE",  # 3: Rohini
    "VE",  # 4: Mrigashira
    "SU",  # 5: Ardra
    "SU",  # 6: Punarvasu
    "SU",  # 7: Pushya
    "SU",  # 8: Ashlesha
    "MO",  # 9: Magha
    "MO",  # 10: P.Phalguni
    "MO",  # 11: U.Phalguni
    "MA",  # 12: Hasta
    "MA",  # 13: Chitra
    "MA",  # 14: Swati
    "MA",  # 15: Vishakha
    "ME",  # 16: Anuradha
    "ME",  # 17: Jyeshtha
    "ME",  # 18: Mula
    "SA",  # 19: P.Ashadha
    "SA",  # 20: U.Ashadha
    "SA",  # 21: Shravana
    "JU",  # 22: Dhanishta
    "JU",  # 23: Shatabhisha
    "JU",  # 24: P.Bhadrapada
    "RA",  # 25: U.Bhadrapada
    "RA",  # 26: Revati
)


def build_ashtottari_dasha(
    moon_longitude: float,
    birth_utc: datetime,
    year_days: Fraction = YEAR_DAYS_365_25,
) -> list[dict[str, object]]:
    """Compute one 108-year Ashtottari Dasha cycle using whole-lord-group balance (FR-1002).

    The balance is the unelapsed share of the Moon's arc through its lord's whole nakshatra
    group (e.g. Ardra..Ashlesha for the Sun), as in BPHS and PyJHora. Use
    `ashtottari_applicability` to see whether the chart qualifies for this dasha.
    """
    lon = normalize(moon_longitude)
    nak_idx = int(lon // NAKSHATRA_SPAN)
    lord0 = _ASHTOTTARI_LORDS_27[nak_idx]
    start_pos = next(i for i, (ld, _) in enumerate(ASHTOTTARI_ORDER) if ld == lord0)
    group_len = sum(1 for ld in _ASHTOTTARI_LORDS_27 if ld == lord0)
    group_pos = 0
    step = (nak_idx - 1) % 27
    while _ASHTOTTARI_LORDS_27[step] == lord0 and group_pos < group_len:
        group_pos += 1
        step = (step - 1) % 27
    elapsed_in_nak = (lon - nak_idx * NAKSHATRA_SPAN) / NAKSHATRA_SPAN
    elapsed_frac = (group_pos + elapsed_in_nak) / group_len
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


def ashtottari_applicability(
    planet_signs: dict[str, int],
    asc_sign: int,
    *,
    sun_longitude: float | None = None,
    moon_longitude: float | None = None,
    is_day_birth: bool | None = None,
) -> dict[str, object]:
    """Report which classical Ashtottari applicability rules the chart meets.

    - ``rahu_rule``: Rahu is in a kendra (1, 4, 7, 10) or trikona (1, 5, 9) counted from the
      Lagna lord's sign, and Rahu is not in the Lagna (as in PyJHora `applicability_check`).
    - ``paksha_rule``: day birth in Krishna paksha, or night birth in Shukla paksha. It is
      ``None`` when Sun/Moon longitudes or ``is_day_birth`` are not given.
    The dasha itself is still computed for every chart; this only reports the rules.
    """
    lagna_lord = SIGN_LORD[asc_sign - 1]
    ll_sign = planet_signs[lagna_lord]
    ra_sign = planet_signs["RA"]
    house_from_ll = (ra_sign - ll_sign) % 12 + 1
    rahu_rule = house_from_ll in (1, 4, 5, 7, 9, 10) and ra_sign != asc_sign
    paksha: str | None = None
    paksha_rule: bool | None = None
    if sun_longitude is not None and moon_longitude is not None:
        paksha = "SHUKLA" if (moon_longitude - sun_longitude) % 360.0 < 180.0 else "KRISHNA"
        if is_day_birth is not None:
            paksha_rule = (is_day_birth and paksha == "KRISHNA") or (
                not is_day_birth and paksha == "SHUKLA"
            )
    passed = [name for name, ok in (("rahu_rule", rahu_rule), ("paksha_rule", paksha_rule)) if ok]
    return {
        "lagna_lord": lagna_lord,
        "rahu_house_from_lagna_lord": house_from_ll,
        "rahu_rule": rahu_rule,
        "paksha": paksha,
        "paksha_rule": paksha_rule,
        "rules_passed": passed,
        "applicable": bool(passed),
    }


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
# BPHS Kalachakra Dasha canonical 9-sign sequences per (nak_idx % 3, pada 0..3).
# Savya groups: nakshatras 1-3, 7-9, 13-15, 19-21, 25-27.
# Apasavya groups: nakshatras 4-6, 10-12, 16-18, 22-24.
_KCD_SAVYA_ODD: tuple[tuple[int, ...], ...] = (
    (1, 2, 3, 4, 5, 6, 7, 8, 9),
    (10, 11, 12, 8, 7, 6, 4, 5, 3),
    (2, 1, 12, 11, 10, 9, 1, 2, 3),
    (4, 5, 6, 7, 8, 9, 10, 11, 12),
)
_KCD_SAVYA_EVEN: tuple[tuple[int, ...], ...] = (
    (8, 7, 6, 4, 5, 3, 2, 1, 12),
    (11, 10, 9, 1, 2, 3, 4, 5, 6),
    (7, 8, 9, 10, 11, 12, 8, 7, 6),
    (4, 5, 3, 2, 1, 12, 11, 10, 9),
)
_KCD_APASAVYA_ODD: tuple[tuple[int, ...], ...] = (
    (9, 10, 11, 12, 1, 2, 3, 5, 4),
    (6, 7, 8, 12, 11, 10, 9, 8, 7),
    (6, 5, 4, 3, 2, 1, 9, 10, 11),
    (12, 1, 2, 3, 5, 4, 6, 7, 8),
)
_KCD_APASAVYA_EVEN: tuple[tuple[int, ...], ...] = (
    (12, 11, 10, 9, 8, 7, 6, 5, 4),
    (3, 2, 1, 9, 10, 11, 12, 1, 2),
    (3, 5, 4, 6, 7, 8, 12, 11, 10),
    (9, 8, 7, 6, 5, 4, 3, 2, 1),
)


def _kcd_next_row(group: int, pada: int) -> tuple[int, int]:
    """Next Kalachakra pada row in the same chakra (pada 4 -> pada 1 of the paired table)."""
    if pada < 3:
        return group, pada + 1
    return group ^ 1, 0


def build_kalachakra_dasha(
    moon_longitude: float,
    birth_utc: datetime,
    year_days: Fraction = YEAR_DAYS_365_25,
    *,
    method: Literal["bv_raman", "santhanam"] = "bv_raman",
) -> dict[str, object]:
    """Compute Kalachakra Dasha from BPHS Savya/Apasavya pada tables (FR-1002).

    Tables: Savya stars are Ashwini-Krittika, Punarvasu-Ashlesha, Hasta-Swati, Mula-U.Ashadha and
    P.Bhadrapada-Revati; the rest are Apasavya. The first and third star of each three-star block
    use one table set and the middle star the other. Every one of the 108 rows equals the
    Kalachakra navamsa signs of the nine padas that make up the navamsa of the birth pada
    (P.V.R. Narasimha Rao's reading of BPHS), forward in Savya and backward in Apasavya.
    PyJHora (5.0.8) instead files Ardra, U.Phalguni, Jyeshtha, Shatabhisha and Revati with the
    middle stars, which breaks that structure, so those 20 padas differ from it.

    Balance (``method``):
    - ``"bv_raman"`` (default): the first sign's years times the unelapsed part of the pada;
      nine periods from the deha sign (PyJHora ``KALACHAKRA_TYPE.BV_RAMAN``).
    - ``"santhanam"``: elapsed part of the pada times the pada's full span (paramayush) is
      consumed through the nine signs; the running sign is listed first and the list continues
      into the next pada's row to give nine periods (PyJHora ``KALACHAKRA_TYPE.SANTHANAM``).
    """
    lon = normalize(moon_longitude)
    nak_idx = int(lon // NAKSHATRA_SPAN)
    pada = min(3, int((lon - nak_idx * NAKSHATRA_SPAN) // (NAKSHATRA_SPAN / 4)))
    # Savya nakshatras: groups of 3 alternating (1-3, 7-9, 13-15, 19-21, 25-27)
    savya = (nak_idx // 3) % 2 == 0
    is_middle = nak_idx % 3 == 1
    tables = (_KCD_SAVYA_ODD, _KCD_SAVYA_EVEN) if savya else (_KCD_APASAVYA_ODD, _KCD_APASAVYA_EVEN)
    group = 1 if is_middle else 0
    row = list(tables[group][pada])
    deha = row[0]
    jeeva = row[-1]
    pada_span = NAKSHATRA_SPAN / 4
    elapsed_in_pada = Fraction(((lon - nak_idx * NAKSHATRA_SPAN) - pada * pada_span) / pada_span)
    paramayush = sum(_KCD_SIGN_YEARS[s] for s in row)
    if method == "santhanam":
        elapsed = elapsed_in_pada * paramayush
        idx = 0
        while idx < 8 and elapsed >= _KCD_SIGN_YEARS[row[idx]]:
            elapsed -= _KCD_SIGN_YEARS[row[idx]]
            idx += 1
        signs = row[idx:]
        g, p = group, pada
        while len(signs) < 9:
            g, p = _kcd_next_row(g, p)
            signs += list(tables[g][p])
        signs = signs[:9]
        elapsed_first = elapsed
    elif method == "bv_raman":
        signs = row
        elapsed_first = Fraction(_KCD_SIGN_YEARS[row[0]]) * elapsed_in_pada
    else:
        raise ValueError(f"unknown Kalachakra method: {method}")
    cursor = -_years_to_seconds(Fraction(elapsed_first), year_days)
    periods: list[dict[str, object]] = []
    for s in signs:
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
    return {
        "savya": savya,
        "deha_sign": deha,
        "jeeva_sign": jeeva,
        "paramayush_years": paramayush,
        "method": method,
        "periods": periods,
        "table_source": "BPHS_SAVYA_APASAVYA",
    }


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
