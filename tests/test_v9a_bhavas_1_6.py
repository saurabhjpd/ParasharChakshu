"""Schema, coverage, bilingual, and safety validation for V9A (Bhavas 1-6 & House Lords 1-6)."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import pytest

ROOT = Path(__file__).resolve().parent.parent
CLASSICAL_DIR = ROOT / "src" / "parashar" / "knowledge" / "classical"
BHAVA_DIR = CLASSICAL_DIR / "bhavas"
LORD_DIR = CLASSICAL_DIR / "house_lords"

BHAVA_CHAPTERS = {1: 12, 2: 13, 3: 14, 4: 15, 5: 16, 6: 17}

LOGICAL_KEYS = {"all", "any", "not", "except", "unless", "if", "then", "else"}
LEAF_OPERATORS = {
    "EQ", "NE", "IN", "NOT_IN", "IS", "BETWEEN", "EXISTS", "GT", "GTE", "LT", "LTE"
}
SUPPORTED_ATTRIBUTES = {
    "SIGN", "HOUSE", "RELATIVE_HOUSE", "HOUSE_FROM_MOON", "HOUSE_FROM_MD",
    "HOUSE_FROM_AD", "DIGNITY", "COMBUST", "RETROGRADE", "STRENGTH", "SHADBALA",
    "NEECHA_BHANGA", "SIGN_LORD", "DISPOSITOR", "OWNS_HOUSE", "CONJUNCTION",
    "CONJUNCT_WITH_FUNCTIONAL_YOGAKARAKA", "ASPECTED_BY_BENEFIC",
    "ASPECTED_BY_MALEFIC", "BENEFIC_INFLUENCE", "EXCHANGE", "NAVAMSHA_SIGN",
    "ASHTAKAVARGA", "AVASTHA", "NATURAL_NATURE", "FUNCTIONAL_NATURE",
}
REQUIRED_CLAUSE_KEYS = {
    "clause_id", "parent_passage", "source", "category", "period", "scope",
    "subject_house", "subject_planet", "reference_frame", "unconditional",
    "conditions", "exceptions", "cancellations", "outcomes", "source_notes",
    "ambiguities", "expert_review_status", "scoring_eligibility", "status",
}
REQUIRED_OUTCOME_KEYS = {
    "outcome_id", "clause_id", "domain", "event", "event_keys", "direction",
    "en", "hi", "expert_review_status", "scoring_eligibility",
}
DEVANAGARI_RE = re.compile(r"[\u0900-\u097F]")
UNSAFE_EN_RE = re.compile(
    r"\b(will die|die at|will lose his child|no offspring|leprosy|consumption|small-pox|mutilation|will be dumb)\b",
    re.IGNORECASE,
)


def _load(path: Path) -> dict[str, Any]:
    assert path.exists(), f"Missing file: {path}"
    return json.loads(path.read_text(encoding="utf-8"))


def _walk_leaves(node: Any) -> list[dict[str, Any]]:
    if isinstance(node, list):
        out: list[dict[str, Any]] = []
        for item in node:
            out.extend(_walk_leaves(item))
        return out
    if not isinstance(node, dict):
        return []
    if "attribute" in node and "operator" in node:
        return [node]
    out = []
    for k, v in node.items():
        if k in LOGICAL_KEYS:
            out.extend(_walk_leaves(v))
        else:
            raise AssertionError(f"Unsupported logical condition key: {k}")
    return out


def _all_files() -> list[tuple[Path, str, int]]:
    files: list[tuple[Path, str, int]] = []
    for h in range(1, 7):
        files.append((BHAVA_DIR / f"bhava_{h:02d}.json", "BHAVAS", h))
        files.append((LORD_DIR / f"lord_{h:02d}.json", "HOUSE_LORDS", h))
    return files


@pytest.mark.parametrize("house", range(1, 7))
def test_bhava_files_schema_and_chapters(house: int) -> None:
    data = _load(BHAVA_DIR / f"bhava_{house:02d}.json")
    assert set(data.keys()) == {"meta", "clauses"}
    meta = data["meta"]
    assert meta["domain_group"] == "BHAVAS"
    assert meta["module"] == f"bhava_{house:02d}"
    assert meta["source"]["chapter"] == BHAVA_CHAPTERS[house]
    assert meta["source"]["edition"] == "BPHS_SANTHANAM_S3_PDF"
    assert len(data["clauses"]) >= 5

    for cl in data["clauses"]:
        assert REQUIRED_CLAUSE_KEYS.issubset(cl.keys())
        assert cl["category"] == "BHAVA"
        assert cl["scope"] == "NATAL"
        assert cl["period"] == {"md": None, "ad": None, "pd": None}
        assert cl["subject_house"] == house
        assert cl["source"]["chapter"] == BHAVA_CHAPTERS[house]
        assert cl["expert_review_status"] == "NOT_REVIEWED"
        assert cl["scoring_eligibility"] is False
        leaves = _walk_leaves(cl["conditions"])
        assert len(leaves) >= 1
        for leaf in leaves:
            assert leaf["attribute"] in SUPPORTED_ATTRIBUTES
            assert leaf["operator"] in LEAF_OPERATORS


def test_house_lords_exact_6x12_coverage() -> None:
    seen_pairs: set[tuple[str, int]] = set()
    total_clauses = 0

    for lord in range(1, 7):
        lord_code = f"LORD_{lord:02d}"
        data = _load(LORD_DIR / f"lord_{lord:02d}.json")
        assert set(data.keys()) == {"meta", "clauses"}
        meta = data["meta"]
        assert meta["domain_group"] == "HOUSE_LORDS"
        assert meta["module"] == f"lord_{lord:02d}"
        assert meta["source"]["chapter"] == 24
        expected_v_start = (lord - 1) * 12 + 1
        expected_v_end = lord * 12
        assert meta["source"]["verse_start"] == expected_v_start
        assert meta["source"]["verse_end"] == expected_v_end
        assert len(data["clauses"]) == 12

        for cl in data["clauses"]:
            total_clauses += 1
            assert REQUIRED_CLAUSE_KEYS.issubset(cl.keys())
            assert cl["category"] == "HOUSE_LORD"
            assert cl["scope"] == "NATAL"
            assert cl["period"] == {"md": None, "ad": None, "pd": None}
            assert cl["subject_planet"] == lord_code
            assert cl["source"]["chapter"] == 24
            assert expected_v_start <= cl["source"]["verse_start"] <= expected_v_end
            assert cl["expert_review_status"] == "NOT_REVIEWED"
            assert cl["scoring_eligibility"] is False

            leaves = _walk_leaves(cl["conditions"])
            matching = [
                lf for lf in leaves
                if lf.get("planet") == lord_code
                and lf.get("attribute") == "HOUSE"
                and lf.get("operator") == "EQ"
                and isinstance(lf.get("value"), int)
                and 1 <= lf["value"] <= 12
            ]
            assert len(matching) == 1, f"Expected exact LORD HOUSE EQ leaf in {cl['clause_id']}"
            seen_pairs.add((lord_code, matching[0]["value"]))

    assert total_clauses == 72
    expected_pairs = {(f"LORD_{lord:02d}", h) for lord in range(1, 7) for h in range(1, 13)}
    assert seen_pairs == expected_pairs


def test_unique_ids_bilingual_outcomes_and_safety() -> None:
    clause_ids: set[str] = set()
    outcome_ids: set[str] = set()

    for path, _, _ in _all_files():
        data = _load(path)
        for cl in data["clauses"]:
            cid = cl["clause_id"]
            assert cid not in clause_ids, f"Duplicate clause_id: {cid}"
            clause_ids.add(cid)
            assert len(cl["outcomes"]) >= 1

            for out in cl["outcomes"]:
                assert REQUIRED_OUTCOME_KEYS.issubset(out.keys())
                oid = out["outcome_id"]
                assert oid not in outcome_ids, f"Duplicate outcome_id: {oid}"
                outcome_ids.add(oid)
                assert out["clause_id"] == cid
                assert out["domain"].strip() != ""
                assert out["event"].strip() != ""
                assert out["direction"] in {"SUPPORT", "CAUTION"}
                assert out["en"].strip() != ""
                assert out["hi"].strip() != ""
                assert DEVANAGARI_RE.search(out["hi"]), f"Hindi missing Devanagari in {oid}"
                assert out["expert_review_status"] == "NOT_REVIEWED"
                assert out["scoring_eligibility"] is False
                assert not UNSAFE_EN_RE.search(out["en"]), f"Unsafe phrasing in {oid}: {out['en']}"
