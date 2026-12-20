"""KB integrity gate: repeated phrases, impossible conditions, duplicates, honest labels, Tier-A."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from parashar.knowledge.corpus import (
    KB_RULE_DIR,
    RULE_FILES,
    load_bhavesh_corpus,
    load_corpus,
    load_jaimini_corpus,
    tier_gate_report,
)
from parashar.knowledge.kb_integrity import (
    GENERATED_FILES,
    audit_rules,
    condition_issues,
    duplicate_groups,
    fix_text,
    iter_rule_files,
    text_issues,
)
from parashar.knowledge.schema import TIER_DEMOTION_NO_VERSE, has_verse_locator

ALL_FILES = list(iter_rule_files())


@pytest.mark.parametrize("fname,rules,kind", ALL_FILES, ids=[f for f, _, _ in ALL_FILES])
def test_rule_file_has_no_integrity_issues(fname: str, rules: list, kind: str) -> None:
    audit = audit_rules(fname, rules, kind)
    assert audit["issues"] == {}, {k: v["ids"][:10] for k, v in audit["issues"].items()}
    assert audit["duplicates"]["exact"] == []
    assert audit["duplicates"]["near_mirror"] == []


def test_generated_batches_are_labelled_uncited() -> None:
    for fname, rules, _ in ALL_FILES:
        if fname in GENERATED_FILES:
            assert {r["citation_status"] for r in rules} == {"GENERATED_UNCITED"}, fname


def test_rule_ids_unique_across_connective_files() -> None:
    ids = [r["id"] for f, rules, kind in ALL_FILES if kind == "connective" for r in rules]
    assert len(ids) == len(set(ids))


# ---- detectors catch the defect classes they were built for (regression seeds) ----


@pytest.mark.parametrize(
    "text,issue",
    [
        (
            "स्वयं, आत्मविश्वास और दिशा तथा आत्मविश्वास, सम्मान और ऊर्जा को सक्रिय करता है।",
            "repeated_list_item",
        ),
        (
            "brings mind, emotional steadiness, and home into matters of home & learning.",
            "repeated_list_item",
        ),
        ("themes of finances and speech and speech, trade, and skill come forward.", "x_and_x"),
        ("कुंडली मिलान में मंगल विचार विचार (स्तर 1) जुड़ा है।", "duplicated_word"),
        ("Sun transiting the 1th from your Moon.", "ordinal_fill_defect"),
        ("Your {planet} in the house.", "placeholder_unfilled"),
        ("Result: TODO", "placeholder_unfilled"),
    ],
)
def test_text_detectors(text: str, issue: str) -> None:
    assert issue in text_issues(text)


def test_fix_text_removes_repeat_mechanically() -> None:
    new, acts = fix_text(
        "Saturn activates self, confidence, and direction alongside discipline, patience, and "
        "steady work, and asks for patience, measured decisions, and steady effort.",
        "en",
    )
    assert "repeated_list_item" in acts
    assert new.count("patience") == 1
    assert text_issues(new) == {}


@pytest.mark.parametrize(
    "cond,issue",
    [
        ("Sun and Sun in conjunction or mutual Graha Drishti.", "SELF_CONJUNCTION"),
        (
            "Rahu and Ketu in conjunction or mutual Graha Drishti.",
            "RAHU_KETU_CONJUNCTION_OR_ASPECT",
        ),
        ("Sun and Venus in mutual 7th aspect.", "INNER_PLANET_MUTUAL_ASPECT_IMPOSSIBLE"),
        ("Mercury and Venus in opposition.", "INNER_PLANET_MUTUAL_ASPECT_IMPOSSIBLE"),
        ("Lord of 4th house in conjunction with lord of 4th house.", "SELF_CONJUNCTION"),
        ("Venus in the 7th from the Sun brings harmony.", "INNER_PLANET_ELONGATION_IMPOSSIBLE"),
        ("Mercury placed in 3rd house from Sun.", "INNER_PLANET_ELONGATION_IMPOSSIBLE"),
        ("Rahu deeply combust near the Sun.", "NODE_COMBUSTION_IMPOSSIBLE"),
    ],
)
def test_condition_detectors(cond: str, issue: str) -> None:
    assert issue in condition_issues({"condition": cond, "en": "", "bank": "aspects"})


def test_possible_conditions_pass() -> None:
    for cond in (
        "Sun and Mercury in conjunction.",
        "Sun and Saturn in conjunction or mutual Graha Drishti.",
        "Mercury in the 2nd from the Sun.",
    ):
        assert condition_issues({"condition": cond, "en": "", "bank": "aspects"}) == []


@pytest.mark.parametrize(
    "cond,issue",
    [
        (
            "Pancha Mahapurusha involving Sun centered on the 10th house (career).",
            "MAHAPURUSHA_DEFINITION_INVALID",
        ),
        (
            "Pancha Mahapurusha involving Mars centered on the 3rd house (courage).",
            "MAHAPURUSHA_DEFINITION_INVALID",
        ),
        (
            "Chandra Yoga involving Sun centered on the 2nd house (wealth).",
            "CHANDRA_YOGA_EXCLUDES_SUN_AND_NODES",
        ),
        (
            "Surya Yoga involving Moon centered on the 2nd house (wealth).",
            "SURYA_YOGA_EXCLUDES_MOON_AND_NODES",
        ),
    ],
)
def test_yoga_definition_detectors(cond: str, issue: str) -> None:
    assert issue in condition_issues({"condition": cond, "en": "", "bank": "yogas"})


def test_mirror_duplicates_detected() -> None:
    rules = [
        {
            "id": "X-1",
            "condition": "Sun and Moon in conjunction or mutual Graha Drishti.",
            "en": "a",
            "hi": "b",
        },
        {
            "id": "X-2",
            "condition": "Moon and Sun in conjunction or mutual Graha Drishti.",
            "en": "c",
            "hi": "d",
        },
    ]
    assert duplicate_groups(rules)["near_mirror"] == [["X-1", "X-2"]]


def test_audit_report_matches_current_files() -> None:
    report = json.loads(Path("docs/review/KB_AUDIT_2026-12-20.json").read_text(encoding="utf-8"))
    current = {f: len(r) for f, r, _ in ALL_FILES}
    for fname, summ in report["summary"].items():
        assert summ["rules_after"] == current[fname]


# ---- Tier-A gate ----


@pytest.mark.parametrize(
    "ref,ok",
    [
        ("Ch. 24, v. 12", True),
        ("Ch. 13, v. 3-5 (Chandra Yogas)", True),
        ("24.12", True),
        ("Jaimini Sutras 1.1.11 (Atmakaraka)", True),
        ("Adhyaya 7, shloka 4", True),
        ("Ch. 24, Bhavesh Phala (H1 lord in H1)", False),
        ("BPHS Ch. 6 & Ch. 18 (Navamsha)", False),
        ("Laghu Parashari Ch. 4 (Dasha Phala)", False),
        ("v. 12", False),
        ("", False),
    ],
)
def test_has_verse_locator(ref: str, ok: bool) -> None:
    assert has_verse_locator(ref) is ok


def test_tier_a_gate_demotes_chapter_only_rules_at_load() -> None:
    rules, _ = load_bhavesh_corpus()
    raw = json.loads(Path("src/parashar/knowledge/rules_bhavesh.json").read_text(encoding="utf-8"))
    declared_a = {r["id"] for r in raw if r["tier"] == "A"}
    assert declared_a, "fixture expects declared Tier-A rules in the JSON"
    by_id = {r.id: r for r in rules}
    for rid in declared_a:
        r = by_id[rid]
        assert r.tier == "B" and r.tier_declared == "A"
        assert r.tier_demotion_reason.startswith(TIER_DEMOTION_NO_VERSE)


def test_tier_a_kept_when_verse_locator_present() -> None:
    rules, _ = load_jaimini_corpus()
    kept = [r for r in rules if r.tier == "A"]
    assert kept and all(has_verse_locator(r.provenance["reference"]) for r in kept)
    assert all(not r.tier_demotion_reason for r in kept)


def test_no_loaded_tier_a_rule_lacks_verse_locator() -> None:
    rep = tier_gate_report()
    for fname, info in rep["files"].items():
        assert info["declared_a"] == info["kept_a"] + info["demoted"], fname
    assert rep["total_demoted"] > 0
    for fname in RULE_FILES:
        rules, _ = load_corpus(KB_RULE_DIR / fname)
        for r in rules:
            if r.tier == "A":
                assert has_verse_locator(r.provenance["reference"]), (fname, r.id)
