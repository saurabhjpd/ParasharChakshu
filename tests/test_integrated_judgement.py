"""Behavioural tests for question-specific judgements and research isolation."""

from datetime import UTC, datetime, timedelta

import pytest
from fastapi.testclient import TestClient

from parashar.api.app import create_app
from parashar.astrocore.forecast import Event
from parashar.astrocore.varga_concordance import evaluate_varga_concordance
from parashar.decision_intelligence.event_judgement import intersection_windows, timing_contacts
from parashar.decision_intelligence.intent_classifier import classify_intent
from parashar.knowledge.corpus import (
    evaluate_ranked_knowledge_bank,
    evaluate_scoring_eligible_rules,
)
from parashar.knowledge.judgement import resolve_contradictions
from parashar.knowledge.ranker import rank_statements
from validation_suite.replay_judgement import comparison_years, paired_summary

BIRTH = dict(local="1990-05-15T10:30:00", latitude=28.6139, longitude=77.2090, zone="Asia/Kolkata")
FACTS = {"house.10.lord": "SA", "house.10.rashi_occupants": ["SU"], "lord_in_house.10.rashi": 1}


@pytest.fixture(scope="module")
def client(tmp_path_factory):
    with TestClient(create_app(db_path=tmp_path_factory.mktemp("judge") / "test.db")) as c:
        yield c


def test_context_by_house_never_grants_approval():
    reasons = {}
    context = []
    rows = evaluate_ranked_knowledge_bank(
        FACTS,
        confidence_map={"confidence.lagna": 1.0},
        primary_domain="career",
        decisions=reasons,
        context=context,
    )
    assert {r["context_kind"] for r in rows} == {"lordship", "occupancy"}
    assert all(r["domain"] == "career" and r["context_house"] == 10 for r in rows)
    assert all(reasons[r["rule_id"]] == "SELECTED" for r in rows)
    assert {r["rule_id"] for r in context} == {r["rule_id"] for r in rows}
    assert not evaluate_scoring_eligible_rules(FACTS)
    assert resolve_contradictions(rows)["balance"] == "INSUFFICIENT"
    context = []
    assert not evaluate_ranked_knowledge_bank(
        FACTS,
        confidence_map={"confidence.lagna": 0.95},
        primary_domain="career",
        decisions=reasons,
        context=context,
    )
    assert not context
    assert all(reasons[r["rule_id"]] == "UNSTABLE" for r in rows)


def test_gate_reasons_and_source_diversity_are_deterministic():
    base = {"tier": "B", "domain": "career", "evidence_trace": {"matched_facts": ["house.10.lord"]}}
    rows = [
        dict(base, rule_id="R-TEST-0001"),
        dict(base, rule_id="R-TEST-0002"),
        dict(base, rule_id="R-YOGA-0001"),
        dict(base, rule_id="R-TEST-0003", domain="wealth"),
        dict(base, rule_id="R-TEST-0004", rule_role="FACT"),
    ]
    reasons = {}
    ranked = rank_statements(rows, limit=2, primary_domain="career", decisions=reasons)
    assert ranked == rank_statements(rows[::-1], limit=2, primary_domain="career")
    assert set(reasons) == {r["rule_id"] for r in rows}
    assert list(reasons.values()).count("SELECTED") == 2
    assert reasons["R-TEST-0003"] == "OTHER_DOMAIN" and reasons["R-TEST-0004"] == "ROLE"
    assert reasons["R-TEST-0002"] == "RESULT_LIMIT"


def test_divisional_stability_is_not_inferred_from_lagna():
    facts = {"varga.d24.study_houses_strong": True, "bhava.5.bala_tier": "STRONG"}
    assert (
        evaluate_varga_concordance(facts, {"lagna": 1.0, "d24": 0.4})["D24"]["status"] == "UNSTABLE"
    )
    assert (
        evaluate_varga_concordance(facts, {"lagna": 1.0, "d24": 1.0})["D24"]["status"] == "CONFIRMS"
    )
    assert not rank_statements(
        [
            {
                "tier": "A",
                "rule_id": "R-VAR-0010",
                "domain": "education",
                "evidence_trace": {"matched_facts": ["varga.d24.study_houses_strong"]},
            }
        ],
        confidence_map={"confidence.lagna": 1.0, "confidence.d24": 0.2},
    )


def test_contacts_are_house_specific_and_missing_is_not_negative():
    lords = ["SA", "KE", "MO"]
    assert timing_contacts(10, FACTS, lords, {"JU": 6, "SA": 8})["coincident"]
    assert not timing_contacts(10, FACTS, lords, {"JU": 6, "SA": 7})["coincident"]
    assert not timing_contacts(10, FACTS, ["VE", "KE", "MO"], {"JU": 6, "SA": 8})["coincident"]
    assert timing_contacts(10, {}, lords, {"JU": 6, "SA": 8})["coincident"] is None


def test_window_clips_to_period_and_retrograde_reentry():
    start = datetime(2025, 1, 1, tzinfo=UTC)

    def at(day):
        return start + timedelta(days=day)

    pred = {
        "normalized_facts": FACTS,
        "transit_gate": {"planets": {"JU": {"house_from_lagna": 6}, "SA": {"house_from_lagna": 8}}},
    }
    periods = [
        {
            "md": "SA",
            "ad": "KE",
            "pd": "MO",
            "start_utc": at(-3).isoformat(),
            "end_utc_exclusive": at(8).isoformat(),
        }
    ]
    events = [
        Event("INGRESS", "JU", 0, at(2), house_from_lagna=7),
        Event("INGRESS", "JU", 0, at(6), house_from_lagna=6, retrograde_motion=True),
    ]
    windows = intersection_windows(
        10, pred, [{"vimshottari_periods": periods}], events, start, at(11)
    )
    assert [(w["start_utc"], w["end_utc_exclusive"]) for w in windows] == [
        (start.isoformat(), at(2).isoformat()),
        (at(6).isoformat(), at(8).isoformat()),
    ]


def test_event_replay_excludes_nearby_years_and_weights_people_equally():
    assert comparison_years(2000, {2019, 2022}) == [2025]
    pairs = [dict(subject_id="a", event=True, comparison=False)] * 3 + [
        dict(subject_id="b", event=False, comparison=True)
    ]
    assert paired_summary(pairs)["subject_mean_difference_pp"] == 0
    assert paired_summary(pairs) == paired_summary(pairs[::-1])


def test_api_audit_and_research_do_not_change_decisions(client):
    url = "/v1/kundali/predict?as_of_utc=2026-04-01T00:00:00Z"
    assert client.post(url + "&research_window_days=10", json=BIRTH).status_code == 422
    normal = client.post(url, json=BIRTH).json()
    result = client.post(
        url + "&include_evidence_audit=true&research_window_days=365", json=BIRTH
    ).json()
    audit = result.pop("evidence_audit")
    assert normal == result
    assert "research_contacts" not in normal
    assert "windows" in audit["research_contacts"]["promotion"]
    refs = {r["rule_id"] for r in audit["context_rules"]}
    assert {r["rule_id"] for r in normal["ranked_insights"]} == {
        r for r, v in audit["ranking_decisions"].items() if v == "SELECTED"
    }
    for event in normal["event_judgements"].values():
        assert set(event["context_rule_ids"]) <= refs
        assert "coincident" not in event and "windows" not in event
    assert result["event_judgements"]["property"]["houses"][0] == 4
    assert result["event_judgements"]["travel"]["concordance"]["status"] == "UNAVAILABLE"


@pytest.mark.parametrize("endpoint", ["/v1/kundali/ask", "/v1/decision/investigate"])
def test_no_career_fallback_for_family(client, endpoint):
    response = client.post(
        endpoint, json={**BIRTH, "question": "How are my family relationships with parents?"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["domain"] == "family" and data["natal_promise"] == {"status": "UNAVAILABLE"}
    assert data["confidence"]["interpretation_evidence"] is None
    assert data["event_judgement"]["domain_polarity"] is None
    assert data["event_judgement"]["sources"]


def test_promotion_and_business_use_different_evidence(client):
    assert classify_intent("पदोन्नति कब होगी?")["intent"] == "promotion"
    for question, house in [("When could I get promoted?", 10), ("Start a business?", 7)]:
        data = client.post("/v1/decision/investigate", json={**BIRTH, "question": question}).json()
        assert data["event_judgement"]["houses"][0] == house
        assert data["event_judgement"]["sources"]
        assert all(y["phase"] != "PAST" for y in data["timing_windows"])


def test_mudda_edges_and_missing_period_do_not_fall_back_to_natal_lord():
    from parashar.astrocore.varshaphal import active_mudda_lord
    from parashar.knowledge.specialist_engine import evaluate_connective_for_chart

    start = datetime(2026, 1, 1, tzinfo=UTC)
    periods = [
        dict(
            lord=lord,
            start_utc=(start + timedelta(i)).isoformat(),
            end_utc=(start + timedelta(i + 1)).isoformat(),
        )
        for i, lord in enumerate(["SU", "MO"])
    ]
    assert active_mudda_lord(periods, start) == "SU"
    assert active_mudda_lord(periods, start + timedelta(1)) == "MO"
    assert active_mudda_lord(periods, start + timedelta(2)) is None
    args = dict(
        asc_sign=1,
        moon_nakshatra_idx=1,
        moon_pada=1,
        moon_sign=1,
        md_lord="SA",
        ad_lord="JU",
        muntha_house=1,
    )
    assert not any(r["id"].startswith("VPH-") for r in evaluate_connective_for_chart(**args))
    rows = evaluate_connective_for_chart(**args, mudda_lord="MO")
    assert [r["id"] for r in rows if r["id"].startswith("VPH-")] == ["VPH-002"]


def test_annual_lookup_before_solar_return_and_event_specific_sources(client):
    from parashar.knowledge.specialist_engine import _published_connective_by_id

    result = client.post("/v1/kundali/predict?as_of_utc=2026-04-01T00:00:00Z", json=BIRTH).json()
    vp = result["varshaphal_summary"]
    assert vp["year"] == 2025
    assert vp["muntha_house"] == (vp["muntha_sign"] - vp["varsha_lagna_sign"]) % 12 + 1
    (annual,) = [r for r in result["connective_insights"] if r["id"].startswith("VPH-")]
    matrix = _published_connective_by_id()
    assert matrix[annual["id"]]["mudda_lord"] == vp["active_mudda_lord"]
    assert matrix[annual["id"]]["muntha_house"] == vp["muntha_house"]
    refs = result["event_references"]
    assert set(refs) == {
        rid for e in result["event_judgements"].values() for rid in e["connective_reference_ids"]
    }
    for event in result["event_judgements"].values():
        for rid in event["connective_reference_ids"]:
            row = matrix[rid]
            assert not row["draft"]
            assert refs[rid]["citation_status"] == row["citation_status"]
            if rid.startswith("BHAVS-"):
                assert row["house"] in event["houses"]
            if rid.startswith("GOCH-"):
                assert row["planet"] in event["karakas"]
                assert (
                    row["house_from_moon"]
                    == result["transit_gate"]["planets"][row["planet"]]["house_from_moon"]
                )


def test_matrix_attribute_coverage_and_missing_facts():
    from parashar.knowledge.specialist_engine import event_reference_ids

    for i in range(27):
        assert event_reference_ids("education", {}, {}, i + 1) == [f"NKAT-{10 * i + 8:03d}"]
        assert event_reference_ids("wealth", {}, {}, i + 1) == [f"NKAT-{10 * i + 7:03d}"]
    assert event_reference_ids("business", {7: 1}, {"SU": 1, "VE": None}, 1) == [
        "BHAVS-073",
        "GOCH-001",
    ]
    assert not event_reference_ids("education", {4: 0}, {"JU": None}, None)


def test_ask_matches_focal_evidence_and_summary(client):
    data = client.post(
        "/v1/kundali/ask", json={**BIRTH, "question": "Should I start a business?"}
    ).json()
    event = data["event_judgement"]
    chart = data["relevant_chart_factors"]
    assert chart["houses"] == event["houses"] and chart["houses"][0] == 7
    assert chart["primary_lord"] == event["focal_lord"]
    assert chart["score_scope"] == "career"
    assert "business" in data["summary"]["en"] and "व्यवसाय" in data["summary"]["hi"]
    assert data["summary"]["en"].startswith(event["summary"]["en"])


def test_recorded_offset_requires_consistent_utc():
    from validation_suite.replay_judgement import historical_offset

    subject = dict(
        birth_local="2000-01-01T12:00:00",
        timezone="UTC",
        expected_utc="2000-01-01T11:00:00Z",
        expected_utc_offset="+01:00",
    )
    assert historical_offset(subject) == 3600
    assert historical_offset(dict(subject, expected_utc="2000-01-01T12:00:00Z")) is None
    with pytest.raises(ValueError):
        historical_offset(dict(subject, expected_utc_offset="+02:00"))


def test_published_reference_reachability_across_event_plans():
    """Sweep independent lookup dimensions. These are possible IDs, not chart frequencies."""
    from collections import Counter

    from parashar.decision_intelligence.event_judgement import EVENT_DOMAINS
    from parashar.decision_intelligence.evidence_planner import plan_evidence
    from parashar.knowledge.specialist_engine import (
        evaluate_connective_for_chart,
        event_reference_ids,
    )

    general = set()
    events = set()
    order = ("SU", "MO", "MA", "ME", "JU", "VE", "SA", "RA", "KE")
    for i in range(108):
        sign = i % 12 + 1
        nak = i // 4 + 1
        general.update(
            row["id"]
            for row in evaluate_connective_for_chart(
                asc_sign=sign,
                moon_nakshatra_idx=nak,
                moon_pada=i % 4 + 1,
                moon_sign=1,
                md_lord=order[(i // 9) % 9],
                ad_lord=order[i % 9],
                ju_moon_house=sign,
                sa_moon_house=sign,
                muntha_house=i // 9 + 1,
                mudda_lord=order[i % 9],
            )
        )
        for intent, domain in EVENT_DOMAINS.items():
            plan = plan_evidence(intent, domain)
            events.update(
                event_reference_ids(
                    intent,
                    {h: (sign + h - 2) % 12 + 1 for h in plan["houses"]},
                    {p: sign for p in plan["karakas"] if p in ("JU", "SA", "SU", "ME", "VE", "MA")},
                    nak,
                )
            )
    assert len(general) == 507
    assert Counter(rid.split("-")[0] for rid in events - general) == {
        "BHAVS": 96,
        "NKAT": 54,
        "GOCH": 48,
    }
    assert len(events | general) == 705
