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
