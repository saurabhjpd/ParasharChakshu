"""V8.5 Independent Positive, Negative, Missing-Fact & Schema Tests for Jupiter Mahadasha."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from parashar.knowledge.dasha_clause_evaluator import evaluate_clause

JUPITER_DIR = (
    Path(__file__).resolve().parents[1] / "src" / "parashar" / "knowledge" / "classical" / "jupiter"
)
EXPECTED_FILES = {
    "jupiter_md.json",
    "jupiter_jupiter.json",
    "jupiter_saturn.json",
    "jupiter_mercury.json",
    "jupiter_ketu.json",
    "jupiter_venus.json",
    "jupiter_sun.json",
    "jupiter_moon.json",
    "jupiter_mars.json",
    "jupiter_rahu.json",
}
ALL_GRAHAS = ("SU", "MO", "MA", "ME", "JU", "VE", "SA", "RA", "KE")


def _load_all_clauses() -> list[dict]:
    out: list[dict] = []
    for path in sorted(JUPITER_DIR.glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        for cl in data["clauses"]:
            period = cl.get("period") or {}
            src = cl.get("source") or {}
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


def _by_id(cid: str) -> dict:
    return next(c for c in _load_all_clauses() if c["clause_id"] == cid)


def _p(pid: str, sign: int, **kw) -> dict:
    return {"id": pid, "sign": sign, **kw}


def _chart(*planets: dict, default_sign: int = 3) -> list[dict]:
    """Build a complete 9-graha chart so negative conjunction/aspect checks are conclusive."""
    by_id = {p["id"]: p for p in planets}
    return [by_id.get(g, _p(g, default_sign)) for g in ALL_GRAHAS]


def test_jupiter_files_schema_and_governance() -> None:
    files = {p.name for p in JUPITER_DIR.glob("*.json")}
    assert files == EXPECTED_FILES

    clauses = _load_all_clauses()
    assert len(clauses) == 41
    cids = [c["clause_id"] for c in clauses]
    assert len(cids) == len(set(cids))

    total_outcomes = 0
    for cl in clauses:
        assert cl["expert_review_status"] == "NOT_REVIEWED"
        assert cl["scoring_eligibility"] is False
        assert cl["period"]["md"] == "JU"
        assert cl["source"]["chapter"] in (47, 56)
        assert cl["outcomes"]
        for o in cl["outcomes"]:
            total_outcomes += 1
            assert o["expert_review_status"] == "NOT_REVIEWED"
            assert o["scoring_eligibility"] is False
            assert o["direction"] in ("SUPPORT", "CAUTION")
            assert o["en"].strip()
            assert o["hi"].strip()
            assert isinstance(o["event_keys"], list)
    assert total_outcomes == 136


# (clause_id, pos_lagna, pos_planets, neg_lagna, neg_planets, miss_lagna, miss_planets)
_FIXTURES: list[
    tuple[str, int | None, list[dict], int | None, list[dict], int | None, list[dict]]
] = [
    # --- Ch. 47 Jupiter MD ---
    (
        "JU-MD-C01",
        1,
        [_p("JU", 4)],  # exalted Cancer
        1,
        [_p("JU", 3, d9_sign=2)],  # Gemini (enemy, H3), non-exalted/own D9
        1,
        [],
    ),
    (
        "JU-MD-C02",
        1,
        [_p("JU", 10, dignity="DEBILITATED")],  # debilitated Capricorn
        1,
        _chart(_p("JU", 4, combust=False), default_sign=2),
        1,
        [],
    ),
    (
        "JU-MD-C03",
        1,
        [_p("JU", 6, combust=False)],  # 6th from Lagna
        1,
        _chart(_p("JU", 4, combust=False), default_sign=2),
        1,
        [],
    ),
    # --- Ch. 56 JU-JU ---
    (
        "JU-JU-C01",
        1,
        [_p("JU", 9)],  # own sign Sagittarius
        1,
        [_p("JU", 3)],  # Gemini H3
        1,
        [],
    ),
    (
        "JU-JU-C02",
        1,
        [_p("JU", 5, d9_sign=10)],  # debilitated Navamsha (Capricorn)
        1,
        [_p("JU", 4, d9_sign=4)],  # exalted, H4, exalted D9
        1,
        [],
    ),
    (
        "JU-JU-C03",
        8,  # Scorpio: JU owns H2 (9)
        [_p("JU", 1)],
        1,  # Aries: JU owns 9, 12
        [_p("JU", 1)],
        None,
        [_p("JU", 1)],
    ),
    # --- Ch. 56 JU-SA ---
    (
        "JU-SA-C01",
        1,
        [_p("SA", 7, shadbala_rupas=5.5)],  # exalted & strong
        1,
        [_p("SA", 7, shadbala_rupas=3.0)],  # exalted but weak
        1,
        [_p("SA", 7)],  # missing shadbala
    ),
    (
        "JU-SA-C02",
        1,
        [_p("SA", 5, combust=False)],  # Leo = enemy sign for Saturn
        1,
        [_p("SA", 7, combust=False)],  # Libra = exalted, H7
        1,
        [],
    ),
    (
        "JU-SA-C03",
        1,
        [_p("JU", 1), _p("SA", 11)],  # 11th from JU
        1,
        [_p("JU", 1), _p("SA", 6)],  # 6th from JU
        1,
        [_p("JU", 1)],
    ),
    (
        "JU-SA-C04",
        1,
        [_p("JU", 1), _p("SA", 8)],  # 8th from JU
        1,
        _chart(_p("JU", 1), _p("SA", 5), default_sign=2),
        1,
        [_p("JU", 1)],
    ),
    (
        "JU-SA-C05",
        9,  # Sagittarius: SA owns H2 (10)
        [_p("SA", 1)],
        1,  # Aries: SA owns 10, 11
        [_p("SA", 1)],
        None,
        [_p("SA", 1)],
    ),
    # --- Ch. 56 JU-ME ---
    (
        "JU-ME-C01",
        1,
        [_p("ME", 6)],  # exalted Virgo
        1,
        _chart(_p("ME", 2), _p("JU", 1), default_sign=11),  # H2, enemy? no, neutral/friend, not conjunct JU
        1,
        [],
    ),
    (
        "JU-ME-C02",
        1,
        _chart(_p("ME", 1), _p("MA", 7), default_sign=2),  # MA aspects ME (7th)
        1,
        _chart(_p("ME", 1), default_sign=2),  # no malefic aspect
        1,
        [_p("ME", 1)],
    ),
    (
        "JU-ME-C03",
        1,
        [_p("JU", 1), _p("ME", 5)],  # 5th from JU
        1,
        [_p("JU", 1), _p("ME", 2)],  # 2nd from JU, not exalted
        1,
        [_p("JU", 1)],
    ),
    (
        "JU-ME-C04",
        1,
        [_p("JU", 1), _p("ME", 12)],  # 12th from JU
        1,
        _chart(_p("JU", 1), _p("ME", 5), default_sign=2),  # 5th from JU, no malefic conjunct
        1,
        [_p("JU", 1)],
    ),
    (
        "JU-ME-C05",
        1,
        _chart(_p("ME", 6), _p("SA", 6), default_sign=2),  # H6 + conjunct SA
        1,
        _chart(_p("ME", 6), default_sign=2),  # H6 alone (no malefic conjunct)
        1,
        [],
    ),
    (
        "JU-ME-C06",
        1,
        _chart(_p("ME", 1), _p("MA", 1), _p("JU", 7), default_sign=2),  # conjunct MA + aspected by JU
        1,
        _chart(_p("ME", 1), _p("MA", 1), default_sign=2),  # conjunct MA, no benefic aspect
        1,
        [_p("ME", 1)],
    ),
    (
        "JU-ME-C07",
        1,
        _chart(_p("ME", 1), _p("MA", 1), _p("JU", 7), default_sign=2),
        1,
        _chart(_p("ME", 1), _p("MA", 1), default_sign=2),
        1,
        [_p("ME", 1)],
    ),
    (
        "JU-ME-C08",
        2,  # Taurus: ME owns H2 (3)
        [_p("ME", 1)],
        1,  # Aries: ME owns 3, 6
        [_p("ME", 1)],
        None,
        [_p("ME", 1)],
    ),
    # --- Ch. 56 JU-KE ---
    (
        "JU-KE-C01",
        1,
        _chart(_p("KE", 1), _p("JU", 1), default_sign=2),  # conjunct JU
        1,
        _chart(_p("KE", 1), default_sign=2),
        1,
        [_p("KE", 1)],
    ),
    (
        "JU-KE-C02",
        1,
        [_p("JU", 1), _p("KE", 6)],  # 6th from JU
        1,
        _chart(_p("JU", 1), _p("KE", 5), default_sign=2),
        1,
        [_p("JU", 1)],
    ),
    (
        "JU-KE-C03",
        1,
        [_p("JU", 1), _p("KE", 9)],  # 9th from JU
        1,
        [_p("JU", 1), _p("KE", 3)],  # 3rd from JU
        1,
        [_p("JU", 1)],
    ),
    (
        "JU-KE-C04",
        1,
        [_p("KE", 2)],  # H2
        1,
        [_p("KE", 3)],  # H3
        1,
        [],
    ),
    # --- Ch. 56 JU-VE ---
    (
        "JU-VE-C01",
        1,
        _chart(_p("VE", 7), _p("JU", 1), default_sign=2),  # own Libra H7 + aspected by JU
        1,
        _chart(_p("VE", 7), default_sign=2),  # own Libra H7, no benefic aspect
        1,
        [_p("VE", 7)],
    ),
    (
        "JU-VE-C02",
        1,
        [_p("JU", 1), _p("VE", 6)],  # 6th from JU & Lagna & debilitated
        1,
        [_p("JU", 1), _p("VE", 5)],  # 5th from JU & Lagna
        1,
        [_p("JU", 1)],
    ),
    (
        "JU-VE-C03",
        1,
        _chart(_p("VE", 5), _p("SA", 5), default_sign=2),  # conjunct Saturn
        1,
        _chart(_p("VE", 5), default_sign=2),
        1,
        [_p("VE", 5)],
    ),
    (
        "JU-VE-C04",
        1,
        [_p("JU", 1), _p("VE", 2)],  # 2nd from JU
        1,
        [_p("JU", 1), _p("VE", 3)],  # 3rd from JU
        1,
        [_p("JU", 1)],
    ),
    (
        "JU-VE-C05",
        1,  # Aries: VE owns 2, 7
        [_p("VE", 1)],
        2,  # Taurus: VE owns 1, 6
        [_p("VE", 1)],
        None,
        [_p("VE", 1)],
    ),
    # --- Ch. 56 JU-SU ---
    (
        "JU-SU-C01",
        1,
        [_p("SU", 1, shadbala_rupas=7.0)],  # exalted & strong
        1,
        [_p("SU", 1, shadbala_rupas=4.0)],  # exalted but weak
        1,
        [_p("SU", 1)],
    ),
    (
        "JU-SU-C02",
        1,
        [_p("JU", 1), _p("SU", 12)],  # 12th from JU & Lagna
        1,
        [_p("JU", 1), _p("SU", 1)],
        1,
        [_p("JU", 1)],
    ),
    (
        "JU-SU-C03",
        4,  # Cancer: SU owns H2 (5)
        [_p("SU", 1)],
        1,  # Aries: SU owns H5
        [_p("SU", 1)],
        None,
        [_p("SU", 1)],
    ),
    # --- Ch. 56 JU-MO ---
    (
        "JU-MO-C01",
        1,
        [_p("JU", 1), _p("SU", 1, longitude=5.0), _p("MO", 2, longitude=150.0, shadbala_rupas=6.5)],
        1,
        [_p("JU", 1), _p("SU", 1, longitude=5.0), _p("MO", 2, longitude=300.0, shadbala_rupas=6.5)],  # waning
        1,
        [_p("JU", 1), _p("MO", 2)],
    ),
    (
        "JU-MO-C02",
        1,
        [_p("JU", 1), _p("MO", 2, shadbala_rupas=3.0)],  # weak Moon
        1,
        _chart(_p("JU", 1), _p("MO", 2, shadbala_rupas=6.5), default_sign=11),
        1,
        [_p("JU", 1)],
    ),
    (
        "JU-MO-C03",
        3,  # Gemini: MO owns H2 (4)
        [_p("MO", 1)],
        1,  # Aries: MO owns H4
        [_p("MO", 1)],
        None,
        [_p("MO", 1)],
    ),
    # --- Ch. 56 JU-MA ---
    (
        "JU-MA-C01",
        1,
        [_p("MA", 10)],  # exalted Capricorn
        1,
        [_p("MA", 3, d9_sign=2)],  # Gemini, non-exalted/own D9
        1,
        [],
    ),
    (
        "JU-MA-C02",
        1,
        _chart(_p("MA", 1), _p("JU", 7), default_sign=2),  # H1 + aspected by JU
        1,
        _chart(_p("MA", 1), default_sign=2),  # H1, no benefic influence
        1,
        [_p("MA", 1)],
    ),
    (
        "JU-MA-C03",
        1,
        [_p("JU", 1), _p("MA", 8)],  # 8th from JU
        1,
        _chart(_p("JU", 1), _p("MA", 6), default_sign=2),  # 6th from JU is NOT in v.69!
        1,
        [_p("JU", 1)],
    ),
    (
        "JU-MA-C04",
        7,  # Libra: MA owns H2 (8) and H7 (1)
        [_p("MA", 1)],
        1,  # Aries: MA owns 1, 8
        [_p("MA", 1)],
        None,
        [_p("MA", 1)],
    ),
    # --- Ch. 56 JU-RA ---
    (
        "JU-RA-C01",
        1,
        [_p("RA", 5)],  # Trikona H5
        1,
        _chart(_p("RA", 6, dignity="ENEMY"), default_sign=3),  # sign 3 -> 6 is 4th (no benefic aspect)
        1,
        [],
    ),
    (
        "JU-RA-C02",
        1,
        [_p("JU", 1), _p("RA", 12)],  # 12th from JU
        1,
        _chart(_p("JU", 1), _p("RA", 6), default_sign=2),  # 6th from JU is NOT in v.77!
        1,
        [_p("JU", 1)],
    ),
    (
        "JU-RA-C03",
        1,
        [_p("RA", 7)],  # H7
        1,
        [_p("RA", 3)],  # H3
        1,
        [],
    ),
]


def test_every_jupiter_clause_has_fixture() -> None:
    all_ids = {c["clause_id"] for c in _load_all_clauses()}
    fixture_ids = {row[0] for row in _FIXTURES}
    assert fixture_ids == all_ids


@pytest.mark.parametrize("cid,pos_l,pos_p,neg_l,neg_p,miss_l,miss_p", _FIXTURES)
def test_jupiter_clause_pos_neg_missing(
    cid: str,
    pos_l: int | None,
    pos_p: list[dict],
    neg_l: int | None,
    neg_p: list[dict],
    miss_l: int | None,
    miss_p: list[dict],
) -> None:
    cl = _by_id(cid)
    assert evaluate_clause(cl, pos_p, lagna_sign=pos_l)["status"] == "MATCH"
    assert evaluate_clause(cl, neg_p, lagna_sign=neg_l)["status"] == "NO_MATCH"
    assert evaluate_clause(cl, miss_p, lagna_sign=miss_l)["status"] == "UNKNOWN"


def test_jupiter_all_12_ascendants_structural() -> None:
    clauses = _load_all_clauses()
    for lagna in range(1, 13):
        planets = [
            _p(g, ((lagna + i) % 12) + 1, shadbala_rupas=6.6, longitude=((lagna + i) * 30.0) % 360)
            for i, g in enumerate(ALL_GRAHAS)
        ]
        for cl in clauses:
            res = evaluate_clause(cl, planets, lagna_sign=lagna)
            assert res["status"] in ("MATCH", "NO_MATCH", "UNKNOWN")
