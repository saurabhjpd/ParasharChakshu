"""V8.4 Independent Positive, Negative & Missing-Fact Tests for Mars Mahadasha.

Loads all 10 JSON files directly from `src/parashar/knowledge/classical/mars/`
and tests every single clause (42/42) via `evaluate_clause()`.
No expected values are generated from the evaluator.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from parashar.knowledge.dasha_clause_evaluator import evaluate_clause

MARS_DIR = Path(__file__).resolve().parents[1] / "src" / "parashar" / "knowledge" / "classical" / "mars"
EXPECTED_FILES = {
    "mars_md.json",
    "mars_mars.json",
    "mars_rahu.json",
    "mars_jupiter.json",
    "mars_saturn.json",
    "mars_mercury.json",
    "mars_ketu.json",
    "mars_venus.json",
    "mars_sun.json",
    "mars_moon.json",
}
ALL_GRAHAS = ("SU", "MO", "MA", "ME", "JU", "VE", "SA", "RA", "KE")


def _load_all_mars_clauses() -> list[dict]:
    out: list[dict] = []
    for path in sorted(MARS_DIR.glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        for cl in data.get("clauses", []):
            src = cl.get("source") or {}
            period = cl.get("period") or {}
            out.append(
                {
                    **cl,
                    "chapter": src.get("chapter"),
                    "verse_start": src.get("verse_start"),
                    "verse_end": src.get("verse_end"),
                    "md": period.get("md"),
                    "ad": period.get("ad"),
                    "pd": period.get("pd"),
                    "production_enabled": True,
                }
            )
    return out


_CLAUSES = _load_all_mars_clauses()
_BY_ID = {c["clause_id"]: c for c in _CLAUSES}


def _p(pid: str, sign: int, **kw) -> dict:
    return {"id": pid, "sign": sign, **kw}


def _full(*planets: dict, default_sign: int = 2) -> list[dict]:
    """Build a complete 9-graha chart with unspecified planets parked on default_sign."""
    by_id = {p["id"]: p for p in planets}
    return [by_id.get(g, _p(g, default_sign)) for g in ALL_GRAHAS]


def test_mars_files_schema_and_governance() -> None:
    found = {p.name for p in MARS_DIR.glob("*.json")}
    assert found == EXPECTED_FILES
    assert len(_CLAUSES) == 42
    total_outcomes = sum(len(c["outcomes"]) for c in _CLAUSES)
    assert total_outcomes == 194

    for cl in _CLAUSES:
        assert cl["expert_review_status"] == "NOT_REVIEWED"
        assert cl["scoring_eligibility"] is False
        assert cl["md"] == "MA"
        assert cl["source"]["chapter"] in (47, 54)
        assert cl["source"]["verse_start"] <= cl["source"]["verse_end"]
        assert cl["outcomes"]
        for out in cl["outcomes"]:
            assert out["direction"] in ("SUPPORT", "CAUTION", "NEUTRAL")
            assert out["en"].strip()
            assert out["hi"].strip()
            assert isinstance(out["event_keys"], list)
            assert out["expert_review_status"] == "NOT_REVIEWED"
            assert out["scoring_eligibility"] is False


# Tuple: (clause_id, pos_lagna, pos_planets, neg_lagna, neg_planets, miss_lagna, miss_planets)
_FIXTURES: list[tuple[str, int, list[dict], int, list[dict], int | None, list[dict]]] = [
    # --- Ch. 47 Mars MD (3 clauses) ---
    (
        "MA-MD-C01",
        1,
        _full(_p("MA", 10, shadbala_rupas=5.5, d9_sign=2), _p("JU", 10)),
        1,
        _full(_p("MA", 3, shadbala_rupas=5.5, d9_sign=2), _p("JU", 10), default_sign=6),
        1,
        _full(_p("MA", 10, d9_sign=2), _p("JU", 10)),  # missing shadbala -> UNKNOWN
    ),
    (
        "MA-MD-C02",
        1,
        [_p("MA", 3, shadbala_rupas=5.5)],
        1,
        [_p("MA", 3, shadbala_rupas=3.5)],
        1,
        [_p("MA", 3)],
    ),
    (
        "MA-MD-C03",
        1,
        [_p("MA", 4, dignity="DEBILITATED")],
        1,
        # MA in sign 1 (exalted? no, own), strong, all others in sign 2 (12th from MA -> no conj/aspect)
        _full(_p("MA", 1, dignity="OWN", shadbala_rupas=6.0), default_sign=2),
        1,
        _full(_p("MA", 1, dignity="OWN"), default_sign=2),  # missing shadbala -> UNKNOWN
    ),
    # --- Ch. 54 Mars-Mars AD (4 clauses) ---
    (
        "MA-MA-C01",
        1,
        [_p("MA", 9)],
        1,
        _full(_p("MA", 6), default_sign=7),
        1,
        [],
    ),
    (
        "MA-MA-C02",
        1,
        [_p("MA", 10, shadbala_rupas=5.5)],
        1,
        [_p("MA", 3, dignity="ENEMY", d9_sign=3, shadbala_rupas=5.5)],
        1,
        [_p("MA", 10)],  # missing shadbala -> UNKNOWN
    ),
    (
        "MA-MA-C03",
        1,
        [_p("MA", 8)],
        1,
        _full(_p("MA", 1), default_sign=2),
        1,
        [],
    ),
    (
        "MA-MA-C04",
        7,  # Libra Lagna -> Mars owns H2 (Scorpio) & H7 (Aries)
        [_p("MA", 1)],
        1,  # Aries Lagna -> Mars owns H1 & H8
        [_p("MA", 1)],
        None,
        [_p("MA", 1)],
    ),
    # --- Ch. 54 Mars-Rahu AD (4 clauses) ---
    (
        "MA-RA-C01",
        1,
        _full(_p("RA", 2), _p("JU", 2)),
        1,
        _full(_p("RA", 6), default_sign=7),
        1,
        [_p("RA", 2)],  # missing benefic planets for conjunction check
    ),
    (
        "MA-RA-C02",
        1,
        [_p("RA", 12)],
        1,
        _full(_p("RA", 1), default_sign=2),
        1,
        [],
    ),
    (
        "MA-RA-C03",
        1,
        [_p("RA", 2)],
        1,
        [_p("RA", 3)],
        1,
        [],
    ),
    (
        "MA-RA-C04",
        1,
        [_p("RA", 7)],
        1,
        [_p("RA", 6)],
        1,
        [],
    ),
    # --- Ch. 54 Mars-Jupiter AD (4 clauses) ---
    (
        "MA-JU-C01",
        1,
        [_p("JU", 9)],
        1,
        [_p("JU", 6, d9_sign=10)],
        1,
        [],
    ),
    (
        "MA-JU-C02",
        1,
        [_p("MA", 1), _p("JU", 5)],
        1,
        _full(_p("MA", 1), _p("JU", 6, d9_sign=1), default_sign=7),
        1,
        [_p("JU", 6, d9_sign=1)],  # missing MA for HOUSE[MA] & house lords
    ),
    (
        "MA-JU-C03",
        1,
        [_p("JU", 10, dignity="DEBILITATED")],
        1,
        _full(_p("JU", 4, dignity="EXALTED", shadbala_rupas=7.0), default_sign=5),
        1,
        _full(_p("JU", 4, dignity="EXALTED"), default_sign=5),  # missing JU shadbala
    ),
    (
        "MA-JU-C04",
        11,  # Aquarius Lagna -> Jupiter owns H2 (Pisces) & H11
        [_p("JU", 1)],
        1,  # Aries Lagna -> Jupiter owns H9 & H12
        [_p("JU", 1)],
        None,
        [_p("JU", 1)],
    ),
    # --- Ch. 54 Mars-Saturn AD (5 clauses) ---
    (
        "MA-SA-C01",
        1,
        [_p("SA", 10)],
        1,
        _full(_p("SA", 3, d9_sign=1), default_sign=4),
        1,
        [],
    ),
    (
        "MA-SA-C02",
        1,
        [_p("SA", 1, dignity="DEBILITATED")],
        1,
        [_p("SA", 10, dignity="OWN")],
        1,
        [],
    ),
    (
        "MA-SA-C03",
        9,  # Sagittarius Lagna -> Saturn owns H2 (Cap) & H3 (Aq)
        _full(_p("SA", 1), _p("MA", 1)),
        1,  # Aries Lagna -> Saturn owns H10 & H11
        _full(_p("SA", 1), _p("MA", 1)),
        None,
        _full(_p("SA", 1), _p("MA", 1)),
    ),
    (
        "MA-SA-C04",
        1,
        [_p("MA", 1), _p("SA", 11)],
        1,
        [_p("MA", 1), _p("SA", 6)],
        1,
        [_p("SA", 11)],
    ),
    (
        "MA-SA-C05",
        1,
        _full(_p("MA", 1), _p("SA", 8), _p("SU", 8)),
        1,
        _full(_p("MA", 1), _p("SA", 8), default_sign=9),
        1,
        [_p("SA", 8)],
    ),
    # --- Ch. 54 Mars-Mercury AD (6 clauses) ---
    (
        "MA-ME-C01",
        1,
        [_p("ME", 5)],
        1,
        [_p("ME", 6)],
        1,
        [],
    ),
    (
        "MA-ME-C02",
        1,
        [_p("ME", 12, dignity="DEBILITATED")],
        2,  # Taurus Lagna -> Virgo (6) is H5 (not dusthana)
        [_p("ME", 6, dignity="EXALTED", combust=False)],
        2,
        [_p("ME", 6, dignity="EXALTED")],  # missing combust -> UNKNOWN
    ),
    (
        "MA-ME-C03",
        1,
        [_p("ME", 1), _p("MA", 1)],
        1,
        [_p("ME", 1), _p("MA", 2)],
        1,
        [_p("ME", 1)],
    ),
    (
        "MA-ME-C04",
        1,
        [_p("MA", 1), _p("ME", 5)],
        1,
        [_p("MA", 1), _p("ME", 2, dignity="NEUTRAL")],
        1,
        [_p("ME", 2, dignity="NEUTRAL")],
    ),
    (
        "MA-ME-C05",
        1,
        [_p("MA", 1), _p("ME", 8)],
        1,
        _full(_p("MA", 1), _p("ME", 2), default_sign=3),
        1,
        [_p("ME", 2)],
    ),
    (
        "MA-ME-C06",
        5,  # Leo Lagna -> Mercury owns H2 (Virgo) & H11 (Gemini)
        [_p("ME", 1)],
        1,  # Aries Lagna -> Mercury owns H3 & H6
        [_p("ME", 1)],
        None,
        [_p("ME", 1)],
    ),
    # --- Ch. 54 Mars-Ketu AD (4 clauses) ---
    (
        "MA-KE-C01",
        1,
        [_p("KE", 11)],
        1,
        _full(_p("KE", 6), default_sign=7),
        1,
        [],
    ),
    (
        "MA-KE-C02",
        2,  # Taurus Lagna -> Saturn is Yogakaraka (H9 & H10)
        _full(_p("KE", 1), _p("SA", 1)),
        2,
        _full(_p("KE", 1), _p("SA", 2)),
        None,
        _full(_p("KE", 1), _p("SA", 1)),
    ),
    (
        "MA-KE-C03",
        1,
        [_p("MA", 1), _p("KE", 8)],
        1,
        [_p("MA", 1), _p("KE", 2)],
        1,
        [_p("KE", 8)],
    ),
    (
        "MA-KE-C04",
        1,
        [_p("KE", 2)],
        1,
        [_p("KE", 3)],
        1,
        [],
    ),
    # --- Ch. 54 Mars-Venus AD (6 clauses) ---
    (
        "MA-VE-C01",
        1,
        [_p("VE", 12, dignity="EXALTED")],
        1,
        [_p("VE", 6, dignity="DEBILITATED")],
        1,
        [],
    ),
    (
        "MA-VE-C02",
        1,  # Aries Lagna -> Mars is H1 lord
        [_p("VE", 3), _p("MA", 3)],
        1,
        [_p("VE", 3), _p("MA", 4)],
        None,
        [_p("VE", 3), _p("MA", 3)],
    ),
    (
        "MA-VE-C03",
        1,
        [_p("MA", 1), _p("VE", 5)],
        1,
        [_p("MA", 1), _p("VE", 6)],
        1,
        [_p("VE", 5)],
    ),
    (
        "MA-VE-C04",
        1,  # Aries Lagna -> Saturn is H10 lord
        [_p("VE", 3), _p("SA", 3)],
        1,
        [_p("VE", 3), _p("SA", 4)],
        None,
        [_p("VE", 3), _p("SA", 3)],
    ),
    (
        "MA-VE-C05",
        1,
        [_p("MA", 1), _p("VE", 6)],
        1,
        _full(_p("MA", 1), _p("VE", 2), default_sign=3),
        1,
        [_p("VE", 2)],
    ),
    (
        "MA-VE-C06",
        1,  # Aries Lagna -> Venus owns H2 & H7
        [_p("VE", 1)],
        3,  # Gemini Lagna -> Venus owns H5 & H12
        [_p("VE", 1)],
        None,
        [_p("VE", 1)],
    ),
    # --- Ch. 54 Mars-Sun AD (3 clauses) ---
    (
        "MA-SU-C01",
        1,
        [_p("SU", 1, dignity="EXALTED")],
        1,
        _full(_p("SU", 7, dignity="DEBILITATED"), default_sign=8),
        1,
        [],
    ),
    (
        "MA-SU-C02",
        1,
        [_p("MA", 1), _p("SU", 12)],
        1,
        _full(_p("MA", 1), _p("SU", 2), default_sign=3),
        1,
        [_p("SU", 2)],
    ),
    (
        "MA-SU-C03",
        4,  # Cancer Lagna -> Sun owns H2 (Leo)
        [_p("SU", 1)],
        1,  # Aries Lagna -> Sun owns H5
        [_p("SU", 1)],
        None,
        [_p("SU", 1)],
    ),
    # --- Ch. 54 Mars-Moon AD (3 clauses) ---
    (
        "MA-MO-C01",
        1,
        [_p("MO", 2, dignity="EXALTED")],
        1,
        _full(_p("MO", 6, dignity="ENEMY"), default_sign=7),
        1,
        [],
    ),
    (
        "MA-MO-C02",
        1,
        [_p("MO", 8, dignity="DEBILITATED")],
        1,
        [_p("MA", 1), _p("MO", 2, dignity="EXALTED")],
        1,
        [_p("MO", 2, dignity="EXALTED")],  # missing MA for HOUSE[MA]
    ),
    (
        "MA-MO-C03",
        3,  # Gemini Lagna -> Moon owns H2 (Cancer)
        [_p("MO", 1)],
        1,  # Aries Lagna -> Moon owns H4
        [_p("MO", 1)],
        None,
        [_p("MO", 1)],
    ),
]


def test_fixture_covers_every_mars_clause() -> None:
    covered = {row[0] for row in _FIXTURES}
    assert covered == set(_BY_ID.keys()), f"Missing: {set(_BY_ID.keys()) - covered}"


@pytest.mark.parametrize(
    "cid,pos_lagna,pos_planets,neg_lagna,neg_planets,miss_lagna,miss_planets",
    _FIXTURES,
)
def test_mars_clause_pos_neg_missing(
    cid: str,
    pos_lagna: int,
    pos_planets: list[dict],
    neg_lagna: int,
    neg_planets: list[dict],
    miss_lagna: int | None,
    miss_planets: list[dict],
) -> None:
    cl = _BY_ID[cid]
    pos_res = evaluate_clause(cl, pos_planets, lagna_sign=pos_lagna)
    neg_res = evaluate_clause(cl, neg_planets, lagna_sign=neg_lagna)
    miss_res = evaluate_clause(cl, miss_planets, lagna_sign=miss_lagna)

    assert pos_res["status"] == "MATCH", f"{cid} pos failed: {pos_res['trace']}"
    assert len(pos_res["activated_outcomes"]) == len(cl["outcomes"])
    assert neg_res["status"] == "NO_MATCH", f"{cid} neg failed: {neg_res['trace']}"
    assert neg_res["activated_outcomes"] == []
    assert miss_res["status"] == "UNKNOWN", f"{cid} miss failed: {miss_res['trace']}"
    assert miss_res["activated_outcomes"] == []
