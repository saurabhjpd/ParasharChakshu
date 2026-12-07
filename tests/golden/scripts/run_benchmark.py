"""Run automated synthetic/fixture Golden Benchmark checks and emit metrics.json."""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any

from parashar.astrocore.kundali import BirthInput, compute_kundali
from parashar.astrocore.predictor import predict_comprehensive
from parashar.astrocore.sensitivity import calculate_stability
from parashar.contracts.ports import EphemerisConfig
from parashar.knowledge.corpus import evaluate_ranked_knowledge_bank
from parashar.timeephem.ephemeris import SkyfieldEphemeris
from tests.golden.metrics import pairwise_claim_overlap


def run_synthetic_pilot(eph: SkyfieldEphemeris | None = None) -> dict[str, Any]:
    """Run a deterministic diversity & stability pilot across representative birth timestamps."""
    engine = eph or SkyfieldEphemeris()
    cfg = EphemerisConfig()
    samples = [
        ("P01", datetime(1990, 1, 1, 12, 0), 28.6139, 77.2090, "M"),
        ("P02", datetime(1992, 5, 14, 6, 30), 19.0760, 72.8777, "F"),
        ("P03", datetime(1988, 11, 22, 21, 15), 12.9716, 77.5946, "M"),
        ("P04", datetime(1995, 8, 9, 15, 45), 22.5726, 88.3639, "F"),
        ("P05", datetime(1985, 3, 27, 4, 10), 26.9124, 75.7873, "M"),
    ]
    claims_by_chart: dict[str, set[str]] = {}
    for cid, local, lat, lon, gender in samples:
        inp = BirthInput(local=local, latitude=lat, longitude=lon, zone="Asia/Kolkata")
        k = compute_kundali(inp, engine, cfg, include_panchang=False)
        pred = predict_comprehensive(k, engine, cfg, lat, lon, gender=gender)
        stab = calculate_stability(inp, engine, cfg, interval_minutes=5)
        conf_map = {
            f"confidence.{ck}": float(stab[ck])
            for ck in ("lagna", "bhava_chalit", "d9", "d10", "d60")
        }
        ranked = evaluate_ranked_knowledge_bank(
            pred["normalized_facts"], confidence_map=conf_map, limit=8
        )
        claims_by_chart[cid] = {str(r["rule_id"]) for r in ranked}

    overlaps = pairwise_claim_overlap(claims_by_chart)
    mean_j = round(sum(overlaps.values()) / len(overlaps), 4) if overlaps else 0.0
    return {"mean_jaccard": mean_j, "pairwise": overlaps, "charts": len(samples)}


if __name__ == "__main__":
    res = run_synthetic_pilot()
    out_dir = Path("tests/golden/reports")
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "pilot_metrics.json").write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(res, indent=2))
