from sqlalchemy import text

from parashar.decision_intelligence.candidate_research import transit_contexts
from parashar.decision_intelligence.extended_research import add_transits
from parashar.knowledge.legacy_research import check
from parashar.knowledge.pg_backend_bridge import get_engine
from parashar.knowledge.v45_chart_facts import _evaluate


def test_private_legacy_truth_table():
    with get_engine().connect() as conn:
        rules = dict(
            conn.execute(
                text("""select r.rule_id,v.condition_tree from knowledge.rules r join knowledge.rule_versions v on v.rule_id=r.id
        join knowledge.release_members m on m.rule_version_id=v.id join knowledge.knowledge_releases k on k.id=m.release_id
        where k.release_code='v53_legacy_research_01' and not k.is_active and not r.scoring_eligibility""")
            ).all()
        )
    active = {
        "BR1": {"lagna": 5, "SU ME MA": True},
        "BR2": {"lagna": 5, "SU ME JU": True},
        "BR3": {"lagna": 5, "SU ME": True},
        "SC2": {"lord10.weak": True, "lord10.malefic": True},
    }
    for num, house, nature in [
        (1, 1, "malefic"),
        (2, 1, "benefic"),
        (3, 8, "malefic"),
        (7, 7, "malefic"),
        (9, 10, "benefic"),
        (11, 9, "malefic"),
        (13, 5, "benefic"),
        (16, 11, "benefic"),
    ]:
        active[f"DD{num}"] = {"md": "RA", "RA.house": house, "ad.nature": nature}
    for num, ad, extra in [
        (20, "RA", {"RA.house": 6, "RA.benefic_aspect": True}),
        (22, "RA", {"RA.house": 8, "RA.malefic": True}),
        (35, "JU", {"JU.malefic": True}),
        (42, "SA", {"SA.enemy": True}),
        (44, "SA", {"SA.from_RA": 8}),
        (46, "ME", {"ME.strong": True}),
        (52, "ME", {"ME.SA_aspect": True}),
        (58, "KE", {"KE.benefic_aspect": True}),
        (59, "KE", {"KE.lord1": True}),
        (63, "VE", {"VE.house": 4, "VE.strong": True}),
        (68, "VE", {"VE.MA": True}),
        (71, "VE", {"VE.from_RA": 5, "VE.benefic": True}),
        (73, "VE", {"VE.malefic": True}),
        (76, "SU", {"SU.d9": 5, "SU.benefic_aspect": True}),
        (79, "SU", {"SU.lord9": True, "SU.lord10_aspect": True}),
        (84, "MO", {"MO.sign_lord": "ME"}),
        (92, "MA", {"MA.house": 11, "MA.sign": 10, "MA.benefic": True}),
        (96, "MA", {"MA.from_RA": 12, "MA.malefic": True}),
    ]:
        active[f"DD{num}"] = {"md": "RA", "ad": ad, **extra}
    assert rules.keys() == active.keys()
    for rid, values in active.items():
        assert check(rules[rid], values) is True, rid
        assert check(rules[rid], {}) is None, rid
        assert (
            check(rules[rid], {**values, "lagna": 4, "md": "SU", "lord10.weak": False}) is False
        ), rid


def test_isolated_context():
    tree = {
        "all": [
            {"fact": "planet.name", "op": "EQ", "value": "SUN"},
            {"fact": "planet.house", "op": "EQ", "value": 9},
        ]
    }
    contexts = [
        {"planet.name": "SUN", "planet.house": 5},
        {"planet.name": "MOON", "planet.house": 9},
    ]
    assert _evaluate(tree, [], {"planet.contexts": contexts})[0] == "NO_MATCH"
    assert (
        _evaluate(
            {"fact": "eighth_lord.house_from_lagna", "op": "HOUSE_CATEGORY", "value": "NON_KENDRA"},
            [],
            {"eighth_lord.house_from_lagna": 8},
        )[0]
        == "MATCH"
    )


def test_inclusive_latta_wrap():
    signs = dict.fromkeys(["SU", "MO", "MA", "ME", "JU", "VE", "SA"], 1)
    facts = {"lagna.sign": 1, "transit.contexts": transit_contexts({"SU": 8, "VE": 2}, 1)}
    add_transits(facts, signs, 0, {"SU": 16.5 * 360 / 27, "VE": 4.5 * 360 / 27})
    for ctx in facts["transit.contexts"].values():
        assert ctx["transit.latta_hits_janma_nakshatra"]
        assert 0 <= ctx["transit.bhinnashtakavarga_bindus"] <= 8
