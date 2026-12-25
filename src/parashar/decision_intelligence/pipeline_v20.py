"""V20 Unified End-to-End Predictive Intelligence Pipeline.

Connects all 20 phases into a single deterministic, auditable, non-scoring-inflating call:
  matrix -> 15 domains (Baladi + Varga + V13 balance + cross-domain)
         -> 20 events (Active Dasha vs Natal classical + Varga + domain summary)
         -> V14+V16 unified synthesis (Natal + Varga + MD-AD-PD + Gochara/Ashtakavarga)
         -> V17 conflict-preserving reconciliation
         -> V18/V19 honest governance & calibration metadata
         -> V20 bilingual EN/HI prediction cards (zero raw Hindi enums)
"""

from __future__ import annotations

from typing import Any

from parashar.astrocore.kundali import Kundali
from parashar.decision_intelligence.bilingual_synthesis import compose_bilingual_prediction
from parashar.decision_intelligence.conflict_reconciler import reconcile_classical_claims
from parashar.decision_intelligence.domain_judgement import evaluate_15_domains
from parashar.decision_intelligence.event_models import evaluate_20_events
from parashar.decision_intelligence.unified_synthesis import synthesize_event_prediction
from parashar.decision_intelligence.validation_calibration import (
    evaluate_prediction_calibration,
    is_sme_scoring_eligible,
)
from parashar.knowledge.classical_engine.adapter import evaluate_classical_overlay


def extract_transit_from_pred(pred: dict[str, Any]) -> dict[str, Any] | None:
    """Extract real calculated Jupiter/Saturn transit houses and BAV/SAV from pred (zero fabrication)."""
    tg = (pred.get("transit_gate") or {}).get("planets") or {}
    ju = tg.get("JU")
    sa = tg.get("SA")
    if not isinstance(ju, dict) and not isinstance(sa, dict):
        return None
    out: dict[str, Any] = {}
    sav_by_house = {
        int(h): int(points)
        for h, points in ((pred.get("transit_gate") or {}).get("sav_by_house") or {}).items()
        if points is not None
    }
    if isinstance(ju, dict) and ju.get("house_from_lagna") is not None:
        jh = int(ju["house_from_lagna"])
        out["jupiter_house"] = jh
        if ju.get("bav_bindus") is not None:
            out["bav_jupiter"] = {jh: int(ju["bav_bindus"])}
        if ju.get("sav_bindus") is not None:
            sav_by_house[jh] = int(ju["sav_bindus"])
    if isinstance(sa, dict) and sa.get("house_from_lagna") is not None:
        sh = int(sa["house_from_lagna"])
        out["saturn_house"] = sh
        if sa.get("bav_bindus") is not None:
            out["bav_saturn"] = {sh: int(sa["bav_bindus"])}
        if sa.get("sav_bindus") is not None:
            sav_by_house[sh] = int(sa["sav_bindus"])
    if sav_by_house:
        out["sav_by_house"] = sav_by_house
    return out or None


def run_unified_predictive_pipeline(
    k: Kundali,
    pred: dict[str, Any],
    *,
    matrix: dict[str, Any] | None = None,
    transit: dict[str, Any] | None = None,
    holdout_records: list[dict[str, Any]] | None = None,
    baseline_rate: float | None = None,
    enable_classical_v35: bool = False,
    classical_rules_override: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Run the complete V8–V20 predictive intelligence stack without mutating numerical scores."""
    if matrix is None:
        from parashar.decision_intelligence.matrix import build_predictive_matrix

        matrix = build_predictive_matrix(k, pred)
    doms = evaluate_15_domains(k, pred, matrix=matrix)
    evs_out = evaluate_20_events(doms, matrix=matrix)
    events = evs_out["events"]
    resolved_transit = transit if transit is not None else extract_transit_from_pred(pred)

    synthesized: dict[str, dict[str, Any]] = {}
    bilingual_cards: dict[str, dict[str, Any]] = {}
    reconciliations: dict[str, dict[str, Any]] = {}

    for ek, ev in events.items():
        syn = synthesize_event_prediction(ev, doms, transit=resolved_transit)
        claims = [
            {
                "source_id": "BPHS",
                "rule_id": c.get("clause_id"),
                "direction": c.get("direction"),
                "evidence_layer": c.get("evidence_layer"),
            }
            for c in (ev.get("clause_event_evidence") or ())
        ]
        # Period-only JDF evidence is separate from BPHS clause evidence.
        claims.extend(
            {"source_id": "JDF_USER_TRANSCRIPTION", "rule_id": row["rule_id"],
             "direction": row["direction"], "evidence_layer": "ACTIVE_DASHA"}
            for row in ev.get("period_evidence", ())
            if str(row.get("rule_id", "")).startswith("JDF-") and not row.get("clause_id")
        )
        rec = reconcile_classical_claims(claims)
        card = compose_bilingual_prediction(syn)
        synthesized[ek] = syn
        reconciliations[ek] = rec
        bilingual_cards[ek] = card

    calibration = evaluate_prediction_calibration(
        holdout_records or [],
        baseline_rate=baseline_rate,
    )
    sme_ok, sme_reason = is_sme_scoring_eligible(
        {"expert_review_status": "NOT_REVIEWED"}
    )

    ap = doms["active_period"]
    classical_v35 = evaluate_classical_overlay(
        lagna_sign=int(k.lagna["sign"]),
        planets=k.planets,
        period={"md": ap.get("md"), "ad": ap.get("ad"), "pd": ap.get("pd")},
        rules_override=classical_rules_override,
        feature_enabled=enable_classical_v35,
    )

    return {
        "pipeline_version": "V20",
        "active_period": doms["active_period"],
        "domain_count": doms["domain_count"],
        "event_count": len(events),
        "rule_contribution_summary": doms["rule_contribution_summary"],
        "planetary_capacity": doms["planetary_capacity"],
        "varga_concordance": doms["varga_concordance"],
        "domains": doms["domains"],
        "events": events,
        "synthesized_events": synthesized,
        "conflict_reconciliations": reconciliations,
        "bilingual_cards": bilingual_cards,
        "classical_overlay_v35": classical_v35,
        "governance": {
            "sme_scoring_eligible": sme_ok,
            "sme_reason": sme_reason,
            "affects_score": False,
            "calibration": calibration,
        },
    }
