"""Case loading and validation for the historical Jyotish validation set.

Mirrors ``tests/golden/historical_jyotish_v1/schema/case.schema.json`` without a
``jsonschema`` dependency. ``validate_case`` returns a list of error strings (empty =
valid). ``scoring_eligibility`` decides whether a *valid* case may be scored.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

SCHEMA_VERSION = "1.0"
REQUIRED_TOP = (
    "schema_version",
    "case_id",
    "synthetic",
    "rodden_rating",
    "source",
    "consent",
    "birth",
    "events_complete_through",
    "events",
)
OPTIONAL_TOP = ("synthetic_rule", "gender")
RODDEN_RATINGS = ("AA", "A", "B", "C", "DD", "X", "XX", "SYNTHETIC_UNRATED")
SCORABLE_RATINGS = ("AA", "A")
CONSENT_BASES = (
    "PUBLIC_FIGURE_PUBLISHED_DATA",
    "DECEASED_PUBLIC_RECORD",
    "WRITTEN_CONSENT",
    "SYNTHETIC",
)
EVENT_DOMAINS = (
    "career",
    "marriage",
    "children",
    "health",
    "education",
    "finance",
    "relocation",
    "longevity",
    "legal",
)
DATE_PRECISIONS = ("day", "month", "year")
BIRTH_REQUIRED = (
    "local_time",
    "place",
    "latitude",
    "longitude",
    "zone",
    "time_uncertainty_minutes",
)
EVENT_REQUIRED = ("event_id", "domain", "date", "date_precision", "description", "source")

_CASE_ID_RE = re.compile(r"^[A-Z0-9][A-Z0-9_-]{2,63}$")
_LOCAL_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(:\d{2})?$")
_DAY_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
_PRECISION_RE = {
    "year": re.compile(r"^\d{4}$"),
    "month": re.compile(r"^\d{4}-\d{2}$"),
    "day": _DAY_RE,
}


@dataclass(frozen=True)
class Eligibility:
    """Whether a case can be scored, and why not."""

    scored: bool
    track: str  # "PUBLISHED" (real AA/A), "SYNTHETIC_SMOKE", or "REJECTED"
    reason: str


def event_interval(date_str: str, precision: str) -> tuple[datetime, datetime]:
    """Return the [start, end) UTC-naive interval implied by an event date and its precision."""
    if precision == "day":
        d = date.fromisoformat(date_str)
        start = datetime(d.year, d.month, d.day)
        return start, start + timedelta(days=1)
    if precision == "month":
        y, m = (int(x) for x in date_str.split("-"))
        start = datetime(y, m, 1)
        end = datetime(y + 1, 1, 1) if m == 12 else datetime(y, m + 1, 1)
        return start, end
    y = int(date_str)
    return datetime(y, 1, 1), datetime(y + 1, 1, 1)


def _is_number(v: object) -> bool:
    return isinstance(v, int | float) and not isinstance(v, bool)


def _check_source(src: object, where: str, need_collector: bool, errs: list[str]) -> None:
    if not isinstance(src, dict):
        errs.append(f"{where}: must be an object")
        return
    allowed = (
        {"citation", "url", "data_collector", "accessed_on"}
        if need_collector
        else {
            "citation",
            "url",
        }
    )
    for k in src:
        if k not in allowed:
            errs.append(f"{where}: unknown field '{k}'")
    cit = src.get("citation")
    if not isinstance(cit, str) or len(cit) < 3:
        errs.append(f"{where}.citation: required string (min 3 chars)")
    url = src.get("url")
    if url is not None and (not isinstance(url, str) or not url.startswith("https://")):
        errs.append(f"{where}.url: must start with https://")
    if need_collector:
        dc = src.get("data_collector")
        if not isinstance(dc, str) or len(dc) < 2:
            errs.append(f"{where}.data_collector: required string")
        acc = src.get("accessed_on")
        if acc is not None and (not isinstance(acc, str) or not _DAY_RE.match(acc)):
            errs.append(f"{where}.accessed_on: must be YYYY-MM-DD")


def validate_case(case: object) -> list[str]:
    """Validate one case dict against the v1 schema plus cross-field rules."""
    errs: list[str] = []
    if not isinstance(case, dict):
        return ["case: must be a JSON object"]
    for k in REQUIRED_TOP:
        if k not in case:
            errs.append(f"{k}: required")
    for k in case:
        if k not in REQUIRED_TOP and k not in OPTIONAL_TOP:
            errs.append(f"{k}: unknown field")
    if errs:
        return errs
    if case["schema_version"] != SCHEMA_VERSION:
        errs.append(f"schema_version: must be '{SCHEMA_VERSION}'")
    cid = case["case_id"]
    if not isinstance(cid, str) or not _CASE_ID_RE.match(cid):
        errs.append("case_id: must match ^[A-Z0-9][A-Z0-9_-]{2,63}$")
    synthetic = case["synthetic"]
    if not isinstance(synthetic, bool):
        errs.append("synthetic: must be boolean")
        synthetic = False
    rating = case["rodden_rating"]
    if rating not in RODDEN_RATINGS:
        errs.append(f"rodden_rating: must be one of {list(RODDEN_RATINGS)}")
    if "gender" in case and case["gender"] not in ("M", "F", "O"):
        errs.append("gender: must be M, F or O")

    src = case["source"]
    _check_source(src, "source", need_collector=True, errs=errs)
    consent = case["consent"]
    basis: object = None
    if not isinstance(consent, dict):
        errs.append("consent: must be an object")
    else:
        basis = consent.get("basis")
        if basis not in CONSENT_BASES:
            errs.append(f"consent.basis: must be one of {list(CONSENT_BASES)}")
        note = consent.get("note")
        if not isinstance(note, str) or len(note) < 10:
            errs.append("consent.note: required string (min 10 chars)")
        for k in consent:
            if k not in ("basis", "note"):
                errs.append(f"consent: unknown field '{k}'")

    # Synthetic / real consistency: synthetic data can never pose as a real rated record.
    if synthetic:
        if rating != "SYNTHETIC_UNRATED":
            errs.append("rodden_rating: synthetic cases must use SYNTHETIC_UNRATED")
        if basis != "SYNTHETIC":
            errs.append("consent.basis: synthetic cases must use SYNTHETIC")
        rule = case.get("synthetic_rule")
        if not isinstance(rule, str) or len(rule) < 10:
            errs.append("synthetic_rule: required for synthetic cases")
    else:
        if rating == "SYNTHETIC_UNRATED":
            errs.append("rodden_rating: SYNTHETIC_UNRATED only allowed when synthetic=true")
        if basis == "SYNTHETIC":
            errs.append("consent.basis: SYNTHETIC only allowed when synthetic=true")
        if isinstance(src, dict) and not src.get("url"):
            errs.append("source.url: required for real cases (e.g. Astro-Databank page)")

    birth = case["birth"]
    birth_dt: datetime | None = None
    if not isinstance(birth, dict):
        errs.append("birth: must be an object")
    else:
        for k in BIRTH_REQUIRED:
            if k not in birth:
                errs.append(f"birth.{k}: required")
        for k in birth:
            if k not in BIRTH_REQUIRED:
                errs.append(f"birth: unknown field '{k}'")
        lt = birth.get("local_time")
        if isinstance(lt, str) and _LOCAL_RE.match(lt):
            try:
                birth_dt = datetime.fromisoformat(lt)
            except ValueError:
                errs.append("birth.local_time: not a valid date-time")
        elif "local_time" in birth:
            errs.append("birth.local_time: must be YYYY-MM-DDTHH:MM[:SS] without offset")
        place = birth.get("place")
        if "place" in birth and (not isinstance(place, str) or len(place) < 2):
            errs.append("birth.place: required string")
        lat, lon = birth.get("latitude"), birth.get("longitude")
        if "latitude" in birth and (not _is_number(lat) or not -90 <= float(str(lat)) <= 90):
            errs.append("birth.latitude: number in [-90, 90]")
        if "longitude" in birth and (not _is_number(lon) or not -180 <= float(str(lon)) <= 180):
            errs.append("birth.longitude: number in [-180, 180]")
        zone = birth.get("zone")
        if "zone" in birth:
            try:
                ZoneInfo(str(zone))
            except (ZoneInfoNotFoundError, ValueError):
                errs.append(f"birth.zone: unknown IANA zone '{zone}'")
        unc = birth.get("time_uncertainty_minutes")
        if "time_uncertainty_minutes" in birth and (
            not _is_number(unc) or not 0 <= float(str(unc)) <= 240
        ):
            errs.append("birth.time_uncertainty_minutes: number in [0, 240]")

    ect = case["events_complete_through"]
    ect_d: date | None = None
    if not isinstance(ect, str) or not _DAY_RE.match(ect):
        errs.append("events_complete_through: must be YYYY-MM-DD")
    else:
        try:
            ect_d = date.fromisoformat(ect)
        except ValueError:
            errs.append("events_complete_through: invalid date")
    if birth_dt is not None and ect_d is not None and ect_d <= birth_dt.date():
        errs.append("events_complete_through: must be after birth")

    events = case["events"]
    if not isinstance(events, list) or not events:
        errs.append("events: non-empty list required")
        return errs
    seen: set[str] = set()
    for i, ev in enumerate(events):
        where = f"events[{i}]"
        if not isinstance(ev, dict):
            errs.append(f"{where}: must be an object")
            continue
        missing = [k for k in EVENT_REQUIRED if k not in ev]
        for k in missing:
            errs.append(f"{where}.{k}: required")
        for k in ev:
            if k not in EVENT_REQUIRED:
                errs.append(f"{where}: unknown field '{k}'")
        if missing:
            continue
        eid = ev["event_id"]
        if not isinstance(eid, str) or not eid:
            errs.append(f"{where}.event_id: non-empty string")
        elif eid in seen:
            errs.append(f"{where}.event_id: duplicate '{eid}'")
        else:
            seen.add(eid)
        if ev["domain"] not in EVENT_DOMAINS:
            errs.append(f"{where}.domain: must be one of {list(EVENT_DOMAINS)}")
        prec = ev["date_precision"]
        ds = ev["date"]
        if prec not in DATE_PRECISIONS:
            errs.append(f"{where}.date_precision: must be one of {list(DATE_PRECISIONS)}")
        elif not isinstance(ds, str) or not _PRECISION_RE[str(prec)].match(ds):
            errs.append(f"{where}.date: format does not match precision '{prec}'")
        else:
            try:
                start, _end = event_interval(ds, str(prec))
            except ValueError:
                errs.append(f"{where}.date: invalid calendar date")
            else:
                if birth_dt is not None and start.date() < birth_dt.date().replace(day=1):
                    errs.append(f"{where}.date: before birth")
                if ect_d is not None and start.date() > ect_d:
                    errs.append(f"{where}.date: after events_complete_through")
        desc = ev["description"]
        if not isinstance(desc, str) or len(desc) < 3:
            errs.append(f"{where}.description: required string")
        _check_source(ev["source"], f"{where}.source", need_collector=False, errs=errs)
    return errs


def scoring_eligibility(case: dict[str, Any]) -> Eligibility:
    """Decide the scoring track of a case. Call only after ``validate_case`` returned []."""
    if case.get("synthetic") is True:
        return Eligibility(
            True, "SYNTHETIC_SMOKE", "synthetic case: smoke test only, not published"
        )
    rating = str(case.get("rodden_rating"))
    if rating not in SCORABLE_RATINGS:
        return Eligibility(
            False,
            "REJECTED",
            f"RODDEN_RATING_{rating}_NOT_SCORED: only AA and A birth times are scored",
        )
    return Eligibility(True, "PUBLISHED", f"Rodden {rating}")


def load_cases(directory: Path) -> list[tuple[Path, object]]:
    """Load every ``*.json`` case file under ``directory`` (sorted, non-recursive)."""
    out: list[tuple[Path, object]] = []
    if not directory.is_dir():
        return out
    for p in sorted(directory.glob("*.json")):
        try:
            out.append((p, json.loads(p.read_text(encoding="utf-8"))))
        except json.JSONDecodeError as exc:
            out.append((p, {"__parse_error__": str(exc)}))
    return out
