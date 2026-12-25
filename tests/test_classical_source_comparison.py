"""Synthetic regression checks. No source text or personal charts required."""

import runpy
from pathlib import Path

import pytest

module = runpy.run_path(str(Path(__file__).parents[1] / "scripts" / "compare_classical_sources.py"))
facts, compare, check = (module[key] for key in ("facts", "compare", "check"))


@pytest.mark.parametrize("lagna", range(1, 13))
def test_relative_house_and_full_aspect(lagna):
    values = facts(
        {
            "lagna": lagna,
            "planets": [{"id": "RA", "sign": 12}, {"id": "JU", "sign": 1}, {"id": "SU", "sign": 5}],
        }
    )
    assert values["JU.from_RA"] == 2
    assert values["JU.house"] == (1 - lagna) % 12 + 1
    assert values["SU.benefic_aspect"] is True
    assert values["SU.benefic"] is None
    assert values.get("JU.strong") is None


def test_boundary_and_incomplete_chart():
    chart = {
        "planets": [{"id": "JU", "sign": 3, "required_shadbala_rupas": 6.5, "shadbala_rupas": 6.5}]
    }
    data = facts(chart)
    assert data["JU.strong"] is True
    assert data["JU.enemy"] is True
    assert data["JU.house"] is None
    assert check({"all": [{"JU.strong": [True]}, {"JU.house": [1]}]}, data) is None
    assert check({"any": [{"JU.strong": [True]}, {"JU.house": [1]}]}, data) is True
    assert check({"JU.strong": [1]}, data) is False


def test_unmapped_rows_and_score_lock():
    chart = {
        "planets": [],
        "period": {"md": "RA"},
        "bphs": [
            {},
            {"event_keys": None},
            {"rule_id": "x", "event_keys": ["other"], "direction": "CAUTION"},
            {"rule_id": "y", "event_keys": ["example"], "direction": "CAUTION"},
        ],
    }
    rule = {
        "id": "sample",
        "source": {},
        "when": {"md": ["RA"]},
        "direction": "SUPPORT",
        "event": "example",
        "production_enabled": False,
        "scoring_eligibility": False,
    }
    result = compare(chart, [rule])
    assert result["affects_score"] is False
    assert result["rows"][0]["bphs"] == [{"id": "y", "relation": "OPPOSED"}]
    for key in ("production_enabled", "scoring_eligibility"):
        with pytest.raises(ValueError):
            compare(chart, [dict(rule, **{key: True})])
