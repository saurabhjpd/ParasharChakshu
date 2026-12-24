"""V8.1.1 Independent Acceptance Defect Regression & True E2E Integration Tests."""

from __future__ import annotations

import pytest

from parashar.astrocore.strength import functional_nature
from parashar.knowledge.dasha_clause_evaluator import (
    evaluate_clause,
    evaluate_condition,
    load_rahu_classical_clauses,
)


def _by_id(cid: str) -> dict:
    return next(c for c in load_rahu_classical_clauses() if c["clause_id"] == cid)


def _p(pid: str, sign: int, **kw) -> dict:
    return {"id": pid, "sign": sign, **kw}


# --- DEFECT 1: Navamsha calculation connected from longitude (no manual d9_sign!) ---


def test_defect1_jupiter_12deg_aries_d9_cancer_matches_ra_ju_c01() -> None:
    cl = _by_id("RA-JU-C01")
    # 12° Aries (longitude=12.0) -> 4th Navamsha of Aries = Cancer (4) = JU exaltation D9!
    res = evaluate_clause(cl, [_p("JU", 1, longitude=12.0)], lagna_sign=1)
    assert res["status"] == "MATCH"
    # Own Navamsha (JU at 28° Aries -> 9th Navamsha = Sagittarius=9)
    assert evaluate_clause(cl, [_p("JU", 1, longitude=28.0)], lagna_sign=1)["status"] == "MATCH"
    # Unfavourable Navamsha (JU at 2° Aries -> Aries=1, neutral D1)
    assert (
        evaluate_clause(cl, [_p("JU", 1, longitude=2.0, dignity="FRIEND")], lagna_sign=1)["status"]
        == "NO_MATCH"
    )
    # Missing longitude and d9_sign -> UNKNOWN
    assert evaluate_clause(cl, [_p("JU", 1, dignity="FRIEND")], lagna_sign=1)["status"] == "UNKNOWN"
    # Navamsha boundary: 3.33° Aries = Aries (1), 3.34° Aries = Taurus (2)
    b1 = evaluate_condition(
        {"planet": "JU", "attribute": "NAVAMSHA_SIGN", "operator": "EQ", "value": 1},
        [_p("JU", 1, longitude=3.33)],
    )
    b2 = evaluate_condition(
        {"planet": "JU", "attribute": "NAVAMSHA_SIGN", "operator": "EQ", "value": 2},
        [_p("JU", 1, longitude=3.34)],
    )
    assert b1["result"] == "MATCH" and b2["result"] == "MATCH"


# --- DEFECT 2: Canonical planet-specific Shadbala thresholds ---


@pytest.mark.parametrize(
    "rupas,expected",
    [
        (4.9, "NO_MATCH"),
        (5.0, "NO_MATCH"),
        (6.1, "NO_MATCH"),
        (6.49, "NO_MATCH"),
        (6.50, "MATCH"),
        (6.51, "MATCH"),
        (None, "UNKNOWN"),
    ],
)
def test_defect2_jupiter_canonical_shadbala_threshold(rupas: float | None, expected: str) -> None:
    cl = _by_id("RA-JU-C04")
    ju = _p("JU", 5) if rupas is None else _p("JU", 5, shadbala_rupas=rupas)
    assert evaluate_clause(cl, [_p("RA", 1), ju], lagna_sign=1)["status"] == expected


def test_defect2_nodes_have_no_shadbala_threshold() -> None:
    for node in ("RA", "KE"):
        res = evaluate_condition(
            {"planet": node, "attribute": "STRENGTH", "operator": "IS", "value": "STRONG"},
            [_p(node, 1, shadbala_rupas=9.0)],
        )
        assert res["result"] == "UNKNOWN"


# --- DEFECT 3: Dynamic Lagna-specific Yogakaraka conjunction ---


def test_defect3_aries_rahu_taurus_jupiter_is_not_yogakaraka() -> None:
    cl = _by_id("RA-RA-C02")
    # Aries lagna: JU is NEUTRAL (owns 9, 12), NOT Yogakaraka!
    assert functional_nature(1)["JU"]["role"] != "YOGAKARAKA"
    assert evaluate_clause(cl, [_p("RA", 2), _p("JU", 2)], lagna_sign=1)["status"] == "NO_MATCH"


def test_defect3_yogakaraka_all_12_lagnas() -> None:
    cl = _by_id("RA-RA-C02")
    for lagna_sign in range(1, 13):
        roles = functional_nature(lagna_sign)
        yogas = [p for p, info in roles.items() if info.get("role") == "YOGAKARAKA"]
        non_yogas = [p for p, info in roles.items() if info.get("role") != "YOGAKARAKA"]
        for y in yogas:
            assert (
                evaluate_clause(cl, [_p("RA", 2), _p(y, 2)], lagna_sign=lagna_sign)["status"]
                == "MATCH"
            )
        # Non-yogakaraka planet must NOT match
        assert (
            evaluate_clause(
                cl,
                [_p("RA", 2), _p(non_yogas[0], 2), *[_p(y, 3) for y in yogas]],
                lagna_sign=lagna_sign,
            )["status"]
            == "NO_MATCH"
        )


# --- DEFECT 4: Rahu-Ketu benefic conjunction OR full Parashari aspect ---


def test_defect4_ra_ke_benefic_aspect_and_conjunction() -> None:
    cl = _by_id("RA-KE-C02")
    # Mandatory regression: Jupiter in Aries (1), Ketu in Libra (7) -> 7th full aspect -> MATCH!
    assert evaluate_clause(cl, [_p("JU", 1), _p("KE", 7)], lagna_sign=1)["status"] == "MATCH"
    # Conjunction without aspect
    assert evaluate_clause(cl, [_p("VE", 7), _p("KE", 7)], lagna_sign=1)["status"] == "MATCH"
    # Both present
    assert (
        evaluate_clause(cl, [_p("JU", 1), _p("VE", 7), _p("KE", 7)], lagna_sign=1)["status"]
        == "MATCH"
    )
    # Neither present
    assert evaluate_clause(cl, [_p("KE", 7)], lagna_sign=1)["status"] == "UNKNOWN"
    complete = [_p("KE", 7), _p("SA", 1), *[_p(y, 2) for y in ("JU", "VE", "ME", "MO")]]
    assert evaluate_clause(cl, complete, lagna_sign=1)["status"] == "NO_MATCH"
    assert evaluate_clause(cl, [_p("JU", 2), _p("KE", 7)], lagna_sign=1)["status"] == "UNKNOWN"
    # Malefic aspect only (Saturn in Aries -> 7th aspect on Libra) -> NO_MATCH
    assert evaluate_clause(cl, [_p("SA", 1), _p("KE", 7)], lagna_sign=1)["status"] == "UNKNOWN"
    # Missing Ketu -> UNKNOWN
    assert evaluate_clause(cl, [_p("JU", 1)], lagna_sign=1)["status"] == "UNKNOWN"


# --- DEFECT 5: Conservative 3-valued exception handling ---


def test_defect5_unknown_exception_stays_unknown() -> None:
    fake_clause = {
        "clause_id": "TEST-EXC-3VAL",
        "parent_passage": "TEST",
        "chapter": 55,
        "scope": "MD_AD",
        "md": "RA",
        "ad": "JU",
        "conditions": {"planet": "JU", "attribute": "HOUSE", "operator": "EQ", "value": 9},
        "exceptions": [
            {
                "exception_id": "E1",
                "reason": "Test combustion exception",
                "condition": {
                    "planet": "JU",
                    "attribute": "COMBUST",
                    "operator": "IS",
                    "value": True,
                },
            }
        ],
        "outcomes": [],
    }
    # Exception missing -> UNKNOWN (NOT silently MATCH!)
    assert evaluate_clause(fake_clause, [_p("JU", 9)], lagna_sign=1)["status"] == "UNKNOWN"
    # Confirmed absence of exception -> MATCH
    assert (
        evaluate_clause(fake_clause, [_p("JU", 9, combust=False)], lagna_sign=1)["status"]
        == "MATCH"
    )
    # Confirmed exception -> NO_MATCH
    exc_hit = evaluate_clause(fake_clause, [_p("JU", 9, combust=True)], lagna_sign=1)
    assert exc_hit["status"] == "NO_MATCH" and exc_hit["exception_applied"] is True


# --- Calculation wiring: bav vs bav_points & ENEMY sign ---


def test_wiring_bav_and_enemy_sign() -> None:
    # Production field is `bav` (not `bav_points`)
    assert (
        evaluate_condition(
            {"planet": "JU", "attribute": "ASHTAKAVARGA", "operator": "EQ", "value": 5},
            [_p("JU", 4, bav=5)],
        )["result"]
        == "MATCH"
    )
    # Production dignity does not emit ENEMY; Jupiter in Gemini (ME is natural enemy of JU)
    assert (
        evaluate_condition(
            {
                "planet": "JU",
                "attribute": "DIGNITY",
                "operator": "IN",
                "value": ["DEBILITATED", "ENEMY"],
            },
            [_p("JU", 3, dignity="NEUTRAL")],
        )["result"]
        == "MATCH"
    )


# --- TRUE End-to-End integration test (no manually constructed matrix rows!) ---


def test_true_e2e_singapore_and_london_pipeline(tmp_path) -> None:
    from fastapi.testclient import TestClient

    from parashar.api.app import create_app

    with TestClient(create_app(db_path=tmp_path / "test.db")) as client:
        for local_iso, lat, lon, zone in (
            ("1990-05-15T13:00:00", 1.35, 103.82, "Asia/Singapore"),
            ("1990-05-15T06:00:00", 51.5, -0.12, "Europe/London"),
        ):
            resp = client.post(
                "/v1/kundali/predictive-matrix?as_of_utc=2015-11-03T00:00:00Z",
                json={"local": local_iso, "latitude": lat, "longitude": lon, "zone": zone},
            )
            assert resp.status_code == 200, resp.text
            data = resp.json()
            mat = data["matrix"]
            ej = data["event_judgements_20"]
            assert mat["active_period"]["md"] == "RA"
            assert mat["active_period"]["ad"] == "JU"
            assert mat["active_period"]["pd"] == "VE"
            # V8.1 classical Rahu clauses flow live through the real production API!
            ra_rows = [r for r in mat["rows"] if str(r.get("clause_id") or "").startswith("RA-")]
            assert len(ra_rows) > 0
            assert not any(
                str(r.get("clause_id") or "").startswith("BPHS-055-") for r in mat["rows"]
            )
            assert all(e["affects_score"] is False for e in ej["events"].values())
            evidence = ej["events"]["financial_pressure"]["clause_event_evidence"]
            assert "RA-JU-C03" in {item["clause_id"] for item in evidence}


@pytest.mark.parametrize("house", [None, 0, 13, True])
def test_invalid_lord_reference(house):
    cond = {
        "planet": "KE",
        "attribute": "CONJUNCT_HOUSE_LORD",
        "house": house,
        "operator": "IS",
        "value": True,
    }
    assert evaluate_condition(cond, [_p("KE", 5)], lagna_sign=1)["result"] == "INVALID"
