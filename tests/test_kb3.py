"""Validation tests for Knowledge Bank 3.0 (Provenance, 4 Authorities, Subjects, Judgement, Specialist)."""

from __future__ import annotations

import json
from pathlib import Path

from fastapi.testclient import TestClient

from parashar.api.app import create_app
from parashar.knowledge.corpus import (
    DEFAULT_REGISTRY,
    evaluate_knowledge_bank,
    load_bhavesh_corpus,
    load_corpus,
    load_brihat_jataka_corpus,
    load_graha_bhava_corpus,
    load_hora_sara_corpus,
    load_jaimini_corpus,
    load_jataka_parijata_corpus,
    load_patrika_corpus,
    load_sarvartha_chintamani_corpus,
    load_sources_registry,
    load_subjects_corpus,
    load_synthesis_corpus,
    load_timing_corpus,
    load_varga_corpus,
    load_yogas_corpus,
)
from parashar.knowledge.judgement import JUDGEMENT_FRAMEWORKS, resolve_contradictions
from parashar.knowledge.specialist_engine import load_experimental_bank, load_specialist_bank


def test_kb3_500_rules_load_and_link_to_sources() -> None:
    sources = {s["source_id"] for s in load_sources_registry()}
    loaders = (
        load_corpus,
        load_patrika_corpus,
        load_synthesis_corpus,
        load_bhavesh_corpus,
        load_graha_bhava_corpus,
        load_yogas_corpus,
        load_timing_corpus,
        load_jaimini_corpus,
        load_varga_corpus,
        load_brihat_jataka_corpus,
        load_jataka_parijata_corpus,
        load_sarvartha_chintamani_corpus,
        load_hora_sara_corpus,
        load_subjects_corpus,
    )
    total = 0
    seen_ids: set[str] = set()
    for loader in loaders:
        rules, _ = loader(registry=DEFAULT_REGISTRY)
        total += len(rules)
        for r in rules:
            assert r.id not in seen_ids
            seen_ids.add(r.id)
            sid = r.provenance.get("source_id")
            assert sid in sources, f"{r.id} missing valid source_id: {sid}"
            stxt = str(r.provenance.get("source_text", ""))
            ref = str(r.provenance.get("reference", ""))
            if "Brihat Parashara" in stxt or "BPHS" in stxt:
                for other in ("Saravali", "Phaladeepika", "Brihat Jataka", "Jataka Parijata"):
                    assert other.lower() not in ref.lower(), f"Conflation in {r.id}: {stxt} ({ref})"
    assert total == 504


def test_kb3_judgement_specialist_and_experimental_decoupled() -> None:
    assert set(JUDGEMENT_FRAMEWORKS) == {
        "career",
        "relationships",
        "wealth",
        "education",
        "property",
        "family",
    }
    res = resolve_contradictions(
        [
            {"presentation_category": "MAIN_INDICATION"},
            {"presentation_category": "QUALIFICATION"},
        ]
    )
    assert res["balance"] == "BALANCED"

    spec_dir = Path("src/parashar/knowledge/specialist")
    for fname in (
        "rules_prasna.json",
        "rules_muhurta.json",
        "rules_tajika.json",
        "rules_samhita.json",
    ):
        data = json.loads((spec_dir / fname).read_text(encoding="utf-8"))
        assert len(data) >= 1

    exp = json.loads(
        Path("src/parashar/knowledge/experimental/rules_kp_nadi.json").read_text(encoding="utf-8")
    )
    assert all(item.get("enabled_by_default") is False for item in exp)


def test_kb3_evaluate_knowledge_bank_with_new_facts() -> None:
    facts = {
        "lagna.sign": 4,
        "graha.su.deeptadi": "DEEPTA",
        "graha.ju.functional_nature": "BENEFIC",
        "graha.ju.baladi": "YUVA",
        "bhava.10.bala_tier": "STRONG",
        "lord_in_house.10.dignity": "EXALTED",
        "dasha.ashtottari.applicable": True,
        "lagna.indu_house": 2,
        "upagraha.dhooma.house": 1,
        "upagraha.upaketu.house": 9,
        "graha.mo.nakshatra_pada": 1,
    }
    matched = evaluate_knowledge_bank(facts, include_synthesis=True)
    ids = {m["rule_id"] for m in matched}
    assert "R-SUBJ-0001" in ids
    assert "R-HS-0001" in ids
    assert "R-SC-0001" in ids
    assert "R-SUBJ-0005" in ids
    assert "R-SUBJ-0007" in ids
    assert "R-SUBJ-0008" in ids
    assert "R-SUBJ-0009" in ids
    assert "R-SUBJ-0010" in ids


def test_kb3_specialist_endpoint_and_ask_judgement_runtime() -> None:
    assert load_experimental_bank("KP", opt_in=False) == []
    assert len(load_experimental_bank("KP", opt_in=True)) == 1
    assert len(load_specialist_bank("PRASNA")) >= 2

    client = TestClient(create_app())
    r_spec = client.get("/v1/knowledge/specialist/PRASNA")
    assert r_spec.status_code == 200
    assert r_spec.json()["system"] == "PRASNA"
    assert client.get("/v1/knowledge/specialist/UNKNOWN").status_code == 404

    r_ask = client.post(
        "/v1/kundali/ask",
        json={
            "local": "1990-05-15T10:30:00",
            "latitude": 28.6139,
            "longitude": 77.2090,
            "zone": "Asia/Kolkata",
            "question": "Should I switch my job for career growth?",
        },
    )
    assert r_ask.status_code == 200
    data = r_ask.json()
    assert data["judgement_framework"]["bhavas"] == [10, 6, 11, 2]
    assert "balance" in data["contradiction_resolution"]
