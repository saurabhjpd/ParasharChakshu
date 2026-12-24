"""V8 Regression Tests: Zero mixed production clauses, Rahu MD split, staging quarantine."""

from __future__ import annotations

from parashar.decision_intelligence.event_models import evaluate_20_events
from parashar.knowledge.dasha_clause_evaluator import (
    evaluate_clause,
    load_applicable_clauses,
    load_dasha_clauses,
)


def _by_id(cid: str) -> dict:
    return next(c for c in load_dasha_clauses()["clauses"] if c["clause_id"] == cid)


def test_zero_mixed_direction_production_clauses() -> None:
    data = load_dasha_clauses()
    prod = [c for c in data["clauses"] if c.get("production_enabled") is True]
    assert len(prod) == 262
    for cl in prod:
        dirs = {o["direction"] for o in cl.get("outcomes", [])}
        assert not ({"SUPPORT", "CAUTION"}.issubset(dirs)), (
            f"Mixed-direction production clause found: {cl['clause_id']} ({dirs})"
        )


def test_bphs_047_rahu_split_fav_vs_adv() -> None:
    fav = _by_id("BPHS-047-034-039-C01")
    adv = _by_id("BPHS-047-040-043-C01")
    assert all(o["direction"] == "SUPPORT" for o in fav["outcomes"])
    assert all(o["direction"] == "CAUTION" for o in adv["outcomes"])

    # Favourable Rahu in H10 -> ONLY FAV matches!
    r_fav_ok = evaluate_clause(fav, [{"id": "RA", "sign": 6, "house_whole": 10}], lagna_sign=9)
    r_adv_ok = evaluate_clause(adv, [{"id": "RA", "sign": 6, "house_whole": 10}], lagna_sign=9)
    assert r_fav_ok["status"] == "MATCH" and r_adv_ok["status"] == "NO_MATCH"

    # Adverse Rahu in H8 -> ONLY ADV matches!
    r_fav_bad = evaluate_clause(fav, [{"id": "RA", "sign": 1, "house_whole": 8}], lagna_sign=6)
    r_adv_bad = evaluate_clause(adv, [{"id": "RA", "sign": 1, "house_whole": 8}], lagna_sign=6)
    assert r_fav_bad["status"] == "NO_MATCH" and r_adv_bad["status"] == "MATCH"


def test_staging_quarantine_and_event_evidence_integration() -> None:
    # STAGING_UNREVIEWED clauses must NEVER appear in default load_applicable_clauses()
    active = load_applicable_clauses("RA", "JU", "VE")
    assert all(c.get("production_enabled") is True for c in active)
    assert all(c.get("clause_type") != "STAGING_UNREVIEWED" for c in active)

    # Event integration surfaces matched V8 clauses under clause_event_evidence
    # ONLY when explicit source-supported event_keys are present (Section 10).
    fake_matrix = {
        "rows": [
            {
                "rule_id": "BPHS-055-008-012-C01-OUT-01",
                "outcome_id": "BPHS-055-008-012-C01-OUT-01",
                "clause_id": "BPHS-055-008-012-C01",
                "parent_passage": "BPHS-055-RA-JU",
                "group": "bphs_clause_v7",
                "status": "MATCH",
                "source_type": "BPHS_CH55_V8",
                "direction": "SUPPORT",
                "domains": ["career"],
                "event_keys": ["professional_recognition"],
            }
        ]
    }
    ev = evaluate_20_events(
        {"domains": {}, "active_period": {"md": "RA", "ad": "JU", "pd": "VE"}}, matrix=fake_matrix
    )
    rec = ev["events"]["professional_recognition"]
    assert rec["clause_event_evidence"]
    assert rec["clause_event_evidence"][0]["clause_id"] == "BPHS-055-008-012-C01"
    assert rec["evidence_scope"] == "ACTIVE_DASHA"
    assert rec["active_clause_evidence"] == rec["clause_event_evidence"]
    assert rec["natal_clause_evidence"] == []
    assert rec["affects_score"] is False
    assert ev["events"]["employment"]["clause_event_evidence"] == []
