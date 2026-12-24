"""Production chart and predicate regressions for the Sun reconstruction."""

from datetime import UTC, datetime, timedelta
from fractions import Fraction
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

from parashar.api.app import create_app
from parashar.astrocore.dasha import DashaResult, Period
from parashar.decision_intelligence.dasha_phala import judgement_planets
from parashar.knowledge.dasha_clause_evaluator import evaluate_condition


def test_sun_mars_live_pipeline(tmp_path):
    with TestClient(create_app(db_path=tmp_path / "chart.db")) as client:
        response = client.post(
            "/v1/kundali/predictive-matrix?as_of_utc=2015-11-03T00:00:00Z",
            json={
                "local": "1990-05-22T13:00:00",
                "latitude": 1.35,
                "longitude": 103.82,
                "zone": "Asia/Singapore",
            },
        )
        assert response.status_code == 200, response.text
        data = response.json()
    mat = data["matrix"]
    assert mat["active_period"] == {"md": "SU", "ad": "MA", "pd": "RA"}
    rows = mat["rows"]
    assert not any(
        r["rule_id"].startswith(("DRV-SU-", "DRV-PD-SU-", "BPHS-052-", "BPHS-047-SU-"))
        for r in rows
    )
    outcomes = {
        r["rule_id"]: r
        for r in rows
        if r.get("clause_id", "").startswith("SU-") and r["status"] == "MATCH"
    }
    assert any(r["clause_id"].startswith("SU-MD-") for r in outcomes.values())
    assert any(r["clause_id"] == "SU-MA-C01" for r in outcomes.values())
    domains = data["domain_judgements"]["domains"]
    for oid, r in outcomes.items():
        assert r["affects_score"] is False
        key = "supporting_evidence" if r["direction"] == "SUPPORT" else "opposing_evidence"
        if r["domains"] == ["general"]:
            assert all(oid not in d[key] for d in domains.values())
            continue
        assert oid in domains[r["domains"][0]][key]
    events = data["event_judgements_20"]["events"]
    active = {
        (key, e["outcome_id"])
        for key, event in events.items()
        for e in event["clause_event_evidence"]
        if e["clause_id"].startswith("SU-")
    }
    assert active == {(key, oid) for oid, r in outcomes.items() for key in r["event_keys"]}
    assert any(key == "financial_gain" for key, _ in active)
    assert all(e["affects_score"] is False for e in events.values())


@pytest.mark.parametrize(
    "day,phase,early",
    [
        (0, "START", True),
        (59, "START", True),
        (60, "START", False),
        (108, "MIDDLE", False),
        (216, "END", False),
    ],
)
def test_timing_conventions(day, phase, early):
    birth = datetime(2000, 1, 1, tzinfo=UTC)
    end = Fraction(324 * 86400)
    ad = Period(2, ("SU", "RA"), Fraction(0), end)
    md = Period(1, ("SU",), Fraction(0), end, (ad,))
    k = SimpleNamespace(
        dasha=DashaResult("SU", Fraction(6), Fraction(360), (md,)),
        birth_utc=birth,
        lagna={"sign": 1},
        planets=[{"id": "RA"}],
    )
    pred = {
        "as_of_utc": (birth + timedelta(days=day)).isoformat(),
        "dasha_convergence": {"vimshottari": ["SU", "RA", "RA"]},
    }
    p = judgement_planets(k, pred)[0]
    assert p["ad_phase"] == phase
    assert p["ad_first_two_months"] is early


@pytest.mark.parametrize(
    "lon,result",
    [(350, "NO_MATCH"), (170, "NO_MATCH"), (171, "MATCH"), (349, "MATCH"), (None, "UNKNOWN")],
)
def test_waning_wrap(lon, result):
    c = {"planet": "MO", "attribute": "WANING", "operator": "IS", "value": True}
    assert (
        evaluate_condition(c, [{"id": "SU", "longitude": 350}, {"id": "MO", "longitude": lon}])[
            "result"
        ]
        == result
    )


def test_sun_rahu_timing_live_pipeline(tmp_path):
    def phases(trace):
        if trace["calculation_source"] == "CONVENTION_TWO_TWELFTHS_OF_CONFIGURED_DASHA_YEAR":
            yield trace["actual"]
        for child in trace.get("children", ()):
            yield from phases(child)

    with TestClient(create_app(db_path=tmp_path / "chart.db")) as client:
        for date, expected in [
            ("2016-03-01", "FIRST_TWO_MONTHS"),
            ("2016-06-01", "AFTER_TWO_MONTHS"),
        ]:
            response = client.post(
                f"/v1/kundali/predictive-matrix?as_of_utc={date}T00:00:00Z",
                json={
                    "local": "1990-05-22T13:00:00",
                    "latitude": 1.35,
                    "longitude": 103.82,
                    "zone": "Asia/Singapore",
                },
            )
            assert response.status_code == 200, response.text
            matrix = response.json()["matrix"]
            assert matrix["active_period"]["ad"] == "RA"
            observed = {
                phase
                for row in matrix["rows"]
                if row.get("clause_id", "").startswith("SU-RA-")
                for phase in phases(row["evaluation_trace"])
            }
            assert observed == {expected}
