"""Full Muhurta, Vrat/Festival Calendar, and Samskara Muhurta Scanner (FR-1011, FR-1022, FR-1023)."""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any

from parashar.astrocore.forecast import jd_to_utc
from parashar.astrocore.gochara import chandrabala, tara_bala
from parashar.astrocore.markers import is_combust
from parashar.astrocore.panchang import daily_muhurta, tithi_number
from parashar.astrocore.source2_tables import MUHURTA_EVENTS, MUHURTA_SCORE_RULES
from parashar.contracts.ports import EphemerisConfig, EphemerisPort

_CHOGHADIYA_ORDER = ("Udveg", "Char", "Labh", "Amrit", "Kaal", "Shubh", "Rog")
_CHOGHADIYA_NATURE = {
    "Amrit": "BEST",
    "Shubh": "GOOD",
    "Labh": "GAIN",
    "Char": "NEUTRAL",
    "Udveg": "AVOID",
    "Kaal": "AVOID",
    "Rog": "AVOID",
}
_CHOG_DAY_START = {0: 0, 1: 3, 2: 6, 3: 2, 4: 5, 5: 1, 6: 4}  # Sun=0..Sat=6
_CHALDEAN = ("SU", "VE", "ME", "MO", "SA", "JU", "MA")
_DAY_LORDS_SUN0 = ("SU", "MO", "MA", "ME", "JU", "VE", "SA")
_DISHA_SHOOLA = {
    0: "West",
    1: "East",
    2: "North",
    3: "North",
    4: "South",
    5: "West",
    6: "East",
}
_PANCHAKA_TYPES = {0: "Mrityu", 1: "Agni", 2: "Raj", 3: "Chora", 4: "Roga"}


_BHADRA_NIVAS: dict[int, str] = {
    1: "Swarga",
    2: "Swarga",
    3: "Swarga",
    8: "Swarga",
    4: "Mrityuloka",
    5: "Mrityuloka",
    11: "Mrityuloka",
    12: "Mrityuloka",
    6: "Patala",
    7: "Patala",
    9: "Patala",
    10: "Patala",
}  # AG-09 register mapping; verse reference pending (AG-11)


def full_muhurta(
    sunrise_utc: str | None,
    sunset_utc: str | None,
    weekday_mon0: int,
    moon_nakshatra: int,
    moon_sign: int,
    tithi_num: int,
) -> dict[str, Any]:
    """Choghadiya, Planetary Hora, Panchaka, Bhadra Nivas, and Disha Shoola (FR-1011)."""
    base = daily_muhurta(sunrise_utc, sunset_utc, weekday_mon0)
    sun0 = (weekday_mon0 + 1) % 7
    choghadiya_day: list[dict[str, Any]] = []
    horas: list[dict[str, Any]] = []

    if sunrise_utc and sunset_utc:
        sr = datetime.fromisoformat(sunrise_utc)
        ss = datetime.fromisoformat(sunset_utc)
        slot = (ss - sr) / 8
        start_c = _CHOG_DAY_START[sun0]
        for i in range(8):
            name = _CHOGHADIYA_ORDER[(start_c + i) % 7]
            choghadiya_day.append(
                {
                    "name": name,
                    "nature": _CHOGHADIYA_NATURE[name],
                    "start_utc": (sr + slot * i).isoformat(),
                    "end_utc": (sr + slot * (i + 1)).isoformat(),
                }
            )
        hora_len = (ss - sr) / 12
        day_lord = _DAY_LORDS_SUN0[sun0]
        h_idx = _CHALDEAN.index(day_lord)
        for i in range(12):
            horas.append(
                {
                    "hora": i + 1,
                    "lord": _CHALDEAN[(h_idx + i) % 7],
                    "start_utc": (sr + hora_len * i).isoformat(),
                    "end_utc": (sr + hora_len * (i + 1)).isoformat(),
                }
            )

    panchaka = moon_nakshatra >= 23
    panchaka_kind = _PANCHAKA_TYPES[sun0 % 5] if panchaka else None
    bhadra_nivas = _BHADRA_NIVAS[moon_sign]

    return {
        **base,
        "disha_shoola": _DISHA_SHOOLA[sun0],
        "panchaka": {"active": panchaka, "type": panchaka_kind},
        "bhadra_nivas": bhadra_nivas,
        "choghadiya_day": choghadiya_day,
        "planetary_horas_day": horas,
    }


def vrat_calendar(
    eph: EphemerisPort,
    config: EphemerisConfig,
    jd0: float,
    jd1: float,
) -> list[dict[str, Any]]:
    """Compute Ekadashi, Pradosh, Sankashti, Purnima, Amavasya, and Sankranti dates (FR-1022)."""
    n_days = max(1, int(jd1 - jd0) + 1)
    jds = [jd0 + i for i in range(n_days)]
    lons = eph.longitudes(jds, config, ["SU", "MO"])
    events: list[dict[str, Any]] = []
    prev_su_sign = int(lons["SU"][0] // 30) + 1

    for i, jd in enumerate(jds):
        su, mo = lons["SU"][i], lons["MO"][i]
        t = tithi_number(mo, su)
        dt_str = jd_to_utc(jd).date().isoformat()
        if t in (11, 26):
            events.append({"date": dt_str, "vrat": "Ekadashi", "tithi": t})
        elif t in (13, 28):
            events.append({"date": dt_str, "vrat": "Pradosh", "tithi": t})
        elif t == 19:
            events.append({"date": dt_str, "vrat": "Sankashti Chaturthi", "tithi": t})
        elif t == 15:
            events.append({"date": dt_str, "vrat": "Purnima", "tithi": t})
        elif t == 30:
            events.append({"date": dt_str, "vrat": "Amavasya", "tithi": t})

        su_sign = int(su // 30) + 1
        if i > 0 and su_sign != prev_su_sign:
            events.append({"date": dt_str, "vrat": "Sankranti", "sign": su_sign})
        prev_su_sign = su_sign
    return events


def samskara_muhurta_scan(
    eph: EphemerisPort,
    config: EphemerisConfig,
    jd0: float,
    days: int,
    natal_moon_nak: int,
    natal_moon_sign: int,
) -> list[dict[str, Any]]:
    """Find auspicious Samskara dates checking Tara/Chandrabala, Tithi, and Guru/Shukra Moudhya (FR-1023)."""
    jds = [jd0 + i for i in range(days)]
    lons = eph.longitudes(jds, config, ["SU", "MO", "JU", "VE"])
    good_tithis = {2, 3, 5, 7, 10, 11, 12, 13, 17, 18, 20, 22, 25, 27}
    results: list[dict[str, Any]] = []

    for i, jd in enumerate(jds):
        su, mo, ju, ve = lons["SU"][i], lons["MO"][i], lons["JU"][i], lons["VE"][i]
        guru_moudhya = is_combust("JU", ju, su, False)
        shukra_moudhya = is_combust("VE", ve, su, False)
        if guru_moudhya or shukra_moudhya:
            continue
        t = tithi_number(mo, su)
        mo_nak = int(mo // (360.0 / 27.0)) + 1
        mo_sign = int(mo // 30.0) + 1
        tb = tara_bala(mo_nak, natal_moon_nak)
        cb = chandrabala(mo_sign, natal_moon_sign)
        if t in good_tithis and tb["auspicious"] and cb["auspicious"]:
            results.append(
                {
                    "date": (jd_to_utc(jd) + timedelta(hours=5, minutes=30)).date().isoformat(),
                    "tithi": t,
                    "nakshatra": mo_nak,
                    "tara": tb["name"]["en"],
                    "chandrabala_house": cb["house_from_moon"],
                }
            )
    return results


def list_muhurta_events(category: str | None = None) -> list[dict[str, Any]]:
    """Return electional Muhurta event definitions (118 events across 14 categories)."""
    if not category:
        return list(MUHURTA_EVENTS)
    cat = category.strip().upper()
    return [e for e in MUHURTA_EVENTS if str(e["Category"]).upper() == cat]


def score_muhurta_event(
    mcode: str,
    active_elements: set[str] | list[str],
    dosha_elements: set[str] | list[str] | None = None,
) -> dict[str, Any]:
    """Score a Muhurta event against active Panchanga/electional elements and dosha penalties."""
    code = mcode.strip().upper()
    event = next((e for e in MUHURTA_EVENTS if str(e["MCODE"]).upper() == code), None)
    if event is None:
        raise ValueError(f"Unknown Muhurta MCODE: {mcode}")

    active = {el.strip() for el in active_elements}
    doshas = {el.strip() for el in (dosha_elements or ())}
    rule_weights = {str(r["Element"]): int(r["Presence"]) for r in MUHURTA_SCORE_RULES}

    weights: dict[str, int] = {}
    for pair in str(event["SCORE"]).split(","):
        if ":" in pair:
            el, val = pair.split(":", 1)
            weights[el.strip()] = int(val)

    earned = sum(w for el, w in weights.items() if el in active)
    penalty = sum(abs(rule_weights.get(d, -10)) for d in doshas if d in active or d in doshas)
    max_score = int(event["MaxScore"]) or sum(weights.values()) or 100
    net_score = max(0, min(max_score, earned - penalty))
    ratio = round(net_score / max_score, 3) if max_score > 0 else 0.0
    return {
        "mcode": event["MCODE"],
        "name": event["MNAME"],
        "category": event["Category"],
        "max_score": max_score,
        "earned": earned,
        "penalty": penalty,
        "net_score": net_score,
        "ratio": ratio,
        "auspicious": ratio >= 0.6 and penalty == 0,
    }
