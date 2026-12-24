"""V8.9 Independent Semantic, Boundary & Schema Tests for Venus Mahadasha.

Loads all 10 JSON files directly from `src/parashar/knowledge/classical/venus/`
and verifies every single clause with positive (MATCH), negative (NO_MATCH),
and missing-fact (UNKNOWN) cases via `evaluate_clause()`.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from parashar.knowledge.dasha_clause_evaluator import evaluate_clause

VENUS_DIR = Path(__file__).resolve().parents[1] / "src" / "parashar" / "knowledge" / "classical" / "venus"
EXPECTED_FILES = {
    "venus_md.json",
    "venus_venus.json",
    "venus_sun.json",
    "venus_moon.json",
    "venus_mars.json",
    "venus_rahu.json",
    "venus_jupiter.json",
    "venus_saturn.json",
    "venus_mercury.json",
    "venus_ketu.json",
}


def _load_venus_clauses() -> list[dict[str, Any]]:
    clauses: list[dict[str, Any]] = []
    for path in sorted(VENUS_DIR.glob("*.json")):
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
    return next(c for c in _load_venus_clauses() if c["clause_id"] == cid)


def _p(pid: str, sign: int, **kw: Any) -> dict[str, Any]:
    return {"id": pid, "sign": sign, **kw}


def _neg(*planets: dict[str, Any], default_sign: int = 3) -> list[dict[str, Any]]:
    """Build a complete 9-graha chart so negative conjunction/aspect checks are conclusive."""
    by_id = {p["id"]: p for p in planets}
    return [
        by_id.get(g, _p(g, default_sign))
        for g in ("SU", "MO", "MA", "ME", "JU", "VE", "SA", "RA", "KE")
    ]


def test_venus_files_and_schema_integrity() -> None:
    actual_files = {p.name for p in VENUS_DIR.glob("*.json")}
    assert actual_files == EXPECTED_FILES
    clauses = _load_venus_clauses()
    assert len(clauses) == 48
    total_outcomes = 0
    for cl in clauses:
        assert cl["md"] == "VE"
        assert cl["expert_review_status"] == "NOT_REVIEWED"
        assert cl["scoring_eligibility"] is False
        assert cl["status"] == "IMPLEMENTED_PENDING_SME"
        assert cl["chapter"] in (47, 60)
        assert cl["outcomes"], f"{cl['clause_id']} has no outcomes"
        for out in cl["outcomes"]:
            total_outcomes += 1
            assert out["direction"] in ("SUPPORT", "CAUTION")
            assert out["en"].strip() and out["hi"].strip()
            assert out["expert_review_status"] == "NOT_REVIEWED"
            assert out["scoring_eligibility"] is False
            assert isinstance(out["event_keys"], list)
    assert total_outcomes == 181


def test_notable_source_ambiguities_and_remedies_preserved() -> None:
    # VE-SU-C01 v.12 Chowkhamba wording discrepancy
    su12 = _by_id("VE-SU-C01")
    assert any("Chowkhamba" in a for a in su12["ambiguities"])
    # VE-SA-C03 v.55-57 explicit 11th house inclusion (not 6th)
    sa_adv = _by_id("VE-SA-C03")
    assert any("11th" in a for a in sa_adv["ambiguities"])
    # VE-KE-C01 v.67-68 Ketu positional strength remark
    ke1 = _by_id("VE-KE-C01")
    assert any("positional strength" in a for a in ke1["ambiguities"])
    # Maraka remedies preserved
    for cid in (
        "VE-MD-C05",
        "VE-VE-C05",
        "VE-SU-C04",
        "VE-RA-C07",
        "VE-JU-C03",
        "VE-SA-C05",
        "VE-ME-C06",
        "VE-KE-C05",
    ):
        remedy = _by_id(cid)["remedy"]
        assert remedy and remedy.get("en") and remedy.get("hi"), f"Missing remedy on {cid}"


# Fixtures: (clause_id, pos_lagna, pos_planets, neg_lagna, neg_planets, miss_lagna, miss_planets)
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
    # --- Venus MD (Ch. 47 v. 78-89) ---
    ("VE-MD-C01", 1, [_p("VE", 12)], 1, [_p("VE", 6, dignity="DEBILITATED")], 1, []),
    ("VE-MD-C02", 1, [_p("VE", 7, dignity="MOOLATRIKONA")], 1, [_p("VE", 2, dignity="OWN")], 1, []),
    ("VE-MD-C03", 1, [_p("VE", 8)], 1, [_p("VE", 1)], 1, []),
    ("VE-MD-C04", 11, [_p("VE", 2)], 1, [_p("VE", 4)], None, [_p("VE", 2)]),  # Aquarius Lagna: VE owns 4,9; H4=Taurus(2)
    ("VE-MD-C05", 1, [_p("VE", 3)], 2, [_p("VE", 3)], None, [_p("VE", 3)]),  # Aries: VE owns 2,7; Taurus: VE owns 1,6
    # --- Venus–Venus (Ch. 60 v. 1-11) ---
    ("VE-VE-C01", 1, [_p("VE", 1, shadbala_rupas=6.0)], 1, [_p("VE", 1, shadbala_rupas=4.5)], 1, [_p("VE", 1)]),
    ("VE-VE-C02", 1, [_p("VE", 3, d9_sign=12)], 1, [_p("VE", 3, d9_sign=1)], 1, [_p("VE", 3)]),
    (
        "VE-VE-C03",
        1,
        _neg(_p("VE", 3, d9_sign=6), _p("JU", 3), default_sign=1),
        1,
        _neg(_p("VE", 3, d9_sign=1), _p("JU", 6), default_sign=1),
        1,
        [_p("VE", 3)],
    ),
    (
        "VE-VE-C04",
        1,
        _neg(_p("VE", 8), _p("SA", 8), default_sign=2),
        1,
        _neg(_p("VE", 8), default_sign=3),
        1,
        [_p("VE", 8)],
    ),
    ("VE-VE-C05", 1, [_p("VE", 5)], 3, [_p("VE", 5)], None, [_p("VE", 5)]),
    # --- Venus–Sun (Ch. 60 v. 12-20) ---
    ("VE-SU-C01", 1, [_p("SU", 5)], 1, [_p("SU", 1)], 1, []),
    ("VE-SU-C02", 1, [_p("VE", 1), _p("SU", 11)], 1, [_p("VE", 1), _p("SU", 6)], 1, [_p("VE", 1)]),
    ("VE-SU-C03", 1, [_p("SU", 8)], 1, [_p("SU", 1)], 1, []),
    ("VE-SU-C04", 4, [_p("SU", 1)], 1, [_p("SU", 1)], None, [_p("SU", 1)]),  # Cancer: SU owns 2
    # --- Venus–Moon (Ch. 60 v. 21-29) ---
    ("VE-MO-C01", 1, [_p("MO", 2)], 1, _neg(_p("MO", 8), default_sign=3), 1, []),
    ("VE-MO-C02", 1, [_p("VE", 1), _p("MO", 6)], 1, [_p("VE", 1), _p("MO", 2, combust=False)], 1, [_p("VE", 1)]),
    ("VE-MO-C03", 1, [_p("VE", 1), _p("MO", 3)], 1, [_p("VE", 1), _p("MO", 6)], 1, [_p("VE", 1)]),
    ("VE-MO-C04", 1, [_p("VE", 1), _p("MO", 3, ad_phase="START")], 1, [_p("VE", 1), _p("MO", 3, ad_phase="END")], 1, [_p("VE", 1), _p("MO", 3)]),
    ("VE-MO-C05", 1, [_p("VE", 1), _p("MO", 3, ad_phase="END")], 1, [_p("VE", 1), _p("MO", 3, ad_phase="START")], 1, [_p("VE", 1), _p("MO", 3)]),
    # --- Venus–Mars (Ch. 60 v. 30-35) ---
    ("VE-MA-C01", 1, [_p("MA", 10)], 1, _neg(_p("MA", 6), default_sign=2), 1, []),
    ("VE-MA-C02", 1, [_p("VE", 1), _p("MA", 8)], 1, [_p("VE", 1), _p("MA", 3)], 1, [_p("VE", 1)]),
    ("VE-MA-C03", 7, [_p("MA", 1)], 1, [_p("MA", 1)], None, [_p("MA", 1)]),  # Libra: MA owns 2,7
    # --- Venus–Rahu (Ch. 60 v. 36-44) ---
    ("VE-RA-C01", 1, [_p("RA", 4)], 1, _neg(_p("RA", 8), default_sign=1), 1, []),
    ("VE-RA-C02", 1, [_p("RA", 6)], 1, [_p("RA", 8)], 1, []),
    ("VE-RA-C03", 1, [_p("RA", 3, ad_phase="START")], 1, [_p("RA", 3, ad_phase="END")], 1, [_p("RA", 3)]),
    ("VE-RA-C04", 1, [_p("RA", 10, ad_phase="END")], 1, [_p("RA", 10, ad_phase="START")], 1, [_p("RA", 10)]),
    ("VE-RA-C05", 1, [_p("RA", 11)], 1, [_p("RA", 2)], 1, []),
    (
        "VE-RA-C06",
        1,
        _neg(_p("VE", 1), _p("RA", 8), _p("MA", 8), default_sign=3),
        1,
        _neg(_p("VE", 1), _p("RA", 8), default_sign=3),
        1,
        [_p("VE", 1)],
    ),
    ("VE-RA-C07", 1, [_p("RA", 2)], 1, _neg(_p("RA", 3), _p("VE", 4), default_sign=5), None, [_p("RA", 3)]),
    # --- Venus–Jupiter (Ch. 60 v. 45-51) ---
    ("VE-JU-C01", 1, [_p("VE", 1), _p("JU", 4)], 1, [_p("VE", 1), _p("JU", 6)], 1, [_p("VE", 1)]),
    (
        "VE-JU-C02",
        1,
        _neg(_p("VE", 1), _p("JU", 6), _p("SA", 6), default_sign=2),
        1,
        _neg(_p("VE", 1), _p("JU", 6), default_sign=2),
        1,
        [_p("VE", 1)],
    ),
    ("VE-JU-C03", 6, [_p("JU", 1)], 1, [_p("JU", 1)], None, [_p("JU", 1)]),  # Virgo: JU owns 4,7
    # --- Venus–Saturn (Ch. 60 v. 52-59) ---
    ("VE-SA-C01", 1, [_p("SA", 7)], 1, [_p("SA", 6, d9_sign=1)], 1, []),
    ("VE-SA-C02", 1, [_p("SA", 1)], 1, [_p("SA", 7)], 1, []),
    ("VE-SA-C03", 1, [_p("VE", 1), _p("SA", 11)], 1, [_p("VE", 1), _p("SA", 6)], 1, [_p("VE", 1)]),  # 11th IS adverse; 6th is NOT!
    ("VE-SA-C04", 1, [_p("VE", 1), _p("SA", 11, ad_phase="START")], 1, [_p("VE", 1), _p("SA", 11, ad_phase="END")], 1, [_p("VE", 1), _p("SA", 11)]),
    ("VE-SA-C05", 9, [_p("SA", 1)], 1, [_p("SA", 1)], None, [_p("SA", 1)]),  # Sagittarius: SA owns 2,3
    # --- Venus–Mercury (Ch. 60 v. 60-66) ---
    ("VE-ME-C01", 1, [_p("VE", 1), _p("ME", 6)], 1, [_p("VE", 1), _p("ME", 8)], 1, [_p("VE", 1)]),
    (
        "VE-ME-C02",
        1,
        _neg(_p("VE", 1), _p("ME", 8, shadbala_rupas=8.0), default_sign=2),
        1,
        _neg(_p("VE", 1), _p("ME", 3, shadbala_rupas=8.0), default_sign=2),
        1,
        [_p("VE", 1)],
    ),
    (
        "VE-ME-C03",
        1,
        _neg(_p("VE", 1), _p("ME", 8, ad_phase="START", shadbala_rupas=8.0), default_sign=2),
        1,
        _neg(_p("VE", 1), _p("ME", 8, ad_phase="END", shadbala_rupas=8.0), default_sign=2),
        1,
        [_p("VE", 1), _p("ME", 8, shadbala_rupas=8.0)],
    ),
    (
        "VE-ME-C04",
        1,
        _neg(_p("VE", 1), _p("ME", 8, ad_phase="MIDDLE", shadbala_rupas=8.0), default_sign=2),
        1,
        _neg(_p("VE", 1), _p("ME", 8, ad_phase="START", shadbala_rupas=8.0), default_sign=2),
        1,
        [_p("VE", 1), _p("ME", 8, shadbala_rupas=8.0)],
    ),
    (
        "VE-ME-C05",
        1,
        _neg(_p("VE", 1), _p("ME", 8, ad_phase="END", shadbala_rupas=8.0), default_sign=2),
        1,
        _neg(_p("VE", 1), _p("ME", 8, ad_phase="MIDDLE", shadbala_rupas=8.0), default_sign=2),
        1,
        [_p("VE", 1), _p("ME", 8, shadbala_rupas=8.0)],
    ),
    ("VE-ME-C06", 5, [_p("ME", 1)], 1, [_p("ME", 1)], None, [_p("ME", 1)]),  # Leo: ME owns 2,11
    # --- Venus–Ketu (Ch. 60 v. 67-74) ---
    (
        "VE-KE-C01",
        4,
        _neg(_p("KE", 10), _p("MA", 10), default_sign=2),  # Cancer: MA is Yogakaraka
        4,
        _neg(_p("KE", 1), _p("MA", 2), default_sign=2),
        4,
        [_p("KE", 1)],
    ),
    (
        "VE-KE-C02",
        4,
        _neg(_p("KE", 10, ad_phase="MIDDLE"), _p("MA", 10), default_sign=2),
        4,
        _neg(_p("KE", 10, ad_phase="START"), _p("MA", 10), default_sign=2),
        4,
        [_p("KE", 10), _p("MA", 10)],
    ),
    (
        "VE-KE-C03",
        4,
        _neg(_p("KE", 10, ad_phase="END"), _p("MA", 10), default_sign=2),
        4,
        _neg(_p("KE", 10, ad_phase="MIDDLE"), _p("MA", 10), default_sign=2),
        4,
        [_p("KE", 10), _p("MA", 10)],
    ),
    (
        "VE-KE-C04",
        1,
        _neg(_p("VE", 1), _p("KE", 8), default_sign=3),
        1,
        _neg(_p("VE", 1), _p("KE", 2), default_sign=4),
        1,
        [_p("VE", 1)],
    ),
    ("VE-KE-C05", 1, [_p("KE", 7)], 1, _neg(_p("KE", 3), _p("VE", 4), default_sign=5), None, [_p("KE", 3)]),
]


def test_fixture_list_covers_every_venus_clause() -> None:
    expected = {c["clause_id"] for c in _load_venus_clauses()}
    covered = {row[0] for row in _FIXTURES}
    assert covered == expected


@pytest.mark.parametrize(
    "cid,pos_lagna,pos_planets,neg_lagna,neg_planets,miss_lagna,miss_planets",
    _FIXTURES,
    ids=[row[0] for row in _FIXTURES],
)
def test_clause_positive_negative_missing(
    cid: str,
    pos_lagna: int | None,
    pos_planets: list[dict[str, Any]],
    neg_lagna: int | None,
    neg_planets: list[dict[str, Any]],
    miss_lagna: int | None,
    miss_planets: list[dict[str, Any]],
) -> None:
    cl = _by_id(cid)
    pos = evaluate_clause(cl, pos_planets, lagna_sign=pos_lagna)
    neg = evaluate_clause(cl, neg_planets, lagna_sign=neg_lagna)
    miss = evaluate_clause(cl, miss_planets, lagna_sign=miss_lagna)
    assert pos["status"] == "MATCH", f"{cid} pos failed: {pos['trace']}"
    assert len(pos["activated_outcomes"]) == len(cl["outcomes"])
    assert neg["status"] == "NO_MATCH", f"{cid} neg failed: {neg['trace']}"
    assert neg["activated_outcomes"] == []
    assert miss["status"] == "UNKNOWN", f"{cid} miss failed: {miss['trace']}"
    assert miss["activated_outcomes"] == []
