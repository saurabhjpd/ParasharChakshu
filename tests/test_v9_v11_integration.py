"""V9-V11 Integration, 1,728-Scenario House-Lord Matrix, and Guard Negative Tests."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

from parashar.contracts.panchang import SIGN_LORD
from parashar.knowledge.classical_v9_v11 import evaluate_v9_v11_natal, load_v9_v11_clauses
from parashar.knowledge.dasha_clause_evaluator import evaluate_clause
from scripts.verify_v9_v11_completion import audit


def test_v9_v11_loaded_counts_and_safety() -> None:
    cls = load_v9_v11_clauses()
    assert len(cls) >= 550
    assert all(c["expert_review_status"] == "NOT_REVIEWED" for c in cls)
    assert all(c["scoring_eligibility"] is False for c in cls)


def test_dynamic_house_lord_resolution_differs_by_lagna() -> None:
    hl_10_h9 = next(
        c
        for c in load_v9_v11_clauses()
        if c["group_dir"] == "house_lords"
        and (c.get("conditions") or {}).get("planet") == "LORD_10"
        and (c.get("conditions") or {}).get("value") == 9
    )
    # Aries Lagna: 10th lord = SA; placed in house 9 (Sagittarius = sign 9) -> MATCH
    assert evaluate_clause(hl_10_h9, [{"id": "SA", "sign": 9}], lagna_sign=1)["status"] == "MATCH"
    # Leo Lagna: 10th lord = VE; SA in house 9 is NOT Leo's 10th lord -> UNKNOWN (VE missing)
    assert evaluate_clause(hl_10_h9, [{"id": "SA", "sign": 9}], lagna_sign=5)["status"] == "UNKNOWN"
    # Leo Lagna with VE in house 9 (Aries = sign 1) -> MATCH
    assert evaluate_clause(hl_10_h9, [{"id": "VE", "sign": 1}], lagna_sign=5)["status"] == "MATCH"


def test_all_1728_ascendant_lord_placement_scenarios() -> None:
    hl_clauses = [c for c in load_v9_v11_clauses() if c["group_dir"] == "house_lords"]
    assert len(hl_clauses) == 144
    evaluated = 0
    for lagna in range(1, 13):
        # Build a deterministic chart placing every graha in a known sign
        planets = [{"id": g, "sign": ((lagna + i) % 12) + 1} for i, g in enumerate(("SU", "MO", "MA", "ME", "JU", "VE", "SA"))]
        for cl in hl_clauses:
            res = evaluate_clause(cl, planets, lagna_sign=lagna)
            lord_num = int(cl["conditions"]["planet"][5:])
            expected_house = cl["conditions"]["value"]
            lord_sign = ((lagna - 1) + (lord_num - 1)) % 12 + 1
            lord_id = SIGN_LORD[lord_sign - 1]
            actual_sign = next(p["sign"] for p in planets if p["id"] == lord_id)
            actual_house = ((actual_sign - lagna) % 12) + 1
            assert res["status"] == ("MATCH" if actual_house == expected_house else "NO_MATCH")
            evaluated += 1
    assert evaluated == 1728


def test_evaluate_v9_v11_natal_smoke() -> None:
    planets = [
        {"id": g, "sign": ((i * 2) % 12) + 1, "longitude": float((i * 40) % 360), "shadbala_rupas": 6.6}
        for i, g in enumerate(("SU", "MO", "MA", "ME", "JU", "VE", "SA", "RA", "KE"))
    ]
    out = evaluate_v9_v11_natal(planets, lagna_sign=1)
    assert out["evaluated_count"] > 400
    assert out["matched_count"] > 0
    assert out["scoring_eligibility"] is False


def test_completion_guard_fails_on_corrupted_scoring_eligibility(tmp_path: Path) -> None:
    src = Path("src/parashar/knowledge/classical")
    dst = tmp_path / "classical"
    shutil.copytree(src, dst)
    # Clean copy passes
    rep_ok, code_ok = audit(dst)
    assert code_ok == 0 and rep_ok["status"] == "READY_FOR_INDEPENDENT_REVIEW"

    # Inject unauthorized scoring_eligibility=True -> MUST fail nonzero!
    target = dst / "bhavas" / "bhava_01.json"
    data = json.loads(target.read_text(encoding="utf-8"))
    data["clauses"][0]["scoring_eligibility"] = True
    target.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    rep_bad, code_bad = audit(dst)
    assert code_bad == 1 and rep_bad["unapproved_scoring_eligible"] >= 1
