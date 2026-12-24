"""V10A Tests — Schema validation and independent evaluate_clause() tests for Classical Benefic Yogas."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import pytest

from parashar.knowledge.dasha_clause_evaluator import evaluate_clause

YOGA_DIR = Path(__file__).resolve().parents[1] / "src" / "parashar" / "knowledge" / "classical" / "yogas"
EXPECTED_FILES = ("raja_yogas.json", "dhana_yogas.json", "nabhasa_yogas.json", "other_yogas.json")
ALLOWED_LOGIC_KEYS = {"condition_id", "all", "any", "not"}
ALLOWED_LEAF_OPS = {"EQ", "NE", "IN", "NOT_IN", "IS", "BETWEEN", "EXISTS", "GT", "GTE", "LT", "LTE"}
ALLOWED_ATTRS = {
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
    "SHADBALA",
    "NEECHA_BHANGA",
    "SIGN_LORD",
    "DISPOSITOR",
    "OWNS_HOUSE",
    "CONJUNCTION",
    "CONJUNCT_HOUSE_LORD",
    "ASPECTED_BY_HOUSE_LORD",
    "CONJUNCT_WITH_FUNCTIONAL_YOGAKARAKA",
    "DISTINCT_SIGN_COUNT",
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
SEVEN = ("SU", "MO", "MA", "ME", "JU", "VE", "SA")


def _load_all() -> dict[str, dict[str, Any]]:
    return {
        name: json.loads((YOGA_DIR / name).read_text(encoding="utf-8"))
        for name in EXPECTED_FILES
    }


def _clause_map() -> dict[str, dict[str, Any]]:
    out: dict[str, dict[str, Any]] = {}
    for data in _load_all().values():
        for cl in data["clauses"]:
            src = cl["source"]
            out[cl["clause_id"]] = {
                **cl,
                "chapter": src["chapter"],
                "verse_start": src["verse_start"],
                "verse_end": src["verse_end"],
            }
    return out


def _uses_lord_placeholder(node: dict[str, Any] | None) -> bool:
    if not isinstance(node, dict):
        return False
    if str(node.get("planet", "")).startswith("LORD_") or str(node.get("reference", "")).startswith("LORD_"):
        return True
    if any(str(v).startswith("LORD_") for v in (node.get("value") if isinstance(node.get("value"), list) else [])):
        return True
    for key in ("all", "any"):
        if key in node and any(_uses_lord_placeholder(c) for c in node[key]):
            return True
    if "not" in node:
        return _uses_lord_placeholder(node["not"])
    return False


def _validate_cond(node: dict[str, Any]) -> None:
    assert isinstance(node, dict) and node
    if any(k in node for k in ("all", "any")):
        for key in ("all", "any"):
            if key in node:
                assert isinstance(node[key], list) and node[key]
                for child in node[key]:
                    _validate_cond(child)
        assert set(node).issubset(ALLOWED_LOGIC_KEYS)
        return
    if "not" in node:
        _validate_cond(node["not"])
        assert set(node).issubset(ALLOWED_LOGIC_KEYS)
        return
    assert node.get("planet"), f"Missing planet in leaf: {node}"
    assert node.get("attribute") in ALLOWED_ATTRS, f"Unsupported attr: {node}"
    assert node.get("operator") in ALLOWED_LEAF_OPS, f"Unsupported op: {node}"


def _p(pid: str, sign: int, **kw: Any) -> dict[str, Any]:
    return {"id": pid, "sign": sign, **kw}


def _chart(overrides: dict[str, int | dict[str, Any]], *, default_sign: int = 1) -> list[dict[str, Any]]:
    planets: list[dict[str, Any]] = []
    for g in SEVEN:
        val = overrides.get(g, default_sign)
        if isinstance(val, dict):
            planets.append({"id": g, **val})
        else:
            planets.append({"id": g, "sign": val})
    return planets


def test_v10a_schema_and_safety_contract() -> None:
    datasets = _load_all()
    seen_ids: set[str] = set()
    seen_oids: set[str] = set()
    death_re = re.compile(r"\b(dies?\s+at|will\s+die|death\s+of|fatal|diagnosed|carcinoma|malignancy)\b", re.I)

    for name, data in datasets.items():
        meta = data["meta"]
        assert meta["domain_group"] == "YOGAS", name
        assert meta["module"] == name.removesuffix(".json")
        assert meta["source"]["book"] == "Brihat Parashara Hora Shastra"
        assert meta["source"]["chapter"] > 0
        assert meta["source"]["verse_end"] >= meta["source"]["verse_start"] >= 1
        assert data["clauses"], f"Empty clauses in {name}"

        for cl in data["clauses"]:
            cid = cl["clause_id"]
            assert cid not in seen_ids, f"Duplicate clause_id {cid}"
            seen_ids.add(cid)
            assert cl["category"] == "YOGA"
            assert cl["scope"] == "NATAL"
            assert cl["period"] == {"md": None, "ad": None, "pd": None}
            assert cl["unconditional"] is False
            assert cl["expert_review_status"] == "NOT_REVIEWED"
            assert cl["scoring_eligibility"] is False
            assert cl["source"]["verse_end"] >= cl["source"]["verse_start"] >= 1
            if cl["conditions"] is not None:
                _validate_cond(cl["conditions"])

            assert cl["outcomes"], f"Empty outcomes in {cid}"
            for o in cl["outcomes"]:
                oid = o["outcome_id"]
                assert oid not in seen_oids, f"Duplicate outcome_id {oid}"
                seen_oids.add(oid)
                assert o["clause_id"] == cid
                assert o["direction"] in {"SUPPORT", "CAUTION"}
                assert o["en"].strip(), f"Empty EN in {oid}"
                assert o["hi"].strip(), f"Empty HI in {oid}"
                assert o["expert_review_status"] == "NOT_REVIEWED"
                assert o["scoring_eligibility"] is False
                assert not death_re.search(o["en"]), f"Unsafe phrasing in {oid}: {o['en']}"


# Independent fixtures for ALL directly executable V10A clauses:
# (clause_id, lagna_sign, pos_planets, neg_planets, miss_planets)
_FIXTURES: list[tuple[str, int, list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]] = [
    # --- RAJA YOGAS (directly executable subset) ---
    (
        "V10A-RAJA-C02", 1,
        _chart({"JU": 1, "VE": 2, "ME": 4, "MA": 3, "SU": 5, "MO": 6, "SA": 7}),
        _chart({"JU": 5, "VE": 6, "ME": 8, "MO": 9, "SU": 1, "MA": 2, "SA": 4}),
        [_p("JU", 1)],
    ),
    (
        "V10A-RAJA-C03", 1,
        [_p("JU", 2, dignity="EXALTED")],
        _chart({"MO": 8, "JU": 10, "VE": 6, "ME": 12}),
        [_p("MO", 1)],
    ),
    (
        "V10A-RAJA-C11", 4,  # Cancer lagna => 9th is Pisces (12), JU own sign
        _chart({"JU": 12, "VE": 12}),
        _chart({"JU": 1, "VE": 2}),
        [_p("JU", 12)],
    ),
    (
        "V10A-RAJA-C12", 1,
        [_p("MO", 3), _p("VE", 11)],
        [_p("MO", 1), _p("VE", 2)],
        [_p("MO", 3)],
    ),
    (
        "V10A-RAJA-C13", 1,
        [_p("JU", 4, dignity="EXALTED"), _p("VE", 1)],
        _chart({"JU": 10, "VE": 6, "ME": 12, "MO": 8}),
        [_p("JU", 2)],
    ),
    (
        "V10A-RAJA-C14", 1,
        _chart({"JU": 1, "VE": 4, "ME": 7, "MO": 10, "SU": 3, "MA": 6, "SA": 11}),
        _chart({"JU": 2, "VE": 5, "ME": 8, "MO": 11, "SU": 1, "MA": 4, "SA": 7}),
        [_p("JU", 1)],
    ),
    # --- DHANA YOGAS (all 14 directly executable) ---
    ("V10A-DHANA-C01", 10, [_p("VE", 2), _p("MA", 8)], [_p("VE", 1), _p("MA", 3)], [_p("VE", 2)]),
    ("V10A-DHANA-C02", 2, [_p("ME", 6), _p("MO", 12), _p("MA", 12), _p("JU", 12)], [_p("ME", 1), _p("MO", 2), _p("MA", 2), _p("JU", 2)], [_p("ME", 6)]),
    ("V10A-DHANA-C03", 1, [_p("SU", 5), _p("SA", 11), _p("MO", 11), _p("JU", 11)], [_p("SU", 1), _p("SA", 2), _p("MO", 2), _p("JU", 2)], [_p("SU", 5)]),
    ("V10A-DHANA-C04", 6, [_p("SA", 10), _p("SU", 4), _p("MO", 4)], [_p("SA", 1), _p("SU", 2), _p("MO", 2)], [_p("SA", 10)]),
    ("V10A-DHANA-C05", 5, [_p("JU", 9), _p("ME", 3)], [_p("JU", 1), _p("ME", 2)], [_p("JU", 9)]),
    ("V10A-DHANA-C06", 4, [_p("MA", 8), _p("VE", 2)], [_p("MA", 1), _p("VE", 3)], [_p("MA", 8)]),
    ("V10A-DHANA-C07", 12, [_p("MO", 4), _p("SA", 10)], [_p("MO", 1), _p("SA", 2)], [_p("MO", 4)]),
    ("V10A-DHANA-C08", 5, _chart({"SU": 5, "MA": 5, "JU": 5}, default_sign=2), _chart({"SU": 1, "MA": 2, "JU": 3}), [_p("SU", 5)]),
    ("V10A-DHANA-C09", 4, _chart({"MO": 4, "ME": 4, "JU": 4}, default_sign=2), _chart({"MO": 1, "ME": 2, "JU": 3}), [_p("MO", 4)]),
    ("V10A-DHANA-C10", 1, _chart({"MA": 1, "ME": 1, "VE": 1, "SA": 1}, default_sign=2), _chart({"MA": 2, "ME": 3, "VE": 4, "SA": 5}), [_p("MA", 1)]),
    ("V10A-DHANA-C11", 3, _chart({"ME": 3, "SA": 3, "JU": 3}, default_sign=2), _chart({"ME": 1, "SA": 2, "JU": 4}), [_p("ME", 3)]),
    ("V10A-DHANA-C12", 9, _chart({"JU": 9, "ME": 9, "MA": 9}, default_sign=2), _chart({"JU": 1, "ME": 2, "MA": 3}), [_p("JU", 9)]),
    ("V10A-DHANA-C13", 2, _chart({"VE": 2, "SA": 2, "ME": 2}, default_sign=3), _chart({"VE": 1, "SA": 3, "ME": 4}), [_p("VE", 2)]),
    ("V10A-DHANA-C14", 10, _chart({"SA": 10, "MA": 10, "JU": 10}, default_sign=2), _chart({"SA": 1, "MA": 2, "JU": 3}), [_p("SA", 10)]),
    # --- NABHASA YOGAS (all 25 directly executable: 3 Ashraya + 2 Dala + 20 Akriti) ---
    ("V10A-NABHASA-C01", 1, _chart({"SU": 1, "MO": 4, "MA": 7, "ME": 10, "JU": 1, "VE": 4, "SA": 7}), _chart({"SU": 2}), [_p("SU", 1)]),
    ("V10A-NABHASA-C02", 1, _chart({"SU": 2, "MO": 5, "MA": 8, "ME": 11, "JU": 2, "VE": 5, "SA": 8}), _chart({"SU": 1}), [_p("SU", 2)]),
    ("V10A-NABHASA-C03", 1, _chart({"SU": 3, "MO": 6, "MA": 9, "ME": 12, "JU": 3, "VE": 6, "SA": 9}), _chart({"SU": 1}), [_p("SU", 3)]),
    ("V10A-NABHASA-C04", 1, _chart({"JU": 1, "VE": 4, "ME": 7}), _chart({"JU": 2, "VE": 5, "ME": 8}), [_p("JU", 1)]),
    ("V10A-NABHASA-C05", 1, _chart({"SU": 1, "MA": 4, "SA": 7}), _chart({"SU": 2, "MA": 5, "SA": 8}), [_p("SU", 1)]),
    ("V10A-NABHASA-C06", 1, _chart({"SU": 1, "MO": 1, "MA": 4, "ME": 4, "JU": 1, "VE": 4, "SA": 1}), _chart({"SU": 2}), [_p("SU", 1)]),
    ("V10A-NABHASA-C07", 1, _chart({"SU": 1, "MO": 7, "MA": 1, "ME": 7, "JU": 1, "VE": 7, "SA": 1}), _chart({"SU": 2}), [_p("SU", 1)]),
    ("V10A-NABHASA-C08", 1, _chart({"SU": 4, "MO": 10, "MA": 4, "ME": 10, "JU": 4, "VE": 10, "SA": 4}), _chart({"SU": 2}), [_p("SU", 4)]),
    ("V10A-NABHASA-C09", 1, _chart({"SU": 1, "MO": 5, "MA": 9, "ME": 1, "JU": 5, "VE": 9, "SA": 1}), _chart({"SU": 2}), [_p("SU", 1)]),
    ("V10A-NABHASA-C10", 1, _chart({"SU": 2, "MO": 6, "MA": 10, "ME": 2, "JU": 6, "VE": 10, "SA": 2}), _chart({"SU": 1}), [_p("SU", 2)]),
    ("V10A-NABHASA-C11", 1, _chart({"JU": 1, "VE": 7, "ME": 1, "MO": 7, "SU": 4, "MA": 10, "SA": 4}), _chart({"JU": 2, "SU": 3}), [_p("JU", 1)]),
    ("V10A-NABHASA-C12", 1, _chart({"JU": 4, "VE": 10, "ME": 4, "MO": 10, "SU": 1, "MA": 7, "SA": 1}), _chart({"JU": 2, "SU": 3}), [_p("JU", 4)]),
    ("V10A-NABHASA-C13", 1, _chart({"SU": 1, "MO": 4, "MA": 7, "ME": 10, "JU": 1, "VE": 4, "SA": 7}), _chart({"SU": 2}), [_p("SU", 1)]),
    ("V10A-NABHASA-C14", 1, _chart({"SU": 2, "MO": 5, "MA": 8, "ME": 11, "JU": 2, "VE": 5, "SA": 8}), _chart({"SU": 1}), [_p("SU", 2)]),
    ("V10A-NABHASA-C15", 1, _chart({"SU": 1, "MO": 2, "MA": 3, "ME": 4, "JU": 1, "VE": 2, "SA": 3}), _chart({"SU": 8}), [_p("SU", 1)]),
    ("V10A-NABHASA-C16", 1, _chart({"SU": 4, "MO": 5, "MA": 6, "ME": 7, "JU": 4, "VE": 5, "SA": 6}), _chart({"SU": 1}), [_p("SU", 4)]),
    ("V10A-NABHASA-C17", 1, _chart({"SU": 7, "MO": 8, "MA": 9, "ME": 10, "JU": 7, "VE": 8, "SA": 9}), _chart({"SU": 1}), [_p("SU", 7)]),
    ("V10A-NABHASA-C18", 1, _chart({"SU": 10, "MO": 11, "MA": 12, "ME": 1, "JU": 10, "VE": 11, "SA": 12}), _chart({"SU": 5}), [_p("SU", 10)]),
    ("V10A-NABHASA-C19", 1, _chart({"SU": 1, "MO": 2, "MA": 3, "ME": 4, "JU": 5, "VE": 6, "SA": 7}), _chart({"SU": 9}), [_p("SU", 1)]),
    ("V10A-NABHASA-C20", 1, _chart({"SU": 4, "MO": 5, "MA": 6, "ME": 7, "JU": 8, "VE": 9, "SA": 10}), _chart({"SU": 1}), [_p("SU", 4)]),
    ("V10A-NABHASA-C21", 1, _chart({"SU": 7, "MO": 8, "MA": 9, "ME": 10, "JU": 11, "VE": 12, "SA": 1}), _chart({"SU": 4}), [_p("SU", 7)]),
    ("V10A-NABHASA-C22", 1, _chart({"SU": 10, "MO": 11, "MA": 12, "ME": 1, "JU": 2, "VE": 3, "SA": 4}), _chart({"SU": 7}), [_p("SU", 10)]),
    ("V10A-NABHASA-C23", 1, _chart({"SU": 2, "MO": 3, "MA": 4, "ME": 5, "JU": 6, "VE": 7, "SA": 8}), _chart({"SU": 1, "MO": 3, "MA": 5, "ME": 7, "JU": 9, "VE": 11, "SA": 1}), [_p("SU", 2)]),
    ("V10A-NABHASA-C24", 1, _chart({"SU": 1, "MO": 3, "MA": 5, "ME": 7, "JU": 9, "VE": 11, "SA": 1}), _chart({"SU": 2}), [_p("SU", 1)]),
    ("V10A-NABHASA-C25", 1, _chart({"SU": 2, "MO": 4, "MA": 6, "ME": 8, "JU": 10, "VE": 12, "SA": 2}), _chart({"SU": 1}), [_p("SU", 2)]),
    # --- OTHER YOGAS (all 19 directly executable) ---
    ("V10A-OTHER-C01", 1, [_p("MA", 1)], [_p("MA", 2)], []),
    ("V10A-OTHER-C02", 3, [_p("ME", 3)], [_p("ME", 4)], []),
    ("V10A-OTHER-C03", 1, [_p("JU", 4)], [_p("JU", 2)], []),
    ("V10A-OTHER-C04", 1, [_p("VE", 7)], [_p("VE", 8)], []),
    ("V10A-OTHER-C05", 1, [_p("SA", 10)], [_p("SA", 9)], []),
    (
        "V10A-OTHER-C06", 1,
        _chart({"JU": {"sign": 4, "dignity": "EXALTED", "combust": False}, "MO": 1, "VE": 4}, default_sign=2),
        _chart({"JU": {"sign": 10, "dignity": "DEBILITATED", "combust": True}, "MO": 1, "VE": 2}, default_sign=3),
        [_p("JU", 4)],
    ),
    (
        "V10A-OTHER-C07", 1,
        _chart({"JU": 10, "SU": 2, "MA": 3, "SA": 4, "MO": 5, "VE": 6, "ME": 7}),
        _chart({"JU": 2, "VE": 2, "ME": 2, "MO": 1, "SU": 10, "MA": 3, "SA": 4}),
        [_p("JU", 10)],
    ),
    (
        "V10A-OTHER-C08", 1,
        [_p("SU", 1), _p("ME", 1, combust=False)],
        [_p("SU", 1), _p("ME", 2, combust=True)],
        [_p("SU", 1)],
    ),
    (
        "V10A-OTHER-C09", 1,
        _chart({"JU": 7, "VE": 8}, default_sign=2),
        _chart({"JU": 2, "VE": 3, "ME": 4, "MO": 5}),
        [_p("JU", 7)],
    ),
    (
        "V10A-OTHER-C10", 1,
        _chart({"MO": 1, "JU": 6, "VE": 7, "ME": 8}),
        _chart({"MO": 1, "JU": 2, "VE": 3, "ME": 4}),
        [_p("MO", 1)],
    ),
    (
        "V10A-OTHER-C11", 1,
        [_p("MO", 1), _p("JU", 2)],
        _chart({"MO": 1}, default_sign=5),
        [_p("MO", 1)],
    ),
    (
        "V10A-OTHER-C12", 1,
        [_p("MO", 1), _p("VE", 12)],
        _chart({"MO": 1}, default_sign=5),
        [_p("MO", 1)],
    ),
    (
        "V10A-OTHER-C13", 1,
        [_p("MO", 1), _p("JU", 2), _p("VE", 12)],
        _chart({"MO": 1}, default_sign=5),
        [_p("MO", 1)],
    ),
    (
        "V10A-OTHER-C14", 1,
        [_p("SU", 1), _p("JU", 2)],
        _chart({"SU": 1}, default_sign=5),
        [_p("SU", 1)],
    ),
    (
        "V10A-OTHER-C15", 1,
        [_p("SU", 1), _p("ME", 12)],
        _chart({"SU": 1}, default_sign=5),
        [_p("SU", 1)],
    ),
    (
        "V10A-OTHER-C16", 1,
        [_p("SU", 1), _p("JU", 2), _p("ME", 12)],
        _chart({"SU": 1}, default_sign=5),
        [_p("SU", 1)],
    ),
    (
        "V10A-OTHER-C18", 1,
        _chart({"JU": 1}, default_sign=5),
        _chart({"JU": 3, "VE": 4, "ME": 5, "MO": 6}),
        [_p("JU", 2)],
    ),
    (
        "V10A-OTHER-C19", 1,
        _chart({"JU": 1, "VE": 1}, default_sign=3),
        _chart({"JU": 2, "VE": 3, "ME": 4, "MO": 5}),
        [_p("JU", 1)],
    ),
    (
        "V10A-OTHER-C20", 1,
        _chart({"JU": 2, "VE": 8}, default_sign=3),
        _chart({"JU": 1, "VE": 3, "ME": 4, "MO": 5}),
        [_p("JU", 2)],
    ),
    # 7 Sankhya Nabhasa Yogas (DISTINCT_SIGN_COUNT)
    ("V10A-NABHASA-C26", 1, [{"id": g, "sign": s} for g, s in zip(("SU", "MO", "MA", "ME", "JU", "VE", "SA"), (1, 2, 3, 4, 5, 6, 7))], [{"id": g, "sign": s} for g, s in zip(("SU", "MO", "MA", "ME", "JU", "VE", "SA"), (1, 1, 3, 4, 5, 6, 7))], []),
    ("V10A-NABHASA-C27", 1, [{"id": g, "sign": s} for g, s in zip(("SU", "MO", "MA", "ME", "JU", "VE", "SA"), (1, 1, 3, 4, 5, 6, 7))], [{"id": g, "sign": s} for g, s in zip(("SU", "MO", "MA", "ME", "JU", "VE", "SA"), (1, 2, 3, 4, 5, 6, 7))], []),
    ("V10A-NABHASA-C28", 1, [{"id": g, "sign": s} for g, s in zip(("SU", "MO", "MA", "ME", "JU", "VE", "SA"), (1, 1, 1, 4, 5, 6, 7))], [{"id": g, "sign": s} for g, s in zip(("SU", "MO", "MA", "ME", "JU", "VE", "SA"), (1, 2, 3, 4, 5, 6, 7))], []),
    ("V10A-NABHASA-C29", 1, [{"id": g, "sign": s} for g, s in zip(("SU", "MO", "MA", "ME", "JU", "VE", "SA"), (1, 1, 1, 1, 5, 6, 7))], [{"id": g, "sign": s} for g, s in zip(("SU", "MO", "MA", "ME", "JU", "VE", "SA"), (1, 2, 3, 4, 5, 6, 7))], []),
    ("V10A-NABHASA-C30", 1, [{"id": g, "sign": s} for g, s in zip(("SU", "MO", "MA", "ME", "JU", "VE", "SA"), (1, 1, 1, 1, 1, 6, 7))], [{"id": g, "sign": s} for g, s in zip(("SU", "MO", "MA", "ME", "JU", "VE", "SA"), (1, 2, 3, 4, 5, 6, 7))], []),
    ("V10A-NABHASA-C31", 1, [{"id": g, "sign": s} for g, s in zip(("SU", "MO", "MA", "ME", "JU", "VE", "SA"), (1, 1, 1, 1, 1, 1, 7))], [{"id": g, "sign": s} for g, s in zip(("SU", "MO", "MA", "ME", "JU", "VE", "SA"), (1, 2, 3, 4, 5, 6, 7))], []),
    ("V10A-NABHASA-C32", 1, [{"id": g, "sign": s} for g, s in zip(("SU", "MO", "MA", "ME", "JU", "VE", "SA"), (4, 4, 4, 4, 4, 4, 4))], [{"id": g, "sign": s} for g, s in zip(("SU", "MO", "MA", "ME", "JU", "VE", "SA"), (1, 2, 3, 4, 5, 6, 7))], []),
]


def test_every_directly_executable_clause_is_covered() -> None:
    cmap = _clause_map()
    executable = {
        cid
        for cid, cl in cmap.items()
        if cl["conditions"] is not None and not _uses_lord_placeholder(cl["conditions"])
    }
    covered = {row[0] for row in _FIXTURES}
    missing = sorted(executable - covered)
    assert not missing, f"Executable clauses missing independent fixture coverage: {missing}"


@pytest.mark.parametrize(("cid", "lagna", "pos", "neg", "miss"), _FIXTURES)
def test_v10a_clause_pos_neg_missing(
    cid: str,
    lagna: int,
    pos: list[dict[str, Any]],
    neg: list[dict[str, Any]],
    miss: list[dict[str, Any]],
) -> None:
    cl = _clause_map()[cid]
    r_pos = evaluate_clause(cl, pos, lagna_sign=lagna)
    assert r_pos["status"] == "MATCH", f"{cid} pos failed: {r_pos['trace']}"
    assert r_pos["activated_outcomes"] and r_pos["scoring_eligibility"] is False

    r_neg = evaluate_clause(cl, neg, lagna_sign=lagna)
    assert r_neg["status"] == "NO_MATCH", f"{cid} neg failed: {r_neg['trace']}"
    assert not r_neg["activated_outcomes"]

    r_miss = evaluate_clause(cl, miss, lagna_sign=lagna)
    assert r_miss["status"] == "UNKNOWN", f"{cid} miss failed: {r_miss['trace']}"
