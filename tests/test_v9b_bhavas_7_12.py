"""Schema, coverage, bilingual, and safety validation for V9B (Bhavas 7-12 & House Lords 7-12)."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import pytest

ROOT = Path(__file__).resolve().parents[1]
CLASSICAL_DIR = ROOT / "src" / "parashar" / "knowledge" / "classical"
BHAVAS_DIR = CLASSICAL_DIR / "bhavas"
LORDS_DIR = CLASSICAL_DIR / "house_lords"

SUPPORTED_LOGIC_KEYS = {"all", "any", "not", "except", "unless", "if"}
SUPPORTED_LEAF_OPS = {"EQ", "NE", "IN", "NOT_IN", "IS", "BETWEEN", "EXISTS", "GT", "GTE", "LT", "LTE"}
SUPPORTED_ATTRIBUTES = {
    "SIGN",
    "HOUSE",
    "RELATIVE_HOUSE",
    "HOUSE_FROM_MOON",
    "HOUSE_FROM_MD",
    "HOUSE_FROM_AD",
    "DIGNITY",
    "COMBUST",
    "RETROGRADE",
    "STRENGTH",
    "STRENGTH_RATIO",
    "BALADI_AVASTHA",
    "SHADBALA",
    "NEECHA_BHANGA",
    "SIGN_LORD",
    "DISPOSITOR",
    "OWNS_HOUSE",
    "CONJUNCTION",
    "CONJUNCT_WITH_FUNCTIONAL_YOGAKARAKA",
    "ASPECTED_BY_BENEFIC",
    "ASPECTED_BY_MALEFIC",
    "BENEFIC_INFLUENCE",
    "EXCHANGE",
    "NAVAMSHA_SIGN",
    "ASHTAKAVARGA",
    "AVASTHA",
    "NATURAL_NATURE",
    "FUNCTIONAL_NATURE",
}

BHAVA_CHAPTERS = {7: 18, 8: 19, 9: 20, 10: 21, 11: 22, 12: 23}
LORD_VERSE_RANGES = {
    7: (73, 84),
    8: (85, 96),
    9: (97, 108),
    10: (109, 120),
    11: (121, 132),
    12: (133, 144),
}

UNSAFE_PATTERNS = [
    r"\bwill die\b",
    r"\bdeath will occur\b",
    r"\binstant death\b",
    r"\bgo to hell\b",
    r"\bpredecease him\b",
    r"\bdie within\b",
    r"\bdiagnosed with\b",
]


def _load(path: Path) -> dict[str, Any]:
    assert path.exists(), f"Missing expected V9B file: {path}"
    return json.loads(path.read_text(encoding="utf-8"))


def _validate_condition_tree(node: dict[str, Any]) -> None:
    assert isinstance(node, dict) and node, f"Invalid condition node: {node!r}"
    logic_keys = set(node.keys()) & SUPPORTED_LOGIC_KEYS
    if logic_keys:
        if "all" in node:
            assert isinstance(node["all"], list) and node["all"]
            for sub in node["all"]:
                _validate_condition_tree(sub)
        if "any" in node:
            assert isinstance(node["any"], list) and node["any"]
            for sub in node["any"]:
                _validate_condition_tree(sub)
        if "not" in node:
            _validate_condition_tree(node["not"])
        return

    assert "attribute" in node and node["attribute"] in SUPPORTED_ATTRIBUTES, (
        f"Unsupported attribute in condition: {node!r}"
    )
    assert "operator" in node and node["operator"] in SUPPORTED_LEAF_OPS, (
        f"Unsupported operator in condition: {node!r}"
    )
    assert "planet" in node and isinstance(node["planet"], str) and node["planet"]
    assert "value" in node


def _validate_file_schema(data: dict[str, Any], expected_domain_group: str, expected_module: str, expected_chapter: int) -> None:
    assert set(data.keys()) == {"meta", "clauses"}
    meta = data["meta"]
    assert meta["domain_group"] == expected_domain_group
    assert meta["module"] == expected_module
    assert meta["source"]["book"] == "Brihat Parashara Hora Shastra"
    assert meta["source"]["edition"] == "BPHS_SANTHANAM_S3_PDF"
    assert meta["source"]["chapter"] == expected_chapter
    assert meta["source"]["verse_start"] <= meta["source"]["verse_end"]

    seen_clause_ids: set[str] = set()
    seen_outcome_ids: set[str] = set()

    clauses = data["clauses"]
    assert isinstance(clauses, list) and len(clauses) > 0

    for clause in clauses:
        cid = clause["clause_id"]
        assert cid not in seen_clause_ids, f"Duplicate clause_id: {cid}"
        seen_clause_ids.add(cid)

        assert clause["source"]["chapter"] == expected_chapter
        assert clause["source"]["verse_start"] <= clause["source"]["verse_end"]
        assert clause["scope"] == "NATAL"
        assert clause["period"] == {"md": None, "ad": None, "pd": None}
        assert clause["expert_review_status"] == "NOT_REVIEWED"
        assert clause["scoring_eligibility"] is False
        assert clause["status"] == "YELLOW"
        assert isinstance(clause["ambiguities"], list)
        assert isinstance(clause["exceptions"], list)
        assert isinstance(clause["cancellations"], list)

        _validate_condition_tree(clause["conditions"])

        outcomes = clause["outcomes"]
        assert isinstance(outcomes, list) and len(outcomes) > 0
        for outcome in outcomes:
            oid = outcome["outcome_id"]
            assert oid not in seen_outcome_ids, f"Duplicate outcome_id: {oid}"
            seen_outcome_ids.add(oid)
            assert outcome["clause_id"] == cid
            assert isinstance(outcome["domain"], str) and outcome["domain"].strip()
            assert isinstance(outcome["event"], str) and outcome["event"].strip()
            assert outcome["direction"] in {"SUPPORT", "CAUTION"}
            assert isinstance(outcome["en"], str) and outcome["en"].strip()
            assert isinstance(outcome["hi"], str) and outcome["hi"].strip()
            assert outcome["expert_review_status"] == "NOT_REVIEWED"
            assert outcome["scoring_eligibility"] is False

            for pat in UNSAFE_PATTERNS:
                assert not re.search(pat, outcome["en"], flags=re.IGNORECASE), (
                    f"Unsafe deterministic wording {pat!r} in {oid}: {outcome['en']}"
                )


@pytest.mark.parametrize("house_num", range(7, 13))
def test_bhava_files_schema_and_safety(house_num: int) -> None:
    path = BHAVAS_DIR / f"bhava_{house_num:02d}.json"
    data = _load(path)
    _validate_file_schema(data, "BHAVAS", f"bhava_{house_num:02d}", BHAVA_CHAPTERS[house_num])
    assert len(data["clauses"]) >= 10
    for clause in data["clauses"]:
        assert clause["category"] == "BHAVA"
        assert clause["subject_house"] == house_num


@pytest.mark.parametrize("lord_num", range(7, 13))
def test_house_lord_files_schema_and_exact_12_placements(lord_num: int) -> None:
    path = LORDS_DIR / f"lord_{lord_num:02d}.json"
    data = _load(path)
    _validate_file_schema(data, "HOUSE_LORDS", f"lord_{lord_num:02d}", 24)

    v_start, v_end = LORD_VERSE_RANGES[lord_num]
    assert data["meta"]["source"]["verse_start"] == v_start
    assert data["meta"]["source"]["verse_end"] == v_end

    clauses = data["clauses"]
    assert len(clauses) == 12

    seen_houses: set[int] = set()
    expected_planet = f"LORD_{lord_num:02d}"
    for clause in clauses:
        assert clause["category"] == "HOUSE_LORD"
        assert clause["subject_planet"] == expected_planet
        cond = clause["conditions"]
        assert cond["planet"] == expected_planet
        assert cond["attribute"] == "HOUSE"
        assert cond["operator"] == "EQ"
        house_val = cond["value"]
        assert isinstance(house_val, int) and 1 <= house_val <= 12
        assert house_val not in seen_houses
        seen_houses.add(house_val)
        assert clause["subject_house"] == house_val
        assert clause["source"]["verse_start"] == v_start + house_val - 1
        assert clause["source"]["verse_end"] == v_start + house_val - 1

    assert seen_houses == set(range(1, 13))


def test_total_house_lord_coverage_6x12() -> None:
    covered: set[tuple[str, int]] = set()
    for lord_num in range(7, 13):
        data = _load(LORDS_DIR / f"lord_{lord_num:02d}.json")
        for clause in data["clauses"]:
            cond = clause["conditions"]
            covered.add((cond["planet"], cond["value"]))
    assert len(covered) == 72
