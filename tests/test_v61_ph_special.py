import json
from pathlib import Path
from typing import Any

import pytest

from parashar.decision_intelligence.v61_ph_special import contexts


@pytest.mark.parametrize(
    "row",
    [
        r
        for r in json.loads(Path("docs/v61/ph_special.json").read_text())
        if r["decision"] == "IMPLEMENTED"
    ],
)
def test_empty_input(row: dict[str, Any]) -> None:
    assert contexts(row["rule_id"], {}) is None


def test_mala() -> None:
    f = {
        p + ".house": h
        for p, h in zip(
            ["SU", "MO", "MA", "ME", "JU", "VE", "SA"], [12, 1, 2, 3, 4, 4, 4], strict=True
        )
    }
    assert contexts("PH-06-21-R02", f) == [
        {"yoga.planets_consecutive_from_dusthana": True, "yoga.dusthana_span_house_count": 5}
    ]
    f["ME.house"] = 6
    assert not (contexts("PH-06-21-R02", f) or [{}])[0]["yoga.planets_consecutive_from_dusthana"]


def test_distinct_fourth() -> None:
    f = {"L4.planet": "MO", "MO.house": 8, "SU.house": 4, "MA.house": 4}
    rows = contexts("PH-16-14-R01", f)
    assert rows and [r["mars_sun.conjunct_target"] for r in rows] == [False, True]


def test_dasha_strength_ties() -> None:
    strength = {"VE": 7, "MO": 6, "MA": 7}
    f = {"L7.sign": 1, "L7.d9_sign": 8, "dasha.md_lord": "VE", "_v61_strengths": strength}
    assert contexts("PH-10-14-R01", f) is None
    strength["MA"] = 5
    assert contexts("PH-10-14-R01", f) == [{"dasha.is_strongest_marriage_significator": True}]


def test_transits() -> None:
    f = {"_v61_transits": {"SA": 0, "SU": 60}, "upagraha.gulika.sign": 7, "nisheka_lagna.sign": 1}
    assert contexts("PH-17-21-R01", f) == [
        {"transit.house_from_target_sign": {"house": 7, "target": "natal.gulika_sign"}}
    ]
    assert contexts("PH-12-31-R01", f) == [{"transit.sun.house_from_nisheka_lagna": 3}]
    assert contexts("PH-12-31-R01", {"_v61_transits": {"SU": 60}, "lagna.sign": 1}) is None


def test_dhuma() -> None:
    f = {
        "upagraha.dhuma.house_from_lagna": 3,
        "L3.planet": "VE",
        "dasha.md_lord": "VE",
        "L2.planet": "MO",
        "upagraha.vyatipata.house_from_lagna": 2,
    }
    assert contexts("PH-25-23-R01", f) == [
        {"upagraha.dhooma.active_affliction": True, "upagraha.vyatipata.active_affliction": False}
    ]


def test_paksha() -> None:
    f = {"SU.sign": 1, "MO.sign": 3, "SU.degree_in_sign": 0, "MO.degree_in_sign": 0}
    assert contexts("PH-12-15-R01", f) == [{"santan_tithi.paksha": "KRISHNA"}]
