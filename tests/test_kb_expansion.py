"""Tests for expanded BPHS Knowledge Bank (Batches 1-3 + Provenance Registry)."""

from __future__ import annotations

import random

from parashar.contracts.panchang import SIGN_LORD
from parashar.knowledge.corpus import (
    evaluate_knowledge_bank,
    load_bhavesh_corpus,
    load_corpus,
    load_graha_bhava_corpus,
    load_patrika_corpus,
    load_sources_registry,
    load_synthesis_corpus,
    load_yogas_corpus,
)
from parashar.knowledge.schema import (
    LANGUAGE_CLASSES,
    REQUIRED_PROVENANCE,
    RULE_ID_RE,
    TIERS,
)

GRAHAS_9 = ("SU", "MO", "MA", "ME", "JU", "VE", "SA", "RA", "KE")
GRAHAS_7 = ("SU", "MO", "MA", "ME", "JU", "VE", "SA")
DIGNITIES = ("EXALTED", "OWN", "MOOLATRIKONA", "FRIEND", "NEUTRAL", "ENEMY", "DEBILITATED")


def test_sources_registry_structure_and_coverage() -> None:
    sources = load_sources_registry()
    assert len(sources) >= 20
    required_fields = {
        "source_id",
        "text",
        "edition",
        "chapter",
        "verses",
        "topic",
        "school",
        "authority_tier",
    }
    schools = set()
    ids = set()
    for entry in sources:
        assert required_fields <= set(entry.keys())
        for k in required_fields:
            assert str(entry[k]).strip(), f"Empty {k} in {entry}"
        assert entry["source_id"] not in ids
        ids.add(entry["source_id"])
        schools.add(entry["school"])
    assert {"BPHS", "PHALADEEPIKA", "SARAVALI", "JAIMINI"} <= schools


def test_all_kb_corpora_load_and_bilingual_completeness() -> None:
    bphs, _ = load_corpus()
    pat, _ = load_patrika_corpus()
    syn, _ = load_synthesis_corpus()
    bhav, h_bhav = load_bhavesh_corpus()
    grbh, h_grbh = load_graha_bhava_corpus()
    yoga, h_yoga = load_yogas_corpus()

    assert len(bhav) == 144 and len(h_bhav) == 64
    assert len(grbh) == 108 and len(h_grbh) == 64
    assert len(yoga) >= 60 and len(h_yoga) == 64

    all_rules = bphs + pat + syn + bhav + grbh + yoga
    all_ids = [r.id for r in all_rules]
    assert len(all_ids) == len(set(all_ids)), "Duplicate rule IDs across corpora"

    for r in bhav + grbh + yoga:
        assert RULE_ID_RE.match(r.id), f"Invalid rule ID {r.id}"
        assert r.language_class in LANGUAGE_CLASSES
        assert r.tier in TIERS
        assert set(r.templates.keys()) == {"en", "hi"}
        assert r.templates["en"].strip()
        assert r.templates["hi"].strip()
        for f in REQUIRED_PROVENANCE:
            assert str(r.provenance.get(f, "")).strip(), f"{r.id} missing provenance {f}"


def _make_diverse_chart_facts(rng: random.Random) -> dict[str, object]:
    asc_sign = rng.randint(1, 12)
    planet_houses = {pid: rng.randint(1, 12) for pid in GRAHAS_9}
    facts: dict[str, object] = {
        "yoga.gajakesari.formed": rng.choice([True, False]),
        "yoga.gajakesari.qualified": rng.choice([True, False]),
        "yoga.gajakesari.strength": round(rng.uniform(0.2, 0.95), 2),
        "yoga.sunapha": rng.choice([True, False]),
        "yoga.anapha": rng.choice([True, False]),
        "yoga.durudhara": rng.choice([True, False]),
        "yoga.kemadruma": rng.choice([True, False]),
        "yoga.kemadruma.cancelled": rng.choice([True, False]),
    }
    for h in range(1, 13):
        lord = SIGN_LORD[(asc_sign + h - 2) % 12]
        facts[f"house.{h}.lord"] = lord
        facts[f"house.{h}.rashi_occupants"] = [pid for pid, ph in planet_houses.items() if ph == h]
        facts[f"lord_in_house.{h}.rashi"] = planet_houses[lord]
        facts[f"lord_in_house.{h}.dignity"] = rng.choice(DIGNITIES)
        facts[f"kartari.house.{h}.shubha.formed"] = rng.choice([True, False])
        facts[f"kartari.house.{h}.papa.formed"] = rng.choice([True, False])
    for pid in GRAHAS_7:
        pk = pid.lower()
        dig = rng.choice(DIGNITIES)
        facts[f"graha.{pk}.dignity"] = dig
        facts[f"graha.{pk}.combust.state"] = rng.choice(["YES", "NO"])
        facts[f"graha.{pk}.combust.severity"] = round(rng.uniform(0.0, 0.9), 2)
        facts[f"graha.{pk}.shadbala.ratio"] = round(rng.uniform(0.6, 1.4), 2)
        facts[f"neecha_bhanga.{pk}.formed"] = dig == "DEBILITATED" and rng.choice([True, False])
        facts[f"neecha_bhanga.{pk}.raja_yoga"] = dig == "DEBILITATED" and rng.choice([True, False])
    return facts


def test_diverse_charts_low_jaccard_overlap() -> None:
    rng = random.Random(20261207)
    rule_sets: list[set[str]] = []
    for _ in range(20):
        facts = _make_diverse_chart_facts(rng)
        res = evaluate_knowledge_bank(facts, include_synthesis=False)
        assert len(res) >= 15
        for item in res:
            assert item["text"]["en"].strip()
            assert item["text"]["hi"].strip()
            assert item["provenance"]["source_text"]
        rule_sets.append({item["rule_id"] for item in res})

    jaccards = []
    for i in range(len(rule_sets)):
        for j in range(i + 1, len(rule_sets)):
            a, b = rule_sets[i], rule_sets[j]
            jaccards.append(len(a & b) / len(a | b))
    mean_jaccard = sum(jaccards) / len(jaccards)
    assert mean_jaccard < 0.50, f"Mean Jaccard overlap {mean_jaccard:.3f} >= 0.50"
