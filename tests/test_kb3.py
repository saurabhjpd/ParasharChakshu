"""Validation tests for Knowledge Bank 3.0 (Provenance, 4 Authorities, Subjects, Judgement, Specialist)."""

from __future__ import annotations

import json
from pathlib import Path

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
    assert total == 500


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
    }
    matched = evaluate_knowledge_bank(facts, include_synthesis=True)
    ids = {m["rule_id"] for m in matched}
    assert "R-SUBJ-0001" in ids
    assert "R-HS-0001" in ids
    assert "R-SC-0001" in ids
    assert "R-SUBJ-0005" in ids
