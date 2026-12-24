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


def run_unified_predictive_pipeline(
    k: Kundali,
    pred: dict[str, Any],
    *,
    matrix: dict[str, Any] | None = None,
    transit: dict[str, Any] | None = None,
    holdout_records: list[dict[str, Any]] | None = None,
    baseline_rate: float | None = None,
) -> dict[str, Any]:
    """Run the complete V8–V20 predictive intelligence stack without mutating numerical scores."""
    doms = evaluate_15_domains(k, pred, matrix=matrix)
    evs_out = evaluate_20_events(doms, matrix=matrix)
    events = evs_out["events"]

    synthesized: dict[str, dict[str, Any]] = {}
    bilingual_cards: dict[str, dict[str, Any]] = {}
    reconciliations: dict[str, dict[str, Any]] = {}

    for ek, ev in events.items():
        syn = synthesize_event_prediction(ev, doms, transit=transit)
        claims = [
            {
                "source_id": "BPHS",
                "rule_id": c.get("clause_id"),
                "direction": c.get("direction"),
                "evidence_layer": c.get("evidence_layer"),
            }
            for c in (ev.get("clause_event_evidence") or ())
        ]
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
        "governance": {
            "sme_scoring_eligible": sme_ok,
            "sme_reason": sme_reason,
            "affects_score": False,
            "calibration": calibration,
        },
    }
