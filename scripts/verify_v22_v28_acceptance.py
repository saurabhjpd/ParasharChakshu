"""Independent fail-closed V22-V28 master acceptance verification script."""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any

from fastapi.testclient import TestClient

from parashar.api.app import create_app
from parashar.astrocore.kundali import BirthInput, compute_kundali
from parashar.contracts.ports import EphemerisConfig
from parashar.decision_intelligence.event_timing_v25 import (
    classify_ashtakavarga_ch72,
    classify_timing_state,
)
from parashar.decision_intelligence.historical_validation_v28 import (
    compute_v28_research_metrics,
)
from parashar.decision_intelligence.monthly_engine import generate_rule_driven_monthly
from parashar.decision_intelligence.narrative_composer_v26 import (
    sanitize_sensitive_narrative,
)
from parashar.knowledge.hindi_jyotish_dict import (
    DICT_VERSION,
    JYOTISH_VOCAB,
    contains_forbidden_customer_token,
)
from parashar.timeephem.ephemeris import SkyfieldEphemeris

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs" / "v22_v28"


def run_acceptance() -> dict[str, Any]:
    checks: list[dict[str, Any]] = []

    def _rec(name: str, ok: bool, detail: str) -> None:
        checks.append({"check": name, "passed": bool(ok), "detail": detail})
        if not ok:
            raise AssertionError(f"FAIL [{name}]: {detail}")

    eph = SkyfieldEphemeris()
    cfg = EphemerisConfig()
    client = TestClient(create_app(eph))

    # 1. Verify /v1/forecast & /v1/kundali/predictions/v27 are wired and non-static
    payload = {
        "local": "1985-07-04T09:10:00",
        "latitude": 23.3432,
        "longitude": 85.3094,
        "zone": "Asia/Kolkata",
        "start_utc": "2026-01-01T00:00:00Z",
        "days": 365,
    }
    r_fc = client.post("/v1/forecast", json=payload)
    _rec("api_forecast_status", r_fc.status_code == 200, f"status={r_fc.status_code}")
    fc = r_fc.json()
    m_list = fc.get("monthly_phaladesh", [])
    _rec("v22_12_months", len(m_list) == 12, f"months={len(m_list)}")
    unique_hi = len({m["text"]["hi"] for m in m_list})
    _rec("v22_no_static_template_fallback", unique_hi == 12, f"unique_hi={unique_hi}")

    # Verify intra-month transitions & transit changes are real
    p_trans = sum(len(m.get("intra_month_transitions", [])) for m in m_list)
    t_trans = sum(len(m.get("transit_changes", [])) for m in m_list)
    _rec(
        "v22_intra_month_transitions", p_trans >= 5 and t_trans >= 2, f"pd={p_trans}, tr={t_trans}"
    )

    # Verify zero forbidden internal enum leaks in customer prose
    leaks = [
        m["month"]
        for m in m_list
        if contains_forbidden_customer_token(m["text"]["hi"])
        or contains_forbidden_customer_token(m["plain_narrative"]["hi"])
    ]
    _rec("v26_zero_hindi_enum_leak", len(leaks) == 0, f"leaks={leaks}")

    # Verify SME=0 & does not alter score
    bad_sme = [
        m["month"]
        for m in m_list
        if m["confidence_basis"]["sme_approved"] != 0
        or m["confidence_basis"]["affects_score"] is not False
    ]
    _rec("unapproved_scoring_blocked", len(bad_sme) == 0, f"bad_sme={bad_sme}")

    # 2. Verify /v1/kundali/predictions/v27 unified endpoints
    r_v27 = client.post("/v1/kundali/predictions/v27", json=payload)
    _rec("api_v27_status", r_v27.status_code == 200, f"status={r_v27.status_code}")
    v27 = r_v27.json()
    _rec(
        "v27_annual_24_sections", len(v27["annual_24"]["sections_24"]) == 24, "24 sections present"
    )
    _rec("v27_lifetime_9_mds", len(v27["lifetime"]["mahadashas"]) == 9, "9 mahadashas present")
    _rec(
        "v28_80pct_claim_blocked",
        v27["research_metrics_v28"]["accuracy_80pct_claim_supported"] is False,
        "accuracy_80pct_claim_supported=False",
    )

    # 3. Verify BPHS Ch. 72 Rekha boundary mutations & timing states
    _rec(
        "v25_ch72_boundaries",
        classify_ashtakavarga_ch72(24)["band"] == "WEAK_BELOW_25"
        and classify_ashtakavarga_ch72(25)["band"] == "MODERATE_25_TO_30"
        and classify_ashtakavarga_ch72(30)["band"] == "MODERATE_25_TO_30"
        and classify_ashtakavarga_ch72(31)["band"] == "STRONG_ABOVE_30",
        "24/25/30/31 verified",
    )
    _rec(
        "v25_unstable_timing",
        classify_timing_state(
            has_natal=True,
            has_active_dasha=True,
            has_transit=True,
            conflicting=False,
            birth_time_unstable=True,
            missing_required=False,
        )
        == "UNSTABLE_TIMING",
        "unstable birth time downgrades timing precision",
    )

    # 4. Verify Hindi dictionary & sensitive guard
    _rec(
        "v26a_dict_version",
        DICT_VERSION == "V26A.1" and len(JYOTISH_VOCAB) >= 53,
        f"count={len(JYOTISH_VOCAB)}",
    )
    _, blocked = sanitize_sensitive_narrative("100% certain death in 2026")
    _rec("v26b_sensitive_guard", blocked is True, "deterministic claim blocked")

    # 5. Verify V28 holdout leakage guard rejects DEV records
    m_v28 = compute_v28_research_metrics(
        [
            {"subject_id": "DEV1", "split": "DEV", "predicted_label": 1, "actual_label": 1},
            {"subject_id": "H1", "split": "HOLDOUT", "predicted_label": 0, "actual_label": 1},
        ]
    )
    _rec(
        "v28_holdout_isolation",
        m_v28["unique_subjects"] == 1 and m_v28["accuracy_80pct_claim_supported"] is False,
        f"holdout_subjects={m_v28['unique_subjects']}",
    )

    # 6. Verify Ranchi direct engine run also works cleanly
    inp = BirthInput(
        local=datetime(1985, 7, 4, 9, 10), latitude=23.3432, longitude=85.3094, zone="Asia/Kolkata"
    )
    k = compute_kundali(inp, eph, cfg)
    direct = generate_rule_driven_monthly(
        k,
        eph,
        cfg,
        latitude=23.3432,
        longitude=85.3094,
        zone="Asia/Kolkata",
        start_year=2026,
        start_month=1,
        months=12,
    )
    _rec("direct_engine_12_months", len(direct) == 12, f"direct_months={len(direct)}")

    measured = json.loads((DOCS / "v23_evidence_only_461.json").read_text())
    _rec(
        "v23_measured_cohort",
        len(measured) == len({r["clause_id"] for r in measured}) == 461,
        "V21 evidence cohort",
    )
    _rec(
        "v25_intervals",
        all(
            len(m["interval_events"]) == len(m["active_periods"])
            and all(
                len(interval) == 20 and all(ev["timing_state"] for ev in interval.values())
                for interval in m["interval_events"]
            )
            for m in direct
        ),
        "20 timing states per interval",
    )
    _rec(
        "v27_translation",
        all(
            section.get("content_en") and section.get("content_hi")
            for section in v27["annual_24"]["sections_24"].values()
        ),
        "English and Hindi content",
    )
    try:
        compute_v28_research_metrics(
            [{"subject_id": "A", "split": "DEV"}, {"subject_id": "A", "split": "HOLDOUT"}]
        )
    except ValueError:
        blocked_overlap = True
    else:
        blocked_overlap = False
    _rec("v28_person_isolation", blocked_overlap, "Repeated participant rejected")

    summary = {
        "status": "PASS",
        "total_checks": len(checks),
        "passed_checks": len(checks),
        "checks": checks,
    }
    return summary


if __name__ == "__main__":
    res = run_acceptance()
    out_path = DOCS / "evidence" / "v22_v28_acceptance_result.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"V22-V28 ACCEPTANCE GUARD: PASS ({res['passed_checks']}/{res['total_checks']})")
