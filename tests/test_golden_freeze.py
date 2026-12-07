"""Regression tests for T01/T04/T05/T11: corpus freeze hashes, expert template, and 405-vs-462 report."""

from __future__ import annotations

import json
from pathlib import Path

from tests.golden.scripts.run_benchmark import compute_corpus_freeze


def test_corpus_freeze_462_rules_and_hashes() -> None:
    freeze = compute_corpus_freeze()
    assert freeze["total_rules"] == 462
    assert len(freeze["corpora"]) == 9
    assert len(freeze["sources_sha256"]) == 64


def test_expert_label_template_schema() -> None:
    tpl = json.loads(Path("tests/golden/expert_labels/TEMPLATE.json").read_text(encoding="utf-8"))
    assert tpl["blinded"] is True
    assert set(tpl["domain_scores"]) == {"career", "wealth", "relationships", "education", "health"}
    for dom in tpl["domain_scores"].values():
        assert set(dom) == {"promise", "capacity", "affliction", "timing"}


def test_405_vs_462_comparison_reports_exist_and_pass_gates() -> None:
    b405 = json.loads(Path("tests/golden/reports/baseline_405.json").read_text(encoding="utf-8"))
    r462 = json.loads(Path("tests/golden/reports/release_462.json").read_text(encoding="utf-8"))
    assert b405["mean_jaccard"] < 0.50
    assert r462["mean_jaccard"] < 0.50
    assert r462["mean_distinct_evidence_families"] > b405["mean_distinct_evidence_families"]
    assert r462["mean_top8_retention_5min"] >= 0.90
    assert set(r462["buckets_covered"]) == {
        "MAIN_INDICATION",
        "QUALIFICATION",
        "TIMING_INFLUENCE",
    }
