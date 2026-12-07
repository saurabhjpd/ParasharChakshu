"""AC-601, AC-604, AC-606, AC-607, AC-610. Rules here are synthetic test fixtures,
not curated astrological content (content depends on decision D-09)."""

import copy

import pytest

from parashar.knowledge.engine import Fact, evaluate
from parashar.knowledge.schema import FactRegistry, FactSpec, RuleError, load_rules, parse_rule

REG = FactRegistry(
    [
        FactSpec("planet.ju.sign", "sign"),
        FactSpec("planet.ju.house.whole", "house"),
        FactSpec("lagna.sign", "sign"),
    ]
)

BASE = {
    "id": "R-TEST-0001",
    "condition": {"op": "eq", "key": "planet.ju.house.whole", "value": 1},
    "slots": ["planet.ju.sign"],
    "templates": {
        "en": "Fixture: Jupiter in {planet.ju.sign} may be noted here.",
        "hi": "परीक्षण: {planet.ju.sign} में गुरु यहाँ दर्शाया जा सकता है।",
    },
    "language_class": "TENDENCY",
    "tier": "A",
    "provenance": {
        "source_text": "TEST",
        "reference": "n/a",
        "edition": "n/a",
        "school": "S1",
        "curator": "test",
        "review_date": "2026-12-03",
        "rule_version": "1",
    },
}


def mk(**over):
    d = copy.deepcopy(BASE)
    d.update(over)
    return d


FACTS = {
    "planet.ju.sign": Fact(4),
    "planet.ju.house.whole": Fact(1),
    "lagna.sign": Fact(4),
}


def test_ac601_rejects_unknown_key_and_code():
    with pytest.raises(RuleError) as e:
        parse_rule(mk(condition={"op": "eq", "key": "planet.zz.sign", "value": 1}), REG)
    assert e.value.code == "UNKNOWN_KEY"
    with pytest.raises(RuleError) as e:
        parse_rule(mk(condition={"exec": "x"}), REG)
    assert e.value.code in {"COND_OP", "COND_SHAPE"}
    assert parse_rule(mk(), REG).id == "R-TEST-0001"


def test_ac604_template_provenance_slots():
    bad = mk(templates={"en": BASE["templates"]["en"]})
    with pytest.raises(RuleError) as e:
        parse_rule(bad, REG)
    assert e.value.code == "TEMPLATE_MISSING"
    p = copy.deepcopy(BASE["provenance"])
    del p["school"]
    with pytest.raises(RuleError) as e:
        parse_rule(mk(provenance=p), REG)
    assert e.value.code == "PROVENANCE"
    t = dict(BASE["templates"])
    t["hi"] = "परीक्षण: गुरु।"
    with pytest.raises(RuleError) as e:
        parse_rule(mk(templates=t), REG)
    assert e.value.code == "TEMPLATE_SLOTS"


def test_ac610_policy_lint():
    t = dict(BASE["templates"])
    t["en"] = "Jupiter in {planet.ju.sign} will definitely help."
    with pytest.raises(RuleError) as e:
        parse_rule(mk(templates=t), REG)
    assert e.value.code == "POLICY"
    t["en"] = "Mention of death in {planet.ju.sign}."
    with pytest.raises(RuleError):
        parse_rule(mk(templates=t), REG)


def test_duplicate_ids_rejected():
    with pytest.raises(RuleError) as e:
        load_rules([mk(), mk()], REG)
    assert e.value.code == "RULE_ID_DUPLICATE"


def test_ac607_grounding_and_both_languages():
    rules = load_rules([mk()], REG)
    ev = evaluate(rules, FACTS, REG)
    assert ev.status == "OK" and len(ev.statements) == 1
    s = ev.statements[0]
    assert s.rule_id == "R-TEST-0001" and s.facts["planet.ju.sign"] == 4
    assert "Karka" in s.text["en"] and "कर्क" in s.text["hi"]
    # differential: removing the rule removes the statement
    assert evaluate([], FACTS, REG).statements == ()


def test_ac607_insufficient_data_codes():
    rules = load_rules([mk()], REG)
    no_match = dict(FACTS, **{"planet.ju.house.whole": Fact(5)})
    ev = evaluate(rules, no_match, REG)
    assert ev.status == "INSUFFICIENT_DATA" and ev.reason_codes == ("NO_RULE",)
    assert ev.audit[0].reason == "CONDITION_FALSE"
    var = dict(FACTS, **{"planet.ju.house.whole": Fact(1, "VARIABLE")})
    ev = evaluate(rules, var, REG)
    assert ev.status == "INSUFFICIENT_DATA" and ev.reason_codes == ("TIME_UNCERTAIN",)


def _conflict(rid, school, tier):
    p = copy.deepcopy(BASE["provenance"])
    p["school"] = school
    return mk(id=rid, provenance=p, tier=tier, conflict_group="G1")


def test_ac606_conflict_resolution():
    rules = load_rules(
        [_conflict("R-TEST-0002", "S1", "B"), _conflict("R-TEST-0003", "S1", "A")], REG
    )
    ev = evaluate(rules, FACTS, REG, school_precedence=("S1",))
    assert [s.rule_id for s in ev.statements] == ["R-TEST-0003"]
    tie = load_rules(
        [_conflict("R-TEST-0004", "S1", "A"), _conflict("R-TEST-0005", "S1", "A")], REG
    )
    both = evaluate(tie, FACTS, REG, school_precedence=("S1",))
    assert len(both.statements) == 2 and all(
        s.flags == ("CONFLICT_UNRESOLVED",) for s in both.statements
    )
    sup = evaluate(tie, FACTS, REG, school_precedence=("S1",), on_unresolved="suppress")
    assert sup.statements == () and sup.status == "INSUFFICIENT_DATA"
    school = load_rules(
        [_conflict("R-TEST-0006", "S2", "A"), _conflict("R-TEST-0007", "S1", "C")], REG
    )
    ev = evaluate(school, FACTS, REG, school_precedence=("S1", "S2"))
    assert [s.rule_id for s in ev.statements] == ["R-TEST-0007"]
