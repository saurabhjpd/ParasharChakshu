import json
from pathlib import Path

import pytest

from parashar.decision_intelligence.v61_sc import contexts


def chart():
    facts = {"lagna.sign": 1}
    for p, s in zip(
        ["SU", "MO", "MA", "ME", "JU", "VE", "SA", "RA", "KE"], (1, 3, 6, 3, 7, 3, 10, 4, 10), strict=True
    ):
        facts[p + ".sign"] = s
        facts[p + ".natural_nature"] = (
            "NATURAL_BENEFIC" if p in ("MO", "ME", "JU", "VE") else "NATURAL_MALEFIC"
        )
        facts[p + ".d9_sign"] = 1
    return facts


@pytest.mark.parametrize(
    "rid",
    [
        x["rule_id"]
        for x in json.loads(Path("docs/v61/sc.json").read_text())
        if x["decision"] == "IMPLEMENTED"
    ],
)
def test_missing_chart(rid):
    assert contexts(rid, {}) is None
    f = chart()
    f.update({"nisheka." + k: v for k, v in f.items()})
    f["father.janma_sign"] = 6
    f["_v61_transits"] = {"SU": 60}
    assert contexts(rid, f)


def test_same_target_and_aspect():
    rows = contexts("SC-02-04-LORD-OR-DUSTHANA", chart())
    assert len(rows) == 12
    assert rows[0]["bhava.benefic_aspect"]
    assert rows[0]["bhava_lord.house"] == 6
    assert rows[1]["bhava_lord.house"] == 3
    assert rows[1]["bhava_lord.house_from_bhava"] == 2
    assert not rows[1]["bhava.benefic_aspect"]


def test_occupants_and_missing_mandi():
    f = chart()
    rid = "SC-04-53-EAR-ORNAMENT-TYPE"
    assert [x["house_3.occupant"] for x in contexts(rid, f)] == [None, "MO", "ME", "VE"]
    f["upagraha.mandi.sign"] = 3
    assert [x["house_3.occupant"] for x in contexts(rid, f)] == ["MO", "ME", "VE", "MANDI"]


def test_no_natal_leakage():
    f = chart()
    assert contexts("SC-02-42-NISHEKA-TWINS", f) is None
    assert contexts("SC-07-079-SYNASTRY-FATHER-8TH-RASHI", f) is None
    f["father.janma_sign"] = 6
    assert (
        contexts("SC-07-079-SYNASTRY-FATHER-8TH-RASHI", f)[0][
            "synastry.father_janma_to_native_lagna"
        ]
        == 8
    )
    f["nisheka.lagna.sign"] = 12
    f["_v61_transits"] = {"SU": 30}
    assert (
        contexts("SC-02-38-NISHEKA-SUN-TRANSIT", f)[0]["transit.SU_house_from_nisheka_lagna"] == 3
    )
