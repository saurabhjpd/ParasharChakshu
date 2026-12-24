"""V11.2 Acceptance Tests: per-planet Baladi wiring, event decision table, real mutations."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

from parashar.decision_intelligence.event_models import evaluate_20_events
from parashar.knowledge.classical_v9_v11 import evaluate_v9_v11_natal
from scripts.verify_v11_2_acceptance import audit_v11_2

_GRAHAS_7 = ("SU", "MO", "MA", "ME", "JU", "VE", "SA")


def test_every_graha_gets_exactly_one_baladi_state() -> None:
    planets = [
        {"id": g, "sign": ((i * 2) % 12) + 1, "longitude": float(((i * 2) % 12) * 30 + (i * 4 + 1))}
        for i, g in enumerate(_GRAHAS_7)
    ]
    res = evaluate_v9_v11_natal(planets, lagna_sign=1, groups=("strength",))
    for g in _GRAHAS_7:
        hits = [
            c["clause_id"]
            for c in res["clauses"]
            if c["clause_id"].startswith(f"V11B-AVASTHA-BALADI-{g}-") and c["status"] == "MATCH"
        ]
        assert len(hits) == 1, f"{g} expected exactly 1 Baladi state, got {hits}"


def test_missing_longitude_returns_unknown_for_all_5_baladi_states() -> None:
    res = evaluate_v9_v11_natal([{"id": "JU", "sign": 1}], lagna_sign=1, groups=("strength",))
    ju_baladi = [c["status"] for c in res["clauses"] if c["clause_id"].startswith("V11B-AVASTHA-BALADI-JU-")]
    assert len(ju_baladi) == 5
    assert all(s == "UNKNOWN" for s in ju_baladi)


def test_event_decision_table_sun_md_financial_gain_and_mixed() -> None:
    sup_rows = [
        {
            "rule_id": "V9-HL-02-01-O1",
            "outcome_id": "V9-HL-02-01-O1",
            "clause_id": "V9-HL-02-01",
            "parent_passage": "P1",
            "group": "bphs_classical_v9_v11",
            "source_type": "BPHS",
            "status": "MATCH",
            "direction": "SUPPORT",
            "domains": ["finance"],
            "event_keys": ["financial_gain"],
        },
        {
            "rule_id": "V10A-DHANA-C01-O1",
            "outcome_id": "V10A-DHANA-C01-O1",
            "clause_id": "V10A-DHANA-C01",
            "parent_passage": "P2",
            "group": "bphs_classical_v9_v11",
            "source_type": "BPHS",
            "status": "MATCH",
            "direction": "SUPPORT",
            "domains": ["finance"],
            "event_keys": ["financial_gain"],
        },
    ]
    ev = evaluate_20_events({"domains": {}, "active_period": {}}, matrix={"rows": sup_rows})["events"]["financial_gain"]
    assert ev["state"] == "NATAL_POTENTIAL"
    assert ev["natal_state"] == "SUPPORTED"
    assert ev["activation_state"] == "TIMING_UNCONFIRMED"
    assert ev["final_event_state"] == "NATAL_POTENTIAL_TIMING_UNCONFIRMED"
    assert "2 classical natal supporting record(s)" in ev["decision_reason"]
    assert ev["affects_score"] is False

    # Mixed natal evidence
    cau_row = {**sup_rows[0], "rule_id": "C1", "outcome_id": "C1", "clause_id": "C1", "direction": "CAUTION"}
    ev_mix = evaluate_20_events({"domains": {}, "active_period": {}}, matrix={"rows": [sup_rows[0], cau_row]})["events"]["financial_gain"]
    assert ev_mix["state"] == "MIXED_NATAL_POTENTIAL"
    assert ev_mix["conflict_state"] == "CONFLICTING"


def test_real_mutations_detected_by_v11_2_acceptance_guard(tmp_path: Path) -> None:
    src = Path("src/parashar/knowledge/classical")
    dst = tmp_path / "classical"
    shutil.copytree(src, dst)

    # Clean copy passes
    rep_ok, code_ok = audit_v11_2(dst)
    assert code_ok == 0 and rep_ok["status"] == "READY_FOR_INDEPENDENT_REVIEW"

    # Mutation 1: Remove Baladi predicate consumption -> MUST fail nonzero!
    av_p = dst / "strength" / "avasthas.json"
    av = json.loads(av_p.read_text(encoding="utf-8"))
    for c in av["clauses"]:
        if c["clause_id"].startswith("V11B-AVASTHA-BALADI-"):
            c["conditions"] = None
    av_p.write_text(json.dumps(av, indent=2, ensure_ascii=False), encoding="utf-8")
    rep_m1, code_m1 = audit_v11_2(dst)
    assert code_m1 == 1 and any("baladi" in f for f in rep_m1["failures"])

    # Mutation 2: Restore and inject unauthorized scoring_eligibility=True -> MUST fail nonzero!
    shutil.rmtree(dst)
    shutil.copytree(src, dst)
    bp = dst / "bhavas" / "bhava_01.json"
    bd = json.loads(bp.read_text(encoding="utf-8"))
    bd["clauses"][0]["scoring_eligibility"] = True
    bp.write_text(json.dumps(bd, indent=2, ensure_ascii=False), encoding="utf-8")
    rep_m2, code_m2 = audit_v11_2(dst)
    assert code_m2 == 1 and rep_m2["unapproved_scoring_eligible"] >= 1
