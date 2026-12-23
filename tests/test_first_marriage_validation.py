"""Regression tests for the locked pilot and the decision to withhold unsupported timing."""

import csv
import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from parashar.api.app import create_app
from parashar.decision_intelligence.intent_classifier import classify_intent
from validation_suite.first_marriage.evaluate import evaluate, performance, summary
from validation_suite.first_marriage.freeze import ROOT, births, features, methods, ranks


def test_ties_get_midrank_and_fractional_top_three_credit():
    assert ranks([4, 2, 2, 1]) == [6, 3, 3, 0]
    assert performance([3, 2, 1, 1], 2) == pytest.approx((1 / 6, 1 / 2))
    assert performance([0] * 23, 1) == pytest.approx((0.5, 3 / 23))
    data = methods([[0, 0, 0] for _ in range(23)])
    assert data["age"].index(max(data["age"])) == 10
    assert ranks(data["age"]) == ranks(data["combined"])


def test_no_multiple_votes_for_same_planet_at_one_level():
    pred = {
        "normalized_facts": {
            "house.7.lord": "VE",
            "karaka.dk.graha": "VE",
            "house.7.rashi_occupants": ["VE", "MO"],
        },
        "dasha_convergence": {"vimshottari": ["VE", "SA", "SU"]},
        "transit_gate": {"planets": {"JU": {"house_from_lagna": 3}, "SA": {"house_from_lagna": 7}}},
        "domains": [{"domain": "relationships", "timing_activation_score": 49.1}],
    }
    assert features(pred) == (491, 1, 2)
    pred["dasha_convergence"]["vimshottari"].pop()
    with pytest.raises(ValueError):
        features(pred)


def test_pilot_is_reproducible_and_every_person_accounted_for(tmp_path: Path):
    reported = json.loads((ROOT / "results.json").read_text())
    result = evaluate(ROOT / "frozen.json", ROOT / "outcomes.csv")
    assert result == reported
    assert result["decision"] == "REJECT"
    assert result["scored"] + len(result["excluded_outcomes"]) == len(births()) == 19
    # A partial or duplicated label set must never silently change the cohort.
    rows = (ROOT / "outcomes.csv").read_text().splitlines()
    for bad in (rows[:-1], [*rows, rows[1]]):
        path = tmp_path / "partial.csv"
        path.write_text("\n".join(bad))
        with pytest.raises(ValueError, match="Exactly one"):
            evaluate(ROOT / "frozen.json", path)
    with (ROOT / "births.csv").open() as f:
        assert all("year" not in row for row in csv.DictReader(f))


def test_even_a_passing_pilot_requires_replication():
    rows = [{"age": (0.1, 0), "combined": (0.9, 1)}] * 10
    assert summary(rows)["decision"] == "REPLICATION_ONLY"
    assert summary([{"age": (0.1, 1), "combined": (0.9, 0)}] * 10)["decision"] == "REJECT"


@pytest.mark.parametrize(
    "question",
    [
        "When are partnership or marriage windows strongest?",
        "विवाह और साझेदारी के योग कब प्रबल हैं?",
        "When will I marry?",
        "Meri shaadi kab hogi?",
        "What year will I get married?",
        "मेरी शादी किस साल होगी?",
        "Will I marry in 2028?",
    ],
)
def test_marriage_year_routing(question):
    assert classify_intent(question)["intent"] == "marriage_timing"
    assert (
        classify_intent("I've been married for five years. How is my relationship?")["intent"]
        == "relationships"
    )
    assert classify_intent("How is my relationship?")["intent"] == "relationships"
    assert classify_intent("When will my career change?")["intent"] == "career_change"


def test_decision_endpoints_keep_context_but_withhold_wedding_years(tmp_path):
    birth = dict(
        local="1990-05-15T10:30:00", latitude=28.6139, longitude=77.2090, zone="Asia/Kolkata"
    )
    with TestClient(create_app(db_path=tmp_path / "validation.db")) as client:
        for endpoint, payload, lang in [
            (
                "/v1/kundali/ask",
                {**birth, "question": "When are partnership or marriage windows strongest?"},
                "en",
            ),
            (
                "/v1/decision/investigate",
                {**birth, "question": "विवाह और साझेदारी के योग कब प्रबल हैं?"},
                "hi",
            ),
            ("/v1/decision/chat", {"birth": birth, "message": "When will I get married?"}, "en"),
        ]:
            response = client.post(endpoint, json={**payload, "lang": lang})
            assert response.status_code == 200
            data = response.json()
            brief = data.get("brief", data)
            event = brief["event_judgement"]
            assert event["timing_assessment"]["status"] == "WITHHELD"
            assert event["sources"] and event["houses"][0] == 7
            assert not brief["timing_windows"]
            assert "विवाह का वर्ष" in brief["summary"]["hi"]
            assert "wedding year" in brief["summary"]["en"]
            if "formatted" in brief:
                assert not brief["formatted"]["timing_windows"]
            if "reply" in data:
                assert data["reply"] == brief["summary"][lang]
        response = client.post(
            "/v1/kundali/ask",
            json={**birth, "question": "When will I marry?", "birth_time_interval_minutes": 120},
        )
        brief = response.json()
        assert brief["event_judgement"]["status"] == "LAGNA_UNSTABLE"
        assert not brief["timing_windows"] and "rising sign" in brief["summary"]["en"]
