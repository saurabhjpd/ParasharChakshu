"""Shadbala (BPHS Ch. 27), Ekadhipatya Shodhana and sunrise-based Vara for Rahukaal.

Three layers:
1. Pure rule tests (Ekadhipatya branches, Vara helper, invariants) - always run.
2. Hard-coded regression values for three of the 50 synthetic charts (computed once with
   data/de440s.bsp) - always run, no PyJHora needed.
3. A live cross-check against PyJHora 5.0.8 `jhora.horoscope.chart.strength` over all 50
   synthetic charts - skipped when `jhora` is not importable. PyJHora is a dev-only oracle and
   is never imported by the product. Where PyJHora departs from BPHS (or has an arithmetic
   slip) the reference value is mapped before comparing; each mapping is named below.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any
from zoneinfo import ZoneInfo

import pytest

from parashar.astrocore.kundali import BirthInput, compute_kundali
from parashar.astrocore.panchang import daily_muhurta, vara_index_at, vara_weekday_mon0
from parashar.astrocore.strength import (
    ekadhipatya_pair,
    shadbala_summary,
    shodhana_and_pinda,
)
from parashar.contracts.dignity import MOOLATRIKONA
from parashar.timeephem.ephemeris import EphemerisMissing, SkyfieldEphemeris
from tests.oracle.charts50 import CHARTS50

G7 = ("SU", "MO", "MA", "ME", "JU", "VE", "SA")


@pytest.fixture(scope="module")
def eph() -> SkyfieldEphemeris:
    """PARASHAR_EPHEMERIS_KERNEL if set (de440s.bsp locally), else skyfield-data DE421 (CI)."""
    try:
        return SkyfieldEphemeris()
    except EphemerisMissing as exc:
        pytest.skip(str(exc))


def _in_range(eph: SkyfieldEphemeris, local: datetime) -> bool:
    jd = 2451545.0 + (local - datetime(2000, 1, 1, 12)).total_seconds() / 86400.0
    return eph.jd_min + 3.0 < jd < eph.jd_max - 3.0


def _kundali(eph: SkyfieldEphemeris, local: datetime, lat: float, lon: float, zone: str) -> Any:
    return compute_kundali(BirthInput(local=local, latitude=lat, longitude=lon, zone=zone), eph)


# --------------------------------------------------------------------------------------------
# 1. Ekadhipatya Shodhana: every branch of the Santhanam rule set
# --------------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("a", "b", "occ_a", "occ_b", "expected"),
    [
        (4, 2, True, True, (4, 2)),  # both occupied: no change
        (3, 3, False, False, (0, 0)),  # both empty, equal: both 0
        (5, 2, False, False, (2, 2)),  # both empty, unequal: both the smaller
        (3, 3, True, False, (3, 0)),  # one occupied, equal: empty one 0
        (3, 3, False, True, (0, 3)),
        (5, 2, True, False, (5, 0)),  # occupied larger: empty one 0
        (2, 5, False, True, (0, 5)),
        (2, 5, True, False, (2, 2)),  # occupied smaller: empty one reduced to occupied value
        (5, 2, False, True, (2, 2)),
    ],
)
def test_ekadhipatya_pair_branches(
    a: int, b: int, occ_a: bool, occ_b: bool, expected: tuple[int, int]
) -> None:
    assert ekadhipatya_pair(a, b, occ_a, occ_b) == expected


def test_ekadhipatya_skips_cancer_leo_and_uses_pairs() -> None:
    # After Trikona Shodhana nothing changes for an all-zero trine; craft values directly.
    bav = {p: [3, 2, 1, 4, 5, 0, 0, 0, 0, 0, 0, 0] for p in G7}
    # Trines (0,4,8) -> min 0 ... keep values with zeros in each trine so Trikona is a no-op.
    signs = {p: 1 for p in G7}  # every planet in Aries (sign 1) -> only Aries occupied
    out = shodhana_and_pinda(bav, signs)["SU"]["reduced"]
    # Aries (occupied, 3) vs Scorpio (empty, 0): occupied larger -> Scorpio 0 (already 0).
    assert out[0] == 3 and out[7] == 0
    # Taurus (empty, 2) / Libra (empty, 0): unequal, both empty -> both 0 (the smaller).
    assert out[1] == 0 and out[6] == 0
    # Gemini (1) / Virgo (0): both empty -> both 0.
    assert out[2] == 0 and out[5] == 0
    # Cancer (4) and Leo (5) are single-lord signs: untouched.
    assert out[3] == 4 and out[4] == 5


# --------------------------------------------------------------------------------------------
# 2. Sunrise-based Vara for Rahukaal (pre-sunrise birth belongs to the previous weekday)
# --------------------------------------------------------------------------------------------


def test_rahukaal_uses_sunrise_vara_for_pre_sunrise_birth(eph: SkyfieldEphemeris) -> None:
    # 2024-01-01 is a Monday; 05:00 IST in Delhi is before sunrise (about 07:14 IST).
    local = datetime(2024, 1, 1, 5, 0)
    k = _kundali(eph, local, 28.6139, 77.2090, "Asia/Kolkata")
    assert local.weekday() == 0  # civil Monday
    assert k.panchang["vara"]["lord"] == "SU"  # Vara is still Sunday
    mon0 = vara_weekday_mon0(k.panchang, local.weekday())
    assert mon0 == 6
    jd = float(k.manifest["time"]["jd_ut"])
    assert vara_index_at(eph, jd, 28.6139, 77.2090, 19800) == 0  # 0 = Sunday
    assert vara_index_at(eph, jd, 28.6139, 77.2090) == 0  # local-mean-time variant

    sr, ss = k.panchang["vara"]["sunrise_utc"], k.panchang["sunset_utc"]
    fixed = daily_muhurta(sr, ss, mon0)["rahukaal"]
    civil = daily_muhurta(sr, ss, local.weekday())["rahukaal"]
    assert fixed != civil
    # Sunday Rahukaal is the 8th of the eight day parts: it ends at sunset.
    assert datetime.fromisoformat(fixed["end_utc"]) == datetime.fromisoformat(ss)


def test_vara_after_sunrise_is_civil_weekday(eph: SkyfieldEphemeris) -> None:
    local = datetime(2024, 1, 1, 10, 0)
    k = _kundali(eph, local, 28.6139, 77.2090, "Asia/Kolkata")
    assert vara_weekday_mon0(k.panchang, -1) == 0  # Monday
    assert vara_weekday_mon0({"vara": {"status": "NOT_DEFINED"}}, 3) == 3  # fallback


# --------------------------------------------------------------------------------------------
# 3. Shadbala regression values and invariants (no PyJHora needed)
# --------------------------------------------------------------------------------------------

# chart_id -> planet -> [sthana, dig, kala, cheshta, drik, total_virupas, yuddha]
REGRESSION: dict[str, dict[str, list[float]]] = {
    "OC006": {
        "SU": [189.25, 43.71, 86.25, 38.11, -5.48, 411.84, 0.0],
        "MO": [69.18, 47.95, 64.46, 4.23, -26.85, 210.4, 0.0],
        "MA": [220.0, 45.46, 60.98, 1.69, -8.1, 337.17, 0.0],
        "ME": [187.01, 5.59, 157.2, 47.37, 10.05, 432.93, -0.6],
        "JU": [178.28, 36.3, 249.56, 24.43, -32.54, 490.32, 0.0],
        "VE": [181.87, 31.75, 114.9, 37.9, 7.14, 416.42, 0.0],
        "SA": [213.65, 54.37, 174.43, 6.35, 10.06, 467.43, 0.6],
    },
    "OC012": {
        "SU": [136.75, 5.57, 90.88, 26.88, 7.15, 327.23, 0.0],
        "MO": [156.43, 53.33, 147.44, 1.1, 7.56, 417.29, 0.0],
        "MA": [143.86, 12.21, 150.76, 8.19, 9.19, 341.35, 0.0],
        "ME": [199.64, 18.52, 129.42, 2.76, 5.85, 381.9, 0.0],
        "JU": [175.37, 49.45, 127.99, 34.87, 1.24, 423.21, 0.0],
        "VE": [216.15, 44.16, 108.42, 20.65, 2.29, 434.53, 0.0],
        "SA": [261.06, 1.78, 160.08, 47.66, 10.5, 489.65, 0.0],
    },
    "OC033": {
        "SU": [77.62, 29.23, 92.47, 10.87, -14.01, 256.18, 0.0],
        "MO": [207.24, 24.73, 153.79, 6.04, -11.76, 431.47, 0.0],
        "MA": [153.75, 25.11, 102.37, 4.58, -12.8, 290.15, -0.14],
        "ME": [114.63, 14.48, 192.58, 12.53, -14.69, 345.24, 4.69],
        "JU": [134.77, 16.71, 154.92, 4.8, -12.89, 332.6, 0.14],
        "VE": [126.94, 32.67, 72.22, 4.09, -14.72, 264.06, -4.69],
        "SA": [100.87, 15.3, 100.54, 57.91, 18.59, 301.78, 0.0],
    },
}
REGRESSION_LORDS = {
    # vara, hora, abda, masa, tribhaga, day birth
    "OC006": ("ME", "SA", "ME", "JU", "SA", True),
    "OC012": ("MO", "JU", "MO", "ME", "VE", False),  # 00:35 civil Tuesday -> Monday Vara
    "OC033": ("JU", "ME", "ME", "VE", "MO", False),
}


@pytest.fixture(scope="module")
def computed(eph: SkyfieldEphemeris) -> dict[str, Any]:
    """chart_id -> (Kundali, Shadbala) for the 50 synthetic charts."""
    out = {}
    for c in CHARTS50:
        if not _in_range(eph, c.local):  # DE421 (CI) ends in 2053
            continue
        k = _kundali(eph, c.local, c.latitude, c.longitude, c.zone)
        out[c.chart_id] = (k, shadbala_summary(k.planets, int(k.lagna["sign"]), kundali=k, eph=eph))
    return out


@pytest.fixture(scope="module")
def full_sb(computed: dict[str, Any]) -> dict[str, dict[str, dict[str, Any]]]:
    return {cid: sb for cid, (_, sb) in computed.items()}


@pytest.mark.parametrize("chart_id", sorted(REGRESSION))
def test_shadbala_regression_values(
    full_sb: dict[str, dict[str, dict[str, Any]]], chart_id: str
) -> None:
    sb = full_sb[chart_id]
    for g, exp in REGRESSION[chart_id].items():
        r = sb[g]
        got = [
            r["sthana"],
            r["dig"],
            r["kala"],
            r["cheshta"],
            r["drik"],
            r["total_virupas"],
            r["kala_components"]["yuddha"],
        ]
        assert got == pytest.approx(exp, abs=0.02), (chart_id, g)
    m = sb["SU"]["kala_lords"]
    assert (
        m["vara_lord"],
        m["hora_lord"],
        m["abda_lord"],
        m["masa_lord"],
        m["tribhaga_lord"],
        m["is_day_birth"],
    ) == REGRESSION_LORDS[chart_id]


def test_shadbala_invariants(full_sb: dict[str, dict[str, dict[str, Any]]]) -> None:
    assert len(full_sb) >= 30  # DE421 covers 1900-2053; de440s covers all 50 charts
    for cid, sb in full_sb.items():
        assert sum(sb[g]["kala_components"]["yuddha"] for g in G7) == pytest.approx(0, abs=0.03)
        assert sb["JU"]["kala_components"]["tribhaga"] == 60.0
        assert sb["ME"]["kala_components"]["nathonnatha"] == 60.0
        for key, value in (("vara", 45.0), ("hora", 60.0), ("abda", 15.0), ("masa", 30.0)):
            assert sum(1 for g in G7 if sb[g]["kala_components"][key] == value) == 1, cid
        for g in G7:
            r = sb[g]
            assert r["kala"] == pytest.approx(sum(r["kala_components"].values()), abs=0.05)
            assert r["sthana"] == pytest.approx(sum(r["sthana_components"].values()), abs=0.05)
            assert 0.0 <= r["dig"] <= 60.0 and 0.0 <= r["cheshta"] <= 60.0
            assert r["validation_status"] == "BPHS_CH27_FULL_PYJHORA_CROSSCHECKED"
        # BPHS: Sun's Cheshta is its Ayana Bala, Moon's Cheshta is its Paksha Bala.
        assert sb["SU"]["cheshta"] == sb["SU"]["kala_components"]["ayana"]
        assert sb["MO"]["cheshta"] == sb["MO"]["kala_components"]["paksha"]


def test_shadbala_without_birth_moment_is_flagged(eph: SkyfieldEphemeris) -> None:
    k = _kundali(eph, datetime(1990, 1, 1, 12, 0), 28.6139, 77.2090, "Asia/Kolkata")
    sb = shadbala_summary(k.planets, int(k.lagna["sign"]))
    assert all(sb[g]["total_virupas"] > 0 for g in G7)
    assert sb["SU"]["validation_status"].startswith("PARTIAL_NO_BIRTH_MOMENT")
    assert "kala_components" not in sb["SU"]


# --------------------------------------------------------------------------------------------
# 4. Live PyJHora oracle (skipped without `jhora`)
# --------------------------------------------------------------------------------------------

_HORA_ORDER_PYJHORA = ("SA", "JU", "MA", "SU", "VE", "ME", "MO")
_RAMAN_DREKKANA = {"SU": 0, "MA": 0, "JU": 0, "ME": 1, "SA": 1, "MO": 2, "VE": 2}


@pytest.fixture(scope="module")
def jhora_ref() -> dict[str, dict[str, list[float]]]:
    pytest.importorskip("jhora")
    from jhora import utils
    from jhora.horoscope.chart import charts
    from jhora.horoscope.chart import strength as js
    from jhora.panchanga import drik

    drik.set_ayanamsa_mode("LAHIRI")
    out: dict[str, dict[str, list[float]]] = {}
    for c in CHARTS50:
        tz_h = c.local.replace(tzinfo=ZoneInfo(c.zone)).utcoffset().total_seconds() / 3600.0
        place = drik.Place(c.chart_id, c.latitude, c.longitude, tz_h)
        jd = utils.julian_day_number(
            drik.Date(c.local.year, c.local.month, c.local.day), (c.local.hour, c.local.minute, 0)
        )
        pp = charts.divisional_chart(jd, place, divisional_chart_factor=1)
        d9 = charts.divisional_chart(jd, place, divisional_chart_factor=9)
        sb = js.shad_bala(jd, place)
        out[c.chart_id] = {
            "uchcha": js._uchcha_bala(pp),
            "saptavargaja": js._sapthavargaja_bala1(jd, place),
            "ojayugma": js._ojayugama_bala(pp, d9),
            "kendradi": js._kendra_bala(pp),
            "drekkana": js._dreshkon_bala(pp),
            "dig": js._dig_bala(jd, place),
            "nathonnatha": js._nathonnath_bala(jd, place),
            "paksha": js._paksha_bala(jd, place),
            "tribhaga": js._tribhaga_bala(jd, place),
            "abda": js._abdadhipathi(jd, place),
            "masa": js._masadhipathi(jd, place),
            "vara": js._vaaradhipathi(jd, place),
            "hora": js._hora_bala(jd, place),
            "ayana": js._ayana_bala(jd, place),
            "cheshta": sb[3],
            "naisargika": list(sb[4]),
            "drik": sb[5],
        }
    return out


def _agreement(
    computed: dict[str, Any], ref: dict[str, dict[str, list[float]]]
) -> dict[str, list[float]]:
    """Absolute differences per component after mapping documented PyJHora departures."""
    diffs: dict[str, list[float]] = {}

    def add(name: str, ours: float, theirs: float) -> None:
        diffs.setdefault(name, []).append(abs(float(ours) - float(theirs)))

    for c in CHARTS50:
        if c.chart_id not in computed:
            continue
        k, sb = computed[c.chart_id]
        j = ref[c.chart_id]
        lons = {p["id"]: float(p["longitude"]) for p in k.planets}
        lords = sb["SU"]["kala_lords"]
        w, hl = G7.index(lords["vara_lord"]), G7.index(lords["hora_lord"])
        n = (3 * (hl - w)) % 7  # hora number since sunrise (mod 7)
        # PyJHora 5.0.8 hora: first-hora index (n + w + 1) and a civil weekday that is one day
        # ahead after local noon (ceil(jd + 1)); BPHS hora runs from the Vara lord.
        w_pj = w + (1 if c.local.hour >= 12 else 0)
        pj_hora = _HORA_ORDER_PYJHORA[(n + w_pj + 1) % 7]
        for i, g in enumerate(G7):
            r = sb[g]
            sc, kc = r["sthana_components"], r["kala_components"]
            lon = lons[g]
            for name in ("uchcha", "ojayugma", "kendradi"):
                add(name, sc[name], j[name][i])
            # PyJHora: sign-based Moolatrikona in D1; BPHS (this engine): degree range.
            sv = sc["saptavargaja"]
            mt = MOOLATRIKONA[g]
            if int(lon // 30) + 1 == mt[0] and not mt[1] <= lon % 30 < mt[2]:
                sv = sv - r["saptavargaja_by_varga"]["D1"] + 45.0
            add("saptavargaja", sv, j["saptavargaja"][i])
            # PyJHora: Raman male/neuter/female drekkana order; BPHS: male/female/neuter.
            rd = 15.0 if int((lon % 30) // 10) == _RAMAN_DREKKANA[g] else 0.0
            add("drekkana(raman)", rd, j["drekkana"][i])
            dg = j["dig"][i]  # PyJHora does not reduce arcs over 180 deg
            add("dig", r["dig"], 120.0 - dg if dg > 60.0 else dg)
            pk = j["paksha"][i] / (2.0 if g == "MO" else 1.0)  # Moon doubled in PyJHora
            pk = 120.0 - pk if pk > 60.0 else (-pk if pk < 0.0 else pk)  # no 180 reduction
            add("paksha", kc["paksha"], pk)
            ay = j["ayana"][i] / (2.0 if g == "SU" else 1.0)  # Sun doubled in PyJHora
            add("ayana", kc["ayana"], ay)
            for name in ("nathonnatha", "tribhaga", "abda", "masa", "vara"):
                add(name, kc[name], j[name][i])
            add("hora", 60.0 if g == pj_hora else 0.0, j["hora"][i])
            if g not in ("SU", "MO"):  # PyJHora: no 180 reduction of the Cheshta Kendra
                ch = j["cheshta"][i]
                add("cheshta", r["cheshta"], 120.0 - ch if ch > 60.0 else ch)
            add("naisargika", r["naisargika"], j["naisargika"][i])
            add("drik", r["drik"], j["drik"][i])
    return diffs


def test_shadbala_matches_pyjhora_after_documented_mappings(
    computed: dict[str, Any], jhora_ref: dict[str, dict[str, list[float]]]
) -> None:
    diffs = _agreement(computed, jhora_ref)

    def mad(name: str) -> float:
        return sum(diffs[name]) / len(diffs[name])

    def within(name: str, tol: float = 1.0) -> float:
        return sum(1 for d in diffs[name] if d <= tol) / len(diffs[name])

    exact = (
        "uchcha",
        "ojayugma",
        "kendradi",
        "saptavargaja",
        "drekkana(raman)",
        "dig",
        "tribhaga",
        "abda",
        "vara",
        "naisargika",
    )
    for name in exact:
        assert within(name) == 1.0, (name, mad(name))
    assert mad("ayana") < 0.05
    assert within("paksha") >= 0.98
    assert within("drik") >= 0.95
    assert within("masa") >= 0.95  # PyJHora's 1951 Ahargana base drifts before 1951
    assert within("nathonnatha") >= 0.75 and mad("nathonnatha") < 1.0  # midnight definition
    assert within("hora") >= 0.85  # remaining cases: sunrise definition near hora boundary
    assert mad("cheshta") < 4.0  # Meeus mean elements vs Raman's Ujjain-1900 tables
