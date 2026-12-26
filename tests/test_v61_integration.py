from datetime import UTC, datetime

import pytest

from parashar.contracts.dignity import GRAHAS_7
from parashar.decision_intelligence.v61_uk import contexts, hemmed
from parashar.knowledge.v45_chart_facts import evaluate_targets
from parashar.timeephem.ephemeris import SkyfieldEphemeris
from parashar.timeephem.timeconv import julian_day_ut


def test_no_cross_target_matches_or_exception_leaks():
    a, b, x = ({"fact": k, "op": "EQ", "value": True} for k in ("a", "b", "x"))
    tree = {"all": [a, b]}
    bindings = [{"a": True, "b": False, "_target": 1}, {"a": False, "b": True, "_target": 2}]
    assert evaluate_targets(tree, [], {}, bindings)[0] == "NO_MATCH"
    bindings[0]["b"] = True
    assert evaluate_targets(tree, [x], {}, bindings)[0] == "UNKNOWN"
    bindings[1]["x"] = True
    bindings[0]["x"] = False
    state, _, trace = evaluate_targets(tree, [x], {}, bindings)
    assert state == "MATCH" and trace[0]["target"] == {"_target": 1}
    assert trace[1]["status"] == "NO_MATCH"


@pytest.mark.parametrize("lon,index", [(0, 1), (9.999, 1), (10, 2), (20, 3), (30, 1), (359.99, 3)])
def test_annual_drekkana(lon, index):
    rid = "UK-K1C6-42-ANNUAL-LAGNA-DREKKANA"
    assert contexts(rid, {"lagna.longitude": lon}) is None
    assert contexts(rid, {"_v61_annual_asc": lon})[0]["annual_lagna.drekkana_index"] == index


def test_open_arc_wrap_and_boundaries():
    natal = dict.fromkeys(GRAHAS_7, 340)
    natal.update(MO=20, SU=0, MA=350, SA=20)
    r = contexts("UK-K1C1-11-INSIDE", {"_v61_natal": natal, "lagna.longitude": 350})
    vals = {x["planet.code"]: x["planet.between_lagna_and_moon"] for x in r}
    assert vals["SU"] and not vals["JU"] and "MO" not in vals
    assert vals["MA"] is vals["SA"] is None


def test_hemmed_requires_both_sides():
    f = {p + ".sign": 1 for p in GRAHAS_7}
    f.update({p + ".natural_nature": "NATURAL_BENEFIC" for p in GRAHAS_7})
    f.update({"JU.sign": 12, "VE.sign": 2, "VE.is_strong": True})
    assert hemmed(1, f) is None
    f["JU.is_strong"] = True
    assert hemmed(1, f)
    f["JU.sign"] = 2
    assert hemmed(1, f) is False


def test_exclusions_do_not_claim_contact_or_visibility():
    eph = SkyfieldEphemeris()

    def excluded(*date):
        return eph.eclipse_exclusions(float(julian_day_ut(datetime(*date, tzinfo=UTC))))

    assert excluded(2024, 4, 8, 18, 17) == {"event.during_lunar_eclipse": False}
    assert excluded(2022, 11, 8, 11) == {"event.during_solar_eclipse": False}
    assert len(excluded(2024, 4, 15)) == 2


def test_individual_marks_stay_with_the_same_karaka_and_sign():
    from parashar.decision_intelligence.v61_ph_special import contexts as ph

    f = {p + ".sign": 12 for p in GRAHAS_7}
    # Sun BAV at the second sign from Pisces has a Sun mark but no Moon mark.
    f["_v61_transits"] = dict.fromkeys(GRAHAS_7, 0.0)
    rows = ph("PH-23-14-R01", f)
    m = {(r["_target"], r["planet.code"]): r["transit.from_karaka_has_bindu"] for r in rows}
    assert m["SU:H2:S1", "SU"] and not m["MO:H2:S1", "SU"]
    assert len(m) == 49
    # From Sun at offset 2, neither transiting Moon nor Mercury gets a mark.
    f["_v61_transits"].update({p: 60.0 for p in ("MA", "JU", "VE", "SA", "SU")})
    groups = ph("PH-23-15-R01", f)
    group = next(r for r in groups if r["_target"].startswith("SU:H2:S1:"))
    assert group["transit.house_planet_count"] == 0
    del f["_v61_transits"]["SU"]
    assert ph("PH-23-14-R02", f) is None
