"""Dasha and Jaimini accuracy checks: Kalachakra, Ashtottari, Chara and Narayana.

Part (a) cross-checks against PyJHora 5.0.8 over the 50 synthetic charts in `charts50` and is
skipped when `jhora` is not importable. PyJHora's own planet positions are fed to our functions,
so only the dasha logic is compared (not ephemeris or node choice).
Part (b) holds small hard-coded regressions (inputs from our engine, Lahiri, mean node; expected
values computed once from PyJHora with the same settings) and runs without PyJHora.

Known, intended differences from PyJHora:
- Kalachakra: PyJHora files Ardra, U.Phalguni, Jyeshtha, Shatabhisha and Revati with the middle
  star of their block. Our table choice keeps every one of the 108 rows equal to the Kalachakra
  navamsa signs of the nine padas inside the birth pada's navamsa (checked below), so charts
  with the Moon in those stars differ.
- Dates: PyJHora measures years by the Sun's sidereal motion; we use 365.25-day years. First
  dasha starts differ by up to about 16 days, later boundaries by about a day per century.
"""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from itertools import pairwise
from typing import Any
from zoneinfo import ZoneInfo

import pytest

from parashar.astrocore.dasha import (
    _ASHTOTTARI_LORDS_27,
    _KCD_APASAVYA_EVEN,
    _KCD_APASAVYA_ODD,
    _KCD_SAVYA_EVEN,
    _KCD_SAVYA_ODD,
    _KCD_SIGN_YEARS,
    ashtottari_applicability,
    build_ashtottari_dasha,
    build_kalachakra_dasha,
)
from parashar.astrocore.jaimini import chara_dasha, narayana_dasha, narayana_progression

_CHARTS: dict[str, dict[str, Any]] = {
    "OC001": {
        "birth_utc": "2056-02-17T21:48:00+00:00",
        "asc_sign": 9,
        "signs": {
            "SU": 11,
            "MO": 12,
            "MA": 10,
            "ME": 10,
            "JU": 10,
            "VE": 10,
            "SA": 12,
            "RA": 4,
            "KE": 10,
        },
        "lons": {
            "SU": 304.323418,
            "MO": 330.766559,
            "MA": 282.719688,
            "ME": 285.61245,
            "JU": 273.958681,
            "VE": 279.441066,
            "SA": 342.665347,
            "RA": 94.777126,
            "KE": 274.777126,
        },
        "ash_applicable": True,
    },
    "OC003": {
        "birth_utc": "1991-10-01T13:40:00+00:00",
        "asc_sign": 1,
        "signs": {"SU": 6, "MO": 3, "MA": 6, "ME": 6, "JU": 5, "VE": 5, "SA": 10, "RA": 9, "KE": 3},
        "lons": {
            "SU": 164.135125,
            "MO": 81.336847,
            "MA": 176.050899,
            "ME": 162.452254,
            "JU": 130.234606,
            "VE": 122.914434,
            "SA": 276.457571,
            "RA": 260.901671,
            "KE": 80.901671,
        },
        "ash_applicable": True,
    },
    "OC008": {
        "birth_utc": "1960-04-26T08:01:00+00:00",
        "asc_sign": 11,
        "signs": {
            "SU": 1,
            "MO": 1,
            "MA": 11,
            "ME": 12,
            "JU": 9,
            "VE": 12,
            "SA": 9,
            "RA": 5,
            "KE": 11,
        },
        "lons": {
            "SU": 12.78618,
            "MO": 17.68584,
            "MA": 325.236821,
            "ME": 351.924331,
            "JU": 250.254491,
            "VE": 357.483005,
            "SA": 265.125995,
            "RA": 149.262706,
            "KE": 329.262706,
        },
        "ash_applicable": True,
    },
    "OC016": {
        "birth_utc": "1978-08-01T01:57:00+00:00",
        "asc_sign": 5,
        "signs": {"SU": 4, "MO": 3, "MA": 6, "ME": 5, "JU": 3, "VE": 5, "SA": 5, "RA": 6, "KE": 12},
        "lons": {
            "SU": 104.922304,
            "MO": 72.619421,
            "MA": 154.407606,
            "ME": 128.820236,
            "JU": 89.097827,
            "VE": 148.80811,
            "SA": 127.107626,
            "RA": 155.766194,
            "KE": 335.766194,
        },
        "ash_applicable": False,
    },
    "OC019": {
        "birth_utc": "1943-06-18T22:32:00+00:00",
        "asc_sign": 2,
        "signs": {
            "SU": 3,
            "MO": 9,
            "MA": 12,
            "ME": 2,
            "JU": 4,
            "VE": 4,
            "SA": 2,
            "RA": 4,
            "KE": 10,
        },
        "lons": {
            "SU": 63.729112,
            "MO": 253.826112,
            "MA": 353.457426,
            "ME": 40.966682,
            "JU": 94.426939,
            "VE": 108.849519,
            "SA": 54.3998,
            "RA": 115.502752,
            "KE": 295.502752,
        },
        "ash_applicable": True,
    },
    "OC022": {
        "birth_utc": "2019-02-17T18:41:00+00:00",
        "asc_sign": 10,
        "signs": {
            "SU": 11,
            "MO": 4,
            "MA": 1,
            "ME": 11,
            "JU": 8,
            "VE": 9,
            "SA": 9,
            "RA": 4,
            "KE": 10,
        },
        "lons": {
            "SU": 304.686811,
            "MO": 97.962743,
            "MA": 8.126639,
            "ME": 318.931699,
            "JU": 236.299128,
            "VE": 261.861895,
            "SA": 262.583692,
            "RA": 90.917545,
            "KE": 270.917545,
        },
        "ash_applicable": False,
    },
    "OC024": {
        "birth_utc": "1980-08-24T23:48:00+00:00",
        "asc_sign": 5,
        "signs": {
            "SU": 5,
            "MO": 10,
            "MA": 7,
            "ME": 5,
            "JU": 5,
            "VE": 3,
            "SA": 6,
            "RA": 4,
            "KE": 10,
        },
        "lons": {
            "SU": 128.349022,
            "MO": 292.52431,
            "MA": 183.670806,
            "ME": 126.830989,
            "JU": 142.992191,
            "VE": 82.562387,
            "SA": 153.080528,
            "RA": 115.761957,
            "KE": 295.761957,
        },
        "ash_applicable": False,
    },
    "OC028": {
        "birth_utc": "1912-05-16T12:27:00+00:00",
        "asc_sign": 7,
        "signs": {"SU": 2, "MO": 1, "MA": 4, "ME": 1, "JU": 8, "VE": 1, "SA": 2, "RA": 12, "KE": 6},
        "lons": {
            "SU": 32.615206,
            "MO": 27.231403,
            "MA": 90.45312,
            "ME": 7.017984,
            "JU": 229.864586,
            "VE": 18.938799,
            "SA": 31.123733,
            "RA": 357.250092,
            "KE": 177.250092,
        },
        "ash_applicable": False,
    },
    "OC035": {
        "birth_utc": "2082-08-14T12:01:00+00:00",
        "asc_sign": 12,
        "signs": {
            "SU": 4,
            "MO": 1,
            "MA": 11,
            "ME": 5,
            "JU": 1,
            "VE": 6,
            "SA": 11,
            "RA": 11,
            "KE": 5,
        },
        "lons": {
            "SU": 117.162097,
            "MO": 3.362733,
            "MA": 318.945613,
            "ME": 144.488064,
            "JU": 9.758615,
            "VE": 161.648893,
            "SA": 312.049518,
            "RA": 302.101672,
            "KE": 122.101672,
        },
        "ash_applicable": False,
    },
    "OC050": {
        "birth_utc": "1978-02-24T13:37:00+00:00",
        "asc_sign": 6,
        "signs": {
            "SU": 11,
            "MO": 5,
            "MA": 3,
            "ME": 11,
            "JU": 3,
            "VE": 11,
            "SA": 5,
            "RA": 6,
            "KE": 12,
        },
        "lons": {
            "SU": 312.037837,
            "MO": 149.736262,
            "MA": 88.93761,
            "ME": 309.880503,
            "JU": 62.554009,
            "VE": 320.080603,
            "SA": 122.903978,
            "RA": 164.113175,
            "KE": 344.113175,
        },
        "ash_applicable": False,
    },
}

# Expected values computed once with PyJHora 5.0.8.5 (Lahiri, mean node) from the inputs above.
_KC_BV_RAMAN = {
    "OC001": [
        [4, -1766.2],
        [5, 5903.9],
        [6, 7730.1],
        [7, 11017.3],
        [8, 16861.2],
        [9, 19417.9],
        [10, 23070.3],
        [11, 24531.3],
        [12, 25992.2],
    ],
    "OC003": [
        [1, -1026.6],
        [2, 1530.1],
        [3, 7374.0],
        [4, 10661.2],
        [5, 18331.3],
        [6, 20157.5],
        [7, 23444.7],
        [8, 29288.5],
        [9, 31845.2],
    ],
    "OC008": [
        [11, -446.0],
        [10, 1015.0],
        [9, 2475.9],
        [1, 6128.4],
        [2, 8685.1],
        [3, 14528.9],
        [4, 17816.1],
        [5, 25486.2],
        [6, 27312.4],
    ],
    "OC022": [
        [11, -565.9],
        [10, 895.1],
        [9, 2356.0],
        [1, 6008.4],
        [2, 8565.1],
        [3, 14409.0],
        [4, 17696.2],
        [5, 25366.2],
        [6, 27192.4],
    ],
    "OC035": [
        [10, -13.4],
        [11, 1447.5],
        [12, 2908.5],
        [8, 6560.9],
        [7, 9117.6],
        [6, 14961.5],
        [4, 18248.7],
        [5, 25918.7],
        [3, 27744.9],
    ],
}
_KC_SANTHANAM = {
    "OC001": [
        [4, -7231.1],
        [5, 439.0],
        [6, 2265.2],
        [7, 5552.4],
        [8, 11396.2],
        [9, 13952.9],
        [10, 17605.4],
        [11, 19066.3],
        [12, 20527.3],
    ],
    "OC003": [
        [4, -2962.8],
        [5, 4707.3],
        [6, 6533.5],
        [7, 9820.7],
        [8, 15664.5],
        [9, 18221.2],
        [10, 21873.6],
        [11, 23334.6],
        [12, 24795.6],
    ],
    "OC008": [
        [2, -362.1],
        [3, 5481.7],
        [4, 8768.9],
        [5, 16439.0],
        [6, 18265.2],
        [7, 21552.4],
        [8, 27396.2],
        [9, 29952.9],
        [10, 33605.4],
    ],
    "OC022": [
        [2, -2941.5],
        [3, 2902.4],
        [4, 6189.6],
        [5, 13859.7],
        [6, 15685.9],
        [7, 18973.1],
        [8, 24817.0],
        [9, 27373.7],
        [10, 31026.1],
    ],
    "OC035": [
        [10, -276.9],
        [11, 1184.1],
        [12, 2645.0],
        [8, 6297.5],
        [7, 8854.2],
        [6, 14698.0],
        [4, 17985.2],
        [5, 25655.3],
        [3, 27481.5],
    ],
}
_ASHTOTTARI = {
    "OC001": [
        ["JU", -6494.7],
        ["RA", 444.9],
        ["VE", 4827.8],
        ["SU", 12497.9],
        ["MO", 14689.4],
        ["MA", 20168.0],
        ["ME", 23089.9],
        ["SA", 29299.0],
    ],
    "OC008": [
        ["RA", -3644.8],
        ["VE", 738.2],
        ["SU", 8408.2],
        ["MO", 10599.7],
        ["MA", 16078.3],
        ["ME", 19000.2],
        ["SA", 25209.4],
        ["JU", 28861.8],
    ],
    "OC028": [
        ["VE", -107.8],
        ["SU", 7562.3],
        ["MO", 9753.8],
        ["MA", 15232.4],
        ["ME", 18154.4],
        ["SA", 24363.5],
        ["JU", 28015.9],
        ["RA", 34955.5],
    ],
    "OC035": [
        ["RA", -2467.5],
        ["VE", 1915.4],
        ["SU", 9585.5],
        ["MO", 11777.0],
        ["MA", 17255.6],
        ["ME", 20177.6],
        ["SA", 26386.7],
        ["JU", 30039.1],
    ],
    "OC050": [
        ["MO", -4071.3],
        ["MA", 1407.4],
        ["ME", 4329.3],
        ["SA", 10538.4],
        ["JU", 14190.9],
        ["RA", 21130.5],
        ["VE", 25513.4],
        ["SU", 33183.5],
    ],
}
_CHARA_KN_RAO = {
    "OC001": [
        [9, 0],
        [8, 3],
        [7, 3],
        [6, 8],
        [5, 6],
        [4, 4],
        [3, 7],
        [2, 8],
        [1, 10],
        [12, 1],
        [11, 11],
        [10, 10],
    ],
    "OC019": [
        [2, 2],
        [1, 11],
        [12, 9],
        [11, 9],
        [10, 8],
        [9, 8],
        [8, 2],
        [7, 9],
        [6, 4],
        [5, 2],
        [4, 7],
        [3, 11],
    ],
    "OC022": [
        [10, 1],
        [9, 11],
        [8, 2],
        [7, 2],
        [6, 7],
        [5, 6],
        [4, 12],
        [3, 8],
        [2, 7],
        [1, 12],
        [12, 4],
        [11, 7],
    ],
    "OC035": [
        [12, 11],
        [1, 10],
        [2, 3],
        [3, 2],
        [4, 3],
        [5, 1],
        [6, 1],
        [7, 10],
        [8, 3],
        [9, 4],
        [10, 11],
        [11, 12],
    ],
    "OC050": [
        [6, 7],
        [7, 4],
        [8, 7],
        [9, 6],
        [10, 5],
        [11, 5],
        [12, 9],
        [1, 2],
        [2, 9],
        [3, 8],
        [4, 11],
        [5, 6],
    ],
}
_CHARA_CYCLE2 = {
    "OC001": [11, 10, 9, 4, 6, 8, 5, 4, 3, 10, 1, 2],
    "OC019": [10, 1, 4, 3, 4, 5, 10, 3, 8, 10, 5, 1],
    "OC022": [11, 1, 10, 10, 5, 6, 0, 4, 5, 0, 8, 5],
    "OC035": [1, 2, 8, 10, 9, 11, 11, 1, 9, 8, 1, 0],
    "OC050": [5, 8, 5, 6, 7, 7, 3, 10, 3, 4, 1, 6],
}
_NARAYANA = {
    "OC001": [
        [3, 7],
        [11, 11],
        [7, 3],
        [6, 8],
        [2, 8],
        [10, 10],
        [9, 0],
        [5, 6],
        [1, 10],
        [12, 1],
        [8, 3],
        [4, 4],
        [3, 5],
        [11, 1],
        [7, 9],
        [6, 4],
        [2, 4],
        [10, 2],
        [9, 12],
        [5, 6],
        [1, 2],
        [12, 11],
        [8, 9],
        [4, 8],
    ],
    "OC008": [
        [11, 2],
        [6, 5],
        [1, 10],
        [8, 3],
        [3, 8],
        [10, 1],
        [5, 5],
        [12, 3],
        [7, 6],
        [2, 11],
        [9, 12],
        [4, 3],
        [11, 10],
        [6, 7],
        [1, 2],
        [8, 9],
        [3, 4],
        [10, 11],
        [5, 7],
        [12, 9],
        [7, 6],
        [2, 1],
        [9, 0],
        [4, 9],
    ],
    "OC019": [
        [2, 2],
        [3, 11],
        [4, 7],
        [5, 2],
        [6, 4],
        [7, 9],
        [8, 2],
        [9, 8],
        [10, 8],
        [11, 9],
        [12, 9],
        [1, 11],
        [2, 10],
        [3, 1],
        [4, 5],
        [5, 10],
        [6, 8],
        [7, 3],
        [8, 10],
        [9, 4],
        [10, 4],
        [11, 3],
        [12, 3],
        [1, 1],
    ],
    "OC022": [
        [4, 12],
        [3, 8],
        [2, 7],
        [1, 12],
        [12, 4],
        [11, 7],
        [10, 1],
        [9, 11],
        [8, 2],
        [7, 2],
        [6, 7],
        [5, 6],
        [4, 0],
        [3, 4],
        [2, 5],
        [1, 0],
        [12, 8],
        [11, 5],
        [10, 11],
        [9, 1],
        [8, 10],
        [7, 10],
        [6, 5],
        [5, 6],
    ],
    "OC024": [
        [5, 12],
        [10, 4],
        [3, 2],
        [8, 2],
        [1, 6],
        [6, 1],
        [11, 5],
        [4, 6],
        [9, 8],
        [2, 1],
        [7, 8],
        [12, 7],
        [5, 0],
        [10, 8],
        [3, 10],
        [8, 10],
        [1, 6],
        [6, 11],
        [11, 7],
        [4, 6],
        [9, 4],
        [2, 11],
        [7, 4],
        [12, 5],
    ],
    "OC035": [
        [6, 1],
        [10, 11],
        [2, 3],
        [3, 2],
        [7, 10],
        [11, 12],
        [12, 11],
        [4, 3],
        [8, 3],
        [9, 4],
        [1, 10],
        [5, 1],
        [6, 11],
        [10, 1],
        [2, 9],
        [3, 10],
        [7, 2],
        [11, 0],
        [12, 1],
        [4, 9],
        [8, 9],
        [9, 8],
        [1, 2],
        [5, 11],
    ],
}


def _birth(cid: str) -> datetime:
    return datetime.fromisoformat(_CHARTS[cid]["birth_utc"])


def _days(cid: str, iso: str) -> float:
    return (datetime.fromisoformat(iso) - _birth(cid)).total_seconds() / 86400.0


# ---------------------------------------------------------------------------------------------
# (b) Hard-coded regressions (no PyJHora needed)
# ---------------------------------------------------------------------------------------------

_IRREGULAR = (8, 7, 6, 4, 5, 3, 2, 1, 12, 11, 10, 9)  # Apasavya order Sc, Li, Vi, Cn, Le, Ge ...


def _kc_navamsa_sequence() -> list[int]:
    """Kalachakra navamsa sign of each of the 108 padas (Savya: Ar..Pi; Apasavya: Sc, Li ...)."""
    seq: list[int] = []
    for block in range(9):
        seq.extend(range(1, 13) if block % 2 == 0 else _IRREGULAR)
    return seq


def test_kalachakra_all_108_padas_follow_navamsa_rule() -> None:
    seq = _kc_navamsa_sequence()
    for nak in range(27):
        savya = (nak // 3) % 2 == 0
        tables = (
            (_KCD_SAVYA_ODD, _KCD_SAVYA_EVEN) if savya else (_KCD_APASAVYA_ODD, _KCD_APASAVYA_EVEN)
        )
        table = tables[1 if nak % 3 == 1 else 0]
        for pada in range(4):
            nav = seq[nak * 4 + pada]
            if savya:
                start = 9 * (nav - 1)
                expected = [seq[(start + k) % 108] for k in range(9)]
            else:
                start = (23 - 9 * _IRREGULAR.index(nav)) % 24 + 24  # no wrap past pada 108
                expected = [seq[(start - k) % 108] for k in range(9)]
            assert list(table[pada]) == expected, (nak, pada)
            lon = nak * 40 / 3 + pada * 10 / 3 + 0.5
            kc = build_kalachakra_dasha(lon, datetime(2000, 1, 1, tzinfo=UTC))
            assert [p["sign"] for p in kc["periods"]] == expected
            assert kc["deha_sign"] == expected[0] and kc["jeeva_sign"] == expected[-1]
            assert kc["savya"] is savya


@pytest.mark.parametrize("cid", sorted(_KC_BV_RAMAN))
def test_kalachakra_matches_pyjhora_regression(cid: str) -> None:
    lon = _CHARTS[cid]["lons"]["MO"]
    for method, expected, tol in (
        ("bv_raman", _KC_BV_RAMAN[cid], 6.0),
        ("santhanam", _KC_SANTHANAM[cid], 16.0),
    ):
        kc = build_kalachakra_dasha(lon, _birth(cid), method=method)  # type: ignore[arg-type]
        periods = kc["periods"]
        assert isinstance(periods, list)
        assert [p["sign"] for p in periods] == [s for s, _ in expected]
        assert [p["years"] for p in periods] == [_KCD_SIGN_YEARS[s] for s, _ in expected]
        for p, (_, start_days) in zip(periods, expected, strict=True):
            assert abs(_days(cid, p["start"]) - start_days) <= tol


def test_kalachakra_ardra_uses_structural_row() -> None:
    # OC016: Moon in Ardra pada 2. PyJHora gives [3, 2, 1, 9, 10, 11, 12, 1, 2] (Mrigashira's row).
    kc = build_kalachakra_dasha(_CHARTS["OC016"]["lons"]["MO"], _birth("OC016"))
    assert [p["sign"] for p in kc["periods"]] == [6, 7, 8, 12, 11, 10, 9, 8, 7]
    assert kc["paramayush_years"] == 83


def test_ashtottari_nakshatra_lords_classical() -> None:
    groups = (
        ("SU", range(5, 9)),
        ("MO", range(9, 12)),
        ("MA", range(12, 16)),
        ("ME", range(16, 19)),
        ("SA", range(19, 22)),
        ("JU", range(22, 25)),
        ("RA", (25, 26, 0, 1)),
        ("VE", range(2, 5)),
    )
    expected = [""] * 27
    for lord, naks in groups:
        for n in naks:
            expected[n] = lord
    assert list(_ASHTOTTARI_LORDS_27) == expected


@pytest.mark.parametrize("cid", sorted(_ASHTOTTARI))
def test_ashtottari_matches_pyjhora_regression(cid: str) -> None:
    out = build_ashtottari_dasha(_CHARTS[cid]["lons"]["MO"], _birth(cid))
    assert [p["lord"] for p in out] == [lord for lord, _ in _ASHTOTTARI[cid]]
    for p, (_, start_days) in zip(out, _ASHTOTTARI[cid], strict=True):
        assert abs(_days(cid, str(p["start"])) - start_days) <= 7.0
    assert sum(int(str(p["years"])) for p in out) == 108


@pytest.mark.parametrize("cid", sorted(_CHARTS))
def test_ashtottari_rahu_rule_regression(cid: str) -> None:
    ch = _CHARTS[cid]
    res = ashtottari_applicability(ch["signs"], ch["asc_sign"])
    assert res["rahu_rule"] is ch["ash_applicable"]
    assert res["paksha_rule"] is None


def test_ashtottari_paksha_rule() -> None:
    signs = {"MA": 1, "RA": 1, "VE": 2}  # Aries lagna, Rahu in lagna: Rahu rule fails
    day_krishna = ashtottari_applicability(
        signs, 1, sun_longitude=10.0, moon_longitude=250.0, is_day_birth=True
    )
    assert day_krishna["paksha"] == "KRISHNA" and day_krishna["paksha_rule"] is True
    assert day_krishna["rahu_rule"] is False and day_krishna["rules_passed"] == ["paksha_rule"]
    night_krishna = ashtottari_applicability(
        signs, 1, sun_longitude=10.0, moon_longitude=250.0, is_day_birth=False
    )
    assert night_krishna["paksha_rule"] is False and night_krishna["applicable"] is False
    night_shukla = ashtottari_applicability(
        signs, 1, sun_longitude=10.0, moon_longitude=100.0, is_day_birth=False
    )
    assert night_shukla["paksha"] == "SHUKLA" and night_shukla["paksha_rule"] is True


@pytest.mark.parametrize("cid", sorted(_CHARA_KN_RAO))
def test_chara_matches_pyjhora_regression(cid: str) -> None:
    ch = _CHARTS[cid]
    out = chara_dasha(
        ch["signs"], ch["asc_sign"], _birth(cid), cycles=2, planet_longitudes=ch["lons"]
    )
    assert [[p["sign"], p["years"]] for p in out[:12]] == _CHARA_KN_RAO[cid]
    assert [p["years"] for p in out[12:]] == _CHARA_CYCLE2[cid]
    assert [p["sign"] for p in out[12:]] == [p["sign"] for p in out[:12]]
    for a, b in pairwise(out):
        assert a["end"] == b["start"]


@pytest.mark.parametrize("cid", sorted(_NARAYANA))
def test_narayana_matches_pyjhora_regression(cid: str) -> None:
    ch = _CHARTS[cid]
    out = narayana_dasha(
        ch["signs"], ch["asc_sign"], _birth(cid), cycles=2, planet_longitudes=ch["lons"]
    )
    assert [[p["sign"], p["years"]] for p in out] == _NARAYANA[cid]
    assert sum(p["years"] for p in out) == 144
    first_end = _birth(cid) + timedelta(days=out[0]["years"] * 365.25)
    assert out[0]["start"] == _birth(cid).isoformat() and out[0]["end"] == first_end.isoformat()


def test_narayana_progression_rules() -> None:
    # Movable Aries (9th Sg odd-footed): forward; fixed Taurus (9th Cp): every 6th backwards.
    assert narayana_progression(1, {}) == list(range(1, 13))
    assert narayana_progression(2, {}) == [2, 9, 4, 11, 6, 1, 8, 3, 10, 5, 12, 7]
    # Dual Gemini (9th Aq even-footed): trines backwards, then trines of the 10th backwards.
    assert narayana_progression(3, {}) == [3, 11, 7, 6, 2, 10, 9, 5, 1, 12, 8, 4]
    # Saturn in seed: plain zodiacal. Ketu in seed: direction reversed.
    assert narayana_progression(3, {"SA": 3}) == [3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 1, 2]
    assert narayana_progression(1, {"KE": 1}) == [1, 12, 11, 10, 9, 8, 7, 6, 5, 4, 3, 2]


def test_chara_without_longitudes_still_runs() -> None:
    psigns = {"SU": 1, "MO": 4, "MA": 10, "ME": 6, "JU": 4, "VE": 12, "SA": 7}
    out = chara_dasha(psigns, 1, datetime(1990, 1, 1, 6, 30, tzinfo=UTC))
    assert len(out) == 12 and all(p["years"] >= 0 for p in out)


# ---------------------------------------------------------------------------------------------
# (a) PyJHora oracle over the 50 synthetic charts
# ---------------------------------------------------------------------------------------------

_PL = ("SU", "MO", "MA", "ME", "JU", "VE", "SA", "RA", "KE")
# Stars PyJHora files in the other table set (see module docstring).
_PYJHORA_KC_DEVIANT_NAKS = {5, 11, 17, 23, 26}


@pytest.fixture(scope="module")
def oracle_rows() -> list[dict[str, Any]]:
    pytest.importorskip("jhora")
    from jhora import const, utils
    from jhora.horoscope.chart import charts
    from jhora.horoscope.dhasa.graha import ashtottari as jh_ash
    from jhora.horoscope.dhasa.raasi import chara as jh_chara
    from jhora.horoscope.dhasa.raasi import kalachakra as jh_kc
    from jhora.horoscope.dhasa.raasi import narayana as jh_nara
    from jhora.panchanga import drik

    from tests.oracle.charts50 import CHARTS50

    drik.set_ayanamsa_mode("LAHIRI")
    rows: list[dict[str, Any]] = []
    for c in CHARTS50:
        aware = c.local.replace(tzinfo=ZoneInfo(c.zone))
        offset = aware.utcoffset()
        assert offset is not None
        tz_hours = offset.total_seconds() / 3600.0
        place = drik.Place(c.chart_id, c.latitude, c.longitude, tz_hours)
        dob = drik.Date(c.local.year, c.local.month, c.local.day)
        tob = (c.local.hour, c.local.minute, c.local.second)
        jd = utils.julian_day_number(dob, tob)
        pp = charts.rasi_chart(jd, place)
        signs = {_PL[i]: int(pp[i + 1][1][0]) + 1 for i in range(9)}
        lons = {_PL[i]: pp[i + 1][1][0] * 30.0 + pp[i + 1][1][1] for i in range(9)}

        def _start_days(jd_local: float, jd0: float = jd) -> float:
            return jd_local - jd0

        kc = {
            m: [
                (int(r[0][0]) + 1, _start_days(r[1]))
                for r in jh_kc.get_dhasa_antardhasa(
                    dob,
                    tob,
                    place,
                    dhasa_level_index=1,
                    dhasa_method=getattr(const.KALACHAKRA_TYPE, m.upper()),
                    return_exact_bounds=True,
                )[:9]
            ]
            for m in ("bv_raman", "santhanam")
        }
        ash = [
            (_PL[r[0][0]], _start_days(r[1]))
            for r in jh_ash.get_dhasa_antardhasa(
                dob, tob, place, dhasa_level_index=1, return_exact_bounds=True
            )
        ]
        chara1 = jh_chara.get_dhasa_antardhasa(
            dob, tob, place, chara_method=const.CHARA_TYPE.KN_RAO, dhasa_level_index=1
        )
        chara_pvn = jh_chara.get_dhasa_antardhasa(
            dob, tob, place, chara_method=const.CHARA_TYPE.PVN_RAO, dhasa_level_index=1
        )
        nara = jh_nara.narayana_dhasa_for_rasi_chart(dob, tob, place, dhasa_level_index=1)
        rows.append(
            {
                "id": c.chart_id,
                "birth": aware.astimezone(UTC),
                "asc": int(pp[0][1][0]) + 1,
                "signs": signs,
                "lons": lons,
                "kc": kc,
                "ash": ash,
                "ash_appl": bool(jh_ash.applicability_check(pp)),
                "ash_map": [jh_ash.ashtottari_adhipathi(n + 1)[0] for n in range(27)],
                "chara": [[int(r[0][0]) + 1, round(r[2])] for r in chara1],
                "chara2": [round(r[2]) for r in chara_pvn[12:24]],
                "nara": [[int(r[0][0]) + 1, round(r[2])] for r in nara],
            }
        )
    return rows


def _days_from(birth: datetime, iso: str) -> float:
    return (datetime.fromisoformat(iso) - birth).total_seconds() / 86400.0


@pytest.mark.oracle
def test_oracle_kalachakra(oracle_rows: list[dict[str, Any]]) -> None:
    from jhora import const

    matched = 0
    for row in oracle_rows:
        lon = row["lons"]["MO"]
        nak = int(lon // (40.0 / 3.0))
        pada = int((lon % (40.0 / 3.0)) // (10.0 / 3.0))
        for method, tol in (("bv_raman", 6.0), ("santhanam", 16.0)):
            ours = build_kalachakra_dasha(lon, row["birth"], method=method)["periods"]
            assert isinstance(ours, list)
            jh = row["kc"][method]
            if nak in _PYJHORA_KC_DEVIANT_NAKS:
                # PyJHora's row for these stars is the paired table's row for the same pada.
                group = next(g for g, stars in enumerate(const.kalachakra_stars) if nak in stars)
                paired = {0: 1, 1: 0, 2: 3, 3: 2}[group]
                ours_row = [s - 1 for s in ours_row_for(nak, pada)]
                assert list(const.kalachakra_rasis[paired][pada]) == ours_row
                continue
            assert [p["sign"] for p in ours] == [s for s, _ in jh], (row["id"], method)
            for p, (_, start) in zip(ours, jh, strict=True):
                assert abs(_days_from(row["birth"], p["start"]) - start) <= tol
            matched += method == "bv_raman"
    assert matched >= 40


def ours_row_for(nak: int, pada: int) -> list[int]:
    savya = (nak // 3) % 2 == 0
    tables = (_KCD_SAVYA_ODD, _KCD_SAVYA_EVEN) if savya else (_KCD_APASAVYA_ODD, _KCD_APASAVYA_EVEN)
    return list(tables[1 if nak % 3 == 1 else 0][pada])


@pytest.mark.oracle
def test_oracle_ashtottari(oracle_rows: list[dict[str, Any]]) -> None:
    names = {0: "SU", 1: "MO", 2: "MA", 3: "ME", 4: "JU", 5: "VE", 6: "SA", 7: "RA"}
    assert [names[i] for i in oracle_rows[0]["ash_map"]] == list(_ASHTOTTARI_LORDS_27)
    co_lord_cases = 0
    for row in oracle_rows:
        ours = build_ashtottari_dasha(row["lons"]["MO"], row["birth"])
        assert [p["lord"] for p in ours] == [lord for lord, _ in row["ash"]], row["id"]
        for p, (_, start) in zip(ours, row["ash"], strict=True):
            assert abs(_days_from(row["birth"], str(p["start"])) - start) <= 7.0
        appl = ashtottari_applicability(row["signs"], row["asc"])
        if row["asc"] in (8, 11) and appl["rahu_rule"] is not row["ash_appl"]:
            # PyJHora takes the Jaimini stronger co-lord (Ketu/Rahu) as Lagna lord of Sc/Aq;
            # this Parashari rule uses Mars/Saturn.
            co_lord_cases += 1
            continue
        assert appl["rahu_rule"] is row["ash_appl"], row["id"]
    assert co_lord_cases <= 4


@pytest.mark.oracle
def test_oracle_chara(oracle_rows: list[dict[str, Any]]) -> None:
    for row in oracle_rows:
        ours = chara_dasha(
            row["signs"], row["asc"], row["birth"], cycles=2, planet_longitudes=row["lons"]
        )
        assert [[p["sign"], p["years"]] for p in ours[:12]] == row["chara"], row["id"]
        assert [p["years"] for p in ours[12:]] == row["chara2"], row["id"]


@pytest.mark.oracle
def test_oracle_narayana(oracle_rows: list[dict[str, Any]]) -> None:
    for row in oracle_rows:
        ours = narayana_dasha(
            row["signs"], row["asc"], row["birth"], cycles=2, planet_longitudes=row["lons"]
        )
        assert [[p["sign"], p["years"]] for p in ours] == row["nara"], row["id"]
