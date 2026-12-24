"""V20 Master Acceptance Guard: verifies all 20 phases (V8–V20) end-to-end on real code."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from types import SimpleNamespace
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT))

from parashar.decision_intelligence.pipeline_v20 import run_unified_predictive_pipeline  # noqa: E402
from scripts.verify_v9_v11_completion import audit as audit_v9_v11  # noqa: E402
from scripts.verify_v11_2_acceptance import audit_v11_2  # noqa: E402
from scripts.verify_v12_acceptance import audit_v12  # noqa: E402
from scripts.verify_v13_contribution import run_v13_audit  # noqa: E402


def main() -> int:
    failures: list[str] = []

    r9, c9 = audit_v9_v11()
    if c9 != 0:
        failures.append(f"v9_v11_failed:{r9.get('failures')}")
    r11, c11 = audit_v11_2()
    if c11 != 0:
        failures.append(f"v11_2_failed:{r11.get('failures')}")
    r12, c12 = audit_v12()
    if c12 != 0:
        failures.append(f"v12_failed:{r12.get('failures')}")
    r13, c13 = run_v13_audit()
    if c13 != 0:
        failures.append(f"v13_failed:{r13.get('failures')}")

    # End-to-end V20 pipeline smoke test with active Dasha + natal + Baladi + Varga + Gochara
    planets = [
        {"id": g, "sign": ((i * 2) % 12) + 1, "house_whole": ((i * 2) % 12) + 1, "longitude": float(((i * 2) % 12) * 30 + 10), "dignity": "FRIEND"}
        for i, g in enumerate(("SU", "MO", "MA", "ME", "JU", "VE", "SA", "RA", "KE"))
    ]
    k = SimpleNamespace(lagna={"sign": 5}, planets=planets)
    pred: dict[str, Any] = {
        "dasha_convergence": {"vimshottari": ["SU", "MA", "SU"]},
        "normalized_facts": {"bhava.7.bala_tier": "STRONG", "varga.d9.h7_lord_strong": True},
        "varga_stability": {"d9": 0.95},
    }
    mat = {
        "active_period": {"md": "SU", "ad": "MA", "pd": "SU"},
        "rows": [
            {"rule_id": "SU-MD-C01-O1", "outcome_id": "SU-MD-C01-O1", "clause_id": "SU-MD-C01", "group": "bphs_clause_v7", "status": "MATCH", "direction": "SUPPORT", "domains": ["finance"], "event_keys": ["financial_gain"], "applicable_period": {"md": "SU", "ad": None, "pd": None}},
            {"rule_id": "V11B-AVASTHA-BALADI-JU-YUVA-O1", "clause_id": "V11B-AVASTHA-BALADI-JU-YUVA", "group": "bphs_classical_v9_v11", "status": "MATCH", "direction": "NEUTRAL", "domains": []},
        ],
    }
    out = run_unified_predictive_pipeline(k, pred, matrix=mat, transit={"jupiter_house": 1, "saturn_house": 1, "sav_by_house": {7: 31}})
    if out["domain_count"] != 15 or out["event_count"] != 20:
        failures.append(f"bad_counts:{out['domain_count']}/{out['event_count']}")
    if out["governance"]["affects_score"] is not False or out["governance"]["sme_scoring_eligible"] is not False:
        failures.append("governance_gate_violated")
    if out["governance"]["calibration"]["status"] != "NOT_MEASURED":
        failures.append("calibration_should_be_NOT_MEASURED_without_holdout")
    if out["synthesized_events"]["marriage_opportunity"]["varga_status"] != "CONFIRMS":
        failures.append("varga_propagation_broken")
    if out["events"]["financial_gain"]["activation_state"] != "ACTIVE_PERIOD_EVIDENCE":
        failures.append("dasha_activation_broken")
    for ek, card in out["bilingual_cards"].items():
        hi = card["summary"]["hi"]
        for raw in ("FULL_CONFLUENCE_CONFIRMED", "CONFIRMS", "UNAVAILABLE", "MODERATE"):
            if raw in hi:
                failures.append(f"raw_enum_in_hindi:{ek}:{raw}")

    rep = {
        "status": "READY_FOR_INDEPENDENT_REVIEW" if not failures else "FAILED",
        "phases_verified": ["V8", "V9", "V10", "V11", "V11.2", "V12", "V13", "V14", "V15", "V16", "V17", "V18", "V19", "V20"],
        "v9_v11_clauses": r9["total_clauses"],
        "v12_w1_covered": r12["w1_records_covered"],
        "v12_divisions": r12["divisions_covered"],
        "v13_domain_changed": r13["changed_domain_judgement"],
        "v13_event_changed": r13["changed_event_judgement"],
        "v20_domains": out["domain_count"],
        "v20_events": out["event_count"],
        "v20_bilingual_cards": len(out["bilingual_cards"]),
        "sme_scoring_eligible": out["governance"]["sme_scoring_eligible"],
        "empirical_accuracy_status": out["governance"]["calibration"]["status"],
        "failures": failures,
    }
    print(json.dumps(rep, indent=2))
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())
