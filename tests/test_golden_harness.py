"""Historical validation harness: schema, metric math, end-to-end synthetic smoke run."""

from __future__ import annotations

import copy
import json
import shutil
from pathlib import Path
from typing import Any

import pytest

from parashar.timeephem.ephemeris import SkyfieldEphemeris
from parashar.validation import cases as case_mod
from parashar.validation.cases import scoring_eligibility, validate_case
from parashar.validation.harness import (
    INSUFFICIENT,
    NOT_PUBLISHED_SYNTHETIC,
    audit_manifest,
    main,
    render_markdown,
    run_harness,
)
from parashar.validation.metrics import (
    brier_score,
    expected_calibration_error,
    reliability_table,
    wilson_ci,
)

ROOT = Path("tests/golden/historical_jyotish_v1")
SCHEMA = json.loads((ROOT / "schema" / "case.schema.json").read_text(encoding="utf-8"))
SYN_DIR = ROOT / "synthetic"


def _synthetic(name: str = "SYN-001") -> dict[str, Any]:
    data: dict[str, Any] = json.loads((SYN_DIR / f"{name}.json").read_text(encoding="utf-8"))
    return data


def _real_like(rating: str = "AA") -> dict[str, Any]:
    """A structurally real case. Placeholder text only; it is never written to the repo."""
    c = copy.deepcopy(_synthetic())
    c.pop("synthetic_rule")
    c.update(
        {
            "case_id": "TEST-REAL-SHAPE",
            "synthetic": False,
            "rodden_rating": rating,
            "source": {
                "citation": "Placeholder citation for schema test",
                "url": "https://example.invalid/placeholder",
                "data_collector": "Placeholder collector",
                "accessed_on": "2026-01-01",
            },
            "consent": {
                "basis": "PUBLIC_FIGURE_PUBLISHED_DATA",
                "note": "Placeholder note for schema test only.",
            },
        }
    )
    return c


@pytest.fixture(scope="module")
def eph() -> SkyfieldEphemeris:
    return SkyfieldEphemeris()


# ---------------------------------------------------------------- schema


def test_schema_file_matches_python_validator_constants() -> None:
    props = SCHEMA["properties"]
    assert tuple(SCHEMA["required"]) == case_mod.REQUIRED_TOP
    assert tuple(props["rodden_rating"]["enum"]) == case_mod.RODDEN_RATINGS
    assert tuple(props["consent"]["properties"]["basis"]["enum"]) == case_mod.CONSENT_BASES
    ev = props["events"]["items"]
    assert tuple(ev["required"]) == case_mod.EVENT_REQUIRED
    assert tuple(ev["properties"]["domain"]["enum"]) == case_mod.EVENT_DOMAINS
    assert tuple(ev["properties"]["date_precision"]["enum"]) == case_mod.DATE_PRECISIONS
    assert tuple(props["birth"]["required"]) == case_mod.BIRTH_REQUIRED


def test_all_synthetic_cases_valid_and_flagged() -> None:
    files = sorted(SYN_DIR.glob("*.json"))
    assert len(files) >= 6
    for p in files:
        c = json.loads(p.read_text(encoding="utf-8"))
        assert validate_case(c) == [], p
        assert c["synthetic"] is True
        assert c["rodden_rating"] == "SYNTHETIC_UNRATED"
        assert scoring_eligibility(c).track == "SYNTHETIC_SMOKE"


def test_real_case_set_ships_empty() -> None:
    assert list((ROOT / "cases").glob("*.json")) == []


def test_good_real_shaped_case_aa_and_a_scored() -> None:
    for rating in ("AA", "A"):
        c = _real_like(rating)
        assert validate_case(c) == []
        el = scoring_eligibility(c)
        assert el.scored and el.track == "PUBLISHED"


@pytest.mark.parametrize("rating", ["B", "C", "DD", "X", "XX"])
def test_low_rodden_rating_rejected_with_reason(rating: str) -> None:
    c = _real_like(rating)
    assert validate_case(c) == []
    el = scoring_eligibility(c)
    assert not el.scored
    assert el.track == "REJECTED"
    assert f"RODDEN_RATING_{rating}_NOT_SCORED" in el.reason


def _mutate(path: list[Any], value: Any, delete: bool = False) -> list[str]:
    c = _real_like()
    tgt: Any = c
    for k in path[:-1]:
        tgt = tgt[k]
    if delete:
        del tgt[path[-1]]
    else:
        tgt[path[-1]] = value
    return validate_case(c)


@pytest.mark.parametrize(
    ("path", "value", "delete", "needle"),
    [
        (["source"], None, True, "source: required"),
        (["source", "url"], None, True, "source.url: required for real cases"),
        (["rodden_rating"], "Z", False, "rodden_rating"),
        (["rodden_rating"], "SYNTHETIC_UNRATED", False, "only allowed when synthetic"),
        (["consent", "basis"], "SYNTHETIC", False, "consent.basis"),
        (["birth", "latitude"], 95.0, False, "birth.latitude"),
        (["birth", "zone"], "Mars/Olympus", False, "birth.zone"),
        (["birth", "local_time"], "1990-01-01 10:00+05:30", False, "birth.local_time"),
        (["birth", "time_uncertainty_minutes"], -1, False, "time_uncertainty"),
        (["events"], [], False, "events: non-empty"),
        (["events", 0, "domain"], "lottery", False, "events[0].domain"),
        (["events", 0, "date"], "2001-13", False, "events[0].date"),
        (["events", 0, "date"], "20", False, "does not match precision"),
        (["events", 0, "date"], "1800-01", False, "before birth"),
        (["events", 0, "source"], {}, False, "events[0].source.citation"),
        (["events_complete_through"], "1900-01-01", False, "events_complete_through"),
        (["extra"], 1, False, "unknown field"),
    ],
)
def test_bad_cases_rejected(path: list[Any], value: Any, delete: bool, needle: str) -> None:
    errs = _mutate(path, value, delete)
    assert any(needle in e for e in errs), errs


def test_synthetic_cannot_claim_real_rating() -> None:
    c = _synthetic()
    c["rodden_rating"] = "AA"
    assert any("synthetic cases must use SYNTHETIC_UNRATED" in e for e in validate_case(c))


# ---------------------------------------------------------------- metrics


def test_wilson_ci_known_values() -> None:
    lo, hi = wilson_ci(8, 10)
    assert lo == pytest.approx(0.4902, abs=1e-4)
    assert hi == pytest.approx(0.9433, abs=1e-4)
    lo, hi = wilson_ci(0, 10)
    assert lo == 0.0
    assert hi == pytest.approx(0.2775, abs=1e-4)
    assert wilson_ci(0, 0) == (0.0, 0.0)
    with pytest.raises(ValueError):
        wilson_ci(11, 10)


def test_brier_and_ece_known_values() -> None:
    probs = [0.9, 0.9, 0.1, 0.1]
    ys = [1.0, 0.0, 0.0, 0.0]
    assert brier_score(probs, ys) == pytest.approx((0.01 + 0.81 + 0.01 + 0.01) / 4)
    # bins: [0.1,0.2): mean 0.1, obs 0 -> 0.1 ; [0.9,1.0]: mean 0.9, obs 0.5 -> 0.4
    assert expected_calibration_error(probs, ys) == pytest.approx(0.5 * 0.1 + 0.5 * 0.4)
    table = reliability_table(probs, ys)
    assert len(table) == 10
    assert table[9]["n"] == 2 and table[9]["observed_rate"] == 0.5
    assert table[1]["n"] == 2 and table[1]["observed_rate"] == 0.0
    assert reliability_table([1.0], [1.0])[9]["n"] == 1
    assert brier_score([], []) is None
    assert expected_calibration_error([], []) is None
    assert expected_calibration_error([0.3, 0.7], [0.3, 0.7]) == pytest.approx(0.0)


# ---------------------------------------------------------------- harness


def test_manifest_missing_fixtures_reported_not_passed() -> None:
    audit = audit_manifest(Path("tests/golden/manifest.json"))
    assert audit["charts_total"] == 30
    for row in audit["charts"]:
        if not (Path("tests/golden") / row["fixture_ref"]).is_file():
            assert row["fixture_status"] == "MISSING"
            assert row["scorable"] is False
    assert audit["status"] == "INCOMPLETE"
    assert audit_manifest(Path("tests/golden/nope.json"))["status"] == "MISSING"


def test_harness_end_to_end_synthetic_excluded_from_published(
    eph: SkyfieldEphemeris, tmp_path: Path
) -> None:
    syn = tmp_path / "syn"
    real = tmp_path / "real"
    syn.mkdir()
    real.mkdir()
    for name in ("SYN-001", "SYN-002"):
        shutil.copy(SYN_DIR / f"{name}.json", syn / f"{name}.json")
    (real / "b_rated.json").write_text(json.dumps(_real_like("B")), encoding="utf-8")
    bad = _real_like()
    bad["birth"]["latitude"] = 123
    (real / "bad.json").write_text(json.dumps(bad), encoding="utf-8")
    (real / "broken.json").write_text("{not json", encoding="utf-8")

    rep = run_harness(
        [real, syn], eph, with_sensitivity=True, manifest_path=Path("tests/golden/manifest.json")
    )
    reasons = " ".join(r["reason"] for r in rep["rejected"])
    assert "RODDEN_RATING_B_NOT_SCORED" in reasons
    assert "SCHEMA_INVALID" in reasons
    assert "JSON_PARSE_ERROR" in reasons

    pub = rep["tracks"]["PUBLISHED"]
    assert pub["n_cases"] == 0 and pub["case_ids"] == []
    assert rep["published_hit_rate"] == INSUFFICIENT
    for dom, m in pub["domains"].items():
        assert m["n_events"] == 0, dom
        assert m["status"] in (INSUFFICIENT, "NO_ENGINE_DOMAIN")

    smoke = rep["tracks"]["SYNTHETIC_SMOKE"]
    assert smoke["case_ids"] == ["SYN-001", "SYN-002"]
    ov = smoke["overall"]
    assert ov["published_hit_rate"] == NOT_PUBLISHED_SYNTHETIC
    assert ov["n_events"] == 10  # 5 engine-mapped domains x 2 cases
    assert 0.0 <= ov["hit_rate"] <= 1.0
    lo, hi = ov["hit_rate_wilson95"]
    assert lo <= ov["hit_rate"] <= hi
    assert ov["baseline_used"] == "age_shuffle"
    assert ov["brier"] is not None and ov["ece"] is not None
    assert smoke["domains"]["children"]["status"] == "NO_ENGINE_DOMAIN"
    sens = smoke["birth_time_sensitivity"]
    assert set(sens) == {"career", "marriage", "health", "education", "finance"}
    assert all(s["n_events"] == 2 for s in sens.values())
    assert rep["manifest_audit"]["fixtures_missing"] >= 1

    md = render_markdown(rep)
    assert "Published overall hit rate: INSUFFICIENT_DATA" in md
    assert "Synthetic smoke track (NOT real data, never published)" in md


def test_published_requires_30_cases_per_domain(eph: SkyfieldEphemeris, tmp_path: Path) -> None:
    """An AA case is scored on the published track but still prints INSUFFICIENT_DATA."""
    real = tmp_path / "real"
    real.mkdir()
    c = _real_like("AA")
    c["case_id"] = "TEST-AA-ONE"
    (real / "aa.json").write_text(json.dumps(c), encoding="utf-8")
    out = tmp_path / "r.json"
    assert main(["--cases", str(real), "--out", str(out), "--no-sensitivity"]) == 0
    rep = json.loads(out.read_text(encoding="utf-8"))
    pub = rep["tracks"]["PUBLISHED"]
    assert pub["case_ids"] == ["TEST-AA-ONE"]
    assert pub["domains"]["career"]["n_events"] == 1
    assert pub["domains"]["career"]["published_hit_rate"] == INSUFFICIENT
    assert rep["published_hit_rate"] == INSUFFICIENT
    assert out.with_suffix(".md").is_file()
