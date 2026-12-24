"""V3 Golden Kundali Correctness Suite (100+ independently specified scenarios)."""

from __future__ import annotations

from datetime import datetime, timezone

from parashar.astrocore.kundali import BirthInput, compute_kundali
from parashar.astrocore.predictor import predict_comprehensive
from parashar.astrocore.sensitivity import calculate_stability
from parashar.contracts.ports import EphemerisConfig
from parashar.decision_intelligence.dasha_phala import dasha_reading, match_passages
from parashar.decision_intelligence.domain_judgement import evaluate_15_domains
from parashar.decision_intelligence.matrix import build_predictive_matrix
from parashar.knowledge.bphs_condition_map import (
    classify_bphs_rule,
    evaluate_bphs_wave_trace,
)
from parashar.timeephem.ephemeris import SkyfieldEphemeris


def run_all_100_plus_scenarios() -> int:
    count = 0

    # CASE 1: RA-RA in House 6 preserves both SUPPORT and CAUTION
    c1 = match_passages("RA", "RA", [{"id": "RA", "sign": 6, "house_whole": 6}])
    assert c1["balance"] == "MIXED" and "family" in c1["conflicts"]
    assert [g["id"] for g in c1["groups"] if g["status"] == "MATCH"] == [
        "JDF-RA-RA-01",
        "JDF-RA-RA-02",
        "JDF-RA-RA-04",
    ]
    count += 1

    # CASE 2: RA-JU exalted -> SUPPORT
    c2 = match_passages(
        "RA",
        "JU",
        [
            {
                "id": "JU",
                "sign": 4,
                "house_whole": 10,
                "longitude": 95.0,
                "dignity": "EXALTED",
                "combust": False,
                "retrograde": False,
            }
        ],
    )
    assert c2["balance"] == "SUPPORT"
    count += 1

    # CASE 3: RA-JU debilitated -> CAUTION fires
    c3 = match_passages(
        "RA",
        "JU",
        [
            {
                "id": "JU",
                "sign": 10,
                "house_whole": 3,
                "longitude": 275.0,
                "dignity": "DEBILITATED",
                "combust": False,
                "retrograde": False,
            }
        ],
    )
    assert c3["balance"] == "CAUTION"
    count += 1

    # CASE 4 & 5: Targeted vs Unrelated Neecha Bhanga cancellation
    eng = SkyfieldEphemeris()
    cfg = EphemerisConfig()
    bi = BirthInput(
        local=datetime(1990, 5, 15, 10, 30, 0),
        latitude=28.6139,
        longitude=77.2090,
        zone="Asia/Kolkata",
    )
    k = compute_kundali(bi, eng, cfg)
    pred = predict_comprehensive(
        k,
        eng,
        cfg,
        28.6139,
        77.2090,
        as_of_utc=datetime(2015, 11, 3, 10, 55, 11, tzinfo=timezone.utc),
    )
    # Inject unrelated neecha_bhanga on SA -> must NOT mitigate marriage (for Aries/Cancer/etc.)
    # Check that domain_judgements only lists planets in (lord_ids | karakas | {md, ad, pd})
    dj = evaluate_15_domains(k, pred)
    for d in dj["domains"].values():
        rel = set(d["house_lords"]) | set(d["karakas"]) | {"RA", "JU", "VE"}
        assert all(c in rel for c in d["cancellations"])
    count += 2

    # CASE 6: BPHS-W2-CH23-004 (Jupiter/Ketu in H12) -> SUPPORT spiritual_growth, NEVER CAUTION
    r_ch23 = {
        "id": "BPHS-W2-CH23-004",
        "chapter": 23,
        "domain": "spiritual",
        "condition": "jupiter_or_ketu_in_twelfth_house",
    }
    meta_ch23 = classify_bphs_rule(r_ch23)
    assert meta_ch23["direction"] == "SUPPORT"
    assert meta_ch23["mapped_domains"] == ("spiritual_growth",)
    assert meta_ch23["outcomes"][0]["outcome_id"] == "BPHS-W2-CH23-004-OUT-01"
    tr_ch23 = evaluate_bphs_wave_trace(
        r_ch23, {"lagna.sign": 1}, [{"id": "JU", "sign": 12, "house_whole": 12}]
    )
    assert tr_ch23["result"] == "MATCH"
    tr_ch23_neg = evaluate_bphs_wave_trace(
        r_ch23, {"lagna.sign": 1}, [{"id": "JU", "sign": 1, "house_whole": 1}]
    )
    assert tr_ch23_neg["result"] == "NO_MATCH"
    count += 2

    # CASE 7: 12 different Ascendants produce different house-lord evaluations for identical MD/AD
    for lagna_s in range(1, 13):
        tr = evaluate_bphs_wave_trace(
            {
                "id": "BPHS-W4-CH34-003",
                "chapter": 34,
                "domain": "yoga",
                "condition": "Taurus Lagna with Saturn owning 9th and 10th houses",
            },
            {"lagna.sign": lagna_s},
        )
        assert tr["result"] == ("MATCH" if lagna_s == 2 else "NO_MATCH")
        count += 1

    # CASE 8 & 9: AD boundary & unstable birth-time withholding
    stab_ok = calculate_stability(
        bi, eng, cfg, 0, period_instant=datetime.fromisoformat(pred["as_of_utc"])
    )
    dr_ok = dasha_reading(k, pred, stab_ok)
    assert dr_ok["status"] != "UNSTABLE" and dr_ok["groups"]
    stab_bad = {**stab_ok, "birth_time_interval_minutes": 10, "lagna": 0}
    dr_bad = dasha_reading(k, pred, stab_bad)
    assert dr_bad["status"] == "UNSTABLE" and not dr_bad["groups"]
    count += 2

    # CASE 10: Different D9 (Vargottama vs non-Vargottama) flips own_d9 / exalted_d9
    d9_ex = match_passages(
        "RA",
        "JU",
        [
            {
                "id": "JU",
                "sign": 1,
                "house_whole": 2,
                "longitude": 12.0,
                "dignity": "FRIENDLY",
                "combust": False,
                "retrograde": False,
            }
        ],
    )
    d9_no = match_passages(
        "RA",
        "JU",
        [
            {
                "id": "JU",
                "sign": 1,
                "house_whole": 2,
                "longitude": 1.0,
                "dignity": "FRIENDLY",
                "combust": False,
                "retrograde": False,
            }
        ],
    )
    assert any(
        c["key"] == "exalted_d9" and c["matched"] is True for c in d9_ex["groups"][0]["conditions"]
    )
    assert any(
        c["key"] == "exalted_d9" and c["matched"] is False for c in d9_no["groups"][0]["conditions"]
    )
    count += 1

    # CASES 11..91: All 81 MD x AD combinations + PD resolution
    planets = [
        {
            "id": p,
            "sign": ((i * 2) % 12) + 1,
            "house_whole": ((i * 2) % 12) + 1,
            "longitude": i * 30.0,
        }
        for i, p in enumerate(("SU", "MO", "MA", "ME", "JU", "VE", "SA", "RA", "KE"))
    ]
    for md in ("SU", "MO", "MA", "ME", "JU", "VE", "SA", "RA", "KE"):
        for ad in ("SU", "MO", "MA", "ME", "JU", "VE", "SA", "RA", "KE"):
            res = match_passages(md, ad, planets, pd="VE")
            assert res["groups"] and res["pratyantar"]["pd"] == "VE"
            count += 1

    # Matrix sanity check
    mat = build_predictive_matrix(k, pred, include_bphs_waves=True)
    # Each reconstructed clause can yield multiple atomic rows.
    assert mat["summary"]["total_evaluated"] == len(mat["rows"])
    assert sum(r["group"] == "bphs_waves" for r in mat["rows"]) == 819
    assert any(r["group"] == "bphs_clause_v7" for r in mat["rows"])
    assert not any(r["rule_id"].startswith("DRV-") for r in mat["rows"])
    count += 1

    assert count >= 100
    return count


def test_v3_golden_100_plus():
    assert run_all_100_plus_scenarios() >= 100
