"""Independent tests for V43.1-V49: typed planetary nature, V45 converted rules & dasha-reading API."""

from __future__ import annotations

import json
import os
from pathlib import Path

from fastapi.testclient import TestClient

from parashar.api.app import create_app
from parashar.knowledge import pg_backend_bridge
from parashar.knowledge.planetary_nature_v44 import (
    functional_nature,
    natural_nature,
    owned_houses,
)
from parashar.knowledge.universal_condition_engine import eval_condition_tree

V45_DIR = Path(__file__).resolve().parents[1] / "src/parashar/knowledge/classical/v45_converted"


def _load_rule(filename: str, rule_id: str) -> dict:
    data = json.loads((V45_DIR / filename).read_text(encoding="utf-8"))
    return next(r for r in data["rules"] if r["rule_id"] == rule_id)


def test_v44_natural_vs_functional_nature_distinction() -> None:
    # Jupiter is always naturally benefic, even for Libra Lagna where it rules 3 & 6 (functional malefic)
    assert natural_nature("JU") == "NATURAL_BENEFIC"
    assert "FUNCTIONAL_MALEFIC" in functional_nature("JU", 7)  # Libra
    # Saturn is always naturally malefic, yet Yogakaraka for Taurus (rules 9 & 10)
    assert natural_nature("SA") == "NATURAL_MALEFIC"
    assert "YOGAKARAKA" in functional_nature("SA", 2)  # Taurus
    assert "FUNCTIONAL_BENEFIC" in functional_nature("SA", 2)
    # Mars is Yogakaraka for Leo (rules 4 & 9)
    assert owned_houses("MA", 5) == (4, 9)
    assert "YOGAKARAKA" in functional_nature("MA", 5)
    # Conditional nature returns None when required fact is missing
    assert natural_nature("MO") is None
    assert natural_nature("MO", moon_is_waxing=True) == "CONDITIONAL_BENEFIC"
    assert natural_nature("MO", moon_is_waxing=False) == "CONDITIONAL_MALEFIC"
    assert natural_nature("ME") is None
    assert natural_nature("ME", mercury_conjunct_malefic=True) == "CONDITIONAL_MALEFIC"
    assert natural_nature("ME", mercury_conjunct_malefic=False) == "CONDITIONAL_BENEFIC"


def test_v45_ph_ch15_rules_pos_neg_unknown() -> None:
    r1 = _load_rule("ph_ch15_bhava_chinta.json", "PH-15-01-R01")
    assert eval_condition_tree(r1["condition_tree"], {
        "bhava.benefic_association_or_aspect": True,
        "bhava.lord_associates_or_aspects": False,
        "bhava.malefic_association_or_aspect": False,
    }).status == "MATCH"
    assert eval_condition_tree(r1["condition_tree"], {
        "bhava.benefic_association_or_aspect": True,
        "bhava.malefic_association_or_aspect": True,
    }).status == "NO_MATCH"
    assert eval_condition_tree(r1["condition_tree"], {}).status == "UNKNOWN"

    r13 = _load_rule("ph_ch15_bhava_chinta.json", "PH-15-13-R01")
    assert eval_condition_tree(r13["condition_tree"], {"planet.in_sandhi": True}).status == "MATCH"
    assert eval_condition_tree(r13["condition_tree"], {"planet.in_sandhi": False}).status == "NO_MATCH"
    assert eval_condition_tree(r13["condition_tree"], {}).status == "UNKNOWN"


def test_v45_uk_k1_ch6_rules_pos_neg_wrong_md_unknown() -> None:
    r_pos = _load_rule("uk_k1_ch6_dashas.json", "UK-K1C6-10-POS")
    assert eval_condition_tree(r_pos["condition_tree"], {"dasha.md_lord": "JU", "JU.avastha_favourable": True}).status == "MATCH"
    assert eval_condition_tree(r_pos["condition_tree"], {"dasha.md_lord": "SA", "JU.avastha_favourable": True}).status == "NO_MATCH"
    assert eval_condition_tree(r_pos["condition_tree"], {"dasha.md_lord": "JU"}).status == "UNKNOWN"

    r_neg = _load_rule("uk_k1_ch6_dashas.json", "UK-K1C6-10-NEG")
    assert eval_condition_tree(r_neg["condition_tree"], {"dasha.md_lord": "JU", "JU.avastha_afflicted": True}).status == "MATCH"
    assert eval_condition_tree(r_neg["condition_tree"], {"dasha.md_lord": "JU", "JU.avastha_afflicted": False}).status == "NO_MATCH"


def test_v45_sc_ch13_rules_pos_neg_unknown() -> None:
    r_su = _load_rule("sc_ch13_dashas_avasthas.json", "SC-13-01-SU")
    assert eval_condition_tree(r_su["condition_tree"], {"dasha.md_lord": "SU", "SU.is_deep_exalted": True}).status == "MATCH"
    assert eval_condition_tree(r_su["condition_tree"], {"dasha.md_lord": "SU", "SU.is_deep_exalted": False}).status == "NO_MATCH"
    assert eval_condition_tree(r_su["condition_tree"], {"dasha.md_lord": "SU"}).status == "UNKNOWN"

    r_mo = _load_rule("sc_ch13_dashas_avasthas.json", "SC-13-05-MO-DEB-D9")
    assert eval_condition_tree(r_mo["condition_tree"], {"dasha.md_lord": "MO", "MO.d9_sign": 8}).status == "MATCH"
    assert eval_condition_tree(r_mo["condition_tree"], {"dasha.md_lord": "MO", "MO.d9_sign": 2}).status == "NO_MATCH"


def test_v43_1_dasha_reading_endpoint_returns_200_json_and_postgres() -> None:
    if not os.environ.get("PG_APP_PASSWORD"):
        return
    client = TestClient(create_app())
    req = {
        "local": "1985-07-04T09:10:00",
        "latitude": 23.3432,
        "longitude": 85.3094,
        "zone": "Asia/Kolkata",
        "gender": "M",
    }
    prev = os.environ.get("KNOWLEDGE_BACKEND")
    try:
        outs = {}
        for mode in ("json", "postgres"):
            os.environ["KNOWLEDGE_BACKEND"] = mode
            pg_backend_bridge.invalidate_all_runtime_caches()
            resp = client.post("/v1/kundali/dasha-reading?as_of_utc=2026-07-04T06:30:00Z", json=req)
            assert resp.status_code == 200
            outs[mode] = resp.json()
        assert outs["json"]["md"] == outs["postgres"]["md"] == "JU"
        assert outs["json"]["ad"] == outs["postgres"]["ad"] == "ME"
        assert outs["json"]["pd"] == outs["postgres"]["pd"] == "MA"
        assert outs["json"] == outs["postgres"]
    finally:
        if prev is None:
            os.environ.pop("KNOWLEDGE_BACKEND", None)
        else:
            os.environ["KNOWLEDGE_BACKEND"] = prev


def test_v45_all_converted_rules_schema_and_uniqueness() -> None:
    manifest_path = Path(__file__).resolve().parents[1] / "docs/v45_v49_final/DATABASE_RELEASE_MANIFEST.json"
    expected_total = json.loads(manifest_path.read_text(encoding="utf-8"))["candidate_02_rules"]
    seen_rules: set[str] = set()
    seen_outcomes: set[str] = set()
    total = 0
    for p in sorted(V45_DIR.glob("*.json")):
        batch = json.loads(p.read_text(encoding="utf-8"))
        assert batch["scoring_eligibility"] is False
        assert batch["expert_review_status"] == "PENDING"
        for r in batch["rules"]:
            assert r["rule_id"] not in seen_rules, f"dup rule_id {r['rule_id']}"
            seen_rules.add(r["rule_id"])
            assert r["verse_uid"]
            assert isinstance(r["condition_tree"], dict) and r["condition_tree"]
            assert r["outcomes"]
            for o in r["outcomes"]:
                assert o["outcome_id"] not in seen_outcomes, f"dup outcome {o['outcome_id']}"
                seen_outcomes.add(o["outcome_id"])
                assert o["polarity"] in ("SUPPORT", "CAUTION", "MIXED", "NEUTRAL", "AMBIGUOUS", "INFO")
                assert o["en"] and o["hi"]
            res = eval_condition_tree(r["condition_tree"], {})
            assert res.status in ("UNKNOWN", "NO_MATCH", "UNSUPPORTED"), (r["rule_id"], res)
            total += 1
    assert total == expected_total


def test_v51_deep_dignity_degree_fixes() -> None:
    from parashar.knowledge.v45_chart_facts import extract_chart_facts

    # Ranchi Jupiter at 21.9899° Capricorn MUST NOT match SC-15-JU-DEEP-DEB (5° ± 1°)
    r_sc15 = _load_rule("sc_ch15_dashas.json", "SC-15-JU-DEEP-DEB")
    facts_ranchi = extract_chart_facts(5, {"JU": 10}, md_lord="JU", planet_degrees={"JU": 21.9899})
    assert facts_ranchi["JU.is_deep_debilitated"] is False
    assert eval_condition_tree(r_sc15["condition_tree"], facts_ranchi).status == "NO_MATCH"

    # Jupiter at exactly 5.0° Capricorn MUST match SC-15-JU-DEEP-DEB
    facts_deep = extract_chart_facts(5, {"JU": 10}, md_lord="JU", planet_degrees={"JU": 5.0})
    assert facts_deep["JU.is_deep_debilitated"] is True
    assert eval_condition_tree(r_sc15["condition_tree"], facts_deep).status == "MATCH"

    # Sun at 20° Aries MUST NOT match SC-13-01-SU (paramoccha = 10° Aries)
    r_su = _load_rule("sc_ch13_dashas_avasthas.json", "SC-13-01-SU")
    assert eval_condition_tree(r_su["condition_tree"], extract_chart_facts(5, {"SU": 1}, md_lord="SU", planet_degrees={"SU": 20.0})).status == "NO_MATCH"
    assert eval_condition_tree(r_su["condition_tree"], extract_chart_facts(5, {"SU": 1}, md_lord="SU", planet_degrees={"SU": 10.0})).status == "MATCH"


def test_v52_postgres_candidate_evaluation_zero_invalid() -> None:
    if not os.environ.get("PG_APP_PASSWORD"):
        return
    from parashar.knowledge.v45_chart_facts import (
        evaluate_release_from_postgres,
        extract_chart_facts,
    )

    facts = extract_chart_facts(
        5,
        {"SU": 3, "MO": 10, "MA": 3, "ME": 4, "JU": 10, "VE": 2, "SA": 7, "RA": 1, "KE": 7},
        md_lord="JU", ad_lord="ME", pd_lord="MA", sukshma_lord="VE", prana_lord="KE",
        planet_degrees={"JU": 21.9899, "SU": 18.46, "MO": 12.0},
        planet_d9_signs={"JU": 4},
        planet_retrograde={"JU": True},
    )
    res = evaluate_release_from_postgres("v51_candidate_03_verified", facts)
    assert res["mode"] == "RESEARCH_ONLY_POSTGRES"
    assert res["scoring_eligibility"] is False
    assert res["total_rules_loaded"] == 2892
    assert res["status_counts"].get("INVALID", 0) == 0
    matched_ids = {m["rule_id"] for m in res["matched"]}
    assert "SC-15-JU-DEEP-DEB" not in matched_ids
    assert "SC-15-JU-H06" in matched_ids
    assert "SC-15-JU-RETROGRADE" in matched_ids


