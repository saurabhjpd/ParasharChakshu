"""V8.8 Independent Semantic, Schema & Missing-Fact Tests for Ketu Mahadasha."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from parashar.knowledge.dasha_clause_evaluator import evaluate_clause

KETU_DIR = Path(__file__).resolve().parents[1] / "src" / "parashar" / "knowledge" / "classical" / "ketu"

EXPECTED_FILES = {
    "ketu_md.json",
    "ketu_ketu.json",
    "ketu_venus.json",
    "ketu_sun.json",
    "ketu_moon.json",
    "ketu_mars.json",
    "ketu_rahu.json",
    "ketu_jupiter.json",
    "ketu_saturn.json",
    "ketu_mercury.json",
}

ALL_GRAHAS = ("SU", "MO", "MA", "ME", "JU", "VE", "SA", "RA", "KE")


def _load_ketu_clauses() -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for path in sorted(KETU_DIR.glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        for cl in data["clauses"]:
            period = cl["period"]
            src = cl["source"]
            out.append(
                {
                    **cl,
                    "chapter": src["chapter"],
                    "verse_start": src["verse_start"],
                    "verse_end": src["verse_end"],
                    "md": period["md"],
                    "ad": period["ad"],
                    "pd": period["pd"],
                }
            )
    return out


def _by_id(cid: str) -> dict[str, Any]:
    return next(c for c in _load_ketu_clauses() if c["clause_id"] == cid)


def _p(pid: str, sign: int, **kw: Any) -> dict[str, Any]:
    return {"id": pid, "sign": sign, **kw}


def _neg(*planets: dict[str, Any], default_sign: int = 3) -> list[dict[str, Any]]:
    """Complete 9-graha chart so negative conjunction/aspect checks are conclusive."""
    by_id = {p["id"]: p for p in planets}
    return [by_id.get(g, _p(g, default_sign)) for g in ALL_GRAHAS]


def test_ketu_files_and_schema_invariants() -> None:
    present = {p.name for p in KETU_DIR.glob("*.json")}
    assert present == EXPECTED_FILES

    clauses = _load_ketu_clauses()
    assert len(clauses) == 47
    ids = [c["clause_id"] for c in clauses]
    assert len(ids) == len(set(ids))

    for cl in clauses:
        assert cl["expert_review_status"] == "NOT_REVIEWED"
        assert cl["scoring_eligibility"] is False
        assert cl["md"] == "KE"
        assert cl["chapter"] in (47, 59)
        assert cl["outcomes"], f"{cl['clause_id']} has no outcomes"
        for out in cl["outcomes"]:
            assert out["expert_review_status"] == "NOT_REVIEWED"
            assert out["scoring_eligibility"] is False
            assert out["direction"] in ("SUPPORT", "CAUTION")
            assert isinstance(out["event_keys"], list)
            assert out["en"].strip() and out["hi"].strip()


def test_ketu_md_unconditional_timing_clause() -> None:
    cl = _by_id("KE-MD-C03")
    assert cl["unconditional"] is True
    res = evaluate_clause(cl, [], lagna_sign=1)
    assert res["status"] == "MATCH"
    assert res["scoring_eligibility"] is False
    dirs = {o["direction"] for o in res["activated_outcomes"]}
    assert dirs == {"SUPPORT", "CAUTION"}


# Independent fixtures: (clause_id, pos_lagna, pos_planets, neg_lagna, neg_planets, miss_lagna, miss_planets)
_FIXTURES: list[
    tuple[
        str,
        int | None,
        list[dict[str, Any]],
        int | None,
        list[dict[str, Any]],
        int | None,
        list[dict[str, Any]],
    ]
] = [
    # --- Ketu MD (Ch. 47 v. 71-77) ---
    ("KE-MD-C01", 1, [_p("KE", 1)], 12, [_p("KE", 1)], 1, []),
    ("KE-MD-C02", 1, [_p("KE", 3)], 1, [_p("KE", 2)], 1, []),
    ("KE-MD-C04", 1, [_p("KE", 8)], 1, _neg(_p("KE", 1), default_sign=2), 1, []),
    # --- Ketu-Ketu (Ch. 59 v. 1-6) ---
    ("KE-KE-C01", 1, [_p("KE", 4)], 1, _neg(_p("KE", 2), default_sign=6), 1, []),
    ("KE-KE-C02", 1, [_p("KE", 2)], 1, [_p("KE", 3)], 1, []),
    ("KE-KE-C03", 1, [_p("KE", 7)], 1, _neg(_p("KE", 3), default_sign=6), 1, []),
    # --- Ketu-Venus (Ch. 59 v. 7-15) ---
    ("KE-VE-C01", 1, [_p("VE", 12)], 1, _neg(_p("VE", 6), default_sign=4), 1, []),
    (
        "KE-VE-C02",
        1,
        [_p("VE", 1), _p("SA", 1), _p("JU", 1)],
        1,
        _neg(_p("VE", 1), _p("SA", 1), _p("JU", 2)),
        1,
        [_p("VE", 1), _p("SA", 1)],
    ),
    ("KE-VE-C03", 1, [_p("KE", 1), _p("VE", 3)], 1, [_p("KE", 1), _p("VE", 6)], 1, [_p("VE", 3)]),
    ("KE-VE-C04", 1, [_p("KE", 1), _p("VE", 8)], 1, [_p("KE", 1), _p("VE", 3)], 1, [_p("VE", 8)]),
    ("KE-VE-C05", 1, [_p("VE", 6)], 1, [_p("VE", 12)], 1, []),
    ("KE-VE-C06", 1, [_p("VE", 1)], 2, [_p("VE", 1)], None, [_p("VE", 1)]),
    # --- Ketu-Sun (Ch. 59 v. 16-24) ---
    ("KE-SU-C01", 1, [_p("SU", 1)], 1, _neg(_p("SU", 7), default_sign=2), 1, []),
    (
        "KE-SU-C02",
        1,
        [_p("SU", 8), _p("SA", 8)],
        1,
        _neg(_p("SU", 8), default_sign=3),
        1,
        [_p("SU", 8)],
    ),
    ("KE-SU-C03", 1, [_p("KE", 1), _p("SU", 2)], 1, [_p("KE", 1), _p("SU", 6)], 1, [_p("SU", 2)]),
    (
        "KE-SU-C04",
        1,
        [_p("KE", 1), _p("SU", 12), _p("MA", 12)],
        1,
        _neg(_p("KE", 1), _p("SU", 12), default_sign=3),
        1,
        [_p("KE", 1), _p("SU", 12)],
    ),
    ("KE-SU-C05", 4, [_p("SU", 1)], 1, [_p("SU", 1)], None, [_p("SU", 1)]),
    # --- Ketu-Moon (Ch. 59 v. 25-36) ---
    ("KE-MO-C01", 1, [_p("MO", 4)], 1, [_p("MO", 8)], 1, []),
    (
        "KE-MO-C02",
        1,
        [_p("MO", 4, longitude=100.0), _p("SU", 1, longitude=10.0)],
        1,
        [_p("MO", 4, longitude=100.0), _p("SU", 9, longitude=250.0)],
        1,
        [_p("MO", 4)],
    ),
    ("KE-MO-C03", 1, [_p("MO", 8)], 1, [_p("MO", 4)], 1, []),
    (
        "KE-MO-C04",
        1,
        [_p("KE", 1), _p("MO", 11, shadbala_rupas=6.5)],
        1,
        [_p("KE", 1), _p("MO", 11, shadbala_rupas=5.0)],
        1,
        [_p("KE", 1), _p("MO", 11)],
    ),
    ("KE-MO-C05", 1, [_p("KE", 1), _p("MO", 6)], 1, [_p("KE", 1), _p("MO", 5)], 1, [_p("MO", 6)]),
    ("KE-MO-C06", 3, [_p("MO", 1)], 1, [_p("MO", 1)], None, [_p("MO", 1)]),
    # --- Ketu-Mars (Ch. 59 v. 37-44) ---
    ("KE-MA-C01", 1, [_p("MA", 10)], 1, _neg(_p("MA", 4), default_sign=2), 1, []),
    (
        "KE-MA-C02",
        1,
        [_p("MA", 5), _p("JU", 5)],
        1,
        _neg(_p("MA", 5), _p("JU", 6), _p("SA", 7)),
        1,
        [_p("MA", 5)],
    ),
    ("KE-MA-C03", 1, [_p("KE", 1), _p("MA", 3)], 1, [_p("KE", 1), _p("MA", 2)], 1, [_p("MA", 3)]),
    ("KE-MA-C04", 1, [_p("KE", 1), _p("MA", 2)], 1, [_p("KE", 1), _p("MA", 6)], 1, [_p("MA", 2)]),
    ("KE-MA-C05", 7, [_p("MA", 1)], 1, [_p("MA", 1)], None, [_p("MA", 1)]),
    # --- Ketu-Rahu (Ch. 59 v. 45-50) ---
    ("KE-RA-C01", 1, [_p("RA", 2)], 1, [_p("RA", 8)], 1, []),
    (
        "KE-RA-C02",
        1,
        [_p("RA", 8), _p("SA", 8)],
        1,
        _neg(_p("RA", 8), default_sign=3),
        1,
        [_p("RA", 8)],
    ),
    ("KE-RA-C03", 1, [_p("RA", 7)], 1, [_p("RA", 3)], 1, []),
    # --- Ketu-Jupiter (Ch. 59 v. 51-60) ---
    ("KE-JU-C01", 1, [_p("JU", 4)], 1, _neg(_p("JU", 10), default_sign=3), 1, []),
    ("KE-JU-C02", 1, [_p("JU", 10)], 1, [_p("JU", 4)], 1, []),
    (
        "KE-JU-C03",
        1,
        [_p("KE", 1), _p("JU", 9), _p("VE", 9)],
        1,
        _neg(_p("KE", 1), _p("JU", 9), default_sign=3),
        1,
        [_p("KE", 1), _p("JU", 9)],
    ),
    ("KE-JU-C04", 6, [_p("JU", 1)], 1, [_p("JU", 1)], None, [_p("JU", 1)]),
    # --- Ketu-Saturn (Ch. 59 v. 61-68) ---
    (
        "KE-SA-C01",
        1,
        [_p("SA", 1, shadbala_rupas=4.0)],
        1,
        [_p("SA", 11, shadbala_rupas=6.0)],
        1,
        [_p("SA", 11)],
    ),
    ("KE-SA-C02", 1, [_p("SA", 8)], 1, [_p("SA", 11)], 1, []),
    ("KE-SA-C03", 1, [_p("SA", 7)], 1, _neg(_p("SA", 1), default_sign=3), 1, []),
    (
        "KE-SA-C04",
        1,
        [_p("KE", 1), _p("SA", 6), _p("MA", 6)],
        1,
        _neg(_p("KE", 1), _p("SA", 6), default_sign=3),
        1,
        [_p("KE", 1), _p("SA", 6)],
    ),
    ("KE-SA-C05", 4, [_p("SA", 1)], 1, [_p("SA", 1)], None, [_p("SA", 1)]),
    # --- Ketu-Mercury (Ch. 59 v. 69-79) ---
    ("KE-ME-C01", 1, [_p("ME", 6)], 1, [_p("ME", 12)], 1, []),
    (
        "KE-ME-C02",
        1,
        [_p("ME", 2), _p("JU", 2)],
        1,
        _neg(_p("ME", 2), _p("JU", 3), _p("SA", 4)),
        1,
        [_p("ME", 2)],
    ),
    (
        "KE-ME-C03",
        1,
        [_p("ME", 6), _p("RA", 6)],
        1,
        _neg(_p("ME", 6), default_sign=3),
        1,
        [_p("ME", 6)],
    ),
    ("KE-ME-C04", 1, [_p("KE", 1), _p("ME", 5)], 1, [_p("KE", 1), _p("ME", 6)], 1, [_p("ME", 5)]),
    (
        "KE-ME-C05",
        1,
        [_p("KE", 1), _p("ME", 8, shadbala_rupas=5.0)],
        1,
        [_p("KE", 1), _p("ME", 8, shadbala_rupas=7.5)],
        1,
        [_p("KE", 1), _p("ME", 8)],
    ),
    ("KE-ME-C06", 9, [_p("ME", 1)], 1, [_p("ME", 1)], None, [_p("ME", 1)]),
]


def test_every_conditional_ketu_clause_is_tested() -> None:
    all_ids = {c["clause_id"] for c in _load_ketu_clauses()}
    tested_ids = {row[0] for row in _FIXTURES} | {"KE-MD-C03"}
    assert tested_ids == all_ids


@pytest.mark.parametrize(
    "cid,pos_lagna,pos,neg_lagna,neg,miss_lagna,miss",
    _FIXTURES,
)
def test_ketu_clause_pos_neg_missing(
    cid: str,
    pos_lagna: int | None,
    pos: list[dict[str, Any]],
    neg_lagna: int | None,
    neg: list[dict[str, Any]],
    miss_lagna: int | None,
    miss: list[dict[str, Any]],
) -> None:
    cl = _by_id(cid)
    assert evaluate_clause(cl, pos, lagna_sign=pos_lagna)["status"] == "MATCH", f"{cid} positive failed"
    assert evaluate_clause(cl, neg, lagna_sign=neg_lagna)["status"] == "NO_MATCH", f"{cid} negative failed"
    assert evaluate_clause(cl, miss, lagna_sign=miss_lagna)["status"] == "UNKNOWN", f"{cid} missing failed"


def test_ketu_all_12_ascendants_structural() -> None:
    clauses = _load_ketu_clauses()
    for lagna in range(1, 13):
        planets = [
            _p(g, ((lagna + i) % 12) + 1, shadbala_rupas=6.6, longitude=((lagna + i) * 30.0 + 5.0) % 360.0)
            for i, g in enumerate(ALL_GRAHAS)
        ]
        for cl in clauses:
            res = evaluate_clause(cl, planets, lagna_sign=lagna)
            assert res["status"] in ("MATCH", "NO_MATCH")
            assert res["scoring_eligibility"] is False
