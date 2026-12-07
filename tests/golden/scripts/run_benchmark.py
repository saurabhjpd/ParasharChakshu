"""Run 405-vs-462 Golden Benchmark pilot, freeze corpus SHA-256 hashes, and emit reports."""

from __future__ import annotations

import hashlib
import json
from datetime import datetime
from pathlib import Path
from typing import Any

from parashar.astrocore.kundali import BirthInput, compute_kundali
from parashar.astrocore.predictor import predict_comprehensive
from parashar.astrocore.sensitivity import calculate_stability
from parashar.contracts.ports import EphemerisConfig
from parashar.knowledge.corpus import (
    DEFAULT_REGISTRY,
    _evaluate_rule_list,
    load_bhavesh_corpus,
    load_corpus,
    load_graha_bhava_corpus,
    load_jaimini_corpus,
    load_patrika_corpus,
    load_synthesis_corpus,
    load_timing_corpus,
    load_varga_corpus,
    load_yogas_corpus,
)
from parashar.knowledge.ranker import rank_statements
from parashar.timeephem.ephemeris import SkyfieldEphemeris
from tests.golden.metrics import pairwise_claim_overlap, top_k_retention


def compute_corpus_freeze() -> dict[str, Any]:
    """Compute immutable SHA-256 hashes and rule counts for all 9 corpora + sources.json."""
    loaders = {
        "rules_bphs.json": load_corpus,
        "rules_patrika.json": load_patrika_corpus,
        "rules_synthesis.json": load_synthesis_corpus,
        "rules_bhavesh.json": load_bhavesh_corpus,
        "rules_graha_bhava.json": load_graha_bhava_corpus,
        "rules_yogas.json": load_yogas_corpus,
        "rules_timing.json": load_timing_corpus,
        "rules_jaimini.json": load_jaimini_corpus,
        "rules_varga.json": load_varga_corpus,
    }
    corpora: dict[str, dict[str, Any]] = {}
    total_rules = 0
    for fname, fn in loaders.items():
        rules, sha = fn(registry=DEFAULT_REGISTRY)
        corpora[fname] = {"count": len(rules), "sha256": sha}
        total_rules += len(rules)

    sources_bytes = (Path("src/parashar/knowledge/sources.json")).read_bytes()
    return {
        "total_rules": total_rules,
        "sources_sha256": hashlib.sha256(sources_bytes).hexdigest(),
        "corpora": corpora,
    }


def _run_pilot_for_mode(
    eph: SkyfieldEphemeris,
    include_v2_extensions: bool,
) -> dict[str, Any]:
    cfg = EphemerisConfig()
    samples = [
        ("P01", datetime(1990, 1, 1, 12, 0), 28.6139, 77.2090, "M"),
        ("P02", datetime(1992, 5, 14, 6, 30), 19.0760, 72.8777, "F"),
        ("P03", datetime(1988, 11, 22, 21, 15), 12.9716, 77.5946, "M"),
        ("P04", datetime(1995, 8, 9, 15, 45), 22.5726, 88.3639, "F"),
        ("P05", datetime(1985, 3, 27, 4, 10), 26.9124, 75.7873, "M"),
    ]
    base_rules = []
    for fn in (
        load_bhavesh_corpus,
        load_graha_bhava_corpus,
        load_yogas_corpus,
        load_synthesis_corpus,
    ):
        loaded, _ = fn(DEFAULT_REGISTRY)
        base_rules.extend(loaded)
    if include_v2_extensions:
        for fn in (load_timing_corpus, load_jaimini_corpus, load_varga_corpus):
            loaded, _ = fn(DEFAULT_REGISTRY)
            base_rules.extend(loaded)

    claims_by_chart: dict[str, set[str]] = {}
    fam_counts: list[int] = []
    retentions: list[float] = []
    buckets_seen: set[str] = set()

    for cid, local, lat, lon, gender in samples:
        inp = BirthInput(local=local, latitude=lat, longitude=lon, zone="Asia/Kolkata")
        k = compute_kundali(inp, eph, cfg, include_panchang=False)
        pred = predict_comprehensive(k, eph, cfg, lat, lon, gender=gender)
        stab = calculate_stability(inp, eph, cfg, interval_minutes=5)
        conf_map = {
            f"confidence.{ck}": float(stab[ck])
            for ck in ("lagna", "bhava_chalit", "d9", "d10", "d60")
        }
        raw = _evaluate_rule_list(base_rules, pred["normalized_facts"], DEFAULT_REGISTRY)
        ranked = rank_statements(raw, confidence_map=conf_map, limit=8)
        claims_by_chart[cid] = {str(r["rule_id"]) for r in ranked}
        fams = {
            f
            for r in ranked
            for f in (r.get("evidence_trace", {}).get("independent_evidence_families") or [])
        }
        fam_counts.append(len(fams))
        buckets_seen.update(str(r.get("presentation_category", "")) for r in ranked)

        # 5-minute perturbation retention check
        inp_p = BirthInput(
            local=local.replace(minute=(local.minute + 5) % 60),
            latitude=lat,
            longitude=lon,
            zone="Asia/Kolkata",
        )
        kp = compute_kundali(inp_p, eph, cfg, include_panchang=False)
        pred_p = predict_comprehensive(kp, eph, cfg, lat, lon, gender=gender)
        raw_p = _evaluate_rule_list(base_rules, pred_p["normalized_facts"], DEFAULT_REGISTRY)
        ranked_p = rank_statements(raw_p, confidence_map=conf_map, limit=8)
        retentions.append(
            top_k_retention(claims_by_chart[cid], {str(r["rule_id"]) for r in ranked_p})
        )

    overlaps = pairwise_claim_overlap(claims_by_chart)
    mean_j = round(sum(overlaps.values()) / len(overlaps), 4) if overlaps else 0.0
    return {
        "mode": "v2.1_462" if include_v2_extensions else "baseline_405",
        "charts": len(samples),
        "mean_jaccard": mean_j,
        "mean_distinct_evidence_families": round(sum(fam_counts) / len(fam_counts), 2),
        "mean_top8_retention_5min": round(sum(retentions) / len(retentions), 4),
        "buckets_covered": sorted(buckets_seen),
        "pairwise": overlaps,
    }


def run_synthetic_pilot(eph: SkyfieldEphemeris | None = None) -> dict[str, Any]:
    """Run synthetic pilot (v2.1 462-rule mode)."""
    return _run_pilot_for_mode(eph or SkyfieldEphemeris(), include_v2_extensions=True)


def generate_freeze_and_comparison(eph: SkyfieldEphemeris | None = None) -> dict[str, Any]:
    """Generate baseline_405.json, release_462.json, and comparison_405_vs_462.md."""
    engine = eph or SkyfieldEphemeris()
    freeze = compute_corpus_freeze()
    b405 = _run_pilot_for_mode(engine, include_v2_extensions=False)
    r462 = _run_pilot_for_mode(engine, include_v2_extensions=True)
    r462["corpus_freeze"] = freeze

    out_dir = Path("tests/golden/reports")
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "baseline_405.json").write_text(json.dumps(b405, indent=2) + "\n", encoding="utf-8")
    (out_dir / "release_462.json").write_text(json.dumps(r462, indent=2) + "\n", encoding="utf-8")

    md = (
        "# ParasharChakshu Benchmark: 405 Baseline vs 462 Release (v2.1)\n\n"
        f"- **Frozen Rule Count:** {freeze['total_rules']}\n"
        f"- **Sources SHA-256:** `{freeze['sources_sha256'][:16]}...`\n\n"
        "| Metric | 405 Baseline | 462 Release |\n"
        "|---|---|---|\n"
        f"| Mean Pairwise Jaccard (< 0.50) | {b405['mean_jaccard']} | {r462['mean_jaccard']} |\n"
        f"| Avg Distinct Evidence Families / Chart | {b405['mean_distinct_evidence_families']} | {r462['mean_distinct_evidence_families']} |\n"
        f"| Top-8 Retention (±5 min) | {b405['mean_top8_retention_5min']} | {r462['mean_top8_retention_5min']} |\n"
        f"| Presentation Buckets Covered | {', '.join(b405['buckets_covered'])} | {', '.join(r462['buckets_covered'])} |\n"
    )
    (out_dir / "comparison_405_vs_462.md").write_text(md, encoding="utf-8")
    return {"baseline_405": b405, "release_462": r462}


if __name__ == "__main__":
    summary = generate_freeze_and_comparison()
    print(json.dumps(summary, indent=2))
