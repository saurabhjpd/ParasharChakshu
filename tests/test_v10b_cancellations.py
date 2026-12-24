"""Validation tests for V10B adverse yogas and cancellation classical knowledge."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import pytest

from parashar.knowledge.dasha_clause_evaluator import evaluate_clause

ROOT = Path(__file__).resolve().parents[1]
CLASSICAL_DIR = ROOT / "src" / "parashar" / "knowledge" / "classical"

EXPECTED_FILES: dict[Path, str] = {
    CLASSICAL_DIR / "yogas" / "daridra_yogas.json": "YOGAS",
    CLASSICAL_DIR / "cancellations" / "neecha_bhanga.json": "CANCELLATIONS",
    CLASSICAL_DIR / "cancellations" / "arishta_bhanga.json": "CANCELLATIONS",
    CLASSICAL_DIR / "cancellations" / "other_cancellations.json": "CANCELLATIONS",
}

FORBIDDEN_DETERMINISTIC_PATTERNS = [
    re.compile(r"\bwill die\b", re.I),
    re.compile(r"\binstant death\b", re.I),
    re.compile(r"\bimmediate death\b", re.I),
    re.compile(r"\bearly death\b", re.I),
    re.compile(r"\bwill live\s+(?:a|only|\d+)\b", re.I),
    re.compile(r"\bhundred[- ]year life\b", re.I),
    re.compile(r"\bdiagnosed with\b", re.I),
]


def _load(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _hydrate_for_eval(clause: dict[str, Any]) -> dict[str, Any]:
    src = clause["source"]
    return {
        **clause,
        "chapter": src["chapter"],
        "verse_start": src["verse_start"],
        "verse_end": src["verse_end"],
    }


def _find_clause(path: Path, clause_id: str) -> dict[str, Any]:
    for cl in _load(path)["clauses"]:
        if cl["clause_id"] == clause_id:
            return _hydrate_for_eval(cl)
    raise KeyError(f"Clause {clause_id} not found in {path}")


@pytest.mark.parametrize("path,expected_group", list(EXPECTED_FILES.items()))
def test_schema_and_safety_invariants(path: Path, expected_group: str) -> None:
    assert path.exists(), f"Missing generated file: {path}"
    data = _load(path)
    meta = data["meta"]
    assert meta["domain_group"] == expected_group
    assert isinstance(meta["module"], str) and meta["module"]
    src = meta["source"]
    assert src["book"] == "Brihat Parashara Hora Shastra"
    assert src["edition"] == "BPHS_SANTHANAM_S3_PDF"
    assert src["url"].startswith("https://")
    assert isinstance(src["chapter"], int)
    assert isinstance(src["verse_start"], int)
    assert isinstance(src["verse_end"], int)

    clauses = data["clauses"]
    assert len(clauses) >= 8
    seen_ids: set[str] = set()

    for cl in clauses:
        cid = cl["clause_id"]
        assert cid not in seen_ids, f"Duplicate clause_id: {cid}"
        seen_ids.add(cid)
        assert cl["parent_passage"]
        assert cl["scope"] == "NATAL"
        assert cl["period"] == {"md": None, "ad": None, "pd": None}
        assert cl["expert_review_status"] == "NOT_REVIEWED"
        assert cl["scoring_eligibility"] is False
        assert cl["status"] in {"RED", "ORANGE", "YELLOW", "BLUE", "GREEN"}
        assert isinstance(cl["source_notes"], str) and cl["source_notes"]
        assert cl["outcomes"], f"{cid} has no outcomes"

        if expected_group == "CANCELLATIONS":
            assert cl["category"] == "CANCELLATION"
            assert isinstance(cl["target_rule_or_condition"], str) and cl["target_rule_or_condition"]
            assert "affected_planet" in cl
            assert "affected_house" in cl
            if cl["affected_house"] is not None:
                assert 1 <= cl["affected_house"] <= 12
            assert cl["extent"] in {"PARTIAL", "FULL"}
            rem = cl["remaining_adverse_conditions"]
            assert isinstance(rem, list) and rem and all(isinstance(x, str) and x for x in rem)
        else:
            assert cl["category"] == "YOGA"

        for out in cl["outcomes"]:
            assert out["clause_id"] == cid
            assert out["outcome_id"].startswith(f"{cid}-O")
            assert out["expert_review_status"] == "NOT_REVIEWED"
            assert out["scoring_eligibility"] is False
            assert out["en"].strip(), f"{out['outcome_id']} empty EN"
            assert out["hi"].strip(), f"{out['outcome_id']} empty HI"
            for pat in FORBIDDEN_DETERMINISTIC_PATTERNS:
                assert not pat.search(out["en"]), (
                    f"Forbidden deterministic wording in {out['outcome_id']}: {out['en']}"
                )


def test_unique_clause_ids_across_all_v10b_files() -> None:
    all_ids: list[str] = []
    for path in EXPECTED_FILES:
        all_ids.extend(cl["clause_id"] for cl in _load(path)["clauses"])
    assert len(all_ids) == len(set(all_ids))


def test_eval_daridra_mars_saturn_2nd_and_mercury_exception() -> None:
    clause = _find_clause(CLASSICAL_DIR / "yogas" / "daridra_yogas.json", "V10B-DARIDRA-C13")
    # Lagna=1 (Aries): MA & SA in house 2 (Taurus), ME in house 5 (not aspecting 2nd) -> MATCH
    planets_match = [
        {"id": "MA", "sign": 2},
        {"id": "SA", "sign": 2},
        {"id": "ME", "sign": 5},
    ]
    res_match = evaluate_clause(clause, planets_match, lagna_sign=1)
    assert res_match["status"] == "MATCH"
    assert res_match["exception_applied"] is False
    assert res_match["scoring_eligibility"] is False

    # ME in house 8 (Scorpio) aspects 2nd house -> exception suppresses Daridra yoga
    planets_exc = [
        {"id": "MA", "sign": 2},
        {"id": "SA", "sign": 2},
        {"id": "ME", "sign": 8},
    ]
    res_exc = evaluate_clause(clause, planets_exc, lagna_sign=1)
    assert res_exc["status"] == "NO_MATCH"
    assert res_exc["exception_applied"] is True

    # Companion cancellation clause fires in the exact same Mercury-in-8th chart
    cancel = _find_clause(
        CLASSICAL_DIR / "cancellations" / "other_cancellations.json", "V10B-OTHER-CANCEL-C03"
    )
    res_cancel = evaluate_clause(cancel, planets_exc, lagna_sign=1)
    assert res_cancel["status"] == "MATCH"


def test_eval_daridra_sun_saturn_aspect_and_reversal() -> None:
    daridra = _find_clause(CLASSICAL_DIR / "yogas" / "daridra_yogas.json", "V10B-DARIDRA-C14")
    cancel = _find_clause(
        CLASSICAL_DIR / "cancellations" / "other_cancellations.json", "V10B-OTHER-CANCEL-C04"
    )
    # SU in 2nd (sign 2), SA in 8th (sign 8) -> SU is 7th from SA -> MATCH
    planets_afflicted = [{"id": "SU", "sign": 2}, {"id": "SA", "sign": 8}]
    assert evaluate_clause(daridra, planets_afflicted, lagna_sign=1)["status"] == "MATCH"
    assert evaluate_clause(cancel, planets_afflicted, lagna_sign=1)["status"] == "NO_MATCH"

    # SU in 2nd (sign 2), SA in 6th (sign 6) -> SU is 9th from SA (no full aspect) -> reversed
    planets_clear = [{"id": "SU", "sign": 2}, {"id": "SA", "sign": 6}]
    assert evaluate_clause(daridra, planets_clear, lagna_sign=1)["status"] == "NO_MATCH"
    assert evaluate_clause(cancel, planets_clear, lagna_sign=1)["status"] == "MATCH"


def test_eval_arishta_bhanga_rules() -> None:
    path = CLASSICAL_DIR / "cancellations" / "arishta_bhanga.json"
    c_kendra = _find_clause(path, "V10B-ARISHTA-B-C01")
    c_ju_strong = _find_clause(path, "V10B-ARISHTA-B-C02")
    c_libra_sun = _find_clause(path, "V10B-ARISHTA-B-C05")
    c_ma_ju = _find_clause(path, "V10B-ARISHTA-B-C06")

    assert (
        evaluate_clause(c_kendra, [{"id": "JU", "sign": 4}], lagna_sign=1)["status"] == "MATCH"
    )
    assert (
        evaluate_clause(
            c_ju_strong,
            [{"id": "JU", "sign": 1, "shadbala_rupas": 7.5}],
            lagna_sign=1,
        )["status"]
        == "MATCH"
    )
    assert (
        evaluate_clause(
            c_ju_strong,
            [{"id": "JU", "sign": 1, "shadbala_rupas": 4.0}],
            lagna_sign=1,
        )["status"]
        == "NO_MATCH"
    )
    # Libra Lagna (7): Sun in Virgo (6) is house 12 -> MATCH
    assert evaluate_clause(c_libra_sun, [{"id": "SU", "sign": 6}], lagna_sign=7)["status"] == "MATCH"
    assert evaluate_clause(c_libra_sun, [{"id": "SU", "sign": 6}], lagna_sign=1)["status"] == "NO_MATCH"
    # Jupiter in Aries (1) aspects Mars in Leo (5) via 5th aspect
    assert (
        evaluate_clause(c_ma_ju, [{"id": "JU", "sign": 1}, {"id": "MA", "sign": 5}], lagna_sign=1)[
            "status"
        ]
        == "MATCH"
    )


def test_eval_neecha_bhanga_all_seven_grahas() -> None:
    path = CLASSICAL_DIR / "cancellations" / "neecha_bhanga.json"
    debil_signs = {"SU": 7, "MO": 8, "MA": 4, "ME": 12, "JU": 10, "VE": 6, "SA": 1}
    for idx, (pid, sign) in enumerate(debil_signs.items(), start=1):
        cl = _find_clause(path, f"V10B-NB-C{idx:02d}")
        assert (
            evaluate_clause(cl, [{"id": pid, "sign": sign, "neecha_bhanga": True}])["status"]
            == "MATCH"
        )
        assert (
            evaluate_clause(cl, [{"id": pid, "sign": sign, "neecha_bhanga": False}])["status"]
            == "NO_MATCH"
        )


def test_eval_kemadruma_cancellations() -> None:
    path = CLASSICAL_DIR / "cancellations" / "other_cancellations.json"
    c_flank = _find_clause(path, "V10B-OTHER-CANCEL-C01")
    c_kendra = _find_clause(path, "V10B-OTHER-CANCEL-C02")

    # Jupiter in 2nd from Moon cancels Kemadruma
    planets_flank = [
        {"id": "MO", "sign": 1},
        {"id": "JU", "sign": 2},
        {"id": "MA", "sign": 6},
        {"id": "ME", "sign": 6},
        {"id": "VE", "sign": 6},
        {"id": "SA", "sign": 6},
    ]
    assert evaluate_clause(c_flank, planets_flank, lagna_sign=1)["status"] == "MATCH"

    # Mars in 4th from Lagna cancels via kendra even when not flanking Moon (in 1)
    planets_kendra = [
        {"id": "MO", "sign": 1},
        {"id": "MA", "sign": 4},
        {"id": "ME", "sign": 6},
        {"id": "JU", "sign": 6},
        {"id": "VE", "sign": 6},
        {"id": "SA", "sign": 6},
    ]
    assert evaluate_clause(c_flank, planets_kendra, lagna_sign=1)["status"] == "NO_MATCH"
    assert evaluate_clause(c_kendra, planets_kendra, lagna_sign=1)["status"] == "MATCH"
