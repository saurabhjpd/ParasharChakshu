"""V11.1 Hardening Tests: zero INVALID, Baladi boundaries, event wiring, guard negative tests."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

from parashar.decision_intelligence.event_models import TWENTY_EVENTS, evaluate_20_events
from parashar.knowledge.classical_v9_v11 import evaluate_v9_v11_natal, load_v9_v11_clauses
from parashar.knowledge.dasha_clause_evaluator import _baladi_avastha, evaluate_condition
from scripts.verify_v9_v11_completion import audit

CANON_EVENTS = {e[0] for e in TWENTY_EVENTS}


def test_zero_invalid_v9_v11_evaluations_on_full_chart() -> None:
    planets = [
        {
            "id": g,
            "sign": ((i * 2) % 12) + 1,
            "longitude": float((i * 40) % 360),
            "shadbala_rupas": 6.6,
            "dignity": "FRIEND",
            "combust": False,
        }
        for i, g in enumerate(("SU", "MO", "MA", "ME", "JU", "VE", "SA", "RA", "KE"))
    ]
    ev = evaluate_v9_v11_natal(planets, lagna_sign=1)
    invalid = [c["clause_id"] for c in ev["clauses"] if c["status"] == "INVALID"]
    assert invalid == [], f"Unexpected INVALID clauses: {invalid}"


@pytest.mark.parametrize(
    ("lon", "expected"),
    [
        (0.0, "BALA"),
        (5.999999, "BALA"),
        (6.0, "KUMARA"),
        (11.999999, "KUMARA"),
        (12.0, "YUVA"),
        (17.999999, "YUVA"),
        (18.0, "VRIDDHA"),
        (23.999999, "VRIDDHA"),
        (24.0, "MRITA"),
        (29.999999, "MRITA"),
        (30.0, "MRITA"),  # 0 deg Taurus (even sign) reverses sequence
        (359.999999, "BALA"),  # 29.999999 deg Pisces (even sign)
        (360.0, "BALA"),  # wraps to 0 deg Aries
    ],
)
def test_baladi_avastha_exact_boundaries(lon: float, expected: str) -> None:
    assert _baladi_avastha(lon) == expected
    tr = evaluate_condition(
        {"planet": "JU", "attribute": "BALADI_AVASTHA", "operator": "EQ", "value": expected},
        [{"id": "JU", "sign": int((lon % 360.0) // 30.0) + 1, "longitude": lon}],
    )
    assert tr["result"] == "MATCH"


def test_zero_unconditional_strength_and_zero_invalid_event_keys() -> None:
    for cl in load_v9_v11_clauses():
        if cl["group_dir"] == "strength":
            assert cl.get("unconditional") is not True, cl["clause_id"]
        for o in cl.get("outcomes", []):
            for ek in o.get("event_keys") or ():
                assert ek in CANON_EVENTS, f"Invalid event_key {ek} in {o['outcome_id']}"


def test_v9_v11_event_models_integration_and_ablation() -> None:
    row = {
        "rule_id": "V9-HL-02-02-O1",
        "outcome_id": "V9-HL-02-02-O1",
        "clause_id": "V9-HL-02-02",
        "parent_passage": "BPHS-024-LORD-02",
        "group": "bphs_classical_v9_v11",
        "source_type": "BPHS_CH24_V14",
        "status": "MATCH",
        "direction": "SUPPORT",
        "domains": ["finance"],
        "event_keys": ["financial_gain"],
    }
    before = evaluate_20_events({"domains": {}, "active_period": {}}, matrix={"rows": [row]})
    after = evaluate_20_events({"domains": {}, "active_period": {}}, matrix={"rows": []})
    assert len(before["events"]["financial_gain"]["clause_event_evidence"]) == 1
    assert after["events"]["financial_gain"]["clause_event_evidence"] == []
    # Unrelated event untouched
    assert before["events"]["debt_repayment"]["clause_event_evidence"] == []
    assert all(e["affects_score"] is False for e in before["events"].values())


def test_guard_negative_unconditional_avastha_and_bad_event_key(tmp_path: Path) -> None:
    src = Path("src/parashar/knowledge/classical")
    dst = tmp_path / "classical"
    shutil.copytree(src, dst)

    # 1. Clean copy passes
    rep_ok, code_ok = audit(dst)
    assert code_ok == 0 and rep_ok["status"] == "READY_FOR_INDEPENDENT_REVIEW"

    # 2. Inject unconditional Baladi Avastha -> MUST fail nonzero!
    avastha_p = dst / "strength" / "avasthas.json"
    av = json.loads(avastha_p.read_text(encoding="utf-8"))
    av["clauses"][0]["unconditional"] = True
    avastha_p.write_text(json.dumps(av, indent=2, ensure_ascii=False), encoding="utf-8")
    rep_av, code_av = audit(dst)
    assert code_av == 1 and rep_av["unconditional_strength_clauses"] >= 1

    # 3. Inject invalid event_key -> MUST fail nonzero!
    bhava_p = dst / "bhavas" / "bhava_01.json"
    bh = json.loads(bhava_p.read_text(encoding="utf-8"))
    bh["clauses"][0]["outcomes"][0]["event_keys"] = ["not_a_real_event"]
    bhava_p.write_text(json.dumps(bh, indent=2, ensure_ascii=False), encoding="utf-8")
    rep_ek, code_ek = audit(dst)
    assert code_ek == 1 and rep_ek["invalid_event_keys"] >= 1


def test_all_21_v11_1_workbooks_and_9_reports_present() -> None:
    out = Path("docs/v9_v11_1")
    assert len(list(out.glob("*.xlsx"))) == 21
    for fname in (
        "WORK_QUEUE.json",
        "BLOCKERS.json",
        "PROGRESS.md",
        "SOURCE_VERIFICATION.md",
        "DEFECT_CORRECTION_REPORT.md",
        "INDEPENDENT_VALIDATION.md",
        "UI_PDF_VERIFICATION.md",
        "PREDICTIVE_ACCURACY_REPORT.md",
        "CEO_ACCEPTANCE_REPORT.md",
    ):
        fp = out / fname
        assert fp.exists() and fp.stat().st_size > 40
