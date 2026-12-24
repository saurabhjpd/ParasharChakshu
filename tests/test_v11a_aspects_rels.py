"""Tests for V11A classical Drishti & Planetary Relationships JSON files."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from parashar.contracts.dignity import NATURAL_ENEMIES, NATURAL_FRIENDS, relation_code
from parashar.knowledge.dasha_clause_evaluator import evaluate_clause

ROOT = Path(__file__).resolve().parent.parent
CLASSICAL_DIR = ROOT / "src" / "parashar" / "knowledge" / "classical"

EXPECTED_FILES = {
    CLASSICAL_DIR / "aspects" / "graha_drishti.json": ("ASPECTS", "graha_drishti", 12),
    CLASSICAL_DIR / "aspects" / "rashi_drishti.json": ("ASPECTS", "rashi_drishti", 14),
    CLASSICAL_DIR / "relationships" / "natural.json": ("RELATIONSHIPS", "natural", 10),
    CLASSICAL_DIR / "relationships" / "functional.json": ("RELATIONSHIPS", "functional", 15),
    CLASSICAL_DIR / "relationships" / "compound.json": ("RELATIONSHIPS", "compound", 8),
}


def _load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _by_id(path: Path) -> dict[str, dict]:
    out: dict[str, dict] = {}
    for cl in _load(path)["clauses"]:
        src = cl["source"]
        out[cl["clause_id"]] = {
            **cl,
            "chapter": src["chapter"],
            "verse_start": src["verse_start"],
            "verse_end": src["verse_end"],
        }
    return out


def test_all_files_exist_and_follow_schema() -> None:
    seen_clause_ids: set[str] = set()
    seen_outcome_ids: set[str] = set()

    for path, (domain_group, module, min_clauses) in EXPECTED_FILES.items():
        assert path.exists(), f"Missing {path}"
        data = _load(path)
        meta = data["meta"]
        assert meta["domain_group"] == domain_group
        assert meta["module"] == module
        src = meta["source"]
        assert src["book"] == "Brihat Parashara Hora Shastra"
        assert src["edition"] == "BPHS_SANTHANAM_S3_PDF"
        assert src["url"].startswith("https://")
        assert isinstance(src["chapter"], int)
        assert src["verse_start"] <= src["verse_end"]

        clauses = data["clauses"]
        assert len(clauses) >= min_clauses
        for cl in clauses:
            cid = cl["clause_id"]
            assert cid not in seen_clause_ids, f"Duplicate clause_id: {cid}"
            seen_clause_ids.add(cid)
            assert cl["expert_review_status"] == "NOT_REVIEWED"
            assert cl["scoring_eligibility"] is False
            assert cl["scope"] == "NATAL"
            assert cl["period"] == {"md": None, "ad": None, "pd": None}
            assert isinstance(cl["ambiguities"], list)
            assert len(cl["outcomes"]) >= 1
            for out in cl["outcomes"]:
                oid = out["outcome_id"]
                assert oid not in seen_outcome_ids, f"Duplicate outcome_id: {oid}"
                seen_outcome_ids.add(oid)
                assert out["clause_id"] == cid
                assert out["expert_review_status"] == "NOT_REVIEWED"
                assert out["scoring_eligibility"] is False
                assert isinstance(out["en"], str) and out["en"].strip()
                assert isinstance(out["hi"], str) and out["hi"].strip()


def test_explicit_ambiguities_documented() -> None:
    gdr = _by_id(CLASSICAL_DIR / "aspects" / "graha_drishti.json")
    assert gdr["V11A-GDR-C12"]["ambiguities"], "Contested Rahu/Ketu aspects must list ambiguities"
    assert "rahu" in " ".join(gdr["V11A-GDR-C12"]["ambiguities"]).lower()

    rdr = _by_id(CLASSICAL_DIR / "aspects" / "rashi_drishti.json")
    assert rdr["V11A-RDR-M01"]["ambiguities"]

    nat = _by_id(CLASSICAL_DIR / "relationships" / "natural.json")
    assert nat["V11A-NAT-C01"]["ambiguities"]

    cmp_ = _by_id(CLASSICAL_DIR / "relationships" / "compound.json")
    assert cmp_["V11A-CMP-C03"]["ambiguities"]


def test_all_12_lagnas_present_in_functional() -> None:
    fun = _by_id(CLASSICAL_DIR / "relationships" / "functional.json")
    for sign_num in range(1, 13):
        cid = f"V11A-FUN-L{sign_num:02d}"
        assert cid in fun, f"Missing Lagna profile {cid}"


def test_safety_no_deterministic_death_claims() -> None:
    banned = (
        "will die",
        "guaranteed death",
        "will inflict death",
        "certain death",
        "surely die",
    )
    for path in EXPECTED_FILES:
        text = path.read_text(encoding="utf-8").lower()
        for phrase in banned:
            assert phrase not in text, f"Unsafe deterministic phrase {phrase!r} in {path.name}"


def test_graha_drishti_executable_clauses() -> None:
    gdr = _by_id(CLASSICAL_DIR / "aspects" / "graha_drishti.json")

    # Saturn in house 11 (sign 11 for Aries lagna) aspects Lagna via 3rd aspect
    planets_match = [
        {"id": "SU", "sign": 1, "house_whole": 1},
        {"id": "MO", "sign": 3, "house_whole": 3},
        {"id": "MA", "sign": 6, "house_whole": 6},
        {"id": "ME", "sign": 2, "house_whole": 2},
        {"id": "JU", "sign": 9, "house_whole": 9},
        {"id": "VE", "sign": 12, "house_whole": 12},
        {"id": "SA", "sign": 11, "house_whole": 11},
    ]
    assert evaluate_clause(gdr["V11A-GDR-C03"], planets_match, lagna_sign=1)["status"] == "MATCH"
    assert evaluate_clause(gdr["V11A-GDR-C04"], planets_match, lagna_sign=1)["status"] == "MATCH"
    assert evaluate_clause(gdr["V11A-GDR-C05"], planets_match, lagna_sign=1)["status"] == "MATCH"
    # JU in sign 9 aspects MO in sign 3 (7th) -> benefic aspect on MO MATCH
    assert evaluate_clause(gdr["V11A-GDR-C06"], planets_match, lagna_sign=1)["status"] == "MATCH"

    planets_nomatch = [
        {"id": "SU", "sign": 1, "house_whole": 1},
        {"id": "MO", "sign": 2, "house_whole": 2},
        {"id": "MA", "sign": 3, "house_whole": 3},
        {"id": "ME", "sign": 4, "house_whole": 4},
        {"id": "JU", "sign": 1, "house_whole": 1},
        {"id": "VE", "sign": 5, "house_whole": 5},
        {"id": "SA", "sign": 2, "house_whole": 2},
    ]
    assert evaluate_clause(gdr["V11A-GDR-C01"], planets_nomatch, lagna_sign=1)["status"] == "NO_MATCH"
    assert evaluate_clause(gdr["V11A-GDR-C03"], planets_nomatch, lagna_sign=1)["status"] == "NO_MATCH"
    assert evaluate_clause(gdr["V11A-GDR-C04"], planets_nomatch, lagna_sign=1)["status"] == "NO_MATCH"
    assert evaluate_clause(gdr["V11A-GDR-C05"], planets_nomatch, lagna_sign=1)["status"] == "NO_MATCH"


def test_relationship_executable_clauses_and_contracts_parity() -> None:
    nat = _by_id(CLASSICAL_DIR / "relationships" / "natural.json")
    fun = _by_id(CLASSICAL_DIR / "relationships" / "functional.json")
    cmp_ = _by_id(CLASSICAL_DIR / "relationships" / "compound.json")

    # Natural benefics & malefics evaluate cleanly
    sample = [
        {"id": "SU", "sign": 1, "dignity": "EXALTED"},
        {"id": "MO", "sign": 2},  # 2nd from SU -> Tatkalika friend
        {"id": "MA", "sign": 10},
        {"id": "JU", "sign": 4},
        {"id": "VE", "sign": 12},
        {"id": "SA", "sign": 7, "functional_nature": "YOGAKARAKA"},
        {"id": "RA", "sign": 4, "house_whole": 4},
    ]
    assert evaluate_clause(nat["V11A-NAT-C09"], sample, lagna_sign=1)["status"] == "MATCH"
    assert evaluate_clause(nat["V11A-NAT-C10"], sample, lagna_sign=1)["status"] == "MATCH"
    assert evaluate_clause(fun["V11A-FUN-C03"], sample, lagna_sign=1)["status"] == "MATCH"
    assert evaluate_clause(fun["V11A-FUN-L02"], sample, lagna_sign=2)["status"] == "MATCH"
    assert evaluate_clause(cmp_["V11A-CMP-C01"], sample, lagna_sign=1)["status"] == "MATCH"
    assert evaluate_clause(cmp_["V11A-CMP-C02"], sample, lagna_sign=1)["status"] == "NO_MATCH"
    assert evaluate_clause(cmp_["V11A-CMP-C08"], sample, lagna_sign=1)["status"] == "MATCH"

    # Cross-check Naisargika table against contracts.dignity
    for body, fr in NATURAL_FRIENDS.items():
        en = NATURAL_ENEMIES[body]
        assert body in nat[f"V11A-NAT-{body}"]["subject_planet"]
        txt = nat[f"V11A-NAT-{body}"]["outcomes"][0]["en"]
        for p in fr:
            assert p in txt
        for p in en:
            assert p in txt

    # Cross-check Panchadha Maitri relation_code parity
    assert relation_code("SU", "MO", {"SU": 1, "MO": 2}) == "ADHI_MITRA"
    assert relation_code("SU", "MO", {"SU": 1, "MO": 7}) == "SAMA"
    assert relation_code("SU", "VE", {"SU": 1, "VE": 7}) == "ADHI_SHATRU"
    assert relation_code("SU", "VE", {"SU": 1, "VE": 2}) == "SAMA"


@pytest.mark.parametrize(
    "path",
    list(EXPECTED_FILES.keys()),
)
def test_json_utf8_no_empty_strings(path: Path) -> None:
    data = _load(path)
    assert data["clauses"]
    for cl in data["clauses"]:
        assert cl["parent_passage"].strip()
        assert cl["clause_id"].strip()
