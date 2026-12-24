"""V12 Acceptance Tests: Shodashvarga 16-chart registry, 56 W1 records, zero-silent-default
concordance truth table, EXCHANGE/FUNCTIONAL_NATURE runtime fixes, and pipeline wiring."""

from __future__ import annotations

import json
import shutil
from pathlib import Path
from types import SimpleNamespace
from typing import Any

from parashar.astrocore.varga_concordance import VARGA_CONCORDANCE_MAP, evaluate_varga_concordance
from parashar.astrocore.vargas import varga_sign
from parashar.decision_intelligence.domain_judgement import evaluate_15_domains
from parashar.decision_intelligence.event_models import evaluate_20_events
from parashar.knowledge.dasha_clause_evaluator import evaluate_clause
from scripts.verify_v12_acceptance import audit_v12

_W1_PATH = Path("src/parashar/knowledge/bphs_waves/w1_vargas_ch06_08.json")
_V12_DIR = Path("src/parashar/knowledge/classical/vargas")
_ALL_16 = ("D1", "D2", "D3", "D4", "D7", "D9", "D10", "D12", "D16", "D20", "D24", "D27", "D30", "D40", "D45", "D60")


def test_v12_covers_all_56_w1_records_and_16_divisions() -> None:
    w1_ids = {str(r["id"]) for r in json.loads(_W1_PATH.read_text(encoding="utf-8"))["rules"]}
    assert len(w1_ids) == 56
    found_w1: set[str] = set()
    found_divs: set[str] = set()
    for p in sorted(_V12_DIR.glob("*.json")):
        for cl in json.loads(p.read_text(encoding="utf-8"))["clauses"]:
            assert cl["expert_review_status"] == "NOT_REVIEWED"
            assert cl["scoring_eligibility"] is False
            assert cl["status"] == "YELLOW"
            lid = str(cl.get("legacy_w1_id") or "")
            if lid.startswith("BPHS-W1-"):
                found_w1.add(lid)
            if cl.get("varga_code") in _ALL_16:
                found_divs.add(cl["varga_code"])
    assert found_w1 == w1_ids
    assert found_divs == set(_ALL_16)


def test_varga_concordance_zero_silent_defaults_truth_table() -> None:
    # 1. Missing fact -> UNAVAILABLE
    res_missing = evaluate_varga_concordance({}, stability={"d9": 1.0})
    assert res_missing["D9"]["status"] == "UNAVAILABLE"

    # 2. Absent stability (even for D9 & D10!) -> STABILITY_UNAVAILABLE (NO default 1.0 or 0.0!)
    res_no_stab = evaluate_varga_concordance(
        {"varga.d9.h7_lord_strong": True, "varga.d10.h10_lord_strong": True, "bhava.7.bala_tier": "STRONG", "bhava.10.bala_tier": "STRONG"},
        stability={},
    )
    assert res_no_stab["D9"]["status"] == "STABILITY_UNAVAILABLE"
    assert res_no_stab["D10"]["status"] == "STABILITY_UNAVAILABLE"
    assert res_no_stab["D9"]["stability_known"] is False

    # 3. Low stability -> UNSTABLE
    res_unstable = evaluate_varga_concordance(
        {"varga.d9.h7_lord_strong": True, "bhava.7.bala_tier": "STRONG"},
        stability={"d9": 0.50},
    )
    assert res_unstable["D9"]["status"] == "UNSTABLE"

    # 4. Missing D1 promise tier -> D1_UNAVAILABLE (NO default "MODERATE"!)
    res_no_d1 = evaluate_varga_concordance({"varga.d9.h7_lord_strong": True}, stability={"d9": 0.95})
    assert res_no_d1["D9"]["status"] == "D1_UNAVAILABLE"

    # 5. Full 2x2 matrix: CONFIRMS, QUALIFIES, CONTRADICTS, CONFIRMS_CAUTION
    assert evaluate_varga_concordance({"varga.d9.h7_lord_strong": True, "bhava.7.bala_tier": "STRONG"}, stability={"d9": 0.95})["D9"]["status"] == "CONFIRMS"
    assert evaluate_varga_concordance({"varga.d9.h7_lord_strong": False, "bhava.7.bala_tier": "STRONG"}, stability={"d9": 0.95})["D9"]["status"] == "QUALIFIES"
    assert evaluate_varga_concordance({"varga.d9.h7_lord_strong": True, "bhava.7.bala_tier": "WEAK"}, stability={"d9": 0.95})["D9"]["status"] == "CONTRADICTS"
    assert evaluate_varga_concordance({"varga.d9.h7_lord_strong": False, "bhava.7.bala_tier": "WEAK"}, stability={"d9": 0.95})["D9"]["status"] == "CONFIRMS_CAUTION"

    # 6. All 16 Shodashvarga divisions supported
    all16 = evaluate_varga_concordance({}, stability={}, include_all_16=True)
    assert set(all16.keys()) == set(VARGA_CONCORDANCE_MAP.keys()) == set(_ALL_16)


def test_d1_constant_while_d9_d10_d60_change() -> None:
    # Same D1 sign (Aries = 1), different longitudes inside 0..30 deg
    lon_a, lon_b = 1.0, 28.0
    assert varga_sign(lon_a, 1) == varga_sign(lon_b, 1) == 1
    assert varga_sign(lon_a, 9) != varga_sign(lon_b, 9)
    assert varga_sign(lon_a, 10) != varga_sign(lon_b, 10)
    assert varga_sign(lon_a, 60) != varga_sign(lon_b, 60)


def test_exchange_and_functional_nature_runtime_resolution() -> None:
    # Aries Lagna: 1st lord MA in Leo (5, SU sign) & 5th lord SU in Aries (1, MA sign) -> EXCHANGE=True
    planets = [
        {"id": "MA", "sign": 5, "house_whole": 5, "longitude": 130.0},
        {"id": "SU", "sign": 1, "house_whole": 1, "longitude": 10.0},
        {"id": "JU", "sign": 9, "house_whole": 9, "longitude": 250.0},
    ]
    ex_clause = {
        "clause_id": "TEST-EX",
        "parent_passage": "P",
        "chapter": 41,
        "verse_start": 1,
        "verse_end": 1,
        "scope": "NATAL",
        "conditions": {"planet": "LORD_01", "reference": "LORD_05", "attribute": "EXCHANGE", "operator": "EQ", "value": True},
        "outcomes": [],
    }
    assert evaluate_clause(ex_clause, planets, lagna_sign=1)["status"] == "MATCH"

    fn_clause = {
        "clause_id": "TEST-FN",
        "parent_passage": "P",
        "chapter": 34,
        "verse_start": 1,
        "verse_end": 1,
        "scope": "NATAL",
        "conditions": {"planet": "JU", "attribute": "FUNCTIONAL_NATURE", "operator": "EQ", "value": "BENEFIC"},
        "outcomes": [],
    }
    # Scorpio Lagna (8): Jupiter rules 2 (wealth) and 5 (trikona) -> pure functional BENEFIC
    assert evaluate_clause(fn_clause, planets, lagna_sign=8)["status"] == "MATCH"


def test_varga_confirmation_wired_into_domains_and_events() -> None:
    planets = [
        {"id": g, "sign": ((i * 2) % 12) + 1, "house_whole": ((i * 2) % 12) + 1, "longitude": float(((i * 2) % 12) * 30 + 10), "dignity": "FRIEND"}
        for i, g in enumerate(("SU", "MO", "MA", "ME", "JU", "VE", "SA", "RA", "KE"))
    ]
    k = SimpleNamespace(lagna={"sign": 5}, planets=planets)
    pred: dict[str, Any] = {
        "dasha_convergence": {"vimshottari": ["SU", "MA", "SU"]},
        "normalized_facts": {"bhava.7.bala_tier": "STRONG", "varga.d9.h7_lord_strong": True, "bhava.10.bala_tier": "WEAK", "varga.d10.h10_lord_strong": True},
        "varga_stability": {"d9": 0.96, "d10": 0.92},
    }
    mat = {"active_period": {"md": "SU", "ad": "MA", "pd": "SU"}, "rows": []}
    doms = evaluate_15_domains(k, pred, matrix=mat)
    assert doms["domains"]["marriage"]["varga_confirmation"]["status"] == "CONFIRMS"
    assert doms["domains"]["career"]["varga_confirmation"]["status"] == "CONTRADICTS"

    evs = evaluate_20_events(doms, matrix=mat)["events"]
    assert evs["marriage_opportunity"]["varga_confirmation"]["status"] == "CONFIRMS"
    assert evs["promotion"]["varga_confirmation"]["status"] == "CONTRADICTS"
    assert evs["promotion"]["affects_score"] is False


def test_v12_acceptance_guard_and_mutations(tmp_path: Path) -> None:
    rep, code = audit_v12()
    assert code == 0 and rep["status"] == "READY_FOR_INDEPENDENT_REVIEW"

    # Mutate copy: authorize scoring on a V12 clause -> guard MUST fail!
    dst = tmp_path / "vargas"
    shutil.copytree(_V12_DIR, dst)
    p = dst / "shodashvarga_d1_d60.json"
    d = json.loads(p.read_text(encoding="utf-8"))
    d["clauses"][0]["scoring_eligibility"] = True
    p.write_text(json.dumps(d, indent=2, ensure_ascii=False), encoding="utf-8")
    rep_m, code_m = audit_v12(vargas_dir=dst)
    assert code_m == 1 and any("unapproved_scoring" in f for f in rep_m["failures"])


def test_corpus_rebuild(tmp_path, monkeypatch):
    from scripts import build_v12_vargas as builder

    monkeypatch.setattr(builder, "OUT", tmp_path)
    assert builder.main() == 0
    assert {p.name: p.read_bytes() for p in tmp_path.glob("*.json")} == {
        p.name: p.read_bytes() for p in _V12_DIR.glob("*.json")
    }


def test_fixture_coverage():
    import csv

    from scripts import generate_v11_2_deliverables as audit

    rows, counts = audit._run_clause_level_ablation(audit._load_all_clauses())
    assert counts == {"GENUINE_POSITIVE_ABLATION": 487, "NO_POSITIVE_FIXTURE_FOUND": 0}
    assert len({row[0] for row in rows[1:]}) == 487
    with Path("docs/v12/fixture_audit.csv").open(encoding="utf-8") as f:
        assert list(csv.reader(f)) == rows


def test_dynamic_targets_and_missing_data():
    from parashar.knowledge.dasha_clause_evaluator import evaluate_condition

    sun = {"id": "SU", "sign": 1, "longitude": 2}
    moon = {"id": "MO", "sign": 1, "longitude": 1}
    for attr, value in [("NAVAMSHA_SIGN", "MO"), ("CONJUNCTION", "LORD_04"),
                        ("CONJUNCTION", ["LORD_04"]), ("CONJUNCTION", "MO")]:
        leaf = {"planet": "SU", "attribute": attr, "value": value,
                "operator": "IN" if isinstance(value, list) else "EQ"}
        assert evaluate_condition(leaf, [sun, moon], lagna_sign=1)["result"] == "MATCH"
        moved = {**moon, "sign": 2, "longitude": 32}
        assert evaluate_condition(leaf, [sun, moved], lagna_sign=1)["result"] == "NO_MATCH"
        assert evaluate_condition(leaf, [sun], lagna_sign=1)["result"] == "UNKNOWN"


def test_weak_d1_and_invalid_stability():
    facts = {"bhava.1.bala_tier": "WEAK"}
    assert evaluate_varga_concordance(facts, {"d1": 1}, include_all_16=True)["D1"]["varga_support"] is False
    for value in [float("nan"), -1, 1.1, "unknown"]:
        result = evaluate_varga_concordance(facts, {"d1": value}, include_all_16=True)
        assert result["D1"]["status"] == "STABILITY_UNAVAILABLE"
