"""V11B schema, threshold, bilingual, safety, and evaluator tests for Strength & Avasthas."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from parashar.knowledge.dasha_clause_evaluator import evaluate_clause

STRENGTH_DIR = (
    Path(__file__).resolve().parent.parent
    / "src"
    / "parashar"
    / "knowledge"
    / "classical"
    / "strength"
)

EXPECTED_RUPA_THRESHOLDS = {
    "SU": 6.5,
    "MO": 6.0,
    "MA": 5.0,
    "ME": 7.0,
    "JU": 6.5,
    "VE": 5.5,
    "SA": 5.0,
}

EXPECTED_FILES = ("shadbala.json", "bhavabala.json", "avasthas.json")


def _load(name: str) -> dict:
    return json.loads((STRENGTH_DIR / name).read_text(encoding="utf-8"))


def _by_id(data: dict, clause_id: str) -> dict:
    return next(c for c in data["clauses"] if c["clause_id"] == clause_id)


def test_all_files_exist_and_follow_v9_v11_schema() -> None:
    seen_clause_ids: set[str] = set()
    seen_outcome_ids: set[str] = set()

    for name in EXPECTED_FILES:
        data = _load(name)
        assert set(data.keys()) == {"meta", "clauses"}
        meta = data["meta"]
        assert meta["domain_group"] == "STRENGTH"
        assert meta["module"] == name.removesuffix(".json")
        src = meta["source"]
        assert src["book"] == "Brihat Parashara Hora Shastra"
        assert src["edition"] == "BPHS_SANTHANAM_S3_PDF"
        assert isinstance(src["chapter"], int)
        assert isinstance(src["verse_start"], int)
        assert isinstance(src["verse_end"], int)

        clauses = data["clauses"]
        assert clauses, f"Empty clauses in {name}"
        for cl in clauses:
            cid = cl["clause_id"]
            assert cid not in seen_clause_ids, f"Duplicate clause_id {cid}"
            seen_clause_ids.add(cid)

            assert cl["expert_review_status"] == "NOT_REVIEWED"
            assert cl["scoring_eligibility"] is False
            assert cl["status"] == "YELLOW"
            assert cl["scope"] == "NATAL"
            assert cl["period"] == {"md": None, "ad": None, "pd": None}
            assert cl["category"] in ("STRENGTH", "AVASTHA")
            assert isinstance(cl["ambiguities"], list)
            assert isinstance(cl["exceptions"], list)
            assert isinstance(cl["cancellations"], list)
            assert cl["source"]["book"] == "Brihat Parashara Hora Shastra"
            assert cl["source"]["edition"] == "BPHS_SANTHANAM_S3_PDF"
            assert isinstance(cl["unconditional"], bool)
            if not cl["unconditional"] and cl.get("clause_role") != "DEFINITION_OR_MODIFIER":
                assert cl["conditions"], f"Non-unconditional clause {cid} missing conditions"

            assert cl["outcomes"], f"Clause {cid} has no outcomes"
            for o in cl["outcomes"]:
                oid = o["outcome_id"]
                assert oid not in seen_outcome_ids, f"Duplicate outcome_id {oid}"
                seen_outcome_ids.add(oid)
                assert o["clause_id"] == cid
                assert o["expert_review_status"] == "NOT_REVIEWED"
                assert o["scoring_eligibility"] is False
                if cl.get("clause_role") == "CAPACITY_MODIFIER":
                    assert o["direction"] in ("SUPPORT", "CAUTION", "MIXED", "NEUTRAL")
                else:
                    assert o["direction"] in ("SUPPORT", "CAUTION", "MIXED")
                assert isinstance(o["en"], str) and o["en"].strip()
                assert isinstance(o["hi"], str) and o["hi"].strip()


def test_shadbala_canonical_thresholds_and_no_nodal_threshold() -> None:
    data = _load("shadbala.json")
    meta = data["meta"]
    assert meta["canonical_rupa_thresholds"] == EXPECTED_RUPA_THRESHOLDS
    assert "RA" not in meta["canonical_rupa_thresholds"]
    assert "KE" not in meta["canonical_rupa_thresholds"]
    assert set(meta["excluded_planets"]) == {"RA", "KE"}

    assert meta["primary_components"] == [
        "STHANA_BALA",
        "DIG_BALA",
        "KALA_BALA",
        "CHESHTA_BALA",
        "NAISARGIKA_BALA",
        "DRIK_BALA",
    ]
    comp_ids = {c["clause_id"] for c in data["clauses"] if c["clause_id"].startswith("V11B-SHADBALA-COMP-")}
    assert len(comp_ids) == 6

    # Nodal exclusion clause must be present and non-invented
    nodal = _by_id(data, "V11B-SHADBALA-NODES-EXCLUDED")
    assert nodal["unconditional"] is False
    assert nodal.get("clause_role") == "DEFINITION_OR_MODIFIER"
    assert "Rahu" in nodal["outcomes"][0]["en"] and "Ketu" in nodal["outcomes"][0]["en"]
    for cl in data["clauses"]:
        assert not cl["clause_id"].startswith("V11B-SHADBALA-THR-RA")
        assert not cl["clause_id"].startswith("V11B-SHADBALA-THR-KE")


def test_bhavabala_three_components_and_special_rules() -> None:
    data = _load("bhavabala.json")
    assert data["meta"]["primary_components"] == [
        "BHAVA_ADHIPATI_BALA",
        "BHAVA_DIG_BALA",
        "BHAVA_DRISHTI_BALA",
    ]
    ids = {c["clause_id"] for c in data["clauses"]}
    assert "V11B-BHAVABALA-COMP-01" in ids
    assert "V11B-BHAVABALA-COMP-02" in ids
    assert "V11B-BHAVABALA-COMP-03" in ids
    assert "V11B-BHAVABALA-SPEC-01" in ids
    assert "V11B-BHAVABALA-SPEC-02" in ids
    assert "V11B-BHAVABALA-SPEC-03" in ids


def test_avasthas_covers_all_five_systems() -> None:
    data = _load("avasthas.json")
    assert data["meta"]["avastha_systems"] == [
        "BALADI_5",
        "JAGRADADI_3",
        "DEEPTADI_9",
        "LAJJITADI_6",
        "SHAYANADI_12",
    ]
    ids = {c["clause_id"] for c in data["clauses"]}
    assert sum(1 for i in ids if i.startswith("V11B-AVASTHA-BALADI-")) == 35
    assert sum(1 for i in ids if i.startswith("V11B-AVASTHA-JAGRADADI-")) == 3
    assert sum(1 for i in ids if i.startswith("V11B-AVASTHA-DEEPTADI-")) == 9
    assert sum(1 for i in ids if i.startswith("V11B-AVASTHA-LAJJITADI-")) == 6
    shayanadi_12 = [i for i in ids if i.startswith("V11B-AVASTHA-SHAYANADI-") and i[23:25].isdigit()]
    assert len(shayanadi_12) == 12
    assert "V11B-AVASTHA-SHAYANADI-FORMULA" in ids


def _eval(cl: dict, planets: list[dict], *, lagna_sign: int | None = None) -> dict:
    """Adapt a SCHEMA_V9_V11 clause the same way the shared loader flattens source fields."""
    src = cl["source"]
    adapted = {
        **cl,
        "chapter": src["chapter"],
        "verse_start": src["verse_start"],
        "verse_end": src["verse_end"],
    }
    return evaluate_clause(adapted, planets, lagna_sign=lagna_sign)


@pytest.mark.parametrize("pid,threshold", sorted(EXPECTED_RUPA_THRESHOLDS.items()))
def test_evaluate_clause_shadbala_thresholds(pid: str, threshold: float) -> None:
    data = _load("shadbala.json")
    strong_cl = _by_id(data, f"V11B-SHADBALA-THR-{pid}-STRONG")
    weak_cl = _by_id(data, f"V11B-SHADBALA-THR-{pid}-WEAK")

    at_thr = _eval(strong_cl, [{"id": pid, "sign": 1, "shadbala_rupas": threshold}])
    below = _eval(strong_cl, [{"id": pid, "sign": 1, "shadbala_rupas": threshold - 0.1}])
    missing = _eval(strong_cl, [{"id": pid, "sign": 1}])

    assert at_thr["status"] == "MATCH"
    assert below["status"] == "NO_MATCH"
    assert missing["status"] == "UNKNOWN"

    weak_hit = _eval(weak_cl, [{"id": pid, "sign": 1, "shadbala_rupas": threshold - 0.1}])
    weak_miss = _eval(weak_cl, [{"id": pid, "sign": 1, "shadbala_rupas": threshold}])
    assert weak_hit["status"] == "MATCH"
    assert weak_miss["status"] == "NO_MATCH"


def test_evaluate_clause_dig_bala_and_avasthas() -> None:
    shadbala = _load("shadbala.json")
    su_dig = _by_id(shadbala, "V11B-SHADBALA-DIG-SU")
    assert _eval(su_dig, [{"id": "SU", "sign": 10}], lagna_sign=1)["status"] == "MATCH"
    assert _eval(su_dig, [{"id": "SU", "sign": 4}], lagna_sign=1)["status"] == "NO_MATCH"

    avasthas = _load("avasthas.json")
    ju_deepta = _by_id(avasthas, "V11B-AVASTHA-DEEPTA-JU")
    assert _eval(ju_deepta, [{"id": "JU", "sign": 4}])["status"] == "MATCH"
    assert _eval(ju_deepta, [{"id": "JU", "sign": 10}])["status"] == "NO_MATCH"

    ma_kopa = _by_id(avasthas, "V11B-AVASTHA-KOPA-MA")
    assert _eval(ma_kopa, [{"id": "MA", "sign": 1, "combust": True}])["status"] == "MATCH"
    assert _eval(ma_kopa, [{"id": "MA", "sign": 1, "combust": False}])["status"] == "NO_MATCH"
    assert _eval(ma_kopa, [{"id": "MA", "sign": 1}])["status"] == "UNKNOWN"
