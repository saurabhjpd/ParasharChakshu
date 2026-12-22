"""Sprint 3.6: Integrated Evidence Graph (Chart -> Graha -> Bhava -> Varga -> Domain -> Dasha -> Synthesis)."""

from __future__ import annotations

from typing import Any

from parashar.astrocore.bhava_judgement import judge_all_bhavas
from parashar.astrocore.dasha_judgement import judge_dasha_period
from parashar.astrocore.domain_judgement import (
    judge_career,
    judge_education,
    judge_family,
    judge_marriage,
    judge_wealth,
)
from parashar.astrocore.graha_judgement import judge_all_grahas
from parashar.astrocore.kundali import Kundali
from parashar.astrocore.strength import functional_nature, shadbala_summary
from parashar.astrocore.varga_concordance import evaluate_varga_concordance


def build_integrated_evidence_graph(
    k: Kundali,
    pred: dict[str, Any],
    stability: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Assemble a non-duplicated connected judgement graph for the entire Kundali."""
    asc_sign = int(k.lagna["sign"])
    asc_lon = float(k.lagna["longitude"])
    nf = pred["normalized_facts"]
    # Reuse the full (birth-moment) Shadbala computed by the predictor when present.
    sb = pred.get("shadbala") or shadbala_summary(k.planets, asc_sign)
    fn = functional_nature(asc_sign)

    grahas = judge_all_grahas(k.planets, asc_lon, nf, sb, fn, stability)
    bhavas = judge_all_bhavas(asc_sign, nf, grahas, stability)
    varga_conc = evaluate_varga_concordance(nf, stability)
    vim_lords = pred.get("dasha_convergence", {}).get("vimshottari", [k.dasha.birth_lord])
    dasha_j = judge_dasha_period(vim_lords, grahas, varga_conc, pred.get("period_interaction"))

    domains = {
        "career": judge_career(bhavas, grahas, varga_conc, dasha_j, nf),
        "wealth": judge_wealth(bhavas, grahas, dasha_j, nf),
        "relationships": judge_marriage(bhavas, grahas, varga_conc, dasha_j, nf),
        "education": judge_education(bhavas, grahas, varga_conc, dasha_j),
        "family": judge_family(bhavas, grahas, dasha_j),
    }

    return {
        "grahas": grahas,
        "bhavas": bhavas,
        "varga_concordance": varga_conc,
        "dasha_judgement": dasha_j,
        "domains": domains,
    }


def build_prediction_audit(
    k: Kundali, pred: dict[str, Any], stability: dict[str, Any]
) -> dict[str, Any]:
    """Reconcile the published scores with the independent judgement graph."""
    graph = build_integrated_evidence_graph(k, pred, stability)
    traces: dict[str, Any] = {}
    for row in pred["domains"]:
        domain = row["domain"]
        dasha = row["dasha_activation"]
        transit = row["transit_support"]
        families: dict[str, float] = {}
        for item in row["afflictions"]:
            family = item["family"]
            families[family] = max(families.get(family, 0.0), item["severity"])
        raw_score = round(row["effective_index"])
        traces[domain] = {
            "natal_contributions": {
                "promise": 45 * row["natal_promise_score"],
                "capacity": 35 * row["delivery_capacity_score"],
                "remaining_after_affliction": 20 * (1 - row["affliction_load"]),
            },
            "maximum_severity_by_family": families,
            "activation_contributions": {
                "dasha": 0.60 * dasha["weighted_activation"],
                "transit": 0.40 * transit["gd"] * transit["vedha_factor"],
            },
            "natal_multiplier": 0.75 + 0.25 * row["activation_score"],
            "unclamped_integer": raw_score,
            "clamp_delta": row["score"] - raw_score,
            "timing_polarity": row["timing_polarity"],
            "net_polarity": dasha["net_polarity"],
            "judgement_available": domain in graph["domains"],
        }
    return {
        "model": "PCAT_LEGACY_V1",
        "score_traces": traces,
        "polarity_applies_to": ["timing_activation_score"],
        "judgement_graph_used_in_score": False,
        "judgement_graph": graph,
    }
