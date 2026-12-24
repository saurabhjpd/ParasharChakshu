"""V8.2 Independent Semantic, Ablation, Boundary & Event-Isolation Tests for Sun Mahadasha."""

from __future__ import annotations

import pytest

from parashar.decision_intelligence.event_models import evaluate_20_events
from parashar.knowledge.dasha_clause_evaluator import (
    evaluate_clause,
    evaluate_period_clauses,
    load_applicable_clauses,
    load_sun_classical_clauses,
)


def _by_id(cid: str) -> dict:
    return next(c for c in load_sun_classical_clauses() if c["clause_id"] == cid)


def _p(pid: str, sign: int, **kw) -> dict:
    return {"id": pid, "sign": sign, **kw}


def _neg(*planets: dict, default_sign: int = 3) -> list[dict]:
    """Build a complete 9-graha chart so negative conjunction/aspect checks are conclusive."""
    by_id = {p["id"]: p for p in planets}
    return [
        by_id.get(g, _p(g, default_sign))
        for g in ("SU", "MO", "MA", "ME", "JU", "VE", "SA", "RA", "KE")
    ]


def test_sun_classical_overrides_generic_and_preserves_rahu() -> None:
    loaded = load_sun_classical_clauses()
    assert len(loaded) == 63
    active = {c["clause_id"] for c in load_applicable_clauses("SU", "JU", None)}
    assert "SU-MD-C01" in active and "SU-JU-C01" in active and "SU-JU-C02" in active
    assert not any(cid.startswith("BPHS-052-") for cid in active)
    # Wrong period excludes Sun clauses
    assert not any(
        cid.startswith("SU-")
        for cid in {c["clause_id"] for c in load_applicable_clauses("RA", "JU")}
    )
    # Rahu V8.1 override preserved untouched
    assert "RA-JU-C04" in {c["clause_id"] for c in load_applicable_clauses("RA", "JU")}
    assert all(c["scoring_eligibility"] is False for c in loaded)
    assert all(c["expert_review_status"] == "NOT_REVIEWED" for c in loaded)


# Independent fixtures: (clause_id, lagna, pos_planets, neg_planets, miss_planets)
_FIXTURES: list[tuple[str, int, list[dict], list[dict], list[dict]]] = [
    ("SU-MD-C01", 1, [_p("SU", 1)], [_p("SU", 6, dignity="ENEMY")], []),
    (
        "SU-MD-C02",
        1,
        [_p("SU", 7, dignity="DEBILITATED")],
        _neg(_p("SU", 1, dignity="EXALTED", shadbala_rupas=7.0)),
        [],
    ),
    ("SU-SU-C01", 1, [_p("SU", 5)], [_p("SU", 6, dignity="ENEMY")], []),
    ("SU-SU-C02", 1, [_p("SU", 7)], [_p("SU", 1, dignity="EXALTED")], []),
    ("SU-SU-C03", 4, [_p("SU", 1)], [_p("SU", 1)], []),  # Cancer owns 2
    ("SU-MO-C01", 1, [_p("MO", 4)], [_p("MO", 6, dignity="ENEMY")], []),
    (
        "SU-MO-C02",
        1,
        [_p("MO", 8, longitude=215), _p("SU", 1, longitude=5)],
        _neg(_p("MO", 2, longitude=40), _p("SU", 1, longitude=5)),
        [],
    ),
    (
        "SU-MO-C03",
        1,
        [_p("SU", 1), _p("MO", 6)],
        [_p("SU", 1), _p("MO", 5, shadbala_rupas=6.5)],
        [_p("SU", 1)],
    ),
    ("SU-MO-C04", 3, [_p("MO", 1)], [_p("MO", 1)], []),  # Gemini owns 2
    ("SU-MA-C01", 1, [_p("MA", 10)], [_p("MA", 6, dignity="ENEMY")], []),
    (
        "SU-MA-C02",
        1,
        [_p("SU", 1), _p("MA", 8)],
        _neg(_p("SU", 1), _p("MA", 6)),
        [],
    ),  # 6th NOT in v.19-20!
    (
        "SU-MA-C03",
        1,
        [_p("MA", 4, dignity="DEBILITATED")],
        [_p("MA", 10, dignity="EXALTED", shadbala_rupas=5.5)],
        [],
    ),
    ("SU-MA-C04", 7, [_p("MA", 1)], [_p("MA", 1)], []),  # Libra owns 2,7
    (
        "SU-RA-C01",
        1,
        [_p("RA", 9, ad_first_two_months=False), _p("JU", 9)],
        _neg(_p("RA", 9, d9_sign=1, ad_first_two_months=False), default_sign=10),
        [],
    ),
    ("SU-RA-C02", 1, [_p("RA", 11)], _neg(_p("RA", 8)), []),
    ("SU-RA-C03", 1, [_p("SU", 1), _p("RA", 12)], [_p("SU", 1), _p("RA", 6)], []),
    ("SU-RA-C04", 1, [_p("RA", 2)], _neg(_p("RA", 3), default_sign=4), []),
    ("SU-MD-C03", 2, [_p("SU", 1), _p("ME", 1)], [_p("SU", 1), _p("ME", 2)], [_p("SU", 1)]),
    ("SU-MD-C04", 1, [_p("SU", 1), _p("VE", 1)], [_p("SU", 1), _p("VE", 2)], [_p("SU", 1)]),
    ("SU-MD-C05", 1, [_p("SU", 1), _p("MO", 1)], [_p("SU", 1), _p("MO", 2)], [_p("SU", 1)]),
    ("SU-MD-C06", 1, [_p("SU", 7), _p("JU", 1)], _neg(_p("SU", 7), default_sign=6), [_p("SU", 7)]),
    ("SU-MD-C07", 1, [_p("SU", 7), _p("MA", 1)], _neg(_p("SU", 7), default_sign=6), [_p("SU", 7)]),
    ("SU-MO-C05", 1, [_p("MO", 2)], [_p("MO", 6)], []),
    ("SU-MO-C06", 1, [_p("MO", 8)], [_p("MO", 2)], []),
    ("SU-MO-C07", 1, [_p("SU", 4), _p("VE", 12)], _neg(_p("SU", 4), default_sign=5), [_p("SU", 4)]),
    ("SU-MA-C05", 2, [_p("MA", 8), _p("VE", 8)], [_p("MA", 8), _p("VE", 7)], [_p("MA", 8)]),
    (
        "SU-RA-C05",
        1,
        [_p("RA", 1, ad_first_two_months=True)],
        [_p("RA", 1, ad_first_two_months=False)],
        [_p("RA", 1)],
    ),
    ("SU-RA-C06", 1, [_p("RA", 3)], _neg(_p("RA", 8)), []),
    ("SU-RA-C07", 1, [_p("SU", 4), _p("RA", 11)], [_p("SU", 4), _p("RA", 12)], [_p("SU", 4)]),
]


@pytest.mark.parametrize("cid,lagna,pos,neg,miss", _FIXTURES)
def test_sun_clause_pos_neg_missing(
    cid: str, lagna: int, pos: list[dict], neg: list[dict], miss: list[dict]
) -> None:
    cl = _by_id(cid)
    ownership_neg_lagna = {
        "SU-SU-C03": 1,
        "SU-MO-C04": 1,
        "SU-MA-C04": 3,
    }
    if cid in ownership_neg_lagna:
        assert evaluate_clause(cl, pos, lagna_sign=lagna)["status"] == "MATCH"
        assert evaluate_clause(cl, neg, lagna_sign=ownership_neg_lagna[cid])["status"] == "NO_MATCH"
        missing_input = pos
        assert evaluate_clause(cl, missing_input, lagna_sign=None)["status"] == "UNKNOWN"
        return
    assert evaluate_clause(cl, pos, lagna_sign=lagna)["status"] == "MATCH"
    assert evaluate_clause(cl, neg, lagna_sign=lagna)["status"] == "NO_MATCH"
    assert evaluate_clause(cl, miss, lagna_sign=lagna)["status"] == "UNKNOWN"


def test_su_ke_unconditional_period_scoping() -> None:
    cl = _by_id("SU-KE-C01")
    assert cl["unconditional"] is True
    assert evaluate_clause(cl, [], lagna_sign=1)["status"] == "MATCH"
    assert "SU-KE-C01" in {c["clause_id"] for c in load_applicable_clauses("SU", "KE")}
    assert "SU-KE-C01" not in {c["clause_id"] for c in load_applicable_clauses("SU", "JU")}


def test_sun_rule_ablation_and_no_event_spillover() -> None:
    planets = [_p("SU", 1, shadbala_rupas=7.0), _p("JU", 9, longitude=12.0)]
    full = evaluate_period_clauses("SU", "JU", None, planets, lagna_sign=1)
    ablated = evaluate_period_clauses(
        "SU", "JU", None, planets, lagna_sign=1, disabled_clause_ids={"SU-JU-C02"}
    )
    assert len(full["matched_outcomes"]) > len(ablated["matched_outcomes"])

    rows = [
        {
            "rule_id": o["outcome_id"],
            "outcome_id": o["outcome_id"],
            "clause_id": cl["clause_id"],
            "parent_passage": cl["parent_passage"],
            "group": "bphs_clause_v7",
            "source_type": f"BPHS_CH{cl['chapter']}_V{cl['verse_start']}",
            "status": cl["status"],
            "direction": o["direction"],
            "domains": [o["domain"]],
            "event_keys": o["event_keys"],
        }
        for cl in full["clauses"]
        for o in cl["activated_outcomes"]
    ]
    ev = evaluate_20_events(
        {"domains": {}, "active_period": {"md": "SU", "ad": "JU"}}, matrix={"rows": rows}
    )
    assert any(
        x["clause_id"] == "SU-JU-C02"
        for x in ev["events"]["vehicle_acquisition"]["clause_event_evidence"]
    )
    assert ev["events"]["debt_repayment"]["clause_event_evidence"] == []
    assert all(e["affects_score"] is False for e in ev["events"].values())


def test_sun_all_12_ascendants_structural() -> None:
    grahas = ("SU", "MO", "MA", "RA", "JU", "SA", "ME", "KE", "VE")
    for lagna in range(1, 13):
        for ad in grahas:
            planets = [
                _p(g, ((lagna + i) % 12) + 1, shadbala_rupas=6.6) for i, g in enumerate(grahas)
            ]
            out = evaluate_period_clauses("SU", ad, None, planets, lagna_sign=lagna)
            assert out["evaluated_count"] > 0
            assert out["scoring_eligibility"] is False
