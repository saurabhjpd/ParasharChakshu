"""V8.7 Independent Semantic, Schema, Boundary & Missing-Fact Tests for Mercury Mahadasha.

Loads every clause directly from src/parashar/knowledge/classical/mercury/*.json
and exercises evaluate_clause() with independent positive, negative, and
missing-fact charts without modifying dasha_clause_evaluator.py.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from parashar.knowledge.dasha_clause_evaluator import evaluate_clause

MERCURY_DIR = Path(__file__).resolve().parents[1] / "src" / "parashar" / "knowledge" / "classical" / "mercury"

EXPECTED_FILES = {
    "mercury_md.json",
    "mercury_mercury.json",
    "mercury_ketu.json",
    "mercury_venus.json",
    "mercury_sun.json",
    "mercury_moon.json",
    "mercury_mars.json",
    "mercury_rahu.json",
    "mercury_jupiter.json",
    "mercury_saturn.json",
}

ALL_GRAHAS = ("SU", "MO", "MA", "ME", "JU", "VE", "SA", "RA", "KE")


def _load_all_mercury_clauses() -> list[dict[str, Any]]:
    clauses: list[dict[str, Any]] = []
    for path in sorted(MERCURY_DIR.glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        for cl in data.get("clauses", []):
            period = cl.get("period") or {}
            src = cl.get("source") or {}
            clauses.append(
                {
                    **cl,
                    "chapter": src.get("chapter"),
                    "verse_start": src.get("verse_start"),
                    "verse_end": src.get("verse_end"),
                    "md": period.get("md"),
                    "ad": period.get("ad"),
                    "pd": period.get("pd"),
                }
            )
    return clauses


def _by_id(cid: str) -> dict[str, Any]:
    return next(c for c in _load_all_mercury_clauses() if c["clause_id"] == cid)


def _p(pid: str, sign: int, **kw: Any) -> dict[str, Any]:
    return {"id": pid, "sign": sign, **kw}


def _full_chart(*overrides: dict[str, Any], default_sign: int = 3) -> list[dict[str, Any]]:
    by_id = {p["id"]: p for p in overrides}
    return [by_id.get(g, _p(g, default_sign, functional_nature="NEUTRAL")) for g in ALL_GRAHAS]


def test_mercury_files_schema_and_governance_invariants() -> None:
    present = {p.name for p in MERCURY_DIR.glob("*.json")}
    assert present == EXPECTED_FILES
    clauses = _load_all_mercury_clauses()
    assert len(clauses) == 44
    seen_ids: set[str] = set()
    for cl in clauses:
        assert cl["clause_id"] not in seen_ids
        seen_ids.add(cl["clause_id"])
        assert cl["md"] == "ME"
        assert cl["expert_review_status"] == "NOT_REVIEWED"
        assert cl["scoring_eligibility"] is False
        assert cl["status"] == "IMPLEMENTED_PENDING_SME"
        assert cl["chapter"] in (47, 58)
        assert cl["outcomes"]
        for out in cl["outcomes"]:
            assert out["direction"] in ("SUPPORT", "CAUTION")
            assert out["en"].strip()
            assert out["hi"].strip()
            assert out["expert_review_status"] == "NOT_REVIEWED"
            assert out["scoring_eligibility"] is False


# Independent fixtures:
# (clause_id, pos_lagna, pos_planets, neg_lagna, neg_planets, miss_lagna, miss_planets)
_FIXTURES: list[
    tuple[str, int, list[dict[str, Any]], int, list[dict[str, Any]], int | None, list[dict[str, Any]]]
] = [
    # ── Ch. 47: Mercury MD ───────────────────────────────────────────────
    (
        "ME-MD-C01",
        1,
        [_p("ME", 6)],  # Virgo = EXALTED
        1,
        [_p("ME", 12, dignity="DEBILITATED")],  # Pisces = house 12, debilitated
        1,
        [],
    ),
    (
        "ME-MD-C02",
        1,
        [_p("ME", 9)],  # 9th house
        1,
        _full_chart(_p("ME", 6), default_sign=10),  # house 6, owns [3,6], no benefic aspect (10->6 is 9th; only JU in 10 aspects 6!)
        1,
        [_p("ME", 6)],
    ),
    (
        "ME-MD-C03",
        1,
        [_p("ME", 2), _p("SA", 2)],
        1,
        _full_chart(_p("ME", 2), default_sign=5),
        1,
        [_p("ME", 2)],
    ),
    (
        "ME-MD-C04",
        1,
        [_p("ME", 8)],
        1,
        [_p("ME", 1)],
        1,
        [],
    ),
    # ── Ch. 58: ME–ME ────────────────────────────────────────────────────
    (
        "ME-ME-C01",
        1,
        [_p("ME", 6)],
        1,
        [_p("ME", 12, dignity="DEBILITATED")],
        1,
        [],
    ),
    (
        "ME-ME-C02",
        1,
        [_p("ME", 12)],
        1,
        _full_chart(_p("ME", 1, dignity="FRIEND"), default_sign=5),
        1,
        [_p("ME", 1, dignity="FRIEND")],
    ),
    (
        "ME-ME-C03",
        2,  # Taurus lagna: ME owns 2, 5
        [_p("ME", 3)],
        1,  # Aries lagna: ME owns 3, 6
        [_p("ME", 3)],
        None,
        [_p("ME", 3)],
    ),
    # ── Ch. 58: ME–KE ────────────────────────────────────────────────────
    (
        "ME-KE-C01",
        1,
        [_p("KE", 1), _p("JU", 1)],
        1,
        _full_chart(_p("KE", 6), default_sign=10),
        1,
        [_p("KE", 6)],
    ),
    (
        "ME-KE-C02",
        1,
        [_p("ME", 1), _p("KE", 11)],
        1,
        [_p("ME", 1), _p("KE", 8)],
        1,
        [_p("ME", 1)],
    ),
    (
        "ME-KE-C03",
        1,
        [_p("ME", 1), _p("KE", 8), _p("MA", 8)],
        1,
        _full_chart(_p("ME", 1), _p("KE", 8), default_sign=3),
        1,
        [_p("ME", 1), _p("KE", 8)],
    ),
    # ── Ch. 58: ME–VE ────────────────────────────────────────────────────
    (
        "ME-VE-C01",
        1,
        [_p("VE", 4)],
        1,
        [_p("VE", 6)],
        1,
        [],
    ),
    (
        "ME-VE-C02",
        1,
        [_p("ME", 2), _p("VE", 10)],  # 9th from ME
        1,
        [_p("ME", 2), _p("VE", 9)],  # 8th from ME
        1,
        [_p("ME", 2)],
    ),
    (
        "ME-VE-C03",
        1,
        [_p("ME", 1), _p("VE", 8, shadbala_rupas=4.0)],  # req 5.5
        1,
        [_p("ME", 1), _p("VE", 8, shadbala_rupas=6.0)],
        1,
        [_p("ME", 1), _p("VE", 8)],
    ),
    (
        "ME-VE-C04",
        1,  # Aries: VE owns 2, 7
        [_p("VE", 2)],
        3,  # Gemini: VE owns 5, 12
        [_p("VE", 2)],
        None,
        [_p("VE", 2)],
    ),
    # ── Ch. 58: ME–SU ────────────────────────────────────────────────────
    (
        "ME-SU-C01",
        1,
        [_p("SU", 1)],
        1,
        [_p("SU", 8, d9_sign=7)],  # house 8, debilitated/neutral, D9 Libra
        1,
        [],
    ),
    (
        "ME-SU-C02",
        1,
        [_p("SU", 1), _p("MA", 7)],
        1,
        _full_chart(_p("SU", 1), default_sign=2),
        1,
        [_p("SU", 1)],
    ),
    (
        "ME-SU-C03",
        1,
        [_p("SU", 1), _p("JU", 7)],
        1,
        _full_chart(_p("SU", 1), default_sign=2),
        1,
        [_p("SU", 1)],
    ),
    (
        "ME-SU-C04",
        1,
        [_p("ME", 1), _p("SU", 8, shadbala_rupas=5.0), _p("SA", 8)],  # req 6.5
        1,
        _full_chart(_p("ME", 1), _p("SU", 8, shadbala_rupas=7.0), default_sign=2),
        1,
        [_p("ME", 1), _p("SU", 8)],
    ),
    (
        "ME-SU-C05",
        4,  # Cancer: SU owns 2
        [_p("SU", 5)],
        1,  # Aries: SU owns 5
        [_p("SU", 5)],
        None,
        [_p("SU", 5)],
    ),
    # ── Ch. 58: ME–MO ────────────────────────────────────────────────────
    (
        "ME-MO-C01",
        1,
        [_p("MO", 1)],
        1,
        _full_chart(_p("MO", 6, functional_nature="NEUTRAL"), default_sign=3),  # JU in 3 doesn't aspect 6
        1,
        [_p("MO", 6)],
    ),
    (
        "ME-MO-C02",
        1,
        [_p("MO", 8)],  # Scorpio = DEBILITATED
        1,
        [_p("MO", 2)],  # Taurus = EXALTED
        1,
        [],
    ),
    (
        "ME-MO-C03",
        1,
        [_p("ME", 1), _p("MO", 3)],
        1,
        [_p("ME", 1), _p("MO", 8)],
        1,
        [_p("ME", 1)],
    ),
    (
        "ME-MO-C04",
        1,
        [_p("ME", 1), _p("MO", 6, shadbala_rupas=5.0)],  # req 6.0
        1,
        [_p("ME", 1), _p("MO", 6, shadbala_rupas=7.0)],
        1,
        [_p("ME", 1), _p("MO", 6)],
    ),
    (
        "ME-MO-C05",
        3,  # Gemini: MO owns 2
        [_p("MO", 4)],
        1,  # Aries: MO owns 4
        [_p("MO", 4)],
        None,
        [_p("MO", 4)],
    ),
    # ── Ch. 58: ME–MA ────────────────────────────────────────────────────
    (
        "ME-MA-C01",
        1,
        [_p("MA", 10)],  # Capricorn = EXALTED
        1,
        _full_chart(_p("MA", 6), default_sign=3),
        2,  # Taurus lagna so lagna lord is VE (missing from chart -> UNKNOWN)
        [_p("MA", 7)],  # house 6 from Taurus
    ),
    (
        "ME-MA-C02",
        1,
        [_p("MA", 8), _p("SA", 8)],
        1,
        _full_chart(_p("MA", 8), default_sign=3),
        1,
        [_p("MA", 8)],
    ),
    (
        "ME-MA-C03",
        1,
        [_p("ME", 1), _p("MA", 11), _p("JU", 5)],
        1,
        _full_chart(_p("ME", 1), _p("MA", 11), default_sign=2),  # JU in 2 doesn't aspect 11
        1,
        [_p("ME", 1), _p("MA", 11)],
    ),
    (
        "ME-MA-C04",
        1,
        [_p("ME", 1), _p("MA", 12), _p("RA", 12)],
        1,
        _full_chart(_p("ME", 1), _p("MA", 12), default_sign=3),
        1,
        [_p("ME", 1), _p("MA", 12)],
    ),
    (
        "ME-MA-C05",
        7,  # Libra: MA owns 2, 7
        [_p("MA", 1)],
        1,  # Aries: MA owns 1, 8
        [_p("MA", 1)],
        None,
        [_p("MA", 1)],
    ),
    # ── Ch. 58: ME–RA ────────────────────────────────────────────────────
    (
        "ME-RA-C01",
        1,
        [_p("RA", 11)],  # Aquarius
        1,
        [_p("RA", 8)],  # Scorpio = house 8, not in [1,11,6,2]
        1,
        [],
    ),
    (
        "ME-RA-C02",
        1,
        [_p("RA", 10)],
        1,
        [_p("RA", 4)],
        1,
        [],
    ),
    (
        "ME-RA-C03",
        1,
        [_p("RA", 10), _p("VE", 10)],
        1,
        _full_chart(_p("RA", 10), default_sign=4),
        1,
        [_p("RA", 10)],
    ),
    (
        "ME-RA-C04",
        1,
        [_p("ME", 1), _p("RA", 8), _p("SA", 8)],
        1,
        _full_chart(_p("ME", 1), _p("RA", 8), default_sign=3),
        1,
        [_p("ME", 1), _p("RA", 8)],
    ),
    (
        "ME-RA-C05",
        1,
        [_p("RA", 2)],
        1,
        [_p("RA", 5)],
        1,
        [],
    ),
    # ── Ch. 58: ME–JU ────────────────────────────────────────────────────
    (
        "ME-JU-C01",
        1,
        [_p("JU", 4)],  # Cancer = EXALTED
        1,
        [_p("JU", 6, dignity="ENEMY")],
        1,
        [],
    ),
    (
        "ME-JU-C02",
        1,
        [_p("JU", 10)],  # Capricorn = DEBILITATED
        1,
        _full_chart(_p("JU", 4, combust=False), default_sign=5),
        1,
        [_p("JU", 4)],
    ),
    (
        "ME-JU-C03",
        1,
        [_p("ME", 1), _p("JU", 5, shadbala_rupas=7.0)],  # req 6.5
        1,
        [_p("ME", 1), _p("JU", 5, shadbala_rupas=5.5)],
        1,
        [_p("ME", 1), _p("JU", 5)],
    ),
    (
        "ME-JU-C04",
        1,
        [_p("ME", 1), _p("JU", 12, shadbala_rupas=5.0)],
        1,
        [_p("ME", 1), _p("JU", 12, shadbala_rupas=7.0)],
        1,
        [_p("ME", 1), _p("JU", 12)],
    ),
    (
        "ME-JU-C05",
        8,  # Scorpio: JU owns 2, 5
        [_p("JU", 9)],
        1,  # Aries: JU owns 9, 12; JU in 9
        [_p("JU", 9)],
        None,
        [_p("JU", 9)],
    ),
    # ── Ch. 58: ME–SA ────────────────────────────────────────────────────
    (
        "ME-SA-C01",
        1,
        [_p("SA", 7)],  # Libra = EXALTED
        1,
        [_p("SA", 6)],
        1,
        [],
    ),
    (
        "ME-SA-C02",
        1,
        [_p("ME", 1), _p("SA", 8)],
        1,
        [_p("ME", 1), _p("SA", 6)],
        1,
        [_p("ME", 1)],
    ),
    (
        "ME-SA-C03",
        9,  # Sagittarius: SA owns 2, 3
        [_p("SA", 10)],
        1,  # Aries: SA owns 10, 11
        [_p("SA", 10)],
        None,
        [_p("SA", 10)],
    ),
]


def test_me_md_c02_negative_no_jupiter_aspect() -> None:
    """Explicit check: JU in sign 10 aspects sign 6 via 9th drishti, so place JU in sign 3 instead."""
    cl = _by_id("ME-MD-C02")
    neg = _full_chart(_p("ME", 6), default_sign=3)  # 3->6 is 4th house (only MA aspects 6)
    res = evaluate_clause(cl, neg, lagna_sign=1)
    assert res["status"] == "NO_MATCH"


@pytest.mark.parametrize("cid,pos_l,pos_p,neg_l,neg_p,miss_l,miss_p", _FIXTURES)
def test_mercury_clause_pos_neg_missing(
    cid: str,
    pos_l: int,
    pos_p: list[dict[str, Any]],
    neg_l: int,
    neg_p: list[dict[str, Any]],
    miss_l: int | None,
    miss_p: list[dict[str, Any]],
) -> None:
    cl = _by_id(cid)
    assert evaluate_clause(cl, pos_p, lagna_sign=pos_l)["status"] == "MATCH"
    if cid == "ME-MD-C02":
        # JU in sign 10 casts 9th aspect to sign 6; use default_sign=3 for true NO_MATCH.
        neg_p = _full_chart(_p("ME", 6), default_sign=3)
    assert evaluate_clause(cl, neg_p, lagna_sign=neg_l)["status"] == "NO_MATCH"
    assert evaluate_clause(cl, miss_p, lagna_sign=miss_l)["status"] == "UNKNOWN"


def test_me_md_c05_unconditional_timing_clause() -> None:
    cl = _by_id("ME-MD-C05")
    assert cl["unconditional"] is True
    assert cl["timing_notes"]
    assert evaluate_clause(cl, [], lagna_sign=1)["status"] == "MATCH"
    dirs = {o["direction"] for o in cl["outcomes"]}
    assert dirs == {"SUPPORT", "CAUTION"}


def test_me_ke_c04_shadow_lordship_ambiguity() -> None:
    cl = _by_id("ME-KE-C04")
    assert cl["ambiguities"]
    assert cl["remedy"] is not None
    # Ketu has no canonical whole-sign ownership in OWN_SIGNS
    for lagna in range(1, 13):
        assert evaluate_clause(cl, [_p("KE", 1)], lagna_sign=lagna)["status"] == "NO_MATCH"
    assert evaluate_clause(cl, [_p("KE", 1)], lagna_sign=None)["status"] == "UNKNOWN"


def test_all_44_clauses_covered_by_tests() -> None:
    all_ids = {c["clause_id"] for c in _load_all_mercury_clauses()}
    tested_ids = {row[0] for row in _FIXTURES} | {"ME-MD-C05", "ME-KE-C04"}
    assert all_ids == tested_ids


def test_mercury_all_12_ascendants_no_unsupported_or_invalid() -> None:
    clauses = _load_all_mercury_clauses()
    for lagna in range(1, 13):
        planets = [
            _p(g, ((lagna + i) % 12) + 1, shadbala_rupas=6.6, combust=False, functional_nature="NEUTRAL")
            for i, g in enumerate(ALL_GRAHAS)
        ]
        for cl in clauses:
            res = evaluate_clause(cl, planets, lagna_sign=lagna)
            assert res["status"] in ("MATCH", "NO_MATCH", "UNKNOWN"), f"{cl['clause_id']} -> {res['status']}"
            assert res["scoring_eligibility"] is False
