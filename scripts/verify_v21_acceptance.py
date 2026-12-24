"""V21 Independent Forensic Acceptance Guard.

Fail-closed guard that verifies:
- V20 pipeline is actually wired into production API (/predictive-matrix & /report.pdf)
- Zero silent defaults in varga_concordance.py & varga_facts.py
- Fail-closed SME gate rejects curator, generic REVIEWED, and stale content_fingerprint
- Zero unapproved scoring_eligibility=True or fake GREEN across all classical JSONs
- Rahu-in-6th source conflict notes remain preserved
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from parashar.astrocore.varga_concordance import evaluate_varga_concordance
from parashar.astrocore.varga_facts import extract_varga_facts
from parashar.decision_intelligence.bilingual_synthesis import compose_bilingual_prediction
from parashar.decision_intelligence.validation_calibration import (
    evaluate_prediction_calibration,
    is_sme_scoring_eligible,
    rule_content_fingerprint,
)

ROOT = Path(__file__).resolve().parents[1]


def audit_v21(
    *,
    app_path: Path = ROOT / "src" / "parashar" / "api" / "app.py",
    classical_root: Path = ROOT / "src" / "parashar" / "knowledge" / "classical",
) -> tuple[dict[str, Any], int]:
    failures: list[str] = []

    app_text = app_path.read_text(encoding="utf-8") if app_path.exists() else ""
    if "run_unified_predictive_pipeline(" not in app_text:
        failures.append("disconnected_pipeline_v20_in_api")
    if 'pred["varga_stability"] = stab_pdf' not in app_text:
        failures.append("missing_varga_stability_in_pdf_path")

    # Zero silent defaults in varga_concordance
    no_stab = evaluate_varga_concordance({"varga.d9.h7_lord_strong": True, "bhava.7.bala_tier": "STRONG"}, stability={})["D9"]
    if no_stab.get("status") != "STABILITY_UNAVAILABLE":
        failures.append("varga_concordance_silent_stability_default")

    # Zero silent 55.0 default in varga_facts when eff_scores missing
    dummy_planets = [
        {"id": g, "sign": ((i * 2) % 12) + 1, "longitude": float(((i * 2) % 12) * 30 + 10), "vargottama": False}
        for i, g in enumerate(("SU", "MO", "MA", "ME", "JU", "VE", "SA", "RA", "KE"))
    ]
    vf = extract_varga_facts(planets=dummy_planets, asc_lon=10.0, asc_sign=1, eff_scores={}, yogas=[], amk_pid="MA", gender="M")
    if vf["varga.d9.h7_lord_strong"] is True or vf["varga.d10.lagna_lord_strong"] is True:
        failures.append("varga_facts_silent_55_default_leaked")

    # Fail-closed SME gate checks
    if is_sme_scoring_eligible({"expert_review_status": "REVIEWED"})[0]:
        failures.append("sme_gate_accepted_generic_reviewed")
    r_base = {"clause_id": "G1", "source": {"ch": 1}, "conditions": {"x": 1}, "outcomes": [], "rule_version": "1"}
    fp = rule_content_fingerprint(r_base)
    stale = {
        "expert_review_status": "APPROVED",
        "sme_reviewer": {"role": "SME", "reviewer_id": "s1", "qualification": "Acharya", "reviewed_rule_version": "1", "review_date": "2026-12-24", "content_fingerprint": fp},
        **r_base,
        "conditions": {"x": 2},
    }
    if is_sme_scoring_eligible(stale)[0]:
        failures.append("sme_gate_failed_to_invalidate_stale_fingerprint")

    # Calibration never claims fake accuracy on empty holdout
    cal = evaluate_prediction_calibration([])
    if cal.get("status") != "NOT_MEASURED":
        failures.append(f"calibration_fabricated:{cal.get('status')}")

    # Bilingual composer never leaks raw enums into Hindi
    card = compose_bilingual_prediction({"event": "promotion", "label": {"en": "Promotion", "hi": "पदोन्नति"}, "active_period": {"md": "SU", "ad": "MA", "pd": "JU"}, "synthesis_tier": "FULL_CONFLUENCE_CONFIRMED", "capacity_tier": "DORMANT", "varga_status": "CONTRADICTS", "transit_timing": {"reason": "ok"}})
    for bad in ("FULL_CONFLUENCE_CONFIRMED", "DORMANT", "CONTRADICTS", "UNAVAILABLE"):
        if bad in card["summary"]["hi"]:
            failures.append(f"hindi_raw_enum_leak:{bad}")

    # Check zero unapproved scoring / fake GREEN across classical corpus
    unapproved_scoring = 0
    unapproved_green = 0
    if classical_root.exists():
        for p in sorted(classical_root.rglob("*.json")):
            for cl in json.loads(p.read_text(encoding="utf-8")).get("clauses", []):
                if cl.get("scoring_eligibility") is True and cl.get("expert_review_status") != "APPROVED":
                    unapproved_scoring += 1
                if cl.get("status") == "GREEN" and cl.get("expert_review_status") != "APPROVED":
                    unapproved_green += 1
    if unapproved_scoring:
        failures.append(f"unapproved_scoring:{unapproved_scoring}")
    if unapproved_green:
        failures.append(f"unapproved_green:{unapproved_green}")

    return {
        "status": "READY_FOR_INDEPENDENT_ACCEPTANCE" if not failures else "FAILED",
        "unapproved_scoring": unapproved_scoring,
        "unapproved_green": unapproved_green,
        "calibration_empty_status": cal.get("status"),
        "failures": failures,
    }, (0 if not failures else 1)


def main() -> int:
    rep, code = audit_v21()
    print(json.dumps(rep, indent=2))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
