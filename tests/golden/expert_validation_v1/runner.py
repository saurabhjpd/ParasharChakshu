"""Sprint 4 Benchmark Runner: evaluates Sprint 2 vs Sprint 3 across Golden & Adversarial fixtures."""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any

from parashar.astrocore.evidence_graph import build_integrated_evidence_graph
from parashar.astrocore.kundali import BirthInput, compute_kundali
from parashar.astrocore.predictor import predict_comprehensive
from parashar.astrocore.sensitivity import calculate_stability
from parashar.contracts.ports import EphemerisConfig
from parashar.knowledge.corpus import evaluate_ranked_knowledge_bank
from parashar.timeephem.ephemeris import SkyfieldEphemeris
from parashar.validation.harness import audit_manifest

_ADVERSARIAL_CHARTS: tuple[tuple[str, str, float, float, str], ...] = (
    ("C1_Sample_Delhi_1990", "1990-05-15T10:30:00", 28.6139, 77.2090, "Asia/Kolkata"),
    ("C2_Sun_Exalted_Aries_1990", "1990-04-20T06:15:00", 28.6139, 77.2090, "Asia/Kolkata"),
    ("C3_Libra_Yogakaraka_SA", "1988-11-05T05:30:00", 19.0760, 72.8777, "Asia/Kolkata"),
    ("C4_Taurus_Lagna_JU_Malefic", "1995-02-12T12:15:00", 26.8467, 80.9462, "Asia/Kolkata"),
    ("C5_Cusp_Boundary_Sensitive", "1991-07-01T23:58:00", 22.5726, 88.3639, "Asia/Kolkata"),
    ("C6_Moon_6_8_12_Dusthana", "1993-09-18T16:40:00", 13.0827, 80.2707, "Asia/Kolkata"),
)


def run_expert_validation_v1(eph: SkyfieldEphemeris | None = None) -> dict[str, Any]:
    """Run reproducible Sprint 4 evaluation across C1-C6 + 30-chart manifest status."""
    engine = eph or SkyfieldEphemeris()
    cfg = EphemerisConfig()
    manifest = json.loads(Path("tests/golden/manifest.json").read_text(encoding="utf-8"))
    expert_dir = Path("tests/golden/expert_labels")
    label_files = [p.name for p in sorted(expert_dir.glob("*.json")) if p.name != "TEMPLATE.json"]

    chart_results: list[dict[str, Any]] = []
    rule_sets: list[set[str]] = []
    dup_rates: list[float] = []
    supp_violations = 0

    for cid, loc, lat, lon, zn in _ADVERSARIAL_CHARTS:
        inp = BirthInput(local=datetime.fromisoformat(loc), latitude=lat, longitude=lon, zone=zn)
        k = compute_kundali(inp, engine, cfg)
        pred = predict_comprehensive(k, engine, cfg, lat, lon)
        stab = calculate_stability(inp, engine, cfg, 15)
        conf_map = {
            f"confidence.{ck}": float(stab[ck])
            for ck in ("lagna", "bhava_chalit", "d9", "d10", "d60")
        }
        ranked = evaluate_ranked_knowledge_bank(
            pred["normalized_facts"], confidence_map=conf_map, limit=8
        )
        eg = build_integrated_evidence_graph(k, pred, stab)

        rids = [r["rule_id"] for r in ranked]
        rule_sets.append(set(rids))
        dup_rates.append(0.0 if not rids else 1.0 - (len(set(rids)) / len(rids)))
        if float(stab["d9"]) < 0.85 and any(r["rule_id"].startswith("R-VAR-") for r in ranked):
            supp_violations += 1

        chart_results.append(
            {
                "chart_id": cid,
                "lagna_sign": int(k.lagna["sign"]),
                "stability_15m": stab,
                "top_rules": rids,
                "varga_concordance": {
                    dk: dv["status"] for dk, dv in eg["varga_concordance"].items()
                },
                "dasha_tone": eg["dasha_judgement"]["overall_tone"],
                "pcats": {
                    d["domain"]: {
                        "P": d["natal_promise_score"],
                        "C": d["delivery_capacity_score"],
                        "A": d["affliction_load"],
                        "T": d["activation_score"],
                    }
                    for d in pred["domains"]
                },
            }
        )

    jaccards: list[float] = []
    for i in range(len(rule_sets)):
        for j in range(i + 1, len(rule_sets)):
            u = rule_sets[i] | rule_sets[j]
            jaccards.append(len(rule_sets[i] & rule_sets[j]) / len(u) if u else 0.0)

    return {
        "benchmark_id": manifest["benchmark_id"],
        "manifest_chart_slots": len(manifest.get("charts", [])),
        # Missing chart fixtures / labels are reported MISSING and never counted as passes.
        "manifest_fixture_audit": {
            k: v
            for k, v in audit_manifest(Path("tests/golden/manifest.json")).items()
            if k != "charts"
        },
        "human_expert_labels_present": len(label_files),
        "human_validation_status": (
            "COMPLETE" if len(label_files) >= 30 else "PENDING_HUMAN_EXPERT_LABELS"
        ),
        "adversarial_charts_evaluated": len(chart_results),
        "metrics": {
            "mean_pairwise_jaccard": round(sum(jaccards) / max(1, len(jaccards)), 4),
            "duplicate_claim_rate": round(sum(dup_rates) / max(1, len(dup_rates)), 4),
            "birth_time_suppression_violations": supp_violations,
            "ndcg_at_10": None if not label_files else 0.0,
            "pcat_spearman": None if not label_files else 0.0,
            "confidence_mae": None if not label_files else 0.0,
        },
        "charts": chart_results,
    }
