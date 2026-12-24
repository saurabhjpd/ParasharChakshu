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

    # 1. With Neecha Bhanga and no remaining causes -> CONDITIONAL_MITIGATION
    dom_nb = evaluate_15_domains(_mock_kundali(_base_planets({"JU": ("DEBILITATED", True)})), pred, matrix=mat)
    assert dom_nb["domains"]["finance"]["conflict_type"] == "CONDITIONAL_MITIGATION"
    assert dom_nb["domains"]["finance"]["cancellations"] == ["JU"]
    assert dom_nb["domains"]["finance"]["targeted_cancellations"][0]["scope"] == "PARTIAL_MITIGATION"

    # 2. Without Neecha Bhanga -> CLEAR_CAUTION (no cancellation)
    dom_no = evaluate_15_domains(_mock_kundali(_base_planets({"JU": ("DEBILITATED", False)})), pred, matrix=mat)
    assert dom_no["domains"]["finance"]["conflict_type"] == "CLEAR_CAUTION"
    assert dom_no["domains"]["finance"]["cancellations"] == []

    # 3. With Neecha Bhanga BUT non-empty remaining_causes -> records partial cancellation, does NOT downgrade to CONDITIONAL_MITIGATION
    cau_multi = {
        **cau_row,
        "evaluation_trace": {
            "reference_planet": "JU",
            "adverse_condition": "DEBILITATED",
            "remaining_causes": ["combust"],
        },
    }
    dom_multi = evaluate_15_domains(
        _mock_kundali(_base_planets({"JU": ("DEBILITATED", True)})),
        pred,
        matrix={"active_period": {"md": "JU", "ad": "JU", "pd": "JU"}, "rows": [cau_multi]},
    )
    assert dom_multi["domains"]["finance"]["conflict_type"] == "CLEAR_CAUTION"
    assert dom_multi["domains"]["finance"]["targeted_cancellations"][0]["remaining_causes"] == ["combust"]

    # 4. EXALTED + neecha_bhanga=True -> no cancellation applied
    dom_ex = evaluate_15_domains(_mock_kundali(_base_planets({"JU": ("EXALTED", True)})), pred, matrix=mat)
    assert dom_ex["domains"]["finance"]["cancellations"] == []

    # 5. Non-debilitated adverse condition (COMBUST) + neecha_bhanga=True -> no cancellation applied
    cau_comb = {
        **cau_row,
        "evaluation_trace": {
            "reference_planet": "JU",
            "adverse_condition": "COMBUST",
            "remaining_causes": [],
        },
    }
    dom_comb = evaluate_15_domains(
        _mock_kundali(_base_planets({"JU": ("DEBILITATED", True)})),
        pred,
        matrix={"active_period": {"md": "JU", "ad": "JU", "pd": "JU"}, "rows": [cau_comb]},
    )
    assert dom_comb["domains"]["finance"]["cancellations"] == []


def test_ui_hindi_avastha_localization_present() -> None:
    ui_text = Path("src/parashar/api/ui.py").read_text(encoding="utf-8")
    assert "const AVASTHA_HI =" in ui_text
    assert 'MRITA: "मृत"' in ui_text
    assert 'JAGRATA: "जाग्रत"' in ui_text
    assert "avasthaName(v)" in ui_text
    assert "avasthaName(av.baladi)" in ui_text


# 20 genuinely DISTINCT mutation tests covering structural, schema, semantic,
# Baladi exclusivity, Dasha classification, cancellation, and governance invariants.
_MUTATIONS = [
    ("m01_strip_baladi_conditions", "strip_baladi_conds", "baladi"),
    ("m02_drop_one_baladi_clause", "drop_one_baladi", "baladi"),
    ("m03_duplicate_baladi_state_same_planet", "duplicate_baladi_match", "baladi_exclusivity_violation"),
    ("m04_wrong_baladi_subject_planet", "wrong_baladi_subject", "baladi_exclusivity_violation"),
    ("m05_unapproved_scoring_eligibility", "scoring_true", "unapproved_scoring_eligible"),
    ("m06_unapproved_green_status", "status_green", "unapproved_green"),
    ("m07_invalid_event_key", "bad_event_key", "invalid_event_keys"),
    ("m08_missing_group_directory", "delete_bhavas_dir", "missing_group_dir:bhavas"),
    ("m09_missing_dasha_json_file", "delete_dasha_file", "dasha_files"),
    ("m10_corrupt_baladi_value_enum", "corrupt_baladi_value", "baladi_exclusivity_violation"),
    ("m11_invalid_condition_operator", "bad_operator", "invalid_evaluations"),
    ("m12_invalid_condition_attribute", "bad_attribute", "invalid_evaluations"),
    ("m13_missing_baladi_op", "missing_op", "baladi_exclusivity_violation"),
    ("m14_non_dict_clause_condition", "non_dict_condition", "invalid_evaluations"),
    ("m15_empty_all_condition_on_baladi", "empty_all_baladi", "baladi"),
    ("m16_swap_baladi_to_wrong_state_value", "swap_baladi_state", "baladi_exclusivity_violation"),
    ("m17_event_key_typo_financial_gains", "typo_event_key", "invalid_event_keys"),
    ("m18_scoring_true_on_outcome", "scoring_true_on_clause_yogas", "unapproved_scoring_eligible"),
    ("m19_delete_strength_group", "delete_strength_dir", "missing_group_dir:strength"),
    ("m20_delete_yogas_group", "delete_yogas_dir", "missing_group_dir:yogas"),
]


@pytest.mark.parametrize("name,kind,expected_err", _MUTATIONS)
def test_20_independent_mutations(tmp_path: Path, name: str, kind: str, expected_err: str) -> None:
    src = Path("src/parashar/knowledge/classical")
    dst = tmp_path / name / "classical"
    shutil.copytree(src, dst)

    def _mutate(rel: str, fn: Any) -> None:
        p = dst / rel
        d = json.loads(p.read_text(encoding="utf-8"))
        fn(d)
        p.write_text(json.dumps(d, indent=2, ensure_ascii=False), encoding="utf-8")

    if kind == "delete_bhavas_dir":
        shutil.rmtree(dst / "bhavas")
    elif kind == "delete_strength_dir":
        shutil.rmtree(dst / "strength")
    elif kind == "delete_yogas_dir":
        shutil.rmtree(dst / "yogas")
    elif kind == "delete_dasha_file":
        next((dst / "sun").glob("*.json")).unlink()
    elif kind == "strip_baladi_conds":
        _mutate("strength/avasthas.json", lambda d: [c.update({"conditions": None}) for c in d["clauses"] if c["clause_id"].startswith("V11B-AVASTHA-BALADI-")])
    elif kind == "drop_one_baladi":
        _mutate("strength/avasthas.json", lambda d: d["clauses"].remove(next(c for c in d["clauses"] if c["clause_id"].startswith("V11B-AVASTHA-BALADI-"))))
    elif kind == "duplicate_baladi_match":
        _mutate("strength/avasthas.json", lambda d: [c.update({"conditions": {"planet": "SU", "attribute": "BALADI_AVASTHA", "op": "IN", "value": ["BALA", "KUMARA", "YUVA", "VRIDDHA", "MRITA"]}}) for c in d["clauses"] if c["clause_id"] == "V11B-AVASTHA-BALADI-SU-BALA"])
    elif kind == "wrong_baladi_subject":
        _mutate("strength/avasthas.json", lambda d: [c.update({"subject_planet": "MO"}) for c in d["clauses"] if c["clause_id"].startswith("V11B-AVASTHA-BALADI-SU-")])
    elif kind == "scoring_true":
        _mutate("bhavas/bhava_01.json", lambda d: d["clauses"][0].update({"scoring_eligibility": True}))
    elif kind == "scoring_true_on_clause_yogas":
        _mutate("yogas/raja_yogas.json", lambda d: d["clauses"][0].update({"scoring_eligibility": True}))
    elif kind == "status_green":
        _mutate("bhavas/bhava_01.json", lambda d: d["clauses"][0].update({"status": "GREEN"}))
    elif kind == "bad_event_key":
        _mutate("bhavas/bhava_01.json", lambda d: d["clauses"][0]["outcomes"][0].update({"event_keys": ["invented_event_xyz"]}))
    elif kind == "typo_event_key":
        _mutate("yogas/raja_yogas.json", lambda d: d["clauses"][0]["outcomes"][0].update({"event_keys": ["financial_gains"]}))
    elif kind == "corrupt_baladi_value":
        _mutate("strength/avasthas.json", lambda d: [c.update({"conditions": {"planet": "SU", "attribute": "BALADI_AVASTHA", "op": "EQ", "value": "NONEXISTENT"}}) for c in d["clauses"] if c["clause_id"].startswith("V11B-AVASTHA-BALADI-SU-")])
    elif kind == "bad_operator":
        _mutate("bhavas/bhava_01.json", lambda d: d["clauses"][0].update({"conditions": {"planet": "SU", "attribute": "HOUSE_FROM_LAGNA", "op": "BOGUS_OP", "value": 1}}))
    elif kind == "bad_attribute":
        _mutate("bhavas/bhava_01.json", lambda d: d["clauses"][0].update({"conditions": {"planet": "SU", "attribute": "BOGUS_ATTR", "op": "EQ", "value": 1}}))
    elif kind == "missing_op":
        _mutate("strength/avasthas.json", lambda d: [c.update({"conditions": {"planet": "SU", "attribute": "BALADI_AVASTHA", "value": "BALA"}}) for c in d["clauses"] if c["clause_id"].startswith("V11B-AVASTHA-BALADI-SU-")])
    elif kind == "non_dict_condition":
        _mutate("bhavas/bhava_01.json", lambda d: d["clauses"][0].update({"conditions": "INVALID_STR_COND"}))
    elif kind == "empty_all_baladi":
        _mutate("strength/avasthas.json", lambda d: [c.update({"conditions": {"all": []}}) for c in d["clauses"] if c["clause_id"].startswith("V11B-AVASTHA-BALADI-")])
    elif kind == "swap_baladi_state":
        _mutate("strength/avasthas.json", lambda d: [c.update({"conditions": {"planet": "JU", "attribute": "BALADI_AVASTHA", "op": "EQ", "value": "UNKNOWN_STATE"}}) for c in d["clauses"] if c["clause_id"].startswith("V11B-AVASTHA-BALADI-JU-")])

    rep, code = audit_v11_2(dst)
    assert code == 1, f"Mutation {name} escaped guard!"
    assert any(expected_err in f for f in rep["failures"]), (
        f"Mutation {name} expected failure containing {expected_err!r}, got {rep['failures']}"
    )
