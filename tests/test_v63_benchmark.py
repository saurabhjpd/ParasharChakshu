import pytest

from parashar.decision_intelligence.v63_features import research_event_scores
from parashar.knowledge.v45_chart_facts import evaluate_release_from_postgres
from scripts.v63.benchmark import MARRIAGE, evidence_rows, pilot, read_windows


def test_negative_needs_ordinal_evidence_and_eligible_calendar_year():
    subject = ("sample", MARRIAGE)
    observations = {subject: {"year": 2000, "birth_year": 1977, "check": "DATE_PRESENT"}}
    row = {
        "case_id": "sample",
        "event_code": MARRIAGE,
        "year": 1999,
        "positive_year": 2000,
        "outcome": "NO_EVENT",
        "review_status": "PENDING",
        "scoring_eligible": False,
        "source_url": "https://example.org/source",
        "supporting_evidence": "first marriage",
        "rationale": "First marriage occurred later",
    }
    assert len(evidence_rows([row], [], observations)) == 1
    for change in (
        {"year": 1997},
        {"supporting_evidence": ""},
        {"scoring_eligible": True},
        {"outcome": "UNKNOWN"},
    ):
        with pytest.raises(ValueError):
            evidence_rows([{**row, **change}], [], observations)
    with pytest.raises(ValueError):
        evidence_rows([row, row], [], observations)
    observations[subject]["birth_year"] = 1981
    with pytest.raises(ValueError):
        evidence_rows([row], [], observations)


def test_confusion_abstention_and_pair_completeness():
    a = {
        "case_id": "x",
        "event_code": MARRIAGE,
        "positive": 1,
        "v61": 1,
        "json_score": 0.5,
        "postgres_score": 0.5,
    }
    b = {**a, "positive": 0, "v61": None, "json_score": 0.1, "postgres_score": 0.1}
    res = pilot([a, b])["models"]
    assert res["postgres"]["tn"] == res["postgres"]["tp"] == 1
    assert res["v61"]["coverage"] == 0.5 and res["v61"]["tn"] == 0
    with pytest.raises(ValueError):
        pilot([a])
    with pytest.raises(ValueError):
        pilot([a, a])


def test_incomplete_and_duplicate_years(tmp_path):
    f = tmp_path / "window"
    f.write_text('{"case_id":"a","year":2000,"counts":{"MATCH":2892}}\n')
    with pytest.raises(ValueError):
        read_windows(f, {("a", 2000), ("a", 1999)})
    f.write_text(f.read_text() * 2)
    with pytest.raises(ValueError):
        read_windows(f, {("a", 2000)})


def test_score_metadata_and_release_safety():
    result = research_event_scores({"matched": [{"rule_id": "PH-10-14-R01"}], "unresolved": {}})
    assert result[MARRIAGE]["timing_score"] == 1
    assert result[MARRIAGE]["probability"] is None
    assert result["PUBLIC_OFFICE_APPOINTMENT"]["status"] == "UNSUPPORTED"
    assert not any(r["affects_score"] for r in result.values())
    with pytest.raises(ValueError, match="Mismatched"):
        evaluate_release_from_postgres(
            "invalid", {}, batch=type("Fake", (), {"release_code": "different"})()
        )
