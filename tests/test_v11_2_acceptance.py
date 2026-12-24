"""V11.2 Acceptance Tests: Baladi capacity ablation, Dasha activation classification,
targeted cancellation, and 20 independent mutation tests."""

from __future__ import annotations

import json
import shutil
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

from parashar.decision_intelligence.domain_judgement import (
    _extract_baladi_capacity,
    evaluate_15_domains,
)
from parashar.decision_intelligence.event_models import evaluate_20_events
from parashar.knowledge.classical_v9_v11 import evaluate_v9_v11_natal
from scripts.verify_v11_2_acceptance import audit_v11_2

_GRAHAS_7 = ("SU", "MO", "MA", "ME", "JU", "VE", "SA")


def _mock_kundali(planets: list[dict[str, Any]], lagna_sign: int = 5) -> Any:
    return SimpleNamespace(lagna={"sign": lagna_sign}, planets=planets)


def _base_planets(dignity_override: dict[str, tuple[str, bool]] | None = None) -> list[dict[str, Any]]:
    ov = dignity_override or {}
    out: list[dict[str, Any]] = []
    for i, g in enumerate((*_GRAHAS_7, "RA", "KE")):
        dig, nb = ov.get(g, ("FRIEND", False))
        out.append(
            {
                "id": g,
                "sign": ((i * 2) % 12) + 1,
                "house_whole": ((i * 2) % 12) + 1,
                "longitude": float(((i * 2) % 12) * 30 + (i * 4 + 2)),
                "dignity": dig,
                "neecha_bhanga": nb,
                "combust": False,
                "retrograde": False,
                "shadbala_rupas": 6.6,
            }
        )
    return out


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


def test_baladi_capacity_ablation_changes_domain_and_event_judgements() -> None:
    """Removing Baladi rows MUST measurably change domain readings, confidence, and event states."""
    planets = _base_planets()
    k = _mock_kundali(planets, lagna_sign=5)
    pred: dict[str, Any] = {"dasha_convergence": {"vimshottari": ["SU", "MA", "SU"]}, "normalized_facts": {}}

    baladi_rows = [
        {
            "rule_id": f"V11B-AVASTHA-BALADI-{g}-MRITA-O1",
            "clause_id": f"V11B-AVASTHA-BALADI-{g}-MRITA",
            "group": "bphs_classical_v9_v11",
            "status": "MATCH",
            "direction": "NEUTRAL",
            "domains": [],
            "conditions": ["BALADI_AVASTHA == MRITA"],
        }
        for g in _GRAHAS_7
    ]
    sup_row = {
        "rule_id": "SU-MD-C01-O1",
        "outcome_id": "SU-MD-C01-O1",
        "clause_id": "SU-MD-C01",
        "parent_passage": "BPHS-047-SU",
        "group": "bphs_clause_v7",
        "source_type": "BPHS_CH47_V7",
        "status": "MATCH",
        "direction": "SUPPORT",
        "domains": ["finance"],
        "event_keys": ["financial_gain"],
        "applicable_period": {"md": "SU", "ad": None, "pd": None},
    }

    mat_full = {"active_period": {"md": "SU", "ad": "MA", "pd": "SU"}, "rows": [sup_row, *baladi_rows]}
    mat_ablated = {"active_period": {"md": "SU", "ad": "MA", "pd": "SU"}, "rows": [sup_row]}

    dom_full = evaluate_15_domains(k, pred, matrix=mat_full)
    dom_abl = evaluate_15_domains(k, pred, matrix=mat_ablated)

    assert len(dom_full["planetary_capacity"]) == 7
    assert len(dom_abl["planetary_capacity"]) == 0
    assert dom_full["domains"]["finance"]["domain_capacity"]["capacity_tier"] == "DORMANT"
    assert dom_abl["domains"]["finance"]["domain_capacity"]["capacity_tier"] == "UNAVAILABLE"
    assert dom_full["domains"]["finance"]["effective_confidence"] == "SUPPORTIVE_EVIDENCE_LOW_CAPACITY"
    assert dom_abl["domains"]["finance"]["effective_confidence"] == "SUPPORTIVE_EVIDENCE"
    assert dom_full["domains"]["finance"]["reading"]["en"] != dom_abl["domains"]["finance"]["reading"]["en"]
    assert dom_full["domains"]["finance"]["reading"]["hi"] != dom_abl["domains"]["finance"]["reading"]["hi"]

    ev_full = evaluate_20_events(dom_full, matrix=mat_full)["events"]["financial_gain"]
    ev_abl = evaluate_20_events(dom_abl, matrix=mat_ablated)["events"]["financial_gain"]
    assert ev_full["effective_capacity_tier"] == "DORMANT"
    assert ev_abl["effective_capacity_tier"] == "UNAVAILABLE"
    assert ev_full["final_event_state"] == "SUPPORTED_ACTIVE_PERIOD_LOW_CAPACITY"
    assert ev_abl["final_event_state"] == "SUPPORTED_ACTIVE_PERIOD"


def test_baladi_extract_ignores_unknown_and_duplicates() -> None:
    rows = [
        {"clause_id": "V11B-AVASTHA-BALADI-JU-YUVA"},
        {"clause_id": "V11B-AVASTHA-BALADI-JU-MRITA"},
        {"clause_id": "V11B-AVASTHA-BALADI-SA-INVALID"},
        {"clause_id": "OTHER-CLAUSE"},
    ]
    cap = _extract_baladi_capacity(rows)
    assert set(cap.keys()) == {"JU"}
    assert cap["JU"]["state"] == "YUVA"
    assert cap["JU"]["capacity_factor"] == 1.0


def test_event_decision_table_separates_active_dasha_from_natal_evidence() -> None:
    """Exact Codex regression scenario: Sun MD financial_gain (2 active Dasha + 2 natal)."""
    rows = [
        {
            "rule_id": "SU-MA-C01-O1",
            "outcome_id": "SU-MA-C01-O1",
            "clause_id": "SU-MA-C01",
            "parent_passage": "BPHS-052-SU-MA",
            "group": "bphs_clause_v7",
            "source_type": "BPHS_CH52_V20",
            "status": "MATCH",
            "direction": "SUPPORT",
            "domains": ["finance"],
            "event_keys": ["financial_gain"],
            "applicable_period": {"md": "SU", "ad": "MA", "pd": None},
        },
        {
            "rule_id": "SU-MD-C01-O1",
            "outcome_id": "SU-MD-C01-O1",
            "clause_id": "SU-MD-C01",
            "parent_passage": "BPHS-047-SU",
            "group": "bphs_clause_v7",
            "source_type": "BPHS_CH47_V7",
            "status": "MATCH",
            "direction": "SUPPORT",
            "domains": ["finance"],
            "event_keys": ["financial_gain"],
            "applicable_period": {"md": "SU", "ad": None, "pd": None},
        },
        {
            "rule_id": "V9-BHAVA-01-C07-O1",
            "outcome_id": "V9-BHAVA-01-C07-O1",
            "clause_id": "V9-BHAVA-01-C07",
            "parent_passage": "BPHS-012",
            "group": "bphs_classical_v9_v11",
            "source_type": "BPHS_CH12_V7",
            "status": "MATCH",
            "direction": "SUPPORT",
            "domains": ["finance"],
            "event_keys": ["financial_gain"],
            "applicable_period": {"md": None, "ad": None, "pd": None},
        },
        {
            "rule_id": "V9-BHAVA-02-C01-O1",
            "outcome_id": "V9-BHAVA-02-C01-O1",
            "clause_id": "V9-BHAVA-02-C01",
            "parent_passage": "BPHS-013",
            "group": "bphs_classical_v9_v11",
            "source_type": "BPHS_CH13_V1",
            "status": "MATCH",
            "direction": "SUPPORT",
            "domains": ["finance"],
            "event_keys": ["financial_gain"],
            "applicable_period": {"md": None, "ad": None, "pd": None},
        },
    ]
    ev = evaluate_20_events(
        {"domains": {}, "active_period": {"md": "SU", "ad": "MA", "pd": "SU"}},
        matrix={"rows": rows},
    )["events"]["financial_gain"]
    assert ev["state"] == "SUPPORTED"
    assert ev["natal_state"] == "SUPPORTED"
    assert ev["activation_state"] == "ACTIVE_PERIOD_EVIDENCE"
    assert ev["conflict_state"] == "NONE"
    assert ev["final_event_state"] == "SUPPORTED_ACTIVE_PERIOD"
    assert ev["evidence_scope"] == "ACTIVE_DASHA"
    assert len(ev["active_clause_evidence"]) == 2
    assert len(ev["natal_clause_evidence"]) == 2
    assert len(ev["supporting_evidence"]) == 2
    assert ev["affects_score"] is False


def test_event_decision_table_natal_only_and_mixed() -> None:
    natal_row = {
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
    }
    ev = evaluate_20_events({"domains": {}, "active_period": {}}, matrix={"rows": [natal_row]})["events"]["financial_gain"]
    assert ev["state"] == "NATAL_POTENTIAL"
    assert ev["natal_state"] == "SUPPORTED"
    assert ev["activation_state"] == "TIMING_UNCONFIRMED"
    assert ev["final_event_state"] == "NATAL_POTENTIAL_TIMING_UNCONFIRMED"

    cau_row = {**natal_row, "rule_id": "C1", "outcome_id": "C1", "clause_id": "C1", "direction": "CAUTION"}
    ev_mix = evaluate_20_events({"domains": {}, "active_period": {}}, matrix={"rows": [natal_row, cau_row]})["events"]["financial_gain"]
    assert ev_mix["state"] == "MIXED_NATAL_POTENTIAL"
    assert ev_mix["conflict_state"] == "CONFLICTING"


def test_targeted_cancellation_requires_debilitated_and_neecha_bhanga() -> None:
    cau_row = {
        "rule_id": "TEST-CAU-JU-DEB",
        "clause_id": "TEST-CAU-JU-DEB",
        "group": "dasha_phala_md_ad",
        "status": "MATCH",
        "direction": "CAUTION",
        "domains": ["finance"],
        "event_keys": ["financial_pressure"],
        "evaluation_trace": {
            "reference_planet": "JU",
            "adverse_condition": "DEBILITATED",
            "remaining_causes": [],
        },
    }
    pred: dict[str, Any] = {"dasha_convergence": {"vimshottari": ["JU", "JU", "JU"]}, "normalized_facts": {}}
    mat = {"active_period": {"md": "JU", "ad": "JU", "pd": "JU"}, "rows": [cau_row]}

    # With Neecha Bhanga -> CONDITIONAL_MITIGATION
    dom_nb = evaluate_15_domains(_mock_kundali(_base_planets({"JU": ("DEBILITATED", True)})), pred, matrix=mat)
    assert dom_nb["domains"]["finance"]["conflict_type"] == "CONDITIONAL_MITIGATION"
    assert dom_nb["domains"]["finance"]["cancellations"] == ["JU"]
    assert dom_nb["domains"]["finance"]["targeted_cancellations"][0]["scope"] == "PARTIAL_MITIGATION"

    # Without Neecha Bhanga -> CLEAR_CAUTION
    dom_no = evaluate_15_domains(_mock_kundali(_base_planets({"JU": ("DEBILITATED", False)})), pred, matrix=mat)
    assert dom_no["domains"]["finance"]["conflict_type"] == "CLEAR_CAUTION"
    assert dom_no["domains"]["finance"]["cancellations"] == []


def test_ui_hindi_avastha_localization_present() -> None:
    ui_text = Path("src/parashar/api/ui.py").read_text(encoding="utf-8")
    assert "const AVASTHA_HI =" in ui_text
    assert 'MRITA: "मृत"' in ui_text
    assert 'JAGRATA: "जाग्रत"' in ui_text
    assert "avasthaName(v)" in ui_text
    assert "avasthaName(av.baladi)" in ui_text


# 20 independent mutations verifying verify_v11_2_acceptance catches every class of corruption.
_MUTATIONS = [
    ("m01_remove_baladi_conditions", "strength/avasthas.json", "strip_baladi_conds", "baladi"),
    ("m02_fake_scoring_bhava01", "bhavas/bhava_01.json", "scoring_true", "unapproved_scoring_eligible"),
    ("m03_fake_scoring_bhava02", "bhavas/bhava_02.json", "scoring_true", "unapproved_scoring_eligible"),
    ("m04_fake_scoring_bhava07", "bhavas/bhava_07.json", "scoring_true", "unapproved_scoring_eligible"),
    ("m05_fake_scoring_bhava10", "bhavas/bhava_10.json", "scoring_true", "unapproved_scoring_eligible"),
    ("m06_fake_scoring_yogas", "yogas/raja_yogas.json", "scoring_true", "unapproved_scoring_eligible"),
    ("m07_fake_scoring_avasthas", "strength/avasthas.json", "scoring_true", "unapproved_scoring_eligible"),
    ("m08_fake_green_bhava01", "bhavas/bhava_01.json", "status_green", "unapproved_green"),
    ("m09_fake_green_bhava04", "bhavas/bhava_04.json", "status_green", "unapproved_green"),
    ("m10_fake_green_bhava09", "bhavas/bhava_09.json", "status_green", "unapproved_green"),
    ("m11_fake_green_shadbala", "strength/shadbala.json", "status_green", "unapproved_green"),
    ("m12_fake_green_avasthas", "strength/avasthas.json", "status_green", "unapproved_green"),
    ("m13_invalid_event_key_bhava01", "bhavas/bhava_01.json", "bad_event_key", "invalid_event_keys"),
    ("m14_invalid_event_key_bhava02", "bhavas/bhava_02.json", "bad_event_key", "invalid_event_keys"),
    ("m15_invalid_event_key_yogas", "yogas/raja_yogas.json", "bad_event_key", "invalid_event_keys"),
    ("m16_missing_group_bhavas", "bhavas", "delete_dir", "missing_group_dir:bhavas"),
    ("m17_missing_group_yogas", "yogas", "delete_dir", "missing_group_dir:yogas"),
    ("m18_missing_group_strength", "strength", "delete_dir", "missing_group_dir:strength"),
    ("m19_drop_one_baladi_clause", "strength/avasthas.json", "drop_one_baladi", "baladi"),
    ("m20_delete_dasha_sun_file", "sun", "delete_first_json", "dasha_files"),
]


@pytest.mark.parametrize("name,rel,kind,expected_err", _MUTATIONS)
def test_20_independent_mutations(tmp_path: Path, name: str, rel: str, kind: str, expected_err: str) -> None:
    src = Path("src/parashar/knowledge/classical")
    dst = tmp_path / name / "classical"
    shutil.copytree(src, dst)
    target = dst / rel

    if kind == "delete_dir":
        shutil.rmtree(target)
    elif kind == "delete_first_json":
        next(target.glob("*.json")).unlink()
    else:
        data = json.loads(target.read_text(encoding="utf-8"))
        if kind == "strip_baladi_conds":
            for c in data["clauses"]:
                if c["clause_id"].startswith("V11B-AVASTHA-BALADI-"):
                    c["conditions"] = None
        elif kind == "drop_one_baladi":
            for i, c in enumerate(data["clauses"]):
                if c["clause_id"].startswith("V11B-AVASTHA-BALADI-"):
                    del data["clauses"][i]
                    break
        elif kind == "scoring_true":
            data["clauses"][0]["scoring_eligibility"] = True
        elif kind == "status_green":
            data["clauses"][0]["status"] = "GREEN"
        elif kind == "bad_event_key":
            data["clauses"][0]["outcomes"][0]["event_keys"] = ["invented_event_xyz"]
        target.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")

    rep, code = audit_v11_2(dst)
    assert code == 1, f"Mutation {name} escaped guard!"
    assert any(expected_err in f for f in rep["failures"]), (
        f"Mutation {name} expected failure containing {expected_err!r}, got {rep['failures']}"
    )
