"""RULE_RANKER_V1: Two-stage relevance + MMR diversity ranking and birth-time confidence gating."""

from __future__ import annotations

from typing import Any

TIER_WEIGHT: dict[str, float] = {"A": 1.00, "B": 0.82, "C": 0.65}
DOMAIN_WEIGHT: dict[str, float] = {"PRIMARY": 1.00, "SUPPORTING": 0.85, "BACKGROUND": 0.70}
SPECIFICITY_WEIGHT: dict[str, float] = {
    "BROAD": 0.85,
    "DOMAIN_SPECIFIC": 1.00,
    "HIGHLY_SPECIFIC": 1.15,
}

# Birth-time confidence cutoffs per key: (tier_a_min, tier_b_min, tier_c_min)
CONFIDENCE_CUTOFFS: dict[str, tuple[float, float, float]] = {
    "confidence.lagna": (0.98, 0.90, 0.80),
    "confidence.bhava_chalit": (0.98, 0.90, 0.80),
    "confidence.d7": (0.98, 0.90, 0.85),
    "confidence.d24": (0.98, 0.90, 0.85),
    "confidence.d30": (0.98, 0.90, 0.85),
    "confidence.d9": (0.98, 0.90, 0.85),
    "confidence.d10": (0.98, 0.90, 0.85),
    "confidence.d60": (0.995, 0.98, 0.95),
}

_TIER_ORDER = {"A": 0, "B": 1, "C": 2}


def _required_confidence_keys(matched_facts: list[str], rule_id: str = "") -> list[str]:
    """Identify which confidence.* keys govern a statement's matched facts."""
    keys = {"confidence.lagna"}
    for fk in matched_facts:
        for part in fk.split("."):
            if f"confidence.{part}" in CONFIDENCE_CUTOFFS:
                keys.add(f"confidence.{part}")
        if "chalit" in fk:
            keys.add("confidence.bhava_chalit")
    if rule_id.startswith("R-VAR-"):
        keys.add("confidence.d9")
    return sorted(keys)


def apply_confidence_gate(
    tier: str,
    matched_facts: list[str],
    confidence_map: dict[str, float],
    rule_id: str = "",
) -> tuple[str | None, float]:
    """Return (effective_tier_or_None_if_suppressed, min_confidence)."""
    req_keys = _required_confidence_keys(matched_facts, rule_id=rule_id)
    if not confidence_map:
        return tier, 1.0

    effective_tier = tier
    min_conf = 1.0
    for ck in req_keys:
        val = float(confidence_map.get(ck, 1.0))
        min_conf = min(min_conf, val)
        t_a, t_b, t_c = CONFIDENCE_CUTOFFS.get(ck, (0.98, 0.90, 0.80))
        if val < t_c:
            return None, round(min_conf, 4)
        if val < t_b:
            allowed = "C"
        elif val < t_a:
            allowed = "B"
        else:
            allowed = "A"
        if _TIER_ORDER[allowed] > _TIER_ORDER.get(effective_tier, 2):
            effective_tier = allowed
    # CRITICAL GATE: Varga rules (R-VAR-*) require D9/D10 stability >= 0.50
    # because divisional charts are birth-time sensitive (see audit finding).
    if rule_id.startswith("R-VAR-"):
        d9_val = float(confidence_map.get("confidence.d9", 1.0))
        d10_val = float(confidence_map.get("confidence.d10", 1.0))
        if d9_val < 0.50 or d10_val < 0.50:
            return None, round(min(min_conf, d9_val, d10_val), 4)

    return effective_tier, round(min_conf, 4)


def _jaccard(a: set[str], b: set[str]) -> float:
    if not a and not b:
        return 0.0
    union = a | b
    return len(a & b) / len(union) if union else 0.0


def _similarity(item_a: dict[str, Any], item_b: dict[str, Any]) -> float:
    tr_a = item_a.get("evidence_trace", {})
    tr_b = item_b.get("evidence_trace", {})
    claim_a = str(tr_a.get("claim_key") or tr_a.get("conflict_group") or item_a["rule_id"])
    claim_b = str(tr_b.get("claim_key") or tr_b.get("conflict_group") or item_b["rule_id"])
    same_claim = 1.0 if claim_a == claim_b else 0.0

    fams_a = set(tr_a.get("independent_evidence_families") or tr_a.get("matched_facts") or [])
    fams_b = set(tr_b.get("independent_evidence_families") or tr_b.get("matched_facts") or [])
    fam_sim = _jaccard(fams_a, fams_b)

    same_dom = 1.0 if item_a.get("domain") == item_b.get("domain") else 0.0
    return 0.50 * same_claim + 0.30 * fam_sim + 0.20 * same_dom


BUCKET_LABELS: dict[str, dict[str, str]] = {
    "MAIN_INDICATION": {"en": "Main indications", "hi": "मुख्य संकेत"},
    "QUALIFICATION": {"en": "Important considerations", "hi": "ध्यान देने योग्य बातें"},
    "TIMING_INFLUENCE": {"en": "Current period influences", "hi": "वर्तमान समय का प्रभाव"},
}


def _classify_presentation(item: dict[str, Any]) -> str:
    rid = str(item.get("rule_id", ""))
    dom = str(item.get("domain", ""))
    cg = str(item.get("evidence_trace", {}).get("conflict_group", ""))
    if "timing" in dom or "timing" in cg or rid.startswith("R-TIM-"):
        return "TIMING_INFLUENCE"
    if (
        "pressure" in cg
        or "combust" in cg
        or "debility" in cg
        or "vs_" in cg
        or "challenge" in cg
        or "low_compat" in cg
        or "dusthana" in cg
    ):
        return "QUALIFICATION"
    return "MAIN_INDICATION"


def rank_statements(
    statements: list[dict[str, Any]],
    *,
    confidence_map: dict[str, float] | None = None,
    limit: int = 8,
    max_per_domain: int = 3,
    min_relevance: float = 35.0,
    primary_domain: str | None = None,
    decisions: dict[str, str] | None = None,
) -> list[dict[str, Any]]:
    """Apply RULE_RANKER_V1: confidence gate, relevance scoring, and MMR diversity selection."""
    conf = confidence_map or {}
    candidates: list[dict[str, Any]] = []

    def record(item: dict[str, Any], reason: str) -> None:
        if decisions is not None:
            decisions[item["rule_id"]] = reason

    for raw in statements:
        if primary_domain and raw.get("domain") != primary_domain:
            record(raw, "OTHER_DOMAIN")
            continue
        if raw.get("rule_role") in ("FACT", "EVIDENCE"):
            record(raw, "ROLE")
            continue
        item = dict(raw)
        trace = dict(item.get("evidence_trace", {}))
        matched = list(trace.get("matched_facts", []))
        eff_tier, min_conf = apply_confidence_gate(
            str(item["tier"]), matched, conf, rule_id=str(item.get("rule_id", ""))
        )
        if eff_tier is None:
            record(raw, "UNSTABLE")
            continue
        if raw.get("context_kind") and conf and conf.get("confidence.lagna") != 1.0:
            record(raw, "UNSTABLE")
            continue

        fams = list(trace.get("independent_evidence_families") or [])
        f_count = max(1, len(fams) if fams else 1)
        e_weight = 0.70 + 0.15 * min(f_count - 1, 2)

        dom = str(item.get("domain", "general"))
        if (
            primary_domain
            and dom == primary_domain
            or dom in ("career", "relationships", "education", "wealth")
        ):
            d_prio = "PRIMARY"
        elif dom == "general":
            d_prio = "BACKGROUND"
        else:
            d_prio = "SUPPORTING"

        spec = (
            "HIGHLY_SPECIFIC"
            if (len(matched) >= 3 or len(fams) >= 2)
            else ("DOMAIN_SPECIFIC" if dom != "general" else "BROAD")
        )

        score = round(
            100.0
            * TIER_WEIGHT.get(eff_tier, 0.65)
            * e_weight
            * DOMAIN_WEIGHT[d_prio]
            * SPECIFICITY_WEIGHT[spec]
            * min_conf,
            2,
        )
        if score < min_relevance:
            record(raw, "LOW_RELEVANCE")
            continue

        cat = _classify_presentation(item)
        if item.get("context_kind"):
            # Keep chart context separate from supporting conclusions.
            group = str(trace.get("conflict_group", ""))
            if group.endswith((".attenuation", ".mod", ".papa")) or item["rule_id"] in (
                "R-YOGA-0042",
                "R-YOGA-0064",
            ):
                cat = "QUALIFICATION"
        item["tier"] = eff_tier
        item["relevance_score"] = score
        item["presentation_category"] = cat
        item["bucket_title"] = BUCKET_LABELS[cat]
        trace["tier"] = eff_tier
        trace["confidence"] = min_conf
        item["evidence_trace"] = trace
        candidates.append(item)

    # Sort deterministically for tie-breaking: Tier A -> F count -> confidence -> rule_id
    candidates.sort(
        key=lambda x: (
            -float(x["relevance_score"]),
            _TIER_ORDER.get(str(x["tier"]), 2),
            -len(x["evidence_trace"].get("independent_evidence_families") or []),
            -float(x["evidence_trace"].get("confidence", 1.0)),
            str(x["rule_id"]),
        )
    )

    selected: list[dict[str, Any]] = []
    domain_counts: dict[str, int] = {}
    bucket_counts: dict[str, int] = {}
    prefix_counts: dict[str, int] = {}
    bucket_targets = (
        {"MAIN_INDICATION": 5, "QUALIFICATION": 4, "TIMING_INFLUENCE": 3}
        if limit > 8
        else {"MAIN_INDICATION": 4, "QUALIFICATION": 2, "TIMING_INFLUENCE": 2}
    )
    seen_claims: set[str] = set()
    pool = list(candidates)

    # Prefer a new source family over repeating one already represented.
    # Retain relevance, confidence and conflict gates for every family.
    while pool and len(selected) < limit:
        best_idx = -1
        best_key = (False, -1e9)
        best_mmr = -1e9
        for idx, cand in enumerate(pool):
            dom = str(cand.get("domain", "general"))
            if domain_counts.get(dom, 0) >= max_per_domain:
                continue
            pfx = "-".join(str(cand.get("rule_id", "")).split("-")[:2])
            if pfx in ("R-JAI", "R-SYN") and prefix_counts.get(pfx, 0) >= 2:
                continue
            tr = cand.get("evidence_trace", {})
            claim = str(tr.get("claim_key") or tr.get("conflict_group") or "")
            if (
                claim
                and tr.get("conflict_resolution", "RESOLVE") == "RESOLVE"
                and claim in seen_claims
            ):
                continue

            max_sim = max((_similarity(cand, s) for s in selected), default=0.0)
            cat = str(cand.get("presentation_category", "MAIN_INDICATION"))
            bucket_bonus = 0.12 if bucket_counts.get(cat, 0) < bucket_targets.get(cat, 2) else 0.0
            mmr = 0.75 * (float(cand["relevance_score"]) / 100.0) - 0.25 * max_sim + bucket_bonus
            key = (pfx not in prefix_counts, mmr)
            if key > best_key:
                best_key = key
                best_mmr = mmr
                best_idx = idx

        if best_idx < 0:
            break
        chosen = pool.pop(best_idx)
        chosen["mmr_score"] = round(best_mmr, 4)
        selected.append(chosen)
        record(chosen, "SELECTED")
        dom = str(chosen.get("domain", "general"))
        domain_counts[dom] = domain_counts.get(dom, 0) + 1
        pfx = "-".join(str(chosen.get("rule_id", "")).split("-")[:2])
        prefix_counts[pfx] = prefix_counts.get(pfx, 0) + 1
        cat = str(chosen.get("presentation_category", "MAIN_INDICATION"))
        bucket_counts[cat] = bucket_counts.get(cat, 0) + 1
        tr = chosen.get("evidence_trace", {})
        claim = str(tr.get("claim_key") or tr.get("conflict_group") or "")
        if claim:
            seen_claims.add(claim)

    if decisions is not None:
        for item in pool:
            domain = str(item.get("domain", "general"))
            prefix = "-".join(str(item["rule_id"]).split("-")[:2])
            trace = item["evidence_trace"]
            claim = str(trace.get("claim_key") or trace.get("conflict_group") or "")
            reason = "RESULT_LIMIT"
            if domain_counts.get(domain, 0) >= max_per_domain:
                reason = "DOMAIN_LIMIT"
            elif prefix in ("R-JAI", "R-SYN") and prefix_counts.get(prefix, 0) >= 2:
                reason = "SOURCE_LIMIT"
            elif claim in seen_claims and trace.get("conflict_resolution", "RESOLVE") == "RESOLVE":
                reason = "DUPLICATE_CLAIM"
            record(item, reason)
    return selected
