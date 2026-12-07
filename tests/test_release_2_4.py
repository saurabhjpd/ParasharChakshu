"""Tests for Release 2.4: Balanced UI/PDF buckets and Golden Benchmark harness."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from parashar.api.app import create_app
from parashar.knowledge.ranker import rank_statements
from parashar.timeephem.ephemeris import SkyfieldEphemeris
from tests.golden.metrics import (
    confidence_mae,
    jaccard,
    ndcg_at_k,
    spearman_by_vector,
    top_k_retention,
)
from tests.golden.scripts.run_benchmark import run_synthetic_pilot

BODY = {
    "local": "1990-01-01T12:00:00",
    "latitude": 28.6139,
    "longitude": 77.2090,
    "zone": "Asia/Kolkata",
    "gender": "M",
}


@pytest.fixture(scope="module")
def eph() -> SkyfieldEphemeris:
    return SkyfieldEphemeris()


def test_balanced_presentation_buckets() -> None:
    items = [
        {
            "rule_id": f"R-MAIN-000{i}",
            "domain": "career" if i % 2 else "wealth",
            "tier": "A",
            "text": {"en": f"Main {i}", "hi": f"मुख्य {i}"},
            "evidence_trace": {
                "matched_facts": ["house.10.sav"],
                "independent_evidence_families": [f"M{i}"],
                "conflict_group": f"m_{i}",
                "conflict_resolution": "RESOLVE",
            },
        }
        for i in range(1, 6)
    ] + [
        {
            "rule_id": "R-SYN-0001",
            "domain": "education",
            "tier": "B",
            "text": {"en": "Consideration", "hi": "ध्यान"},
            "evidence_trace": {
                "matched_facts": ["graha.me.combust.severity"],
                "independent_evidence_families": ["ME_COMB"],
                "conflict_group": "intellect.capacity_vs_expression",
                "conflict_resolution": "COEXIST",
            },
        },
        {
            "rule_id": "R-TIM-0001",
            "domain": "timing",
            "tier": "A",
            "text": {"en": "Timing", "hi": "समय"},
            "evidence_trace": {
                "matched_facts": ["period.md.planet"],
                "independent_evidence_families": ["LP_TIM"],
                "conflict_group": "timing.lp.trikona_pair",
                "conflict_resolution": "COEXIST",
            },
        },
    ]
    ranked = rank_statements(items, limit=8)
    cats = {r["presentation_category"] for r in ranked}
    assert {"MAIN_INDICATION", "QUALIFICATION", "TIMING_INFLUENCE"} <= cats
    assert ranked[0]["bucket_title"]["hi"] in ("मुख्य संकेत", "ध्यान देने योग्य बातें", "वर्तमान समय का प्रभाव")


def test_golden_manifest_and_metrics_math() -> None:
    manifest = json.loads(Path("tests/golden/manifest.json").read_text(encoding="utf-8"))
    assert len(manifest["charts"]) == 30
    cats = [c["category"] for c in manifest["charts"]]
    assert cats.count("BASELINE") == 18
    assert cats.count("INTERACTION_STRESS") == 6
    assert cats.count("BIRTH_TIME_SENSITIVITY") == 6

    assert jaccard({"a", "b"}, {"b", "c"}) == pytest.approx(1 / 3, abs=1e-4)
    assert ndcg_at_k(["c1", "c2", "c3"], {"c1": 3, "c2": 2, "c3": 1}, k=3) == 1.0
    assert spearman_by_vector([0.1, 0.2, 0.3, 0.4, 0.5], [1, 2, 3, 4, 5]) == 1.0
    assert confidence_mae([0.95, 0.90], [0.93, 0.92]) == 0.02
    assert top_k_retention({"a", "b", "c"}, {"a", "b", "d"}) == 0.5


def test_synthetic_pilot_jaccard_below_half(eph: SkyfieldEphemeris) -> None:
    pilot = run_synthetic_pilot(eph)
    assert pilot["charts"] == 5
    assert pilot["mean_jaccard"] < 0.50


def test_pdf_renders_with_ranked_buckets(eph: SkyfieldEphemeris) -> None:
    c = TestClient(create_app(eph))
    r = c.post("/v1/kundali/report.pdf?lang=hi", json=BODY)
    assert r.status_code == 200
    assert r.headers["content-type"] == "application/pdf"
    assert r.content[:4] == b"%PDF"
