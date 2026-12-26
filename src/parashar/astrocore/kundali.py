"""Birth-chart service: local birth data to charts, Dasha and a reproducibility manifest.

Orchestrates timeephem (L1) and astrocore (L2). Time mode EXACT only (uncertainty modes: Lane 3).
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from datetime import datetime
from fractions import Fraction
from typing import Any

from parashar.astrocore.avakhada import avakhada
from parashar.astrocore.bhava import (
    BhavaSystem,
    build_chalit_from_starts,
    chalit_house_from_starts,
    resolve_bhava,
)
from parashar.astrocore.charts import Chart, build_chandra, build_d1, build_d9
from parashar.astrocore.dasha import (
    YEAR_DAYS_360,
    YEAR_DAYS_365_25,
    YEAR_DAYS_365_2425,
    DashaBalanceMode,
    DashaResult,
    Period,
    build_dasha,
    to_datetime,
)
from parashar.astrocore.markers import markers_for
from parashar.astrocore.naamakshar import syllable_for
from parashar.astrocore.panchang import compute_panchang
from parashar.astrocore.positions import classify, format_dms
from parashar.contracts.dignity import GRAHAS_7, relation_code
from parashar.contracts.panchang import SIGN_LORD
from parashar.contracts.ports import PORTS_VERSION, EphemerisConfig, EphemerisPort
from parashar.contracts.zodiac import NAKSHATRAS, SIGNS
from parashar.timeephem.timeconv import (
    Fold,
    ResolvedTime,
    format_jd,
    julian_day_ut,
    resolve_lmt,
    resolve_manual,
    resolve_tzdb,
)

ENGINE_VERSION = "0.1.0"
YEAR_LENGTHS = {
    "365.25": YEAR_DAYS_365_25,
    "365.2425": YEAR_DAYS_365_2425,
    "360": YEAR_DAYS_360,
}
PLANET_ORDER = ("SU", "MO", "MA", "ME", "JU", "VE", "SA", "RA", "KE")


@dataclass(frozen=True)
class BirthInput:
    local: datetime  # naive local civil time
    latitude: float
    longitude: float  # east positive
    zone: str | None = None  # IANA id; used unless manual_offset_seconds or use_lmt is set
    fold: Fold | None = None
    manual_offset_seconds: int | None = None
    use_lmt: bool = False
    year_length: str = "365.25"  # decision D-04
    bhava_system: BhavaSystem = "SRIPATI"  # decision D-03 / FR-308
    dasha_balance_mode: DashaBalanceMode = "ANGULAR"


@dataclass(frozen=True)
class Kundali:
    manifest: dict[str, Any]
    planets: list[dict[str, Any]]
    lagna: dict[str, Any]
    charts: dict[str, Chart]
    dasha: DashaResult
    birth_utc: datetime
    naam_akshar: dict[str, str]
    panchang: dict[str, Any]
    avakhada: dict[str, Any]
    chalit_madhyas: list[float]


def _resolve(inp: BirthInput, *, historical_research: bool = False) -> ResolvedTime:
    if inp.manual_offset_seconds is not None:
        return resolve_manual(inp.local, inp.manual_offset_seconds)
    if inp.use_lmt:
        return resolve_lmt(inp.local, inp.longitude)
    if inp.zone is None:
        raise ValueError("zone, manual_offset_seconds or use_lmt is required")
    return resolve_tzdb(inp.local, inp.zone, inp.fold, historical_research=historical_research)


def canonical_json(obj: Any) -> str:
    """Sorted keys, fixed separators, UTF-8 (NFR-201). Floats must be pre-formatted strings."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def fingerprint(obj: Any) -> str:
    return hashlib.sha256(canonical_json(obj).encode("utf-8")).hexdigest()


def _fmt(x: float, places: int = 6) -> str:
    return f"{x:.{places}f}"


def compute_kundali(
    inp: BirthInput,
    eph: EphemerisPort,
    config: EphemerisConfig | None = None,
    versions: dict[str, str] | None = None,
    include_panchang: bool = True,
    *,
    historical_research: bool = False,
) -> Kundali:
    cfg = config or EphemerisConfig()
    if inp.year_length not in YEAR_LENGTHS:
        raise ValueError(f"year_length must be one of {sorted(YEAR_LENGTHS)}")
    resolved = _resolve(inp, historical_research=historical_research)
    jd_exact = julian_day_ut(resolved.utc)
    jd_ut = float(jd_exact)

    positions = {p.body: p for p in eph.positions(jd_ut, cfg)}
    ay_val = eph.ayanamsa_value(jd_ut, cfg)
    asc_lon = eph.ascendant(jd_ut, inp.latitude, inp.longitude, cfg)
    mc_lon = eph.midheaven(jd_ut, inp.longitude, cfg)
    madhyas, starts, bhava_fallback = resolve_bhava(
        inp.bhava_system, asc_lon, mc_lon, inp.latitude, ay_val
    )
    sun_lon = positions["SU"].longitude

    planets: list[dict[str, Any]] = []
    for pid in PLANET_ORDER:
        p = positions[pid]
        place = classify(p.longitude)
        m = markers_for(pid, p.longitude, p.speed, sun_lon)
        planets.append(
            {
                "id": pid,
                "longitude": _fmt(p.longitude),
                "speed": _fmt(p.speed),
                "sign": place.sign,
                "sign_name": SIGNS[place.sign - 1][0],
                "degree": format_dms(place.deg_in_sign),
                "nakshatra": place.nakshatra,
                "nakshatra_name": NAKSHATRAS[place.nakshatra - 1][0],
                "pada": place.pada,
                "retrograde": m.retrograde,
                "combust": m.combust,
                "dignity": m.dignity,
                "vargottama": m.vargottama,
                "house_whole": (place.sign - classify(asc_lon).sign) % 12 + 1,
                "house_chalit": chalit_house_from_starts(p.longitude, starts),
            }
        )
    sign_map = {str(row["id"]): int(row["sign"]) for row in planets if row["id"] in GRAHAS_7}
    for row in planets:
        rid = str(row["id"])
        lord = SIGN_LORD[int(row["sign"]) - 1]
        row["sign_lord"] = lord
        row["relation_to_sign_lord"] = (
            relation_code(rid, lord, sign_map) if rid in sign_map and lord in sign_map else None
        )
    asc_place = classify(asc_lon)
    lagna = {
        "longitude": _fmt(asc_lon),
        "sign": asc_place.sign,
        "sign_name": SIGNS[asc_place.sign - 1][0],
        "degree": format_dms(asc_place.deg_in_sign),
        "nakshatra": asc_place.nakshatra,
        "pada": asc_place.pada,
    }

    lons = {pid: positions[pid].longitude for pid in PLANET_ORDER}
    charts = {
        "D1": build_d1(asc_lon, lons),
        "CHANDRA": build_chandra(lons),
        "D9": build_d9(asc_lon, lons),
        "CHALIT": build_chalit_from_starts(madhyas, starts, {**lons, "AS": asc_lon}),
    }
    panchang = (
        compute_panchang(eph, cfg, jd_ut, inp.latitude, inp.longitude, int(resolved.offset_seconds))
        if include_panchang
        else {}
    )
    dasha = build_dasha(
        lons["MO"],
        YEAR_LENGTHS[inp.year_length],
        balance_mode=inp.dasha_balance_mode,
        bhayat_seconds=float(panchang["bhayat"]["seconds"]) if "bhayat" in panchang else None,
        bhabhog_seconds=float(panchang["bhabhog"]["seconds"]) if "bhabhog" in panchang else None,
    )

    manifest_core = {
        "input": {
            "local": inp.local.isoformat(),
            "latitude": _fmt(inp.latitude, 4),
            "longitude": _fmt(inp.longitude, 4),
            "zone": inp.zone,
            "fold": inp.fold,
            "manual_offset_seconds": inp.manual_offset_seconds,
            "use_lmt": inp.use_lmt,
            "time_mode": "EXACT",
        },
        "time": {
            "utc": resolved.utc.isoformat(),
            "offset_seconds": str(resolved.offset_seconds),
            "offset_source": resolved.source,
            "jd_ut": format_jd(jd_exact),
            "delta_t_seconds": _fmt(eph.delta_t(jd_ut), 3),
            "delta_t_uncertainty_seconds": _fmt(eph.delta_t_uncertainty(jd_ut), 3),
        },
        "config": {
            "ayanamsa": cfg.ayanamsa,
            "ayanamsa_id": f"SKYFIELD_{'KRISHNAMURTI' if cfg.ayanamsa == 'KP' else cfg.ayanamsa}",
            "ayanamsa_value": _fmt(ay_val),
            "ayanamsa_includes_nutation": cfg.ayanamsa_includes_nutation,
            "node": cfg.node,
            "house_system_d1": "WHOLE_SIGN",
            "bhava_system": inp.bhava_system,
            "bhava_fallback": bhava_fallback,
            "dasha_year_days": inp.year_length,
            "dasha_balance_mode": dasha.balance_mode,
            "school_settings": {
                "moolatrikona_moon_range_deg": "3-30",
                "budhaditya_requires_uncombust_mercury": True,
                "kemadruma_cancellation": "PLANET_IN_KENDRA_FROM_LAGNA_OR_MOON",
                "bhadra_nivas_table": "AG-09_REGISTER",
                "d45_start_rule": "ASSUMED_UNVALIDATED",
                "rahu_ketu_dignity": "NOT_MARKED",
                "rahu_ketu_special_aspects": "NOT_VERIFIED",
                "paksha_used_in_evidence": True,
            },
        },
        "versions": {
            "engine": ENGINE_VERSION,
            "ports": PORTS_VERSION,
            **(versions or {}),
        },
    }
    manifest = {**manifest_core, "fingerprint": fingerprint(manifest_core)}
    moon = classify(lons["MO"])
    en, hi = syllable_for(moon.nakshatra, moon.pada)
    return Kundali(
        manifest,
        planets,
        lagna,
        charts,
        dasha,
        resolved.utc,
        {"en": en, "hi": hi},
        panchang,
        avakhada(lons["MO"]),
        madhyas,
    )


def dasha_rows(k: Kundali) -> list[dict[str, Any]]:
    """Flatten the 3-level Dasha for output; boundaries truncated to 1 s (FR-406)."""

    def row(p: Period) -> dict[str, Any]:
        return {
            "level": p.level,
            "lords": list(p.lords),
            "start": to_datetime(k.birth_utc, p.start).isoformat(),
            "end": to_datetime(k.birth_utc, p.end).isoformat(),
        }

    rows: list[dict[str, Any]] = []
    for maha in k.dasha.maha:
        rows.append(row(maha))
        for antar in maha.children:
            rows.append(row(antar))
            rows.extend(row(pd) for pd in antar.children)
    return rows


__all__ = ["BirthInput", "Fraction", "Kundali", "canonical_json", "compute_kundali", "dasha_rows"]
