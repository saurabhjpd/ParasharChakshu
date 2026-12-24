"""V8.6 Independent Positive, Negative, Missing-Fact & Schema Tests for Saturn Mahadasha.

Loads all 10 JSON files directly from src/parashar/knowledge/classical/saturn/*.json
and tests every clause via evaluate_clause() without modifying dasha_clause_evaluator.py.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from parashar.knowledge.dasha_clause_evaluator import evaluate_clause

SATURN_DIR = Path(__file__).resolve().parents[1] / "src" / "parashar" / "knowledge" / "classical" / "saturn"

EXPECTED_FILES = [
    "saturn_md.json",
    "saturn_saturn.json",
    "saturn_mercury.json",
    "saturn_ketu.json",
    "saturn_venus.json",
    "saturn_sun.json",
    "saturn_moon.json",
    "saturn_mars.json",
    "saturn_rahu.json",
    "saturn_jupiter.json",
]


def _load_saturn_clauses() -> list[dict]:
    out: list[dict] = []
    for name in EXPECTED_FILES:
        data = json.loads((SATURN_DIR / name).read_text(encoding="utf-8"))
        for cl in data.get("clauses", []):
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
                }
            )
    return out


_CLAUSES = _load_saturn_clauses()
_BY_ID = {c["clause_id"]: c for c in _CLAUSES}


def _p(pid: str, sign: int, **kw) -> dict:
    return {"id": pid, "sign": sign, **kw}


def _chart(*planets: dict, default_sign: int = 3) -> list[dict]:
    """Complete 9-graha chart so negative conjunction/aspect checks are conclusive."""
    by_id = {p["id"]: p for p in planets}
    return [
        by_id.get(g, _p(g, default_sign))
        for g in ("SU", "MO", "MA", "ME", "JU", "VE", "SA", "RA", "KE")
    ]


def test_saturn_files_and_schema_invariants() -> None:
    actual_files = sorted(p.name for p in SATURN_DIR.glob("*.json"))
    assert actual_files == sorted(EXPECTED_FILES)
    assert len(_CLAUSES) == 42

    for cl in _CLAUSES:
        assert cl["expert_review_status"] == "NOT_REVIEWED"
        assert cl["scoring_eligibility"] is False
        assert cl["md"] == "SA"
        assert cl["outcomes"]
        for out in cl["outcomes"]:
            assert out["expert_review_status"] == "NOT_REVIEWED"
            assert out["scoring_eligibility"] is False
            assert out["direction"] in {"SUPPORT", "CAUTION"}
            assert out["en"].strip()
            assert out["hi"].strip()
            assert isinstance(out["event_keys"], list)
            assert out["clause_id"] == cl["clause_id"]


def test_saturn_verse_ranges_and_remedies() -> None:
    md_clauses = [c for c in _CLAUSES if c["scope"] == "MD_ONLY"]
    assert len(md_clauses) == 3
    assert all(c["chapter"] == 47 for c in md_clauses)
    assert min(c["verse_start"] for c in md_clauses) == 53
    assert max(c["verse_end"] for c in md_clauses) == 60

    ad_clauses = [c for c in _CLAUSES if c["scope"] == "MD_AD"]
    assert len(ad_clauses) == 39
    assert all(c["chapter"] == 57 for c in ad_clauses)
    assert min(c["verse_start"] for c in ad_clauses) == 1
    assert max(c["verse_end"] for c in ad_clauses) == 82

    remedy_ids = {
        "SA-SA-C04",
        "SA-ME-C04",
        "SA-KE-C05",
        "SA-VE-C05",
        "SA-SU-C03",
        "SA-MO-C06",
        "SA-MA-C03",
        "SA-RA-C04",
        "SA-JU-C05",
    }
    for cid in remedy_ids:
        rem = _BY_ID[cid]["remedy"]
        assert rem and rem["en"].strip() and rem["hi"].strip()


# Independent fixtures: (clause_id, lagna, pos_planets, neg_planets, miss_planets)
_FIXTURES: list[tuple[str, int, list[dict], list[dict], list[dict]]] = [
    # --- MD ---
    (
        "SA-MD-C01",
        1,
        [_p("SA", 7)],  # Exalted in Libra
        [_p("SA", 1, d9_sign=1)],  # Aries (debilitated), H1, Aries D9
        [],
    ),
    (
        "SA-MD-C02",
        1,
        [_p("SA", 6)],  # 6th house
        [_p("SA", 11, combust=False)],  # Aquarius own, H11, not combust
        [],
    ),
    (
        "SA-MD-C03",
        1,
        [_p("SA", 9)],  # Sagittarius
        _chart(_p("SA", 2), default_sign=11),  # Taurus (H2), no benefic aspect/conj from Aquarius
        [],
    ),
    # --- SA-SA ---
    (
        "SA-SA-C01",
        1,
        [_p("SA", 10)],  # Capricorn own
        [_p("SA", 6, functional_nature="MALEFIC")],  # Virgo H6, not own/exalt, not YK
        [],
    ),
    (
        "SA-SA-C02",
        1,
        [_p("SA", 8)],  # H8
        _chart(_p("SA", 11), default_sign=3),  # H11, Aquarius own
        [],
    ),
    (
        "SA-SA-C03",
        1,
        [_p("SA", 1, dignity="DEBILITATED"), _p("MA", 1)],  # Debilitated + conjunct malefic
        _chart(_p("SA", 11), default_sign=3),
        [],
    ),
    (
        "SA-SA-C04",
        9,  # Sagittarius Lagna -> SA owns H2 (Capricorn), H3 (Aquarius)
        [_p("SA", 10)],
        [_p("SA", 10)],
        [],
    ),
    # --- SA-ME ---
    (
        "SA-ME-C01",
        1,
        [_p("ME", 1)],  # H1 Kendra
        [_p("ME", 2)],  # H2
        [],
    ),
    (
        "SA-ME-C02",
        1,
        [_p("ME", 6), _p("SA", 1)],  # H6 from Lagna
        _chart(_p("ME", 5), _p("SA", 5), default_sign=9),  # H5 from Lagna, H1 from SA, no malefic conj
        [],
    ),
    (
        "SA-ME-C03",
        1,
        [_p("ME", 8), _p("SA", 1)],  # H8 from Lagna & SA
        _chart(_p("ME", 5), _p("SA", 5), default_sign=9),
        [],
    ),
    (
        "SA-ME-C04",
        5,  # Leo Lagna -> ME owns H2 (Virgo), H11 (Gemini)
        [_p("ME", 6)],
        [_p("ME", 6)],
        [],
    ),
    # --- SA-KE ---
    (
        "SA-KE-C01",
        1,
        [_p("KE", 4)],  # H4 Kendra
        _chart(_p("KE", 3, dignity="ENEMY"), default_sign=8),  # H3, not own/exalt, no benefic influence
        [],
    ),
    (
        "SA-KE-C02",
        1,
        [_p("KE", 5), _p("MA", 5)],  # Lagna Aries -> MA is L1, conjunct KE
        [_p("KE", 5), _p("MA", 6)],
        [_p("KE", 5)],
    ),
    (
        "SA-KE-C03",
        1,
        [_p("SA", 1), _p("KE", 3)],  # 3rd from SA
        [_p("SA", 1), _p("KE", 8)],  # 8th from SA
        [_p("KE", 3)],
    ),
    (
        "SA-KE-C04",
        1,
        [_p("KE", 12), _p("SA", 1)],  # H12
        [_p("KE", 3), _p("SA", 1)],  # H3 from both
        [],
    ),
    (
        "SA-KE-C05",
        1,
        [_p("KE", 2)],  # H2
        [_p("KE", 3)],  # H3
        [],
    ),
    # --- SA-VE ---
    (
        "SA-VE-C01",
        1,
        [_p("VE", 4), _p("JU", 4)],  # H4 + conjunct benefic
        _chart(_p("VE", 2), default_sign=6),  # H2, no benefic influence
        [],
    ),
    (
        "SA-VE-C02",
        1,
        [_p("VE", 6)],  # Virgo debilitated & H6
        [_p("VE", 2, combust=False)],  # Taurus own H2, not combust
        [],
    ),
    (
        "SA-VE-C03",
        1,
        [_p("SA", 1), _p("VE", 9)],  # 9th from SA
        [_p("SA", 1), _p("VE", 6)],  # 6th from SA
        [_p("VE", 9)],
    ),
    (
        "SA-VE-C04",
        1,
        [_p("SA", 1), _p("VE", 8)],  # 8th from SA
        [_p("SA", 1), _p("VE", 9)],  # 9th from SA
        [_p("VE", 8)],
    ),
    (
        "SA-VE-C05",
        1,  # Aries Lagna -> VE owns H2 (Taurus), H7 (Libra)
        [_p("VE", 2)],
        [_p("VE", 2)],
        [],
    ),
    # --- SA-SU ---
    (
        "SA-SU-C01",
        1,
        [_p("SU", 5)],  # Leo own
        _chart(_p("SU", 2), default_sign=6),  # Taurus H2, not own/exalt, no L9 conj, no benefic
        [],
    ),
    (
        "SA-SU-C02",
        1,
        [_p("SU", 8), _p("SA", 1)],  # H8
        [_p("SU", 5), _p("SA", 1)],  # H5 from both
        [],
    ),
    (
        "SA-SU-C03",
        4,  # Cancer Lagna -> SU owns H2 (Leo)
        [_p("SU", 5)],
        [_p("SU", 5)],
        [],
    ),
    # --- SA-MO ---
    (
        "SA-MO-C01",
        1,
        [_p("MO", 4)],  # Cancer own
        _chart(_p("MO", 8, longitude=220), _p("SU", 1, longitude=10), default_sign=3),  # waning? Wait: 220-10=210>180 -> waning! Scorpio debil, H6 from SA(default 3), no benefic aspect from 3
        [],
    ),
    (
        "SA-MO-C02",
        1,
        [_p("MO", 8)],  # Scorpio debilitated
        _chart(_p("MO", 4, longitude=100, d9_sign=4), _p("SU", 1, longitude=10), _p("SA", 3), default_sign=3),  # waxing (90<180), Cancer sign 4, D9 sign 4, no malefic conj/aspect
        [],
    ),
    (
        "SA-MO-C03",
        1,
        [_p("MO", 1)],  # Aries malefic sign
        _chart(_p("MO", 4, longitude=100, d9_sign=4), _p("SU", 1, longitude=10), _p("SA", 3), default_sign=3),
        [],
    ),
    (
        "SA-MO-C04",
        1,
        [_p("SA", 1), _p("MO", 11)],  # 11th from SA
        [_p("SA", 1), _p("MO", 6)],  # 6th from SA
        [_p("MO", 11)],
    ),
    (
        "SA-MO-C05",
        1,
        [_p("SA", 1), _p("MO", 8, shadbala_rupas=4.0)],  # weak & H8 from SA
        [_p("SA", 1), _p("MO", 8, shadbala_rupas=6.5)],  # strong
        [_p("SA", 1), _p("MO", 8)],  # missing shadbala
    ),
    (
        "SA-MO-C06",
        3,  # Gemini Lagna -> MO owns H2 (Cancer)
        [_p("MO", 4)],
        [_p("MO", 4)],
        [],
    ),
    # --- SA-MA ---
    (
        "SA-MA-C01",
        1,
        [_p("MA", 10)],  # Capricorn exalted
        _chart(_p("MA", 3), _p("SA", 6), default_sign=7),
        [],
    ),
    (
        "SA-MA-C02",
        1,
        [_p("MA", 4), _p("SA", 4)],  # debilitated + conjunct SA
        _chart(_p("MA", 10, combust=False), default_sign=2),  # exalted, H10, no malefic
        [],
    ),
    (
        "SA-MA-C03",
        1,
        [_p("MA", 2)],  # H2
        [_p("MA", 8)],  # H5 from Cancer Lagna (override=4), owns H5 & H10
        [],
    ),
    # --- SA-RA ---
    (
        "SA-RA-C01",
        1,
        _chart(_p("RA", 6, dignity="ENEMY"), default_sign=3),  # H6, not own/exalt, no L1/YK conj
        [_p("RA", 1)],  # H1 -> NOT matches -> NO_MATCH
        [],
    ),
    (
        "SA-RA-C02",
        1,
        [_p("RA", 11)],  # H11
        _chart(_p("RA", 6, dignity="ENEMY"), _p("SA", 1), default_sign=3),  # H6 from Lagna & SA, no L1/YK
        [],
    ),
    (
        "SA-RA-C03",
        1,
        [_p("RA", 9)],  # Sagittarius
        [_p("RA", 3)],  # Gemini not in [1,2,4,6,9,12]
        [],
    ),
    (
        "SA-RA-C04",
        1,  # Aries Lagna -> L2=VE, L7=VE
        [_p("RA", 2), _p("VE", 2)],
        [_p("RA", 2), _p("VE", 5)],
        [_p("RA", 2)],
    ),
    # --- SA-JU ---
    (
        "SA-JU-C01",
        1,
        [_p("JU", 4)],  # Cancer exalted & H4
        [_p("JU", 2), _p("MA", 5)],  # H2, not own/exalt, not conj L1
        [],
    ),
    (
        "SA-JU-C02",
        1,
        [_p("JU", 3)],  # H3 (verbatim: 6th, 3rd, or 12th)
        _chart(_p("JU", 4), default_sign=5),  # H4, exalted, no malefic conj
        [],
    ),
    (
        "SA-JU-C03",
        1,
        [_p("SA", 1), _p("JU", 9)],  # 9th from SA
        [_p("SA", 1), _p("JU", 6)],  # 6th from SA
        [_p("JU", 9)],
    ),
    (
        "SA-JU-C04",
        1,
        [_p("SA", 1), _p("JU", 12, shadbala_rupas=4.0)],  # weak & H12 from SA
        [_p("SA", 1), _p("JU", 12, shadbala_rupas=7.0)],  # strong
        [_p("SA", 1), _p("JU", 12)],  # missing shadbala
    ),
    (
        "SA-JU-C05",
        6,  # Virgo Lagna -> JU owns H4, H7
        [_p("JU", 4)],
        [_p("JU", 4)],
        [],
    ),
]

# Fix specific negative lagna for OWNS_HOUSE clauses where sign placement alone doesn't flip lordship.
_NEG_LAGNA_OVERRIDE = {
    "SA-SA-C04": 1,  # Aries Lagna -> SA owns 10, 11 (not 2, 7)
    "SA-ME-C04": 1,  # Aries Lagna -> ME owns 3, 6 (not 2, 7)
    "SA-VE-C05": 2,  # Taurus Lagna -> VE owns 1, 6 (not 2, 7)
    "SA-SU-C03": 1,  # Aries Lagna -> SU owns 5 (not 2, 7)
    "SA-MO-C06": 1,  # Aries Lagna -> MO owns 4 (not 2, 7)
    "SA-MA-C03": 4,  # Cancer Lagna -> MA owns 5, 10 (not 7, 8) and H5 != 2
    "SA-JU-C05": 1,  # Aries Lagna -> JU owns 9, 12 (not 2, 7)
}


def test_every_clause_has_fixture() -> None:
    fixture_ids = {f[0] for f in _FIXTURES}
    clause_ids = set(_BY_ID)
    assert fixture_ids == clause_ids, (
        f"missing={sorted(clause_ids - fixture_ids)}, extra={sorted(fixture_ids - clause_ids)}"
    )


@pytest.mark.parametrize("cid,lagna,pos,neg,miss", _FIXTURES)
def test_clause_positive_negative_missing(
    cid: str,
    lagna: int,
    pos: list[dict],
    neg: list[dict],
    miss: list[dict],
) -> None:
    clause = _BY_ID[cid]

    r_pos = evaluate_clause(clause, pos, lagna_sign=lagna)
    assert r_pos["status"] == "MATCH", f"{cid} pos failed: {r_pos['trace']}"
    assert len(r_pos["activated_outcomes"]) == len(clause["outcomes"])
    assert r_pos["scoring_eligibility"] is False

    neg_lagna = _NEG_LAGNA_OVERRIDE.get(cid, lagna)
    r_neg = evaluate_clause(clause, neg, lagna_sign=neg_lagna)
    assert r_neg["status"] == "NO_MATCH", f"{cid} neg failed: {r_neg['trace']}"
    assert r_neg["activated_outcomes"] == []

    r_miss = evaluate_clause(clause, miss, lagna_sign=None if not miss else lagna)
    assert r_miss["status"] == "UNKNOWN", f"{cid} miss failed: {r_miss['trace']}"


def test_saturn_jupiter_c02_excludes_eighth_house() -> None:
    """BPHS Ch. 57 v.74-75 verbatim prints '6th, 3rd, or 12th' (NOT 8th)."""
    cl = _BY_ID["SA-JU-C02"]
    res = evaluate_clause(cl, _chart(_p("JU", 8), default_sign=2), lagna_sign=1)
    assert res["status"] == "NO_MATCH"
