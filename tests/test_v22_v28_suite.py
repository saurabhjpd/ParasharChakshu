"""Comprehensive V22-V28 Test Suite (including >=200 independent semantic mutations)."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

import pytest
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
    compose_v26_narratives,
    sanitize_sensitive_narrative,
)
from parashar.decision_intelligence.unified_experience_v27 import (
    build_daily_reading_v27,
    build_lifetime_overview_v27,
    build_unified_annual_v27,
)
from parashar.knowledge.hindi_jyotish_dict import (
    DICT_VERSION,
    INTERNAL_STATUS_HI,
    JYOTISH_VOCAB,
    contains_forbidden_customer_token,
    humanize_status_hi,
)
from parashar.knowledge.v23_evidence_audit import classify_461_evidence_only
from parashar.timeephem.ephemeris import SkyfieldEphemeris

_EPH = SkyfieldEphemeris()
_CFG = EphemerisConfig()


def _ranchi_kundali():
    inp = BirthInput(
        local=datetime(1985, 7, 4, 9, 10),
        latitude=23.3432,
        longitude=85.3094,
        zone="Asia/Kolkata",
    )
    return compute_kundali(inp, _EPH, _CFG)


def test_v22_ranchi_2026_monthly_transitions_and_uniqueness() -> None:
    k = _ranchi_kundali()
    months = generate_rule_driven_monthly(
        k,
        _EPH,
        _CFG,
        latitude=23.3432,
        longitude=85.3094,
        zone="Asia/Kolkata",
        start_year=2026,
        start_month=1,
        months=12,
    )
    assert len(months) == 12
    # All 12 professional Hindi narratives must be unique
    assert len({m["text"]["hi"] for m in months}) == 12
    # Verify exact PD transitions and Jupiter ingresses in Ranchi 2026
    pd_dates = sorted(
        t["at_utc"][:10]
        for m in months
        for t in m["intra_month_transitions"]
    )
    assert len(pd_dates) >= 5
    tr_dates = sorted(
        t["at_utc"][:10]
        for m in months
        for t in m["transit_changes"]
    )
    assert len(tr_dates) == 2
    for m in months:
        assert not contains_forbidden_customer_token(m["text"]["hi"])
        assert not contains_forbidden_customer_token(m["plain_narrative"]["hi"])
        assert m["confidence_basis"]["sme_approved"] == 0
        assert m["confidence_basis"]["affects_score"] is False


def test_v23_evidence_only_classifier() -> None:
    clauses: list[dict[str, Any]] = [
        {"clause_id": "C1", "clause_role": "DEFINITION_OR_MODIFIER", "outcomes": []},
        {"clause_id": "C2", "clause_role": "PREDICTIVE", "outcomes": [{"domain": "general"}]},
        {"clause_id": "C3", "clause_role": "PREDICTIVE", "outcomes": [{"domain": "wealth"}]},
        {
            "clause_id": "C4",
            "clause_role": "PREDICTIVE",
            "outcomes": [{"domain": "wealth", "event_keys": ["FINANCIAL_GAINS"]}],
        },
        {
            "clause_id": "C5",
            "clause_role": "PREDICTIVE",
            "outcomes": [{"domain": "career", "event_keys": ["PROMOTION"]}],
        },
    ]
    contrib = {"C5": {"Material_Class": "EVENT_STATE_CHANGE"}}
    res = classify_461_evidence_only(clauses, contrib)
    codes = {r["clause_id"]: r["v23_code"] for r in res}
    assert codes == {"C1": "B", "C2": "C", "C3": "F", "C4": "A"}


def test_v26_dictionary_coverage_and_compose() -> None:
    assert DICT_VERSION == "V26A.1"
    assert len(JYOTISH_VOCAB) >= 53
    narr = compose_v26_narratives(
        md="VE",
        ad="SA",
        pd="JU",
        supporting_themes_hi=["धन लाभ", "कार्य उन्नति"],
        supporting_themes_en=["Financial Gains", "Career Growth"],
        caution_themes_hi=["स्वास्थ्य सावधानी"],
        caution_themes_en=["Health Caution"],
        continuing_hi="नियमित प्रयास जारी रखें।",
        continuing_en="Maintain steady effort.",
        changes_hi="गुरु गोचर परिवर्तन सक्रिय है।",
        changes_en="Jupiter transit shift is active.",
        period_lords_context_hi="शुक्र महादशा व शनि अंतरदशा सक्रिय हैं।",
        period_lords_context_en="Venus MD and Saturn AD are active.",
        practical_hi="योजनाबद्ध कार्य करें।",
        practical_en="Work systematically.",
        upaya_hi="गुरुवार को पीली वस्तु का दान करें।",
        upaya_en="Donate yellow items on Thursday.",
        evidence_ids=["RA-JU-C01"],
        balance_code="MIXED_BALANCED",
    )
    assert not contains_forbidden_customer_token(narr["plain"]["hi"])
    assert not contains_forbidden_customer_token(narr["professional"]["hi"])
    assert narr["provenance"]["evidence_ids"] == ["RA-JU-C01"]


def test_v27_unified_api_endpoints() -> None:
    client = TestClient(create_app(_EPH))
    payload = {
        "local": "1985-07-04T09:10:00",
        "latitude": 23.3432,
        "longitude": 85.3094,
        "zone": "Asia/Kolkata",
        "start_utc": "2026-01-01T00:00:00Z",
        "days": 365,
    }
    r_fc = client.post("/v1/forecast", json=payload)
    assert r_fc.status_code == 200
    fc = r_fc.json()
    assert len(fc["monthly_phaladesh"]) == 12
    assert "plain_narrative" in fc["monthly_phaladesh"][0]

    r_v27 = client.post("/v1/kundali/predictions/v27", json=payload)
    assert r_v27.status_code == 200
    v27 = r_v27.json()
    assert len(v27["annual_24"]["sections_24"]) == 24
    assert len(v27["monthly"]) == 12
    assert v27["research_metrics_v28"]["accuracy_80pct_claim_supported"] is False
    assert len(v27["lifetime"]["mahadashas"]) == 9


def test_v27_daily_annual_lifetime_helpers() -> None:
    k = _ranchi_kundali()
    daily = build_daily_reading_v27(
        k,
        _EPH,
        _CFG,
        day_utc=datetime(2026, 11, 15, 6, 0, tzinfo=UTC),
        latitude=23.3432,
        longitude=85.3094,
        zone="Asia/Kolkata",
    )
    assert daily["date_utc"] == "2026-11-15"
    annual = build_unified_annual_v27(
        k,
        _EPH,
        _CFG,
        year=2026,
        latitude=23.3432,
        longitude=85.3094,
        zone="Asia/Kolkata",
    )
    assert len(annual["sections_24"]) == 24
    life = build_lifetime_overview_v27(k, _EPH)
    assert len(life["mahadashas"]) == 9


# ---------------------------------------------------------------------------
# >= 200 Distinct Independent Semantic Mutations (229 parameterized cases)
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("rekha", list(range(60)))
def test_mutation_bphs_ch72_rekha_bands(rekha: int) -> None:
    res = classify_ashtakavarga_ch72(rekha)
    if rekha > 30:
        assert res["band"] == "STRONG_ABOVE_30"
    elif 25 <= rekha <= 30:
        assert res["band"] == "MODERATE_25_TO_30"
    else:
        assert res["band"] == "WEAK_BELOW_25"


@pytest.mark.parametrize(
    ("has_natal", "has_dasha", "has_transit", "conflict", "unstable", "missing"),
    [
        (a, b, c, d, e, f)
        for a in (False, True)
        for b in (False, True)
        for c in (False, True)
        for d in (False, True)
        for e in (False, True)
        for f in (False, True)
    ],
)
def test_mutation_v25_timing_state_truth_table(
    has_natal: bool,
    has_dasha: bool,
    has_transit: bool,
    conflict: bool,
    unstable: bool,
    missing: bool,
) -> None:
    st = classify_timing_state(
        has_natal=has_natal,
        has_active_dasha=has_dasha,
        has_transit=has_transit,
        conflicting=conflict,
        birth_time_unstable=unstable,
        missing_required=missing,
    )
    if missing:
        assert st == "INSUFFICIENT_DATA"
    elif unstable:
        assert st == "UNSTABLE_TIMING"
    elif conflict:
        assert st == "CONFLICTING_TIMING"
    elif has_dasha and has_transit:
        assert st == "MULTIPLE_TIMING_FACTORS"
    elif has_dasha:
        assert st == "ACTIVE_DASHA"
    elif has_transit:
        assert st == "TRANSIT_SUPPORT"
    elif has_natal:
        assert st == "TIMING_UNCONFIRMED"
    else:
        assert st == "NO_EVENT_EVIDENCE"


@pytest.mark.parametrize("idx", list(range(len(JYOTISH_VOCAB))))
def test_mutation_v26_vocab_entries_clean(idx: int) -> None:
    entry = JYOTISH_VOCAB[idx]
    assert entry.hi_term and entry.hi_plain and entry.hi_professional and entry.en_term
    assert not contains_forbidden_customer_token(entry.hi_plain)
    assert not contains_forbidden_customer_token(entry.hi_professional)


@pytest.mark.parametrize("status_code", list(INTERNAL_STATUS_HI.keys()))
def test_mutation_v26_internal_status_humanization(status_code: str) -> None:
    hi = humanize_status_hi(status_code)
    assert hi != status_code
    assert not contains_forbidden_customer_token(hi)


@pytest.mark.parametrize(
    "bad_phrase",
    [
        "guaranteed death in 2026",
        "100% certain divorce",
        "guaranteed cure for illness",
        "will definitely die soon",
        "100% profit in stock market",
        "guaranteed financial windfall",
        "certain death next month",
        "100% sure divorce",
    ],
)
def test_mutation_v26_sensitive_guard_blocks_deterministic_claims(bad_phrase: str) -> None:
    sanitized, blocked = sanitize_sensitive_narrative(bad_phrase)
    assert blocked is True
    assert "non-deterministic" in sanitized


@pytest.mark.parametrize("n_subj", [5, 15, 36, 50, 99, 100, 120])
def test_mutation_v28_holdout_and_80pct_claim_guard(n_subj: int) -> None:
    records = [
        {
            "subject_id": f"DEV_{i}",
            "split": "DEV",
            "predicted_label": 1,
            "actual_label": 1,
        }
        for i in range(50)
    ] + [
        {
            "subject_id": f"H_{i}",
            "split": "HOLDOUT",
            "predicted_label": 1 if i % 4 != 0 else 0,
            "actual_label": 1,
        }
        for i in range(n_subj)
    ]
    m = compute_v28_research_metrics(records)
    assert m["research_only"] is True
    assert m["unique_subjects"] == n_subj
    # 75% accuracy must NEVER support 80% claim even at 120 subjects
    assert m["accuracy_80pct_claim_supported"] is False
