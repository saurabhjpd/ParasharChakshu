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
    assert eval_condition_tree(r_su["condition_tree"], {"dasha.md_lord": "SU", "SU.dignity": "EXALTED"}).status == "MATCH"
    assert eval_condition_tree(r_su["condition_tree"], {"dasha.md_lord": "SU", "SU.dignity": "DEBILITATED"}).status == "NO_MATCH"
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

