import json

import pytest

from scripts.v63.metrics import evaluate


def rows():
    return [
        {
            "case_id": str(i),
            "group_id": str(i // 2),
            "event_code": "M",
            "positive": v,
            "year": 1980 + v,
            "age": 23 + i + v,
            "json_score": 0.4,
            "postgres_score": 0.4,
            "v61_features": {"support": v},
        }
        for i in range(30)
        for v in (0, 1)
    ]


def test_grouped():
    data = rows()
    result = evaluate(data)["M"]
    assert result == evaluate(data[::-1])["M"]
    assert result["folds"] == 5 and result["groups"] == 15
    assert result["models"]["json"]["ties"] == 30
    assert result["models"]["postgres"]["paired_concordance"] == 0.5
    assert result["models"]["age_postgres_v61"]["higher"] == 30
    assert result["one_sided_time_design"] and result["accuracy"] is None
    json.dumps(result, allow_nan=False)


def test_small():
    result = evaluate(rows()[:4])["M"]
    assert result["folds"] == 0
    assert result["models"]["json"]["group_bootstrap_95"] is None


@pytest.mark.parametrize(
    "change", [{"group_id": "other"}, {"year": 1980}, {"positive": 0}, {"json_score": float("nan")}]
)
def test_bad_pair(change):
    data = rows()
    data[1].update(change)
    with pytest.raises(ValueError):
        evaluate(data)


def test_duplicates_and_leakage():
    data = rows()
    for invalid in (data[:-1], data + data[:2]):
        with pytest.raises(ValueError):
            evaluate(invalid)
    for r in data:
        r["v61_features"]["event_year"] = 1990
    with pytest.raises(ValueError):
        evaluate(data)
