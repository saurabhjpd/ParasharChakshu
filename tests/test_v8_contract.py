"""V8 Classical Predictive Knowledge Contract Tests (Sections 8, 9, 10, 14)."""

from __future__ import annotations

from parashar.decision_intelligence.event_models import evaluate_20_events
from parashar.knowledge.dasha_clause_evaluator import (
    evaluate_clause,
    evaluate_condition,
    evaluate_period_clauses,
    load_applicable_clauses,
    load_dasha_clauses,
)


def _clause_by_id(cid: str) -> dict:
    for cl in load_dasha_clauses()["clauses"]:
        if cl["clause_id"] == cid:
            return cl
    raise KeyError(cid)


def _planet(pid: str, sign: int, **kw) -> dict:
    base = {"id": pid, "sign": sign}
    base.update(kw)
    return base


# --- Section 9: Universal condition engine ---


def test_universal_operators_except_unless_if_between_exists() -> None:
    planets = [
        _planet("JU", 4, dignity="EXALTED", combust=False, shadbala_rupas=6.2),
        _planet("RA", 4),
        _planet("MO", 1),
    ]
    # EXCEPT
    t_exc = evaluate_condition(
        {
            "condition_id": "EXC1",
            "base": {"planet": "JU", "attribute": "DIGNITY", "operator": "EQ", "value": "EXALTED"},
            "except": {"planet": "JU", "attribute": "COMBUST", "operator": "IS", "value": True},
        },
        planets,
        lagna_sign=1,
    )
    assert t_exc["result"] == "MATCH"
    assert t_exc["condition_id"] == "EXC1"
    assert t_exc["calculation_source"] == "LOGIC_ENGINE"

    # UNLESS suppresses when exception matches
    t_unl = evaluate_condition(
        {
            "condition_id": "UNL1",
            "base": {"planet": "JU", "attribute": "DIGNITY", "operator": "EQ", "value": "EXALTED"},
            "unless": {"planet": "JU", "attribute": "SIGN", "operator": "EQ", "value": 4},
        },
        planets,
        lagna_sign=1,
    )
    assert t_unl["result"] == "NO_MATCH"

    # IF/THEN/ELSE
    t_if = evaluate_condition(
        {
            "if": {"planet": "JU", "attribute": "SHADBALA", "operator": "BETWEEN", "value": [5.0, 8.0]},
            "then": {"planet": "JU", "attribute": "CONJUNCTION", "operator": "IN", "value": ["RA"]},
            "else": {"planet": "JU", "attribute": "SIGN", "operator": "EQ", "value": 10},
        },
        planets,
        lagna_sign=1,
    )
    assert t_if["result"] == "MATCH"

    # EXISTS
    t_ex = evaluate_condition(
        {"planet": "JU", "attribute": "HOUSE_FROM_MOON", "operator": "EXISTS", "value": True},
        planets,
        lagna_sign=1,
    )
    assert t_ex["result"] == "MATCH"
    assert t_ex["actual"] == 4

    # Missing fact -> UNKNOWN
    t_unk = evaluate_condition(
        {"planet": "JU", "attribute": "AVASTHA", "operator": "EQ", "value": "JAGRATA"},
        planets,
        lagna_sign=1,
    )
    assert t_unk["result"] == "UNKNOWN"
    assert t_unk["missing_calculation"] == "JU.AVASTHA"


def test_house_from_md_ad_and_exchange() -> None:
    planets = [
        _planet("JU", 1),  # Aries (ruled by MA)
        _planet("MA", 9),  # Sagittarius (ruled by JU) -> mutual exchange!
    ]
    t_exch = evaluate_condition(
        {"planet": "JU", "reference": "MA", "attribute": "EXCHANGE", "operator": "IS", "value": True},
        planets,
    )
    assert t_exch["result"] == "MATCH"
    t_hmd = evaluate_condition(
        {"planet": "MA", "attribute": "HOUSE_FROM_MD", "operator": "EQ", "value": 9},
        planets,
        md="JU",
    )
    assert t_hmd["result"] == "MATCH"


# --- Section 8: Mandatory RA/JU reference implementation counterfactuals ---


def test_ra_ju_counterfactuals() -> None:
    c_fav = _clause_by_id("BPHS-055-008-012-C01")
    c_rel = _clause_by_id("BPHS-055-015-017-C01")

    # 1. Favourable Jupiter
    r_fav = evaluate_clause(c_fav, [_planet("JU", 4, dignity="EXALTED", combust=False)], lagna_sign=4)
    assert r_fav["status"] == "MATCH"
    assert not r_fav["exception_applied"]

    # 2. Debilitated Jupiter without cancellation -> suppressed by exception
    r_deb = evaluate_clause(
        c_fav,
        [_planet("JU", 10, dignity="DEBILITATED", combust=False, neecha_bhanga=False)],
        lagna_sign=1,  # 10th house matches base, exception suppresses!
    )
    assert r_deb["status"] == "NO_MATCH"
    assert r_deb["exception_applied"] is True

    # 3. Combust Jupiter -> suppressed by exception
    r_comb = evaluate_clause(
        c_fav,
        [_planet("JU", 4, dignity="EXALTED", combust=True)],
        lagna_sign=4,
    )
    assert r_comb["status"] == "NO_MATCH"
    assert r_comb["exception_applied"] is True

    # 4. Debilitated Jupiter WITH Neecha Bhanga -> exception does not suppress
    r_nb = evaluate_clause(
        c_fav,
        [_planet("JU", 10, dignity="DEBILITATED", combust=False, neecha_bhanga=True)],
        lagna_sign=1,
    )
    assert r_nb["status"] == "MATCH"
    assert r_nb["exception_applied"] is False

    # 5. Relative house from Rahu + STRONG -> MATCH
    r_rs = evaluate_clause(
        c_rel,
        [_planet("RA", 1), _planet("JU", 5, shadbala_rupas=6.5)],
        lagna_sign=1,
    )
    assert r_rs["status"] == "MATCH"

    assert evaluate_clause(
        c_rel, [_planet("RA", 1), _planet("JU", 5, shadbala_rupas=6.0)], lagna_sign=1
    )["status"] == "NO_MATCH"

    # 6. Favourable from Lagna (5th) but adverse from Rahu (8th) -> NO_MATCH
    r_adv_ra = evaluate_clause(
        c_rel,
        [_planet("RA", 10), _planet("JU", 5, shadbala_rupas=6.5)],
        lagna_sign=1,
    )
    assert r_adv_ra["status"] == "NO_MATCH"

    # 7. Favourable from Rahu but WEAK -> NO_MATCH
    r_weak = evaluate_clause(
        c_rel,
        [_planet("RA", 1), _planet("JU", 5, shadbala_rupas=3.5)],
        lagna_sign=1,
    )
    assert r_weak["status"] == "NO_MATCH"

    # 8. Favourable from Rahu but missing strength -> UNKNOWN
    r_miss = evaluate_clause(
        c_rel,
        [_planet("RA", 1), _planet("JU", 5)],
        lagna_sign=1,
    )
    assert r_miss["status"] == "UNKNOWN"

    # 9. Wrong period (SU/MA) does not load RA/JU clauses
    su_ma_ids = {c["clause_id"] for c in load_applicable_clauses("SU", "MA", None)}
    assert "BPHS-055-008-012-C01" not in su_ma_ids
    assert "BPHS-055-015-017-C01" not in su_ma_ids


# --- Section 10: Strict explicit event_keys isolation ---


def test_event_models_require_explicit_event_keys() -> None:
    matrix = {
        "rows": [
            {
                "rule_id": "BPHS-047-034-039-C01-OUT-02",
                "outcome_id": "BPHS-047-034-039-C01-OUT-02",
                "clause_id": "BPHS-047-034-039-C01",
                "parent_passage": "BPHS-047-RA",
                "group": "bphs_clause_v7",
                "source_type": "BPHS_CH47_V34",
                "status": "MATCH",
                "direction": "SUPPORT",
                "domains": ["career"],
                "event_keys": ["professional_recognition"],
            },
            {
                "rule_id": "BPHS-047-034-039-C01-OUT-01",
                "outcome_id": "BPHS-047-034-039-C01-OUT-01",
                "clause_id": "BPHS-047-034-039-C01",
                "parent_passage": "BPHS-047-RA",
                "group": "bphs_clause_v7",
                "source_type": "BPHS_CH47_V34",
                "status": "MATCH",
                "direction": "SUPPORT",
                "domains": ["finance"],
                "event_keys": ["financial_gain"],
            },
        ]
    }
    res = evaluate_20_events({"domains": {}, "active_period": {"md": "RA", "ad": "JU"}}, matrix=matrix)
    evs = res["events"]

    # Explicitly mapped events receive evidence (classified as ACTIVE_DASHA for bphs_clause_v7)
    assert len(evs["professional_recognition"]["clause_event_evidence"]) == 1
    assert len(evs["professional_recognition"]["active_clause_evidence"]) == 1
    assert evs["professional_recognition"]["evidence_scope"] == "ACTIVE_DASHA"
    assert evs["professional_recognition"]["activation_state"] == "ACTIVE_PERIOD_EVIDENCE"
    assert evs["professional_recognition"]["active_clause_evidence"][0]["evidence_layer"] == "ACTIVE_DASHA"
    assert len(evs["financial_gain"]["clause_event_evidence"]) == 1

    # General career/finance support MUST NOT spill into unrelated events
    assert evs["employment"]["clause_event_evidence"] == []
    assert evs["promotion"]["clause_event_evidence"] == []
    assert evs["job_change"]["clause_event_evidence"] == []
    assert evs["property_acquisition"]["clause_event_evidence"] == []
    assert evs["debt_repayment"]["clause_event_evidence"] == []

    # Scoring safeguard preserved on all 20 events
    assert all(e["affects_score"] is False for e in evs.values())


# --- Section 14: 100+ diverse engineering chart fixtures ---


def test_108_engineering_chart_fixtures_structural_and_purity() -> None:
    grahas = ("SU", "MO", "MA", "ME", "JU", "VE", "SA", "RA", "KE")
    checked = 0
    for lagna_sign in range(1, 13):  # all 12 ascendants
        for idx, md in enumerate(grahas):  # all 9 MDs
            ad = grahas[(idx + 2) % 9]
            planets = [
                _planet(g, ((lagna_sign + i * 2) % 12) + 1, shadbala_rupas=5.5 if i % 2 == 0 else 4.0)
                for i, g in enumerate(grahas)
            ]
            out = evaluate_period_clauses(md, ad, None, planets, lagna_sign=lagna_sign)
            assert out["scoring_eligibility"] is False
            for cl in out["clauses"]:
                assert cl["scoring_eligibility"] is False
                dirs = {o["direction"] for o in cl["activated_outcomes"]}
                assert not ("SUPPORT" in dirs and "CAUTION" in dirs)
            checked += 1
    assert checked == 108


def test_ch61_v2_exception_and_v13_mo_ra_conditional() -> None:
    # BPHS Ch. 61 v. 13 (MO-RA-ADV): conditional on RA conjunct a natural malefic
    c_mora = _clause_by_id("BPHS-061-MO-RA-ADV")
    r_hit = evaluate_clause(c_mora, [_planet("RA", 2), _planet("MA", 2)], lagna_sign=1)
    assert r_hit["status"] == "MATCH"
    assert not r_hit["exception_applied"]

    r_miss = evaluate_clause(c_mora, [_planet("RA", 2), _planet("MA", 8)], lagna_sign=1)
    assert r_miss["status"] == "UNKNOWN"
    complete = [_planet("RA", 2)] + [_planet(pid, 8) for pid in ("MA","SU","SA","KE")]
    assert evaluate_clause(c_mora, complete, lagna_sign=1)["status"] == "NO_MATCH"

    # BPHS Ch. 61 v. 2 mitigation suppresses cautionary PD when PD lord is in Trikona [1,5,9]
    r_mit = evaluate_clause(c_mora, [_planet("RA", 1), _planet("MA", 1)], lagna_sign=1)
    assert r_mit["status"] == "NO_MATCH"
    assert r_mit["exception_applied"] is True
