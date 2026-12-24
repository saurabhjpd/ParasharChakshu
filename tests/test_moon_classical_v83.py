"""V8.3 Independent Semantic Tests for Moon Mahadasha (`MO`).

Loads every clause directly from `src/parashar/knowledge/classical/moon/*.json`
and evaluates every single clause via `evaluate_clause()` with independent
positive, negative, and missing-fact fixtures. Never generates expected values
from the evaluator.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from parashar.knowledge.dasha_clause_evaluator import evaluate_clause

MOON_DIR = (
    Path(__file__).resolve().parents[1] / "src" / "parashar" / "knowledge" / "classical" / "moon"
)

EXPECTED_FILES = {
    "moon_md.json",
    "moon_moon.json",
    "moon_mars.json",
    "moon_rahu.json",
    "moon_jupiter.json",
    "moon_saturn.json",
    "moon_mercury.json",
    "moon_ketu.json",
    "moon_venus.json",
    "moon_sun.json",
}


def _load_moon_clauses() -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for path in sorted(MOON_DIR.glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        for cl in data["clauses"]:
            period = cl["period"]
            source = cl["source"]
            out.append(
                {
                    **cl,
                    "chapter": source["chapter"],
                    "verse_start": source["verse_start"],
                    "verse_end": source["verse_end"],
                    "md": period["md"],
                    "ad": period["ad"],
                    "pd": period["pd"],
                }
            )
    return out


ALL_CLAUSES = _load_moon_clauses()
BY_ID = {c["clause_id"]: c for c in ALL_CLAUSES}


def _p(pid: str, sign: int, **kw: Any) -> dict[str, Any]:
    return {"id": pid, "sign": sign, **kw}


def _full(
    *overrides: dict[str, Any],
    default_sign: int = 3,
    default_shadbala: float | None = None,
) -> list[dict[str, Any]]:
    """Build a complete 9-graha chart so negative conjunction/aspect checks are conclusive."""
    by_id = {p["id"]: p for p in overrides}
    chart: list[dict[str, Any]] = []
    for g in ("SU", "MO", "MA", "ME", "JU", "VE", "SA", "RA", "KE"):
        if g in by_id:
            chart.append(by_id[g])
        else:
            extra = {"shadbala_rupas": default_shadbala} if default_shadbala is not None else {}
            chart.append(_p(g, default_sign, **extra))
    return chart


def test_moon_files_schema_and_governance() -> None:
    actual_files = {p.name for p in MOON_DIR.glob("*.json")}
    assert actual_files == EXPECTED_FILES
    assert len(ALL_CLAUSES) == 46
    assert len(BY_ID) == 46

    for cl in ALL_CLAUSES:
        assert cl["md"] == "MO"
        assert cl["expert_review_status"] == "NOT_REVIEWED"
        assert cl["scoring_eligibility"] is False
        assert cl["source"]["chapter"] in (47, 53)
        assert cl["verse_start"] <= cl["verse_end"]
        assert cl["outcomes"], f"{cl['clause_id']} has no outcomes"
        for o in cl["outcomes"]:
            assert o["expert_review_status"] == "NOT_REVIEWED"
            assert o["scoring_eligibility"] is False
            assert o["direction"] in ("SUPPORT", "CAUTION")
            assert o["en"].strip()
            assert o["hi"].strip()


# Independent fixtures for every clause with canonical evaluator attributes:
# (clause_id, pos_lagna, pos_planets, neg_lagna, neg_planets, miss_lagna, miss_planets)
_FIXTURES: list[
    tuple[
        str,
        int,
        list[dict[str, Any]],
        int,
        list[dict[str, Any]],
        int | None,
        list[dict[str, Any]],
    ]
] = [
    # --- MO MD (Ch. 47 v.16-26) ---
    (
        "MO-MD-C01",
        1,
        [_p("MO", 2)],  # exalted Taurus
        1,
        _full(_p("MO", 6, shadbala_rupas=5.0), default_sign=3),  # H6, weak, no benefic influence
        1,
        [],
    ),
    (
        "MO-MD-C02",
        1,
        [_p("MO", 2)],  # H2 exalted
        1,
        _full(_p("MO", 2, shadbala_rupas=5.0), default_sign=3)[:-1],  # wait: Taurus IS exalted for MO
        1,
        [_p("MO", 2)],  # placeholder overridden below
    ),
    (
        "MO-MD-C03",
        1,
        [_p("MO", 8)],  # debilitated Scorpio
        1,
        [_p("MO", 2, longitude=40.0), _p("SU", 1, longitude=5.0)],  # waxing, exalted
        1,
        [_p("MO", 2)],  # missing longitude -> WANING UNKNOWN
    ),
    (
        "MO-MD-C04",
        1,
        [_p("MO", 3)],  # H3
        1,
        [_p("MO", 1)],  # H1
        1,
        [],
    ),
    (
        "MO-MD-C05",
        1,
        [_p("MO", 1), _p("SA", 1)],  # conjunct malefic SA
        1,
        _full(_p("MO", 1), default_sign=5),  # no malefic in sign 1
        1,
        [_p("MO", 1)],  # missing other planets
    ),
    (
        "MO-MD-C06",
        1,
        [_p("MO", 6, longitude=250.0), _p("SU", 1, longitude=10.0)],  # waning in H6
        1,
        _full(_p("MO", 2, longitude=40.0), _p("SU", 1, longitude=10.0), default_sign=5),
        1,
        [_p("MO", 6)],  # missing SU lon & malefic positions
    ),
    (
        "MO-MD-C07",
        1,
        [_p("MO", 6, shadbala_rupas=6.5)],  # strong in H6
        1,
        [_p("MO", 6, shadbala_rupas=5.0)],  # weak in H6
        1,
        [_p("MO", 6)],  # missing shadbala
    ),
    # --- MO-MO (Ch. 53 v.1-6) ---
    (
        "MO-MO-C01",
        1,
        [_p("MO", 4)],  # own sign Cancer
        1,
        _full(_p("MO", 6), default_sign=3),  # H6, Virgo, no 9th/10th lord
        1,
        [],
    ),
    (
        "MO-MO-C02",
        1,
        [_p("MO", 8)],  # debilitated
        1,
        _full(_p("MO", 2), default_sign=5),  # H2 exalted, no malefic
        1,
        [],
    ),
    (
        "MO-MO-C03",
        6,
        [_p("MO", 1)],  # Virgo lagna -> MO owns H2? No, Cancer is 11th! Use Gemini (3) -> H2 Cancer.
        1,
        _full(_p("MO", 1), default_sign=5),
        None,
        [_p("MO", 1)],
    ),
    # --- MO-MA (Ch. 53 v.7-12) ---
    (
        "MO-MA-C01",
        1,
        [_p("MA", 10)],  # H10 Kendra
        1,
        [_p("MA", 6)],  # H6
        1,
        [],
    ),
    (
        "MO-MA-C02",
        1,
        [_p("MA", 1)],  # own sign Aries
        1,
        [_p("MA", 4)],  # debilitated Cancer
        1,
        [],
    ),
    (
        "MO-MA-C03",
        1,
        [_p("MA", 8)],  # H8 from Lagna
        1,
        _full(_p("MA", 1), _p("MO", 1), default_sign=5),  # H1 from Lagna & Moon, no malefic
        1,
        [],
    ),
    # --- MO-RA (Ch. 53 v.13-21) ---
    (
        "MO-RA-C01",
        1,
        [_p("RA", 4)],  # H4 Kendra
        1,
        [_p("RA", 6)],  # H6
        1,
        [],
    ),
    (
        "MO-RA-C02",
        1,
        [_p("RA", 11)],  # H11
        1,
        _full(_p("RA", 2), default_sign=1),  # H2, default planets in Aries (no JU 5/7/9 or 7th)
        1,
        [],
    ),
    (
        "MO-RA-C04",
        1,
        [_p("MO", 1), _p("RA", 11)],  # 11th from Moon
        1,
        [_p("MO", 1), _p("RA", 6)],  # 6th from Moon
        1,
        [_p("MO", 1)],
    ),
    (
        "MO-RA-C05",
        1,
        [_p("RA", 2)],  # H2
        1,
        [_p("RA", 3)],  # H3
        1,
        [],
    ),
    # --- MO-JU (Ch. 53 v.22-31) ---
    (
        "MO-JU-C01",
        1,
        [_p("JU", 4)],  # exalted Cancer
        1,
        [_p("JU", 6)],  # H6 Virgo
        1,
        [],
    ),
    (
        "MO-JU-C02",
        1,
        [_p("JU", 10)],  # debilitated Capricorn
        1,
        _full(_p("JU", 4, combust=False), default_sign=2),  # exalted, H4, not combust, no malefic
        1,
        [],
    ),
    (
        "MO-JU-C03",
        1,
        [_p("MO", 1), _p("JU", 3)],  # 3rd from Moon
        1,
        [_p("MO", 1), _p("JU", 2)],  # 2nd from Moon
        1,
        [_p("MO", 1)],
    ),
    (
        "MO-JU-C04",
        1,
        [_p("MO", 1), _p("JU", 8, shadbala_rupas=5.0)],  # weak in 8th from Moon
        1,
        [_p("MO", 1), _p("JU", 8, shadbala_rupas=7.0)],  # strong in 8th from Moon
        1,
        [_p("MO", 1), _p("JU", 8)],  # missing shadbala
    ),
    (
        "MO-JU-C05",
        8,
        [_p("JU", 1)],  # Scorpio lagna -> JU owns 2 (Sagittarius) & 5 (Pisces)
        1,
        [_p("JU", 1)],  # Aries lagna -> JU owns 9 & 12
        None,
        [_p("JU", 1)],
    ),
    # --- MO-SA (Ch. 53 v.32-38) ---
    (
        "MO-SA-C01",
        1,
        [_p("SA", 7)],  # exalted Libra & H7
        1,
        _full(_p("SA", 3, d9_sign=1, shadbala_rupas=4.0), default_sign=6),  # H3, not own D9, weak
        1,
        [],
    ),
    (
        "MO-SA-C02",
        1,
        [_p("SA", 6)],  # H6
        1,
        [_p("SA", 10)],  # H10 own sign Capricorn
        1,
        [],
    ),
    (
        "MO-SA-C03",
        1,
        [_p("MO", 1), _p("SA", 4)],  # 4th from Moon
        1,
        [_p("MO", 1), _p("SA", 2, shadbala_rupas=4.0)],  # 2nd from Moon & weak
        1,
        [_p("MO", 1), _p("SA", 2)],  # missing shadbala
    ),
    (
        "MO-SA-C04",
        1,
        [_p("SA", 7)],  # H7
        1,
        [_p("SA", 3)],  # H3
        1,
        [],
    ),
    # --- MO-ME (Ch. 53 v.39-46) ---
    (
        "MO-ME-C01",
        1,
        [_p("ME", 6)],  # exalted Virgo
        1,
        [_p("ME", 2, d9_sign=1)],  # H2 Taurus, D9 Aries
        1,
        [],
    ),
    (
        "MO-ME-C02",
        1,
        [_p("MO", 1), _p("ME", 2)],  # 2nd from Moon
        1,
        [_p("MO", 1), _p("ME", 6)],  # 6th from Moon
        1,
        [_p("MO", 1)],
    ),
    (
        "MO-ME-C03",
        1,
        [_p("MO", 1), _p("ME", 12)],  # 12th from Moon & debilitated
        1,
        [_p("MO", 1), _p("ME", 2)],  # 2nd from Moon, Taurus
        1,
        [_p("MO", 1)],
    ),
    (
        "MO-ME-C04",
        5,
        [_p("ME", 1)],  # Leo lagna -> ME owns 2 (Virgo) & 11 (Gemini)
        1,
        [_p("ME", 1)],  # Aries lagna -> ME owns 3 & 6
        None,
        [_p("ME", 1)],
    ),
    # --- MO-KE (Ch. 53 v.47-52) ---
    (
        "MO-KE-C03",
        1,
        [_p("MO", 1), _p("KE", 8)],  # 8th from Moon
        1,
        _full(_p("MO", 1), _p("KE", 1), default_sign=5),  # 1st from Moon, no malefic
        1,
        [_p("MO", 1)],
    ),
    (
        "MO-KE-C04",
        1,
        [_p("KE", 2)],  # H2
        1,
        [_p("KE", 3)],  # H3
        1,
        [],
    ),
    # --- MO-VE (Ch. 53 v.53-64) ---
    (
        "MO-VE-C01",
        1,
        [_p("VE", 12)],  # exalted Pisces
        1,
        [_p("VE", 6)],  # H6 Virgo
        1,
        [],
    ),
    (
        "MO-VE-C02",
        1,
        [_p("VE", 3), _p("MO", 3)],  # conjunct MO
        1,
        _full(_p("VE", 3), _p("MO", 4)),  # not conjunct MO
        1,
        [_p("VE", 3)],
    ),
    (
        "MO-VE-C03",
        1,
        [_p("VE", 6)],  # debilitated Virgo
        1,
        _full(_p("VE", 12, combust=False), default_sign=4),  # exalted, not combust, no malefic
        1,
        [],
    ),
    (
        "MO-VE-C04",
        1,
        [_p("VE", 2)],  # H2 Taurus (own sign)
        1,
        _full(_p("VE", 2), _p("SA", 10)),  # wait: Taurus IS own sign for VE -> override below
        1,
        [],
    ),
    (
        "MO-VE-C05",
        1,
        [_p("VE", 3), _p("JU", 3)],  # Aries lagna -> JU is 9th lord, conjunct VE
        1,
        _full(_p("VE", 3), _p("JU", 4), _p("SA", 10)),  # neither 9th (JU) nor 11th (SA) lord
        1,
        [_p("VE", 3)],
    ),
    (
        "MO-VE-C06",
        1,
        [_p("MO", 1), _p("VE", 9)],  # 9th from Moon
        1,
        [_p("MO", 1), _p("VE", 6)],  # 6th from Moon
        1,
        [_p("MO", 1)],
    ),
    (
        "MO-VE-C07",
        1,
        [_p("MO", 1), _p("VE", 8)],  # 8th from Moon
        1,
        [_p("MO", 1), _p("VE", 4)],  # 4th from Moon
        1,
        [_p("MO", 1)],
    ),
    (
        "MO-VE-C08",
        1,
        [_p("VE", 1)],  # Aries lagna -> VE owns 2 & 7
        3,
        [_p("VE", 1)],  # Gemini lagna -> VE owns 5 & 12
        None,
        [_p("VE", 1)],
    ),
    # --- MO-SU (Ch. 53 v.65-70) ---
    (
        "MO-SU-C01",
        1,
        [_p("SU", 1)],  # exalted Aries & H1
        1,
        [_p("SU", 8)],  # H8 Scorpio
        1,
        [],
    ),
    (
        "MO-SU-C02",
        1,
        [_p("MO", 1), _p("SU", 12)],  # 12th from Moon
        1,
        [_p("MO", 1), _p("SU", 5)],  # 5th from Moon
        1,
        [_p("MO", 1)],
    ),
    (
        "MO-SU-C03",
        4,
        [_p("SU", 1)],  # Cancer lagna -> SU owns 2 (Leo)
        1,
        [_p("SU", 1)],  # Aries lagna -> SU owns 5
        None,
        [_p("SU", 1)],
    ),
]

# Fix the 3 subtle fixtures cleanly:
_CLEAN_FIXTURES = []
for row in _FIXTURES:
    cid = row[0]
    if cid == "MO-MD-C02":
        # H2 with Aries lagna is Taurus (exalted for Moon); use Cancer lagna so H2 is Leo
        # (neither own nor exalted), weak, default planets in Taurus (no JU 5/7/9 or 7th aspect).
        _CLEAN_FIXTURES.append(
            (
                cid,
                1,
                [_p("MO", 2)],
                4,
                _full(_p("MO", 5, shadbala_rupas=5.0), default_sign=2),
                4,
                [_p("MO", 5)],
            )
        )
    elif cid == "MO-MO-C03":
        # Gemini lagna (3): Cancer (4) is 2nd house owned by Moon.
        _CLEAN_FIXTURES.append(
            (cid, 3, [_p("MO", 1)], 1, _full(_p("MO", 1), default_sign=5), None, [_p("MO", 1)])
        )
    elif cid == "MO-VE-C04":
        # Gemini lagna (3): H2 is Cancer (4) — neither exalted nor own for VE, SA (11th lord) away
        _CLEAN_FIXTURES.append(
            (
                cid,
                1,
                [_p("VE", 2)],
                3,
                _full(_p("VE", 4), _p("MA", 10)),  # Gemini 11th lord is MA (Aries)
                3,
                [_p("VE", 4)],
            )
        )
    else:
        _CLEAN_FIXTURES.append(row)


@pytest.mark.parametrize(
    "cid,pos_lagna,pos_planets,neg_lagna,neg_planets,miss_lagna,miss_planets",
    _CLEAN_FIXTURES,
)
def test_moon_clause_pos_neg_missing(
    cid: str,
    pos_lagna: int,
    pos_planets: list[dict[str, Any]],
    neg_lagna: int,
    neg_planets: list[dict[str, Any]],
    miss_lagna: int | None,
    miss_planets: list[dict[str, Any]],
) -> None:
    cl = BY_ID[cid]
    assert evaluate_clause(cl, pos_planets, lagna_sign=pos_lagna)["status"] == "MATCH"
    assert evaluate_clause(cl, neg_planets, lagna_sign=neg_lagna)["status"] == "NO_MATCH"
    assert evaluate_clause(cl, miss_planets, lagna_sign=miss_lagna)["status"] == "UNKNOWN"


@pytest.mark.parametrize(
    "cid,in_house_planets,out_house_planets",
    [
        # Shadow planets (RA/KE) have no canonical Shadbala threshold in the evaluator.
        # In-house MUST remain UNKNOWN (never fabricated MATCH); out-of-house MUST be NO_MATCH.
        ("MO-RA-C03", [_p("MO", 1), _p("RA", 8)], [_p("MO", 1), _p("RA", 3)]),
        ("MO-KE-C01", [_p("KE", 1)], [_p("KE", 6)]),
        ("MO-KE-C02", [_p("MO", 1), _p("KE", 9)], [_p("MO", 1), _p("KE", 6)]),
    ],
)
def test_moon_shadow_strength_clauses_fail_closed(
    cid: str,
    in_house_planets: list[dict[str, Any]],
    out_house_planets: list[dict[str, Any]],
) -> None:
    cl = BY_ID[cid]
    assert evaluate_clause(cl, in_house_planets, lagna_sign=1)["status"] == "UNKNOWN"
    assert evaluate_clause(cl, out_house_planets, lagna_sign=1)["status"] == "NO_MATCH"
    assert evaluate_clause(cl, [], lagna_sign=1)["status"] == "UNKNOWN"


def test_every_single_clause_is_tested() -> None:
    tested = {r[0] for r in _CLEAN_FIXTURES} | {"MO-RA-C03", "MO-KE-C01", "MO-KE-C02"}
    assert tested == set(BY_ID.keys())
