"""Birth-time sensitivity and uncertainty analysis (FR-201..FR-210)."""

from __future__ import annotations

import itertools
from dataclasses import replace
from datetime import datetime, time, timedelta
from typing import Any, Literal

from parashar.astrocore.annual_timing import offset
from parashar.astrocore.bhava import chalit_house, sripati_madhyas
from parashar.astrocore.dasha import build_dasha, running_at, to_datetime
from parashar.astrocore.forecast import jd_to_utc
from parashar.astrocore.kundali import (
    PLANET_ORDER,
    YEAR_LENGTHS,
    BirthInput,
    _resolve,
    compute_kundali,
)
from parashar.astrocore.naamakshar import syllable_for
from parashar.astrocore.panchang import karana_index, tithi_number, yoga_number
from parashar.astrocore.positions import classify
from parashar.astrocore.vargas import navamsa_sign, varga_sign
from parashar.contracts.ports import EphemerisConfig, EphemerisPort
from parashar.contracts.zodiac import NAKSHATRAS, SIGNS
from parashar.timeephem.timeconv import julian_day_ut

TimeMode = Literal["EXACT", "APPROX", "UNKNOWN"]
_LAGNA_ARTIFACTS = frozenset(
    {"lagna_sign", "lagna_nakshatra", "lagna_pada", "d9_lagna", "chalit", "d1_houses"}
)


def snapshot(inp: BirthInput, eph: EphemerisPort, cfg: EphemerisConfig) -> dict[str, Any]:
    k = compute_kundali(inp, eph, cfg, include_panchang=False)
    moon = next(p for p in k.planets if p["id"] == "MO")
    return {
        "lagna_sign": k.lagna["sign_name"],
        "d9_lagna": k.charts["D9"].cells[0].rashi,
        "moon_sign": moon["sign_name"],
        "moon_nakshatra": moon["nakshatra_name"],
        "moon_pada": moon["pada"],
        "naam_akshar": k.naam_akshar["en"],
        "birth_dasha_lord": k.dasha.birth_lord,
    }


def scan(
    inp: BirthInput,
    eph: EphemerisPort,
    cfg: EphemerisConfig | None = None,
    minutes: int = 60,
) -> tuple[list[dict[str, Any]], list[tuple[int, dict[str, Any]]]]:
    """Return (changes, samples): changes are rows {offset_min, key, from, to}."""
    cfg = cfg or EphemerisConfig()
    samples: list[tuple[int, dict[str, Any]]] = []
    for m in range(-minutes, minutes + 1):
        local = inp.local + timedelta(minutes=m)
        samples.append((m, snapshot(replace(inp, local=local), eph, cfg)))
    changes: list[dict[str, Any]] = []
    for (_, a), (m, b) in itertools.pairwise(samples):
        for key in a:
            if a[key] != b[key]:
                changes.append({"offset_min": m, "key": key, "from": a[key], "to": b[key]})
    return changes, samples


def _window_bounds(
    inp: BirthInput, mode: TimeMode, window_minutes: int | None
) -> tuple[datetime, datetime, int | None]:
    if mode == "EXACT":
        return inp.local, inp.local, None
    if mode == "APPROX":
        if window_minutes is None or not (1 <= window_minutes <= 720):
            raise ValueError("window_minutes must be between 1 and 720 for APPROX mode (FR-202)")
        delta = timedelta(minutes=window_minutes)
        return inp.local - delta, inp.local + delta, window_minutes
    if mode == "UNKNOWN":
        day = inp.local.date()
        return datetime.combine(day, time(0, 0, 0)), datetime.combine(day, time(23, 59, 59)), None
    raise ValueError(f"unsupported time_mode: {mode}")


def _state_from_lons(
    jd_ut: float,
    pos: dict[str, float],
    inp: BirthInput,
    eph: EphemerisPort,
    cfg: EphemerisConfig,
    include_lagna: bool = True,
) -> dict[str, Any]:
    moon_p = classify(pos["MO"])
    dasha = build_dasha(pos["MO"], YEAR_LENGTHS[inp.year_length])
    maha = dasha.maha[0]
    antar = maha.children[0]
    pratyantar = antar.children[0]

    state: dict[str, Any] = {
        "moon_sign": SIGNS[moon_p.sign - 1][0],
        "moon_nakshatra": NAKSHATRAS[moon_p.nakshatra - 1][0],
        "moon_pada": moon_p.pada,
        "naam_akshar": syllable_for(moon_p.nakshatra, moon_p.pada)[0],
        "tithi": tithi_number(pos["MO"], pos["SU"]),
        "yoga": yoga_number(pos["MO"], pos["SU"]),
        "karana": karana_index(pos["MO"], pos["SU"]),
        "birth_dasha_lord": maha.lords[0],
        "birth_dasha_antar": antar.lords[1],
        "birth_dasha_pratyantar": pratyantar.lords[2],
    }
    asc_p = None
    madhyas: list[float] = []
    if include_lagna:
        asc = eph.ascendant(jd_ut, inp.latitude, inp.longitude, cfg)
        mc = eph.midheaven(jd_ut, inp.longitude, cfg)
        madhyas = sripati_madhyas(asc, mc)
        asc_p = classify(asc)
        state["lagna_sign"] = SIGNS[asc_p.sign - 1][0]
        state["lagna_nakshatra"] = NAKSHATRAS[asc_p.nakshatra - 1][0]
        state["lagna_pada"] = asc_p.pada
        state["d9_lagna"] = navamsa_sign(asc)
    else:
        state["lagna_sign"] = None
        state["lagna_nakshatra"] = None
        state["lagna_pada"] = None
        state["d9_lagna"] = None

    for pid in PLANET_ORDER:
        lon = pos[pid]
        p = classify(lon)
        state[f"{pid}_d1_sign"] = p.sign
        state[f"{pid}_d9_sign"] = navamsa_sign(lon)
        if asc_p is not None:
            state[f"{pid}_house_whole"] = (p.sign - asc_p.sign) % 12 + 1
            state[f"{pid}_house_chalit"] = chalit_house(lon, madhyas)
        else:
            state[f"{pid}_house_whole"] = None
            state[f"{pid}_house_chalit"] = None
    return state


def _state_at(
    jd_ut: float,
    inp: BirthInput,
    eph: EphemerisPort,
    cfg: EphemerisConfig,
    include_lagna: bool = True,
) -> dict[str, Any]:
    pos = {p.body: p.longitude for p in eph.positions(jd_ut, cfg)}
    return _state_from_lons(jd_ut, pos, inp, eph, cfg, include_lagna=include_lagna)


def _bisect_change(
    jd_lo: float,
    jd_hi: float,
    key: str,
    val_lo: Any,
    inp: BirthInput,
    eph: EphemerisPort,
    cfg: EphemerisConfig,
    include_lagna: bool = True,
    iters: int = 16,
) -> float:
    for _ in range(iters):
        mid = 0.5 * (jd_lo + jd_hi)
        if _state_at(mid, inp, eph, cfg, include_lagna=include_lagna)[key] == val_lo:
            jd_lo = mid
        else:
            jd_hi = mid
    return 0.5 * (jd_lo + jd_hi)


def analyze_uncertainty(
    inp: BirthInput,
    eph: EphemerisPort,
    cfg: EphemerisConfig | None = None,
    mode: TimeMode = "APPROX",
    window_minutes: int | None = 30,
    step_seconds: int = 60,
) -> dict[str, Any]:
    """Root-find watched state transitions across the uncertainty window (FR-201..FR-210)."""
    cfg = cfg or EphemerisConfig()
    local_start, local_end, width = _window_bounds(inp, mode, window_minutes)
    res_start = _resolve(replace(inp, local=local_start))
    res_end = _resolve(replace(inp, local=local_end))
    jd_start = float(julian_day_ut(res_start.utc))
    jd_end = float(julian_day_ut(res_end.utc))

    if mode == "EXACT" or jd_end <= jd_start:
        state = _state_at(jd_start, inp, eph, cfg)
        return {
            "time_mode": "EXACT",
            "window": {
                "start_utc": res_start.utc.isoformat(),
                "end_utc": res_end.utc.isoformat(),
                "half_width_minutes": None,
            },
            "change_instants": [],
            "artifacts": {k: {"status": "STABLE", "value": v} for k, v in state.items()},
        }

    step_days = step_seconds / 86400.0
    grid: list[float] = []
    cur = jd_start
    while cur < jd_end:
        grid.append(cur)
        cur += step_days
    grid.append(jd_end)

    include_lagna = mode != "UNKNOWN"
    lon_series = eph.longitudes(grid, cfg, PLANET_ORDER)
    states = [
        _state_from_lons(
            jd,
            {pid: lon_series[pid][idx] for pid in PLANET_ORDER},
            inp,
            eph,
            cfg,
            include_lagna=include_lagna,
        )
        for idx, jd in enumerate(grid)
    ]
    keys = list(states[0].keys())
    per_key_changes: dict[str, list[dict[str, Any]]] = {k: [] for k in keys}
    all_changes: list[dict[str, Any]] = []

    for i in range(len(grid) - 1):
        jd_a, jd_b = grid[i], grid[i + 1]
        s_a, s_b = states[i], states[i + 1]
        for key in keys:
            if s_a[key] != s_b[key]:
                jd_cross = _bisect_change(
                    jd_a, jd_b, key, s_a[key], inp, eph, cfg, include_lagna=include_lagna
                )
                ev = {
                    "key": key,
                    "instant_utc": jd_to_utc(jd_cross).isoformat(),
                    "jd_ut": round(jd_cross, 8),
                    "from": s_a[key],
                    "to": s_b[key],
                }
                per_key_changes[key].append(ev)
                all_changes.append(ev)

    all_changes.sort(key=lambda c: c["jd_ut"])
    flag_text = (
        f"UNKNOWN mode ({local_start.time().isoformat()}-{local_end.time().isoformat()} local)"
        if mode == "UNKNOWN"
        else f"APPROX mode (+/-{width} min)"
    )

    total_jd = jd_end - jd_start
    artifacts: dict[str, Any] = {}
    for key in keys:
        is_lagna_dep = key in _LAGNA_ARTIFACTS or key.endswith(("_house_whole", "_house_chalit"))
        if mode == "UNKNOWN" and is_lagna_dep:
            artifacts[key] = {"status": "SUPPRESSED", "flag": flag_text}
            continue
        evs = per_key_changes[key]
        if not evs:
            artifacts[key] = {"status": "STABLE", "value": states[0][key]}
            continue
        bounds = [jd_start, *[e["jd_ut"] for e in evs], jd_end]
        vals = [states[0][key], *[e["to"] for e in evs]]
        alts = []
        for idx, val in enumerate(vals):
            b0, b1 = bounds[idx], bounds[idx + 1]
            alts.append(
                {
                    "value": val,
                    "start_utc": jd_to_utc(b0).isoformat(),
                    "end_utc": jd_to_utc(b1).isoformat(),
                    "fraction": round((b1 - b0) / total_jd, 6),
                }
            )
        artifacts[key] = {"status": "VARIABLE", "flag": flag_text, "alternatives": alts}

    # FR-208: Dasha balance and boundaries as intervals [start, end]
    pos_start = {p.body: p.longitude for p in eph.positions(jd_start, cfg)}
    pos_end = {p.body: p.longitude for p in eph.positions(jd_end, cfg)}
    d_start = build_dasha(pos_start["MO"], YEAR_LENGTHS[inp.year_length])
    d_end = build_dasha(pos_end["MO"], YEAR_LENGTHS[inp.year_length])
    bal_a, bal_b = float(d_start.balance_years), float(d_end.balance_years)
    dasha_intervals = {
        "balance_years_interval": [f"{min(bal_a, bal_b):.6f}", f"{max(bal_a, bal_b):.6f}"],
        "maha_start_lord_range": [d_start.birth_lord, d_end.birth_lord],
        "maha_end_intervals": [
            {
                "lord": m1.lords[0],
                "end_interval": sorted(
                    [
                        to_datetime(res_start.utc, m1.end).isoformat(),
                        to_datetime(res_end.utc, m2.end).isoformat(),
                    ]
                ),
            }
            for m1, m2 in zip(d_start.maha, d_end.maha, strict=True)
        ],
    }

    return {
        "time_mode": mode,
        "window": {
            "start_utc": res_start.utc.isoformat(),
            "end_utc": res_end.utc.isoformat(),
            "half_width_minutes": width,
        },
        "change_instants": all_changes,
        "artifacts": artifacts,
        "dasha_intervals": dasha_intervals,
    }


_DIVISIONS = (1, 2, 3, 4, 7, 9, 10, 12, 16, 20, 24, 27, 30, 40, 45, 60)
STABILITY_KEYS = ("lagna", "bhava_chalit", *(f"d{d}" for d in _DIVISIONS))


def calculate_stability(
    inp: BirthInput,
    eph: EphemerisPort,
    cfg: EphemerisConfig | None = None,
    interval_minutes: int = 0,
    *,
    period_instant: datetime | None = None,
) -> dict[str, Any]:
    """Perturbation-derived birth-time stability across [-interval_minutes, +interval_minutes]."""
    cfg = cfg or EphemerisConfig()
    if interval_minutes <= 0:
        return {
            **dict.fromkeys(STABILITY_KEYS, 1.0),
            "birth_time_interval_minutes": 0,
            "method": "EXACT",
        }

    nominal = compute_kundali(inp, eph, cfg, include_panchang=False)
    nom_lagna = int(nominal.lagna["sign"])
    nom_chalit = tuple(int(p["house_chalit"]) for p in nominal.planets)
    nominal_signs = {d: varga_sign(float(nominal.lagna["longitude"]), d) for d in _DIVISIONS}

    # Sample at 30-second resolution (capped at 41 points for fast API latency, always including endpoints)
    total_sec = interval_minutes * 120
    step_sec = max(30, total_sec // 40)
    offsets = list(range(-interval_minutes * 60, interval_minutes * 60 + 1, step_sec))
    if interval_minutes * 60 not in offsets:
        offsets.append(interval_minutes * 60)

    def active(k: Any) -> tuple[str, ...]:
        if period_instant is None or period_instant < k.birth_utc:
            return ()
        path = running_at(k.dasha, offset(period_instant, k.birth_utc))
        return path[-1].lords if len(path) == 3 else ()

    nominal_period = active(nominal)
    period_counts = [0, 0, 0]
    c_lagna = c_chalit = 0
    matches = dict.fromkeys(_DIVISIONS, 0)
    for sec in offsets:
        k_s = compute_kundali(
            replace(inp, local=inp.local + timedelta(seconds=sec)), eph, cfg, include_panchang=False
        )
        if period_instant is not None:
            current = active(k_s)
            for i in range(3):
                if current and current[: i + 1] == nominal_period[: i + 1]:
                    period_counts[i] += 1
        lon_s = float(k_s.lagna["longitude"])
        if int(k_s.lagna["sign"]) == nom_lagna:
            c_lagna += 1
        if tuple(int(p["house_chalit"]) for p in k_s.planets) == nom_chalit:
            c_chalit += 1
        for div, nominal_sign in nominal_signs.items():
            if varga_sign(lon_s, div) == nominal_sign:
                matches[div] += 1

    n = len(offsets)
    return {
        "lagna": round(c_lagna / n, 4),
        "bhava_chalit": round(c_chalit / n, 4),
        **{f"d{div}": round(count / n, 4) for div, count in matches.items()},
        "birth_time_interval_minutes": interval_minutes,
        "method": "TIME_PERTURBATION",
        **(
            {
                "period_stability": {
                    k: round(count / n, 4)
                    for k, count in zip(("md", "ad", "pd"), period_counts, strict=True)
                }
            }
            if period_instant is not None
            else {}
        ),
    }
