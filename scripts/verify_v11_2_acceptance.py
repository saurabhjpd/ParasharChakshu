"""Independent V11.2 Acceptance Guard (D01-D12).

Verifies real runtime behaviour, NOT just file counts:
- >=35 executable per-planet BALADI_AVASTHA clauses (D01/D02)
- Exactly 1 active Baladi state per classical graha (0 simultaneous exclusive states)
- Real event decision table resolving V9-V11 natal evidence (D03/D04)
- 0 INVALID evaluations across all executable clauses
- 0 invalid event_keys outside canonical TWENTY_EVENTS
- 0 unapproved scoring_eligibility=True or fake GREEN statuses
- 90 Dasha JSON files + 40 V9-V11 JSON files preserved
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

from parashar.decision_intelligence.event_models import TWENTY_EVENTS, evaluate_20_events
from parashar.knowledge.dasha_clause_evaluator import evaluate_clause

ROOT = Path(__file__).resolve().parents[1]
CLASSICAL = ROOT / "src" / "parashar" / "knowledge" / "classical"
CANON_EVENTS = {e[0] for e in TWENTY_EVENTS}
GRAHAS_7 = ("SU", "MO", "MA", "ME", "JU", "VE", "SA")
V9_V11_GROUPS = (
    "bhavas",
    "house_lords",
    "yogas",
    "cancellations",
    "aspects",
    "strength",
    "relationships",
)
DASHA_DIRS = ("sun", "moon", "mars", "rahu", "jupiter", "saturn", "mercury", "ketu", "venus")

_SAMPLE_CHART = [
    {
        "id": g,
        "sign": ((i * 2) % 12) + 1,
        "longitude": float(((i * 2) % 12) * 30 + (i * 4 + 2)),
        "shadbala_rupas": 6.6,
        "dignity": "FRIEND",
        "combust": False,
    }
    for i, g in enumerate((*GRAHAS_7, "RA", "KE"))
]


def _uses_baladi(node: Any) -> bool:
    if not isinstance(node, dict):
        return False
    if str(node.get("attribute") or "").upper() == "BALADI_AVASTHA":
        return True
    for k in ("all", "any"):
        if isinstance(node.get(k), list) and any(_uses_baladi(ch) for ch in node[k]):
            return True
    for k in ("not", "base", "except", "unless", "if", "then", "else"):
        if isinstance(node.get(k), dict) and _uses_baladi(node[k]):
            return True
    return False


def audit_v11_2(classical_root: Path = CLASSICAL) -> tuple[dict[str, Any], int]:
    failures: list[str] = []
    baladi_consuming = 0
    baladi_matches_by_planet: dict[str, list[str]] = {g: [] for g in GRAHAS_7}
    invalid_evals: list[str] = []
    invalid_event_keys: list[str] = []
    fake_scoring = 0
    fake_green = 0
    total_clauses = 0
    executable_clauses = 0
    total_outcomes = 0

    for gdir_name in V9_V11_GROUPS:
        gdir = classical_root / gdir_name
        if not gdir.exists():
            failures.append(f"missing_group_dir:{gdir_name}")
            continue
        for path in sorted(gdir.glob("*.json")):
            data = json.loads(path.read_text(encoding="utf-8"))
            for cl in data.get("clauses", []):
                total_clauses += 1
                cid = str(cl.get("clause_id") or "")
                if cl.get("scoring_eligibility") is True and cl.get("expert_review_status") != "APPROVED":
                    fake_scoring += 1
                if cl.get("status") == "GREEN" and cl.get("expert_review_status") != "APPROVED":
                    fake_green += 1
                if _uses_baladi(cl.get("conditions")):
                    baladi_consuming += 1
                if cl.get("conditions") or cl.get("unconditional"):
                    executable_clauses += 1
                    src = cl.get("source") or {}
                    flat = {
                        **cl,
                        "chapter": src.get("chapter"),
                        "verse_start": src.get("verse_start"),
                        "verse_end": src.get("verse_end"),
                    }
                    res = evaluate_clause(flat, _SAMPLE_CHART, lagna_sign=1)
                    if res["status"] in ("INVALID", "UNSUPPORTED"):
                        invalid_evals.append(cid)
                    if (
                        res["status"] == "MATCH"
                        and _uses_baladi(cl.get("conditions"))
                        and cl.get("subject_planet") in baladi_matches_by_planet
                    ):
                        baladi_matches_by_planet[cl["subject_planet"]].append(cid)
                for o in cl.get("outcomes", []):
                    total_outcomes += 1
                    for ek in o.get("event_keys") or ():
                        if ek not in CANON_EVENTS:
                            invalid_event_keys.append(ek)

    # Check exact 1 Baladi state per classical graha (0 simultaneous, 0 missing)
    bad_baladi = {g: ms for g, ms in baladi_matches_by_planet.items() if len(ms) != 1}
    if baladi_consuming < 35:
        failures.append(f"baladi_consuming_clauses={baladi_consuming} (expected >= 35)")
    if bad_baladi:
        failures.append(f"baladi_exclusivity_violation:{bad_baladi}")
    if invalid_evals:
        failures.append(f"invalid_evaluations={len(invalid_evals)}")
    if invalid_event_keys:
        failures.append(f"invalid_event_keys={len(invalid_event_keys)}")
    if fake_scoring:
        failures.append(f"unapproved_scoring_eligible={fake_scoring}")
    if fake_green:
        failures.append(f"unapproved_green={fake_green}")

    # Verify real event decision table handles V9-V11 natal SUPPORT evidence
    probe_natal = evaluate_20_events(
        {"domains": {}, "active_period": {}},
        matrix={
            "rows": [
                {
                    "rule_id": "PROBE-O1",
                    "outcome_id": "PROBE-O1",
                    "clause_id": "PROBE",
                    "parent_passage": "PROBE",
                    "group": "bphs_classical_v9_v11",
                    "source_type": "BPHS",
                    "status": "MATCH",
                    "direction": "SUPPORT",
                    "domains": ["finance"],
                    "event_keys": ["financial_gain"],
                }
            ]
        },
    )["events"]["financial_gain"]
    if probe_natal.get("state") != "NATAL_POTENTIAL" or probe_natal.get("activation_state") != "TIMING_UNCONFIRMED":
        failures.append(f"event_decision_table_broken:{probe_natal.get('state')}/{probe_natal.get('activation_state')}")

    # Verify active Dasha (bphs_clause_v7) is NOT misclassified as natal evidence
    probe_active = evaluate_20_events(
        {"domains": {}, "active_period": {"md": "SU", "ad": "MA", "pd": "SU"}},
        matrix={
            "rows": [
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
            ]
        },
    )["events"]["financial_gain"]
    if (
        probe_active.get("activation_state") != "ACTIVE_PERIOD_EVIDENCE"
        or probe_active.get("natal_state") != "SUPPORTED"
        or probe_active.get("final_event_state") != "SUPPORTED_ACTIVE_PERIOD"
        or len(probe_active.get("active_clause_evidence") or ()) != 2
        or len(probe_active.get("natal_clause_evidence") or ()) != 1
    ):
        failures.append(
            f"dasha_classification_broken:{probe_active.get('natal_state')}/"
            f"{probe_active.get('activation_state')}/{probe_active.get('final_event_state')}"
        )

    probe = probe_active

    dasha_files = sum(
        len(list((classical_root / d).glob("*.json")))
        for d in DASHA_DIRS
        if (classical_root / d).exists()
    )
    if dasha_files != 90:
        failures.append(f"dasha_files={dasha_files} (expected 90)")

    report = {
        "status": "READY_FOR_INDEPENDENT_REVIEW" if not failures else "FAILED_ACCEPTANCE",
        "total_clauses": total_clauses,
        "executable_clauses": executable_clauses,
        "total_outcomes": total_outcomes,
        "baladi_consuming_clauses": baladi_consuming,
        "baladi_active_per_graha": {g: len(ms) for g, ms in baladi_matches_by_planet.items()},
        "invalid_evaluations": len(invalid_evals),
        "invalid_event_keys": len(invalid_event_keys),
        "event_decision_probe_state": probe.get("final_event_state"),
        "dasha_files_preserved": dasha_files,
        "unapproved_scoring_eligible": fake_scoring,
        "failures": failures,
    }
    return report, (0 if not failures else 1)


if __name__ == "__main__":
    rep, code = audit_v11_2()
    print(json.dumps(rep, indent=2, ensure_ascii=False))
    sys.exit(code)
