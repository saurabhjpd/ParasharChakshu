"""Cross-branch checks using the production loader, matrix and evidence routes."""

from itertools import product
from types import SimpleNamespace

import pytest

from parashar.decision_intelligence.domain_judgement import FIFTEEN_DOMAINS, evaluate_15_domains
from parashar.decision_intelligence.event_models import TWENTY_EVENTS, evaluate_20_events
from parashar.decision_intelligence.matrix import build_predictive_matrix
from parashar.knowledge.dasha_clause_evaluator import (
    load_applicable_clauses,
    load_classical_clauses,
)
from scripts.sun_ablation_v82 import audit
from scripts.sun_source_v82 import GROUPS

GRAHAS = ["SU", "MO", "MA", "RA", "JU", "SA", "ME", "KE", "VE"]


def test_all_nine_branches_have_unique_unscored_outcomes():
    clauses = [c for md in GRAHAS for c in load_classical_clauses(md)]
    assert len(clauses) == len({c["clause_id"] for c in clauses}) == 440
    assert len({c["source_clause_id"] for c in clauses}) == 420
    assert all(len({o["direction"] for o in c["outcomes"]}) == 1 for c in clauses)
    assert len({c["parent_passage"] for c in clauses}) == 90
    outcomes = [o for c in clauses for o in c["outcomes"]]
    assert len(outcomes) == len({o["outcome_id"] for o in outcomes}) == 1475
    for item in clauses + outcomes:
        assert item["expert_review_status"] == "NOT_REVIEWED"
        assert item["scoring_eligibility"] is False
    for c in clauses:
        assert c["outcomes"]
        for o in c["outcomes"]:
            assert o["clause_id"] == c["clause_id"]
            assert o["en"].strip() and o["hi"].strip()
            assert set(o["event_keys"]) <= {event[0] for event in TWENTY_EVENTS}
            assert o["domain"] in {"general", *(d[0] for d in FIFTEEN_DOMAINS)}


def test_729_periods_have_exactly_their_three_source_groups():
    for md, ad, pd in product(GRAHAS, repeat=3):
        clauses = load_applicable_clauses(md, ad, pd)
        assert len(clauses) == len({c["clause_id"] for c in clauses})
        assert {c["parent_passage"] for c in clauses} == {
            f"BPHS-047-{md}",
            f"BPHS-{52 + GRAHAS.index(md):03d}-{md}-{ad}",
            f"BPHS-061-{ad}-{pd}",
        }
        assert all(c["clause_id"].startswith(f"{md}-") for c in clauses if c["scope"] != "AD_PD")


@pytest.mark.parametrize("md,ad", product(GRAHAS, repeat=2))
def test_all_pairs_route_through_chart_matrix(md, ad):
    chart = SimpleNamespace(
        lagna={"sign": 1},
        planets=[
            {"id": p, "sign": i + 1, "house_whole": i + 1, "longitude": 30 * i + 1.0, "shadbala_rupas": 6.0}
            for i, p in enumerate(GRAHAS)
        ],
    )
    pred = {"dasha_convergence": {"vimshottari": [md, ad, "VE"]}}
    mat = build_predictive_matrix(chart, pred, include_bphs_waves=False)
    domains = evaluate_15_domains(chart, pred, matrix=mat)
    events = evaluate_20_events(domains, matrix=mat)["events"]
    assert not any(r["rule_id"].startswith("DRV-") for r in mat["rows"])
    rows = [r for r in mat["rows"] if str(r.get("clause_id", "")).startswith(f"{md}-")]
    assert {r["clause_id"] for r in rows} == {
        c["clause_id"] for c in load_classical_clauses(md) if c["ad"] in (None, ad)
    }
    assert all(
        not r["affects_score"] and r["status"] not in ("INVALID", "UNSUPPORTED") for r in rows
    )
    selected = [r for r in rows if r["status"] == "MATCH"]
    assert {
        (key, item["outcome_id"])
        for key, e in events.items()
        for item in e["clause_event_evidence"]
        if item["clause_id"].startswith(f"{md}-")
    } == {(key, r["rule_id"]) for r in selected for key in r["event_keys"]}
    for r in selected:
        if r["direction"] != "NEUTRAL" and r["domains"] != ["general"]:
            assert r["rule_id"] in {
                x["rule_id"] for x in domains["domains"][r["domains"][0]]["evidence_graph"]
            }


def test_sun_source_groups_and_ablation():
    clauses = load_classical_clauses("SU")
    assert {(c["chapter"], c["verse_start"], c["verse_end"], c["ad"] or "MD") for c in clauses} == {
        g[:4] for g in GROUPS
    }
    assert len(audit()) == len(clauses)


def test_all_json_files_rebuild_and_stay_inside_source_ranges():
    import json
    from pathlib import Path
    from runpy import run_path

    from parashar.knowledge.bphs_dasha_loader import get_mahadasha_passage, get_md_ad_passage

    root = Path(__file__).resolve().parents[1]
    expected = set()
    for generator in (root / "scripts").glob("build_*_classical_v8[1-9].py"):
        module = run_path(str(generator))
        files = module["build_all"]()
        assert len(files) == 10
        for name, data in files.items():
            path = module["OUT_DIR"] / name
            expected.add(path)
            assert json.loads(path.read_text(encoding="utf-8")) == data
            for c in data["clauses"]:
                md, ad = c["period"]["md"], c["period"]["ad"]
                passage = get_md_ad_passage(md, ad) if ad else get_mahadasha_passage(md)
                source = c["source"]
                assert passage["passage_id"] == c["parent_passage"]
                assert passage["chapter"] == source["chapter"]
                assert (
                    passage["verse_start"]
                    <= source["verse_start"]
                    <= source["verse_end"]
                    <= passage["verse_end"]
                )
    assert len(expected) == 90
    classical_root = root / "src/parashar/knowledge/classical"
    dasha_dirs = {"sun", "moon", "mars", "rahu", "jupiter", "saturn", "mercury", "ketu", "venus"}
    v9_v11_dirs = {
        "bhavas",
        "house_lords",
        "yogas",
        "cancellations",
        "aspects",
        "strength",
        "relationships",
    }
    actual_dirs = {p.name for p in classical_root.iterdir() if p.is_dir()}
    assert actual_dirs == dasha_dirs | v9_v11_dirs | {"vargas", "v45_converted"}
    actual_dasha = {p for d in dasha_dirs for p in (classical_root / d).glob("*.json")}
    assert expected == actual_dasha


def test_split_source_can_be_removed_without_losing_other_evidence():
    from parashar.knowledge.dasha_clause_evaluator import evaluate_period_clauses

    source = "ME-MD-C05"

    def active(*disabled):
        result = evaluate_period_clauses(
            "ME", "SU", None, [], lagna_sign=1, disabled_clause_ids=set(disabled)
        )
        return {r["clause_id"] for r in result["clauses"] if r["status"] == "MATCH"}

    both = active()
    assert both - active(source) == {source + "-SUPPORT", source + "-CAUTION"}
    assert both - active(source + "-CAUTION") == {source + "-CAUTION"}


def test_period_evaluation_across_8748_lagna_paths():
    from parashar.knowledge.dasha_clause_evaluator import evaluate_period_clauses

    seen = set()
    for asc in range(1, 13):
        # Rotate one synthetic chart through all signs. Missing timing stays unknown.
        facts = [
            {
                "id": p,
                "sign": (i * 5 + asc - 1) % 12 + 1,
                "longitude": ((i * 5 + asc - 1) % 12) * 30 + 5,
                "shadbala_rupas": 5 + i / 4,
            }
            for i, p in enumerate(GRAHAS)
        ]
        for md, ad, pd in product(GRAHAS, repeat=3):
            result = evaluate_period_clauses(md, ad, pd, facts, lagna_sign=asc)
            for clause in result["clauses"]:
                assert clause["status"] in {"MATCH", "NO_MATCH", "UNKNOWN"}
                if clause["status"] != "MATCH":
                    assert not clause["activated_outcomes"]
                if clause["scope"] != "AD_PD":
                    seen.add(clause["clause_id"])
    assert len(seen) == 440
