"""'Why this prediction' explanation objects attached to every predicted domain."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient

from parashar.api.app import create_app
from parashar.astrocore.explanation import DIRECTIONS, FAMILIES, planet_name_en
from parashar.timeephem.ephemeris import SkyfieldEphemeris

KB = Path("src/parashar/knowledge")
BODY = {
    "local": "1990-05-15T10:30:00",
    "latitude": 28.6139,
    "longitude": 77.2090,
    "zone": "Asia/Kolkata",
}


@pytest.fixture(scope="module")
def pred() -> dict[str, Any]:
    c = TestClient(create_app(SkyfieldEphemeris()))
    r = c.post("/v1/kundali/predict?as_of_utc=2026-12-20T06:00:00Z", json=BODY)
    assert r.status_code == 200
    data: dict[str, Any] = r.json()
    return data


def _kb_rules() -> dict[str, dict[str, Any]]:
    out: dict[str, dict[str, Any]] = {}
    for f in ("connective_rules_batch4_matrices.json", "connective_rules_batch5_rich.json"):
        for r in json.loads((KB / f).read_text(encoding="utf-8"))["rules"]:
            out[r["id"]] = r
    for r in json.loads((KB / "rules_bhavesh.json").read_text(encoding="utf-8")):
        out[r["id"]] = r
    return out


def test_every_domain_has_structured_explanation(pred: dict[str, Any]) -> None:
    assert len(pred["domains"]) == 5
    for dom in pred["domains"]:
        ex = dom["explanation"]
        assert ex["domain"] == dom["domain"]
        assert ex["verdict"] in ("favourable", "mixed", "challenging")
        assert 0.0 < ex["confidence"] <= 0.9
        assert set(ex["agreement"]) >= {"supporting", "opposing", "net"}
        assert ex["summary_en"].strip() and ex["summary_hi"].strip()
        assert any("\u0900" <= ch <= "\u097f" for ch in ex["summary_hi"])
        fams = {f["family"] for f in ex["factors"]}
        assert {"dasha", "transit", "strength", "varga", "bhava"} <= fams
        for f in ex["factors"]:
            assert f["family"] in FAMILIES
            assert f["direction"] in DIRECTIONS
            assert f["rule_id"] and f["source"]
            assert f["citation_status"]
            assert f["fact"] and f["fact_hi"]
            assert isinstance(f["weight"], float) and f["weight"] >= 0


def test_agreement_counts_match_factors(pred: dict[str, Any]) -> None:
    for dom in pred["domains"]:
        ex = dom["explanation"]
        sup = [f for f in ex["factors"] if f["direction"] == "supports"]
        opp = [f for f in ex["factors"] if f["direction"] == "opposes"]
        assert ex["agreement"]["supporting"] == len(sup)
        assert ex["agreement"]["opposing"] == len(opp)
        net = round(sum(f["weight"] for f in sup) - sum(f["weight"] for f in opp), 3)
        assert ex["agreement"]["net"] == pytest.approx(net, abs=1e-3)
        assert f"{len(sup)} factors support" in ex["summary_en"]
        assert f"{len(opp)} oppose" in ex["summary_en"]
        if sup and opp:
            assert "disagree" in ex["summary_en"]
            assert "सहमत नहीं" in ex["summary_hi"]


def test_factors_come_from_computed_chart_facts(pred: dict[str, Any]) -> None:
    vim = pred["dasha_convergence"]["vimshottari"]
    planets = pred["transit_gate"]["planets"]
    for dom in pred["domains"]:
        ex = dom["explanation"]
        md = next(f for f in ex["factors"] if f["rule_id"] == "PC-DASHA-MD")
        assert planet_name_en(vim[0]) in md["fact"]
        ju = next(f for f in ex["factors"] if f["rule_id"] == "PC-TRANSIT-JU")
        assert f"BAV {planets['JU']['bav_bindus']}" in ju["fact"]
        assert f"house {planets['JU']['house_from_lagna']} from Lagna" in ju["fact"]
        varga = next(f for f in ex["factors"] if f["family"] == "varga")
        assert f"house {dom['varga_lord_house']}" in varga["fact"]
        sav = next(f for f in ex["factors"] if f["rule_id"] == "PC-SAV")
        assert dom["summary"]["en"].split("SAV avg ")[1].split(" ")[0] in sav["fact"]


def test_kb_cross_references_exist_and_match(pred: dict[str, Any]) -> None:
    kb = _kb_rules()
    vim = pred["dasha_convergence"]["vimshottari"]
    for dom in pred["domains"]:
        for f in dom["explanation"]["factors"]:
            kid = f.get("kb_rule_id")
            if not kid:
                continue
            assert kid in kb, kid
            rule = kb[kid]
            if kid.startswith("MDAD-"):
                assert (rule["md"], rule["ad"]) == (vim[0], vim[1])
            elif kid.startswith("GOCH-"):
                pid = f["rule_id"].rsplit("-", 1)[1]
                assert rule["planet"] == pid
                assert (
                    rule["house_from_moon"]
                    == pred["transit_gate"]["planets"][pid]["house_from_moon"]
                )
            elif kid.startswith("R-BHAV-"):
                assert rule["provenance"]["reference"] == f["locator"]
                assert rule["provenance"]["source_text"] == f["source"]
                # chapter-only reference: must not be presented as verse-cited
                assert f["citation_status"] == "CHAPTER_LOCATOR_ONLY"


def test_uncited_evidence_is_disclosed(pred: dict[str, Any]) -> None:
    for dom in pred["domains"]:
        ex = dom["explanation"]
        assert ex["uncited_factors"] == len(ex["factors"])  # nothing is verse-verified yet
        assert "verified verse citation" in ex["summary_en"]
        assert "श्लोक" in ex["summary_hi"]
        assert len(ex["summary_en"].split()) < 120
