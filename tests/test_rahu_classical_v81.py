"""V8.1 Independent Semantic & Counterfactual Tests for all 10 Rahu Period Groups.

Tests every one of the 47 classical Rahu clauses against independently authored
Kundali facts (positive, negative, missing-fact, wrong-period, exception, and
end-to-end event contribution checks). Zero calls to evaluator to compute expected values.
"""

from __future__ import annotations

import pytest

from parashar.decision_intelligence.event_models import evaluate_20_events
from parashar.knowledge.dasha_clause_evaluator import (
    evaluate_clause,
    evaluate_period_clauses,
    load_applicable_clauses,
    load_rahu_classical_clauses,
)


def _by_id(cid: str) -> dict:
    return next(c for c in load_rahu_classical_clauses() if c["clause_id"] == cid)


def _p(pid: str, sign: int, **kw) -> dict:
    return {"id": pid, "sign": sign, **kw}


def test_rahu_classical_overrides_generic_templates() -> None:
    loaded = load_rahu_classical_clauses()
    assert len(loaded) == 47
    # Runtime loader serves V8.1 RA-* clauses and suppresses old generic BPHS-047/055 templates
    active_ids = {c["clause_id"] for c in load_applicable_clauses("RA", "JU", None)}
    assert "RA-MD-C01" in active_ids
    assert "RA-JU-C01" in active_ids
    assert "RA-JU-C04" in active_ids
    assert "BPHS-055-008-012-C01" not in active_ids
    assert "BPHS-047-034-039-C01" not in active_ids
    # Wrong period excludes all Rahu classical clauses
    other_ids = {c["clause_id"] for c in load_applicable_clauses("SU", "MA", None)}
    assert not any(cid.startswith("RA-") for cid in other_ids)
    # Scoring safeguard preserved everywhere
    assert all(c["scoring_eligibility"] is False for c in loaded)
    assert all(c["expert_review_status"] == "NOT_REVIEWED" for c in loaded)


# Independent fixtures: (clause_id, lagna_sign, pos_planets, neg_planets, miss_planets)
_FIXTURES: list[tuple[str, int, list[dict], list[dict], list[dict]]] = [
    # 01. Rahu MD (Ch. 47 v. 34-43)
    ("RA-MD-C01", 1, [_p("RA", 2)], [_p("RA", 1)], []),
    ("RA-MD-C02", 1, [_p("RA", 10), _p("JU", 10)], [_p("RA", 8)], []),
    ("RA-MD-C03", 1, [_p("RA", 8)], [_p("RA", 6)], []),  # 6th NOT in Ch. 47 v. 40!
    ("RA-MD-C04", 1, [_p("RA", 8)], [_p("RA", 2), _p("JU", 2)], []),
    # 02. Rahu-Rahu (Ch. 55 v. 1-7) — incl. 6th-house distinction!
    ("RA-RA-C01", 3, [_p("RA", 8)], [_p("RA", 8)], []),  # Gemini lagna: Scorpio=H6 MATCH!
    ("RA-RA-C02", 2, [_p("RA", 2), _p("SA", 2)], [_p("RA", 2), _p("JU", 2)], []),  # Taurus lagna: SA=Yogakaraka, JU!=Yogakaraka
    ("RA-RA-C03", 1, [_p("RA", 12)], [_p("RA", 6)], []),  # 6th NOT in v. 5-6!
    ("RA-RA-C04", 1, [_p("RA", 7)], [_p("RA", 3)], []),
    # 03. Rahu-Jupiter (Ch. 55 v. 8-20) — reference case
    ("RA-JU-C01", 1, [_p("JU", 4, d9_sign=1)], [_p("JU", 10, d9_sign=10)], []),
    ("RA-JU-C02", 1, [_p("JU", 9, combust=False)], [_p("JU", 6, combust=False)], []),
    ("RA-JU-C03", 1, [_p("JU", 10, dignity="DEBILITATED")], [_p("JU", 4, dignity="EXALTED", combust=False)], []),
    ("RA-JU-C04", 1, [_p("RA", 1), _p("JU", 5, shadbala_rupas=6.6)], [_p("RA", 10), _p("JU", 5, shadbala_rupas=6.6)], [_p("RA", 1), _p("JU", 5)]),
    ("RA-JU-C05", 1, [_p("RA", 1), _p("JU", 8)], [_p("RA", 1), _p("JU", 5)], []),
    ("RA-JU-C06", 11, [_p("JU", 1)], [_p("JU", 1)], []),  # Aquarius lagna: JU owns 2,11
    # 04. Rahu-Saturn (Ch. 55 v. 21-29)
    ("RA-SA-C01", 1, [_p("SA", 7)], [_p("SA", 8, dignity="ENEMY")], []),
    ("RA-SA-C02", 1, [_p("SA", 12)], [_p("SA", 7, dignity="EXALTED")], []),
    ("RA-SA-C03", 1, [_p("RA", 1), _p("SA", 6)], [_p("RA", 1), _p("SA", 5)], []),
    ("RA-SA-C04", 9, [_p("SA", 1)], [_p("SA", 1)], []),  # Sag lagna: SA owns 2,3
    # 05. Rahu-Mercury (Ch. 55 v. 30-39)
    ("RA-ME-C01", 1, [_p("ME", 5, shadbala_rupas=7.2)], [_p("ME", 5, shadbala_rupas=6.9)], [_p("ME", 5)]),
    ("RA-ME-C02", 1, [_p("RA", 1), _p("ME", 9)], [_p("RA", 1), _p("ME", 8)], []),
    ("RA-ME-C03", 1, [_p("ME", 2), _p("SA", 2)], [_p("ME", 2)], []),
    ("RA-ME-C04", 5, [_p("ME", 1)], [_p("ME", 1)], []),  # Leo lagna: ME owns 2,11
    # 06. Rahu-Ketu (Ch. 55 v. 40-45)
    ("RA-KE-C02", 1, [_p("KE", 5), _p("JU", 5)], [_p("KE", 5)], []),
    ("RA-KE-C05", 2, [_p("KE",5), _p("JU",5)], [_p("KE",5), _p("JU",4)], [_p("KE",5)]),
    ("RA-KE-C06", 2, [_p("KE",5), _p("VE",5)], [_p("KE",5), _p("VE",4)], [_p("KE",5)]),
    ("RA-KE-C03", 1, [_p("KE", 9)], [_p("KE", 8)], []),
    ("RA-KE-C04", 1, [_p("KE", 12, shadbala_rupas=3.2)], [_p("KE", 12, shadbala_rupas=6.2)], [_p("KE", 12)]),
    # 07. Rahu-Venus (Ch. 55 v. 46-59)
    ("RA-VE-C01", 1, [_p("VE", 11, shadbala_rupas=5.6)], [_p("VE", 11, shadbala_rupas=5.4)], [_p("VE", 11)]),
    ("RA-VE-C02", 1, [_p("VE", 12, d9_sign=1)], [_p("VE", 6, d9_sign=1)], []),
    ("RA-VE-C03", 1, [_p("VE", 2), _p("SA", 2)], [_p("VE", 2)], []),
    ("RA-VE-C04", 1, [_p("RA", 1), _p("VE", 10)], [_p("RA", 1), _p("VE", 8)], []),
    ("RA-VE-C05", 1, [_p("RA", 1), _p("VE", 8), _p("MA", 8)], [_p("RA", 1), _p("VE", 8)], []),
    ("RA-VE-C06", 1, [_p("VE", 1)], [_p("VE", 1)], []),  # Aries lagna: VE owns 2,7
    # 08. Rahu-Sun (Ch. 55 v. 60-67)
    ("RA-SU-C01", 1, [_p("SU", 1, d9_sign=1)], [_p("SU", 6, dignity="ENEMY", d9_sign=10)], []),
    ("RA-SU-C05", 1, [_p("SU", 5), _p("MA", 5)], [_p("SU", 5), _p("MA", 4), _p("VE", 4), _p("SA", 4)], [_p("SU", 5), _p("MA", 4)]),
    ("RA-SU-C02", 1, [_p("RA", 1), _p("SU", 6)], [_p("RA", 1), _p("SU", 5)], []),
    ("RA-SU-C03", 1, [_p("RA", 1), _p("SU", 11)], [_p("RA", 1), _p("SU", 12)], []),
    ("RA-SU-C04", 4, [_p("SU", 1)], [_p("SU", 1)], []),  # Cancer lagna: SU owns 2
    # 09. Rahu-Moon (Ch. 55 v. 68-75)
    ("RA-MO-C01", 1, [_p("MO", 2)], [_p("MO", 8, dignity="DEBILITATED")], []),
    ("RA-MO-C02", 1, [_p("RA", 1), _p("MO", 9)], [_p("RA", 1), _p("MO", 6)], []),
    ("RA-MO-C03", 1, [_p("RA", 1), _p("MO", 12, shadbala_rupas=3.0)], [_p("RA", 1), _p("MO", 12, shadbala_rupas=6.5)], [_p("RA", 1), _p("MO", 12)]),
    ("RA-MO-C04", 3, [_p("MO", 1)], [_p("MO", 1)], []),  # Gemini lagna: MO owns 2
    # 10. Rahu-Mars (Ch. 55 v. 76-83)
    ("RA-MA-C01", 1, [_p("MA", 4), _p("JU", 4)], [_p("MA", 4)], []),  # Kendra REQUIRES benefic influence
    ("RA-MA-C02", 1, [_p("RA", 1), _p("MA", 3)], [_p("RA", 1), _p("MA", 2)], []),
    ("RA-MA-C03", 1, [_p("RA", 1), _p("MA", 8), _p("SA", 8)], [_p("RA", 1), _p("MA", 8)], []),
    ("RA-MA-C04", 3, [_p("MA", 1)], [_p("MA", 1)], []),  # Gemini lagna: MA owns 6,11 (NOT 2,7)
]


@pytest.mark.parametrize("cid,lagna,pos,neg,miss", _FIXTURES)
def test_rahu_clause_pos_neg_missing(
    cid: str, lagna: int, pos: list[dict], neg: list[dict], miss: list[dict]
) -> None:
    cl = _by_id(cid)
    # Explicitly rule out every missing influencer in the negative chart.
    # The previous sign gives neither conjunction nor full aspect.
    if cid in {"RA-MD-C04","RA-RA-C02","RA-RA-C03","RA-JU-C03","RA-JU-C05",
               "RA-ME-C03","RA-KE-C02","RA-VE-C03","RA-VE-C05","RA-MA-C01","RA-MA-C03"}:
        assert evaluate_clause(cl, neg, lagna_sign=lagna)["status"] == "UNKNOWN"
        target = "RA" if cid.startswith("RA-MD") else cid.split("-")[1]
        sign = next(p["sign"] for p in neg if p["id"] == target)
        missing = set("SU MO MA ME JU VE SA RA KE".split()) - {p["id"] for p in neg}
        neg = neg + [_p(pid, (sign - 2) % 12 + 1) for pid in sorted(missing)]
    # Override negative case for single-lagna ownership clauses cleanly
    if cid == "RA-RA-C01":
        # Positive: Scorpio (8) in Gemini lagna -> H6 MATCH
        assert evaluate_clause(cl, pos, lagna_sign=3)["status"] == "MATCH"
        # Negative: Scorpio (8) in Aries lagna -> H8 NO_MATCH
        assert evaluate_clause(cl, neg, lagna_sign=1)["status"] == "NO_MATCH"
        assert evaluate_clause(cl, miss, lagna_sign=1)["status"] == "UNKNOWN"
        return
    if cid in ("RA-JU-C06", "RA-SA-C04", "RA-ME-C04", "RA-VE-C06", "RA-SU-C04", "RA-MO-C04"):
        # Positive lagna owns 2/7/12; Aries/Leo etc. negative check
        neg_lagna = {"RA-JU-C06": 1, "RA-SA-C04": 1, "RA-ME-C04": 1, "RA-VE-C06": 5, "RA-SU-C04": 1, "RA-MO-C04": 1}[cid]
        assert evaluate_clause(cl, pos, lagna_sign=lagna)["status"] == "MATCH"
        assert evaluate_clause(cl, neg, lagna_sign=neg_lagna)["status"] == "NO_MATCH"
        assert evaluate_clause(cl, pos, lagna_sign=None)["status"] == "UNKNOWN"
        return
    if cid == "RA-KE-C04":
        # Ketu has NO canonical Shadbala threshold -> strength remains UNKNOWN honestly (Defect 2)
        assert evaluate_clause(cl, pos, lagna_sign=lagna)["status"] == "UNKNOWN"
        assert evaluate_clause(cl, neg, lagna_sign=lagna)["status"] == "UNKNOWN"
        assert evaluate_clause(cl, miss, lagna_sign=lagna)["status"] == "UNKNOWN"
        return
    if cid == "RA-MA-C04":
        # Mars owns 2/7 for Libra (7), NOT for Gemini (3)
        assert evaluate_clause(cl, pos, lagna_sign=7)["status"] == "MATCH"
        assert evaluate_clause(cl, neg, lagna_sign=3)["status"] == "NO_MATCH"
        assert evaluate_clause(cl, pos, lagna_sign=None)["status"] == "UNKNOWN"
        return

    assert evaluate_clause(cl, pos, lagna_sign=lagna)["status"] == "MATCH"
    assert evaluate_clause(cl, neg, lagna_sign=lagna)["status"] == "NO_MATCH"
    assert evaluate_clause(cl, miss, lagna_sign=lagna)["status"] == "UNKNOWN"


def test_ra_ke_unconditional_period_scoping() -> None:
    cl = _by_id("RA-KE-C01")
    assert cl["unconditional"] is True
    assert evaluate_clause(cl, [], lagna_sign=1)["status"] == "MATCH"
    assert "RA-KE-C01" in {c["clause_id"] for c in load_applicable_clauses("RA", "KE")}
    assert "RA-KE-C01" not in {c["clause_id"] for c in load_applicable_clauses("RA", "JU")}
    assert "RA-KE-C01" not in {c["clause_id"] for c in load_applicable_clauses("SU", "KE")}


def test_ra_ju_c02_mixed_evidence_no_invented_suppression() -> None:
    # Defect 5: Ch. 55 v. 8-14 states no explicit cancellation rule; preserve favourable
    # (RA-JU-C02) and adverse (RA-JU-C03) separately so mixed configurations remain visible.
    c_fav = _by_id("RA-JU-C02")
    c_adv = _by_id("RA-JU-C03")
    planets = [_p("JU", 9, combust=True)]
    assert evaluate_clause(c_fav, planets, lagna_sign=1)["status"] == "MATCH"
    assert evaluate_clause(c_fav, planets, lagna_sign=1)["exception_applied"] is False
    assert evaluate_clause(c_adv, planets, lagna_sign=1)["status"] == "MATCH"


def test_ra_ju_end_to_end_event_contribution() -> None:
    planets = [_p("RA", 1), _p("JU", 5, dignity="FRIEND", combust=False, shadbala_rupas=6.6)]
    out = evaluate_period_clauses("RA", "JU", None, planets, lagna_sign=1)
    rows = []
    for cl in out["clauses"]:
        for o in cl["activated_outcomes"]:
            rows.append(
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
            )
    ev = evaluate_20_events({"domains": {}, "active_period": {"md": "RA", "ad": "JU"}}, matrix={"rows": rows})
    assert any(x["clause_id"] == "RA-JU-C04" for x in ev["events"]["property_acquisition"]["clause_event_evidence"])
    assert ev["events"]["debt_repayment"]["clause_event_evidence"] == []
    assert all(e["affects_score"] is False for e in ev["events"].values())


@pytest.mark.parametrize("lagna", range(1, 13))
def test_ketu_house_lords(lagna):
    owners = ("MA","VE","ME","MO","SU","ME","VE","MA","JU","SA","SA","JU")
    for cid, offset in (("RA-KE-C05",7), ("RA-KE-C06",0)):
        clause = _by_id(cid)
        facts = [_p("KE",5), _p(owners[(lagna-1+offset)%12],5)]
        assert evaluate_clause(clause, facts, lagna_sign=lagna)["status"] == "MATCH"
        assert evaluate_clause(clause, facts, lagna_sign=None)["status"] == "UNKNOWN"
        assert cid not in {c["clause_id"] for c in load_applicable_clauses("RA","JU")}


@pytest.mark.parametrize("lord,sign", [("MA",2),("VE",11),("SA",3)])
def test_rahu_sun_receives_lord_aspect(lord,sign):
    facts = [_p("SU",5),_p(lord,sign)]
    assert evaluate_clause(_by_id("RA-SU-C05"),facts,lagna_sign=1)["status"]=="MATCH"
